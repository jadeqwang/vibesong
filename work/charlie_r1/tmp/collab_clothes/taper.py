"""Taper sleeves toward the arm near the hem (xcc). usage: taper.py IN.npz OUT.npz [slack_m=0.012] [t_start=0.09] [ramp_m=0.06]
For sleeve verts (t along Arm->ForeArm > t_start, radial < 0.12) the gap to the Body (nearest Body vert, along the radial
direction) is blended toward SLACK with weight clip((t - t_start)/ramp); never widens."""
import sys, numpy as np, glbpose as g
from scipy.spatial import cKDTree
IN, OUT = sys.argv[1], sys.argv[2]; SL = float(sys.argv[3]) if len(sys.argv) > 3 else 0.012
TS = float(sys.argv[4]) if len(sys.argv) > 4 else 0.09; RAMP = float(sys.argv[5]) if len(sys.argv) > 5 else 0.06; name = 'suit04_tee'
G = dict(np.load(IN)); V = G[name+'/V'].copy()
D = g.load('../../build/p29x1.glb', meshes=['Body']); J = g.joint_pos(D, {})
B = np.vstack([p['V'] for p in D['meshes']['Body']])
for side in ('Left', 'Right'):
    a = J[side+'Arm']; u = J[side+'ForeArm']-a; u /= np.linalg.norm(u)
    d = V-a; t = d@u; q = d-np.outer(t, u); r = np.linalg.norm(q, axis=1)
    sl = (t > TS) & (r < 0.12)
    db = B-a; tb = db@u; qb = db-np.outer(tb, u); rb = np.linalg.norm(qb, axis=1)
    arm = (tb > TS-0.03) & (rb < 0.08)
    # body radius at the same (t, angle): nearest arm vert in (t, unit radial dir * 0.05) space
    key = lambda tt, qq, rr: np.c_[tt, 0.05*qq/np.maximum(rr, 1e-9)[:, None]]
    tr = cKDTree(key(tb[arm], qb[arm], rb[arm])); _, i = tr.query(key(t[sl], q[sl], r[sl]))
    rbody = rb[arm][i]; gap = r[sl]-rbody
    w = np.clip((t[sl]-TS)/RAMP, 0, 1)
    newgap = np.minimum(gap, gap*(1-w)+SL*w)
    V[np.where(sl)[0]] = (a+np.outer(t[sl], u)+q[sl]*((rbody+newgap)/np.maximum(r[sl], 1e-9))[:, None])
    print(side, 'hem gap mm before median %.0f after %.0f' % (np.median(gap[w > 0.9])*1000, np.median(newgap[w > 0.9])*1000))
G[name+'/V'] = V; np.savez(OUT, **G)
