#!/usr/bin/env python3
"""(OVL, native_verse2; --stage for native_stage) composite the engine overlay layer (subtitle bar + 绽 type, out/v2/ovl/o%04d.png, straight RGBA 1920x1080,
o(k+1) = song time 94.2 + k/30, made by tools/v2_ovl_dump.mjs) over a Godot PNG sequence, any resolution (1080p or 540p: the layer is
box-filtered in premultiplied space to the input size). out = c*a + bg*(1-a), exactly the engine's straight-alpha blend.

  .venv/bin/python bakeoff/godot_native/tools/v2_overlay_comp.py IN_DIR OUT_DIR [--fmt f%04d.png] [--first 0] [--t0 94.2]
      [--ovl bakeoff/godot_native/out/v2/ovl] [--link]

Input frame number n (from --first, e.g. f0000) is at song time t0 + (n - first)/30. Frames whose time falls outside the layer
(94.2 .. 107.1333) or whose layer is empty are copied unchanged (--link: hard-linked). Output names = input names.
native_stage: --stage (layer out/st/ovl, o%04d = s, t = 107.1333 + s/30), e.g.
  .venv/bin/python bakeoff/godot_native/tools/v2_overlay_comp.py IN OUT --stage --t0 107.1333 --fmt f%04d.png --first 0
native_battle: --battle (layer out/bt/ovl, same s index, s160-s356), e.g. frames f0160.. = s160..:
  .venv/bin/python bakeoff/godot_native/tools/v2_overlay_comp.py IN OUT --battle --t0 112.4667 --fmt f%04d.png --first 160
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
ap.add_argument('--stage', action='store_true', help='(native_stage) layer out/st/ovl: o%%04d = s at 107.1333 + s/30, s1-s2 + s75-s159 '
                'present; frames without a layer file (the card-05 master frames s3-s74) are copied unchanged')
ap.add_argument('--battle', action='store_true', help='(native_battle) layer out/bt/ovl: o%%04d = s at 107.1333 + s/30, s160-s356 '
                'present (subtitle bar, BUG -> FEATURE tags, the GUARD flash s303); frames without a layer file are copied unchanged')
ap.add_argument('--ovl-t0', type=float, default=None, help='song time of overlay index 0 (default 94.2, --stage 3214/30)')
ap.add_argument('--ovl-off', type=int, default=None, help='overlay file number = index + off (default 1, --stage 0)')
A = ap.parse_args()
os.makedirs(A.out, exist_ok=True)
if A.battle:   # (bt) same index as --stage, its own layer dir
    if A.ovl == ap.get_default('ovl'): A.ovl = os.path.join(HERE, '..', 'out', 'bt', 'ovl')
    OT0, NK, OFF, MISSING_OK = 3214 / 30.0, 357, 0, True
elif A.stage:
    if A.ovl == ap.get_default('ovl'): A.ovl = os.path.join(HERE, '..', 'out', 'st', 'ovl')
    OT0, NK, OFF, MISSING_OK = 3214 / 30.0, 160, 0, True
else:
    OT0, NK, OFF, MISSING_OK = 94.2, 389, 1, False
if A.ovl_t0 is not None: OT0 = A.ovl_t0
if A.ovl_off is not None: OFF = A.ovl_off
cache = {}

def layer(k, w, h):
    """premultiplied colour (h,w,3) float and alpha (h,w,1) float in 0..1 for overlay frame k at the input size (None if empty)"""
    p = os.path.join(A.ovl, 'o%04d.png' % (k + OFF))
    if not os.path.exists(p):
        if MISSING_OK: return None
        sys.exit('missing overlay frame ' + p)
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

n = A.first; done = comp = gap = 0
while True:
    src = os.path.join(A.inp, A.fmt % n)
    if not os.path.exists(src):   # (st) gaps allowed (stage: s3-s74 are card-05 master frames): stop after 300 missing in a row
        gap += 1; n += 1
        if gap > 300: break
        continue
    gap = 0
    dst = os.path.join(A.out, A.fmt % n)
    t = A.t0 + (n - A.first) / 30.0
    k = int(round((t - OT0) * 30.0))
    L = None; img = None
    if 0 <= k < NK and abs((t - OT0) * 30.0 - k) < 0.02:   # (st) 0.02: --t0 107.1333 is 1e-3 frames off 3214/30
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
