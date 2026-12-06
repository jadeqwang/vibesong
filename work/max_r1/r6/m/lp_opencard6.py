# r6/m/lp_opencard6.py : copy of tools/lp_opencard.py + MOUTH6DIL (r6 mouth fork)
# tools/lp_opencard.py TAG [SHOT] : r5 lp branch (LIP5, env LPOC=IN,OUT px): = tools/mo_opencard.py (same card geometry, from the OCDIL mask) but the card ALPHA ends on the lips:
# 1 inside the outer-lip hull dilated IN px, smoothstep to 0 at OUT px (distance transform), instead of the Gaussian-feathered OCDIL ring that left a blurred halo on the cheek.
# --- original header (tools/mo_opencard.py TAG [SHOT] : r5 mouth branch (MOUTH5). OPEN-MOUTH decal card, the open-mouth twin of featcard's closed mouth card and of the closed-eye cards:
# the drawn open mouth (outer-lip mediapipe hull of the SHOT drawing, default head_front_sing, dilated + feathered) cut from the drawing, on a grid in that shot's
# camera plane, draped on the POSED mesh (n9 base keys at the shot's weights; harmonic fill across the opening) + OCOFF. Appended to build/TAG_lash.npz/.png with
# field 'ocard' = 1 (kind 0 = front card, fades only side-on). r5/mo/mo_mouth.py ocard=1 then collapses it to a point behind the mouth in the basis and every key
# and lets u_mouth-open bring it out (exact at the shot's mouth-open weight). Why: n9's open mouths were projection junk (folded inner lips, skin-textured bag).
import sys, os, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; SHOT = sys.argv[2] if len(sys.argv) > 2 else 'head_front_sing'; OFF = float(os.environ.get('OCOFF', '0.002')); RZ = 2048
S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']; tri = S.btri.long(); skin_t = S.tri_inner < 0.5
bz = np.load(os.environ.get('OCBASE', f'{W15}/build/mo_n9base.npz'))   # frozen: n9's exported base (Body keys) = the posed sing geometry the card drapes on; names = [str(x) for x in bz['Body/key_names']]; V0 = bz['Body/V']; K = bz['Body/keys']; n0 = len(S.D['Body']['V'])
names = [str(x) for x in bz['Body/key_names']]; V0 = bz['Body/V']; K = bz['Body/keys']; n0 = len(S.D['Body']['V'])
sh = {s['name']: s for s in json.load(open(os.environ.get('OCSHOTS', f'{W15}/build/mo_singshot.json')))}[SHOT]   # frozen n9 sing shot (camera + weights); Vp = V0.copy()
Vp = V0.copy()
for k, w in sh['shapes'].items():
    if k in names: Vp = Vp + w * (K[names.index(k)] - V0)
Vb = T(Vp[:n0].astype(np.float32)); cam = shot_to_cam(sh); B = cam_basis(cam['yaw'], cam['pitch'], cam['roll']); tgt = cam['target']
fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); tf = tri[((fn @ B.T)[:, 2] > 0) & skin_t].int().contiguous()
clip, _, _ = project(Vb, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]; rast, _ = dr.rasterize(ctx(), c[None], tf, (RZ, RZ)); qz = ((Vb - tgt) @ B.T)[:, 2:3].contiguous(); zb, _ = dr.interpolate(qz[None], rast, tf)
zb = zb[0, ..., 0].cpu().numpy(); cov = (rast[0, ..., 3] > 0).cpu().numpy()
t = target(SHOT); clean = defreckle(t['raw'], t['masks'])[0]
lm = np.load(f'{W15}/metric/ref/{SHOT}_mp.npy')[:, :2]; OUTER = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185]
hull = cv2.convexHull(lm[OUTER].astype(np.float32)).astype(np.int32); mk = np.zeros((1024, 1024), np.uint8); cv2.fillConvexPoly(mk, hull, 255)
DIL, FE = int(os.environ.get('OCDIL', '6')), float(os.environ.get('OCFE', '4'))
mk = cv2.dilate(mk, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * DIL + 1, 2 * DIL + 1))); al = np.clip(cv2.GaussianBlur(mk.astype(np.float32) / 255, (0, 0), FE) * 1.6 - 0.3, 0, 1)
LI, LO = [float(x) for x in os.environ.get('LPOC', '3,9').split(',')]; dt = cv2.distanceTransform(255 - cv2.fillConvexPoly(np.zeros((1024, 1024), np.uint8), hull, 255), cv2.DIST_L2, 5)
tt = np.clip((dt - LI) / max(LO - LI, 1e-3), 0, 1); alt = (1 - tt * tt * (3 - 2 * tt)).astype(np.float32); print('LPOC alpha in/out px', LI, LO, 'tex alpha px', int((alt > .5).sum()), 'mo alpha px', int((al > .5).sum()))
ys, xs = np.nonzero(al > 0.005); x0, x1, y0, y1 = xs.min() - 3, xs.max() + 4, ys.min() - 3, ys.max() + 4
ppm = 1024 / float(cam['size']); step = 0.0008
qa = np.arange((x0 - 512) / ppm, (x1 - 512) / ppm + step, step); qb = np.arange(-(y1 - 512) / ppm, -(y0 - 512) / ppm + step, step); ga, gb = np.meshgrid(qa, qb)
Pg0 = tgt[None] + T(ga.reshape(-1, 1)) * B[0][None] + T(gb.reshape(-1, 1)) * B[1][None]; _, pg, _ = project(Pg0, cam, 1024); pgn = pg.cpu().numpy()
jx = np.clip((pgn[:, 0] * (RZ / 1024)).astype(int), 0, RZ - 1); jy = np.clip((pgn[:, 1] * (RZ / 1024)).astype(int), 0, RZ - 1); sk = cov[jy, jx].reshape(ga.shape)
zr = zb[jy, jx].reshape(ga.shape); zref = np.percentile(zr[sk], 80) if sk.any() else 0.0
sk = sk & (zr > zref - float(os.environ.get('OCDZ', '0.008')))   # inside the opening the raster sees inner lips / throat far behind: treat as a hole, fill from the lip rim
z = np.where(sk, zr, 0.0); known = sk.copy()
for _ in range(500):
    zp = np.pad(z, 1, mode='edge'); kp = np.pad(known.astype(np.float32), 1, mode='edge')
    num = zp[:-2, 1:-1] * kp[:-2, 1:-1] + zp[2:, 1:-1] * kp[2:, 1:-1] + zp[1:-1, :-2] * kp[1:-1, :-2] + zp[1:-1, 2:] * kp[1:-1, 2:]; dn = kp[:-2, 1:-1] + kp[2:, 1:-1] + kp[1:-1, :-2] + kp[1:-1, 2:]
    upd = (~known) & (dn > 0); z[upd] = num[upd] / dn[upd]; known = known | upd
DL6 = int(os.environ.get('MOUTH6DIL', '0'))   # r6 m: local max-depth window before the blur (see r6/m/mo_opencard6.py)
z6 = cv2.dilate(z.astype(np.float32), np.ones((2 * DL6 + 1, 2 * DL6 + 1), np.uint8)) if DL6 > 0 else z.astype(np.float32)
zc = np.maximum(cv2.GaussianBlur(z6, (0, 0), 1.0), z6) + OFF; Pg = (Pg0 + T(zc.reshape(-1, 1)) * B[2][None]).cpu().numpy()
if os.environ.get('LPOCG'):   # LPOCG=frozen render of the sing shot WITH the mo card (build/lp_singrender_M2.png): low-frequency tone match of the card's skin ring to the model skin around it
    # corr = model skin tone extrapolated from outside the card (inpaint + blur) / tone the card currently displays (blur of the render in the ring); ramps in from LPOCGW px off the lip hull
    rr = cv2.imread(os.environ['LPOCG']).astype(np.float32); D2 = float(os.environ.get('LPOCGD', '26')); SG = float(os.environ.get('LPOCGS', '6')); g0, g1 = [float(x) for x in os.environ.get('LPOCGW', '2,10').split(',')]
    dth = cv2.distanceTransform(255 - cv2.fillConvexPoly(np.zeros((1024, 1024), np.uint8), hull, 255), cv2.DIST_L2, 5); hole = ((dth <= D2) | (cv2.fillConvexPoly(np.zeros((1024, 1024), np.uint8), hull, 255) > 0)).astype(np.uint8)
    tgt_ = cv2.inpaint(np.clip(rr, 0, 255).astype(np.uint8), hole, 15, cv2.INPAINT_TELEA).astype(np.float32); tgt_ = cv2.GaussianBlur(tgt_, (0, 0), SG)
    rm = ((dth > 2) & (dth <= D2)).astype(np.float32); num = cv2.GaussianBlur(rr * rm[..., None], (0, 0), SG); den = cv2.GaussianBlur(rm, (0, 0), SG)[..., None]; disp = num / np.maximum(den, 1e-3)
    corr = np.clip(tgt_ / np.maximum(disp, 1.0), 0.75, 1.3); tt_ = np.clip((dth - g0) / (g1 - g0), 0, 1); wg = (tt_ * tt_ * (3 - 2 * tt_))[..., None]
    clean = np.clip(clean.astype(np.float32) * (1 + wg * (corr - 1)), 0, 255).astype(clean.dtype)
    ring = (dth > 4) & (dth < 20); print('LPOCG ring corr mean', np.round(corr[ring].mean(0), 3).tolist(), 'p5/p95', np.round(np.percentile(corr[ring], [5, 95], axis=0), 3).tolist())
if os.environ.get('LPSL'):   # LPSL=a0,a1 (deg): fade the card alpha where the draped skin turns more than a0..a1 deg from the drawing's camera (cheek sides): at 3/4 views that ring
    # stood 4 mm off a steep cheek and poked past the face silhouette as a pale blurred patch (judge: 'blurred halo cutout edge on the cheek'). Lips (inside the hull + 2 px) keep alpha.
    a0, a1 = [float(x) for x in os.environ['LPSL'].split(',')]; zz = np.where(cov, zb, np.nan).astype(np.float32); pxm = float(cam['size']) / RZ
    zf = cv2.GaussianBlur(np.nan_to_num(zz, nan=0.0), (0, 0), 3) / np.maximum(cv2.GaussianBlur(cov.astype(np.float32), (0, 0), 3), 1e-3)
    gy, gx = np.gradient(zf); ang = np.degrees(np.arctan(np.hypot(gx, gy) / pxm)); ang = np.where(cov, ang, 90.0); ang = cv2.resize(ang.astype(np.float32), (1024, 1024), interpolation=cv2.INTER_AREA)
    t_ = np.clip((ang - a0) / (a1 - a0), 0, 1); fade = 1 - t_ * t_ * (3 - 2 * t_); dth_ = cv2.distanceTransform(255 - cv2.fillConvexPoly(np.zeros((1024, 1024), np.uint8), hull, 255), cv2.DIST_L2, 5)
    fade = np.where(dth_ <= float(os.environ.get('LPSLD', '2')), 1.0, fade).astype(np.float32); fade = cv2.GaussianBlur(fade, (0, 0), 2); al_t = al * fade
    print('LPSL', a0, a1, 'card alpha px >.5:', int((al > .5).sum()), '->', int((al_t > .5).sum()))
else: al_t = al
Z = 4; rgb4 = cv2.resize(clean[y0:y1, x0:x1], None, fx=Z, fy=Z, interpolation=cv2.INTER_LANCZOS4); a4 = np.clip(cv2.resize((alt if os.environ.get('LPOC') else al_t)[y0:y1, x0:x1], None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC), 0, 1)
uv = np.stack([(pgn[:, 0] - x0) / (x1 - x0), 1 - (pgn[:, 1] - y0) / (y1 - y0)], 1); nr_, nc_ = ga.shape; tris = []; aq = cv2.dilate(al, np.ones((5, 5), np.uint8))
for r in range(nr_ - 1):
    for cc in range(nc_ - 1):
        i0 = r * nc_ + cc; i1 = i0 + 1; i2 = i0 + nc_; i3 = i2 + 1; cx = int(round(pgn[[i0, i1, i2, i3], 0].mean())); cy = int(round(pgn[[i0, i1, i2, i3], 1].mean()))
        if aq[np.clip(cy, 0, 1023), np.clip(cx, 0, 1023)] > 0.005: tris += [[i0, i1, i2], [i1, i3, i2]]
tris = np.array(tris, np.int32)
import shutil
for ext in ('npz', 'png'):   # idempotent (r4tail re-runs): keep the pre-card Lash once and always start from it
    pre = f'{W15}/build/{TAG}_lash_preoc.{ext}'
    if os.path.exists(pre): shutil.copy(pre, f'{W15}/build/{TAG}_lash.{ext}')
    else: shutil.copy(f'{W15}/build/{TAG}_lash.{ext}', pre)
lz = dict(np.load(f'{W15}/build/{TAG}_lash.npz')); atl = cv2.imread(f'{W15}/build/{TAG}_lash.png', cv2.IMREAD_UNCHANGED); Ha, Wa = atl.shape[:2]; rgba = np.dstack([rgb4, (a4 * 255).astype(np.uint8)])
h_, w_ = rgba.shape[:2]; Hn = max(Ha, h_); Wn = Wa + w_; new = np.zeros((Hn, Wn, 4), np.uint8); new[:Ha, :Wa] = atl; new[:h_, Wa:] = rgba
uv0 = lz['uv'].copy(); k0 = np.floor(uv0[:, 0]); uv0[:, 0] = k0 + (uv0[:, 0] - k0) * Wa / Wn; uv0[:, 1] = 1 - (1 - uv0[:, 1]) * Ha / Hn
used = np.unique(tris); remap = -np.ones(len(Pg), np.int64); remap[used] = np.arange(len(used)); uvp = uv[used].copy(); uvp[:, 0] = np.clip((Wa + uvp[:, 0] * w_) / Wn, 0, 0.9995); uvp[:, 1] = 1 - ((1 - uvp[:, 1]) * h_) / Hn
P = Pg[used]; m = len(used); o = len(lz['V']); skinv = np.unique(b['tri'][S.tri_inner.cpu().numpy() < 0.5])
from scipy.spatial import cKDTree
d, j = cKDTree(st_V := np.load(f'{W15}/build/{TAG}_fit.npz')['Vb'][skinv]).query(P, k=4); w = 1 / (d + 1e-4); w /= w.sum(1, keepdims=True)
oc = np.concatenate([lz.get('ocard', np.zeros(o)), np.ones(m)])
np.savez(f'{W15}/build/{TAG}_lash.npz', V=np.concatenate([lz['V'], P]), tri=np.concatenate([lz['tri'], remap[tris] + o]).astype(np.int32), uv=np.concatenate([uv0, uvp]), fi=np.concatenate([lz['fi'], skinv[j]]),
         fw=np.concatenate([lz['fw'], w]), xb=np.concatenate([lz['xb'], np.zeros((m, 3))]), follow=np.concatenate([lz['follow'], np.ones(m)]), nrm=np.concatenate([lz['nrm'], np.tile(B[2].cpu().numpy()[None], (m, 1))]),
         sink=np.concatenate([lz['sink'], np.zeros(m)]), ocard=oc, ocw=float(sh['shapes'].get('u_mouth-open', 0.5)))
cv2.imwrite(f'{W15}/build/{TAG}_lash.png', new); print('MO opencard', SHOT, 'verts', m, 'tris', len(tris), 'crop', (x0, y0, x1, y1), 'open w', sh['shapes'].get('u_mouth-open'))
