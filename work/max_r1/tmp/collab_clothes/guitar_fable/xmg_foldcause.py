# Which tris does xmn_folds count in the guitar pose, and were they already "folded" at rest (outside the box)?
# usage: xmg_foldcause.py GLB SHOTS.json SHOTNAME
import sys, json, numpy as np
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/'
GLBP, SH, NAME = sys.argv[1:4]
sys.argv = [sys.argv[0], GLBP]
src = open(D + 'audit/xmc_inverted.py').read().split('SEG = [')[0].replace("if m['name'] not in ('Body', 'MaxBody'): continue", "if m['name'] not in ('Body', 'MaxBody', 'MaxNeckTop'): continue")
exec(src)
NAMES = [m['name'] for m in g.J['meshes'] if m['name'] in ('Body', 'MaxBody', 'MaxNeckTop')]; OFFS = np.cumsum([0] + [len(p) for p in Ps])[:-1]
from scipy.sparse import coo_matrix
def fold_mask(X):
    key = np.unique(np.round(X, 5), axis=0, return_inverse=True)[1].ravel(); K = key.max() + 1
    n = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); c = X[F].mean(1); vn = np.zeros((K, 3))
    for k in range(3): np.add.at(vn, key[F[:, k]], n)
    e = np.r_[np.c_[key[F[:, 0]], key[F[:, 1]]], np.c_[key[F[:, 1]], key[F[:, 2]]], np.c_[key[F[:, 2]], key[F[:, 0]]]]
    Adj = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(K, K)).tocsr(); Adj = ((Adj + Adj.T) > 0).astype(float)
    for _ in range(3): vn = vn + Adj @ vn
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12); sn = vn[key[F]].sum(1)
    cs = (n * sn).sum(1) / np.maximum(np.linalg.norm(n, axis=1) * np.linalg.norm(sn, axis=1), 1e-12); area = np.linalg.norm(n, axis=1) > 1e-10
    box = (np.abs(c[:, 0]) < 0.12) & (np.abs(c[:, 2] + 0.013) < 0.12) & (c[:, 1] > 1.27) & (c[:, 1] < 1.40)
    return box, area & (cs < -0.2), c
sh = [s for s in json.load(open(SH)) if s['name'] == NAME][0]
X0, _ = skin({}); Xp, _ = skin(sh['pose'])
b0, f0, c0 = fold_mask(X0); bp, fp, cp = fold_mask(Xp)
hit = bp & fp
print('posed folded in box', hit.sum(), '| of these folded already at rest (anywhere):', (hit & f0).sum(), '| in rest box:', (hit & b0).sum())
W = W4; jn = np.array(names)
for t in np.flatnonzero(hit)[:200:20]:
    v = F[t, 0]; print(NAMES[np.searchsorted(OFFS, v, side='right') - 1], 'rest c', np.round(c0[t], 3).tolist(), 'posed c', np.round(cp[t], 3).tolist(), 'restfold', bool(f0[t]), 'w', dict(zip(jn[J4[v]], np.round(W[v], 2))))
# per-weight class: Head-dominant vs Neck-mix
hv = F[hit][:, 0]; hw = np.array([W[v][jn[J4[v]] == 'Head'].sum() for v in hv])
print('head weight of folded tris: min %.2f median %.2f; rest heights %.3f..%.3f' % (hw.min(), np.median(hw), c0[hit, 1].min(), c0[hit, 1].max()))
new = np.flatnonzero(hit & ~f0)
nn = np.cross(Xp[F[:, 1]] - Xp[F[:, 0]], Xp[F[:, 2]] - Xp[F[:, 0]])
for t in new: v = F[t, 0]; print('NEW fold', NAMES[np.searchsorted(OFFS, v, side='right') - 1], 'posed c', np.round(cp[t], 4).tolist(), 'area mm2', round(float(np.linalg.norm(nn[t]) * 5e5), 2), 'w', dict(zip(jn[J4[v]], np.round(W[v], 2))))
print('NEW folds (not folded at rest):', len(new))
