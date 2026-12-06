"""Generic HSPICE binary .tr0 reader (9601 style). Returns (names, array[nrows, nvars])."""
import struct, re
import numpy as np

def read_tr0(path):
    b = open(path, "rb").read()
    pos = 0
    blocks = []
    while pos + 16 <= len(b):
        h = struct.unpack("<4i", b[pos:pos + 16])
        n = h[3]
        payload = b[pos + 16:pos + 16 + n]
        blocks.append(payload)
        pos += 16 + n + 4
    hdr = blocks[0].decode("latin1")
    # header text: counts then names, ends at $&%#
    txt = hdr
    m = re.match(r"\s*(\d{4})(\d{4})(\d{4})", txt[:20])
    nauto = int(txt[0:4]); nprob = int(txt[4:8]); nsweep = int(txt[8:12])
    nvars = nauto + nprob
    body = "".join(bl.decode("latin1") for bl in blocks[:1])
    # names live after the 4 title/date lines; find tokens before $&%#
    pre = body.split("$&%#")[0]
    # last nvars tokens separated by whitespace are the names (after column type digits)
    toks = pre.split()
    # type codes precede names: nvars numbers then nvars names
    names = toks[-nvars:]
    # fix names that were split like "v(err" fine
    raw = b"".join(blocks[1:])
    dt = np.dtype([("t", "<f8")] + [(f"s{i}", "<f4") for i in range(nvars - 1)])
    nrow = len(raw) // dt.itemsize
    st = np.frombuffer(raw[:nrow * dt.itemsize], dtype=dt)
    arr = np.column_stack([st["t"]] + [st[f"s{i}"].astype(np.float64) for i in range(nvars - 1)])
    arr = arr[arr[:, 0] < 1e29]
    return [n.lower() for n in names], arr

if __name__ == "__main__":
    import sys
    n, a = read_tr0(sys.argv[1])
    print(len(n), a.shape, n[:6], a[0, :3], a[-1, :3], np.all(np.diff(a[:, 0]) >= 0))
