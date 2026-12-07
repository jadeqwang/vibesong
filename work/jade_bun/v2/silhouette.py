#!/usr/bin/env python3
"""Bun measurement from the hair silhouette (aligned frame). Hair = dark pixels (luma < 70), largest component.
For side / 3/4 views the back edge of the hair x_b(y) shows the bun as a bulge behind the skull:
 bun_bottom = the notch (local extreme) under the bulge, bun_back = the bulge's extreme, bun_top = topmost hair row
 in the columns behind the skull line (x beyond the skull back edge just above the bulge).
usage: silhouette.py VIEW FILE side(+1: back is image-right, -1: image-left) -> json"""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage
view, f, side = sys.argv[1], sys.argv[2], int(sys.argv[3])
a = np.asarray(Image.open(f).convert("RGB")).astype(float)
lum = 0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]
m = lum < 70
m = ndimage.binary_closing(m, iterations=3); m = ndimage.binary_opening(m, iterations=2)
lab, n = ndimage.label(m); sizes = ndimage.sum(m, lab, range(1, n + 1)); m = lab == (np.argmax(sizes) + 1)
H, W = m.shape
ys = np.arange(H); xb = np.full(H, np.nan)
for y in range(H):
    xs = np.nonzero(m[y])[0]
    if len(xs): xb[y] = xs.max() if side > 0 else xs.min()
top = int(np.nanargmin(np.where(np.isnan(xb), np.inf, ys)))  # topmost hair row
v = side * xb  # larger = further back
# bulge peak in the upper part of the hair (top .. top+0.5 of hair height)
hb = int(np.nanmax(np.where(~np.isnan(xb), ys, -1)))
seg = slice(top, top + int(0.45 * (hb - top)))
py = top + int(np.nanargmax(v[seg])); peak = v[py]
# lower notch: below the peak, first local minimum of v that is at least 25 px less than the peak
low = None
for y in range(py + 5, hb - 5):
    if v[y] < peak - 25 and v[y] <= np.nanmin(v[y:y + 25]) and v[y] <= v[y - 1]:
        low = y; break
# bun top: topmost hair row among columns within 0.6*(peak..) behind ; use columns further back than (peak - bun_height*0.75)
bh = (low - top) if low else None
out = {"view": view, "hair_top": top, "bulge_y": py, "bulge_back_x": int(side * peak), "notch_y": low}
if low:
    cut = peak - 0.9 * (low - py)  # columns at least this far back belong to the bun
    cols = [x for x in range(W) if side * x >= cut]
    rows = np.nonzero(m[:, cols].any(1))[0]
    bt = int(rows.min()); out["bun_top"] = bt; out["bun_h"] = low - bt; out["bun_cy"] = (low + bt) / 2
print(json.dumps(out))
