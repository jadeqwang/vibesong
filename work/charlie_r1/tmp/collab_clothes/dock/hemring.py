"""Sleeve hem ring report (xcc_mb*): per side, the tee boundary verts on the sleeve in arm-axis cylinder coords (rest).
usage: hemring.py GARMENTS.npz BODY.glb   prints t (along Arm->ForeArm from the Arm joint) and radius by 30-deg angle bins."""
import sys, numpy as np
sys.path.insert(0, '.')
import glbpose as g
G = np.load(sys.argv[1]); V = G['suit04_tee/V']; F = G['suit04_tee/F']
J = g.joint_pos(g.load(sys.argv[2], meshes=['CharlieBody']), {})
E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1); u_, c_ = np.unique(E, axis=0, return_counts=True); isb = np.zeros(len(V), bool); isb[u_[c_ == 1].ravel()] = True
for side in ('Left', 'Right'):
    a = J[side+'Arm']; u = J[side+'ForeArm']-a; u /= np.linalg.norm(u)
    ref = np.array([0, 1.0, 0]); ref -= (ref@u)*u; ref /= np.linalg.norm(ref); ref2 = np.cross(u, ref)
    d = V-a; t = d@u; q = d-np.outer(t, u); r = np.linalg.norm(q, axis=1); ang = np.degrees(np.arctan2(q@ref2, q@ref))
    hem = isb & (t > 0.06) & (r < 0.12)
    print(side, 'hem verts', int(hem.sum()), 't range %.3f..%.3f' % (t[hem].min(), t[hem].max()), 'u', u.round(3))
    for b in range(-180, 180, 30):
        m = hem & (ang >= b) & (ang < b+30)
        if m.sum(): print('  ang %4d t %.3f..%.3f r %.3f' % (b, t[m].min(), t[m].max(), r[m].mean()))
