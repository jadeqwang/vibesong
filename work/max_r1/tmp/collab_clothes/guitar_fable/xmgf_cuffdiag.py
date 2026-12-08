# xmgf: cuff clearance table (shirt radius - skin radius about the forearm axis, per axial x angular bin), rest and posed.
# usage: xmgf_cuffdiag.py BASE.glb POSE.json
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xmg_rig import Rig
r = Rig(sys.argv[1], meshes=('MaxBody', 'MaxShirt')); d = json.load(open(sys.argv[2]))['pose']
nb = r.g.J['accessors'][[m for m in r.g.J['meshes'] if m['name'] == 'MaxBody'][0]['primitives'][0]['indices']]['count'] // 3
vis = np.zeros(len(r.M['MaxBody']['P']), bool); vis[np.unique(r.M['MaxBody']['F'][:nb])] = True
for pose, lab in (({}, 'REST'), (d, 'POSED')):
    Q, X = r.fk(pose); B = r.skin('MaxBody', pose); S = r.skin('MaxShirt', pose)
    for sd in ('Right', 'Left'):
        e = X[sd + 'ForeArm']; h = X[sd + 'Hand']; L = np.linalg.norm(h - e); ax = (h - e) / L
        u = np.cross(ax, [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(ax, u)
        def cyl(P): q = P - e; t = q @ ax; rr = q - np.outer(t, ax); return t, np.linalg.norm(rr, axis=1), np.degrees(np.arctan2(rr @ v, rr @ u))
        sgn = 1 if sd == 'Left' else -1
        mb = (r.M['MaxBody']['P'][:, 0] * sgn > 0.2); ms = (r.M['MaxShirt']['P'][:, 0] * sgn > 0.2)
        tb, rb, ab = cyl(B[mb]); ts, rs, as_ = cyl(S[ms]); vb = vis[mb]
        print(lab, sd, 'forearm L %.3f shirt t range %.3f..%.3f' % (L, ts.min(), ts.max()))
        for t0 in np.arange(-0.06, ts.max() + 0.02, 0.02):
            row = []
            for a0 in range(-180, 180, 45):
                kb = (tb >= t0) & (tb < t0 + 0.02) & (ab >= a0) & (ab < a0 + 45); ks = (ts >= t0) & (ts < t0 + 0.02) & (as_ >= a0) & (as_ < a0 + 45)
                row.append('  .  ' if not (kb.any() and ks.any()) else '%+5.0f' % (1000 * (rs[ks].min() - rb[kb].max())) + ('' if vb[kb].any() else 'h'))
            print('  t %+.2f' % t0, ' '.join(s.rjust(6) for s in row))
