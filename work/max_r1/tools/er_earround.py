# er_earround.py TAG [k=v] : r5 er (EAR5). Ear SHAPE from the profile drawings (position stays: Jade's ruling = the ear matches the FRONT).
# The MakeHuman ear is a small pointed 'elf' ear (tools/er_grey.py); the drawn ear is a round C (broad round top, straight-curved back edge, round lobe).
# In each profile camera plane, the mesh ear's free rim (top / back / lobe) is mapped onto the DRAWN ear outline shape (drawing's skin mask behind the drawn
# attachment line), scaled so the drawn outline has the mesh ear's height and sits on the mesh ear's attachment: every ear vertex is moved radially in that
# plane by R_drawn(theta) / R_mesh(theta) about the attachment centre (depth unchanged), weighted by w_ears (root ring fades out), front sector (attachment) kept.
# Edits Vb in build/TAG_fit.npz (backup TAG_fit_preround.npz). Debug r5/er/earround_TAG.jpg (drawn outline green, mesh before red, after yellow).
# k=v: amt=1.0 hs=1.0 (target height scale) att=30 (px, drawn attachment line in front of the drawn ear centre) bins=72 front=60 (deg half-width of the kept sector) dry=0
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import geoclean
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fa = lambda k, d: float(Aa.get(k, os.environ.get('EARROUND_' + k.upper(), d)))
fp = f'{W15}/build/{TAG}_fit.npz'; st = dict(np.load(fp)); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']
V0, _t, A, N0, _sk = geoclean.topo(); V = st['Vb'].astype(np.float64); used = np.abs(N0).sum(1) > 0
DRAWN = {'head_profile_l': (622, 445), 'head_profile_r': (450, 445)}; NB = int(fa('bins', 72)); out = V.copy(); tiles = []
wE = np.clip(b['w_ears'], 0, 1)
def polar_R(pts, c, nb):   # outline radius per angle bin (max radius), circularly smoothed, gaps filled
    d = pts - c; th = np.arctan2(d[:, 1], d[:, 0]); r = np.linalg.norm(d, axis=1); k = ((th + np.pi) / (2 * np.pi) * nb).astype(int) % nb
    R = np.full(nb, np.nan)
    for i in range(nb):
        if (k == i).any(): R[i] = r[k == i].max()
    ok = ~np.isnan(R); idx = np.arange(nb); R = np.interp(idx, idx[ok], R[ok], period=nb)
    Rs = np.convolve(np.r_[R[-2:], R, R[:2]], np.ones(5) / 5, 'valid'); return np.maximum(Rs, R * 0.9)
for v, (dx, dy) in DRAWN.items():
    s = 1 if v.endswith('_l') else -1; fwd = -1 if v.endswith('_l') else 1   # image-x direction towards the face (front) in this profile
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    side = (V[:, 0] * s > 0) & used; ear = side & (wE > 0.5); mv = side & (wE > 0.02)
    _, pix, _ = project(T(V.astype(np.float32)), cam, 1024); px = pix.cpu().numpy().astype(np.float64)
    e1 = 1e-3; _, pa, _ = project(torch.stack([tgt, tgt + e1 * B[0], tgt + e1 * B[1]]), cam, 1024); pa = pa.cpu().numpy().astype(np.float64); J = np.stack([pa[1] - pa[0], pa[2] - pa[0]], 1) / e1   # d pix / d (a, b)
    Ji = np.linalg.inv(J)
    # drawn ear: skin mask behind the attachment line, rows of the drawn ear
    t = target(v); fm = t['face'].astype(np.uint8); ax_ = dx + fwd * fa('att', 30); H_ = fm.shape[0]
    PL = np.array([(600, 392), (604, 380), (612, 373), (632, 367), (652, 368), (669, 378), (677, 398), (679, 422), (674, 445), (662, 468), (649, 485), (632, 502),
                   (619, 515), (602, 520), (585, 518), (572, 508), (579, 492), (588, 470), (592, 440), (595, 415)], np.float64)   # drawn ear outline, head_profile_l (traced by eye at 3x)
    poly = PL if fwd < 0 else np.stack([2 * 536 - PL[:, 0], PL[:, 1]], 1)   # profile_r: mirrored about x = 536 ((622 + 450) / 2)
    em = np.zeros_like(fm); cv2.fillPoly(em, [poly.astype(np.int32)], 1); ax_ = poly[:, 0].min() if fwd < 0 else poly[:, 0].max()
    ys, xs = np.nonzero(em); dpts = np.stack([xs, ys], 1).astype(np.float64)
    # mesh ear in this view: ear verts; attachment centre = front-most x of the ear, mid height
    ep = px[ear]; mtop, mbot = ep[:, 1].min(), ep[:, 1].max(); dtop, dbot = ys.min(), ys.max()
    sc = (mbot - mtop) / (dbot - dtop) * fa('hs', 1.0)
    mfront = np.percentile(ep[:, 0] * -fwd, 2) * -fwd   # front-most mesh ear x
    cm = np.array([mfront + (-fwd) * 0.30 * (mbot - mtop) * 0.55, (mtop + mbot) / 2])
    cd = np.array([ax_ + (-fwd) * 0.30 * (dbot - dtop) * 0.55, (dtop + dbot) / 2])
    dmap = (dpts - cd) * sc + cm                                 # drawn ear outline moved/scaled onto the mesh ear
    Rm = polar_R(ep, cm, NB); Rd = polar_R(dmap, cm, NB)
    d = px[mv] - cm; th = np.arctan2(d[:, 1], d[:, 0]); k = ((th + np.pi) / (2 * np.pi) * NB) % NB; k0 = np.floor(k).astype(int) % NB; f_ = k - np.floor(k)
    ratio = (Rd / Rm); rat = ratio[k0] * (1 - f_) + ratio[(k0 + 1) % NB] * f_
    fdir = np.degrees(np.abs(np.angle(np.exp(1j * (th - (0 if fwd > 0 else np.pi))))))   # angle away from the front direction
    keepf = np.clip((fdir - fa('front', 60)) / 30, 0, 1)                                   # 0 in the front sector (attachment), 1 on the free rim
    rat = 1 + (np.clip(rat, 0.6, 1.6) - 1) * keepf * fa('amt', 1.0) * np.clip(wE[mv], 0, 1) ** 0.5
    newp = cm + d * rat[:, None]; dpx = newp - px[mv]; dab = dpx @ Ji.T; dw = dab[:, :1] * B[0].cpu().numpy()[None] + dab[:, 1:2] * B[1].cpu().numpy()[None]
    out[np.nonzero(mv)[0]] += dw
    print(f'ERROUND {v} drawn ear px h {dbot - dtop} w {xs.max() - xs.min()} mesh h {mbot - mtop:.0f} scale {sc:.2f} moved {int(mv.sum())} max mm {np.linalg.norm(dw, axis=1).max() * 1000:.2f} mean mm {np.linalg.norm(dw, axis=1).mean() * 1000:.2f}', flush=True)
    im = t['raw'].copy(); im[...] = (im * 0.5).astype(np.uint8)
    _, pix2, _ = project(T(out.astype(np.float32)), cam, 1024); p2 = pix2.cpu().numpy()
    for q in dmap[::7]: cv2.circle(im, (int(q[0]), int(q[1])), 1, (0, 255, 0), -1)
    for q in px[ear]: cv2.circle(im, (int(q[0]), int(q[1])), 1, (0, 0, 255), -1)
    for q in p2[ear]: cv2.circle(im, (int(q[0]), int(q[1])), 1, (0, 255, 255), -1)
    cx, cy = int(cm[0]), int(cm[1]); tiles.append(cv2.resize(im[max(cy - 120, 0):cy + 120, max(cx - 120, 0):cx + 120], (480, 480)))
os.makedirs(f'{W15}/r5/er', exist_ok=True); cv2.imwrite(f'{W15}/r5/er/earround_{TAG}.jpg', np.hstack(tiles))
if fa('dry', 0) == 0:
    if not os.path.exists(f'{W15}/build/{TAG}_fit_preround.npz'): np.savez(f'{W15}/build/{TAG}_fit_preround.npz', **st)
    st['Vb'] = out.astype(st['Vb'].dtype); np.savez(fp, **st); print('ERROUND wrote', fp)
