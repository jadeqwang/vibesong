# eyeskin25.py TAG [k=v] : r23 eyes2. Texture step (after the other skin texture steps, BEFORE neckalpha21; keeps an existing alpha). The cards-hidden probe shows that the
# 'dark tick + pale hard-edged crease patch above the upper lid' and the 'pale square at the tear duct' are STALE SKIN TEXELS round the eye opening (old lash / lid fills), not
# cards and not geometry. Fix in texture space: skin texels within r0..r1 of an eyeball centre (below the brow: y < ec_y + ytop) that differ from a wide MEDIAN of their
# neighbourhood by more than `thr` are pulled to the median (soft mask); smooth lid shading (crease gradient) passes the median untouched, small patches / ticks do not.
# k=v: r0=0.021 r1=0.026 ytop=0.017 med=61 thr=0.022 soft=0.012 grow=2 dbg=0
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; A_ = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fa = lambda k, d: float(A_.get(k, d)); pt = f'{W15}/build/{TAG}_tex_final.png'; bk = pt.replace('.png', '_preeyeskin25.png')
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); vb = st['Vb']; tri = S.btri.long(); trn = tri.cpu().numpy(); nT = len(trn); ec = st['ec']
d = np.minimum(np.linalg.norm(vb - ec[0], axis=1), np.linalg.norm(vb - ec[1], axis=1)); w = np.clip((fa('r1', 0.026) - d) / (fa('r1', 0.026) - fa('r0', 0.021)), 0, 1)
yt = np.clip((ec[:, 1].mean() + fa('ytop', 0.017) + 0.003 - vb[:, 1]) / 0.003, 0, 1); wv = (w * w * (3 - 2 * w) * yt * (vb[:, 2] > 0.04)).astype(np.float32)
skin = S.tri_inner.cpu().numpy() < 0.5; sel = torch.nonzero(T(skin & (wv[trn].max(1) > 0), torch.bool))[:, 0]
if not os.path.exists(bk): cv2.imwrite(bk, cv2.imread(pt, cv2.IMREAD_UNCHANGED))
tex = cv2.imread(bk, cv2.IMREAD_UNCHANGED); H, W = tex.shape[:2]
cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); Wt, _ = dr.interpolate(T(wv)[tri[sel]].reshape(-1, 1).contiguous()[None], r2, ti)
cov = np.flipud((r2[0, ..., 3] > 0).cpu().numpy()).copy(); wz = np.flipud(Wt[0, ..., 0].cpu().numpy()).copy() * cov
out = tex.copy(); n_fix = 0; K = int(fa('med', 61)) | 1
num, lab, stats, _ = cv2.connectedComponentsWithStats(cv2.dilate(cov.astype(np.uint8), np.ones((9, 9), np.uint8)))
for c in range(1, num):
    x0, y0, ww, hh, ar = stats[c]
    if ar < 400: continue
    x0 = max(x0 - K, 0); y0 = max(y0 - K, 0); x1 = min(x0 + ww + 2 * K, W); y1 = min(y0 + hh + 2 * K, H)
    c3 = tex[y0:y1, x0:x1, :3]; cv_ = cov[y0:y1, x0:x1]; cz = wz[y0:y1, x0:x1]
    fill = cv2.inpaint(c3, (~cv_).astype(np.uint8), 5, cv2.INPAINT_TELEA) if fa('inpaint', 1) > 0 else c3   # texels outside the zone (other islands, gutters, lash fills beyond it) do not vote
    med = cv2.medianBlur(fill, K) if K <= 255 else fill; med = cv2.GaussianBlur(med, (0, 0), 3)
    dl = (fill.astype(np.float32) - med.astype(np.float32)) / 255.0; dev = np.abs(dl).max(2)
    m = np.clip((dev - fa('thr', 0.022)) / max(fa('soft', 0.012), 1e-4), 0, 1); g = int(fa('grow', 2))
    if g > 0: m = cv2.dilate(m, np.ones((2 * g + 1,) * 2, np.uint8))
    m = cv2.GaussianBlur(m, (0, 0), 1.5) * cz; n_fix += int((m > 0.5).sum())
    out[y0:y1, x0:x1, :3] = np.where(cv_[..., None], (c3 * (1 - m[..., None]) + med * m[..., None]).round().clip(0, 255), c3).astype(np.uint8)
    if fa('dbg', 0) > 0: cv2.imwrite(f'{W15}/tmp/r25_eyes/eyeskin_{TAG}_{c}.jpg', np.hstack([c3, out[y0:y1, x0:x1, :3], cv2.cvtColor((255 * m).astype(np.uint8), cv2.COLOR_GRAY2BGR)]))
cv2.imwrite(pt, out); print('EYESKIN25', TAG, 'zone texels', int(cov.sum()), 'components', num - 1, 'texels pulled', n_fix, flush=True)
