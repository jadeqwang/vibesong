#!/usr/bin/env python3
"""straight.py IMG VIEW [--ref]: straight-pencil check. Per pencil: the eraser cap (pink / blue) + the yellow shaft blob touching it
give the UPPER segment, fitted with a line (PCA). Every other yellow/tip piece (the lower end coming out of the bun) is assigned
to the pencil whose line passes nearest; its offset from that line (px, perpendicular) and its own axis angle vs the line are the
collinearity numbers. Also: each pencil's angle from vertical, the spread, the X crossing (line intersection), and for VIEW images
the offset of the upper line from the v3 3D guide line (proxy.json cap_px -> tip_px; 3/4 guides include the 2D shift).
--ref: IMG is a drawing (no guide comparison, no landmarks)."""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage
R = "/home/jade/Documents/vibesong"
f, v = sys.argv[1], sys.argv[2]; isref = "--ref" in sys.argv
a = np.asarray(Image.open(f).convert("RGB")).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
mx, mn = a.max(2), a.min(2); sat = (mx - mn) / np.maximum(mx, 1)
yel = (r > 170) & (g > 110) & (b < 120) & (b < 0.42 * r) & (r - b > 95) & (g > 0.55 * r) & (sat > 0.45)
pk = (r > 170) & (r - g > 40) & (b > g - 35) & (b < r - 50) & (sat > 0.2)
bl = (b > 140) & (b - r > 35) & (b >= g - 5) & (sat > 0.18)
if not isref:
    L = json.load(open(R + "/work/jade_bun/v2/landmarks.json"))[f"head_{v}"]; H = L["chin"] - L["top"]
    lim = int(L["top"] + 0.62 * H)
else:
    lim = int(a.shape[0] * 0.7); H = None
for m in (yel, pk, bl): m[lim:] = False
def big(m, n=1, mins=30):
    lab, k = ndimage.label(m)
    if k == 0: return []
    s = ndimage.sum(m, lab, range(1, k + 1)); o = np.argsort(-s)
    return [lab == i + 1 for i in o[:n] if s[i] >= mins] if n else [lab == i + 1 for i in range(k) if s[i] >= mins]
wood = (r > 185) & (g > 140) & (b > 90) & (r - b > 45) & (r - b < 130) & (g < r - 20)
low = yel | wood                                                  # lower ends: yellow shaft and/or the sharpened wood cone
ylab, yk = ndimage.label(ndimage.binary_closing(yel, iterations=2))
ysz = ndimage.sum(yel, ylab, range(1, yk + 1))
def fit(m):
    ys, xs = np.nonzero(m); P = np.c_[xs, ys].astype(float); c = P.mean(0)
    u, s, vt = np.linalg.svd(P - c, full_matrices=False); d = vt[0]
    if d[1] > 0: d = -d                                     # pointing up
    t = (P - c) @ d; return c, d, t.min(), t.max(), (s[1] / max(s[0], 1e-6))
def skin(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r - b > 35) & (r > 140) & (g > 80) & (a.max(2) - a.min(2) < 150) & ~yel
sk = ndimage.binary_opening(skin(a), iterations=2); lab_, k_ = ndimage.label(sk)
face = np.isin(lab_, 1 + np.nonzero(ndimage.sum(sk, lab_, range(1, k_ + 1)) > 4000)[0]) if k_ else sk
face = ndimage.binary_dilation(ndimage.binary_fill_holes(face), iterations=8)
res = {"img": f.split("/")[-1], "view": v}; lines = {}; used = set()
for name, cm in (("pink", pk), ("blue", bl)):
    cb = big(cm)
    if not cb: res[name] = {"found": False}; continue
    cap = cb[0]; near = ndimage.distance_transform_edt(~cap) < 75
    ids = [i for i in np.unique(ylab[near & (ylab > 0)]) if ysz[i - 1] >= 150]
    if not ids: res[name] = {"found": "cap only"}; continue
    i = max(ids, key=lambda i: ysz[i - 1]); used.add(i)
    up = (ylab == i) & (ndimage.distance_transform_edt(~cap) < 150)   # only the stretch next to this cap (blobs merge where shafts overlap)
    c, d, t0, t1, flat = fit(up)
    ang = float(np.degrees(np.arctan2(d[0], -d[1])))  # + = leaning to image-right at the top
    lines[name] = (c, d)
    capc = np.array(np.nonzero(cap)[::-1]).mean(1)
    res[name] = {"angle_from_vertical": round(ang, 1), "upper_len_px": round(float(t1 - t0)), "cap_xy": [round(x) for x in capc]}
    if H: res[name]["cap_above_top_H"] = round((L["top"] - np.nonzero(cap)[0].min()) / H, 3)
# lower pieces (yellow + wood cone), excluding the upper segments
upm = np.isin(ylab, list(used)) if used else np.zeros_like(yel)
lowm = low & ~ndimage.binary_dilation(upm, iterations=3); lowm[lim:] = False
llab, lk = ndimage.label(ndimage.binary_closing(lowm, iterations=2)); lsz = ndimage.sum(lowm, llab, range(1, lk + 1))
for i in range(1, lk + 1):
    if lsz[i - 1] < 25: continue
    m = llab == i; ys, xs = np.nonzero(m); pc = np.array([xs.mean(), ys.mean()])
    if lsz[i - 1] > 60 and fit(m)[4] > 0.45: continue
    if lsz[i - 1] < 40: continue
    if H and pc[1] > L["chin"] - 0.3 * H: continue
    if face[int(pc[1]), int(pc[0])]: continue                       # inside the face (skin, eyes, lips)                # below the ear-top line: face / neck, never a pencil end           # not elongated: skin / blob, not a pencil end
    best = None
    for name, (c, d) in lines.items():
        nrm = np.array([-d[1], d[0]]); off = float((pc - c) @ nrm); along = float((pc - c) @ d)
        if along > 0: continue                                   # lower pieces lie below the upper segment
        if best is None or abs(off) < abs(best[1]): best = (name, off, along)
    if best is None or abs(best[1]) > 60: continue
    name, off, along = best; c, d = lines[name]
    e = {"centroid": [round(x) for x in pc], "offset_px": round(off, 1), "px": int(lsz[i - 1])}
    if lsz[i - 1] > 60:
        c2, d2, a0, a1, fl = fit(m)
        if (a1 - a0) > 20: e["axis_vs_line_deg"] = round(float(np.degrees(np.arccos(min(1, abs(d2 @ d))))), 1)
    res[name].setdefault("lower_pieces", []).append(e)
if "pink" in lines and "blue" in lines:
    (c1, d1), (c2, d2) = lines["pink"], lines["blue"]
    M = np.c_[d1, -d2]; 
    try:
        s = np.linalg.solve(M, c2 - c1); X = c1 + s[0] * d1; res["cross_xy"] = [round(x) for x in X]
        if H: res["cross_above_chin_H"] = round((L["chin"] - X[1]) / H, 3)
    except np.linalg.LinAlgError: pass
    res["spread_deg"] = round(float(np.degrees(np.arccos(np.clip(d1 @ d2, -1, 1)))), 1)
if not isref:
    P = json.load(open(R + "/assets/concepts/jade_turn_r2_bun/proxy/proxy.json"))["views"][f"head_{v}"]
    for name, (c, d) in lines.items():
        cp, tp = np.array(P[name]["cap_px"]), np.array(P[name]["tip_px"]); gd = (cp - tp) / np.linalg.norm(cp - tp)
        nrm = np.array([-gd[1], gd[0]])
        res[name]["guide"] = {"angle_diff_deg": round(float(np.degrees(np.arccos(np.clip(abs(d @ gd), -1, 1)))), 1),
                              "upper_centroid_offset_px": round(float((c - cp) @ nrm), 1)}
print(json.dumps(res))
