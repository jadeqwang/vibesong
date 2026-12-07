"""Lengthen tee sleeves so the hem covers the painted proxy sleeve at every angle around the arm (+MARGIN). xcc.
usage: sleevext.py IN.npz OUT.npz [name=suit04_tee] [margin_m=0.012]
Per side: arm axis = Arm->ForeArm joints (rest); angle bins of 15 deg; need(angle) = proxy max t - tee hem t + margin;
sleeve verts with t > T0 move along the axis by need(angle) * ramp((t-T0)/(hem t - T0))."""
import sys, numpy as np, glbpose as g
IN, OUT = sys.argv[1], sys.argv[2]; name = sys.argv[3] if len(sys.argv) > 3 else 'suit04_tee'
MARGIN = float(sys.argv[4]) if len(sys.argv) > 4 else 0.010; T0 = 0.03; NB = 24
G = dict(np.load(IN)); V = G[name+'/V'].copy(); F = G[name+'/F']
D = g.load('../../build/p29x1.glb', meshes=['Body']); J = g.joint_pos(D, {})
P = np.vstack([p['V'] for p in D['meshes']['Body'] if p['mat'] == 'Charlie_Charcoal_Proxy'])
e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
ue, cnt = np.unique(e, axis=0, return_counts=True); isb = np.zeros(len(V), bool); isb[ue[cnt == 1].ravel()] = True
for side in ('Left', 'Right'):
    a = J[side+'Arm']; u = J[side+'ForeArm']-a; u /= np.linalg.norm(u)
    ref = np.array([0, 1.0, 0]); ref -= (ref@u)*u; ref /= np.linalg.norm(ref); ref2 = np.cross(u, ref)
    def cyl(X):
        d = X-a; t = d@u; q = d-np.outer(t, u); ang = np.arctan2(q@ref2, q@ref); return t, np.linalg.norm(q, axis=1), ang
    tp, rp, ap = cyl(P); mp = (tp > 0.04) & (rp < 0.09)
    tv, rv, av = cyl(V); sl = (tv > T0) & (rv < 0.12)
    hem = sl & isb & (tv > 0.09) & (rv < 0.09)
    bp = ((ap+np.pi)/(2*np.pi)*NB).astype(int) % NB; bv = ((av+np.pi)/(2*np.pi)*NB).astype(int) % NB
    need = np.zeros(NB); ht = np.zeros(NB)
    for k in range(NB):
        pm = tp[mp & (bp == k)]; hm = tv[hem & (bv == k)]
        if len(hm) == 0: continue
        ht[k] = hm.mean()
        if len(pm): need[k] = max(0.0, pm.max()-hm.mean()+MARGIN)
    # circular smoothing
    need = np.maximum(need, (np.roll(need, 1)+np.roll(need, -1))/2)
    hts = np.where(ht > 0, ht, ht[ht > 0].mean())
    w = np.clip((tv-T0)/(hts[bv]-T0), 0, 1)
    V[sl] += (need[bv]*w)[sl, None]*u
    print(side, 'need mm', (need*1000).round(0).astype(int).tolist())
G[name+'/V'] = V; np.savez(OUT, **G)
