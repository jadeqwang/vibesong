#!/usr/bin/env python3
"""(OVL, dance battle) build the overlay layer out/db/ovl/o%04d.png (straight RGBA 1920x1080, OUTPUT frame s after the rewind edit,
t = 107.1333 + s/30, s100-s356) from, bottom to top:
  1. the rewind treatment on rewind.s0..s1 (tools/db_ovl_events.json): indigo tint + 2-px scanlines + one VHS tracking band
  2. the engine SmoothSubs bar   out/db/subs/o%04d.png  (bt_ovl_dump.mjs --only subs: no typing box, no tags, no flash)
  3. the game UI                 out/db/ui/u%04d.png    (db_ui.mjs, 384x216, scaled x5 nearest like the engine's battle_ui)
Composite onto Godot frames with: tools/v2_overlay_comp.py IN OUT --battle --ovl out/db/ovl --t0 110.4667 --first 100
  .venv/bin/python tools/db_ovl_build.py [--subs out/db/subs] [--ui out/db/ui] [--out out/db/ovl] [--s 100-356]"""
import argparse, json, os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); OUTD = os.path.join(HERE, '..', 'out', 'db')
ap = argparse.ArgumentParser()
ap.add_argument('--subs', default=os.path.join(OUTD, 'subs')); ap.add_argument('--ui', default=os.path.join(OUTD, 'ui'))
ap.add_argument('--out', default=os.path.join(OUTD, 'ovl')); ap.add_argument('--s', default='100-356')
ap.add_argument('--events', default=os.path.join(HERE, 'db_ovl_events.json'))
A = ap.parse_args(); os.makedirs(A.out, exist_ok=True)
EV = json.load(open(A.events)); RW = EV['rewind']
W, H = 1920, 1080
s0, s1 = map(int, A.s.split('-'))

def over(dst, src):
    """straight-alpha 'over' (float 0..1 RGBA arrays)"""
    sa, da = src[..., 3:4], dst[..., 3:4]
    oa = sa + da * (1 - sa)
    oc = np.where(oa > 0, (src[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-9), 0)
    return np.concatenate([oc, oa], -1)

def rewind_layer(s):
    L = np.zeros((H, W, 4))
    L[..., :3] = np.array([0x2a, 0x22, 0x66]) / 255.0; L[..., 3] = 0.22                       # indigo tint
    y = np.arange(H); dark = ((y // 2) % 2 == 0)
    L[dark, :, :3] = np.array([0x06, 0x06, 0x14]) / 255.0; L[dark, :, 3] = 0.40                       # scanlines (2 px on / 2 px off)
    k = s - RW['s0']; rng = np.random.default_rng(1000 + s)
    hb = 36; yb = int((0.82 - 0.17 * k) * H) % (H - hb)                                              # tracking band, climbs each frame
    band = rng.random((hb, W)) ; m = band > 0.55
    sl = L[yb:yb + hb]; sl[m, :3] = 1.0; sl[m, 3] = 0.35 * band[m]
    return L

n = 0
for s in range(s0, s1 + 1):
    out = np.zeros((H, W, 4))
    if RW['s0'] <= s <= RW['s1']: out = over(out, rewind_layer(s))
    p = os.path.join(A.subs, 'o%04d.png' % s)
    if os.path.exists(p): out = over(out, np.asarray(Image.open(p).convert('RGBA'), dtype=np.float64) / 255.0)
    p = os.path.join(A.ui, 'u%04d.png' % s)
    if os.path.exists(p):
        u = Image.open(p).convert('RGBA'); f = W // u.size[0]
        out = over(out, np.asarray(u.resize((W, H), Image.NEAREST), dtype=np.float64) / 255.0) if f * u.size[0] == W else out
    Image.fromarray(np.clip(np.rint(out * 255), 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(A.out, 'o%04d.png' % s)); n += 1
print(f'{n} layer frames -> {A.out}')
