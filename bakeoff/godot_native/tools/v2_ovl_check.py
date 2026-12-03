#!/usr/bin/env python3
"""(OVL) parity check of the overlay layer. CHECK_DIR holds full_t<t>.png / noovl_t<t>.png from `v2_ovl_dump.mjs check` (same engine
session, master flags, --mblur 8 --shutter 0.33). For each t:
  A  engine parity: comp(layer, noovl) vs full                       (should be ~0: the layer reproduces what the engine draws)
  B  master parity: comp(layer, noovl) vs master f(k+1)  and  full vs master   (mean |diff| over the overlay region alpha > 0;
     the two should match: whatever remains is the world render / codec, not the overlay)
  C  no-overlay baseline: noovl vs master in the overlay region (how much the overlay region would be off without the layer)
  .venv/bin/python v2_ovl_check.py CHECK_DIR [OVL_DIR] [MASTER_DIR]"""
import sys, os, glob, re, json
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
cd = sys.argv[1]; ovl = sys.argv[2] if len(sys.argv) > 2 else os.path.join(H, '..', 'out/v2/ovl'); mas = sys.argv[3] if len(sys.argv) > 3 else os.path.join(H, '..', 'out/v2/master')
ld = lambda p: np.asarray(Image.open(p).convert('RGB'), dtype=np.float64)
rows = []
for f in sorted(glob.glob(os.path.join(cd, 'full_t*.png'))):
    t = float(re.search(r'full_t([\d.]+)\.png', f).group(1)); k = int(round((t - 94.2) * 30))
    full, no = ld(f), ld(f.replace('full_t', 'noovl_t'))
    o = np.asarray(Image.open(os.path.join(ovl, 'o%04d.png' % (k + 1))).convert('RGBA'), dtype=np.float64)
    a = o[..., 3:4] / 255.0
    comp = np.clip(np.rint(o[..., :3] * a + no * (1 - a)), 0, 255)
    m = ld(os.path.join(mas, 'f%04d.png' % (k + 1)))
    R = a[..., 0] > 0; Rs = a[..., 0] > 0.5; n = int(R.sum())
    mad = lambda x, y, msk: float(np.abs(x - y)[msk].mean()) if msk.any() else 0.0
    r = dict(t=t, k=k, px=n, A_comp_vs_full_all=float(np.abs(comp - full).mean()), A_comp_vs_full_ovl=mad(comp, full, R), A_max=float(np.abs(comp - full).max()),
             A_p99_ovl=float(np.percentile(np.abs(comp - full)[R], 99)) if n else 0.0,
             B_comp_vs_master_ovl=mad(comp, m, R), B_full_vs_master_ovl=mad(full, m, R), B_comp_vs_master_solid=mad(comp, m, Rs),
             C_noovl_vs_master_ovl=mad(no, m, R))
    rows.append(r); print(json.dumps({k2: (round(v, 3) if isinstance(v, float) else v) for k2, v in r.items()}))
    Image.fromarray(np.concatenate([m, comp], 1).astype(np.uint8)).resize((1920, 540)).save(os.path.join(cd, 'sbs_master_comp_t%.3f.jpg' % t))
json.dump(rows, open(os.path.join(cd, 'check.json'), 'w'), indent=1)
