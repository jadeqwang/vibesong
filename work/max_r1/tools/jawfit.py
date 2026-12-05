# jawfit.py TAG [k=v ..] : r4 jaw/chin geometry. Smooth local deformation of the lower face (chin underside, throat corner, jaw underside, upper neck front)
# fitted by differentiable silhouette rendering against the drawn skin outline: both profiles (weight 1) + front / 3/4 / high / low (weight W34, keeps
# the jaw edge those views see where it is). The displacement is a membrane: D = fade * delta over the zone (fade 0 at the zone border, smoothstep over RINGS),
# regularised by |L D|^2 (uniform graph Laplacian = bending of the displacement) so it never makes a local dent. Edits Vb in build/TAG_fit.npz
# (apply_fit adds the same displacement to every shape key). Debug: log/jawfit_TAG.jpg (green drawn outline, red before, yellow after; both profiles).
# Args (r4 defaults): iters=600 lr=1e-3 lam=.01 w34=5 sig=.012 (Gaussian smoothing of the displacement) xfree=0 zmin=-.005 rows=480:690 ymin=1.29 ymax=1.40 rings=3 dry=0
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr, geoclean, scipy.sparse as sp
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); g = lambda k, d: type(d)(Aa.get(k, os.environ.get('JAW_' + k.upper(), d)))
fp = f'{W15}/build/{TAG}_fit.npz'; st = dict(np.load(fp)); S = Scene(f'{W15}/build/r13d_base.npz')
V0, tri_np, A, N0, skin_t = geoclean.topo(); V = st['Vb'].astype(np.float64)
ymin, ymax = g('ymin', 1.29), g('ymax', 1.40)
zone = (V[:, 1] > ymin) & (V[:, 1] < ymax) & (V[:, 2] > g('zmin', -0.005)) & (V[:, 2] < g('zmax', 9.0)) & (np.abs(V[:, 0]) < 0.075) & (np.abs(N0).sum(1) > 0) & ~geoclean.zone_tongue(V0, N0, A)
# fade: graph distance (rings) from the zone border, smoothstep to 1 over RINGS rings
ring = np.zeros(len(V)); cur = ~zone
for r in range(1, g('rings', 3) + 1):
    cur = geoclean.grow(cur, A, 1); ring[zone & ~cur] = r
ring[zone & (ring == 0)] = 0
fade = np.clip(np.where(zone, np.where(ring == 0, g('rings', 3) + 1, ring), 0) / (g('rings', 3) + 1), 0, 1); fade = fade * fade * (3 - 2 * fade)
zi = np.nonzero(fade > 0)[0]; print('JAWFIT zone verts', len(zi), flush=True)
Lg = sp.diags(np.asarray(A.sum(1)).ravel()) - A; ring1 = geoclean.grow(fade > 0, A, 1); ri = np.nonzero(ring1)[0]
Lz = Lg[ri][:, zi].tocoo(); Lt = torch.sparse_coo_tensor(T(np.stack([Lz.row, Lz.col]), torch.int64), T(Lz.data), (len(ri), len(zi))).coalesce()
tri = S.btri[S.tri_inner < 0.5].int()
def cam_of(v):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]
    return dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
r0, r1 = [int(x) for x in g('rows', '480:690').split(':')]
VIEWS = []
for v in ('head_profile_l', 'head_profile_r', 'head_front', 'head_q34_l', 'head_q34_r', 'head_q34_low', 'head_q34_high'):
    t = target(v); skin = t['face']; other = cv2.dilate(t['other'].astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    val = np.zeros(skin.shape, bool)
    if 'profile' in v:
        val[r0:r1] = True; cx = np.nonzero(skin[r0:r1].any(0))[0]; FHp = 387.2
        if v.endswith('_l'): val[:, int(cx.min() + 0.55 * FHp):] = False
        else: val[:, :int(cx.max() - 0.55 * FHp)] = False
        w = 1.0
    else: val[540:700] = True; w = g('w34', 5.0)
    val &= ~other; VIEWS.append((v, cam_of(v), T(skin.astype(np.float32)), T(val.astype(np.float32)), w, t['raw']))
Vt = T(V); fd = T(fade[zi])[:, None]; delta = torch.zeros(len(zi), 3, device=DEV, requires_grad=True)
# smooth-by-construction displacement: D = fade * K c, K = row-normalised Gaussian of the 3D distance between zone verts (sigma SIG m): no single-vertex spikes
_P = V[zi]; _d2 = ((_P[:, None] - _P[None]) ** 2).sum(-1); _K = np.exp(-_d2 / (2 * g('sig', 0.012) ** 2)); _K /= _K.sum(1, keepdims=True); K = T(_K)
opt = torch.optim.Adam([delta], lr=g('lr', 1e-3))
def sil(Vx, cam):
    clip, pix, _ = project(Vx, cam, 1024); c = clip.clone(); c[:, 1] = -c[:, 1]
    rast, _ = dr.rasterize(ctx(), c[None], tri, (1024, 1024)); cov = (rast[..., 3:4] > 0).float()
    return dr.antialias(cov, rast, c[None], tri)[0, ..., 0]
def full(dl): D = torch.zeros_like(Vt); D = D.index_add(0, T(zi, torch.int64), fd * dl); return D
with torch.no_grad(): before = {v: (sil(Vt, cam) > 0.5).cpu().numpy() for v, cam, *_ in VIEWS}
lam = g('lam', 0.01); AX = T([g('xfree', 0.0), 1.0, 1.0])   # xfree=0: the jaw moves only in the profile plane (y, z): the front / 3/4 jaw width stays
for it in range(g('iters', 600)):
    D = fd * (K @ delta) * AX; Vx = Vt.index_add(0, T(zi, torch.int64), D); ls = 0; parts = []
    for v, cam, ref, val, w, _ in VIEWS:
        m = sil(Vx, cam); e = ((m - ref) ** 2 * val).sum() / val.sum().clamp(min=1); ls = ls + w * e; parts.append(float(e))
    reg = lam * (torch.sparse.mm(Lt, D) ** 2).sum() + 1.0 * (D ** 2).sum()
    loss = ls + reg; opt.zero_grad(); loss.backward(); opt.step()
    if it % 50 == 0 or it == g('iters', 600) - 1: print(f'JAWFIT it {it} sil ' + ' '.join(f'{p:.4f}' for p in parts) + f' reg {float(reg):.5f} max mm {float(D.norm(dim=1).max()) * 1000:.2f}', flush=True)
with torch.no_grad():
    D = (fd * (K @ delta) * AX).cpu().numpy().astype(np.float64); Vn = V.copy(); Vn[zi] += D
    after = {v: (sil(T(Vn), cam) > 0.5).cpu().numpy() for v, cam, *_ in VIEWS}
_o = np.argsort(-np.linalg.norm(D, axis=1))[:8]; print('JAWFIT top movers', [(int(zi[k]), (V[zi[k]]*1000).round(0).tolist(), (D[k]*1000).round(1).tolist()) for k in _o]); print('JAWFIT throat', [(int(k), (D[list(zi).index(k)] * 1000).round(1).tolist(), round(float(fade[k]),2)) for k in (783, 989, 991, 7684) if k in set(zi)]); print('JAWFIT moved verts', int((np.linalg.norm(D, axis=1) > 1e-4).sum()), 'mean mm %.2f max mm %.2f' % (np.linalg.norm(D, axis=1).mean() * 1000, np.linalg.norm(D, axis=1).max() * 1000))
def outline(m): m = m.astype(np.uint8); return (m - cv2.erode(m, np.ones((3, 3), np.uint8))) > 0
tiles = []
for v, cam, ref, val, w, raw in VIEWS:
    im = raw.copy(); ro = outline(ref.cpu().numpy() > 0.5)
    im[outline(before[v])] = (0, 0, 255); im[outline(after[v])] = (0, 255, 255); im[ro] = (0, 255, 0)
    xs = np.nonzero(ref.cpu().numpy()[560:700].any(0))[0]
    x0 = (max(int(xs.min()) - 40, 0) if v.endswith('_l') else min(int(xs.max()) + 40, 1023) - 300) if 'profile' in v else int(xs.mean()) - 150
    tiles.append(cv2.resize(im[440:740, x0:x0 + 300], None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST))
cv2.imwrite(f'{W15}/log/jawfit_{TAG}.jpg', np.vstack([np.hstack(tiles[:4]), np.hstack(tiles[4:] + [np.zeros_like(tiles[0])])]), [cv2.IMWRITE_JPEG_QUALITY, 88])
if g('dry', 0) == 0: st['Vb'] = Vn.astype(st['Vb'].dtype); np.savez(fp, **st); print('JAWFIT wrote', fp)
