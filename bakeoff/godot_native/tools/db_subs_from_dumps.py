#!/usr/bin/env python3
"""(OVL, dance battle) the SmoothSubs-only layer out/db/subs/o%04d.png (s100-s356) WITHOUT a new engine render: cut from the engine
overlay dumps already made (stage out/st/ovl s100-s159, menu battle out/bt/ovl s160-s356; same matte, same index). Everything above
y 860 is dropped: the typing box (y <= ~790), the BUG -> FEATURE tags (y <= 690); the bar lives at y 886-1043. s303 carries the GUARD
flash (white, alpha 0.3, drawn over the bar): the bar of s304 is used (unmixing
was 2.5/255 off); fallback when the next frame also flashes: unmixed (a_s = (a - f) / (1 - f), premult_s = (premult - f*white) / (1 - f)) and the
white field outside the bar dropped. Exact equivalent: bt_ovl_dump.mjs dump out/db/subs 100-356 --only subs (GPU)."""
import json, os
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, '..', 'out'); out = os.path.join(O, 'db', 'subs'); os.makedirs(out, exist_ok=True)
Y0 = 860; meta = []
fl = {m['s']: m.get('flash', 0) for m in json.load(open(os.path.join(O, 'bt', 'ovl', 'meta_160_356.json')))}
for s in range(100, 357):
    src = os.path.join(O, 'st' if s < 160 else 'bt', 'ovl', 'o%04d.png' % s)
    o = np.asarray(Image.open(src).convert('RGBA'), dtype=np.float64) / 255.0
    o[:Y0] = 0
    f = fl.get(s, 0)
    if f > 0 and s + 1 <= 356 and not fl.get(s + 1, 0):   # the unmix is ~2.5/255 off (8-bit matte of a 0.55-alpha box): take the next frame's bar
        o = np.asarray(Image.open(os.path.join(O, 'bt', 'ovl', 'o%04d.png' % (s + 1))).convert('RGBA'), dtype=np.float64) / 255.0; o[:Y0] = 0; src += ' -> next frame'
    elif f > 0:
        a = o[..., 3:4]; pm = o[..., :3] * a
        a2 = np.clip((a - f) / (1 - f), 0, 1); pm2 = np.clip((pm - f) / (1 - f), 0, 1)
        c2 = np.where(a2 > 1 / 255, np.clip(pm2 / np.maximum(a2, 1e-9), 0, 1), 0)
        o = np.concatenate([c2, a2], -1); o[a2[..., 0] <= 1 / 255] = 0
    ys, xs = np.nonzero(o[..., 3] > 0)
    meta.append({'s': s, 'src': os.path.relpath(src, O), 'flashUnmixed': f, 'bbox': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None})
    Image.fromarray(np.clip(np.rint(o * 255), 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(out, 'o%04d.png' % s))
json.dump(meta, open(os.path.join(out, 'meta.json'), 'w'), indent=0)
print(len(meta), 'subs frames ->', out, '| bbox per frame in meta.json')
