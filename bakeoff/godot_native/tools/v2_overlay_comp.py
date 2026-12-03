#!/usr/bin/env python3
"""(OVL, native_verse2) composite the engine overlay layer (subtitle bar + 绽 type, out/v2/ovl/o%04d.png, straight RGBA 1920x1080,
o(k+1) = song time 94.2 + k/30, made by tools/v2_ovl_dump.mjs) over a Godot PNG sequence, any resolution (1080p or 540p: the layer is
box-filtered in premultiplied space to the input size). out = c*a + bg*(1-a), exactly the engine's straight-alpha blend.

  .venv/bin/python bakeoff/godot_native/tools/v2_overlay_comp.py IN_DIR OUT_DIR [--fmt f%04d.png] [--first 0] [--t0 94.2]
      [--ovl bakeoff/godot_native/out/v2/ovl] [--link]

Input frame number n (from --first, e.g. f0000) is at song time t0 + (n - first)/30. Frames whose time falls outside the layer
(94.2 .. 107.1333) or whose layer is empty are copied unchanged (--link: hard-linked). Output names = input names.
"""
import argparse, os, shutil, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--fmt', default='f%04d.png'); ap.add_argument('--first', type=int, default=0)
ap.add_argument('--t0', type=float, default=94.2, help='song time of the first input frame')
ap.add_argument('--ovl', default=os.path.join(HERE, '..', 'out', 'v2', 'ovl'))
ap.add_argument('--link', action='store_true')
A = ap.parse_args()
os.makedirs(A.out, exist_ok=True)
OT0, NK = 94.2, 389
cache = {}

def layer(k, w, h):
    """premultiplied colour (h,w,3) float and alpha (h,w,1) float in 0..1 for overlay frame k at the input size (None if empty)"""
    p = os.path.join(A.ovl, 'o%04d.png' % (k + 1))
    if not os.path.exists(p): sys.exit('missing overlay frame ' + p)
    o = np.asarray(Image.open(p).convert('RGBA'), dtype=np.float64) / 255.0
    a = o[..., 3:4]
    if not a.any(): return None
    pm = o[..., :3] * a
    H, W = a.shape[:2]
    if (w, h) != (W, H):
        if W % w or H % h or W // w != H // h: sys.exit(f'input {w}x{h} is not an integer fraction of {W}x{H}')
        f = W // w
        pm = pm.reshape(h, f, w, f, 3).mean(axis=(1, 3)); a = a.reshape(h, f, w, f, 1).mean(axis=(1, 3))
    return pm, a

n = A.first; done = comp = 0
while True:
    src = os.path.join(A.inp, A.fmt % n)
    if not os.path.exists(src): break
    dst = os.path.join(A.out, A.fmt % n)
    t = A.t0 + (n - A.first) / 30.0
    k = int(round((t - OT0) * 30.0))
    L = None; img = None
    if 0 <= k < NK and abs((t - OT0) * 30.0 - k) < 1e-3:
        img = Image.open(src); w, h = img.size
        L = layer(k, w, h)
    if L is None:
        if os.path.exists(dst): os.remove(dst)
        (os.link if A.link else shutil.copyfile)(src, dst)
    else:
        bg = np.asarray(img.convert('RGB'), dtype=np.float64) / 255.0
        pm, a = L
        o = pm + bg * (1.0 - a)
        Image.fromarray(np.clip(np.rint(o * 255.0), 0, 255).astype(np.uint8)).save(dst)
        comp += 1
    n += 1; done += 1
print(f'{done} frames -> {A.out} ({comp} with overlay)')
