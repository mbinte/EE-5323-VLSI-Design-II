"""Makes waveform versions of the four testbenches. The original testbenches only report numbers.
These copies add a waveform output option and a probe list, nothing else changes. New file names, the originals are not touched.
usage: python3 gen_wave_tbs_v001.py <folder with the original testbenches> <output folder>"""
import os, sys
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
rf_sig = ["Clk", "RE", "WE", "Addr_rd[1]", "Addr_rd[0]", "Addr_wr[1]", "Addr_wr[0]",
          "Data_in[3]", "Data_in[2]", "Data_in[1]", "Data_in[0]", "Data_out[3]", "Data_out[2]", "Data_out[1]", "Data_out[0]"]
rf_sig += [f"xrf.xarr.xcol{b}.q{w}" for b in range(4) for w in range(4)]
dec_sig = ["A1", "A0", "EN", "WL0", "WL1", "WL2", "WL3"]
jobs = {"tb_dec_v003.sp": ("tb_dec_wave_v001.sp", dec_sig),
        "tb_rf_func_v004.sp": ("tb_rf_func_wave_v001.sp", rf_sig),
        "tb_rf_delay_v005.sp": ("tb_rf_delay_wave_v001.sp", rf_sig),
        "tb_rf_fmax_v003.sp": ("tb_rf_fmax_wave_v001.sp", rf_sig)}
for a, (b, sig) in jobs.items():
    lines = open(os.path.join(src, a)).read().split("\n")
    out = []
    for l in lines:
        out.append(l)
        if l.startswith(".option measform"):
            out.append(".option post=1 probe")
        if l.strip() == ".end":
            out.insert(len(out) - 1, ".probe tran " + " ".join(f"v({s})" for s in sig))
    assert any(l.startswith(".probe") for l in out) and any(l.startswith(".option post") for l in out), a
    with open(os.path.join(dst, b), "w") as f:
        f.write("\n".join(out))
    print("wrote", b, len(sig), "probes")
