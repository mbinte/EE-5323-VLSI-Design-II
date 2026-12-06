// =============================================================================
// matmul_unit.sv ? PE-based Matrix Multiply for FlashAttention
// =============================================================================
//
// Interface contract (from flash_attention_top.sv):
//
//   u_qk:  ROWS=Br=4, INNER=D=4,   COLS=Bc=16, TRANSPOSE_B=1, ACC_W=36
//           A = Qi[0:3][0:3],  B = Kj[0:15][0:3],  result = Sij[0:3][0:15]
//
//   u_pv:  ROWS=Br=4, INNER=Bc=16,  COLS=D=4,  TRANSPOSE_B=1, ACC_W=36
//           A = P_tilde[0:3][0:15], B = Vjt[0:3][0:15], result = pv_result[0:3][0:3]
//
// Compute:
//   TRANSPOSE_B=1:  result[r][c] = ( Sigma_k  A[r][k] * B[c][k] ) >>> 8
//   TRANSPOSE_B=0:  result[r][c] = ( Sigma_k  A[r][k] * B[k][c] ) >>> 8
//
//   Products are Q8.8 * Q8.8 = Q16.16 (32-bit), sign-extended to ACC_W,
//   accumulated over INNER steps, then arithmetic-right-shifted by 8
//   to produce Q(ACC_W-8).8 output.
//
// Architecture: ROWS x COLS PE array, output-stationary dataflow.
//   Each PE has one 16x16 signed multiplier and one ACC_W-bit accumulator.
//   Data is broadcast: row r gets A[r][k], column c gets B[c][k] at step k.
//   Over INNER cycles each PE accumulates its full inner product.
//
// Timing:
//   Cycle 0:           FSM asserts start=1 (one-cycle pulse)
//   Cycle 1..INNER:    PEs accumulate (k = 0 .. INNER-1)
//   Cycle INNER+1:     done=1 for one cycle, result[] valid
//
//   The top FSM waits on done (S_SOFTMAX checks qk_done, S_PV_FEED checks
//   pv_done), so multi-cycle latency integrates cleanly.
//
// Resource estimate (Bc=16):
//   u_qk:  4 x 16 = 64 PEs (64 multipliers), 5 cycles
//   u_pv:  4 x 4  = 16 PEs (16 multipliers), 17 cycles
//   Total: 80 multipliers (vs 512 for fully-combinational dual instances)
// =============================================================================

module matmul_unit #(
    parameter ROWS        = 4,
    parameter INNER       = 4,
    parameter COLS        = 16,
    parameter DATA_W      = 16,
    parameter ACC_W       = 36,
    parameter TRANSPOSE_B = 1
)(
    input  wire                          clk,
    input  wire                          rst_n,
    input  wire                          start,
    output reg                           done,

    input  wire signed [DATA_W-1:0]      A      [0:ROWS-1][0:INNER-1],
    input  wire signed [DATA_W-1:0]      B      [0:COLS-1][0:INNER-1],
    output wire signed [ACC_W-1:0]       result [0:ROWS-1][0:COLS-1]
);

    // =========================================================================
    // Derived constants
    // =========================================================================
    localparam PROD_W   = 2 * DATA_W;              // 32: full product width
    localparam EXT_BITS = ACC_W - PROD_W;           // 4:  sign-extension bits
    localparam K_BITS   = $clog2(INNER) < 1 ? 1 : $clog2(INNER);

    // =========================================================================
    // FSM
    // =========================================================================
    localparam [1:0] S_IDLE    = 2'd0,
                     S_COMPUTE = 2'd1,
                     S_DONE    = 2'd2;

    reg [1:0]         state;
    reg [K_BITS-1:0]  k_cnt;       // inner-product step counter (0 .. INNER-1)

    // =========================================================================
    // PE control
    // =========================================================================
    wire pe_acc_en = (state == S_COMPUTE);
    wire pe_first  = pe_acc_en & (k_cnt == {K_BITS{1'b0}});

    // =========================================================================
    // PE array: ROWS x COLS processing elements
    // =========================================================================
    genvar r, c;
    generate
        for (r = 0; r < ROWS; r = r + 1) begin : pe_row
            for (c = 0; c < COLS; c = c + 1) begin : pe_col

                // ---- Data feed (broadcast, muxed by k_cnt) ----
                wire signed [DATA_W-1:0] a_val = A[r][k_cnt];

                wire signed [DATA_W-1:0] b_val;
                if (TRANSPOSE_B != 0) begin : g_tb
                    assign b_val = B[c][k_cnt];
                end else begin : g_ntb
                    assign b_val = B[k_cnt][c];
                end

                // ---- Signed multiply (full precision Q16.16) ----
                wire signed [PROD_W-1:0] product = a_val * b_val;

                // ---- Sign-extend to ACC_W bits ----
                wire signed [ACC_W-1:0] prod_ext =
                    {{EXT_BITS{product[PROD_W-1]}}, product};

                // ---- Registered accumulator (the PE) ----
                reg signed [ACC_W-1:0] acc;

                always @(posedge clk or negedge rst_n) begin
                    if (!rst_n)
                        acc <= {ACC_W{1'b0}};
                    else if (pe_first)
                        acc <= prod_ext;            // k=0: load directly
                    else if (pe_acc_en)
                        acc <= acc + prod_ext;      // k>0: accumulate
                end

                // ---- Output: Q16.16 >>> 8 = Q28.8 in ACC_W bits ----
                assign result[r][c] = acc >>> 8;

            end
        end
    endgenerate

    // =========================================================================
    // FSM: IDLE --start--> COMPUTE (INNER cycles) --> DONE --> IDLE
    //
    //   S_QK_FEED asserts qk_start=1, transitions to S_SOFTMAX.
    //   S_SOFTMAX polls qk_done each cycle.  done arrives INNER+1 cycles
    //   after start, so S_SOFTMAX loops until qk_done=1.
    //   Same pattern for pv_start / pv_done.
    // =========================================================================
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= S_IDLE;
            k_cnt <= {K_BITS{1'b0}};
            done  <= 1'b0;
        end else begin
            done <= 1'b0;

            case (state)

                S_IDLE: begin
                    k_cnt <= {K_BITS{1'b0}};
                    if (start) begin
                        state <= S_COMPUTE;
                    end
                end

                S_COMPUTE: begin
                    if (k_cnt == INNER - 1) begin
                        state <= S_DONE;
                    end
                    k_cnt <= k_cnt + 1'b1;
                end

                S_DONE: begin
                    done  <= 1'b1;
                    state <= S_IDLE;
                end

                default: state <= S_IDLE;

            endcase
        end
    end

endmodule
