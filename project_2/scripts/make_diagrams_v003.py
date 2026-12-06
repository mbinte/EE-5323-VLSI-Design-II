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
    fig, ax = canvas(13.5, 7.4, "rf4x4, top level")
    box(ax, 6.0, 9.3, 3.8, 3.2, "dec2to4\nwrite decoder\n(36 T, RVT)\nEN = WE\nA = Addr_wr[1:0]", GREEN, 10, True)
    box(ax, 6.0, 4.6, 3.8, 3.2, "dec2to4\nread decoder\n(36 T, RVT)\nEN = RE\nA = Addr_rd[1:0]", GREEN, 10, True)
    box(ax, 13.2, 1.2, 10.6, 12.0, "", BLUE, 10)
    ax.text(18.5, 12.5, "array4x4  (460 T, LVT)", ha="center", fontsize=12, fontweight="bold")
    box(ax, 14.0, 9.6, 3.6, 2.2, "4 write clock gates\n(clkgate x4)", ORANGE, 10)
    box(ax, 14.0, 5.6, 3.6, 2.6, "5 read registers\n(dff x5)\n4 word lines + RE", ORANGE, 10)
    box(ax, 19.4, 2.6, 3.8, 8.4, "4 columns\ncol4x1 x4\n\n16 dff bit cells\n16 read gates\n4 keepers\n4 output inverters", ORANGE, 10)
    for y, n in [(11.9, "Addr_wr[1:0]"), (10.6, "WE"), (7.2, "Addr_rd[1:0]"), (5.9, "RE")]:
        arrow(ax, (0.2, y), (6.0, y), n, 9.5)
    arrow(ax, (9.8, 10.9), (14.0, 10.7), "WWL[3:0]", 9.5)
    arrow(ax, (9.8, 6.2), (14.0, 7.0), "RWL[3:0]", 9.5)
    line(ax, [(1.6, 5.9), (1.6, 3.9), (13.0, 3.9)]); dot(ax, (1.6, 5.9))
    line(ax, [(13.0, 3.9), (13.0, 5.9)]); arrow(ax, (13.0, 5.9), (14.0, 5.9), None)
    ax.text(7.2, 3.97, "RE (also sampled by a register at the rising edge)", fontsize=8.5, va="bottom", ha="center")
    arrow(ax, (0.2, 2.5), (13.2, 2.5), "Clk  (to every clock gate and every register)", 9.5)
    arrow(ax, (0.2, 1.6), (21.3, 1.6), None); ax.text(7.0, 1.67, "Data_in[3:0]  (one bit per column)", fontsize=9.5, va="bottom", ha="center")
    arrow(ax, (21.3, 1.6), (21.3, 2.6), None)
    arrow(ax, (17.6, 10.7), (19.4, 10.0), "GCK[3:0]", 8.5, side="above")
    arrow(ax, (17.6, 6.9), (19.4, 7.8), "RWL, RWLB", 8.5, side="below", dy=0.5)
    arrow(ax, (23.8, 6.8), (26.2, 6.8), "Data_out[3:0]", 10)
    ax.text(0.2, 0.3, "VDD and VSS go to every block and are not drawn.", fontsize=8.5, color="#555555")
    ax.set_xlim(-0.3, 27.4); ax.set_ylim(-0.2, 13.8)
    fig.savefig(os.path.join(OUT, "fig_rf4x4_top.png"), dpi=200, facecolor="white", bbox_inches="tight"); plt.close(fig)

# 2. array --------------------------------------------------------------------
def array():
    fig, ax = canvas(14, 10, "array4x4, inside the array")
    arrow(ax, (0.2, 19.2), (1.6, 19.2), "Clk", 9.5)
    box(ax, 1.6, 18.6, 2.6, 1.2, "inverter (2 fins)", GRAY, 9)
    arrow(ax, (4.2, 19.2), (5.4, 19.2), "ClkB", 9.5)
    ax.text(6.0, 19.2, "Clk and ClkB go to every clock gate and every register", fontsize=8.5, va="center", color="#444444")
    ax.text(0.2, 17.9, "Write path", fontsize=11, fontweight="bold")
    for k in range(4):
        y = 16.4 - k * 1.5
        box(ax, 4.0, y, 6.4, 1.1, f"clkgate {k}  (GCK{k}, GCKB{k})", ORANGE, 9)
        arrow(ax, (0.6, y + 0.55), (4.0, y + 0.55), f"WWL{k}", 9, dy=0.05)
        arrow(ax, (10.4, y + 0.55), (11.4, y + 0.55), None)
    line(ax, [(11.4, 16.95), (11.4, 11.45)], lw=2.4)
    ax.text(11.6, 12.4, "GCK[3:0], GCKB[3:0]", fontsize=8.5, va="center")
    ax.text(0.2, 9.9, "Read path", fontsize=11, fontweight="bold")
    for k in range(4):
        y = 8.4 - k * 1.5
        box(ax, 4.0, y, 6.4, 1.1, f"read register {k}  (RWL{k}, RWLB{k})", ORANGE, 9)
        arrow(ax, (0.6, y + 0.55), (4.0, y + 0.55), f"RWL{k}", 9, dy=0.05)
        arrow(ax, (10.4, y + 0.55), (11.4, y + 0.55), None)
    box(ax, 4.0, 2.4, 6.4, 1.1, "RE register  (REQ)", ORANGE, 9)
    arrow(ax, (0.6, 2.95), (4.0, 2.95), "RE", 9, dy=0.05)
    arrow(ax, (10.4, 2.95), (11.4, 2.95), None)
    box(ax, 4.0, 0.7, 3.6, 0.9, "inverter (REQB)", GRAY, 8.8)
    line(ax, [(10.9, 2.95), (10.9, 1.15), (7.6, 1.15)]); dot(ax, (10.9, 2.95))
    line(ax, [(11.4, 8.95), (11.4, 2.95)], lw=2.4)
    ax.text(11.6, 4.4, "RWL, RWLB, REQ, REQB", fontsize=8.5, va="center")
    # columns container
    ax.add_patch(FancyBboxPatch((14.4, 2.4), 12.9, 14.6, boxstyle="round,pad=0.02,rounding_size=0.2", fc="#f3f8fd", ec=EDGE, ls="--", lw=1.1))
    ax.text(20.8, 16.4, "4 columns, col4x1 x4", ha="center", fontsize=10.5, fontweight="bold")
    for b in range(4):
        x = 15.0 + b * 3.1
        box(ax, x, 4.2, 2.7, 10.4, f"col4x1\nbit {3 - b}\n\n4 dff cells\n4 read gates\nkeeper\noutput\ninverter", BLUE, 9.5)
        arrow(ax, (x + 1.35, 19.0), (x + 1.35, 14.6), None)
        ax.text(x + 1.5, 17.9, f"Data_in[{3 - b}]", fontsize=8.5, ha="left")
        arrow(ax, (x + 1.35, 4.2), (x + 1.35, 1.2), None)
        ax.text(x + 1.5, 2.0, f"Data_out[{3 - b}]", fontsize=8.5, ha="left")
    arrow(ax, (11.4, 14.2), (14.4, 14.2), None, lw=2.4)
    arrow(ax, (11.4, 6.0), (14.4, 6.0), None, lw=2.4)
    ax.text(12.9, 14.45, "to all columns", fontsize=8, ha="center", va="bottom", color="#444444")
    ax.text(12.9, 6.25, "to all columns", fontsize=8, ha="center", va="bottom", color="#444444")
    ax.set_xlim(-0.4, 27.8); ax.set_ylim(0.2, 20.6)
    fig.savefig(os.path.join(OUT, "fig_array4x4.png"), dpi=200, facecolor="white", bbox_inches="tight"); plt.close(fig)

# 3. column ---------------------------------------------------------------------
def column():
    fig, ax = canvas(14, 7.6, "col4x1, one bit of the four words")
    ys = [12.4 - k * 3.2 - 7.3 for k in range(4)]
    box(ax, 0.6, 6.0, 2.4, 1.6, "inverter\n(1 fin)", GRAY, 9.5)
    arrow(ax, (-1.2, 6.8), (0.6, 6.8), "Data_in", 9.5)
    line(ax, [(3.0, 6.8), (5.0, 6.8)]); ax.text(3.1, 6.95, "dib", fontsize=9.5)
    ax.text(3.1, 6.2, "(not Data_in)", fontsize=8, color="#444444")
    line(ax, [(5.0, 6.8), (5.0, ys[3])], lw=1.8)
    for k in range(4):
        y = ys[k]
        box(ax, 6.4, y - 1.1, 3.6, 2.2, f"dff cell {k}\nD = dib\nCK = GCK{k}", ORANGE, 9.5)
        arrow(ax, (5.0, y), (6.4, y), None); dot(ax, (5.0, y))
        arrow(ax, (10.0, y), (11.4, y), f"q{k}", 8.5, dy=0.04)
        box(ax, 11.4, y - 0.6, 2.2, 1.2, "TG", GRAY, 9.5)
        ax.text(12.5, y + 0.75, f"RWL{k} / RWLB{k}", fontsize=7.8, ha="center", color="#444444")
        line(ax, [(13.6, y), (15.0, y)]); dot(ax, (15.0, y))
    line(ax, [(15.0, ys[0]), (15.0, ys[3])], lw=1.8)
    ym = (ys[0] + ys[3]) / 2
    ax.text(14.7, ym + 1.4, "RBL", fontsize=9.5, rotation=90, va="center", ha="right")
    box(ax, 16.4, ym - 0.7, 2.2, 1.4, "inverter\n(3 fins)", GRAY, 9.2)
    arrow(ax, (15.0, ym), (16.4, ym), None); dot(ax, (15.0, ym))
    line(ax, [(18.6, ym), (21.0, ym)]); arrow(ax, (20.0, ym), (21.4, ym), "Data_out", 9.5, dy=0.15)
    ky = ys[3] - 1.0
    box(ax, 16.4, ky - 0.7, 2.2, 1.4, "keeper\n(clocked inv)", GRAY, 8.8)
    line(ax, [(19.6, ym), (19.6, ky)]); dot(ax, (19.6, ym))
    arrow(ax, (19.6, ky), (18.6, ky), None)
    line(ax, [(16.4, ky), (15.0, ky), (15.0, ys[3])])
    ax.text(17.5, ky - 1.1, "on when REQ = 0, holds RBL", fontsize=8, ha="center", color="#444444")
    ax.set_xlim(-1.6, 22.5); ax.set_ylim(ky - 2.0, 8.4)
    fig.savefig(os.path.join(OUT, "fig_col4x1.png"), dpi=200, facecolor="white", bbox_inches="tight"); plt.close(fig)

# 4. dff ---------------------------------------------------------------------
def dff():
    fig, ax = canvas(14, 5.6, "dff, positive-edge master-slave flip-flop (16 transistors)")
    ax.add_patch(FancyBboxPatch((1.6, 1.0), 11.0, 8.2, boxstyle="round,pad=0.02,rounding_size=0.2", fc="#f3f8fd", ec=EDGE, ls="--", lw=1.1))
    ax.add_patch(FancyBboxPatch((13.2, 1.0), 11.6, 8.2, boxstyle="round,pad=0.02,rounding_size=0.2", fc="#fdf6ee", ec=EDGE, ls="--", lw=1.1))
    ax.text(7.1, 8.6, "master latch  (transparent while CK = 0)", ha="center", fontsize=10, fontweight="bold")
    ax.text(19.0, 8.6, "slave latch  (transparent while CK = 1)", ha="center", fontsize=10, fontweight="bold")
    box(ax, 2.2, 4.2, 2.4, 1.6, "TG\n2 T", GRAY, 10)
    box(ax, 6.2, 4.2, 2.4, 1.6, "inverter\n2 T", GRAY, 10)
    box(ax, 6.0, 1.6, 2.8, 1.6, "clocked inv\n4 T", GRAY, 10)
    box(ax, 14.0, 4.2, 2.4, 1.6, "TG\n2 T", GRAY, 10)
    box(ax, 18.0, 4.2, 2.4, 1.6, "inverter\n2 T", GRAY, 10)
    box(ax, 17.8, 1.6, 2.8, 1.6, "clocked inv\n4 T", GRAY, 10)
    arrow(ax, (-0.2, 5.0), (2.2, 5.0), "D", 11)
    arrow(ax, (4.6, 5.0), (6.2, 5.0), "m1", 10, dy=0.08)
    arrow(ax, (8.6, 5.0), (14.0, 5.0), "m2", 10, dy=0.08)
    arrow(ax, (16.4, 5.0), (18.0, 5.0), "QB", 10, dy=0.08)
    arrow(ax, (20.4, 5.0), (23.6, 5.0), "Q", 11, dy=0.08)
    # master feedback: m2 -> clocked inv -> m1
    line(ax, [(9.6, 5.0), (9.6, 2.4), (8.8, 2.4)]); dot(ax, (9.6, 5.0))
    line(ax, [(6.0, 2.4), (5.2, 2.4)]); ax.annotate("", xy=(5.2, 4.95), xytext=(5.2, 2.4), arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1.3)); dot(ax, (5.2, 5.0))
    # slave feedback: Q -> clocked inv -> QB
    line(ax, [(21.6, 5.0), (21.6, 2.4), (20.6, 2.4)]); dot(ax, (21.6, 5.0))
    line(ax, [(17.8, 2.4), (17.0, 2.4)]); ax.annotate("", xy=(17.0, 4.95), xytext=(17.0, 2.4), arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1.3)); dot(ax, (17.0, 5.0))
    ax.text(7.4, 0.3, "feedback holds m1 when CK = 1", ha="center", fontsize=8.5, color="#444444")
    ax.text(19.3, 0.3, "feedback holds QB when CK = 0", ha="center", fontsize=8.5, color="#444444")
    ax.text(13.0, 9.9, "Pins  D  CK  CKB  Q  QB  VDD  VSS.   QB is the slave storage node, the complement of Q.", ha="center", fontsize=9)
    ax.set_xlim(-1.4, 25.4); ax.set_ylim(-0.4, 10.6)
    fig.savefig(os.path.join(OUT, "fig_dff.png"), dpi=200, facecolor="white", bbox_inches="tight"); plt.close(fig)

# 5. clock gate -----------------------------------------------------------------
def clkgate():
    fig, ax = canvas(13, 4.6, "clkgate, write clock gate of one word (14 transistors)")
    box(ax, 2.4, 4.0, 2.6, 1.6, "TG latch\n2 T\ntransparent\nwhile Clk = 0", GRAY, 9)
    box(ax, 6.4, 4.0, 2.2, 1.6, "inverter\n2 T", GRAY, 9.5)
    box(ax, 6.2, 1.4, 2.6, 1.6, "clocked inv\n4 T", GRAY, 9.5)
    box(ax, 11.4, 4.0, 2.4, 1.6, "NAND2\n4 T", GRAY, 9.5)
    box(ax, 15.0, 4.0, 2.2, 1.6, "inverter\n2 T", GRAY, 9.5)
    arrow(ax, (0.0, 4.8), (2.4, 4.8), "WWL", 11)
    arrow(ax, (5.0, 4.8), (6.4, 4.8), "en", 9.5, dy=0.08)
    line(ax, [(8.6, 4.8), (9.8, 4.8)]); ax.text(8.8, 4.95, "enb", fontsize=9.5)
    # latch feedback: enb -> clocked inv -> en
    line(ax, [(9.8, 4.8), (9.8, 2.2), (8.8, 2.2)]); dot(ax, (9.8, 4.8))
    line(ax, [(6.2, 2.2), (5.7, 2.2)]); ax.annotate("", xy=(5.7, 4.75), xytext=(5.7, 2.2), arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1.3)); dot(ax, (5.7, 4.8))
    # en to NAND input 1 over the top
    line(ax, [(5.7, 4.8), (5.7, 6.6), (10.8, 6.6), (10.8, 5.3)]); arrow(ax, (10.8, 5.3), (11.4, 5.3), None)
    ax.text(8.2, 6.7, "en", fontsize=9.5, ha="center")
    # Clk to NAND input 2 from below
    line(ax, [(10.8, 3.0), (10.8, 4.3)]); arrow(ax, (10.8, 4.3), (11.4, 4.3), None)
    ax.text(10.8, 2.7, "Clk", fontsize=10, ha="center", va="top")
    line(ax, [(9.8, 4.8), (9.8, 4.8)])
    arrow(ax, (13.8, 4.8), (15.0, 4.8), "GCKB", 10, dy=0.08)
    arrow(ax, (17.2, 4.8), (19.4, 4.8), "GCK", 11)
    ax.text(9.0, 0.5, "Clk and ClkB also clock the latch and the feedback inverter", fontsize=8.5, color="#444444", ha="center")
    ax.set_xlim(-1.0, 20.0); ax.set_ylim(0.0, 7.6)
    fig.savefig(os.path.join(OUT, "fig_clkgate.png"), dpi=200, facecolor="white", bbox_inches="tight"); plt.close(fig)

# 6. decoder --------------------------------------------------------------------
def decoder():
    fig, ax = canvas(13, 6.8, "dec2to4, 2-to-4 decoder with enable, RVT devices only (36 transistors)")
    rails = {"A1": 5.2, "A1B": 5.8, "A0": 6.4, "A0B": 7.0, "EN": 7.6}
    top, bot = 12.2, 1.2
    for n, x in rails.items():
        line(ax, [(x, top), (x, bot)], lw=1.4)
        ax.text(x, top + 0.15, n, fontsize=8.5, ha="center", va="bottom")
    # inverters and inputs
    box(ax, 2.4, 10.6, 1.8, 1.0, "inv", GRAY, 9.5)
    box(ax, 2.4, 8.4, 1.8, 1.0, "inv", GRAY, 9.5)
    line(ax, [(0.0, 11.1), (5.2, 11.1)]); ax.text(0.1, 11.25, "A1", fontsize=10); dot(ax, (1.2, 11.1)); dot(ax, (5.2, 11.1))
    line(ax, [(1.2, 11.1), (1.2, 11.1)]); line(ax, [(1.2, 11.1), (1.2, 12.5)], lw=0)
    arrow(ax, (1.2, 11.1), (2.4, 11.1), None) if False else None
    ax.annotate("", xy=(2.4, 10.6 + 0.2), xytext=(1.2, 11.1), arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1.2)) if False else None
    line(ax, [(4.2, 11.1)]);
    # A1 inverter drawn off the line
    line(ax, [(1.2, 11.1), (1.2, 10.9), (2.4, 10.9)]); 
    line(ax, [(4.2, 10.9), (5.8, 10.9)]); dot(ax, (5.8, 10.9))
    line(ax, [(0.0, 9.0), (6.4, 9.0)]); ax.text(0.1, 9.15, "A0", fontsize=10); dot(ax, (1.2, 9.0)); dot(ax, (6.4, 9.0))
    line(ax, [(1.2, 9.0), (1.2, 8.8), (2.4, 8.8)])
    line(ax, [(4.2, 8.8), (7.0, 8.8)]); dot(ax, (7.0, 8.8))
    line(ax, [(0.0, 7.4), (7.6, 7.4)]); ax.text(0.1, 7.55, "EN", fontsize=10); dot(ax, (7.6, 7.4))
    sel = [("EN", "A1B", "A0B"), ("EN", "A1B", "A0"), ("EN", "A1", "A0B"), ("EN", "A1", "A0")]
    for k in range(4):
        y = 5.8 - k * 1.5
        box(ax, 9.2, y, 3.0, 1.1, f"NAND3  (6 T)", GRAY, 9)
        for j, nm in enumerate(sel[k]):
            yy = y + 0.2 + j * 0.35
            line(ax, [(rails[nm], yy), (9.2, yy)], lw=1.1); dot(ax, (rails[nm], yy))
        box(ax, 13.4, y + 0.05, 1.6, 1.0, "inv", GRAY, 9.5)
        arrow(ax, (12.2, y + 0.55), (13.4, y + 0.55), None)
        ax.text(12.8, y + 0.65, f"WLB{k}", fontsize=7.5, ha="center", va="bottom")
        arrow(ax, (15.0, y + 0.55), (17.0, y + 0.55), f"WL{k}", 10.5)
    ax.text(0.0, 13.4, "A1 = 0 and A0 = 0 selects WL0, A1 = 1 and A0 = 1 selects WL3. EN = 0 forces every WL to 0.", fontsize=9)
    ax.set_xlim(-0.8, 17.8); ax.set_ylim(0.6, 13.9)
    fig.savefig(os.path.join(OUT, "fig_dec2to4.png"), dpi=200, facecolor="white", bbox_inches="tight"); plt.close(fig)

for f in (top, array, column, dff, clkgate, decoder):
    f()
print("done")
