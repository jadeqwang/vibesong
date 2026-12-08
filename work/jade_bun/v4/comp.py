#!/usr/bin/env python3
"""comp.py VIEW TAKE: align raw/head_VIEW_TAKE.png onto the padded v3 view (in/base_VIEW.png; tools/align.py on face/jacket
edges), crop back to 1024x1280, and keep v3 pixels for the face core (eyes, brows, nose, mouth: v3 skin eroded 34 px) and the
jacket (below chin + 0.10 H); new pixels everywhere else (hair, locks, bun, pencils, background around the head). On the outer face
(cheeks, temples) new pixels are taken only where the take paints hair over v3 skin (the face-framing locks).
-> al/head_VIEW_TAKE.png (+ _mask.png)"""
import sys, json, subprocess, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
R = "/home/jade/Documents/vibesong"; D = R + "/work/jade_bun/v4"
v, t = sys.argv[1], sys.argv[2]; n = f"head_{v}_{t}"
base = f"{D}/in/base_{v}.png"; raw = f"{D}/raw/{n}.png"; alp = f"{D}/al/{n}_al.png"
L = json.load(open(R + "/work/jade_bun/v2/landmarks.json"))[f"head_{v}"]; H = L["chin"] - L["top"]
y0 = (L["chin"] - 40 if v == "back" else L["top"] + int(0.45 * H)) + 128
o = subprocess.run([R + "/.venv/bin/python", R + "/work/jade_bun/tools/align.py", base, raw, alp, str(y0)], capture_output=True, text=True).stdout.split()
A = np.asarray(Image.open(f"{R}/assets/concepts/jade_turn_r2_bun/head_{v}.png").convert("RGB")).astype(float)
N = np.asarray(Image.open(alp).convert("RGB")).astype(float)[128:1408]
lum = lambda a: a @ [0.3, 0.59, 0.11]
def skin(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r - b > 35) & (r > 140) & (g > 80) & (a.max(2) - a.min(2) < 150) & ~((r > 150) & (g > 100) & (b < 110) & (r - b > 90))
sA = ndimage.binary_opening(skin(A), iterations=2)
lab, k = ndimage.label(sA); sz = ndimage.sum(sA, lab, range(1, k + 1))
faceA = ndimage.binary_fill_holes(np.isin(lab, 1 + np.nonzero(sz > 4000)[0]))
faceA[L["chin"] + 40:] = False
core = ndimage.binary_erosion(faceA, iterations=34) if v != "back" else np.zeros_like(faceA)
hairN = lum(N) < 75
m = np.ones(A.shape[:2], bool)
m[int(L["chin"] + 0.10 * H):] = False                       # jacket stays v3
m &= ~core
m &= ~(faceA & ~core & ~ndimage.binary_dilation(hairN & ~core, iterations=3))   # outer face: only where new hair covers it
w = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(float)[..., None] / 255
out = A * (1 - w) + N * w
Image.fromarray(out.round().astype(np.uint8)).save(f"{D}/al/{n}.png"); Image.fromarray((w[..., 0] * 255).astype(np.uint8)).save(f"{D}/al/{n}_mask.png")
print(n, "align s dx dy score", *o)
