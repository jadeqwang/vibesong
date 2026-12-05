# featcard.py TAG : r3 (Max) feature decal cards for the mouth parting and the nose base. Same anime-game cheat as the eye cards: an RGBA crop of each drawing
# (FEATVIEWS, default front + both 3/4) on a grid in that camera's image plane, draped on the visible skin (+FEATOFF), unlit, cross-faded by horizontal view angle
# (paint_lash kinds 3 = front card in per-view mode, 2 = 3/4 card). Appended to build/TAG_lash.npz/.png (run after eyepaint/sidecard, before apply_fit).
# Each card vertex follows its 4 nearest skin vertices through every shape key (apply_fit 'fi/fw'); mouth cards also sink (apply_fit 'sink') with u_mouth-open.
# Why: the lip-contact and nostril triangles fold (back-facing, culled in Godot -> dark seam, corner triangles, torn nostril rims) and their texels are dashed.
import sys, os, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']
Vb = T(st['Vb']); tri = S.btri.long(); skin_t = S.tri_inner < 0.5; RZ = 2048; OFF = float(os.environ.get('FEATOFF', '0.0015'))   # m55: .4 mm let lip-roll geometry poke through; 3 mm hid it
def sstep(a, b_, x): tt = np.clip((x - a) / (b_ - a), 0, 1); return tt * tt * (3 - 2 * tt)
FEATS = {   # name: (centre Godot m, semi-axes x, y (m, in the view plane), feather start (ellipse radius where alpha begins to fall), sink with mouth-open)
    'mouth': (np.array([0.0, float(os.environ.get('MOUTHY', '1.4135')), 0.11]), float(os.environ.get('MOUTHRX', '0.031')), float(os.environ.get('MOUTHRY', '0.006')), float(os.environ.get('MOUTHF0', '0.78')), True),
    'nose': (np.array([0.0, float(os.environ.get('NOSEY', '1.4315')), 0.12]), float(os.environ.get('NOSERX', '0.032')), float(os.environ.get('NOSERY', '0.0125')), float(os.environ.get('NOSEF0', '0.70')), False),
}
FEATS = {k: v for k, v in FEATS.items() if k in os.environ.get('FEATS', 'mouth,nose').split(',')}
VIEWS = os.environ.get('FEATVIEWS', 'head_front,head_q34_l,head_q34_r').split(',')
cards = []
for v in VIEWS:
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    t = target(v); clean = defreckle(t['raw'], t['masks'])[0]; hair = cv2.dilate(t['other'].astype(np.uint8), np.ones((5, 5), np.uint8)) if 'other' in t else None
    fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); front_t = ((fn @ B.T)[:, 2] > 0) & skin_t
    Ve = S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + v])); tf = tri[front_t].int()
    clip, _, _ = project(Vb, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]; rast, _ = dr.rasterize(ctx(), c[None], tf.contiguous(), (RZ, RZ)); qz = ((Vb - tgt) @ B.T)[:, 2:3].contiguous(); zb, _ = dr.interpolate(qz[None], rast, tf.contiguous())
    zb = zb[0, ..., 0].cpu().numpy(); cov = (rast[0, ..., 3] > 0).cpu().numpy()
    for name, (ctr, rx, ry, f0, sink) in FEATS.items():
        qc = ((T(ctr.astype(np.float32)) - tgt) @ B.T).cpu().numpy(); A_ = np.arange(-rx - 0.002, rx + 0.0021, 0.001); Bb = np.arange(-ry - 0.002, ry + 0.0021, 0.001); ga, gb = np.meshgrid(A_, Bb)
        Pg0 = tgt[None] + T((qc[0] + ga).reshape(-1, 1)) * B[0][None] + T((qc[1] + gb).reshape(-1, 1)) * B[1][None]; _, pg, _ = project(Pg0, cam, 1024); pgn = pg.cpu().numpy()
        jx = np.clip((pgn[:, 0] * (RZ / 1024)).astype(int), 0, RZ - 1); jy = np.clip((pgn[:, 1] * (RZ / 1024)).astype(int), 0, RZ - 1); sk = cov[jy, jx].reshape(ga.shape); zs = np.where(sk, zb[jy, jx].reshape(ga.shape), 0.0)
        z = zs.copy(); known = sk.copy()
        for _ in range(400):   # harmonic fill where the front-facing skin has holes (culled folds)
            zp = np.pad(z, 1, mode='edge'); kp = np.pad(known.astype(np.float32), 1, mode='edge')
            num = zp[:-2, 1:-1] * kp[:-2, 1:-1] + zp[2:, 1:-1] * kp[2:, 1:-1] + zp[1:-1, :-2] * kp[1:-1, :-2] + zp[1:-1, 2:] * kp[1:-1, 2:]; dn = kp[:-2, 1:-1] + kp[2:, 1:-1] + kp[1:-1, :-2] + kp[1:-1, 2:]
            upd = (~sk) & (dn > 0); z[upd] = num[upd] / dn[upd]; known = known | upd
        zc = np.maximum(cv2.GaussianBlur(z.astype(np.float32), (0, 0), 0.8), z) + OFF
        Pg = (Pg0 + T(zc.reshape(-1, 1)) * B[2][None]).cpu().numpy()
        x0 = int(np.floor(pgn[:, 0].min())) - 2; x1 = int(np.ceil(pgn[:, 0].max())) + 3; y0 = int(np.floor(pgn[:, 1].min())) - 2; y1 = int(np.ceil(pgn[:, 1].max())) + 3
        yy, xx = np.mgrid[y0:y1, x0:x1]; _, pc_, _ = project(T(ctr[None].astype(np.float32)), cam, 1024); pc_ = pc_[0].cpu().numpy(); ppm = 1024 / float(cam['size'])
        el = np.sqrt(((xx - pc_[0]) / (rx * ppm)) ** 2 + ((yy - pc_[1]) / (ry * ppm)) ** 2); ac = sstep(1.0, f0, el).astype(np.float32)
        if hair is not None and os.environ.get('FEATHAIR'): ac = ac * (1 - hair[y0:y1, x0:x1])   # off by default: the drawing's 'other' class includes the dark lip parting line (it cut a hole along the seam)
        Z = 4; rgb4 = cv2.resize(clean[y0:y1, x0:x1], None, fx=Z, fy=Z, interpolation=cv2.INTER_LANCZOS4); a4 = np.clip(cv2.GaussianBlur(cv2.resize(ac, None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC), (0, 0), 1.5), 0, 1)
        uv = np.stack([(pgn[:, 0] - x0) / (x1 - x0), 1 - (pgn[:, 1] - y0) / (y1 - y0)], 1); nr_, nc_ = ga.shape; tris = []
        for r in range(nr_ - 1):
            for cc in range(nc_ - 1):
                i0 = r * nc_ + cc; i1 = i0 + 1; i2 = i0 + nc_; i3 = i2 + 1; cx = int(round(pgn[[i0, i1, i2, i3], 0].mean() - x0)); cy = int(round(pgn[[i0, i1, i2, i3], 1].mean() - y0))
                if ac[np.clip(cy, 0, ac.shape[0] - 1), np.clip(cx, 0, ac.shape[1] - 1)] > 0.01 or cv2.dilate(ac, np.ones((5, 5), np.uint8))[np.clip(cy, 0, ac.shape[0] - 1), np.clip(cx, 0, ac.shape[1] - 1)] > 0.01: tris += [[i0, i1, i2], [i1, i3, i2]]
        cards.append(dict(P=Pg, uv=uv, tri=np.array(tris, np.int32), rgba=np.dstack([rgb4, (a4 * 255).astype(np.uint8)]), n=B[2].cpu().numpy(), kind=(0 if len(VIEWS) == 1 else 3) if v == 'head_front' else 2, sink=sink))
        print('FEATCARD', v, name, 'tris', len(tris), flush=True)
# r3: profile EAR decal. The fitted ear texture carries the drawn ear ~2 cm off the mesh ear (ghost ear). Jade's ruling: the ear stays where the front drawing puts it,
# repainted cleanly -> cut the drawn ear from each profile drawing and drape it on the mesh ear, shifted by (drawn ear centre - projected mesh ear centre). Kind 1 = side card.
if os.environ.get('EARCARD', '1') == '1':
    wE = b['w_ears']; DRAWN = {'head_profile_l': (622, 445), 'head_profile_r': (450, 445)}; ERX, ERY = float(os.environ.get('EARRX', '70')), float(os.environ.get('EARRY', '95'))
    for v in ('head_profile_l', 'head_profile_r'):
        p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
        t = target(v); clean = defreckle(t['raw'], t['masks'])[0]; hair = cv2.dilate(t['other'].astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
        side = (Vb[:, 0] > 0) if v.endswith('_l') else (Vb[:, 0] < 0); em = torch.as_tensor(wE > 0.5, device=Vb.device) & side
        _, pe, _ = project(Vb[em], cam, 1024); mc = pe.mean(0).cpu().numpy(); dc = np.array(DRAWN[v], np.float32); sh_ = dc - mc
        fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); ft = ((fn @ B.T)[:, 2] > 0) & skin_t; tf = tri[ft].int().contiguous()
        clip, _, _ = project(Vb, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]; rast, _ = dr.rasterize(ctx(), c[None], tf, (RZ, RZ)); qz = ((Vb - tgt) @ B.T)[:, 2:3].contiguous(); zb, _ = dr.interpolate(qz[None], rast, tf)
        zb = zb[0, ..., 0].cpu().numpy(); cov = (rast[0, ..., 3] > 0).cpu().numpy(); ppm = 1024 / float(cam['size'])
        ctr_q = ((Vb[em].mean(0) - tgt) @ B.T).cpu().numpy(); rx, ry = ERX / ppm, ERY / ppm
        A_ = np.arange(-rx - 0.003, rx + 0.0031, 0.0012); Bb = np.arange(-ry - 0.003, ry + 0.0031, 0.0012); ga, gb = np.meshgrid(A_, Bb)
        Pg0 = tgt[None] + T((ctr_q[0] + ga).reshape(-1, 1)) * B[0][None] + T((ctr_q[1] + gb).reshape(-1, 1)) * B[1][None]; _, pg, _ = project(Pg0, cam, 1024); pgn = pg.cpu().numpy()
        jx = np.clip((pgn[:, 0] * (RZ / 1024)).astype(int), 0, RZ - 1); jy = np.clip((pgn[:, 1] * (RZ / 1024)).astype(int), 0, RZ - 1); sk = cov[jy, jx].reshape(ga.shape); zs = np.where(sk, zb[jy, jx].reshape(ga.shape), -9.0)
        z = np.where(sk, zs, 0.0); known = sk.copy()
        for _ in range(300):
            zp = np.pad(z, 1, mode='edge'); kp = np.pad(known.astype(np.float32), 1, mode='edge')
            num = zp[:-2, 1:-1] * kp[:-2, 1:-1] + zp[2:, 1:-1] * kp[2:, 1:-1] + zp[1:-1, :-2] * kp[1:-1, :-2] + zp[1:-1, 2:] * kp[1:-1, 2:]; dn = kp[:-2, 1:-1] + kp[2:, 1:-1] + kp[1:-1, :-2] + kp[1:-1, 2:]
            upd = (~known) & (dn > 0); z[upd] = num[upd] / dn[upd]; known = known | upd
        zc = np.maximum(cv2.GaussianBlur(z.astype(np.float32), (0, 0), 1.0), z) + float(os.environ.get('EAROFF', '0.002'))
        Pg = (Pg0 + T(zc.reshape(-1, 1)) * B[2][None]).cpu().numpy()
        x0 = int(np.floor(pgn[:, 0].min())) - 2; x1 = int(np.ceil(pgn[:, 0].max())) + 3; y0 = int(np.floor(pgn[:, 1].min())) - 2; y1 = int(np.ceil(pgn[:, 1].max())) + 3
        M = np.float32([[1, 0, -sh_[0]], [0, 1, -sh_[1]]]); cs = cv2.warpAffine(clean, M, (1024, 1024), borderMode=cv2.BORDER_REPLICATE); hs = cv2.warpAffine(hair, M, (1024, 1024))   # drawing moved so its ear sits on the mesh ear
        yy, xx = np.mgrid[y0:y1, x0:x1]; el = np.sqrt(((xx - mc[0]) / ERX) ** 2 + ((yy - mc[1]) / ERY) ** 2); ac = (sstep(1.0, 0.75, el) * (1 - hs[y0:y1, x0:x1])).astype(np.float32)
        ac = ac * sk_img if False else ac
        Z = 4; rgb4 = cv2.resize(cs[y0:y1, x0:x1], None, fx=Z, fy=Z, interpolation=cv2.INTER_LANCZOS4); a4 = np.clip(cv2.GaussianBlur(cv2.resize(ac, None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC), (0, 0), 1.5), 0, 1)
        uv = np.stack([(pgn[:, 0] - x0) / (x1 - x0), 1 - (pgn[:, 1] - y0) / (y1 - y0)], 1); nr_, nc_ = ga.shape; tris = []; aq = cv2.dilate(ac, np.ones((5, 5), np.uint8))
        for r in range(nr_ - 1):
            for cc in range(nc_ - 1):
                i0 = r * nc_ + cc; i1 = i0 + 1; i2 = i0 + nc_; i3 = i2 + 1; cx = int(round(pgn[[i0, i1, i2, i3], 0].mean() - x0)); cy = int(round(pgn[[i0, i1, i2, i3], 1].mean() - y0))
                if aq[np.clip(cy, 0, aq.shape[0] - 1), np.clip(cx, 0, aq.shape[1] - 1)] > 0.01: tris += [[i0, i1, i2], [i1, i3, i2]]
        cards.append(dict(P=Pg, uv=uv, tri=np.array(tris, np.int32), rgba=np.dstack([rgb4, (a4 * 255).astype(np.uint8)]), n=B[2].cpu().numpy(), kind=1, sink=False))
        print('FEATCARD', v, 'ear tris', len(tris), 'shift px', np.round(sh_, 1), flush=True)
# append to the Lash cards
lz = dict(np.load(f'{W15}/build/{TAG}_lash.npz')); atl = cv2.imread(f'{W15}/build/{TAG}_lash.png', cv2.IMREAD_UNCHANGED); Ha, Wa = atl.shape[:2]
Hn = max([Ha] + [c_['rgba'].shape[0] for c_ in cards]); Wn = Wa + sum(c_['rgba'].shape[1] for c_ in cards); new = np.zeros((Hn, Wn, 4), np.uint8); new[:Ha, :Wa] = atl
uv0 = lz['uv'].copy(); k0 = np.floor(uv0[:, 0]); uv0[:, 0] = k0 + (uv0[:, 0] - k0) * Wa / Wn; uv0[:, 1] = 1 - (1 - uv0[:, 1]) * Ha / Hn
V_ = [lz['V']]; T_ = [lz['tri']]; UV_ = [uv0]; XB = [lz['xb']]; FOL = [lz['follow']]; NRM = [lz['nrm']]; FI = [lz['fi']]; FW = [lz['fw']]; SINK = [lz['sink'] if 'sink' in lz else np.zeros(len(lz['V']))]
o = len(lz['V']); xo = Wa; Vnp = st['Vb']; skinv = np.unique(b['tri'][S.tri_inner.cpu().numpy() < 0.5])
from scipy.spatial import cKDTree
kd = cKDTree(Vnp[skinv])
for c_ in cards:
    h_, w_ = c_['rgba'].shape[:2]; new[:h_, xo:xo + w_] = c_['rgba']; used = np.unique(c_['tri']); remap = -np.ones(len(c_['P']), np.int64); remap[used] = np.arange(len(used))
    uvp = c_['uv'][used].copy(); uvp[:, 0] = np.clip((xo + uvp[:, 0] * w_) / Wn, 0, 0.9995) + c_['kind']; uvp[:, 1] = 1 - ((1 - uvp[:, 1]) * h_) / Hn; xo += w_
    P = c_['P'][used]; d, j = kd.query(P, k=4); w = 1 / (d + 1e-4); w /= w.sum(1, keepdims=True)
    V_.append(P); T_.append(remap[c_['tri']] + o); UV_.append(uvp); XB.append(np.zeros((len(used), 3))); FOL.append(np.ones(len(used))); NRM.append(np.tile(c_['n'][None], (len(used), 1)))
    FI.append(skinv[j]); FW.append(w); SINK.append(np.full(len(used), 1.0 if c_['sink'] else 0.0)); o += len(used)
cv2.imwrite(f'{W15}/build/{TAG}_lash.png', new)
np.savez(f'{W15}/build/{TAG}_lash.npz', V=np.concatenate(V_), tri=np.concatenate(T_).astype(np.int32), uv=np.concatenate(UV_), fi=np.concatenate(FI), fw=np.concatenate(FW), xb=np.concatenate(XB), follow=np.concatenate(FOL), nrm=np.concatenate(NRM), sink=np.concatenate(SINK))
print('FEATCARD', TAG, 'cards', len(cards), 'atlas', new.shape)
