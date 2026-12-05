# jawout26.py TAG [gain=1 tau=.3 cap=1.5(mm) it=6 y0=1.348 y1=1.44 rounds=2 show=FILE] : r23 nose3. PREP-stage port of skin2's tmp/r25_skin/jawfit.py (which worked on the final mesh as a
# late step: 3/4 skin IoU up, but the paint slid). Here the same 3/4 jaw-outline fit edits Vb in build/TAG_fit.npz BEFORE every texture step (backup TAG_fit_prejawout26.npz; re-runs start
# from it). For head_q34_l / head_q34_r: skin vertices of the outline band (|n.c| < tau, jaw height window, not ears, near the model's skin silhouette and the drawn skin edge) move in the
# image plane onto the drawn skin edge (signed-distance difference), capped; the field is diffused (band values re-imposed) and faded to zero on the FRONT-view outline band (|n.z| small), so
# the front outline stays. Run AFTER profsil (it only touches the 3/4 outline band; midline untouched: |x| > 12 mm).
import sys, os, shutil; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr, geoclean
t = sys.argv[1]; Q = dict(gain=1.0, tau=0.3, cap=1.5, it=6, y0=1.348, y1=1.44, rounds=2); Q.update({k: float(v) for k, v in (x.split('=') for x in sys.argv[2:] if '=' in x and not x.startswith(('show=', 'views=')))}); VIEWS = ['head_' + x for x in ([x[6:] for x in sys.argv if x.startswith('views=')] or ['front,q34_l,q34_r'])[0].split(',')]   # views=q34_l,q34_r = skin2's original (front outline band then protected)
SHOW = ([x[5:] for x in sys.argv if x.startswith('show=')] or [None])[0]; fp = f'{W15}/build/{t}_fit.npz'; bk = f'{W15}/build/{t}_fit_prejawout26.npz'
if not os.path.exists(bk): shutil.copy(fp, bk)
st = dict(np.load(bk)); Vin = st['Vb'].astype(np.float64); V = Vin.copy(); S = Scene(f'{W15}/build/r13d_base.npz'); V0, tri_, A, N0, skt_ = geoclean.topo(); tri = tri_[skt_]; btri = S.btri.int(); R = 4096
ear = np.load(f'{W15}/build/r13d_base.npz', allow_pickle=True)['Body/w_ears'] > 0.3; used = np.zeros(len(V), bool); used[tri.ravel()] = True; tong = geoclean.zone_tongue(V0, N0, A)
E = np.unique(np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), 1), axis=0); deg = np.bincount(E.reshape(-1), minlength=len(V)).astype(np.float64)
def vn(V):
    fn = np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, tri[:, k], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
def fcam(v):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); return dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1])
def proj(Vx, cam): clip, pix, _ = project(T(Vx.astype(np.float32)), cam, 1024); return clip, pix.cpu().numpy() * (R / 1024)
sktab = np.zeros(len(tri_) + 1, bool); sktab[:len(tri_)][skt_] = True
def sil(Vx, cam):
    clip, px = proj(Vx, cam); c_ = clip.clone(); c_[:, 1] = -c_[:, 1]; rast, _ = dr.rasterize(ctx(), c_[None], btri, (R, R)); tid = rast[0, ..., 3].long().cpu().numpy() - 1; return (tid >= 0) & sktab[np.clip(tid, 0, len(tri_))], px
def sdf(m): m = m.astype(np.uint8); return cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)   # + inside
def drawn(v): return cv2.resize(np.load(f'{W15}/metric/ref/{v}_masks.npz')['skin'].astype(np.float32), (R, R), interpolation=cv2.INTER_CUBIC) > 0.5
masks = {v: drawn(v) for v in ('head_front', 'head_q34_l', 'head_q34_r')}
def xors(Vx, tag):
    for v in masks:
        cam = fcam(v); m, px = sil(Vx, cam); jw = (Vin[:, 1] > Q['y0']) & (Vin[:, 1] < Q['y1']) & ~ear & (Vin[:, 2] > -0.02) & used; _, p0 = proj(Vin, cam)
        sl = (slice(int(p0[jw, 1].min()), int(p0[jw, 1].max())), slice(max(int(p0[jw, 0].min()) - 20, 0), min(int(p0[jw, 0].max()) + 20, R))); sk = masks[v]
        print(f'JAWOUT26 {tag} {v[5:]:6s} jaw window xor px(4096) {int((m[sl] ^ sk[sl]).sum())} over {int((m[sl] & ~sk[sl]).sum())} miss {int((sk[sl] & ~m[sl]).sum())}', flush=True)
xors(V, 'before')
for rnd in range(int(Q['rounds'])):
    N = vn(V); dtot = np.zeros_like(V); wtot = np.zeros(len(V))
    for v in VIEWS:
        cam = fcam(v); m0, px = sil(V, cam); sk = masks[v]; c0 = V[used].mean(0); eps = 1e-3
        J = np.stack([(proj(c0[None] + eps * np.eye(3)[k][None], cam)[1][0] - proj(c0[None], cam)[1][0]) / eps for k in range(3)], 1); cdir = np.cross(J[0], J[1]); cdir /= np.linalg.norm(cdir); Jp = np.linalg.pinv(J)
        sd_d = sdf(sk); sd_m = sdf(m0); gy, gx = np.gradient(cv2.GaussianBlur(sd_d, (0, 0), 3)); xi = np.clip(px[:, 0].round().astype(int), 0, R - 1); yi = np.clip(px[:, 1].round().astype(int), 0, R - 1)
        band = (np.abs(N @ cdir) < Q['tau']) & (V[:, 1] > Q['y0']) & (V[:, 1] < Q['y1']) & ~ear & used & ~tong & (np.abs(sd_m[yi, xi]) < 24) & (np.abs(sd_d[yi, xi]) < 32) & (V[:, 2] > -0.02) & (np.abs(V[:, 0]) > 0.012)
        g = np.stack([gx[yi, xi], gy[yi, xi]], 1); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9); dpx = -(sd_d[yi, xi] - sd_m[yi, xi])[:, None] * g
        dw = (Jp @ dpx.T).T * Q['gain']; ln = np.linalg.norm(dw, axis=1); dw *= np.minimum(1.0, Q['cap'] * 1e-3 / np.maximum(ln, 1e-12))[:, None]
        w = band * (1 - np.abs(N @ cdir) / Q['tau']).clip(0) ** 2; dtot += dw * w[:, None]; wtot += w
        print(f'JAWOUT26 round {rnd} {v[5:]} band verts {int(band.sum())} mean |d| mm {1e3 * np.linalg.norm(dw[band], axis=1).mean():.2f} outline offset px(1024) mean {np.mean(sd_d[yi, xi][band] - sd_m[yi, xi][band]) / 4:+.2f}', flush=True)
    d = dtot / np.maximum(wtot, 1e-9)[:, None]; fix = wtot > 0.05; d[~fix] = 0; d0 = d.copy(); a = np.clip(wtot / 0.05, 0, 1)
    for _ in range(int(Q['it'])):
        s = np.zeros_like(d); np.add.at(s, E[:, 0], d[E[:, 1]]); np.add.at(s, E[:, 1], d[E[:, 0]]); s /= np.maximum(deg, 1)[:, None]; d = 0.5 * d + 0.5 * s; d = a[:, None] * (0.5 * d0 + 0.5 * d) + (1 - a[:, None]) * d
    pz = np.clip((np.abs(N[:, 2]) - Q.get('z0', 0.08)) / 0.17, 0, 1); pz = pz * pz * (3 - 2 * pz); d *= (pz[:, None] if 'head_front' not in VIEWS else 1.0); d[ear | ~used | tong] = 0; d[V[:, 1] > Q['y1'] + 0.01] = 0; d[np.abs(V[:, 0]) < 0.008] = 0; V = V + d
tot = np.linalg.norm(V - Vin, axis=1); print(f'JAWOUT26 {t} moved {int((tot > 2e-6).sum())} verts, max mm {1e3 * tot.max():.2f}', flush=True); xors(V, 'after ')
if SHOW:
    tiles = []
    for v in masks:
        cam = fcam(v); (m0, px), (m1, _) = sil(Vin, cam), sil(V, cam); jw = (Vin[:, 1] > Q['y0']) & (Vin[:, 1] < Q['y1']) & ~ear & (Vin[:, 2] > -0.02) & used
        sl = (slice(int(px[jw, 1].min()), int(px[jw, 1].max())), slice(max(int(px[jw, 0].min()) - 20, 0), min(int(px[jw, 0].max()) + 20, R)))
        ref = cv2.resize(cv2.imread(f'/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2/{v}.png'), (R, R), interpolation=cv2.INTER_CUBIC)[sl].copy(); k = np.ones((3, 3), np.uint8)
        for m, col in ((masks[v], (0, 0, 255)), (m0, (0, 255, 0)), (m1, (0, 255, 255))):
            a_ = m[sl].astype(np.uint8); ref[(a_ - cv2.erode(a_, k)) > 0] = col
        tiles.append(cv2.resize(ref, (900, int(900 * ref.shape[0] / ref.shape[1]))))
    h = min(x.shape[0] for x in tiles); cv2.imwrite(SHOW, np.hstack([x[:h] for x in tiles]), [cv2.IMWRITE_JPEG_QUALITY, 90])
if not [x for x in sys.argv if x == 'dry']: st['Vb'] = V.astype(st['Vb'].dtype); np.savez(fp, **st)
