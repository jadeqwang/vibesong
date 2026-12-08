"""Taubin-smooth the tee surface (xcc26+): the drape left low-frequency lumps on the back (shoulder blades, spine) that the lighting
turned into dark mottling. Boundary loops (hems, collar) and their 2-ring stay fixed; shrink-free lambda/mu.
usage: teesmooth.py IN.npz OUT.npz [ITERS=30] [LAM=0.5] [MU=-0.53] [YMIN=-9] (only verts with y > YMIN move)"""
import sys, numpy as np, scipy.sparse as sp
src, dst = sys.argv[1:3]; a_ = sys.argv[3:]
IT = int(a_[0]) if len(a_) > 0 else 30; LAM = float(a_[1]) if len(a_) > 1 else 0.5; MU = float(a_[2]) if len(a_) > 2 else -0.53
YMIN = float(a_[3]) if len(a_) > 3 else -9
import os; KEY = os.environ.get('TS_KEY', 'suit04_tee'); YMAX = float(os.environ.get('TS_YMAX', 9)); ZMAX = float(os.environ.get('TS_ZMAX', 9))   # xcc29: also the jeans seat
Z = dict(np.load(src)); V = Z[KEY+'/V'].astype(np.float64); F = Z[KEY+'/F']; n = len(V)
E = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]
A = sp.csr_matrix((np.ones(2*len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(n, n)); A.data[:] = 1
deg = np.asarray(A.sum(1)).ravel()
Es = np.sort(E, 1); u, c = np.unique(Es, axis=0, return_counts=True); fixed = np.zeros(n, bool); fixed[u[c == 1].ravel()] = True
for _ in range(2): fixed = fixed | ((A @ fixed.astype(float)) > 0)
mv = ~fixed & (V[:, 1] > YMIN) & (V[:, 1] < YMAX) & (V[:, 2] < ZMAX)
V0 = V.copy()
for _ in range(IT):
    for f in (LAM, MU):
        L = (A @ V)/np.maximum(deg, 1)[:, None] - V; V[mv] += f*L[mv]
d = np.linalg.norm(V-V0, axis=1)
Z[KEY+'/V'] = V.astype(Z[KEY+'/V'].dtype); np.savez(dst, **Z)
print('TEESMOOTH moved', int(mv.sum()), 'max %.1f mm p95 %.1f mm' % (d.max()*1000, np.percentile(d[mv], 95)*1000), '->', dst)
