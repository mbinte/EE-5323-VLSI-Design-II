"""Block diagrams of the 4x4 register file, drawn from the structure of rf_v004.sp. White background."""
import sys, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Polygon

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
BLUE, GREEN, ORANGE, GRAY, RED = "#dbe9f7", "#dcf0dc", "#fde9cf", "#eeeeee", "#f8d9d9"
EDGE = "#33475b"

def canvas(w, h, title):
    fig, ax = plt.subplots(figsize=(w, h), facecolor="white")
    ax.set_xlim(0, w * 2); ax.set_ylim(0, h * 2); ax.axis("off")
    ax.set_title(title, fontsize=14, fontweight="bold", loc="left", pad=10)
    return fig, ax

def box(ax, x, y, w, h, text, fc=BLUE, fs=10, bold=False, ec=EDGE, lw=1.4, dash=False):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec=ec, lw=lw, ls="--" if dash else "-")
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, fontweight="bold" if bold else "normal", linespacing=1.35)

def arrow(ax, p, q, label=None, fs=8.5, color=EDGE, dy=0.14, lw=1.3, side="above", ha="center", style="-|>"):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle=style, color=color, lw=lw, shrinkA=0, shrinkB=0))
    if label:
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        ax.text(mx, my + (dy if side == "above" else -dy), label, ha=ha, va="bottom" if side == "above" else "top", fontsize=fs, color=color)

def line(ax, pts, color=EDGE, lw=1.3):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, lw=lw, solid_capstyle="butt")

def dot(ax, p):
    ax.add_patch(Circle(p, 0.06, fc=EDGE, ec=EDGE))

# 1. top level -------------------------------------------------------------
def top():
    fig, ax = canvas(13, 7.2, "rf4x4, top level")
    ax.text(0.2, 13.5, "Inputs", fontsize=10, fontweight="bold")
    # write decoder and read decoder
    box(ax, 6.0, 9.3, 3.6, 3.2, "dec2to4\nwrite decoder\n(36 T, RVT)\nEN = WE\nA = Addr_wr[1:0]", GREEN, 10, True)
    box(ax, 6.0, 4.6, 3.6, 3.2, "dec2to4\nread decoder\n(36 T, RVT)\nEN = RE\nA = Addr_rd[1:0]", GREEN, 10, True)
    box(ax, 13.2, 1.2, 8.6, 12.0, "", BLUE, 10)
    ax.text(17.5, 12.5, "array4x4  (460 T, LVT)", ha="center", fontsize=12, fontweight="bold")
    box(ax, 14.0, 9.6, 3.4, 2.2, "4 write clock gates\n(clkgate x4)", ORANGE, 10)
    box(ax, 14.0, 6.0, 3.4, 2.2, "5 read registers\n(dff x5)\n4 word lines + RE", ORANGE, 10)
    box(ax, 18.4, 2.6, 3.0, 8.4, "4 columns\ncol4x1 x4\n\n16 dff bit cells\nread gates\nkeepers\noutput inverters", ORANGE, 10)
    # inputs
    ins = [(11.9, "Addr_wr[1:0]"), (10.6, "WE")]
    for y, n in ins:
        arrow(ax, (0.2, y), (6.0, y), n, 9.5)
    for y, n in [(7.2, "Addr_rd[1:0]"), (5.9, "RE")]:
        arrow(ax, (0.2, y), (6.0, y), n, 9.5)
    # decoder outputs to array
    arrow(ax, (9.6, 11.0), (14.0, 10.7), "WWL[3:0]", 9.5)
    arrow(ax, (9.6, 6.2), (14.0, 7.1), "RWL[3:0]", 9.5)
    # RE also to the array register (sampled), Clk to array, Data_in
    line(ax, [(1.6, 5.9), (1.6, 3.9), (13.4, 3.9)]); dot(ax, (1.6, 5.9))
    arrow(ax, (13.4, 3.9), (14.0, 6.2), None)
    ax.text(7.4, 3.97, "RE (sampled by a register at the rising edge)", fontsize=8.5, va="bottom", ha="center")
    arrow(ax, (0.2, 2.4), (13.2, 2.4), "Clk  (goes to every clock gate and every register)", 9.5)
    arrow(ax, (0.2, 1.7), (18.4, 1.7), None); ax.text(7.0, 1.77, "Data_in[3:0]  (one bit per column)", fontsize=9.5, va="bottom", ha="center")
    arrow(ax, (18.4, 1.7), (18.4, 2.6), None)
    arrow(ax, (17.4, 10.7), (18.4, 10.0), "GCK[3:0]", 8.5)
    arrow(ax, (17.4, 7.1), (18.4, 8.2), "RWL, RWLB", 8.5, side="below")
    arrow(ax, (21.8, 6.8), (24.2, 6.8), "Data_out[3:0]", 10)
    ax.text(0.2, 0.3, "VDD and VSS go to every block and are not drawn.", fontsize=8.5, color="#555555")
    fig.savefig(os.path.join(OUT, "fig_rf4x4_top.png"), dpi=200, facecolor="white", bbox_inches="tight"); plt.close(fig)

# 2. array --------------------------------------------------------------------
def array():
    fig, ax = canvas(14, 8.4, "array4x4, inside the array")
    # clock inverter
    box(ax, 0.4, 14.0, 2.4, 1.4, "inverter\n(2 fins)", GRAY, 9.5)
    arrow(ax, (-1.0, 14.7), (0.4, 14.7), "Clk", 9)
    ax.text(3.0, 14.9, "ClkB", fontsize=9)
    arrow(ax, (2.8, 14.7), (3.0, 14.7), None)
    # clock gates
    for k in range(4):
        y = 11.6 - k * 1.9
        box(ax, 4.4, y, 4.0, 1.5, f"clkgate {k}\nGCK{k}, GCKB{k}", ORANGE, 9.5)
        arrow(ax, (1.8, y + 0.75), (4.4, y + 0.75), f"WWL{k}", 8.5, dy=0.06)
        arrow(ax, (8.4, y + 0.75), (10.2, y + 0.75), None)
    ax.text(10.35, 12.6, "GCK[3:0]\nGCKB[3:0]", fontsize=9, va="center")
    # read registers
    for k in range(4):
        y = 11.6 - k * 1.9
        box(ax, 4.4, y - 8.4, 4.0, 1.5, f"read register {k} (dff)\nRWL{k} sampled at Clk rise", ORANGE, 9.0)
        arrow(ax, (1.8, y - 8.4 + 0.75), (4.4, y - 8.4 + 0.75), f"RWL{k}", 8.5, dy=0.06)
    box(ax, 4.4, -1.4, 4.0, 1.5, "RE register (dff)", ORANGE, 9.5)
    arrow(ax, (1.8, -0.65), (4.4, -0.65), "RE", 8.5, dy=0.06)
    box(ax, 9.0, -1.4, 1.8, 1.5, "inv", GRAY, 9)
    arrow(ax, (8.4, -0.65), (9.0, -0.65), "REQ", 8, dy=0.04)
    ax.text(10.9, -0.65, "REQB", fontsize=9, va="center")
    ax.text(10.35, 3.0, "RWL[3:0]\nRWLB[3:0]\nREQ, REQB", fontsize=9, va="center")
    for k in range(4):
        y = 11.6 - k * 1.9
        arrow(ax, (8.4, y - 8.4 + 0.75), (10.2, y - 8.4 + 0.75), None)
    # columns
    for b in range(4):
        x = 14.0 + b * 3.1
        box(ax, x, 1.0, 2.7, 10.4, f"col4x1\nbit {3 - b}\n\n4 dff cells\n4 read gates\nkeeper\noutput\ninverter", BLUE, 9.5)
        arrow(ax, (x + 1.35, 15.2), (x + 1.35, 11.4), f"Data_in[{3 - b}]", 8.5, dy=0.0, side="below", ha="left")
        arrow(ax, (x + 1.35, 1.0), (x + 1.35, -0.8), f"Data_out[{3 - b}]", 8.5, dy=0.0, side="below", ha="left")
    # buses into the columns
    line(ax, [(10.2, 13.0), (13.4, 13.0)], lw=2.2); line(ax, [(10.2, 4.6), (13.4, 4.6)], lw=2.2)
    line(ax, [(10.2, 13.0), (10.2, 10.0)], lw=2.2); line(ax, [(10.2, 4.6), (10.2, 7.8)], lw=2.2)
    arrow(ax, (13.4, 13.0), (14.0, 10.6), None, lw=2.2); arrow(ax, (13.4, 4.6), (14.0, 6.2), None, lw=2.2)
    ax.text(10.0, 15.7, "One word clock and one read select per word, shared by the four columns", fontsize=9, color="#444444")
    ax.set_xlim(-1.5, 28); ax.set_ylim(-2.4, 16.4)
    fig.savefig(os.path.join(OUT, "fig_array4x4.png"), dpi=200, facecolor="white", bbox_inches="tight"); plt.close(fig)

# 3. column ---------------------------------------------------------------------
def column():
    fig, ax = canvas(14, 7.4, "col4x1, one bit of the four words")
    box(ax, 0.6, 6.0, 2.4, 1.6, "inverter\n(1 fin)", GRAY, 9.5)
    arrow(ax, (-1.2, 6.8), (0.6, 6.8), "Data_in", 9.5)
    arrow(ax, (3.0, 6.8), (5.0, 6.8), "dib = not Data_in", 9, dy=0.1)
    line(ax, [(5.0, 6.8), (5.0, 0.8)], lw=1.8)
    for k in range(4):
        y = 11.8 - k * 3.1
        y = 12.4 - k * 3.2
        box(ax, 6.4, y - 8.4, 3.6, 2.2, f"dff cell {k}\nD = dib\nCK = GCK{k}", ORANGE, 9.5)
        arrow(ax, (5.0, y - 7.3), (6.4, y - 7.3), None); dot(ax, (5.0, y - 7.3))
        arrow(ax, (10.0, y - 7.3), (11.4, y - 7.3), f"q{k}", 8.5, dy=0.04)
        box(ax, 11.4, y - 7.9, 2.2, 1.2, "TG", GRAY, 9.5)
        ax.text(12.5, y - 6.55, f"RWL{k} / RWLB{k}", fontsize=7.8, ha="center", color="#444444")
        arrow(ax, (13.6, y - 7.3), (15.0, y - 7.3), None)
        line(ax, [(15.0, y - 7.3), (15.0, 3.6)] if False else [(15.0, y - 7.3)])
    # read bit line
    ys = [12.4 - k * 3.2 - 7.3 for k in range(4)]
    line(ax, [(15.0, ys[0]), (15.0, ys[3])], lw=1.8)
    for yy in ys:
        dot(ax, (15.0, yy))
    ax.text(15.12, (ys[0] + ys[3]) / 2, "RBL", fontsize=9, rotation=90, va="center")
    ax.text(15.12, ys[0] + 0.5, "read bit line", fontsize=8, color="#444444")
    box(ax, 16.4, (ys[0] + ys[3]) / 2 - 0.7, 2.2, 1.4, "inverter\n(3 fins)", GRAY, 9.2)
    arrow(ax, (15.0, (ys[0] + ys[3]) / 2), (16.4, (ys[0] + ys[3]) / 2), None); 
    arrow(ax, (18.6, (ys[0] + ys[3]) / 2), (20.6, (ys[0] + ys[3]) / 2), "Data_out", 9.5)
    box(ax, 16.4, ys[3] - 2.4, 2.2, 1.4, "keeper\n(clocked inv)", GRAY, 8.8)
    line(ax, [(19.6, (ys[0] + ys[3]) / 2), (19.6, ys[3] - 1.7)]); dot(ax, (19.6, (ys[0] + ys[3]) / 2))
    arrow(ax, (19.6, ys[3] - 1.7), (18.6, ys[3] - 1.7), None)
    line(ax, [(16.4, ys[3] - 1.7), (15.0, ys[3] - 1.7), (15.0, ys[3])])
    ax.text(17.5, ys[3] - 2.75, "active when REQ = 0, holds RBL", fontsize=8, ha="center", color="#444444")
    ax.set_xlim(-1.6, 21.5); ax.set_ylim(ys[3] - 3.3, 8.3)
    fig.savefig(os.path.join(OUT, "fig_col4x1.png"), dpi=200, facecolor="white", bbox_inches="tight"); plt.close(fig)

# 4. dff ---------------------------------------------------------------------
def dff():
    fig, ax = canvas(14, 5.6, "dff, positive-edge master-slave flip-flop (16 transistors)")
    ax.add_patch(FancyBboxPatch((1.6, 1.6), 11.0, 7.6, boxstyle="round,pad=0.02,rounding_size=0.2", fc="#f3f8fd", ec=EDGE, ls="--", lw=1.1))
    ax.add_patch(FancyBboxPatch((13.2, 1.6), 11.6, 7.6, boxstyle="round,pad=0.02,rounding_size=0.2", fc="#fdf6ee", ec=EDGE, ls="--", lw=1.1))
    ax.text(7.1, 8.7, "master latch  (transparent while CK = 0)", ha="center", fontsize=10, fontweight="bold")
    ax.text(19.0, 8.7, "slave latch  (transparent while CK = 1)", ha="center", fontsize=10, fontweight="bold")
    box(ax, 2.2, 4.2, 2.4, 1.6, "TG\n2 T", GRAY, 10)
    box(ax, 6.2, 4.2, 2.4, 1.6, "inverter\n2 T", GRAY, 10)
    box(ax, 6.0, 1.9, 2.8, 1.6, "clocked inv\n4 T", GRAY, 10)
    box(ax, 14.0, 4.2, 2.4, 1.6, "TG\n2 T", GRAY, 10)
    box(ax, 18.0, 4.2, 2.4, 1.6, "inverter\n2 T", GRAY, 10)
    box(ax, 17.8, 1.9, 2.8, 1.6, "clocked inv\n4 T", GRAY, 10)
    arrow(ax, (-0.2, 5.0), (2.2, 5.0), "D", 11)
    arrow(ax, (4.6, 5.0), (6.2, 5.0), "m1", 10, dy=0.08)
    arrow(ax, (8.6, 5.0), (14.0, 5.0), "m2", 10, dy=0.08)
    arrow(ax, (16.4, 5.0), (18.0, 5.0), "QB", 10, dy=0.08)
    arrow(ax, (20.4, 5.0), (23.2, 5.0), "Q", 11, dy=0.08)
    line(ax, [(22.0, 5.0), (22.0, 0.9), (21.2, 0.9)]); dot(ax, (22.0, 5.0))
    arrow(ax, (21.2, 0.9), (20.6, 2.6), None, style="-")
    line(ax, [(21.2, 0.9), (20.6, 0.9), (20.6, 1.9)], color="white", lw=0)
    # feedback paths drawn as simple elbows
    line(ax, [(9.6, 5.0), (9.6, 2.7), (8.8, 2.7)]); dot(ax, (9.6, 5.0))
    line(ax, [(6.0, 2.7), (5.2, 2.7), (5.2, 5.0)]); dot(ax, (5.2, 5.0))
    ax.annotate("", xy=(5.2, 4.95), xytext=(5.2, 2.7), arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1.3))
    line(ax, [(21.5, 5.0), (21.5, 2.7), (20.6, 2.7)])
    line(ax, [(17.8, 2.7), (17.0, 2.7), (17.0, 5.0)]); dot(ax, (17.0, 5.0))
    ax.annotate("", xy=(17.0, 4.95), xytext=(17.0, 2.7), arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1.3))
    ax.text(7.4, 1.0, "feedback keeps m1 when CK = 1", ha="center", fontsize=8.5, color="#444444")
    ax.text(19.3, 0.2, "feedback keeps QB when CK = 0", ha="center", fontsize=8.5, color="#444444")
    ax.text(13.0, 9.7, "Pins  D  CK  CKB  Q  QB  VDD  VSS.   QB is the slave storage node, the complement of Q.", ha="center", fontsize=9)
    ax.set_xlim(-1.4, 25.4); ax.set_ylim(-0.6, 10.5)
    fig.savefig(os.path.join(OUT, "fig_dff.png"), dpi=200, facecolor="white", bbox_inches="tight"); plt.close(fig)

# 5. clock gate -----------------------------------------------------------------
def clkgate():
    fig, ax = canvas(13, 4.6, "clkgate, write clock gate of one word (14 transistors)")
    box(ax, 2.4, 4.0, 2.6, 1.6, "TG latch\n2 T\ntransparent\nwhile Clk = 0", GRAY, 9)
    box(ax, 6.4, 4.0, 2.2, 1.6, "inverter\n2 T", GRAY, 9.5)
    box(ax, 6.2, 1.6, 2.6, 1.6, "clocked inv\n4 T", GRAY, 9.5)
    box(ax, 10.4, 4.0, 2.4, 1.6, "NAND2\n4 T", GRAY, 9.5)
    box(ax, 14.2, 4.0, 2.2, 1.6, "inverter\n2 T", GRAY, 9.5)
    arrow(ax, (0.0, 4.8), (2.4, 4.8), "WWL", 11)
    arrow(ax, (5.0, 4.8), (6.4, 4.8), "en", 9.5, dy=0.08)
    arrow(ax, (8.6, 4.8), (9.4, 4.8), None)
    ax.text(9.0, 5.0, "enb", fontsize=9.5)
    arrow(ax, (5.7, 4.8), (5.7, 4.8), None)
    line(ax, [(5.7, 4.8), (5.7, 2.4), (6.2, 2.4)]); dot(ax, (5.7, 4.8))
    line(ax, [(8.8, 2.4), (9.4, 2.4), (9.4, 4.8)]); dot(ax, (9.4, 4.8))
    arrow(ax, (9.0, 4.8), (9.0, 4.8), None)
    arrow(ax, (9.4, 4.8), (9.4, 4.8), None)
    # en goes to the NAND, drawn from the latch output
    line(ax, [(5.7, 4.8), (5.7, 6.4), (10.0, 6.4), (10.0, 5.2)]); arrow(ax, (10.0, 5.2), (10.4, 5.2), None)
    ax.text(7.8, 6.5, "en", fontsize=9.5, ha="center")
    arrow(ax, (12.8, 4.8), (14.2, 4.8), "GCKB", 10, dy=0.08)
    arrow(ax, (16.4, 4.8), (18.6, 4.8), "GCK", 11)
    arrow(ax, (10.0, 7.6), (10.0, 5.6), None); ax.text(10.1, 7.65, "Clk", fontsize=10)
    ax.text(8.5, 0.5, "Clk and ClkB also clock the latch and the feedback inverter", fontsize=8.5, color="#444444", ha="center")
    ax.set_xlim(-1.0, 19.2); ax.set_ylim(0.0, 8.4)
    fig.savefig(os.path.join(OUT, "fig_clkgate.png"), dpi=200, facecolor="white", bbox_inches="tight"); plt.close(fig)

# 6. decoder --------------------------------------------------------------------
def decoder():
    fig, ax = canvas(13, 6.6, "dec2to4, 2-to-4 decoder with enable, RVT devices only (36 transistors)")
    box(ax, 2.2, 10.4, 2.2, 1.2, "inverter", GRAY, 9.5)
    box(ax, 2.2, 8.4, 2.2, 1.2, "inverter", GRAY, 9.5)
    arrow(ax, (0.0, 11.0), (2.2, 11.0), "A1", 10); arrow(ax, (0.0, 9.0), (2.2, 9.0), "A0", 10)
    arrow(ax, (4.4, 11.0), (6.0, 11.0), None); ax.text(4.6, 11.1, "A1B", fontsize=9)
    arrow(ax, (4.4, 9.0), (6.0, 9.0), None); ax.text(4.6, 9.1, "A0B", fontsize=9)
    sel = [("EN", "A1B", "A0B"), ("EN", "A1B", "A0"), ("EN", "A1", "A0B"), ("EN", "A1", "A0")]
    for k in range(4):
        y = 6.6 - k * 1.9
        box(ax, 8.0, y, 3.0, 1.4, f"NAND3  (6 T)\n{' , '.join(sel[k])}", GRAY, 8.8)
        box(ax, 12.4, y + 0.1, 1.8, 1.2, "inv", GRAY, 9.5)
        arrow(ax, (11.0, y + 0.7), (12.4, y + 0.7), None)
        arrow(ax, (14.2, y + 0.7), (16.2, y + 0.7), f"WL{k}", 10.5)
        ax.text(11.7, y + 0.82, f"WLB{k}", fontsize=8, ha="center")
    ax.text(0.0, 12.2, "A1 = 0 and A0 = 0 selects WL0, A1 = 1 and A0 = 1 selects WL3. EN = 0 forces every WL to 0.", fontsize=9)
    ax.set_xlim(-0.8, 17.5); ax.set_ylim(-0.5, 12.9)
    fig.savefig(os.path.join(OUT, "fig_dec2to4.png"), dpi=200, facecolor="white", bbox_inches="tight"); plt.close(fig)

for f in (top, array, column, dff, clkgate, decoder):
    f()
print("done")
