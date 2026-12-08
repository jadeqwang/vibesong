#!/usr/bin/env python3
"""bun.py IMG VIEW: hair/bun silhouette extremes vs v4 (assets/concepts/jade_turn_r2_bun/head_VIEW.png), in px and H:
top of the hair+bun silhouette, and the back edge of the bun (q34/profile: the outermost dark column on the bun side, measured
in the bun's height band), and the bun-band width (back). Wisps are thin, so the mask is opened (3 px) before measuring."""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage
R = "/home/jade/Documents/vibesong"
f, v = sys.argv[1], sys.argv[2]
L = json.load(open(R + "/work/jade_bun/v2/landmarks.json"))[f"head_{v}"]; H = L["chin"] - L["top"]
P = json.load(open(R + "/assets/concepts/jade_turn_r2_bun/proxy/proxy.json"))["views"][f"head_{v}"]["bun_centre_px"]
def meas(p):
    a = np.asarray(Image.open(p).convert("RGB")).astype(float); m = ndimage.binary_opening((a @ [0.3, 0.59, 0.11]) < 70, iterations=3)
    m[int(L["top"] + 0.62 * H):] = False
    lab, k = ndimage.label(m); s = ndimage.sum(m, lab, range(1, k + 1)); m = lab == (np.argmax(s) + 1)
    ys, xs = np.nonzero(m); out = {"top_y": int(ys.min())}
    band = m[int(P[1] - 0.12 * H):int(P[1] + 0.12 * H)]; bx = np.nonzero(band.any(0))[0]
    side = "right" if P[0] > 512 else "left"
    if v.startswith(("q34", "profile")): out["bun_back_x"] = int(bx.max() if side == "right" else bx.min())
    if v == "back": out["band_w"] = int(bx.max() - bx.min())
    return out
n, o = meas(f), meas(f"{R}/assets/concepts/jade_turn_r2_bun/v4/head_{v}.png")
res = {"view": v, "img": f.split("/")[-1], "v4": o, "new": n}
res["d_top_H"] = round((o["top_y"] - n["top_y"]) / H, 3)
if "bun_back_x" in n: res["d_bun_back_H"] = round(abs(n["bun_back_x"] - o["bun_back_x"]) / H * np.sign((n["bun_back_x"] - o["bun_back_x"]) * (1 if P[0] > 512 else -1)), 3)
if "band_w" in n: res["d_band_w_H"] = round((n["band_w"] - o["band_w"]) / H, 3)
print(json.dumps(res))
