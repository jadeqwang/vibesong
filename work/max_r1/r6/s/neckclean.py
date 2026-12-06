# r6/s/neckclean.py TAG [ylo=1.22 yhi=1.362 sig=20 dark=0.9 mix=1] [debug=1] : r6 skin fork. The neck skin carries drawn collar shadows/spikes and patchy
# fit texture (the drawing has a shirt collar there). In the neck band (Body texels whose 3D height is in [ylo, yhi], glTF frame) replace the texture by a
# low-pass of its own clean texels (dark outliers vs a closed local level dropped first), feathered at the band's top. Edits build/TAG_tex_final.png in place.
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr
A = dict(a.split('=') for a in sys.argv[2:]); YLO = float(A.get('ylo', 1.22)); YHI = float(A.get('yhi', 1.362)); SIG = float(A.get('sig', 20)); DARK = float(A.get('dark', .9)); MIX = float(A.get('mix', 1))
TAG = sys.argv[1]; st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); Vb = T(st['Vb']); tri = S.btri.long(); nT = len(tri); skin_t = S.tri_inner < 0.5
pt = f'{W15}/build/{TAG}_tex_final.png'; tex = cv2.imread(pt).astype(np.float32) / 255.0; H, W = tex.shape[:2]
cy = Vb[tri].mean(1)[:, 1]; YB = float(A.get('yback', 1.40)); ZB = float(A.get('zback', 0.03)); sel = torch.nonzero((skin_t | (A.get('inner','1') == '1')) & (cy > YLO - .03) & (cy < YB + .02))[:, 0]
cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); cov = (r2[0, ..., 3] > 0)
Pc = Vb[tri[sel]].reshape(-1, 3).contiguous(); P, _ = dr.interpolate(Pc[None], r2, ti); PP = P[0][cov].cpu().numpy(); y = PP[:, 1]; zf = PP[:, 2]
yv, xv = np.nonzero(cov.cpu().numpy()); yt = H - 1 - yv
wgt = np.maximum(np.clip((YHI - y) / .012, 0, 1), np.clip((YB - y) / .012, 0, 1) * np.clip((ZB - zf) / .01, 0, 1) * np.clip((zf - float(A.get('zmin', -0.045))) / .01, 0, 1)) * np.clip((y - YLO) / .02, 0, 1)
w = np.zeros((H, W), np.float32); w[yt, xv] = wgt; known = np.zeros((H, W), bool); known[yt, xv] = True
gray = cv2.cvtColor(tex, cv2.COLOR_BGR2GRAY); loc = cv2.GaussianBlur(cv2.morphologyEx(gray, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (121, 121))), (0, 0), 10)
good = (known & ~cv2.dilate((gray < DARK * loc).astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)).astype(np.float32)
fill = np.zeros_like(tex); done = np.zeros((H, W), bool); d_ = np.zeros((H, W), np.float32)
for k, sg in enumerate((SIG, 2 * SIG, 4 * SIG, 8 * SIG) if A.get('ms') == '1' else (SIG,)):   # multi-scale: wide dark marks get filled from further out
    a_ = cv2.GaussianBlur(tex * good[..., None], (0, 0), sg); dd = cv2.GaussianBlur(good, (0, 0), sg); use = ~done & (dd > ((0.3 if k < 3 else 0.02) if A.get('ms') == '1' else 0.02)); fill[use] = a_[use] / dd[use][:, None]; done |= use
d_ = done.astype(np.float32)
wd = cv2.dilate(w, np.ones((int(A.get('gut', 17)),) * 2, np.uint8)); w = np.where(known, w, wd)
m = (w * MIX * d_)[..., None]; out = tex * (1 - m) + fill * m
np.save(f'{W15}/tmp/r6s_nc_w.npy', w[::4, ::4])
if A.get('debug'):
    cv2.imwrite(f'{W15}/tmp/r6s_nc_dbg.jpg', cv2.resize(np.hstack([(tex * 255).astype(np.uint8), (out * 255).clip(0, 255).astype(np.uint8)]), (3072, 1536)))
cv2.imwrite(pt, (out * 255).clip(0, 255).astype(np.uint8)); print('NECKCLEAN', TAG, 'texels', int((w > 0).sum()), flush=True)
