"""Tee hem length (xcc29+): the rendered hem sat 3 cm (front) to 9 cm (back) below the drawn hem (drawing: hem level at row ~500 in
front, 3/4 and back; jeans waistband + back pockets visible). Lower tee (y < YTOP) is compressed vertically per angle around the torso
so the hem rises by D(theta) = DF at the front .. DB at the back (cosine blend); x/z untouched (tee hangs straight after teehang).
usage: hemlevel.py IN.npz OUT.npz [DF=0.03] [DB=0.09] [YTOP=0.98]"""
import sys, numpy as np
src, dst = sys.argv[1:3]; a = [float(x) for x in sys.argv[3:]]
DF = a[0] if len(a) > 0 else 0.03; DB = a[1] if len(a) > 1 else 0.09; YTOP = a[2] if len(a) > 2 else 0.98
Z = dict(np.load(src)); V = Z['suit04_tee/V'].astype(np.float64); F = Z['suit04_tee/F']
E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1); u, c = np.unique(E, axis=0, return_counts=True); b = np.unique(u[c == 1])
hem = b[V[b, 1] < YTOP - 0.1]; c0 = V[hem][:, [0, 2]].mean(0)
ang = lambda P: np.arctan2(P[:, 0]-c0[0], P[:, 2]-c0[1])      # 0 = front (+z)
NB = 72; th = ang(V[hem]); k = ((th+np.pi)/(2*np.pi)*NB).astype(int) % NB
H = np.full(NB, np.nan)
for i in range(NB):
    if (k == i).any(): H[i] = V[hem[k == i], 1].mean()
ok = ~np.isnan(H); idx = np.arange(NB); H = np.interp(idx, idx[ok], H[ok], period=NB)
low = np.flatnonzero(V[:, 1] < YTOP); tv = ang(V[low]); kv = ((tv+np.pi)/(2*np.pi)*NB).astype(int) % NB
h = H[kv]; D = DB + (DF-DB)*(1+np.cos(tv))/2; t = h + D
V[low, 1] = YTOP - (YTOP - V[low, 1])*(YTOP - t)/np.maximum(YTOP - h, 1e-3)
Z['suit04_tee/V'] = V.astype(Z['suit04_tee/V'].dtype); np.savez(dst, **Z)
print('HEMLEVEL front hem %.3f -> %.3f, back %.3f -> %.3f, verts %d' % (H[NB//2], H[NB//2]+DF, H[0], H[0]+DB, len(low)))
