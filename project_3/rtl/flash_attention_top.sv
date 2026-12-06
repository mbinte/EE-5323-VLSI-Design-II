// =============================================================================
// flash_attention_top.sv  ?  FlashAttention Algorithm 1, FULLY OPTIMIZED
//
// Fixed dimensions:  N = 64,  D = 4,  Br = D = 4
// Configurable:      Bc  (default 32, must divide N evenly)
//
// ---- ALL OPTIMIZATIONS ----
//
//   1. Bc INCREASED to 32 (was 8 originally).
//      Halves inner-loop iterations (Tc=2 vs 8), biggest cycle win.
//
//   2. INIT BYPASS + INLINE NORMALIZATION:
//      No HBM init writes. No HBM load/store of Oi_acc, li, mi.
//      Accumulators live in registers for the entire i-tile.
//      Normalization happens inline before writing O_final.
//
//   3. FSM STATE MERGING:
//      S_QK_FEED merged into S_LD_VJ. S_NEXT_J merged into S_ACC_O.
//      S_NEXT_I and S_NEXT_NORM merged into S_NORM_WR.
//
//   4. HBM OVERLAP WITH PV COMPUTE (double-buffering):
//      During PV matmul (~35 cycles), preload next j-tile's Kj and Vj
//      from HBM in parallel. Vj is double-buffered (Vj_a / Vj_b).
//      Kj is single-buffered (PV doesn't read Kj, safe to overwrite).
//      Saves ~32 HBM load cycles per overlapped j-iteration.
//
//   5. PARALLEL NORMALIZATION DIVIDER:
//      All Br=4 rows normalized simultaneously (was serial, 1 row at a time).
//      Reduces normalization from 72 cycles to 18 cycles (4x speedup).
//
// ---- Optimized FSM flow ----
//
//   for i = 0 .. Tr-1:
//     S_LD_QI:     load Qi (2 cyc); init Oi_acc=0, li=0, mi=NEG_INF
//     j=0 (first, normal load):
//       S_LD_KJ:   load Kj (16 cyc)
//       S_LD_VJ:   load Vj into active buffer (16 cyc); start QK on last
//       S_SOFTMAX:  wait QK done (~7 cyc)
//       S_UPDATE:   update stats, start PV
//       S_PV_FEED:  wait PV (~35 cyc) while preloading next j's KV (~32 cyc)
//       S_ACC_O:    accumulate; advance j, go to S_START_QK
//     j=1..Tc-2 (preloaded):
//       S_START_QK: assert qk_start (1 cyc)
//       S_SOFTMAX ? S_UPDATE ? S_PV_FEED (with preload) ? S_ACC_O
//     j=Tc-1 (last, preloaded, no further preload):
//       S_START_QK ? S_SOFTMAX ? S_UPDATE ? S_PV_FEED (wait only) ? S_ACC_O
//     S_NORM_DIV_INIT/ITER/CAP: parallel normalize (18 cyc)
//     S_NORM_WR: write O_final (2 cyc); advance i
//   S_DONE
//
// ---- HBM memory map (simplified, OACC/L/M regions unused) ----
//   Q:0  K:32  V:64  O_final:96
//
// =============================================================================

module flash_attention_top #(
    parameter  Bc        = 32,
    parameter  N         = 64,
    parameter  D         = 4,
    parameter  DATA_W    = 16,
    parameter  ACC_W     = 36,
    parameter  HBM_DW    = 128
)(
    input  wire                  clk,
    input  wire                  rst_n,

    input  wire                  start,
    output reg                   done,

    output wire                  hbm_rd_req,
    output wire [8:0]            hbm_rd_addr,
    input  wire [HBM_DW-1:0]    hbm_rd_data,

    output reg                   hbm_wr_req,
    output reg  [8:0]            hbm_wr_addr,
    output reg  [HBM_DW-1:0]    hbm_wr_data,

    output reg  [31:0]           hbm_cycle_cnt,
    output reg  [31:0]           qk_cycle_cnt,
    output reg  [31:0]           pv_cycle_cnt,
    output reg  [31:0]           vec_cycle_cnt,
    output reg  [31:0]           total_cycle_cnt
);

    // =========================================================================
    // Derived parameters
    // =========================================================================
    localparam Br    = D;
    localparam Tc    = N / Bc;
    localparam Tr    = N / Br;

    // =========================================================================
    // HBM transfer granularity
    // =========================================================================
    localparam RPT_QKV    = HBM_DW / (D * DATA_W);     // 2 rows per word
    localparam KJ_XFERS   = Bc / RPT_QKV;              // 16 for Bc=32
    localparam VJ_XFERS   = Bc / RPT_QKV;              // 16
    localparam QI_XFERS   = Br / RPT_QKV;              // 2
    localparam O_WR_XFERS = Br / RPT_QKV;              // 2
    localparam PRELOAD_TOTAL = KJ_XFERS + VJ_XFERS;    // 32

    // =========================================================================
    // HBM base addresses
    // =========================================================================
    localparam Q_WORDS    = N / RPT_QKV;                // 32
    localparam [8:0] Q_BASE = 9'd0;
    localparam [8:0] K_BASE = Q_BASE + Q_WORDS[8:0];   // 32
    localparam [8:0] V_BASE = K_BASE + Q_WORDS[8:0];   // 64
    localparam [8:0] O_BASE = V_BASE + Q_WORDS[8:0];   // 96

    localparam signed [DATA_W-1:0] NEG_INF = {1'b1, {(DATA_W-1){1'b0}}};

    // =========================================================================
    // Sequential divider constants
    // =========================================================================
    localparam DVND_W = ACC_W + 8;
    localparam REM_W  = ACC_W + 1;

    // =========================================================================
    // On-chip tile storage
    // =========================================================================
    reg signed [DATA_W-1:0]  Kj      [0:Bc-1][0:D-1];  // single buffer (safe to overwrite during PV)
    reg signed [DATA_W-1:0]  Qi      [0:Br-1][0:D-1];
    reg signed [ACC_W-1:0]   Oi_acc  [0:Br-1][0:D-1];
    reg signed [ACC_W-1:0]   li      [0:Br-1];
    reg signed [DATA_W-1:0]  mi      [0:Br-1];

    // ---- Double-buffered Vj ----
    reg signed [DATA_W-1:0]  Vj_a    [0:Bc-1][0:D-1];
    reg signed [DATA_W-1:0]  Vj_b    [0:Bc-1][0:D-1];
    reg                      vj_sel;   // 0 = Vj_a active, 1 = Vj_b active

    // ---- Sij clamping ----
    wire signed [ACC_W-1:0]  Sij     [0:Br-1][0:Bc-1];
    wire signed [DATA_W-1:0] Sij_q88 [0:Br-1][0:Bc-1];

    genvar gs_r, gs_c;
    generate
        for (gs_r = 0; gs_r < Br; gs_r = gs_r + 1) begin : gen_sij_clamp_r
            for (gs_c = 0; gs_c < Bc; gs_c = gs_c + 1) begin : gen_sij_clamp_c
                assign Sij_q88[gs_r][gs_c] =
                    ((Sij[gs_r][gs_c]) < -32768) ? {1'b1, {(DATA_W-1){1'b0}}} :
                    ((Sij[gs_r][gs_c]) >  32767) ? {1'b0, {(DATA_W-1){1'b1}}} :
                    Sij[gs_r][gs_c][DATA_W-1:0];
            end
        end
    endgenerate

    reg  signed [DATA_W-1:0] P_tilde [0:Br-1][0:Bc-1];
    reg  signed [DATA_W-1:0] O_norm  [0:Br-1][0:D-1];

    // =========================================================================
    // Parallel normalization divider (ALL Br rows simultaneously)
    // =========================================================================
    reg [3:0]              div_cnt;
    reg [REM_W-1:0]        div_rem  [0:Br-1][0:D-1];
    reg [15:0]             div_lo   [0:Br-1][0:D-1];
    reg [DATA_W-1:0]       div_quot [0:Br-1][0:D-1];
    reg [D-1:0]            div_sign [0:Br-1];
    reg [D-1:0]            div_ovf  [0:Br-1];
    reg [ACC_W-1:0]        div_dsor [0:Br-1];

    // =========================================================================
    // Loop counters & control
    // =========================================================================
    localparam J_BITS = (Tc > 1) ? $clog2(Tc) : 1;
    reg [J_BITS-1:0]       j_cnt;
    reg [$clog2(Tr)-1:0]   i_cnt;
    reg [$clog2(Bc)-1:0]   xfer_cnt;
    reg                    preload_done;

    wire                   qk_done;
    wire                   pv_done;
    reg                    qk_start;
    reg                    pv_start;

    reg  signed [DATA_W-1:0]  corr_old_r  [0:Br-1];
    reg  signed [DATA_W-1:0]  corr_new_r  [0:Br-1];

    // =========================================================================
    // FSM state encoding (14 states, 4-bit)
    // =========================================================================
    localparam [3:0]
        S_IDLE          = 4'd0,
        S_LD_QI         = 4'd1,
        S_LD_KJ         = 4'd2,
        S_LD_VJ         = 4'd3,   // starts QK on last cycle
        S_START_QK      = 4'd4,   // 1-cycle QK start (used when KV preloaded)
        S_SOFTMAX       = 4'd5,
        S_UPDATE        = 4'd6,
        S_PV_FEED       = 4'd7,   // wait PV + optional preload
        S_ACC_O         = 4'd8,
        S_NORM_DIV_INIT = 4'd9,
        S_NORM_DIV_ITER = 4'd10,
        S_NORM_DIV_CAP  = 4'd11,
        S_NORM_WR       = 4'd12,
        S_DONE          = 4'd13;

    reg [3:0] state;

    // =========================================================================
    // Cycle counters
    // =========================================================================
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            hbm_cycle_cnt   <= 32'd0;
            qk_cycle_cnt    <= 32'd0;
            pv_cycle_cnt    <= 32'd0;
            vec_cycle_cnt   <= 32'd0;
            total_cycle_cnt <= 32'd0;
        end else begin
            if (hbm_rd_req | hbm_wr_req)
                hbm_cycle_cnt <= hbm_cycle_cnt + 1;
            if (qk_start | (state == S_SOFTMAX && !qk_done))
                qk_cycle_cnt <= qk_cycle_cnt + 1;
            if (pv_start | (state == S_PV_FEED && !pv_done))
                pv_cycle_cnt <= pv_cycle_cnt + 1;
            if ((state == S_SOFTMAX && qk_done) ||
                state == S_UPDATE  ||
                state == S_ACC_O   ||
                state == S_NORM_DIV_INIT ||
                state == S_NORM_DIV_ITER ||
                state == S_NORM_DIV_CAP)
                vec_cycle_cnt <= vec_cycle_cnt + 1;
            if (state != S_IDLE)
                total_cycle_cnt <= total_cycle_cnt + 1;
        end
    end

    // =========================================================================
    // Vjt transpose from ACTIVE Vj buffer (muxed by vj_sel)
    // =========================================================================
    wire signed [DATA_W-1:0] Vjt [0:D-1][0:Bc-1];
    genvar gk, gc;
    generate
        for (gk = 0; gk < Bc; gk = gk + 1) begin : gen_vjt_k
            for (gc = 0; gc < D; gc = gc + 1) begin : gen_vjt_c
                assign Vjt[gc][gk] = vj_sel ? Vj_b[gk][gc] : Vj_a[gk][gc];
            end
        end
    endgenerate

    // =========================================================================
    // Combinational HBM read address/request
    // =========================================================================
    reg        hbm_rd_req_c;
    reg [8:0]  hbm_rd_addr_c;
    assign hbm_rd_req  = hbm_rd_req_c;
    assign hbm_rd_addr = hbm_rd_addr_c;

    always @(*) begin
        hbm_rd_req_c  = 1'b0;
        hbm_rd_addr_c = 9'd0;
        case (state)
            S_LD_QI: begin
                hbm_rd_req_c  = 1'b1;
                hbm_rd_addr_c = Q_BASE + {3'd0, i_cnt} * QI_XFERS
                              + {4'd0, xfer_cnt};
            end
            S_LD_KJ: begin
                hbm_rd_req_c  = 1'b1;
                hbm_rd_addr_c = K_BASE + {4'd0, j_cnt} * KJ_XFERS
                              + {4'd0, xfer_cnt};
            end
            S_LD_VJ: begin
                hbm_rd_req_c  = 1'b1;
                hbm_rd_addr_c = V_BASE + {4'd0, j_cnt} * VJ_XFERS
                              + {4'd0, xfer_cnt};
            end
            S_PV_FEED: begin
                if (!preload_done) begin
                    hbm_rd_req_c = 1'b1;
                    if ({1'b0, xfer_cnt} < KJ_XFERS)
                        hbm_rd_addr_c = K_BASE
                                      + ({4'd0, j_cnt} + 9'd1) * KJ_XFERS[8:0]
                                      + {4'd0, xfer_cnt};
                    else
                        hbm_rd_addr_c = V_BASE
                                      + ({4'd0, j_cnt} + 9'd1) * VJ_XFERS[8:0]
                                      + ({4'd0, xfer_cnt} - KJ_XFERS[$clog2(Bc):0]);
                end
            end
            default: begin
                hbm_rd_req_c  = 1'b0;
                hbm_rd_addr_c = 9'd0;
            end
        endcase
    end

    // =========================================================================
    // Submodule: QK matmul  (Qi @ Kj^T -> Sij)
    // =========================================================================
    matmul_unit #(
        .ROWS       (Br),
        .INNER      (D),
        .COLS       (Bc),
        .DATA_W     (DATA_W),
        .ACC_W      (ACC_W),
        .TRANSPOSE_B(1)
    ) u_qk (
        .clk    (clk),
        .rst_n  (rst_n),
        .start  (qk_start),
        .done   (qk_done),
        .A      (Qi),
        .B      (Kj),
        .result (Sij)
    );

    // =========================================================================
    // Submodule: softmax (combinational)
    // =========================================================================
    wire signed [DATA_W-1:0]  m_tilde   [0:Br-1];
    wire signed [DATA_W-1:0]  P_tilde_w [0:Br-1][0:Bc-1];
    wire signed [ACC_W-1:0]   l_tilde   [0:Br-1];

    softmax_unit #(
        .Br    (Br),
        .Bc    (Bc),
        .DATA_W(DATA_W),
        .ACC_W (ACC_W)
    ) u_softmax (
        .Sij    (Sij_q88),
        .m_tilde(m_tilde),
        .P_tilde(P_tilde_w),
        .l_tilde(l_tilde)
    );

    // =========================================================================
    // Submodule: output_update (combinational)
    // =========================================================================
    wire signed [DATA_W-1:0]  mi_new      [0:Br-1];
    wire signed [ACC_W-1:0]   li_new      [0:Br-1];
    wire signed [ACC_W-1:0]   Oi_acc_new  [0:Br-1][0:D-1];
    wire signed [ACC_W-1:0]   pv_result   [0:Br-1][0:D-1];

    wire signed [DATA_W-1:0]  corr_old_w  [0:Br-1];
    wire signed [DATA_W-1:0]  corr_new_w  [0:Br-1];

    output_update #(
        .Br    (Br),
        .Bc    (Bc),
        .D     (D),
        .DATA_W(DATA_W),
        .ACC_W (ACC_W)
    ) u_update (
        .mi_in       (mi),
        .li_in       (li),
        .Oi_acc_in   (Oi_acc),
        .m_tilde     (m_tilde),
        .l_tilde     (l_tilde),
        .pv_result   (pv_result),
        .mi_out      (mi_new),
        .li_out      (li_new),
        .Oi_acc_out  (Oi_acc_new),
        .corr_old_out(corr_old_w),
        .corr_new_out(corr_new_w)
    );

    // =========================================================================
    // Submodule: PV matmul  (P_tilde @ Vjt -> pv_result)
    // PV reads Vjt which is muxed from the ACTIVE Vj buffer.
    // =========================================================================
    matmul_unit #(
        .ROWS       (Br),
        .INNER      (Bc),
        .COLS       (D),
        .DATA_W     (DATA_W),
        .ACC_W      (ACC_W),
        .TRANSPOSE_B(1)
    ) u_pv (
        .clk    (clk),
        .rst_n  (rst_n),
        .start  (pv_start),
        .done   (pv_done),
        .A      (P_tilde),
        .B      (Vjt),
        .result (pv_result)
    );

    // =========================================================================
    // Main FSM
    // =========================================================================
    integer r, c;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state        <= S_IDLE;
            done         <= 1'b0;
            hbm_wr_req   <= 1'b0;
            hbm_wr_addr  <= 9'd0;
            hbm_wr_data  <= {HBM_DW{1'b0}};
            qk_start     <= 1'b0;
            pv_start     <= 1'b0;
            j_cnt        <= {J_BITS{1'b0}};
            i_cnt        <= {$clog2(Tr){1'b0}};
            xfer_cnt     <= {$clog2(Bc){1'b0}};
            vj_sel       <= 1'b0;
            preload_done <= 1'b1;
            div_cnt      <= 4'd0;
            for (r = 0; r < Br; r = r + 1) begin
                corr_old_r[r] <= {DATA_W{1'b0}};
                corr_new_r[r] <= {DATA_W{1'b0}};
                div_dsor[r]   <= {ACC_W{1'b0}};
                div_sign[r]   <= {D{1'b0}};
                div_ovf[r]    <= {D{1'b0}};
                for (c = 0; c < D; c = c + 1) begin
                    div_rem[r][c]  <= {REM_W{1'b0}};
                    div_lo[r][c]   <= 16'b0;
                    div_quot[r][c] <= {DATA_W{1'b0}};
                end
            end
        end else begin
            // Default deassert
            hbm_wr_req <= 1'b0;
            qk_start   <= 1'b0;
            pv_start   <= 1'b0;
            done       <= 1'b0;

            case (state)

                // =============================================================
                S_IDLE: begin
                    if (start) begin
                        i_cnt    <= 0;
                        xfer_cnt <= 0;
                        vj_sel   <= 1'b0;
                        state    <= S_LD_QI;
                    end
                end

                // =============================================================
                // Load Qi (2 cycles). On last cycle, init accumulators.
                // =============================================================
                S_LD_QI: begin
                    begin : LD_QI_UNPACK
                        integer r_u, d_u;
                        for (r_u = 0; r_u < RPT_QKV; r_u = r_u + 1)
                            for (d_u = 0; d_u < D; d_u = d_u + 1)
                                Qi[xfer_cnt * RPT_QKV + r_u][d_u] <=
                                    hbm_rd_data[(r_u * D + d_u) * DATA_W +: DATA_W];
                    end
                    if (xfer_cnt == QI_XFERS - 1) begin
                        // Initialize accumulators in registers
                        for (r = 0; r < Br; r = r + 1) begin
                            for (c = 0; c < D; c = c + 1)
                                Oi_acc[r][c] <= {ACC_W{1'b0}};
                            li[r] <= {ACC_W{1'b0}};
                            mi[r] <= NEG_INF;
                        end
                        j_cnt    <= 0;
                        xfer_cnt <= 0;
                        state    <= S_LD_KJ;
                    end else
                        xfer_cnt <= xfer_cnt + 1;
                end

                // =============================================================
                // Load Kj from HBM (first j-iteration only)
                // =============================================================
                S_LD_KJ: begin
                    begin : LD_KJ_UNPACK
                        integer r_u, d_u;
                        for (r_u = 0; r_u < RPT_QKV; r_u = r_u + 1)
                            for (d_u = 0; d_u < D; d_u = d_u + 1)
                                Kj[xfer_cnt * RPT_QKV + r_u][d_u] <=
                                    hbm_rd_data[(r_u * D + d_u) * DATA_W +: DATA_W];
                    end
                    if (xfer_cnt == KJ_XFERS - 1) begin
                        xfer_cnt <= 0;
                        state    <= S_LD_VJ;
                    end else
                        xfer_cnt <= xfer_cnt + 1;
                end

                // =============================================================
                // Load Vj into ACTIVE buffer (first j-iteration only).
                // Starts QK matmul on last cycle.
                // =============================================================
                S_LD_VJ: begin
                    begin : LD_VJ_UNPACK
                        integer r_u, d_u;
                        for (r_u = 0; r_u < RPT_QKV; r_u = r_u + 1)
                            for (d_u = 0; d_u < D; d_u = d_u + 1) begin
                                if (!vj_sel)
                                    Vj_a[xfer_cnt * RPT_QKV + r_u][d_u] <=
                                        hbm_rd_data[(r_u * D + d_u) * DATA_W +: DATA_W];
                                else
                                    Vj_b[xfer_cnt * RPT_QKV + r_u][d_u] <=
                                        hbm_rd_data[(r_u * D + d_u) * DATA_W +: DATA_W];
                            end
                    end
                    if (xfer_cnt == VJ_XFERS - 1) begin
                        xfer_cnt <= 0;
                        qk_start <= 1'b1;   // merged: start QK immediately
                        state    <= S_SOFTMAX;
                    end else
                        xfer_cnt <= xfer_cnt + 1;
                end

                // =============================================================
                // Start QK when KV data was preloaded (1 cycle)
                // =============================================================
                S_START_QK: begin
                    qk_start <= 1'b1;
                    state    <= S_SOFTMAX;
                end

                // =============================================================
                // Wait for QK done; capture softmax outputs
                // =============================================================
                S_SOFTMAX: begin
                    if (qk_done) begin
                        for (r = 0; r < Br; r = r + 1)
                            for (c = 0; c < Bc; c = c + 1)
                                P_tilde[r][c] <= P_tilde_w[r][c];
                        state <= S_UPDATE;
                    end
                end

                // =============================================================
                // Update mi, li, scale old Oi_acc; start PV
                // =============================================================
                S_UPDATE: begin
                    for (r = 0; r < Br; r = r + 1) begin
                        corr_old_r[r] <= corr_old_w[r];
                        corr_new_r[r] <= corr_new_w[r];
                        mi[r]  <= mi_new[r];
                        li[r]  <= li_new[r];
                        for (c = 0; c < D; c = c + 1)
                            Oi_acc[r][c] <=
                                ($signed({{(ACC_W-DATA_W){corr_old_w[r][DATA_W-1]}},
                                           corr_old_w[r]})
                                 * $signed(Oi_acc[r][c])) >>> 8;
                    end
                    pv_start     <= 1'b1;
                    xfer_cnt     <= 0;
                    preload_done <= (j_cnt == Tc - 1) ? 1'b1 : 1'b0;
                    state        <= S_PV_FEED;
                end

                // =============================================================
                // Wait for PV matmul + optionally preload next KV
                //
                // During PV (~Bc+3 cycles), preload next j-tile's Kj and Vj.
                // Kj: overwrite directly (PV doesn't read Kj).
                // Vj: write to INACTIVE buffer, flip vj_sel when done.
                //
                // xfer_cnt 0..KJ_XFERS-1:            preload K
                // xfer_cnt KJ_XFERS..PRELOAD_TOTAL-1: preload V (inactive buf)
                // =============================================================
                S_PV_FEED: begin
                    // ---- Preload logic ----
                    if (!preload_done) begin
                        if ({1'b0, xfer_cnt} < KJ_XFERS) begin
                            // Preload K into Kj (safe, PV doesn't use Kj)
                            begin : PRELOAD_K_UNPACK
                                integer r_u, d_u;
                                for (r_u = 0; r_u < RPT_QKV; r_u = r_u + 1)
                                    for (d_u = 0; d_u < D; d_u = d_u + 1)
                                        Kj[xfer_cnt * RPT_QKV + r_u][d_u] <=
                                            hbm_rd_data[(r_u * D + d_u) * DATA_W +: DATA_W];
                            end
                        end else begin
                            // Preload V into INACTIVE buffer
                            begin : PRELOAD_V_UNPACK
                                integer r_u, d_u;
                                reg [$clog2(Bc)-1:0] v_idx;
                                v_idx = xfer_cnt - KJ_XFERS[$clog2(Bc)-1:0];
                                for (r_u = 0; r_u < RPT_QKV; r_u = r_u + 1)
                                    for (d_u = 0; d_u < D; d_u = d_u + 1) begin
                                        if (vj_sel)
                                            // Active is Vj_b, so inactive is Vj_a
                                            Vj_a[v_idx * RPT_QKV + r_u][d_u] <=
                                                hbm_rd_data[(r_u * D + d_u) * DATA_W +: DATA_W];
                                        else
                                            // Active is Vj_a, so inactive is Vj_b
                                            Vj_b[v_idx * RPT_QKV + r_u][d_u] <=
                                                hbm_rd_data[(r_u * D + d_u) * DATA_W +: DATA_W];
                                    end
                            end
                        end

                        if ({1'b0, xfer_cnt} == PRELOAD_TOTAL - 1)
                            preload_done <= 1'b1;
                        else
                            xfer_cnt <= xfer_cnt + 1;
                    end

                    // ---- Transition when BOTH PV done AND preload done ----
                    if (pv_done && preload_done) begin
                        if (j_cnt != Tc - 1)
                            vj_sel <= ~vj_sel;   // flip active Vj buffer
                        state <= S_ACC_O;
                    end
                end

                // =============================================================
                // Accumulate PV result; advance j-loop
                // =============================================================
                S_ACC_O: begin
                    for (r = 0; r < Br; r = r + 1)
                        for (c = 0; c < D; c = c + 1)
                            Oi_acc[r][c] <= Oi_acc[r][c]
                                + (($signed({{(ACC_W-DATA_W){corr_new_r[r][DATA_W-1]}},
                                              corr_new_r[r]})
                                   * $signed(pv_result[r][c])) >>> 8);

                    if (j_cnt == Tc - 1) begin
                        // All j tiles done -> normalize inline
                        state <= S_NORM_DIV_INIT;
                    end else begin
                        j_cnt <= j_cnt + 1;
                        state <= S_START_QK;   // KV already preloaded
                    end
                end

                // =============================================================
                // PARALLEL normalization divider: INIT (1 cycle, all Br rows)
                // =============================================================
                S_NORM_DIV_INIT: begin
                    begin : DIV_INIT_BLK
                        reg signed [DVND_W-1:0] shifted;
                        reg        [DVND_W-1:0] dvnd_abs;
                        reg        [ACC_W-1:0]  dsor_abs;
                        integer r_d, c_d;

                        for (r_d = 0; r_d < Br; r_d = r_d + 1) begin
                            dsor_abs = li[r_d][ACC_W-1]
                                         ? (~li[r_d] + 1'b1)
                                         : li[r_d];
                            div_dsor[r_d] <= dsor_abs;

                            for (c_d = 0; c_d < D; c_d = c_d + 1) begin
                                shifted = {{8{Oi_acc[r_d][c_d][ACC_W-1]}},
                                            Oi_acc[r_d][c_d]} << 8;
                                dvnd_abs = shifted[DVND_W-1]
                                             ? (~shifted + 1'b1) : shifted;

                                div_sign[r_d][c_d] <= shifted[DVND_W-1];

                                if (dsor_abs == {ACC_W{1'b0}} ||
                                    dvnd_abs[DVND_W-1:16] >= {1'b0, dsor_abs})
                                    div_ovf[r_d][c_d] <= 1'b1;
                                else
                                    div_ovf[r_d][c_d] <= 1'b0;

                                div_rem[r_d][c_d]  <= {{(REM_W-(DVND_W-16)){1'b0}},
                                                       dvnd_abs[DVND_W-1:16]};
                                div_lo[r_d][c_d]   <= dvnd_abs[15:0];
                                div_quot[r_d][c_d] <= {DATA_W{1'b0}};
                            end
                        end
                    end
                    div_cnt <= 4'd0;
                    state   <= S_NORM_DIV_ITER;
                end

                // =============================================================
                // PARALLEL normalization divider: ITER (16 cycles, all rows)
                // =============================================================
                S_NORM_DIV_ITER: begin
                    begin : DIV_ITER_BLK
                        reg [REM_W-1:0] shifted_rem;
                        reg [REM_W-1:0] trial;
                        integer r_d, c_d;
                        for (r_d = 0; r_d < Br; r_d = r_d + 1) begin
                            for (c_d = 0; c_d < D; c_d = c_d + 1) begin
                                shifted_rem = {div_rem[r_d][c_d][REM_W-2:0],
                                               div_lo[r_d][c_d][15]};
                                trial = shifted_rem - {1'b0, div_dsor[r_d]};

                                if (!trial[REM_W-1]) begin
                                    div_quot[r_d][c_d] <= {div_quot[r_d][c_d][DATA_W-2:0], 1'b1};
                                    div_rem[r_d][c_d]  <= trial;
                                end else begin
                                    div_quot[r_d][c_d] <= {div_quot[r_d][c_d][DATA_W-2:0], 1'b0};
                                    div_rem[r_d][c_d]  <= shifted_rem;
                                end
                                div_lo[r_d][c_d] <= {div_lo[r_d][c_d][14:0], 1'b0};
                            end
                        end
                    end

                    if (div_cnt == DATA_W - 1)
                        state <= S_NORM_DIV_CAP;
                    else
                        div_cnt <= div_cnt + 1;
                end

                // =============================================================
                // PARALLEL normalization divider: CAPTURE (1 cycle, all rows)
                // =============================================================
                S_NORM_DIV_CAP: begin
                    for (r = 0; r < Br; r = r + 1) begin
                        for (c = 0; c < D; c = c + 1) begin
                            if (div_ovf[r][c]) begin
                                O_norm[r][c] <= div_sign[r][c]
                                    ? {1'b1, {(DATA_W-1){1'b0}}}
                                    : {1'b0, {(DATA_W-1){1'b1}}};
                            end else begin
                                O_norm[r][c] <= div_sign[r][c]
                                    ? (~div_quot[r][c] + 1'b1)
                                    :  div_quot[r][c];
                            end
                        end
                    end
                    xfer_cnt <= 0;
                    state    <= S_NORM_WR;
                end

                // =============================================================
                // Write O_final; advance i-loop
                // =============================================================
                S_NORM_WR: begin
                    hbm_wr_req  <= 1'b1;
                    hbm_wr_addr <= O_BASE
                                 + {3'd0, i_cnt} * O_WR_XFERS
                                 + {4'd0, xfer_cnt};
                    begin : NORM_WR_PACK
                        integer r_u, d_u;
                        reg [HBM_DW-1:0] tmp;
                        tmp = {HBM_DW{1'b0}};
                        for (r_u = 0; r_u < RPT_QKV; r_u = r_u + 1)
                            for (d_u = 0; d_u < D; d_u = d_u + 1)
                                tmp[(r_u * D + d_u) * DATA_W +: DATA_W] =
                                    O_norm[xfer_cnt * RPT_QKV + r_u][d_u];
                        hbm_wr_data <= tmp;
                    end
                    if (xfer_cnt == O_WR_XFERS - 1) begin
                        if (i_cnt == Tr - 1)
                            state <= S_DONE;
                        else begin
                            i_cnt    <= i_cnt + 1;
                            xfer_cnt <= 0;
                            state    <= S_LD_QI;
                        end
                    end else
                        xfer_cnt <= xfer_cnt + 1;
                end

                // =============================================================
                S_DONE: begin
                    done  <= 1'b1;
                    state <= S_IDLE;
                end

                default: state <= S_IDLE;

            endcase
        end
    end

endmodule
