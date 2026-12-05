# er_earfit.py TAG [k=v ..] : r5 er (EAR5). Ear outline fit: smooth local deformation of each ear (MH group w_ears > .5) + RINGS rings of ear root,
# fitted by differentiable silhouette rendering against the drawn skin outline in the views where Jade's ruling holds (the ear matches the FRONT drawing):
# front (w 3), 3/4 L/R (w 2), 3/4 high/low (w 1). Profiles are NOT used (their ear sits 1-2 cm further back). Only pixels in a window around each projected ear,
# never drawn hair pixels (hair covers part of the drawn ear). Displacement = fade * K c (K row-normalised Gaussian of 3D distance, sigma SIG): smooth by construction.
# Main target (n9 probe r5/er/probe_n9.jpg): the lobe hangs ~3-6 mm below the drawn round lobe as a pointed tail in front and 3/4.
# Edits Vb in build/TAG_fit.npz (backup TAG_fit_preear.npz); debug r5/er/earfit_TAG.jpg (green drawn, red before, yellow after).
# Args: iters=300 lr=4e-4 sig=0.006 rings=2 lam=0.01 cap=0.006 (max |D| m) dry=0 ylo (only verts below this y move, default none) views
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr, geoclean, scipy.sparse as sp
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); g = lambda k, d: type(d)(Aa.get(k, os.environ.get('EARFIT_' + k.upper(), d)))
fp = f'{W15}/build/{TAG}_fit.npz'; st = dict(np.load(fp)); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']
V0, tri_np, A, N0, skin_t = geoclean.topo(); V = st['Vb'].astype(np.float64); RG = g('rings', 2)
ear = (b['w_ears'] > 0.5) & (np.abs(N0).sum(1) > 0); zone = geoclean.grow(ear, A, RG) & (np.abs(V[:, 0]) > 0.055) & (np.abs(N0).sum(1) > 0)
if 'ylo' in Aa: zone &= V[:, 1] < float(Aa['ylo'])
if g('noear', 0) == 1: zone &= ~ear   # r5: move only the root skin (the tail below the lobe), not the ear itself
ring = np.zeros(len(V)); cur = ~zone
for r in range(1, RG + 2):
    cur = geoclean.grow(cur, A, 1); ring[zone & ~cur] = r
fade = np.clip(np.where(zone, np.where(ring == 0, RG + 2, ring), 0) / (RG + 2), 0, 1); fade = fade * fade * (3 - 2 * fade)
zi = np.nonzero(fade > 0)[0]; print('EARFIT zone verts', len(zi), 'ear verts', int(ear.sum()), flush=True)
tri = S.btri[S.tri_inner < 0.5].int()
def cam_of(v):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]
    return dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
WV = dict(head_front=g('wf', 3.0), head_q34_l=g('wq', 2.0), head_q34_r=g('wq', 2.0), head_q34_low=g('whl', 1.0), head_q34_high=g('whl', 1.0))
VIEWS = []; Vt0 = T(V)
for v in g('views', 'head_front,head_q34_l,head_q34_r,head_q34_low,head_q34_high').split(','):
    t = target(v); skin = t['face']; other = cv2.dilate(t['other'].astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; cam = cam_of(v)
    _, pix, _ = project(Vt0[torch.as_tensor(ear, device=DEV)], cam, 1024); px = pix.cpu().numpy(); val = np.zeros(skin.shape, bool); wins = []
    for s in (1, -1):
        m = (V[ear][:, 0] * s) > 0; lo = px[m].min(0) - 25; hi = px[m].max(0) + 25; x0, y0 = [int(max(a, 0)) for a in lo]; x1, y1 = [int(min(a, 1023)) for a in hi]
        val[y0:y1, x0:x1] = True; wins.append((x0, y0, x1, y1))
    val &= ~other; VIEWS.append((v, cam, T(skin.astype(np.float32)), T(val.astype(np.float32)), WV.get(v, 1.0), t['raw'], wins))
fd = T(fade[zi])[:, None]; delta = torch.zeros(len(zi), 3, device=DEV, requires_grad=True)
_P = V[zi]; _d2 = ((_P[:, None] - _P[None]) ** 2).sum(-1); _K = np.exp(-_d2 / (2 * g('sig', 0.006) ** 2)); _K /= _K.sum(1, keepdims=True); K = T(_K)
opt = torch.optim.Adam([delta], lr=g('lr', 4e-4)); CAP = g('cap', 0.006)
def sil(Vx, cam):
    clip, pix, _ = project(Vx, cam, 1024); c = clip.clone(); c[:, 1] = -c[:, 1]
    rast, _ = dr.rasterize(ctx(), c[None], tri, (1024, 1024)); cov = (rast[..., 3:4] > 0).float()
    return dr.antialias(cov, rast, c[None], tri)[0, ..., 0]
def disp(): D = fd * (K @ delta); n = D.norm(dim=1, keepdim=True); return D * torch.clamp(CAP / n.clamp(min=1e-9), max=1.0)
zt = T(zi, torch.int64)
with torch.no_grad(): before = {v: (sil(Vt0, cam) > 0.5).cpu().numpy() for v, cam, *_ in VIEWS}
for it in range(g('iters', 300)):
    D = disp(); Vx = Vt0.index_add(0, zt, D); ls = 0; parts = []
    for v, cam, ref, val, w, *_ in VIEWS:
        m = sil(Vx, cam); e = ((m - ref) ** 2 * val).sum() / val.sum().clamp(min=1); ls = ls + w * e; parts.append(float(e))
    reg = 0.3 * (D ** 2).sum()
    loss = ls + reg; opt.zero_grad(); loss.backward(); opt.step()
    if it % 50 == 0 or it == g('iters', 300) - 1: print(f'EARFIT it {it} sil ' + ' '.join(f'{p:.4f}' for p in parts) + f' reg {float(reg):.6f} max mm {float(D.norm(dim=1).max()) * 1000:.2f}', flush=True)
with torch.no_grad():
    D = disp().cpu().numpy().astype(np.float64); Vn = V.copy(); Vn[zi] += D
    after = {v: (sil(T(Vn), cam) > 0.5).cpu().numpy() for v, cam, *_ in VIEWS}
print('EARFIT moved verts', int((np.linalg.norm(D, axis=1) > 1e-4).sum()), 'mean mm %.2f max mm %.2f' % (np.linalg.norm(D, axis=1).mean() * 1000, np.linalg.norm(D, axis=1).max() * 1000))
def outline(m): m = m.astype(np.uint8); return (m - cv2.erode(m, np.ones((3, 3), np.uint8))) > 0
tiles = []
for v, cam, ref, val, w, raw, wins in VIEWS:
    im = raw.copy(); im[outline(before[v])] = (0, 0, 255); im[outline(after[v])] = (0, 255, 255); im[outline(ref.cpu().numpy() > 0.5)] = (0, 255, 0)
    for (x0, y0, x1, y1) in wins:
        if x1 - x0 > 20 and y1 - y0 > 20: tiles.append(cv2.resize(im[y0:y1, x0:x1], (240, int(240 * (y1 - y0) / (x1 - x0)))))
hh = max(t_.shape[0] for t_ in tiles); tiles = [np.pad(t_, ((0, hh - t_.shape[0]), (0, 0), (0, 0))) for t_ in tiles]
os.makedirs(f'{W15}/r5/er', exist_ok=True); cv2.imwrite(f'{W15}/r5/er/earfit_{TAG}.jpg', np.vstack([np.hstack(tiles[:5]), np.hstack(tiles[5:10])]) if len(tiles) == 10 else np.hstack(tiles))
if g('dry', 0) == 0:
    if not os.path.exists(f'{W15}/build/{TAG}_fit_preear.npz'): np.savez(f'{W15}/build/{TAG}_fit_preear.npz', **st)
    st['Vb'] = Vn.astype(st['Vb'].dtype); np.savez(fp, **st); print('EARFIT wrote', fp)
