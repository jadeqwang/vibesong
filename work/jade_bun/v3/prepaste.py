#!/usr/bin/env python3
"""prepaste.py VIEW SRC OUT: remove the pencils painted in SRC (fill from the nearest non-pencil pixels) and paste the proxy's shaded
pencils (assets/concepts/jade_turn_r2_bun/proxy/guides/VIEW_pencils.png, shifted for 3/4 views) at their 3D positions."""
import sys, json, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
R = "/home/jade/Documents/vibesong"; P = R + "/assets/concepts/jade_turn_r2_bun/proxy"
v, src, out = sys.argv[1:4]
a = np.asarray(Image.open(src).convert("RGB")).astype(float)
r, g, b = a[..., 0], a[..., 1], a[..., 2]; mx, mn = a.max(2), a.min(2)
yellow = (r > 150) & (g > 100) & (b < 140) & (r - b > 60)
pink = (r > 170) & (r - g > 35) & (mx - mn > 40)
blue = (b > 140) & (b - r > 30)
silver = (mx - mn < 25) & (mx > 150) & (mx < 245)
wood = (r > 180) & (g > 150) & (b > 110) & (r - b > 40) & (r - b < 110)
G = np.asarray(Image.open(f"{P}/guides/{v}_guide.png").convert("RGB")).astype(int)
sh = json.load(open(P + "/proxy.json")).get("view_shift_px", {}).get(v, (0, 0))
gb = abs(G - 45).max(2) < 14          # the composed guide is already shifted for 3/4 views
roi = ndimage.binary_dilation(gb, iterations=110)
ys, xs = np.nonzero(gb); roi[:ys.max() + 60, max(0, xs.min() - 200):xs.max() + 200] = True   # everything above the bun too (caps)
cols = (yellow | pink | blue) & roi
lab, n = ndimage.label(ndimage.binary_dilation(cols, iterations=3))
keep = [i + 1 for i, s in enumerate(ndimage.sum(cols, lab, range(1, n + 1))) if s > 60]
pen = np.isin(lab, keep)
lum = a @ [0.3, 0.59, 0.11]
bgc = np.median(a[:40].reshape(-1, 3), 0); bg = (abs(a - bgc).max(2) < 14)
skin = (r - b > 45) & (r > 150) & (g < r - 30) & ~yellow
sl, sn = ndimage.label(skin); bigskin = np.isin(sl, [i + 1 for i, q in enumerate(ndimage.sum(skin, sl, range(1, sn + 1))) if q > 3000])
cand = roi & ~bg & (lum > 95) & ~ndimage.binary_dilation(bigskin, iterations=4)
top = json.load(open(R + "/work/jade_bun/v2/landmarks.json"))[v]["top"]
lim = np.zeros_like(cand); lim[:top + 40] = True
cand &= lim | ndimage.binary_dilation(gb, iterations=50)       # remnants: above the head top or right at the bun; never the face
cl, cn = ndimage.label(cand)
pen |= np.isin(cl, [i + 1 for i, q in enumerate(ndimage.sum(cand, cl, range(1, cn + 1))) if q > 80])
pen = ndimage.binary_dilation(pen, iterations=9) & roi & (lim | ndimage.binary_dilation(gb, iterations=60))
idx = ndimage.distance_transform_edt(pen, return_distances=False, return_indices=True)
f = a[idx[0], idx[1]]
f = np.asarray(Image.fromarray(f.astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(float)
a = np.where(pen[..., None], f, a)
img = Image.fromarray(a.round().astype(np.uint8)).convert("RGBA")
pc = Image.open(f"{P}/guides/{v}_pencils.png").convert("RGBA")
dx, dy = json.load(open(P + "/proxy.json")).get("view_shift_px", {}).get(v, (0, 0))
t = Image.new("RGBA", img.size, (0, 0, 0, 0)); t.paste(pc, (int(dx), int(dy)), pc); img.alpha_composite(t)
img.convert("RGB").save(out)
