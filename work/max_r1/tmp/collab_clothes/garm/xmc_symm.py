# Left/right symmetrise the shirt (round 3: the transferred MH casualsuit came out ~2-3 cm higher on Max's right shoulder,
# which read as a lopsided neck/shoulder join). Each shirt vertex moves half way to the closest point on the x-mirrored shirt
# surface (2 passes), except the front placket overlap (|x| < 3-6 cm at the front), which is meant to be asymmetric.
# usage: xmc_symm.py IN.npz OUT.npz [z0=1.0]
import sys, numpy as np, trimesh
IN, OUT = sys.argv[1:3]; P = dict(z0=1.0)
for kv in sys.argv[3:]: k, v = kv.split('='); P[k] = float(v)
S = dict(np.load(IN, allow_pickle=True)); X = S['X'].copy(); lab = S['lab']
shirt = int(np.argmax([X[lab == c, 2].mean() for c in range(lab.max() + 1)]))
tris = []
for f in S['SF']:
    f = [int(i) for i in f if i is not None and int(i) >= 0]
    if all(lab[i] == shirt for i in f):
        for k in range(1, len(f) - 1): tris.append((f[0], f[k], f[k + 1]))
T = np.array(tris)
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
idx = np.flatnonzero(lab == shirt)
before = X[idx].copy(); Xb = X.copy()
for it in range(2):
    M = X * np.array([-1.0, 1.0, 1.0]); mm = trimesh.Trimesh(M, T[:, ::-1], process=False)
    p = X[idx]; q, d, _ = trimesh.proximity.closest_point(mm, p)
    w = sm((p[:, 2] - P['z0']) / 0.08)
    front = p[:, 1] < 0
    w = w * np.where(front, sm((np.abs(p[:, 0]) - 0.03) / 0.03), 1.0)
    X[idx] = p + 0.5 * w[:, None] * (q - p)
mv = np.linalg.norm(X[idx] - before, axis=1)
S['X'] = X
np.savez(OUT, **S)
def tops(Y):
    r = []
    for x in (0.09, 0.13, 0.16):
        for s in (1, -1):
            m = (lab == shirt) & (abs(Y[:, 0] - s * x) < 0.008) & (Y[:, 2] > 1.1) & (abs(Y[:, 1]) < 0.12)
            r.append(round(float(Y[m, 2].max()) * 100, 1))
    return r
print('SYMM moved max %.1f mm, mean %.1f mm; shoulder tops (+x,-x @ .09/.13/.16) before %s after %s' % (mv.max() * 1000, mv.mean() * 1000, tops(Xb), tops(X)))
