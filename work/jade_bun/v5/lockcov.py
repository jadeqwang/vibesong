#!/usr/bin/env python3
"""lockcov.py: face-framing lock coverage per view for the origin drawing (rw crops), v4 and v5.
Coverage = dark hair pixels (lum < 75, not inside the filled skin region, so eyes/brows/nostrils do not count) in the band from
top + 0.42 H (about brow level) down to the chin, in front of the ear (side views: columns between the face side of the image and
the ear centre; front views: full width), divided by H^2. Also: lowest lock row below the chin (H; + = below the chin), from the
dark pixels in the face-side columns near the face. Landmarks for the origin crops read by hand on grid/rw_*.jpg."""
import json, sys, numpy as np
from PIL import Image
from scipy import ndimage
R = "/home/jade/Documents/vibesong"; D = R + "/work/jade_bun/v5"; B = R + "/assets/concepts/jade_turn_r2_bun"
LM = json.load(open(R + "/work/jade_bun/v2/landmarks.json"))
RW = {"front": {"top": 131, "chin": 615, "ear": None}, "q34_l": {"top": 135, "chin": 619, "ear": [437, 0]}, "profile_l": {"top": 115, "chin": 612, "ear": [337, 0]}}
def cov(path, L, v, mirror=False):
    a = np.asarray(Image.open(path).convert("RGB")).astype(float)
    if mirror: a = a[:, ::-1]
    H = L["chin"] - L["top"]; lum = a @ [0.3, 0.59, 0.11]
    sk = (lum > 110) & (a[..., 0] - a[..., 2] > 18)
    sk = ndimage.binary_opening(sk, iterations=2); lab, k = ndimage.label(sk); sz = ndimage.sum(sk, lab, range(1, k + 1))
    sk = ndimage.binary_fill_holes(np.isin(lab, 1 + np.nonzero(sz > 0.02 * H * H)[0]))
    hair = (lum < 75) & ~sk
    y0, y1 = int(L["top"] + 0.42 * H), int(L["chin"])
    x0, x1 = 0, a.shape[1]
    if L.get("ear"): x1 = L["ear"][0]
    band = hair[y0:y1, x0:x1]
    return round(float(band.sum()) / H / H, 4)
if len(sys.argv) > 1:
    for it in sys.argv[1:]:
        v, p = it.split(":", 1); L = dict(LM[f"head_{v}"]); mir = v.endswith("_r")
        if mir and L.get("ear"): L["ear"] = [1024 - L["ear"][0], L["ear"][1]]
        print(v, p.split("/")[-1], cov(p, L, v, mir))
    sys.exit()
views = ["front", "high_front", "q34_l", "q34_r", "profile_l", "profile_r"]; res = {}
for v in views:
    L = dict(LM[f"head_{v}"]); mir = v.endswith("_r")
    if mir and L.get("ear"): L["ear"] = [1024 - L["ear"][0], L["ear"][1]]        # mirror so the face side is image-left
    r = {"v4": cov(f"{B}/v4/head_{v}.png", L, v, mir), "v3": cov(f"{B}/head_{v}.png", L, v, mir)}
    p = f"{B}/v5/head_{v}.png"
    import os
    if os.path.exists(p): r["v5"] = cov(p, L, v, mir)
    o = {"front": "front", "high_front": "front", "q34_l": "q34_l", "q34_r": "q34_l", "profile_l": "profile_l", "profile_r": "profile_l"}[v]
    r["origin"] = cov(f"{D}/in/rw_{o}.png", RW[o], o, False)
    res[v] = r; print(v, r)
json.dump(res, open(D + "/final/lockcov.json", "w"), indent=1)
