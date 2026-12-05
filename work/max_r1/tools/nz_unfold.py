# nz_unfold.py TAG [x0 x1 y0 y1 z0] : Max r5 nz copy of tools/unfold.py with a BOX zone (|x| in x0..x1, y0 < y < y1, z > z0; default the nose base / sill
# beside the columella above the lip line: .003 .02 1.4165 1.434 .095) instead of spheres. Original header:
# unfold.py TAG : r3 geometry. Skin triangles near the eyes / nose / mouth whose face normal points against the smoothed skin normal there (folds:
# Godot culls their back side and shows the dark bag behind -> the "flake" under the eyes) get their vertices relaxed (umbrella smoothing of the
# folded verts + 1 ring, others fixed) until no fold is left. Edits Vb in build/TAG_fit.npz. UNFOLDR (m, default .05) = zone radius around eyes.
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import geoclean
TAG = sys.argv[1]; fp = f'{W15}/build/{TAG}_fit.npz'; st = dict(np.load(fp)); S = Scene(f'{W15}/build/r13d_base.npz')
V0, tri, A, N, _sk = geoclean.topo(); Vb = st['Vb'].astype(np.float64); ec = st['ec']; A = A.tocsr()
sk = S.tri_inner.cpu().numpy() < 0.5; st_ = tri[sk]; R = float(os.environ.get('UNFOLDR', '0.05'))
ZONES = os.environ.get('UNFOLDZ', 'eyes'); zc = np.array(([ec[0], ec[1]] if 'eyes' in ZONES else []) + ([[0.0, 1.430, 0.110]] if 'nose' in ZONES else []) + ([[0.0, 1.413, 0.105]] if 'mouth' in ZONES else []) + ([[0.045, 1.395, 0.0], [-0.045, 1.395, 0.0], [0.0, 1.37, 0.04]] if 'jaw' in ZONES else []))   # Max: nose base / lip line heights from the fitted landmarks
zr = np.array(([R, R] if 'eyes' in ZONES else []) + ([0.025] if 'nose' in ZONES else []) + ([0.03] if 'mouth' in ZONES else []) + ([0.04, 0.04, 0.04] if 'jaw' in ZONES else []))   # r4 'jaw': behind the jaw angle + under the chin (profile streaks)
import nvdiffrast.torch as dr
BX = [float(a) for a in sys.argv[2:7]] if len(sys.argv) >= 7 else [0.003, 0.02, 1.4165, 1.434, 0.095]
YFIX = float(sys.argv[7]) if len(sys.argv) >= 8 else -1.0   # verts below this height stay fixed (upper-lip vermilion border: moving it smears the lip texture)
VIEWS = os.environ.get('UNFOLDVIEWS', 'head_front,head_q34_l,head_q34_r').split(',')
def vis_back(V):   # skin tris that are visible (no culling) but face away from the camera in a scored view = holes in Godot
    out = set(); Vt = T(V.astype(np.float32)); tt = S.btri.long()
    for v in VIEWS:
        p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
        Ve = S.eyes(T(ec), T(st['es']), T(st['gaze_' + v])); Va = torch.cat([Vt, Ve]); ta = torch.cat([tt, S.etri.long() + len(Vt)]).int()
        clip, _, _ = project(Va, cam, 2048); c = clip.clone(); c[:, 1] = -c[:, 1]; r, _ = dr.rasterize(ctx(), c[None], ta, (2048, 2048)); ids, cnt = np.unique((r[0, ..., 3].long() - 1).cpu().numpy(), return_counts=True)
        fn = torch.cross(Vt[tt[:, 1]] - Vt[tt[:, 0]], Vt[tt[:, 2]] - Vt[tt[:, 0]], dim=1); nv = (fn @ B.T)[:, 2].cpu().numpy()
        k = (ids >= 0) & (ids < len(tt)); ids = ids[k]; cnt = cnt[k]; bad = ids[(nv[ids] < 0) & sk[ids] & (cnt >= 2)]; out |= set(bad.tolist())
    return np.array(sorted(out), np.int64)
def folds_old(V):
    fn = np.cross(V[st_[:, 1]] - V[st_[:, 0]], V[st_[:, 2]] - V[st_[:, 0]]); ar = np.linalg.norm(fn, axis=1) + 1e-15; fu = fn / ar[:, None]
    vn = np.zeros_like(V)
    for j in range(3): np.add.at(vn, st_[:, j], fn)
    for _ in range(3): vn = A @ vn + vn   # smoothed (area weighted, 3 rings)
    vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-15
    d = (fu * vn[st_].mean(1)).sum(1); cen = V[st_].mean(1); near = np.min(np.linalg.norm(cen[:, None] - zc[None], axis=2), 1) < R
    return np.nonzero((d < float(os.environ.get('UNFOLDDOT', '0.2'))) & near)[0]
sk_idx = np.nonzero(sk)[0]; pos = -np.ones(len(sk), np.int64); pos[sk_idx] = np.arange(len(sk_idx))
def folds(V):
    b = vis_back(V); cen = V[tri[b]].mean(1); ax = np.abs(cen[:, 0]); near = (ax > BX[0]) & (ax < BX[1]) & (cen[:, 1] > BX[2]) & (cen[:, 1] < BX[3]) & (cen[:, 2] > BX[4]); return pos[b[near]]
f0 = folds(Vb); print('NZUNFOLD', TAG, 'visible back-facing skin tris', len(f0), [int(sk_idx[i]) for i in f0][:40], flush=True)
import scipy.sparse as sp
e_ = np.concatenate([st_[:, [0, 1]], st_[:, [1, 2]], st_[:, [2, 0]]]); As = sp.coo_matrix((np.ones(len(e_)), (e_[:, 0], e_[:, 1])), shape=(len(Vb), len(Vb))).tocsr(); As = ((As + As.T) > 0).astype(np.float64)   # skin-only neighbours (all-edge Laplacian pulled lip verts into the mouth bag)
Vb0y = Vb[:, 1].copy(); A = As; deg = np.asarray(A.sum(1)).ravel(); moved = np.zeros(len(Vb), bool)
for it in range(int(os.environ.get('UNFOLDIT', '60'))):
    f = folds(Vb)
    if len(f) == 0: break
    m = np.zeros(len(Vb), bool); m[np.unique(st_[f])] = True; m = geoclean.grow(m, A, 1) if it > 10 else m; m &= Vb0y > YFIX; moved |= m
    lap = (A @ Vb) / np.maximum(deg, 1)[:, None]; Vb[m] = 0.5 * Vb[m] + 0.5 * lap[m]
print('NZUNFOLD', TAG, 'iters', it, 'left', len(folds(Vb)), 'verts moved', int(moved.sum()), 'max mm %.2f' % (np.linalg.norm(Vb - st['Vb'], axis=1).max() * 1000), flush=True)
st['Vb'] = Vb.astype(st['Vb'].dtype); np.savez(fp, **st)
_prev = np.load(f'{W15}/build/{TAG}_unfold.npy') if os.path.exists(f'{W15}/build/{TAG}_unfold.npy') else np.zeros(0, np.int64)
np.save(f'{W15}/build/{TAG}_unfold.npy', np.union1d(_prev, sk_idx[f0]))   # body tri ids that were folded: tools/texfill.py inpaints their texels
