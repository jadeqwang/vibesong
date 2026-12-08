# COPY of neck_fable/audit/xmn_folds.py (Fable's; not edited) that counts only triangles NOT already folded at rest (new_folded/new_strict),
# so head-mesh chin/lip concavities entering the fixed box when the head pitches don't count. Also reports the raw numbers.
# Fold audit for the whole neck zone (Body + MaxBody + MaxNeckTop): box |x| < 0.12, |depth| < 0.12 about the neck, height 1.27 .. 1.40
# (covers the neck sides, front, back, up past the seam ring). Same local test as audit/xmc_inverted.py (face normal vs smoothed
# surface normal < -0.2), plus a stricter one (< 0). Rest pose + every shot pose in SHOTS. usage: xmn_folds.py GLB [SHOTS.json]
import sys, json, numpy as np
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/'
src = open(D + 'audit/xmc_inverted.py').read().split('SEG = [')[0].replace("if m['name'] not in ('Body', 'MaxBody'): continue", "if m['name'] not in ('Body', 'MaxBody', 'MaxNeckTop'): continue")
exec(src)
WHERE = 'where' in sys.argv; NAMES = [m['name'] for m in g.J['meshes'] if m['name'] in ('Body', 'MaxBody', 'MaxNeckTop')]; OFFS = np.cumsum([0] + [len(p) for p in Ps])[:-1]
from scipy.sparse import coo_matrix
REST = None
def folds(X):
    key = np.unique(np.round(X, 5), axis=0, return_inverse=True)[1].ravel(); K = key.max() + 1
    n = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); c = X[F].mean(1); vn = np.zeros((K, 3))
    for k in range(3): np.add.at(vn, key[F[:, k]], n)
    e = np.r_[np.c_[key[F[:, 0]], key[F[:, 1]]], np.c_[key[F[:, 1]], key[F[:, 2]]], np.c_[key[F[:, 2]], key[F[:, 0]]]]
    Adj = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(K, K)).tocsr(); Adj = ((Adj + Adj.T) > 0).astype(float)
    for _ in range(3): vn = vn + Adj @ vn
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12); sn = vn[key[F]].sum(1)
    cs = (n * sn).sum(1) / np.maximum(np.linalg.norm(n, axis=1) * np.linalg.norm(sn, axis=1), 1e-12); area = np.linalg.norm(n, axis=1) > 1e-10
    box = (np.abs(c[:, 0]) < 0.12) & (np.abs(c[:, 2] + 0.013) < 0.12) & (c[:, 1] > 1.27) & (c[:, 1] < 1.40)      # glTF: y up, z = -depth
    if WHERE:
        bad = np.flatnonzero(box & area & (cs < -0.2)); print('  folded: mesh, centre (x, up, -depth), area mm2'); [print('   ', NAMES[np.searchsorted(OFFS, F[t].min(), side='right') - 1], np.round(c[t], 4).tolist(), round(float(np.linalg.norm(n[t]) * 5e5), 2)) for t in bad]
    fold, strict = area & (cs < -0.2), area & (cs < 0)
    r0 = REST if REST is not None else dict(fold=np.zeros_like(fold), strict=np.zeros_like(strict))
    return dict(tris=int(box.sum()), folded=int((box & fold).sum()), strict=int((box & strict).sum()),
                new_folded=int((box & fold & ~r0['fold']).sum()), new_strict=int((box & strict & ~r0['strict']).sum())), dict(fold=fold, strict=strict)
X0, _ = skin({}); r_, REST = folds(X0); res = {'rest': r_}
if len(sys.argv) > 2 and sys.argv[2].endswith('.json'):
    for sh in json.load(open(sys.argv[2])): Xp, _ = skin(sh.get('pose', {})); res[sh['name']] = folds(Xp)[0]
print('NECK FOLDS (new = not folded at rest)', GL.split('/')[-1], json.dumps(res))
