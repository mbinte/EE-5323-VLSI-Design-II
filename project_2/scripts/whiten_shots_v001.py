"""Black-background Virtuoso screenshots to white background: invert, then rotate hue by 180 degrees to restore the colours."""
import sys, os, glob
import numpy as np
from PIL import Image, ImageOps
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
for p in sorted(glob.glob(os.path.join(src, "shot_*.png"))):
    im = Image.open(p).convert("RGB")
    inv = ImageOps.invert(im)
    h, s, v = inv.convert("HSV").split()
    h = Image.fromarray(((np.array(h).astype(int) + 128) % 256).astype("uint8"))
    out = Image.merge("HSV", (h, s, v)).convert("RGB")
    out.save(os.path.join(dst, os.path.basename(p)))
    print(os.path.basename(p), im.size)
