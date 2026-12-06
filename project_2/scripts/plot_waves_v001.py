"""Waveform figures for Project 2 from the HSPICE .tr0 files. White background."""
import sys, os, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from tr0parse_v002 import read_tr0

RUNS = sys.argv[1]       # infra/runs/manual
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
RUN = {"dec": "20261206_081833_sim", "func": "20261206_081837_sim", "delay": "20261206_081855_sim", "fmax": "20261206_081922_sim"}
VDD = 0.8
C = ["#1f5fa8", "#d1495b", "#2e8b57", "#d98a1f"]
plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25})

def load(k):
    n, a = read_tr0(os.path.join(RUNS, RUN[k], "out.tr0"))
    d = {nm.replace("v(", "").rstrip(")"): a[:, i] for i, nm in enumerate(n)}
    d["t"] = a[:, 0] * 1e12
    return d

def cross(t, v, lvl, rising, t0, t1):
    m = (t >= t0) & (t <= t1)
    tt, vv = t[m], v[m]
    for i in range(len(tt) - 1):
        a, b = vv[i], vv[i + 1]
        if (rising and a < lvl <= b) or ((not rising) and a > lvl >= b):
            return tt[i] + (lvl - a) / (b - a) * (tt[i + 1] - tt[i])
    return None

def digital(ax, t, sigs, labels, colors=None, gap=1.4):
    for i, (s, l) in enumerate(zip(sigs, labels)):
        off = (len(sigs) - 1 - i) * gap
        ax.plot(t, s / VDD + off, lw=1.0, color=(colors[i] if colors else "#222222"))
    ax.set_yticks([(len(sigs) - 1 - i) * gap + 0.5 for i in range(len(sigs))]); ax.set_yticklabels(labels)
    ax.grid(axis="y", alpha=0)

# 1 decoder -----------------------------------------------------------
d = load("dec")
fig, ax = plt.subplots(figsize=(11, 4.6))
digital(ax, d["t"], [d["en"], d["a1"], d["a0"], d["wl0"], d["wl1"], d["wl2"], d["wl3"]],
        ["EN", "A1", "A0", "WL0", "WL1", "WL2", "WL3"], ["#555555"] * 3 + C)
ax.set_xlabel("time (ps)"); ax.set_title("dec2to4 alone: all address codes and enable, outputs follow the one-hot decode")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "wave_dec2to4.png"), dpi=200); plt.close(fig)

# 2 functional ----------------------------------------------------------
d = load("func"); t = d["t"]
fig, axs = plt.subplots(3, 1, figsize=(12, 9.5), sharex=True, gridspec_kw={"height_ratios": [4, 3, 4]})
digital(axs[0], t, [d["clk"], d["we"], d["re"], d["addr_wr[1]"], d["addr_wr[0]"], d["addr_rd[1]"], d["addr_rd[0]"]],
        ["Clk", "WE", "RE", "Addr_wr[1]", "Addr_wr[0]", "Addr_rd[1]", "Addr_rd[0]"], ["#222222"] * 7)
axs[0].set_title("Register file functional test at 100 ps period: inputs")
digital(axs[1], t, [d[f"data_in[{b}]"] for b in (3, 2, 1, 0)], [f"Data_in[{b}]" for b in (3, 2, 1, 0)], C)
digital(axs[2], t, [d[f"data_out[{b}]"] for b in (3, 2, 1, 0)], [f"Data_out[{b}]" for b in (3, 2, 1, 0)], C)
axs[2].set_title("Outputs (registered read, one cycle after the address)")
axs[2].set_xlabel("time (ps)")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "wave_rf_func_io.png"), dpi=200); plt.close(fig)

fig, axs = plt.subplots(4, 1, figsize=(12, 9), sharex=True)
for w in range(4):
    digital(axs[w], t, [d[f"xrf.xarr.xcol{b}.q{w}"] for b in (3, 2, 1, 0)], [f"w{w} bit{b}" for b in (3, 2, 1, 0)], C, gap=1.3)
    axs[w].set_title(f"Stored cell nodes of word {w}", fontsize=9, loc="left")
axs[3].set_xlabel("time (ps)")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "wave_rf_func_cells.png"), dpi=200); plt.close(fig)

# 3 delays (overlay aligned to the Clk 50 % rising edge) ----------------------
def delays(d, tmin):
    t = d["t"]; clk = d["clk"]
    edges = []
    k = 0
    while True:
        tc = cross(t, clk, VDD / 2, True, tmin + k * 1.0, t[-1])
        if tc is None: break
        edges.append(tc); tmin = tc + 20; k = 0
    res_o, res_c = [], []
    for e in edges:
        for b in range(4):
            v = d[f"data_out[{b}]"]
            for rising in (True, False):
                x = cross(t, v, VDD / 2, rising, e, e + 35)
                if x is not None: res_o.append((x - e, e, b, rising))
            for w in range(4):
                v = d[f"xrf.xarr.xcol{b}.q{w}"]
                for rising in (True, False):
                    x = cross(t, v, VDD / 2, rising, e, e + 35)
                    if x is not None: res_c.append((x - e, e, b, w, rising))
    return edges, res_o, res_c

d = load("delay"); t = d["t"]
edges, ro, rc = delays(d, 150)
print("delay run Data_out transitions", len(ro), "min", min(r[0] for r in ro), "max", max(r[0] for r in ro))
print("delay run cell transitions", len(rc), "min", min(r[0] for r in rc), "max", max(r[0] for r in rc))
fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
for ax, res, key in ((axs[0], ro, "o"), (axs[1], rc, "c")):
    for r in res:
        e, b = r[1], r[2]
        v = d[f"data_out[{b}]"] if key == "o" else d[f"xrf.xarr.xcol{b}.q{r[3]}"]
        m = (t >= e - 5) & (t <= e + 45)
        ax.plot(t[m] - e, v[m], color="#9bb4d0", lw=0.7)
    lo = min(res, key=lambda r: r[0]); hi = max(res, key=lambda r: r[0])
    for r, col, nm in ((lo, "#2e8b57", "fastest"), (hi, "#d1495b", "slowest")):
        e, b = r[1], r[2]
        v = d[f"data_out[{b}]"] if key == "o" else d[f"xrf.xarr.xcol{b}.q{r[3]}"]
        m = (t >= e - 5) & (t <= e + 45)
        ax.plot(t[m] - e, v[m], color=col, lw=2.0, label=f"{nm}: {r[0]:.2f} ps")
        ax.axvline(r[0], color=col, ls=":", lw=1)
    ax.axhline(VDD / 2, color="#888888", lw=0.8, ls="--"); ax.axvline(0, color="#222222", lw=0.8)
    ax.set_xlabel("time after Clk 50 % rising edge (ps)"); ax.legend(loc="center right", frameon=False)
axs[0].set_ylabel("voltage (V)")
axs[0].set_title("Data_out transitions, all aligned to the clock edge"); axs[1].set_title("Cell storage node transitions (write)")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "wave_rf_delays.png"), dpi=200); plt.close(fig)
json.dump({"out_min": min(r[0] for r in ro), "out_max": max(r[0] for r in ro), "cell_min": min(r[0] for r in rc), "cell_max": max(r[0] for r in rc)},
          open(os.path.join(OUT, "delay_check.json"), "w"))

# 4 fmax at 40 ps ----------------------------------------------------------------
d = load("fmax"); t = d["t"]
fig, axs = plt.subplots(3, 1, figsize=(12, 8), sharex=True)
digital(axs[0], t, [d["clk"], d["we"], d["re"]], ["Clk", "WE", "RE"], ["#222222"] * 3)
axs[0].set_title("Register file at 40 ps clock period (25 GHz), same pattern as the functional test")
digital(axs[1], t, [d[f"data_in[{b}]"] for b in (3, 2, 1, 0)], [f"Data_in[{b}]" for b in (3, 2, 1, 0)], C)
digital(axs[2], t, [d[f"data_out[{b}]"] for b in (3, 2, 1, 0)], [f"Data_out[{b}]" for b in (3, 2, 1, 0)], C)
axs[2].set_xlabel("time (ps)")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "wave_rf_fmax40.png"), dpi=200); plt.close(fig)
print("plots done")
