# lippaint22.py TAG [cx= cy= rx= ry= in=] : r21 wave 2 mouth. The lower lip / mentolabial texels were fitted on the pre-r19 geometry; the r19 chin work moved the
# vertices and dragged the lip-colour boundary into a V (texture, shows in the unlit albedo). Repaints the texels of an elliptical zone under the parting (vertex weight
# 1 inside 'in' x radius, 0 at the radius) by projection of the drawings = lippaint21's method with a geometric zone. Run BEFORE tools/lippaint21.py (the rim rings win).
# Edits build/TAG_tex_final.png (backup TAG_tex_final_prelip22.png). Debug log/lippaint22_TAG.jpg
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); NV = float(Aa.get('nv', 0.25)); SHMIN = float(Aa.get('shmin', 0.75)); VIEWS = Aa.get('views', 'head_front,head_q34_l,head_q34_r').split(',')
RW = [float(x) for x in Aa.get('rw', '1,1,1,1,1,1,1,1').split(',')]   # weight of loops H,G,F,E,D,C,B,A
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); Vb = T(st['Vb']); tri = S.btri.long(); nT = len(tri); nrm = vnormals(Vb, S.ntri); sh = T(st['sh'])
R = np.load(f'{W15}/build/{TAG}_rim21.npz'); vb = st['Vb']; fa = lambda k, d: float(Aa.get(k, d)); rr = np.sqrt(((vb[:, 0] - fa('cx', 0)) / fa('rx', 0.025)) ** 2 + ((vb[:, 1] - fa('cy', 1.396)) / fa('ry', 0.0145)) ** 2); IN = fa('in', 0.6); wv = np.clip((1 - rr) / (1 - IN), 0, 1); wv = (wv * wv * (3 - 2 * wv) * (vb[:, 2] > fa('zmin', 0.075)) * np.clip((fa('ytop', 1.4095) - vb[:, 1]) / 0.002, 0, 1)).astype(np.float32); inz = rr < 1.15
if 'side' in Aa: sa_, sb_ = [float(x) for x in Aa['side'].split(',')]; wv = (wv * np.clip((nrm[:, 2].cpu().numpy() - sa_) / (sb_ - sa_), 0, 1)).astype(np.float32)   # side-facing texels keep the old (profile-calibrated) paint
trn = tri.cpu().numpy(); skin = (S.tri_inner.cpu().numpy() < 0.5); selm = skin & inz[trn].all(1) & ~R['gum']; sel = torch.nonzero(T(selm, torch.bool))[:, 0]
pt = f'{W15}/build/{TAG}_tex_final.png'; bk = pt.replace('.png', '_prelip22.png')
if not os.path.exists(bk): cv2.imwrite(bk, cv2.imread(pt))
tex = cv2.imread(bk).astype(np.float32) / 255.0; H, W = tex.shape[:2]
cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); cov = r2[0, ..., 3] > 0
P, _ = dr.interpolate(Vb[tri[sel]].reshape(-1, 3).contiguous()[None], r2, ti); N, _ = dr.interpolate(nrm[tri[sel]].reshape(-1, 3).contiguous()[None], r2, ti); P = P[0][cov]; N = F.normalize(N[0][cov], dim=-1)
Wt, _ = dr.interpolate(T(wv)[tri[sel]].reshape(-1, 1).contiguous()[None], r2, ti); wz = Wt[0][cov][:, 0].cpu().numpy()
lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4); srgb = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, None) ** (1 / 2.4) - 0.055)
RZ = 2048; best = np.zeros(len(P), np.float32); alb = np.zeros((len(P), 3), np.float32); BLEND = float(Aa.get('blend', 0)); asum = np.zeros((len(P), 3), np.float32); wsum = np.zeros(len(P), np.float32)
for v in VIEWS:
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    t = target(v); clean = defreckle(t['raw'], t['masks'])[0]
    fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); front_t = (fn @ B.T)[:, 2] > 0
    clip, _, _ = project(Vb, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]; tf = tri[front_t].int(); rast, _ = dr.rasterize(ctx(), c[None], tf, (RZ, RZ)); qz = ((Vb - tgt) @ B.T)[:, 2:3].contiguous(); zb, _ = dr.interpolate(qz[None], rast, tf)
    zb = torch.where(rast[0, ..., 3] > 0, zb[0, ..., 0], torch.full_like(zb[0, ..., 0], -9.0))
    _, pix, _ = project(P, cam, 1024); q = (P - tgt) @ B.T; nview = N @ B.T; ix = (pix[:, 0] * (RZ / 1024)).long().clamp(0, RZ - 1); iy = (pix[:, 1] * (RZ / 1024)).long().clamp(0, RZ - 1)
    vis = ((q[:, 2] >= zb[iy, ix] - 0.0004) & (nview[:, 2] > NV)).cpu().numpy(); nz = nview[:, 2].cpu().numpy() * (1.15 if v == 'head_front' else 1.0)
    mx = pix[:, 0].cpu().numpy().astype(np.float32); my = pix[:, 1].cpu().numpy().astype(np.float32); n_ = len(mx); k_ = (-n_) % 2048
    o_ = cv2.remap(clean, np.pad(mx, (0, k_)).reshape(-1, 2048), np.pad(my, (0, k_)).reshape(-1, 2048), cv2.INTER_CUBIC); refc = o_.reshape(-1, 3)[:n_].astype(np.float32) / 255.0
    shade = (sh9(nview)[:, :, None] * sh[None]).sum(1).clamp(min=SHMIN).cpu().numpy(); a_ = srgb(np.clip(lin(refc[:, ::-1]) / shade, 0, 1))[:, ::-1]
    if BLEND > 0:   # weighted mean over the views that see the texel (lip colour differs between the drawings: winner-takes-all favours the front, 3/4 lips dE 1 -> 2.7)
        w_ = np.where(vis, np.clip(nz, 0, None) ** BLEND, 0).astype(np.float32); asum += a_ * w_[:, None]; wsum += w_; best = np.maximum(best, np.where(vis, nz, 0)); alb = asum / np.maximum(wsum, 1e-6)[:, None]; take = vis
    else: take = vis & (nz > best); alb[take] = a_[take]; best[take] = nz[take]
    print('LIPPAINT22', v, 'texels seen', int(vis.sum()), 'taken', int(take.sum()), flush=True)
yv, xv = np.nonzero(cov.cpu().numpy()); yi = H - 1 - yv
newc = np.zeros((H, W, 3), np.float32); kn = np.zeros((H, W), np.float32); wim = np.zeros((H, W), np.float32); cvm = np.zeros((H, W), np.float32)
newc[yi, xv] = alb; kn[yi, xv] = best > 0; wim[yi, xv] = wz; cvm[yi, xv] = 1.0
src = kn.copy(); fill = np.zeros_like(newc); den = np.zeros((H, W), np.float32)
for sg in (2, 4, 9, 20):
    a_ = cv2.GaussianBlur(newc * src[..., None], (0, 0), sg); d_ = cv2.GaussianBlur(src, (0, 0), sg); use = (den < 1e-3) & (d_ > 1e-3); fill[use] = a_[use] / d_[use][:, None]; den[use] = 1
painted = np.where(src[..., None] > 0.5, newc, fill)
# pad 3 texels beyond the covered texels (bilinear / mip neighbours), then blend by the ring weight
from scipy import ndimage as _ndi
dist_, idx_ = _ndi.distance_transform_edt(cvm < 0.5, return_indices=True); pad = (cvm < 0.5) & (dist_ < 3); wpad = wim.copy(); wpad[pad] = wim[idx_[0][pad], idx_[1][pad]]; painted[pad] = painted[idx_[0][pad], idx_[1][pad]]
if float(Aa.get('tone', 0)) > 0:   # the drawings disagree on the lip colour (front / 3-4 paler than the profiles); the old texels were a cross-view compromise: keep the new structure, pull the lip tone to the old mean
    zz = (cvm > 0.5) & (wim > 0.5); la_n = cv2.cvtColor(painted.astype(np.float32), cv2.COLOR_BGR2Lab); la_o = cv2.cvtColor(tex, cv2.COLOR_BGR2Lab); an = la_n[..., 1]; a0_, a1_ = np.percentile(an[zz], 25), np.percentile(an[zz], 92)
    lipn = np.clip((an - a0_) / max(a1_ - a0_, 1e-3), 0, 1); ao = la_o[..., 1]; b0_, b1_ = np.percentile(ao[zz], 25), np.percentile(ao[zz], 92); lipo = np.clip((ao - b0_) / max(b1_ - b0_, 1e-3), 0, 1)
    gn = (painted * lipn[..., None])[zz].sum(0) / lipn[zz].sum(); go = (tex * lipo[..., None])[zz].sum(0) / lipo[zz].sum(); g_ = 1 + float(Aa['tone']) * (go / gn - 1); print('LIPPAINT22 tone gain BGR', g_.round(3), flush=True)
    painted = np.clip(painted * (1 + lipn[..., None] * (g_ - 1)), 0, 1)
m = cv2.GaussianBlur(wpad * (den > 0), (0, 0), 0.8)[..., None]; out = tex * (1 - m) + painted * m
cv2.imwrite(pt, (out * 255).clip(0, 255).astype(np.uint8))
ys, xs = np.nonzero(cvm > 0); y0, y1, x0, x1 = ys.min() - 20, ys.max() + 20, xs.min() - 20, xs.max() + 20
cv2.imwrite(f'{W15}/log/lippaint22_{TAG}.jpg', (np.hstack([tex[y0:y1, x0:x1], out[y0:y1, x0:x1], np.repeat(cvm[y0:y1, x0:x1, None], 3, 2)]) * 255).clip(0, 255).astype(np.uint8))
print('LIPPAINT22', TAG, 'rim tris', int(selm.sum()), 'texels', int(cvm.sum()), 'painted', int((best > 0).sum()), 'filled', int(((best <= 0)).sum()), flush=True)
