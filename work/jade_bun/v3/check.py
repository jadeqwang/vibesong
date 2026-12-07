#!/usr/bin/env python3
"""check.py IMG VIEW: eraser-cap centroids in IMG vs the proxy guide's cap centroids (px), cap heights above the hair top (H),
and the bun outline vs v2 (dark-hair silhouette above the ear line: area and bbox change)."""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage
R = "/home/jade/Documents/vibesong"; G = R + "/assets/concepts/jade_turn_r2_bun/proxy/guides"
f, v = sys.argv[1], sys.argv[2]
L = json.load(open(R + "/work/jade_bun/v2/landmarks.json"))[v]; H = L["chin"] - L["top"]
def caps(a, guide=False):
    a = a.astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]; mx, mn = a.max(2), a.min(2); sat = (mx - mn) / np.maximum(mx, 1)
    lim = int(L["top"] + 0.35 * H)
    if guide: pk = (abs(a - [255, 110, 150]).max(2) < 40); bl = (abs(a - [50, 130, 255]).max(2) < 40)
    else:
        pk = (r > 170) & (r - g > 40) & (b > g - 10) & (sat > 0.2); bl = (b > 150) & (b - r > 35) & (b >= g - 5) & (sat > 0.18)
    out = {}
    for n, m in (("pink", pk), ("blue", bl)):
        m = m.copy(); m[lim:] = False; lab, k = ndimage.label(m)
        if k == 0: out[n] = None; continue
        s = ndimage.sum(m, lab, range(1, k + 1)); i = int(np.argmax(s)) + 1; ys, xs = np.nonzero(lab == i)
        out[n] = (float(xs.mean()), float(ys.mean()), round((L["top"] - ys.min()) / H, 3))
    return out
im = np.asarray(Image.open(f).convert("RGB")); gd = np.asarray(Image.open(f"{G}/{v}_guide.png").convert("RGB"))
c, cg = caps(im), caps(gd, True)
def dark(a):
    l = a.astype(float) @ [0.3, 0.59, 0.11]; m = ndimage.binary_opening(l < 70, iterations=2); m[int(L["top"] + 0.62 * H):] = False
    lab, k = ndimage.label(m); s = ndimage.sum(m, lab, range(1, k + 1)); return lab == (np.argmax(s) + 1)
d0 = dark(np.asarray(Image.open(f"{R}/assets/concepts/jade_turn_r2_bun/v2a/{v}.png").convert("RGB"))); d1 = dark(im)
bb = lambda m: (lambda ys, xs: [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())])(*np.nonzero(m))
res = {"view": v, "img": f.split("/")[-1]}
for n in ("pink", "blue"):
    if c[n] and cg[n]: res[n] = {"dx": round(c[n][0] - cg[n][0]), "dy": round(c[n][1] - cg[n][1]), "cap_above_top_H": c[n][2], "guide_above_top_H": cg[n][2]}
    else: res[n] = {"found": bool(c[n]), "guide": bool(cg[n])}
res["hair_area_change_pct"] = round(100 * (d1.sum() / d0.sum() - 1), 1)
res["hair_bbox_v2"] = bb(d0); res["hair_bbox_new"] = bb(d1)
print(json.dumps(res))
