#!/usr/bin/env python3
"""clean.py VIEW IN OUT: remove faint ghost streaks of the old pencils from the plain background around the bun/caps:
background pixels (not hair, not the current pencils, not skin/jacket) in the region above the ear line are refilled from the
surrounding clean background (normalised Gaussian convolution)."""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage
R = "/home/jade/Documents/vibesong"
v, fi, fo = sys.argv[1:4]
L = json.load(open(R + "/work/jade_bun/v2/landmarks.json"))[v]; H = L["chin"] - L["top"]
a = np.asarray(Image.open(fi).convert("RGB")).astype(float)
lum = a @ [0.3, 0.59, 0.11]; mx, mn = a.max(2), a.min(2)
bgc = np.median(a[:40].reshape(-1, 3), 0)
fg = (lum < 150) | ((mx - mn) > 45)                      # hair (incl. wisps) and coloured pencil parts
fl, fn = ndimage.label(fg); fs = ndimage.sum(fg, fl, range(1, fn + 1))
fg = np.isin(fl, 1 + np.nonzero(fs >= 60)[0])               # isolated specks (< 60 px) are ghost remnants, not wisps
pen = ((mx - mn) > 45) & (a[..., 0] > 140)
silver = ndimage.binary_dilation(pen, iterations=40) & (abs(lum - 185) < 60) & ((mx - mn) < 30) & ~(abs(a - bgc).max(2) < 18)
# silver ferrules sit right next to the coloured eraser and yellow shaft: keep anything connected to the pencils
keep = ndimage.binary_dilation(fg, iterations=3) | ndimage.binary_dilation(silver & ndimage.binary_dilation(pen, iterations=6), iterations=3)
lab, n = ndimage.label(silver); 
for i in range(1, n + 1):
    m = lab == i
    if (m & ndimage.binary_dilation(pen, iterations=3)).any(): keep |= ndimage.binary_dilation(m, iterations=2)
reg = np.zeros_like(keep); reg[: int(L["top"] + (float(sys.argv[4]) if len(sys.argv) > 4 else 0.45) * H)] = True
bad = reg & ~keep & (abs(a - bgc).max(2) > 5)
good = ~bad & (abs(a - bgc).max(2) < 12)
w = ndimage.gaussian_filter(good.astype(float), 12)
fill = np.stack([ndimage.gaussian_filter(a[..., c] * good, 12) for c in range(3)], -1) / np.maximum(w, 1e-3)[..., None]
fill = np.where((w < 0.05)[..., None], bgc, fill)
out = np.where(bad[..., None], fill, a)
Image.fromarray(out.round().astype(np.uint8)).save(fo); print(v, "cleaned px", int(bad.sum()))
