# jawneck25.py TAG [k=v] : r23 pjaw. Low-pass fairing of the under-jaw / neck-side skin of the fitted head (edits Vb in build/TAG_fit.npz; backup TAG_fit_prejawneck25.npz, re-runs start
# from it). Why: in PROFILE the model shows pale ridges and creases under the jaw and down the side of the neck (sternomastoid ridge of the base mesh + fit noise; neckfair21 only faired the
# neck FRONT, z > -0.03, and kept its border ring); the drawn neck is a plain soft column with one soft shadow under the jaw.
# How: zone = below the jaw (y < yj, or facing down and y < 1.40), not the tongue / mouth bag, not the open border of the head mesh or its first ring, fading out towards the back of the neck
# (z < zb) and the jaw line. Inside it V = argmin |L V|^2 + alpha |V - V0|^2 (umbrella Laplacian on the skin graph, outside vertices fixed): ridges 2-4 edges wide go, the column shape (wide
# waves) stays; the move is capped. Run AFTER neckfair21 and BEFORE profsil (profsil then puts the midline outline back on the drawn profile).
#   alpha=0.02 yj=1.372 zb=-0.055 cap=0.003 k=1.0
import sys, os, shutil; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl, geoclean
W15 = '/home/jade/Documents/vibesong/work/jade_r15'; TAG = sys.argv[1]; A_ = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fa = lambda k, d: float(A_.get(k, d))
fp = f'{W15}/build/{TAG}_fit.npz'; bk = f'{W15}/build/{TAG}_fit_prejawneck25.npz'
if not os.path.exists(bk): shutil.copy(fp, bk)
st = dict(np.load(bk)); V = st['Vb'].astype(np.float64); V0, tri, A, N0, skin_t = geoclean.topo(); used = np.zeros(len(V), bool); used[tri[skin_t].ravel()] = True
def sstep(a, b_, x): t = np.clip((x - a) / (b_ - a), 0, 1); return t * t * (3 - 2 * t)
fn = np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]]); N = np.zeros_like(V)
for k in range(3): np.add.at(N, tri[skin_t][:, k], fn[skin_t])
N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
tongue = geoclean.zone_tongue(V0, N0, A); yj = fa('yj', 1.372); zb = fa('zb', -0.055)
w = np.maximum(sstep(yj + 0.010, yj, V[:, 1]), sstep(-0.35, -0.70, N[:, 1]) * (V[:, 1] < 1.40) * (V[:, 2] < 0.085)) * sstep(zb - 0.02, zb, V[:, 2]) * (V[:, 1] > fa('ymin', 1.30)) * ~tongue * used
e = np.concatenate([tri[skin_t][:, [0, 1]], tri[skin_t][:, [1, 2]], tri[skin_t][:, [2, 0]]]); As = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V),) * 2).tocsr(); As = ((As + As.T) > 0).astype(np.float64)
deg = np.maximum(np.asarray(As.sum(1)).ravel(), 1); L = sp.eye(len(V)) - sp.diags(1 / deg) @ As
ek = np.sort(e, 1); u_, c_ = np.unique(ek, axis=0, return_counts=True); bord = np.zeros(len(V), bool); bord[u_[c_ == 1].ravel()] = True
if fa('guard', 1) > 0:   # front / 3/4 outline guard: zone vertices on the model's skin silhouette in head_front / head_q34_l / head_q34_r (and their neighbours, fading over two rings) do not move
    from fitlib import T, cam_basis, project, ctx, Scene
    import torch, cv2, nvdiffrast.torch as dr
    S_ = Scene(f'{W15}/build/r13d_base.npz'); tr_ = S_.btri.int(); g = np.zeros(len(V))
    for v in ('head_front', 'head_q34_l', 'head_q34_r'):
        p = T(st['cam_' + v]); Bc = cam_basis(p[0], p[1], p[2]); tg = T(st['camt_' + v]) + p[4] * Bc[0] + p[5] * Bc[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tg)
        clip, pix, _ = project(T(V), cam, 2048); c = clip.clone(); c[:, 1] = -c[:, 1]; rast, _ = dr.rasterize(ctx(), c[None], tr_, (2048, 2048)); tid = rast[0, ..., 3].long().cpu().numpy() - 1
        skt = np.zeros(len(tri) + 1, bool); skt[:len(tri)][skin_t] = True; cov = ((tid >= 0) & skt[np.clip(tid, 0, len(tri))]).astype(np.uint8); mo = (cov - cv2.erode(cov, np.ones((3, 3), np.uint8))) > 0
        dtm = cv2.distanceTransform((~mo).astype(np.uint8), cv2.DIST_L2, 5); q = pix.cpu().numpy().round().astype(int).clip(0, 2047); g = np.maximum(g, (dtm[q[:, 1], q[:, 0]] < fa('guardpx', 8.0)).astype(float))
    g0 = g.copy(); e0 = np.concatenate([tri[skin_t][:, [0, 1]], tri[skin_t][:, [1, 2]], tri[skin_t][:, [2, 0]]])
    for _ in range(2):
        gn = g.copy(); np.maximum.at(gn, e0[:, 0], g[e0[:, 1]] * 0.6); np.maximum.at(gn, e0[:, 1], g[e0[:, 0]] * 0.6); g = gn
    print('JAWNECK25 guard: zone verts on a front / 3/4 outline', int(((g0 > 0) & (w > 0.02)).sum()), flush=True); w = w * (1 - g)
free = (w > 0.02) & ~bord; free &= ~(np.asarray(As @ bord.astype(float)).ravel() > 0)
F = np.nonzero(free)[0]; B = np.nonzero(~free)[0]; LF = L[:, F]; rhs = -(L[:, B] @ V[B]); al = fa('alpha', 0.02)
M = (LF.T @ LF + al * sp.eye(len(F))).tocsc(); lu = spl.splu(M)
Vn = V.copy(); Vn[F] = np.stack([lu.solve(np.asarray(LF.T @ rhs[:, k]).ravel() + al * V[F, k]) for k in range(3)], 1)
d = (Vn - V) * w[:, None] * fa('k', 1.0); d = (d * N).sum(1, keepdims=True) * N   # normal component only: the umbrella Laplacian also slides vertices along the surface (no shape change, but it would drag the expression deltas)
n_ = np.linalg.norm(d, axis=1, keepdims=True); d *= np.minimum(1, fa('cap', 0.003) / np.maximum(n_, 1e-9)); Vo = V + d
mv = np.linalg.norm(d, axis=1) * 1000; m = mv > 0.05
print(f'JAWNECK25 {TAG} zone verts {int(free.sum())} moved {int(m.sum())} mm p50 {np.median(mv[m]):.2f} p90 {np.percentile(mv[m], 90):.2f} max {mv.max():.2f} | |x| extent of the zone mm {np.abs(V[free, 0]).max() * 1000:.0f}', flush=True)
st['Vb'] = Vo.astype(st['Vb'].dtype); np.savez(fp, **st)
