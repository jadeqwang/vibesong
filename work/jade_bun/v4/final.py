#!/usr/bin/env python3
"""final.py NAME TAKE [OUT]: deterministic composite after a tip fix. The pencils stay EXACTLY as placed by tipfix/rotfix (fix/head_NAME_pre.png);
the finishing pass (al/head_NAME_fTAKE.png) is used only to repaint the patched OLD pencil areas (fix/*_zones.npy: old minus new),
and only where it painted hair/background there (any pencil-coloured pixels it put back in an old area are rejected).
-> al/head_NAME_xTAKE.png"""
import sys, glob, numpy as np
from PIL import Image
from scipy import ndimage
D = "/home/jade/Documents/vibesong/work/jade_bun/v4"
n, t = sys.argv[1], sys.argv[2]      # TAKE may be several letters in priority order, e.g. "dcab"
P = np.asarray(Image.open(f"{D}/fix/head_{n}_pre.png").convert("RGB")).astype(float)
zs = [np.load(f"{D}/fix/head_{n}_pre_zones.npy")]
if n == "backw_a": zs.append(np.load(f"{D}/fix/head_back_a_rot_zones.npy"))
old = np.any([z[0] for z in zs], 0); new = np.any([z[1] for z in zs], 0)
zone = ndimage.binary_dilation(old, iterations=5) & ~ndimage.binary_dilation(new, iterations=3)
out = P.copy(); left = zone.copy(); tot = 0
for tk in t:
    F = np.asarray(Image.open(f"{D}/al/head_{n}_f{tk}.png").convert("RGB")).astype(float)
    sat = F.max(2) - F.min(2); lum = F @ [0.3, 0.59, 0.11]
    penF = (sat > 45) & (lum > 90)
    bad = ndimage.binary_dilation(penF & ndimage.binary_dilation(zone, iterations=8), iterations=6)
    use = left & ~bad
    w = ndimage.gaussian_filter(use.astype(float), 2.0)[..., None]
    out = out * (1 - w) + F * w; left &= ~use; tot += int(use.sum())
o = sys.argv[3] if len(sys.argv) > 3 else f"{D}/al/head_{n}_x{t}.png"
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(o)
print(n, t, "repainted px", tot, "left as patch", int(left.sum()))
