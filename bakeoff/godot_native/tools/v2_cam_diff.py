#!/usr/bin/env python3
"""(v2) camera state parity of v2_bhv (verse-2 shots; copy of drop_cam_diff.py) (tools/bhv_dump.gd --sub 1 -> out/bhv/<tag>_sub.json S.cam) vs the oracle export's motion-blur
sub-frame cameras (frames.json calls[].log k=='sub'), per shot: position err (u), view-direction err (deg), fov / near err.
  drop_cam_diff.py <tag> [--world ../drop_oracle/world_a2]"""
import json, sys, argparse, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('tag'); ap.add_argument('--world', default='../drop_oracle/world_v2a'); a = ap.parse_args()
D = json.load(open('out/bhv/%s_sub.json' % a.tag)); F = json.load(open(a.world + '/frames.json'))
nt = np.array([float(x) for x in D['t']])
def fwd(q):
    x, y, z, w = q; return np.array([-(2 * (x * z + w * y)), -(2 * (y * z - w * x)), -(1 - 2 * (x * x + y * y))])
SHOTS = [("C1", 94.2, 96.659), ("C2", 96.659, 98.292), ("C3", 98.292, 100.735), ("C4", 100.735, 101.0), ("F", 101.0, 101.9667), ("B1", 101.9667, 102.768), ("B2", 102.768, 103.581), ("FP", 103.581, 104.803), ("K", 104.803, 107.3)]
R = {s[0]: {'n': 0, 'p': 0.0, 'dir': 0.0, 'fov': 0.0, 'near': 0.0, 'worst_t': None} for s in SHOTS}
for c in F['calls']:
    for x in c['log']:
        if x['k'] != 'sub' or not x['cam'].get('persp'): continue
        t = float(x['t']); j = int(np.argmin(np.abs(nt - t)))
        if abs(nt[j] - t) > 1e-6: continue
        nc = D['frames'][j]['cam']; oc = x['cam']
        if not nc: continue
        sh = next(s[0] for s in SHOTS if s[1] - 1e-6 <= t < s[2] - 1e-6)
        r = R[sh]; r['n'] += 1
        pe = float(np.abs(np.array(nc['p']) - np.array(oc['p'])).max())
        d0, d1 = fwd(nc['q']), fwd(oc['q']); de = float(np.degrees(np.arccos(np.clip(np.dot(d0, d1) / np.linalg.norm(d0) / np.linalg.norm(d1), -1, 1))))
        if pe > r['p']: r['p'] = pe; r['worst_t'] = round(t, 4)
        r['dir'] = max(r['dir'], de); r['fov'] = max(r['fov'], abs(nc['fov'] - oc['fov'])); r['near'] = max(r['near'], abs(nc['near'] - oc['near']))
for k, r in R.items():
    if r["n"]: print(f"{k}: {r['n']:4d} sub-frames  pos {r['p']:.3g} u  dir {r['dir']:.3g} deg  fov {r['fov']:.3g}  near {r['near']:.3g}  (worst pos at t {r['worst_t']})")
