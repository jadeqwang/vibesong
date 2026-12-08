"""Planar sleeve hems (xcc_mb*): after sleevext + drape the hem ring wandered (t along the arm .117-.193 m: the short sector shows
the arm up into the sleeve = the ragged/notched sleeve ends). Per side, in arm-axis cylinder coords (rest Arm->ForeArm), sleeve verts
are remapped along the axis so the hem lies on one plane perpendicular to the arm at TH (default: the current max = extend only).
usage: hemplane.py IN.npz BODY.glb OUT.npz [TH=max] [T0=0.03]"""
import sys, numpy as np
sys.path.insert(0, '.')
import glbpose as g
src, glb, dst = sys.argv[1:4]; THa = sys.argv[4] if len(sys.argv) > 4 else 'max'; T0 = float(sys.argv[5]) if len(sys.argv) > 5 else 0.03
Z = dict(np.load(src)); V = Z['suit04_tee/V'].copy(); F = Z['suit04_tee/F']
J = g.joint_pos(g.load(glb, meshes=['CharlieBody']), {})
E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1); u_, c_ = np.unique(E, axis=0, return_counts=True); isb = np.zeros(len(V), bool); isb[u_[c_ == 1].ravel()] = True
NB = 36
for side in ('Left', 'Right'):
    a = J[side+'Arm']; u = J[side+'ForeArm']-a; u /= np.linalg.norm(u)
    ref = np.array([0, 1.0, 0]); ref -= (ref@u)*u; ref /= np.linalg.norm(ref); ref2 = np.cross(u, ref)
    d = V-a; t = d@u; q = d-np.outer(t, u); r = np.linalg.norm(q, axis=1); ang = np.arctan2(q@ref2, q@ref)
    sl = (t > T0) & (r < 0.12) & (np.sign(V[:, 0]) == (1 if side == 'Left' else -1))
    hem = sl & isb & (t > 0.06)
    ctr = (np.arange(NB)+0.5)/NB*2*np.pi-np.pi; b = ((ang+np.pi)/(2*np.pi)*NB).astype(int) % NB
    hb = np.array([t[hem & (b == k)].mean() if (hem & (b == k)).any() else np.nan for k in range(NB)]); ok = ~np.isnan(hb)
    xc = np.r_[ctr[ok]-2*np.pi, ctr[ok], ctr[ok]+2*np.pi]; yc = np.r_[hb[ok]]*np.ones(3)[:, None] if False else np.tile(hb[ok], 3)
    o = np.argsort(xc); h = np.interp(ang, xc[o], yc[o])
    h = np.where(hem, t, h)                        # hem verts map exactly onto the plane
    TH = t[hem].max() if THa == 'max' else float(THa)
    newt = np.where(sl, T0 + (t-T0)*(TH-T0)/np.maximum(h-T0, 1e-3), t)
    V += ((newt-t)*sl)[:, None]*u
    print('HEMPLANE', side, 'hem t %.3f..%.3f -> %.3f' % (t[hem].min(), t[hem].max(), TH), 'verts', int(sl.sum()))
Z['suit04_tee/V'] = V.astype(Z['suit04_tee/V'].dtype); np.savez(dst, **Z)
