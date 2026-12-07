#!/usr/bin/env python3
"""comp.py VIEW TAKE: align the raw take onto the v2 view (work/jade_bun/tools/align.py, face/jacket edges) and keep the v2
pixels everywhere except the bun + pencil region (guide bun/pencils + the v2 and new bun/pencil pixels, dilated, feathered).
-> work/jade_bun/v3/al/VIEW_TAKE.png (+ _mask.png)"""
import sys, subprocess, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
ROOT = "/home/jade/Documents/vibesong"; D = ROOT + "/work/jade_bun/v3"; G = ROOT + "/assets/concepts/jade_turn_r2_bun/proxy/guides"
v, t = sys.argv[1], sys.argv[2]
old = f"{ROOT}/assets/concepts/jade_turn_r2_bun/v2a/{v}.png"; raw = f"{D}/raw/{v}_{t}.png"; al = f"{D}/al/{v}_{t}_al.png"
y0 = {"head_back": 760}.get(v, 660)   # template from the eye line down (back: from the nape down)
o = subprocess.run([ROOT + "/.venv/bin/python", ROOT + "/work/jade_bun/tools/align.py", old, raw, al, str(y0)], capture_output=True, text=True).stdout.split()
s, dx, dy = float(o[0]), int(o[1]), int(o[2])
A = np.asarray(Image.open(old).convert("RGB")).astype(float); N = np.asarray(Image.open(al).convert("RGB")).astype(float)
g = np.asarray(Image.open(f"{G}/{v}_guide.png").convert("RGB")).astype(int)
gb = (abs(g - 45).max(2) < 14) | ((g.max(2) - g.min(2)) > 60)          # guide bun + pencils
def bunpen(a):
    l = a @ [0.3, 0.59, 0.11]; sat = a.max(2) - a.min(2)
    return (sat > 60) & (a[..., 0] > 150)                               # pencils/caps (yellow, pink, blue) and silver-ish excluded
m = gb | bunpen(A) | bunpen(N)
m = ndimage.binary_dilation(m, iterations=28)
# bun region: dark pixels of old/new connected to the guide bun, above the nape
dark = ((A @ [0.3, 0.59, 0.11]) < 70) | ((N @ [0.3, 0.59, 0.11]) < 70)
lab, n = ndimage.label(dark & ndimage.binary_dilation(gb, iterations=40))
m |= ndimage.binary_dilation(np.isin(lab, np.unique(lab[gb & (lab > 0)])), iterations=10)
clip = {"head_front": 335, "head_high_front": 345}.get(v)   # front views: never touch the face / front hairline
skin = ((A[..., 0] - A[..., 2]) > 40) & (A[..., 0] > 150) & (A.max(2) - A.min(2) < 140) & ~bunpen(A)
if clip: m[clip:] = False
face = ndimage.binary_dilation(ndimage.binary_opening(skin, iterations=3), iterations=6)
m &= ~face if v != "head_back" else np.ones_like(m)
w = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(float)[..., None] / 255
out = A * (1 - w) + N * w
Image.fromarray(out.round().astype(np.uint8)).save(f"{D}/al/{v}_{t}.png"); Image.fromarray((w[..., 0] * 255).astype(np.uint8)).save(f"{D}/al/{v}_{t}_mask.png")
print(v, t, "align s dx dy", s, dx, dy)
