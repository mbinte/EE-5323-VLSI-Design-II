"""Builds Report_Project2_binte005.pdf with reportlab. Run from EE5324_Project2_RF."""
import os, sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, KeepTogether
from PIL import Image as PI

OUT = sys.argv[1]
W = letter[0] - 1.6 * inch
ss = getSampleStyleSheet()
B = ParagraphStyle("B", parent=ss["BodyText"], fontSize=10, leading=14, spaceAfter=6)
H1 = ParagraphStyle("H1", parent=ss["Heading1"], keepWithNext=1, fontSize=15, spaceBefore=10, spaceAfter=6, textColor=colors.HexColor("#1f3b5c"))
H2 = ParagraphStyle("H2", parent=ss["Heading2"], keepWithNext=1, fontSize=11.5, spaceBefore=6, spaceAfter=4, textColor=colors.HexColor("#1f3b5c"))
CAP = ParagraphStyle("CAP", parent=B, fontSize=8.5, leading=11, textColor=colors.HexColor("#444444"), spaceAfter=10)
MONO = ParagraphStyle("M", parent=B, fontName="Courier", fontSize=9)

def img(path, maxw=W, maxh=8.2 * inch):
    w, h = PI.open(path).size
    s = min(maxw / w, maxh / h)
    return Image(path, width=w * s, height=h * s)

def fig(path, cap, maxh=7.6 * inch):
    return KeepTogether([img(path, W, maxh), Paragraph(cap, CAP)])

def tbl(rows, widths=None, hdr=True, fs=8.5):
    cs = ParagraphStyle("c", parent=B, fontSize=fs, leading=fs + 2.5, spaceAfter=0)
    rows = [[Paragraph(str(c), cs) if (len(str(c)) > 14) else c for c in r] for r in rows]
    t = Table(rows, colWidths=widths, repeatRows=1 if hdr else 0)
    st = [("FONTSIZE", (0, 0), (-1, -1), fs), ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")),
          ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("ALIGN", (1, 0), (-1, -1), "CENTER")]
    if hdr:
        st += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbe9f7")), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")]
    t.setStyle(TableStyle(st))
    return t

SH = "figures/schematics_white/"; DG = "figures/diagrams/"; WV = "figures/waves/"
s = []
s += [Paragraph("EE 5324 VLSI Design II, Project 2", ParagraphStyle("T", parent=H1, fontSize=20, spaceAfter=2)),
      Paragraph("4 word x 4 bit register file with one write port and one read port", ParagraphStyle("T2", parent=B, fontSize=12)),
      Paragraph("Maeesha, UMN ID binte005. TSMC N16ADFP, HSPICE, TTMacro_MOS_MOSCAP corner, 70 C, VDD 0.8 V.", B), Spacer(1, 6)]
s += [Paragraph("Summary of results", H2),
      tbl([["Item", "Result"],
           ["Function", "All read, write and concurrent cases pass (maximum error 0.077 V at 40 ps, limit 0.08 V)"],
           ["Minimum clock period", "40 ps, maximum frequency 25 GHz (39 ps fails)"],
           ["Area", "532 transistors, 582 fins (decoders 72 T, array 460 T)"],
           ["Quality metric, fins x T^2", "582 x (40 ps)^2 = 931,200 fin ps^2 (transistors 851,200)"],
           ["Read delay from Clk, RE to Data_out", "fastest 20.15 ps, slowest 25.22 ps"],
           ["Write delay from Clk, WE to bit cell", "fastest 11.97 ps, slowest 16.08 ps"],
           ["Decoder", "36 T, all RVT, minimum size justified by logical effort"]],
          [2.2 * inch, W - 2.2 * inch], fs=9)]
s += [Spacer(1, 8), Paragraph("Architecture in one paragraph", H2),
      Paragraph("The bit cell is a 16 transistor static master slave flip flop. Four cells and a read port form one column (col4x1). "
                "Four columns share one clock gate per word and one registered read word line per word (array4x4). "
                "Two identical 2 to 4 decoders, one for the write address with WE as enable and one for the read address with RE as enable, "
                "drive the word lines. The decoders work on the raw inputs during the cycle and the array samples their outputs at the rising clock edge, "
                "so they are not in the clock to output path. The top cell rf4x4 has the pins RE, WE, Addr_rd, Addr_wr, Data_in, Clk and Data_out.", B)]
s += [fig(DG + "fig_rf4x4_top.png", "Figure 1. Block diagram of the top cell rf4x4 (drawn from the netlist structure).", 3.6 * inch)]
s += [PageBreak(), Paragraph("1. Schematics", H1),
      Paragraph("The Virtuoso snapshots below use a white background. A block diagram of each cell is placed next to its snapshot because the child cells are drawn as symbols and the transistors are small at this zoom. "
                "All transistors are 16 nm channel length with integer fin counts.", B),
      Paragraph("1.1 DFF memory cell (16 transistors)", H2), fig(SH + "shot_01.png", "Figure 2. Schematic of dff.", 3.4 * inch),
      fig(DG + "fig_dff.png", "Figure 3. Block diagram of dff. The master is transparent while CK is low and the slave while CK is high. Feedback inverters are clocked tristates, so the latches are fully static.", 2.6 * inch),
      Paragraph("1.2 4x1 column group (80 transistors, 84 fins)", H2), fig(SH + "shot_02.png", "Figure 4. Schematic of col4x1 using four dff symbols, four read transmission gates, the output inverter and the keeper.", 4.6 * inch),
      fig(DG + "fig_col4x1.png", "Figure 5. Block diagram of col4x1. The data input is inverted once, so the cells store the complement of the data and the output inverter restores it.", 3.4 * inch),
      Paragraph("1.3 4x4 array", H2), fig(SH + "shot_03.png", "Figure 6. Schematic of array4x4.", 4.4 * inch),
      fig(DG + "fig_array4x4.png", "Figure 7. Block diagram of array4x4. Clock gates make the write clocks, read registers sample the decoded read word lines.", 5.0 * inch),
      fig(SH + "shot_07.png", "Figure 8. Schematic of one write clock gate (clkgate, 14 transistors).", 2.2 * inch),
      fig(DG + "fig_clkgate.png", "Figure 9. Block diagram of clkgate. The latch holds the decoded write word line while Clk is high, and the NAND with the inverter makes the gated clock GCK.", 2.2 * inch),
      Paragraph("1.4 2-to-4 decoder (36 transistors, RVT only)", H2), fig(SH + "shot_05.png", "Figure 10. Schematic of dec2to4.", 4.8 * inch),
      fig(SH + "shot_08.png", "Figure 11. One decoder row, NAND3 followed by an inverter that drives the word line.", 3.0 * inch),
      fig(DG + "fig_dec2to4.png", "Figure 12. Block diagram of dec2to4 with the wiring of the select signals.", 3.6 * inch),
      Paragraph("1.5 Top level integration", H2), fig(SH + "shot_06.png", "Figure 13. Schematic of rf4x4 with two decoder symbols and the array symbol.", 4.8 * inch),
      fig(SH + "shot_04.png", "Figure 14. Symbol of the array cell.", 3.6 * inch)]

s += [PageBreak(), Paragraph("2. Decoder design", H1),
      Paragraph("The decoder is a standard 2 to 4 decoder with enable. Two inverters make the complemented address bits. Each output has a NAND3 of EN and one true or complemented bit of each address, followed by an inverter that gives the active high word line. "
                "Every device is RVT (svt) as the assignment requires. The array uses LVT devices, which the assignment allows.", B),
      Paragraph("Sizing by logical effort. A measured 1 fin inverter in this process has tphl 7.3 ps and tplh 8.4 ps, so one n fin and one p fin are about equally strong and the ratio gamma is taken as 1. "
                "The logical effort is 1 for the inverter and (3+1)/(1+1) = 2 for the NAND3. Each word line drives one transmission gate input of 2 fins. "
                "On the address path A, inverter, NAND3, inverter, WL the path logical effort is G = 1 x 2 x 1 = 2, the branching effort is B = 2 because a complemented bit feeds two NAND3 gates, and the electrical effort is H = 2/2 = 1. "
                "The path effort is F = G B H = 4. Four is already the best effort for one stage, and the logic needs three stages, so the stage effort is 4^(1/3) = 1.59, below the optimum of about 4. "
                "Upsizing would only add input capacitance and area. On the enable path EN, NAND3, inverter the effort is F = 2 and the stage effort is 1.41, which leads to the same conclusion. "
                "All gates therefore use one fin per transistor, 36 transistors in total.", B),
      Paragraph("Timing role. Both decoders look at the raw inputs, which are launched 0.25 T after a clock edge, so 0.75 T is available before the array samples the word lines. "
                "The slowest decoder delay is 21.9 ps, and 0.75 T is 30 ps at the minimum period of 40 ps, so the decoder fits inside the cycle. The 40 ps full RF run proves this.", B),
      Paragraph("3. Truth table of the decoder", H1),
      tbl([["EN", "A1", "A0", "WL3", "WL2", "WL1", "WL0"], ["0", "x", "x", "0", "0", "0", "0"], ["1", "0", "0", "0", "0", "0", "1"],
           ["1", "0", "1", "0", "0", "1", "0"], ["1", "1", "0", "0", "1", "0", "0"], ["1", "1", "1", "1", "0", "0", "0"]], [0.7 * inch] * 7, fs=10),
      Spacer(1, 8), Paragraph("4. Decoder waveforms", H1),
      Paragraph("The decoder testbench (tb_dec_v003.sp) steps through the codes 0 1 0 2 0 3 1 2 1 3 2 3 0, which covers all 12 ordered transitions between the four codes. It then holds EN low for every code and toggles EN. "
                "Each word line drives a dff D input as its load. A reference model compares every output with the truth table during the last 20 ps of each 100 ps step. "
                "The maximum error is 6.8e-5 V and the test passes. Input rise time is 17 ps and fall time is 22 ps.", B),
      fig(WV + "wave_dec2to4.png", "Figure 15. Decoder waveforms for all codes and enable.", 3.4 * inch),
      Paragraph("The 31 measured decoder delays from the input 50 percent point to the word line 50 percent point range from 8.5 ps (WL3 falling when EN falls) to 21.9 ps (WL2 rising when the code changes from 1 to 2 and both address bits switch).", B)]

s += [PageBreak(), Paragraph("5. Waveforms proving the functionality of the whole RF", H1),
      Paragraph("The testbench generator holds a reference model of the register file. The expected Data_out and the expected content of all 16 bit cells are generated for every cycle. "
                "An error node takes the largest difference between the actual and expected values over all outputs and all cell nodes in a 2 ps window just before the next rising edge. "
                "The measure maxerr_dout and maxerr_cell must both stay below 0.08 V, which is 10 percent of VDD. Inputs are launched 0.25 T after the rising edge with 17 ps rise and 22 ps fall times. Data_out has a 1 fF load per bit.", B),
      Paragraph("The 35 cycle sequence covers the following conditions.", B),
      tbl([["Condition", "Where in the sequence"],
           ["Write all zeros, all ones and alternating data into every word, then read back all four", "first part of the sequence"],
           ["RE = 0 while writing, Data_out must hold its old value", "write of word 0, and a write of the last read word"],
           ["Write and read in the same cycle at different addresses, back to back", "w1/w0, w2/w1, w3/w2"],
           ["WE = 0 with a write address and data present, nothing may change", "word 0 and word 1 checks"],
           ["RE = 0 and WE = 0 idle, all data must hold", "idle cycles"],
           ["Write and read of the same word in the same cycle (read through, new data appears)", "several words, both 0 to 1 and 1 to 0"],
           ["Every word read back after the writes, other words unchanged", "all 16 cell nodes are checked every cycle"]],
          [4.1 * inch, W - 4.1 * inch], fs=8.5),
      Spacer(1, 6),
      Paragraph("Result at 100 ps period: maxerr_dout = 8.9e-6 V, maxerr_cell = 1.0e-4 V, pass. The same sequence also passes at 40 ps (Section 8).", B),
      fig(WV + "wave_rf_func_io.png", "Figure 16. Inputs and outputs of the full RF test (rf4x4 including both decoders), 100 ps period.", 7.0 * inch),
      fig(WV + "wave_rf_func_cells.png", "Figure 17. Stored cell nodes of all 16 bit cells over the same test. The cells hold the complement of the data. Only the addressed word changes, and only when WE is high.", 6.0 * inch)]

s += [PageBreak(), Paragraph("6. Fastest and slowest corner cases", H1),
      Paragraph("All delays are measured from the Clk 50 percent rising edge, which is the edge where RE and WE are sampled, to the 50 percent point of the output. "
                "The decoder is not in this path because the address and enable are decoded during the previous part of the cycle.", B),
      tbl([["Path", "Case", "Delay"],
           ["Read, RE to Data_out", "Fastest. Read w3 (0101) after w2 (1010), Data_out[0] rising, cycle 40", "20.15 ps"],
           ["", "Normal read, Data_out rising", "20.15 to 20.44 ps"],
           ["", "Normal read, Data_out falling", "20.61 to 21.48 ps"],
           ["", "Read through (same word written and read), rising", "22.83 to 23.03 ps"],
           ["", "Slowest. Concurrent write of w3 with 0000 and read of w3, Data_out[2] falling, cycle 54", "25.22 ps"],
           ["Write, WE to bit cell", "Fastest. Write w2 with 1010, bit 1 rising at the cell node, cycle 33", "11.97 ps"],
           ["", "Data 0 to 1 at the cell node", "11.97 to 14.24 ps"],
           ["", "Data 1 to 0 at the cell node", "14.00 to 16.08 ps"],
           ["", "Slowest. Write w3 with 0000, bit 3 falling at the cell node, cycle 54", "16.08 ps"]],
          [1.5 * inch, W - 3.0 * inch, 1.5 * inch], fs=8.5),
      Spacer(1, 6),
      Paragraph("The read through case is slowest because the data first has to be written into the cell, and the open read transmission gate then passes the new value to the read bit line. "
                "The data direction decides between fast and slow. The spread over address and bit position for the same transition type is below 1 ps. "
                "The slowest path (concurrent write and read of the same word) sets the minimum period. At 40 ps the worst Data_out delay is 25.8 ps after the Clk 50 percent point, which leaves 5.7 ps before the next edge. "
                "The fastest paths matter for hold. At 40 ps the earliest changes of the decoded read word line (20.5 ps), write word line (21.7 ps) and cell data input (22.1 ps) arrive 12 to 15 ps after the sampling edges, so the hold margin is positive.", B),
      Paragraph("7. RE to output and WE to bit cell delays for all corner cases", H1),
      Paragraph("The delay testbench (tb_rf_delay_v005.sp, 100 ps period, 60 cycles) reads every ordered address pair with all four bits switching in both directions, with alternating data, "
                "with read through of every word in both directions and with a read after an idle cycle with RE low. It gives 140 read measurements and 40 write measurements. "
                "Figure 18 overlays every transition aligned to the Clk 50 percent edge. The fastest and slowest curves are highlighted.", B),
      fig(WV + "wave_rf_delays.png", "Figure 18. Left, all Data_out transitions after the clock edge (RE to output). Right, all bit cell node transitions (WE to bit cell). The delays recomputed from the waveform files match the measured values.", 3.4 * inch)]

s += [PageBreak(), Paragraph("8. Area and maximum operating frequency", H1),
      tbl([["Cell", "Transistors", "Fins"], ["dff", "16", "16"], ["col4x1", "80", "84"], ["array4x4", "460", "510"], ["dec2to4", "36", "36"], ["rf4x4 total (array and two decoders)", "532", "582"]],
          [3.0 * inch, 1.3 * inch, 1.3 * inch], fs=9),
      Spacer(1, 4),
      Paragraph("array4x4 is four col4x1 (320 T), four clock gates (56 T), the Clk inverter (2 T), five read registers (80 T) and the RE complement inverter (2 T). "
                "The array and bit cells use 460 LVT transistors and the two decoders use 72 RVT transistors.", B),
      Paragraph("Maximum frequency. The full functional sequence was generated and simulated at several periods. A period passes when every sampled Data_out and every bit cell is within 0.08 V of the expected value just before the next rising edge. "
                "With 17 ps rise and 22 ps fall times the shortest clock that can be built is 39 ps.", B),
      tbl([["Period", "Max error Data_out", "Max error bit cell", "Result"], ["100 ps", "9e-6 V", "1e-4 V", "pass"], ["41 ps", "0.035 V", "0.040 V", "pass"],
           ["40 ps", "0.077 V", "0.044 V", "pass"], ["39 ps", "0.167 V", "0.048 V", "fail"]], [1.2 * inch, 1.6 * inch, 1.6 * inch, 1.0 * inch], fs=9),
      Spacer(1, 4),
      Paragraph("The minimum period is 40 ps, so the maximum operating frequency is 25 GHz. The margin to the 0.08 V limit at 40 ps is small (0.003 V). A period of 41 ps gives a 2x margin on the error.", B),
      fig(WV + "wave_rf_fmax40.png", "Figure 19. Full functional sequence at 40 ps period (25 GHz). The outputs follow the expected data.", 5.4 * inch),
      Paragraph("Quality metric. Area divided by frequency squared is proportional to area times T squared. With fins as area, 582 x (40 ps)^2 = 931,200 fin ps^2. With transistors as area, 532 x 1600 = 851,200 transistor ps^2. "
                "The design history shows the progress. rf_v001 had 472 T at about 75 ps (2.66e6), rf_v002 had 540 T at 51 ps (1.40e6), rf_v003 had 540 T at 40 ps (0.864e6) and the final rf_v004 has 532 T at 40 ps (0.851e6).", B),
      Paragraph("9. Directory path of the final design library", H1),
      Paragraph("/home/binte005/EE5324_STDCELL/virtuoso/P2RF_v003", MONO),
      Paragraph("The library P2RF_v003 holds the cells dff, col4x1, clkgate, array4x4, dec2to4 and rf4x4, each with a schematic and a symbol. All instances point to cells in this library only. "
                "The netlist used for the simulations is simulation/rf_v004.sp in the submission folder.", B),
      Paragraph("Submission contents", H2),
      Paragraph("binte005_Project2 contains this report, the library P2RF_v003, the simulation folder with the netlist and the four testbenches, and README.txt.", B)]

SimpleDocTemplate(OUT, pagesize=letter, leftMargin=0.8 * inch, rightMargin=0.8 * inch, topMargin=0.7 * inch, bottomMargin=0.7 * inch,
                  title="EE 5324 Project 2 report, binte005").build(s)
print("ok", OUT)
