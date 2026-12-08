#!/usr/bin/env python3
"""pmask.py: pencil mask from the v4 picks: a capsule (half-width HW=24 px, ends extended 10 px) around each pencil piece read by
hand (pencils.json). Check: every saturated pink-cap / blue-cap / yellow-body pixel of v4 in the hair/background region above the
ears must fall inside the mask (reported). -> in/pmask_VIEW.png (255 = v4 pixels kept), in/pmask_VIEW_dbg.jpg, in/pmask.json"""
import json, numpy as np
from PIL import Image
from scipy import ndimage
R = "/home/jade/Documents/vibesong"; B = R + "/assets/concepts/jade_turn_r2_bun/v4"; D = R + "/work/jade_bun/v5"
S = json.load(open(D + "/pencils.json")); HW, EXT = 24, 10; res = {}
def capsule(shape, x0, y0, x1, y1, hw, ext):
    yy, xx = np.mgrid[:shape[0], :shape[1]]; p0 = np.array([x0, y0], float); d = np.array([x1 - x0, y1 - y0], float); L = np.linalg.norm(d); d /= L
    T = (xx - x0) * d[0] + (yy - y0) * d[1]; N = -(xx - x0) * d[1] + (yy - y0) * d[0]
    return (T > -ext) & (T < L + ext) & (np.abs(N) < hw)
def pencilish(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    yel = (r > 190) & (g > 0.62 * r) & (b < 0.38 * r)
    pink = (r > 210) & (r - g > 70) & (r - b > 70) & (g < 170)
    blue = (b > 180) & (b - r > 60) & (b > g + 10)
    return yel, pink, blue
for v, segs in S.items():
    if v.startswith("_"): continue
    a = np.asarray(Image.open(f"{B}/head_{v}.png").convert("RGB")).astype(float)
    M = np.zeros(a.shape[:2], bool)
    for s in segs: M |= capsule(M.shape, *s, HW, EXT)
    yel, pink, blue = pencilish(a)
    L = json.load(open(R + "/work/jade_bun/v2/landmarks.json"))[f"head_{v}"]; H = L["chin"] - L["top"]
    zone = np.zeros_like(M); zone[:int(L["top"] + 0.55 * H)] = True        # above about ear-middle: hair/bun/background only
    out = {k: int((m & zone & ~M).sum()) for k, m in (("yellow_outside", yel), ("pink_outside", pink), ("blue_outside", blue))}
    out.update({k: int((m & M).sum()) for k, m in (("yellow_in", yel), ("pink_in", pink), ("blue_in", blue))}); out["mask_px"] = int(M.sum())
    res[v] = out; print(v, out)
    Image.fromarray((M * 255).astype(np.uint8)).save(f"{D}/in/pmask_{v}.png")
    dbg = a.copy(); dbg[M] = dbg[M] * 0.6 + np.array([0, 255, 0]) * 0.4; dbg[(yel | pink | blue) & zone & ~M] = [255, 0, 0]
    Image.fromarray(dbg.astype(np.uint8)).save(f"{D}/in/pmask_{v}_dbg.jpg", quality=85)
json.dump(res, open(f"{D}/in/pmask.json", "w"), indent=1)
