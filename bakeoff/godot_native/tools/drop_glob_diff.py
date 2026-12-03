#!/usr/bin/env python3
"""(a2) frame-globals parity of drop_bhv's S.glob (look_k8 via look_glob; bhv_dump frame dump out/bhv/<tag>.json) vs the drop export's
tracks.json glob (incl. k8 / fin8), per leaf key max abs error over the frames with a 3D pass; per-pass matrices / previous-sub-frame
DOF uniforms skipped like look_k8_diff.py.   drop_glob_diff.py <tag> [--world ../drop_oracle/world_a2] [--tmax 92.99] [--top 25]"""
import json, argparse, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('tag'); ap.add_argument('--world', default='../drop_oracle/world_a2'); ap.add_argument('--tmax', type=float, default=92.99); ap.add_argument('--top', type=int, default=25); ap.add_argument('--sub', action='store_true')   # --sub: compare against <tag>_sub.json at the snapshot's own sub-frame time (glob.k8.t = the last LookPass.render)
a = ap.parse_args()
D = json.load(open('out/bhv/%s.json' % a.tag)); T = json.load(open(a.world + '/tracks.json'))
if a.sub:
    DS = json.load(open('out/bhv/%s_sub.json' % a.tag)); st = np.array([float(x) for x in DS['t']])
    for i, g in enumerate(T['glob']):
        if g and g.get('k8'): j = int(np.argmin(np.abs(st - g['k8']['t']))); D['frames'][i] = DS['frames'][j] if abs(st[j] - g['k8']['t']) < 1e-5 else D['frames'][i]
SKIP = {'k8.cam', 'k8.look.uInvProj', 'k8.look.uCamWorld', 'k8.look.uShadowM', 'k8.dof.uFocus', 'k8.dof.uAperture', 'lights', 'r5'}
err = {}; miss = set()
def walk(x, y, path):
    if path.lstrip('.') in SKIP: return
    if isinstance(y, dict):
        for k in y:
            if x is None or not isinstance(x, dict) or k not in x: miss.add((path + '.' + k).lstrip('.')); continue
            walk(x[k], y[k], path + '.' + k)
        return
    try: e = float(np.max(np.abs(np.array(x, float).ravel() - np.array(y, float).ravel())))
    except Exception: e = 0.0 if x == y else float('nan')
    p = path.lstrip('.'); err[p] = max(err.get(p, 0.0), e) if e == e else err.get(p, float('nan'))
n = 0
for fr, t, g in zip(D['frames'], D['t'], T['glob']):
    if float(t) > a.tmax or not g: continue
    n += 1; walk(fr['glob'], g, '')
bad = sorted(((v, k) for k, v in err.items() if not (v <= 1e-5)), reverse=True)
print(f'{n} frames, {len(err)} keys compared, {len(bad)} keys with err > 1e-5, {len(miss)} oracle keys not written natively')
for v, k in bad[:a.top]: print(f'  {k:40s} {v:.4g}')
if miss: print('  missing:', sorted(miss)[:12])
