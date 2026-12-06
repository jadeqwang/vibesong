# r6/s/templeclean.py TAG [dark=0.86] [debug=1] : r6 skin fork. Removes drawn-hair marks baked into the fitted skin texture on the forehead/temples
# (above the brows and beside the eyes) where the game hair does not cover: dark texels (vs a closed local skin level) in a front-camera zone, brows and eyes
# excluded by the front drawing's mediapipe polygons (dilated); filled from clean neighbouring skin in texture space. Edits build/TAG_tex_final.png in place.
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr
A = dict(a.split('=') for a in sys.argv[2:]); DARK = float(A.get('dark', .86)); BD = int(A.get('browdil', 7)); ED = int(A.get('eyedil', 9))
TAG = sys.argv[1]; st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); Vb = T(st['Vb']); tri = S.btri.long(); nT = len(tri); skin_t = S.tri_inner < 0.5
pt = f'{W15}/build/{TAG}_tex_final.png'; tex = cv2.imread(pt).astype(np.float32) / 255.0; H, W = tex.shape[:2]
EYES=[[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246],[263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466]]
BROWS=[[70,63,105,66,107,55,65,52,53,46],[300,293,334,296,336,285,295,282,283,276]]
lm = np.load(f'{W15}/metric/ref/head_front_mp.npy')[:, :2]
excl = np.zeros((1024, 1024), np.uint8)
for b in BROWS: cv2.fillPoly(excl, [cv2.convexHull(np.rint(lm[b]).astype(np.int32))], 1)
excl = cv2.dilate(excl, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * BD + 1, 2 * BD + 1)))
ee = np.zeros_like(excl)
for e in EYES: cv2.fillPoly(ee, [cv2.convexHull(np.rint(lm[e]).astype(np.int32))], 1)
excl |= cv2.dilate(ee, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ED + 1, 2 * ED + 1)))
eyl = np.vstack([lm[e] for e in EYES]); ey_bot = eyl[:, 1].max(); ex_in = (lm[EYES[0]][:, 0].max(), lm[EYES[1]][:, 0].min()); ex_out = (lm[EYES[0]][:, 0].min(), lm[EYES[1]][:, 0].max())
brow_bot = max(lm[b][:, 1].max() for b in BROWS)
v = 'head_front'; p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
sel = torch.nonzero(skin_t & (Vb[tri].mean(1)[:, 1] > 1.40) & (Vb[tri].mean(1)[:, 2] > 0.0))[:, 0]
cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); cov = (r2[0, ..., 3] > 0)
Pc = Vb[tri[sel]].reshape(-1, 3).contiguous(); P, _ = dr.interpolate(Pc[None], r2, ti); P = P[0][cov]
_, pix, _ = project(P, cam, 1024); px = pix.cpu().numpy(); xi = np.clip(px[:, 0].round().astype(int), 0, 1023); yi = np.clip(px[:, 1].round().astype(int), 0, 1023)
# zone: above the brow bottom line (forehead/temples), or beside the eyes outside the outer corners, down to the eye bottom
zone_pt = ((px[:, 1] < brow_bot) | (((px[:, 0] < ex_out[0] - 6) | (px[:, 0] > ex_out[1] + 6)) & (px[:, 1] < ey_bot + 10))) & (excl[yi, xi] == 0)
yv, xv = np.nonzero(cov.cpu().numpy()); yt = H - 1 - yv
zone = np.zeros((H, W), bool); zone[yt[zone_pt], xv[zone_pt]] = True; known = np.zeros((H, W), bool); known[yt, xv] = True
gray = cv2.cvtColor(tex, cv2.COLOR_BGR2GRAY); loc = cv2.GaussianBlur(cv2.morphologyEx(gray, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(A.get('ck', 161)),) * 2)), (0, 0), 12)
mark = zone & (gray < DARK * loc)
n, lab, stats, _ = cv2.connectedComponentsWithStats(mark.astype(np.uint8), 8); keep = np.zeros(n, bool); keep[1:] = stats[1:, cv2.CC_STAT_AREA] >= int(A.get('minarea', 30)); mark = keep[lab]
sd = ((gray < float(A.get('scalpv', .30))) & known).astype(np.uint8); n2, l2, s2, _ = cv2.connectedComponentsWithStats(sd, 8); big = s2[:, cv2.CC_STAT_AREA] > int(A.get('scalparea', 40000)); big[0] = False
scalp = cv2.dilate(big[l2].astype(np.uint8), np.ones((int(A.get('scalpdil', 15)),) * 2, np.uint8)).astype(bool)
frac = np.bincount(lab[mark & scalp], minlength=n) / np.maximum(stats[:, cv2.CC_STAT_AREA], 1); keep[frac > float(A.get('scalpfrac', .25))] = False; keep[0] = False; mark = keep[lab]
cand = (zone & (gray < float(A.get('grow', .96)) * loc)).astype(np.uint8); mk = mark.astype(np.uint8)
for _ in range(int(A.get('growit', 16))): mk = cv2.dilate(mk, np.ones((3, 3), np.uint8)) & cand   # hysteresis: follow the soft edge of each mark
mark = cv2.dilate((mk | mark).astype(np.uint8), np.ones((int(A.get('dil', 9)),) * 2, np.uint8)).astype(bool) & zone
good = (known & ~mark & (gray > 0.93 * loc) & ~cv2.dilate(mark.astype(np.uint8), np.ones((25, 25), np.uint8)).astype(bool) | (known & ~cv2.dilate(mark.astype(np.uint8), np.ones((25, 25), np.uint8)).astype(bool) & (gray > .93 * loc))).astype(np.float32)
fill = np.zeros_like(tex); den = np.zeros((H, W), np.float32)
for sg in (8, 16, 32, 64):
    a_ = cv2.GaussianBlur(tex * good[..., None], (0, 0), sg); d_ = cv2.GaussianBlur(good, (0, 0), sg); use = (den < 1e-3) & (d_ > 0.05); fill[use] = a_[use] / d_[use][:, None]; den[use] = 1
m = cv2.GaussianBlur((mark & (den > 0)).astype(np.float32), (0, 0), 2.0)[..., None]; out = tex * (1 - m) + fill * m
if A.get('debug'):
    dbg = (tex * 255).astype(np.uint8).copy(); dbg[zone] = (dbg[zone] * .6 + np.array([0, 90, 0])).astype(np.uint8); dbg[mark] = (0, 0, 255); cv2.imwrite(f'{W15}/tmp/r6s_tc_dbg.jpg', cv2.resize(dbg, (1536, 1536)))
cv2.imwrite(pt, (out * 255).clip(0, 255).astype(np.uint8)); print('TEMPLECLEAN', TAG, 'texels cleaned', int(mark.sum()), 'zone', int(zone.sum()), flush=True)
