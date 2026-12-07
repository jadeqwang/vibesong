#!/usr/bin/env python3
"""Pencil metrics on an aligned view (r2 padded frame), in head heights H from work/jade_bun/v2/landmarks.json.
usage: measure.py VIEW IMG  -> json line: eraser cap centres + heights above the hair top (H), pencil angles from vertical,
spread, and the lowest visible yellow (tip side) in H above the chin. Bun size/position is measured by hand (gridded crops)."""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage
V = "/home/jade/Documents/vibesong/work/jade_bun/v2"
view, f = sys.argv[1], sys.argv[2]
L = json.load(open(f"{V}/landmarks.json"))[view]; H = L["chin"] - L["top"]
a = np.asarray(Image.open(f).convert("RGB")).astype(int); R, G, B = a[..., 0], a[..., 1], a[..., 2]
mx = a.max(2); mn = a.min(2); sat = (mx - mn) / np.maximum(mx, 1)
lim = int(L["top"] + 0.35 * H)          # caps are always above this line
yellow = (R > 170) & (G > 120) & (B < 110) & (R - B > 90) & (G - B > 50)
pink = (R > 170) & (R - G > 40) & (B > G - 10) & (sat > 0.2)
blue = (B > 150) & (B - R > 35) & (B >= G - 5) & (sat > 0.18)
out = {"view": view, "H": H}
def blob(m, name):
    m = m.copy(); m[lim:] = False
    lab, n = ndimage.label(m)
    if n == 0: out[name] = None; return None
    sizes = ndimage.sum(m, lab, range(1, n + 1)); k = int(np.argmax(sizes)) + 1
    ys, xs = np.nonzero(lab == k); c = (float(xs.mean()), float(ys.mean()))
    out[name] = {"x": round(c[0]), "y": round(c[1]), "px": int(sizes[k - 1]), "above_top_H": round((L["top"] - ys.min()) / H, 3)}
    return c
cp, cb = blob(pink, "pink_cap"), blob(blue, "blue_cap")
ang = {}
if cp and cb:
    ys, xs = np.nonzero(yellow)
    for name, c, other in (("pink", cp, cb), ("blue", cb, cp)):
        # yellow pixels nearer this cap's side, within 0.7 H below it
        side = np.sign(c[0] - other[0]) or 1
        mid = (c[0] + other[0]) / 2
        sel = ((xs - mid) * side > 0) & (ys > c[1]) & (ys < c[1] + 0.45 * H)
        if sel.sum() < 30: continue
        X, Y = xs[sel].astype(float), ys[sel].astype(float)
        # direction by PCA
        M = np.cov(np.vstack([X, Y])); w, v = np.linalg.eigh(M); d = v[:, 1]
        if d[1] < 0: d = -d
        ang[name] = round(float(np.degrees(np.arctan2(d[0], d[1]))), 1)  # +: lower end to image-right
    out["angles_from_vertical"] = ang
    if len(ang) == 2: out["spread"] = round(abs(ang["pink"] - ang["blue"]), 1)
    out["caps_gap_H"] = round(abs(cp[0] - cb[0]) / H, 3)
ys, xs = np.nonzero(yellow)
if len(ys): out["lowest_yellow_above_chin_H"] = round((L["chin"] - ys.max()) / H, 3)
print(json.dumps(out))
