"""Neck cross-section tools for rigid head-body docking (xcc B1). Godot frame (y up, z forward)."""
import numpy as np
NB = 72
def slice_pts(V, F, h):
    E = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; E = np.unique(np.sort(E, 1), axis=0)
    a, b = V[E[:, 0]], V[E[:, 1]]; da, db = a[:, 1]-h, b[:, 1]-h; m = (da*db < 0)
    t = da[m]/(da[m]-db[m]); return a[m]+(b[m]-a[m])*t[:, None]
def neck_loop(V, F, h, xmax=0.075, zc=None):
    P = slice_pts(V, F, h); P = P[np.abs(P[:, 0]) < xmax]
    if zc is not None: P = P[np.abs(P[:, 2]-zc) < 0.09]
    c = np.array([0.0, h, np.median(P[:, 2])]); c[2] = (P[:, 2].max()+P[:, 2].min())/2
    th = np.arctan2(P[:, 0]-c[0], P[:, 2]-c[2]); r = np.hypot(P[:, 0]-c[0], P[:, 2]-c[2])
    bins = ((th+np.pi)/(2*np.pi)*NB).astype(int) % NB; R = np.full(NB, np.nan)
    for k in range(NB):
        s = r[bins == k]
        if len(s): R[k] = s.max()
    ok = ~np.isnan(R); idx = np.arange(NB); R = np.interp(idx, idx[ok], R[ok], period=NB)
    ang = (idx+0.5)/NB*2*np.pi-np.pi
    L = np.c_[c[0]+R*np.sin(ang), np.full(NB, h), c[2]+R*np.cos(ang)]
    per = np.linalg.norm(np.roll(L, -1, 0)-L, axis=1).sum()
    return dict(c=c, R=R, L=L, per=per, w=np.ptp(L[:, 0]), d=np.ptp(L[:, 2]), zf=L[:, 2].max(), zb=L[:, 2].min())
