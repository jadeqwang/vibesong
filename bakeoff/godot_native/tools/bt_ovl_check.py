#!/usr/bin/env python3
"""(OVL, native_battle) parity check of the battle overlay layer out/bt/ovl (v2_ovl_check.py for the s index).
CHECK_DIR holds full_s%04d.png / noovl_s%04d.png from `bt_ovl_dump.mjs check` (master flags; pass mblur 8 for the master's look).
  A  comp(layer, noovl) vs full (engine parity of the layer), over the overlay px (alpha > 0) and the whole frame
  B  comp vs master s%04d and full vs master over the overlay px (should match: the rest is world / codec)
  C  noovl vs master over the overlay px (the error without the layer)
  .venv/bin/python bt_ovl_check.py CHECK_DIR [OVL_DIR] [MASTER_DIR] [--sbs]"""
import sys, os, glob, re, json
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith('--')]; sbs = '--sbs' in sys.argv
cd = args[0]; ovl = args[1] if len(args) > 1 else os.path.join(H, '..', 'out/bt/ovl'); mas = args[2] if len(args) > 2 else os.path.join(H, '..', 'out/bt/master')
ld = lambda p: np.asarray(Image.open(p).convert('RGB'), dtype=np.float64)
rows = []
for f in sorted(glob.glob(os.path.join(cd, 'full_s*.png'))):
    s = int(re.search(r'full_s(\d+)\.png', f).group(1))
    full, no = ld(f), ld(f.replace('full_s', 'noovl_s'))
    o = np.asarray(Image.open(os.path.join(ovl, 'o%04d.png' % s)).convert('RGBA'), dtype=np.float64)
    a = o[..., 3:4] / 255.0
    comp = np.clip(np.rint(o[..., :3] * a + no * (1 - a)), 0, 255)
    m = ld(os.path.join(mas, 's%04d.png' % s))
    R = a[..., 0] > 0; n = int(R.sum())
    mad = lambda x, y, msk: float(np.abs(x - y)[msk].mean()) if msk.any() else 0.0
    r = dict(s=s, px=n, A_all=float(np.abs(comp - full).mean()), A_ovl=mad(comp, full, R),
             A_p99_ovl=float(np.percentile(np.abs(comp - full)[R], 99)) if n else 0.0,
             B_comp_master=mad(comp, m, R), B_full_master=mad(full, m, R), C_noovl_master=mad(no, m, R))
    rows.append(r); print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}))
    if sbs: Image.fromarray(np.concatenate([m, comp], 1).astype(np.uint8)).resize((1920, 540)).save(os.path.join(cd, 'sbs_master_comp_s%04d.jpg' % s))
json.dump(rows, open(os.path.join(cd, 'check.json'), 'w'), indent=1)
