# jawout27.py TAG [gain=.7 tau=.3 cap=2.0(mm) y0=1.356 y1=1.410 yt=.006 x0=.006 x1=.016 it=40 reach=.016 rounds=2 dry show=FILE] : r24 jaw fork. 3/4 FAR-side lower-jaw outline fit, done as
# nose3's handoff asked: displacement along the vertex NORMAL (never the image plane), far side of each 3/4 view only, as one smooth scalar field: band targets (drawn sdf - model sdf at the
# silhouette band, mm) diffused over the skin graph, then masked to zero on (a) the FRONT-view outline band and everything behind it (signed n.z < z0..z0+.17), (b) the chin / midline zone
# (|x| < x0, full from x1), (c) outside the height window, (d) farther than `reach` from a band vertex, (e) ears / tongue / non-skin; low-passed again after masking. Front outline, profile
# midline (profsil) and the chin are therefore held by construction. Edits Vb in build/TAG_fit.npz (backup TAG_fit_prejawout27.npz; re-runs start from it): LAST prep line (after nosefair23:
# a measuring sculpt needs the final prep shape). Prints the chin / jaw width of the front silhouette at fixed heights before / after.
import sys, os, shutil; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr, geoclean
from scipy.spatial import cKDTree
t = sys.argv[1]; Q = dict(gain=0.7, tau=0.3, cap=2.0, y0=1.362, y1=1.394, yt=0.006, fpin=0.008, zmin=0.04, x0=0.006, x1=0.016, it=40, reach=0.016, rounds=2, z0=0.08); Q.update({k: float(v) for k, v in (x.split('=') for x in sys.argv[2:] if '=' in x and not x.startswith('show='))})
SHOW = ([x[5:] for x in sys.argv if x.startswith('show=')] or [None])[0]; fp = f'{W15}/build/{t}_fit.npz'; bk = f'{W15}/build/{t}_fit_prejawout27.npz'
if not os.path.exists(bk): shutil.copy(fp, bk)
st = dict(np.load(bk)); Vin = st['Vb'].astype(np.float64); V = Vin.copy(); S = Scene(f'{W15}/build/r13d_base.npz'); V0, tri_, A, N0, skt_ = geoclean.topo(); tri = tri_[skt_]; btri = S.btri.int(); R = 4096
ear = np.load(f'{W15}/build/r13d_base.npz', allow_pickle=True)['Body/w_ears'] > 0.3; used = np.zeros(len(V), bool); used[tri.ravel()] = True; tong = geoclean.zone_tongue(V0, N0, A)
E = np.unique(np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), 1), axis=0); deg = np.bincount(E.reshape(-1), minlength=len(V)).astype(np.float64)
def sm(x, a, b): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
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
masks = {v: drawn(v) for v in ('head_front', 'head_q34_l', 'head_q34_r')}; mid = (np.abs(Vin[:, 0]) < 0.004) & used & (Vin[:, 2] > 0.05)
def report(Vx, tag):
    for v in masks:
        cam = fcam(v); m, px = sil(Vx, cam); a, b = np.polyfit(Vx[mid, 1], px[mid, 1], 1); mm = abs(a) / 1000; cx = int(np.median(px[mid, 0])); sd = sdf(masks[v]); mu = m.astype(np.uint8); ys, xs = np.nonzero((mu - cv2.erode(mu, np.ones((3, 3), np.uint8))) > 0); yw = (ys - b) / a
        for side in (-1, 1):
            s = (xs < cx) if side < 0 else (xs >= cx); o = [f'{y:.3f}:{np.median(-sd[ys[k], xs[k]]) / mm:+.1f}' for y in np.arange(1.356, 1.42, 0.008) for k in [s & (yw >= y) & (yw < y + 0.008)] if k.sum() > 5]
            print(f'JAWOUT27 {tag} {v[5:]:6s} {"L" if side < 0 else "R"} outline mm (+ outside): ' + ' '.join(o), flush=True)
        if v == 'head_front': print(f'JAWOUT27 {tag} front silhouette width mm at y: ' + ' '.join(f'{y:.3f}:{(np.nonzero(m[int(a * y + b)])[0].max() - np.nonzero(m[int(a * y + b)])[0].min()) / mm:.2f}' for y in (1.350, 1.358, 1.366, 1.374, 1.39, 1.41)) + f' (chin midline lowest skin vert y {Vx[mid, 1].min():.4f})', flush=True)
        sl = (slice(int(a * 1.42 + b), int(a * 1.35 + b))); print(f'JAWOUT27 {tag} {v[5:]:6s} skin xor px(4096) rows y 1.35-1.42: {int((m[sl] ^ masks[v][sl]).sum())}', flush=True)
report(V, 'before')
for rnd in range(int(Q['rounds'])):
    N = vn(V); stot = np.zeros(len(V)); wtot = np.zeros(len(V))
    for v, far in (('head_q34_l', -1), ('head_q34_r', 1)):
        cam = fcam(v); m0, px = sil(V, cam); sk = masks[v]; c0 = V[used].mean(0); eps = 1e-3
        J = np.stack([(proj(c0[None] + eps * np.eye(3)[k][None], cam)[1][0] - proj(c0[None], cam)[1][0]) / eps for k in range(3)], 1); cdir = np.cross(J[0], J[1]); cdir /= np.linalg.norm(cdir); ppm = np.linalg.norm(J[:, 0])  # px(4096) per metre along x-ish
        ppm = 0.5 * (np.linalg.svd(J, compute_uv=False)[:2].sum()); cx = np.median(px[mid, 0])
        sd_d = sdf(sk); sd_m = sdf(m0); xi = np.clip(px[:, 0].round().astype(int), 0, R - 1); yi = np.clip(px[:, 1].round().astype(int), 0, R - 1)
        band = (np.abs(N @ cdir) < Q['tau']) & (V[:, 1] > Q['y0'] - Q['yt']) & (V[:, 1] < Q['y1'] + Q['yt']) & ~ear & used & ~tong & (np.abs(sd_m[yi, xi]) < 24) & (np.abs(sd_d[yi, xi]) < 48) & (V[:, 2] > Q['zmin']) & (np.abs(V[:, 0]) > Q['x0']) & ((px[:, 0] - cx) * far > 0)
        s = np.clip((sd_d[yi, xi] - sd_m[yi, xi]) / ppm * Q['gain'], -Q['cap'] * 1e-3, Q['cap'] * 1e-3)   # metres along the outward normal (negative = inward)
        w = band * (1 - np.abs(N @ cdir) / Q['tau']).clip(0) ** 2; stot += s * w; wtot += w
        print(f'JAWOUT27 round {rnd} {v[5:]} far band verts {int(band.sum())} |x| mm {1e3 * np.abs(V[band, 0]).min():.0f}-{1e3 * np.abs(V[band, 0]).max():.0f} y {V[band, 1].min():.3f}-{V[band, 1].max():.3f} mean s mm {1e3 * s[band].mean():+.2f} min {1e3 * s[band].min():+.2f} max {1e3 * s[band].max():+.2f}', flush=True)
    camf = fcam('head_front'); mf, pxf = sil(V, camf); sdm_f = sdf(mf); xf = np.clip(pxf[:, 0].round().astype(int), 0, R - 1); yf = np.clip(pxf[:, 1].round().astype(int), 0, R - 1)
    fband = (np.abs(N[:, 2]) < 0.3) & (np.abs(sdm_f[yf, xf]) < 16) & used & ~ear & (V[:, 2] > Q['zmin']) & (V[:, 1] > Q['y0'] - 0.02) & (V[:, 1] < Q['y1'] + 0.03); dfr = cKDTree(V[fband]).query(V)[0] if fband.any() else np.full(len(V), 9.0)
    print(f'JAWOUT27 round {rnd} front pin band verts {int(fband.sum())}', flush=True)
    s = stot / np.maximum(wtot, 1e-9); fix = wtot > 0.05; s[~fix] = 0; s0 = s.copy(); a = np.clip(wtot / 0.3, 0, 1) * 0.5
    def diffuse(s, n, keep=None):
        for _ in range(n):
            q = np.zeros_like(s); np.add.at(q, E[:, 0], s[E[:, 1]]); np.add.at(q, E[:, 1], s[E[:, 0]]); q /= np.maximum(deg, 1); s = 0.5 * s + 0.5 * q
            if keep is not None: s = keep * s0 + (1 - keep) * s
        return s
    s = diffuse(s, int(Q['it']), a)
    dist = cKDTree(V[fix]).query(V)[0] if fix.any() else np.full(len(V), 9.0)
    M = sm(dfr, 0.25 * Q['fpin'], Q['fpin']) * sm(np.abs(V[:, 0]), Q['x0'], Q['x1']) * sm(V[:, 1], Q['y0'] - Q['yt'], Q['y0'] + Q['yt']) * (1 - sm(V[:, 1], Q['y1'] - Q['yt'], Q['y1'] + Q['yt'])) * (1 - sm(dist, 0.6 * Q['reach'], Q['reach'])) * (~ear & used & ~tong)
    s = diffuse(s * M, 6) * (M > 0); V = V + s[:, None] * N
tot = np.linalg.norm(V - Vin, axis=1); print(f'JAWOUT27 {t} moved {int((tot > 2e-6).sum())} verts, max mm {1e3 * tot.max():.2f}, mean of moved {1e3 * tot[tot > 2e-6].mean():.2f}; chin zone |x|<10 mm max move mm {1e3 * tot[np.abs(Vin[:, 0]) < 0.010].max():.3f}', flush=True); report(V, 'after ')
if SHOW:
    # clay sheet: lambert of the skin mesh, before | after, front + both 3/4 (lower face), light from the camera's upper left
    rows = []
    for v in masks:
        cam = fcam(v); tiles = []
        for Vx in (Vin, V):
            clip, px = proj(Vx, cam); c_ = clip.clone(); c_[:, 1] = -c_[:, 1]; rast, _ = dr.rasterize(ctx(), c_[None], T(tri, torch.int64).int(), (R // 2, R // 2)); Nn = T(vn(Vx).astype(np.float32)); n_, _ = dr.interpolate(Nn[None], rast, T(tri, torch.int64).int()); n_ = n_[0].cpu().numpy(); cov = rast[0, ..., 3].cpu().numpy() > 0
            p = st['cam_' + v]; L = np.array([np.sin(p[0]) - 0.35 * np.cos(p[0]), 0.45, np.cos(p[0]) + 0.35 * np.sin(p[0])]); L /= np.linalg.norm(L); sh = (n_ @ L).clip(0) * 0.85 + 0.15; im = np.where(cov, sh * 255, 40).astype(np.uint8)
            a_, b_ = np.polyfit(Vx[mid, 1], px[mid, 1] / 2, 1); tiles.append(im[int(a_ * 1.45 + b_):int(a_ * 1.33 + b_), 500:1550])
        rows.append(np.hstack(tiles))
    w = min(r.shape[1] for r in rows); cv2.imwrite(SHOW, np.vstack([r[:, :w] for r in rows]), [cv2.IMWRITE_JPEG_QUALITY, 90])
if SHOW:
    tiles = []
    for v in masks:
        cam = fcam(v); ref = cv2.resize(cv2.imread(f'/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2/{v}.png'), (R, R), interpolation=cv2.INTER_CUBIC); raw = None
        for Vx, col in ((Vin, (0, 255, 0)), (V, (0, 255, 255))):
            clip, px = proj(Vx, cam); c_ = clip.clone(); c_[:, 1] = -c_[:, 1]; rast, _ = dr.rasterize(ctx(), c_[None], T(tri, torch.int64).int(), (R, R)); z = rast[0, ..., 2].cpu().numpy(); cov = rast[0, ..., 3].cpu().numpy() > 0
            zr = (z.max() - z.min()); gy, gx = np.gradient(np.where(cov, z, z.max())); e = (np.hypot(gx, gy) > 0.004 * zr)
            if raw is None: raw = ref.copy(); a_, b_ = np.polyfit(Vx[mid, 1], px[mid, 1], 1); cxx = int(np.median(px[mid, 0]))
            ref[e] = col
        sl = (slice(int(a_ * 1.43 + b_), int(a_ * 1.34 + b_)), slice(cxx - 560, cxx + 560)); tiles.append(np.hstack([raw[sl], ref[sl]]))
    h = min(x.shape[0] for x in tiles); cv2.imwrite(SHOW.replace('.jpg', '_ov.jpg'), np.vstack([x[:h] for x in tiles]), [cv2.IMWRITE_JPEG_QUALITY, 90])
if 'dry' not in sys.argv: st['Vb'] = V.astype(st['Vb'].dtype); np.savez(fp, **st)
