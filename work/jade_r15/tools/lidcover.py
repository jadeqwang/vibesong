# lidcover.py TAG : r20 (Jade) eye-socket cover. FINDING: the fit left the skin beside the character's right eye 3-8 mm BEHIND the eyeball's front surface (the front view
# cannot see depth), so the eyeball poked out past the drawn outer corner; the fit hid it with skin colour baked on the eyeball, which turns with the gaze in 3/4 (the "temple fold").
# lidwrap pushes along the eyeball normal (sideways at the equator), which leaves the bulge visible. Here: in the front camera, every skin vertex near an eye that lies OUTSIDE the
# drawn opening and behind the eyeball's front surface (max over all fitted gazes) is moved along the view axis to MARGIN in front of it; harmonic spread over RINGS vertex rings.
# Edits Vb in build/TAG_fit.npz. Env: COVMARGIN (0.0006 m), COVMAX (0.010 m), COVRINGS (4), COVGROW px (2: keep-out zone = drawn opening eroded by this many px).
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr, geoclean, scipy.sparse as sp, scipy.sparse.linalg as spl
TAG = sys.argv[1]; MARGIN = float(os.environ.get('COVMARGIN', '0.0006')); CMAX = float(os.environ.get('COVMAX', '0.010')); RINGS = int(os.environ.get('COVRINGS', '4')); GROW = int(os.environ.get('COVGROW', '2'))
fp = f'{W15}/build/{TAG}_fit.npz'; st = dict(np.load(fp)); S = Scene(f'{W15}/build/r13d_base.npz'); v = 'head_front'; RZ = 2048; V0, tri, A, N, _sk = geoclean.topo(); Vb = st['Vb'].astype(np.float64); ec = st['ec']
p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
ze = np.full((RZ, RZ), -9.0, np.float32)
for k in [k for k in st if k.startswith('gaze_') and 'profile' not in k and 'blink' not in k and 'high_front' not in k]:
    Ve = S.eyes(T(ec), T(st['es']), T(st[k])); clip, _, _ = project(Ve, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]; t = S.etri.int().contiguous(); rast, _ = dr.rasterize(ctx(), c[None], t, (RZ, RZ))
    z, _ = dr.interpolate(((Ve - tgt) @ B.T)[:, 2:3].contiguous()[None], rast, t); ze = np.maximum(ze, torch.where(rast[0, ..., 3] > 0, z[0, ..., 0], torch.full_like(z[0, ..., 0], -9)).cpu().numpy())
raw = target(v)['raw']; lm = np.load(f'{W15}/metric/ref/{v}_mp.npy'); hsv = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV).astype(np.float32); ns = (((hsv[..., 1] < 70) & (hsv[..., 2] > 150)) | (hsv[..., 2] < 95)).astype(np.uint8)
RI = [[33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7], [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]]; od = np.zeros(raw.shape[:2], np.uint8)
for ids in RI:
    m = np.zeros(raw.shape[:2], np.uint8); cv2.fillPoly(m, [np.round(lm[ids, :2]).astype(np.int32)], 1); m2 = m | (cv2.dilate(m, np.ones((7, 7), np.uint8)) & ns); n_, lab = cv2.connectedComponents(m2); od |= (lab == lab[int(lm[ids, 1].mean()), int(lm[ids, 0].mean())]).astype(np.uint8)
if GROW > 0: od = cv2.erode(od, np.ones((2 * GROW + 1, 2 * GROW + 1), np.uint8))
skin_v = np.unique(tri[S.tri_inner.cpu().numpy() < 0.5]); near = skin_v[np.min([np.linalg.norm(Vb[skin_v] - ec[e], axis=1) for e in range(2)], 0) < 0.045]
_, px, _ = project(T(Vb[near].astype(np.float32)), cam, 1024); px = px.cpu().numpy()[:, :2]; ix = np.clip(np.round(px[:, 0]).astype(int), 0, 1023); iy = np.clip(np.round(px[:, 1]).astype(int), 0, 1023)
zv = ((T(Vb[near].astype(np.float32)) - tgt) @ B.T)[:, 2].cpu().numpy(); zemax = cv2.dilate(ze, np.ones((5, 5), np.uint8))[np.clip(np.round(px[:, 1] * 2).astype(int), 0, RZ - 1), np.clip(np.round(px[:, 0] * 2).astype(int), 0, RZ - 1)]
need = np.clip(zemax + MARGIN - zv, 0, CMAX) * (zemax > -1) * (od[iy, ix] == 0)
if os.environ.get('COVSKIP'): _sk_ = (zemax + MARGIN - zv) > float(os.environ['COVSKIP']); need = need * ~_sk_; print('LIDCOVER', TAG, 'COVSKIP: deep socket verts left behind the eyeball', int((_sk_ & (zemax > -1) & (od[iy, ix] == 0)).sum()), flush=True)   # r21: vertices more than COVSKIP m behind the cap are hidden socket-interior skin; pushed forward they popped out as a pale polygon beside the eye
hit = np.zeros(len(Vb), bool); hit[near[need > 0]] = True; push = np.zeros_like(Vb); push[near] = need[:, None] * B[2].cpu().numpy()[None]
if os.environ.get('TUCK', '1') == '1':   # r20: skin vertices INSIDE the drawn opening (eroded TUCKIN px) that sit in front of the eyeball (lid-rim folds left by the warp: skin flakes on the sclera) go 0.8 mm behind its front surface
    odi = cv2.erode(od, np.ones((2 * int(os.environ.get('TUCKIN', '2')) + 1,) * 2, np.uint8)); zemin = -cv2.dilate(-np.where(ze > -1, ze, 9.0).astype(np.float32), np.ones((5, 5), np.uint8))[np.clip(np.round(px[:, 1] * 2).astype(int), 0, RZ - 1), np.clip(np.round(px[:, 0] * 2).astype(int), 0, RZ - 1)]
    tuck = np.clip(zv - (zemin - 0.0008), 0, 0.006) * (zemin < 8) * (odi[iy, ix] > 0); push[near] -= tuck[:, None] * B[2].cpu().numpy()[None]; hit[near[tuck > 0]] = True; print('LIDCOVER', TAG, 'tucked verts', int((tuck > 0).sum()), 'max mm %.2f' % (tuck.max() * 1000), flush=True)
print('LIDCOVER', TAG, 'skin verts moved', int(hit.sum()), 'mm p50 %.2f max %.2f' % (np.median(need[need > 0]) * 1000 if hit.any() else 0, need.max() * 1000), 'per side x>0 / x<0:', int((hit & (Vb[:, 0] > 0)).sum()), int((hit & (Vb[:, 0] < 0)).sum()), flush=True)
if hit.any():
    zone = geoclean.grow(hit, A, RINGS); free = zone & ~hit; fi = np.nonzero(free)[0]; L = sp.diags(np.asarray(A.sum(1)).ravel()) - A; Lff = L[fi][:, fi].tocsc(); rhs = -L[fi][:, np.nonzero(hit)[0]] @ push[hit]
    D = push.copy(); D[fi] = np.stack([spl.spsolve(Lff, rhs[:, c]) for c in range(3)], 1); st['Vb'] = (Vb + D).astype(st['Vb'].dtype); np.savez(fp, **st)
