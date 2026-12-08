#!/usr/bin/env python3
"""pmask2.py: TIGHT pencil mask (v5 composite seam fix). The wide capsules of pmask.py (half-width 24 px) kept v4 hair beside the
pencils, which left straight seams where new hair met old hair. Tight mask = inside each capsule, the pencil body itself:
pencil-coloured pixels of v4 (yellow/orange body, tan wood, pink/blue cap, silver ferrule or background-light pixels), closed and
hole-filled, plus the dark graphite / rainbow point (dark pixels within 10 px of the axis and 40 px of the lower end of each lower
piece), dilated 2 px. -> in/ptight_VIEW.png (+ _dbg.jpg). The capsule stays as in/pmask_VIEW.png (used for ghost-pencil cleanup)."""
import json, numpy as np
from PIL import Image
from scipy import ndimage
R = "/home/jade/Documents/vibesong"; B = R + "/assets/concepts/jade_turn_r2_bun/v4"; D = R + "/work/jade_bun/v5"
S = json.load(open(D + "/pencils.json"))
def geom(shape, x0, y0, x1, y1):
    yy, xx = np.mgrid[:shape[0], :shape[1]]; d = np.array([x1 - x0, y1 - y0], float); L = np.linalg.norm(d); d /= L
    return (xx - x0) * d[0] + (yy - y0) * d[1], -(xx - x0) * d[1] + (yy - y0) * d[0], L
for v, segs in S.items():
    if v.startswith("_"): continue
    a = np.asarray(Image.open(f"{B}/head_{v}.png").convert("RGB")).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a @ [0.3, 0.59, 0.11]; sat = a.max(2) - a.min(2)
    col = ((r > 140) & (r - b > 60) & (g > 0.45 * r)) | ((r > 185) & (g > 135) & (b > 95) & (r - b > 30)) \
        | ((r > 200) & (r - g > 45) & (r - b > 40)) | ((b > 160) & (b - r > 40))
    light = (sat < 45) & (lum > 105)                                          # silver ferrule (or background): only near the cap end
    cap = np.asarray(Image.open(f"{D}/in/pmask_{v}.png")) > 127
    tight = np.zeros_like(cap)
    for i, s in enumerate(segs):
        T, N, L = geom(cap.shape, *s); c = (T > -10) & (T < L + 10) & (np.abs(N) < 24)
        low = s[1] > 450 or (v == "back" and i >= 2)
        cc = col | (light & (T < 75) & (np.abs(N) < 19)) if not low else col
        body = ndimage.binary_fill_holes(ndimage.binary_closing(cc & c, iterations=3)) & c
        if low:                                    # lower piece: add the dark point
            body |= (lum < 110) & (np.abs(N) < 10) & (T > L - 45) & (T < L + 12)
        tight |= body
    tight = ndimage.binary_dilation(tight, iterations=2) & cap
    Image.fromarray((tight * 255).astype(np.uint8)).save(f"{D}/in/ptight_{v}.png")
    dbg = a.copy(); dbg[cap & ~tight] = dbg[cap & ~tight] * 0.5 + np.array([255, 0, 0]) * 0.5; dbg[tight] = dbg[tight] * 0.6 + np.array([0, 255, 0]) * 0.4
    Image.fromarray(dbg.astype(np.uint8)).save(f"{D}/in/ptight_{v}_dbg.jpg", quality=88)
    print(v, "capsule", int(cap.sum()), "tight", int(tight.sum()))
