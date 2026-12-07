#!/usr/bin/env python3
"""Pencil metrics on aligned views. For each eraser cap (pink / blue blob near the top), take the connected pencil-coloured
region containing it (cap + silver ferrule + yellow body above the hair), limited to 0.45 H from the cap; its farthest point
from the cap's top end is where the pencil enters the hair. Reports, in head heights H (chin - own hair top):
 cap_rise = how far the cap's top rises above the hair top; vis_len = visible length cap top -> hair entry;
 tilt = degrees from vertical (+ = cap leans to image-left of its entry point); spread = angle between the two pencils.
usage: pencils.py FILE chin_y hair_top_y"""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage
f, chin, top = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); H = chin - top
a = np.asarray(Image.open(f).convert("RGB")).astype(int); R, G, B = a[..., 0], a[..., 1], a[..., 2]
bg = np.median(a[:30].reshape(-1, 3), 0)
lum = 0.3 * R + 0.59 * G + 0.11 * B
mx = a.max(2); mn = a.min(2); sat = (mx - mn) / np.maximum(mx, 1)
pink = (R > 170) & (R - G > 40) & (B > G - 10) & (sat > 0.2)
blue = (B > 150) & (B - R > 35) & (B >= G - 5) & (sat > 0.18)
yellow = (R > 150) & (G > 100) & (B < 120) & (R - B > 80) & (G - B > 45)
silver = (np.abs(a - bg).sum(2) > 18) & (sat < 0.15) & (lum > 110)
fg = yellow | silver | pink | blue
fg[top + int(0.62 * H):] = False
fg = ndimage.binary_closing(fg, iterations=2)
lim = top + int(0.3 * H)
lab, n = ndimage.label(fg)
out = {"file": f.split("/")[-1], "H": H}
dirs = {}
for name, m in (("pink", pink), ("blue", blue)):
    m = m.copy(); m[lim:] = False
    l2, k = ndimage.label(m)
    if k == 0: out[name] = None; continue
    s = ndimage.sum(m, l2, range(1, k + 1)); cb = l2 == (np.argmax(s) + 1)
    ys, xs = np.nonzero(cb); ty = ys.min(); tx = int(xs[ys == ty].mean())
    ids = np.unique(lab[cb]); ids = ids[ids > 0]
    cy, cx = np.nonzero(np.isin(lab, ids)); d = np.hypot(cx - tx, cy - ty)
    ok = d < 0.45 * H; cy, cx, d = cy[ok], cx[ok], d[ok]; i = np.argmax(d)
    ex, ey = cx[i], cy[i]
    tilt = float(np.degrees(np.arctan2(ex - tx, ey - ty)))
    dirs[name] = tilt
    out[name] = {"cap_top": [int(tx), int(ty)], "entry": [int(ex), int(ey)], "cap_rise_H": round((top - ty) / H, 3),
                 "vis_len_H": round(float(d[i]) / H, 3), "tilt_deg": round(tilt, 1)}
if len(dirs) == 2: out["spread_deg"] = round(abs(dirs["pink"] - dirs["blue"]), 1)
print(json.dumps(out))
