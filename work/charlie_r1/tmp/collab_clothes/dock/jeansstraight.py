"""Straight-leg jeans (xcc26+): the drape followed Max's calves and tapered to 7 cm at the ankle (drawing ~11 cm, straight leg), which
with the A-stance read as knock knees. Per leg, in cylinder coords around the rest Leg(knee)->Foot(ankle) axis, jeans verts below
the knee get radius >= K x the knee radius at that angle (ramped in over RAMP below the knee). Outward only.
usage: jeansstraight.py IN.npz BODY.glb OUT.npz [K=0.92] [RAMP=0.10] [NB=36]"""
import sys, numpy as np
sys.path.insert(0, '.')
import glbpose as g
src, glb, dst = sys.argv[1:4]; K = float(sys.argv[4]) if len(sys.argv) > 4 else 0.92; RAMP = float(sys.argv[5]) if len(sys.argv) > 5 else 0.10
NB = int(sys.argv[6]) if len(sys.argv) > 6 else 36
J = g.joint_pos(g.load(glb, meshes=['CharlieBody']), {})
Z = dict(np.load(src)); V = Z['suit04_jeans/V'].copy()
for s in ('Left', 'Right'):
    k, a = J[s+'Leg'], J[s+'Foot']; u = (a-k)/np.linalg.norm(a-k)
    ref = np.array([1.0, 0, 0]); ref -= (ref@u)*u; ref /= np.linalg.norm(ref); ref2 = np.cross(u, ref)
    leg = np.sign(V[:, 0]) == np.sign(k[0])
    d = V-k; t = d@u; q = d-np.outer(t, u); r = np.linalg.norm(q, axis=1); th = np.arctan2(q@ref2, q@ref)
    b = ((th+np.pi)/(2*np.pi)*NB).astype(int) % NB
    kn = leg & (np.abs(t) < 0.02)
    rk = np.array([r[kn & (b == i)].max() if (kn & (b == i)).any() else np.nan for i in range(NB)])
    ok = ~np.isnan(rk); idx = np.arange(NB); rk = np.interp(idx, idx[ok], rk[ok], period=NB)
    rk = (rk + np.roll(rk, 1) + np.roll(rk, -1))/3
    w = np.clip(t/RAMP, 0, 1)*leg*(t > 0)
    tgt = K*rk[b]; rn = np.where(w > 0, np.maximum(r, r + w*(tgt - r)), r)
    sc = np.where(r > 1e-6, rn/np.maximum(r, 1e-6), 1)
    V = np.where(leg[:, None], k + np.outer(t, u) + q*sc[:, None], V)
    print('JEANSSTRAIGHT', s, 'knee r mean %.1f mm, verts widened %d, max %.1f mm' % (rk.mean()*1000, int((rn > r+1e-4).sum()), (rn-r).max()*1000))
Z['suit04_jeans/V'] = V.astype(Z['suit04_jeans/V'].dtype); np.savez(dst, **Z)
