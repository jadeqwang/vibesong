# lidmirror21.py TAG : r21 eyes. The fit left a PIT in the skin beside the character's right eye (outer corner / temple: skin 3-10 mm behind the eyeball cap; the front view
# cannot see depth and the fit hid the eyeball with skin paint). lidcover then had to push those vertices up to 10 mm onto the cap = a pale faceted bump (the "stripe fan").
# Here the pit is filled from the healthy side: on the outer half of that eye, each skin vertex takes the DEPTH (front view axis only: the front outline cannot change, no uv
# drag) of its mirror vertex where that is further forward, eased out over the zone border and smoothed. Edits Vb in build/TAG_fit.npz. Env E21_MIRSIDE (1 = eye index 1, x < 0).
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import geoclean
from scipy.spatial import cKDTree
TAG = sys.argv[1]; fp = f'{W15}/build/{TAG}_fit.npz'; st = dict(np.load(fp)); S = Scene(f'{W15}/build/r13d_base.npz'); V0, tri, A, N, _sk = geoclean.topo(); Vb = st['Vb'].astype(np.float64); ec = st['ec']; e = int(os.environ.get('E21_MIRSIDE', '1'))
p = T(st['cam_head_front']); B2 = cam_basis(p[0], p[1], p[2])[2].cpu().numpy().astype(np.float64); skin_v = np.unique(tri[S.tri_inner.cpu().numpy() < 0.5]); isk = np.zeros(len(Vb), bool); isk[skin_v] = True
mir = cKDTree(V0).query(V0 * np.array([-1.0, 1, 1]))[1]; sgn = np.sign(ec[e][0]); r = np.linalg.norm(Vb - ec[e], axis=1); lat = (Vb[:, 0] - ec[e][0]) * sgn   # > 0 = outer (temple) side
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
w = ss(0.055, 0.040, r) * ss(-0.004, 0.006, lat) * isk; z = Vb @ B2; zm = Vb[mir] @ B2 + (ec[e] @ B2 - ec[1 - e] @ B2) * float(os.environ.get('E21_MIRDZ', '0'))
d = np.clip(zm - z, 0, 0.012) * w; deg = np.asarray(A.sum(1)).ravel()
for _ in range(4): d = np.where(w > 0, 0.5 * d + 0.5 * (A @ d) / np.maximum(deg, 1), d) * (w > 0)
st['Vb'] = (Vb + d[:, None] * B2[None]).astype(st['Vb'].dtype); np.savez(fp, **st)
print('LIDMIRROR21', TAG, 'eye', e, 'verts moved forward', int((d > 0.0003).sum()), 'mm p50 %.2f p90 %.2f max %.2f' % tuple(np.percentile(d[d > 0.0003] * 1000, [50, 90, 100]) if (d > 0.0003).any() else (0, 0, 0)), flush=True)
