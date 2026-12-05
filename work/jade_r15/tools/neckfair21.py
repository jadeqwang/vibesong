# neckfair21.py TAG [k=v] : r21 skin. Fairs the neck front and the jaw underside of the fitted head (edits Vb in build/TAG_fit.npz; backup TAG_fit_preneck.npz, re-runs
# start from it). Why: the fit left a horizontal roll across the front of the neck and a step where the jaw underside meets it (the "pale flap under the chin" in 3/4,
# the faceted under-jaw shadow, a goitre bump in profile); no drawing constrains that skin, the drawn neck is a plain soft column.
# How: zone = skinclean's neck / underside zone (below the jaw line and behind the chin, or facing down), jaw-line and chin outline vertices excluded. Inside it the surface
# is replaced (share k) by the thin-plate surface through the zone border: uniform bi-Laplacian, border vertices AND their first ring fixed, so the join is tangent-smooth
# and a column stays a column (a plain Laplacian would shrink the neck). The lower rim of the head mesh (open border) is fixed too.
#   k=0.85 ymin=1.30 (below it nothing moves) cap=0.012 (max move, m)
import sys, os, shutil; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl, geoclean
W15 = '/home/jade/Documents/vibesong/work/jade_r15'; TAG = sys.argv[1]; A_ = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fa = lambda k, d: float(A_.get(k, os.environ.get('S21_NECK_' + k.upper(), d)))
fp = f'{W15}/build/{TAG}_fit.npz'; bk = f'{W15}/build/{TAG}_fit_preneck.npz'
if not os.path.exists(bk): shutil.copy(fp, bk)
st = dict(np.load(bk)); V = st['Vb'].astype(np.float64); V0, tri, A, N0, skin_t = geoclean.topo(); used = np.zeros(len(V), bool); used[tri[skin_t].ravel()] = True
def sstep(a, b_, x): t = np.clip((x - a) / (b_ - a), 0, 1); return t * t * (3 - 2 * t)
fn = np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]]); N = np.zeros_like(V)
for k in range(3): np.add.at(N, tri[skin_t][:, k], fn[skin_t])
N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
tongue = geoclean.zone_tongue(V0, N0, A)
wz = np.maximum(sstep(1.380, 1.372, V[:, 1]) * sstep(0.050, 0.036, V[:, 2]), sstep(-0.45, -0.75, N[:, 1]) * (V[:, 1] < 1.40) * (V[:, 2] < 0.092)) * (V[:, 1] > fa('ymin', 1.30)) * ~tongue * used
# skin-only adjacency (the mouth bag / tongue must not pull)
e = np.concatenate([tri[skin_t][:, [0, 1]], tri[skin_t][:, [1, 2]], tri[skin_t][:, [2, 0]]]); As = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V),) * 2).tocsr(); As = ((As + As.T) > 0).astype(np.float64)
deg = np.maximum(np.asarray(As.sum(1)).ravel(), 1); L = sp.eye(len(V)) - sp.diags(1 / deg) @ As
# open border of the skin (edges used once)
ek = np.sort(e, 1); u_, c_ = np.unique(ek, axis=0, return_counts=True); bord = np.zeros(len(V), bool); bord[u_[c_ == 1].ravel()] = True
free = (wz > 0.5) & (V[:, 2] > fa('zmin', -0.03)) & ~bord; free &= ~(np.asarray(As @ bord.astype(float)).ravel() > 0)
# border of the free set and its first ring stay (C1 join): erode the free set by one ring
ring = np.asarray(As @ (~free & used).astype(float)).ravel() > 0; free &= ~ring
F = np.nonzero(free)[0]; B = np.nonzero(~free)[0]; LF = L[:, F]; rhs = -(L[:, B] @ V[B]); M = (LF.T @ LF).tocsc() + 1e-9 * sp.eye(len(F), format='csc'); lu = spl.splu(M)
Vn = V.copy(); Vn[F] = np.stack([lu.solve(np.asarray(LF.T @ rhs[:, k]).ravel()) for k in range(3)], 1)
d = (Vn - V) * fa('k', 0.85); n_ = np.linalg.norm(d, axis=1, keepdims=True); d *= np.minimum(1, fa('cap', 0.012) / np.maximum(n_, 1e-9)); Vo = V + d
mv = np.linalg.norm(d, axis=1)[F] * 1000
print('NECKFAIR', TAG, 'free verts', len(F), 'moved mm p50 %.2f p95 %.2f max %.2f' % (np.median(mv), np.percentile(mv, 95), mv.max()), 'x-extent change mm %.2f' % ((np.abs(Vo[F][:, 0]).max() - np.abs(V[F][:, 0]).max()) * 1000), flush=True)
st['Vb'] = Vo.astype(st['Vb'].dtype); np.savez(fp, **st)
