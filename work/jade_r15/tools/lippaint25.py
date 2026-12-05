# lippaint25.py TAG [key=val] : r23 mouth2 = lippaint24 + (1) FREQUENCY SPLIT (hf=1): low frequencies (drawing blurred hsig px) blended over the views as in lippaint24, high frequencies
# (drawing - blur) from ONE view per texel (front where it faces the texel by > hfn, else the best-facing view) x hg -> lower-lip highlight flecks / lip creases are not averaged away;
# (2) CORNER ZONE (cz=1): the columns crammed into each mouth corner (lower band within czl columns of a corner, upper band within czu) take the FRONT drawing (blurred csig px), by position,
# without the z-buffer test (the wedge is thin and folded: per-texel visibility drop-outs + fills = the smudge with hair-like streaks; the front drawing also ends the parting line at the corner,
# the 3/4-left drawing runs it on as a crease). hf=0 cz=0 = lippaint24.
# lippaint24.py TAG [key=val] : r23 closed mouth = lippaint21 with the views BLENDED by facing weight (max(nz - nv, 0) ** pw, front x1.15; pw=0 -> winner takes all = lippaint21):
# the winner-takes-all view choice left hard polygon edges on the lips wherever the best view switched (hooks on the upper lip edge, '<' edges in the lower-lip highlight).
# (original header) r21 mouth. After tools/liprim21.py the lip rim is new geometry (no flange, a real parting groove), but its texels were fitted on the OLD
# folded rim: junk bands along the parting (stamps, pale strips, ragged dark seam). This repaints the texels of the rim rings (loops H..A of build/TAG_rim21.npz,
# weight 1 on H..D fading to 0 at A) by projection of the drawings, texel by texel with a z-buffer visibility test, from the view that faces the texel best
# (front, 3/4 left, 3/4 right); texels no view sees (groove bottom) are filled from painted neighbours. Same idiom as tools/nosepaint.py. Run after nosepaint / skinclean,
# before mouth20.py look / mouth20_bake. Edits build/TAG_tex_final.png (backup TAG_tex_final_prelip.png). Debug log/lippaint21_TAG.jpg
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); NV = float(Aa.get('nv', 0.25)); SHMIN = float(Aa.get('shmin', 0.75)); VIEWS = Aa.get('views', 'head_front,head_q34_l,head_q34_r').split(',')
RW = [float(x) for x in Aa.get('rw', '1,1,1,1,1,1,1,1').split(',')]   # weight of loops H,G,F,E,D,C,B,A
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); Vb = T(st['Vb']); tri = S.btri.long(); nT = len(tri); nrm = vnormals(Vb, S.ntri); sh = T(st['sh'])
R = np.load(f'{W15}/build/{TAG}_rim21.npz'); HL, OUT = R['HL'], R['OUT']; wv = np.zeros(len(st['Vb']), np.float32); inz = np.zeros(len(st['Vb']), bool)
wv[HL] = RW[0]; inz[HL] = True
for r in range(7): wv[OUT[:, r]] = RW[r + 1]; inz[OUT[:, r]] = True
trn = tri.cpu().numpy(); skin = (S.tri_inner.cpu().numpy() < 0.5); selm = skin & inz[trn].all(1) & ~R['gum']; sel = torch.nonzero(T(selm, torch.bool))[:, 0]
pt = f'{W15}/build/{TAG}_tex_final.png'; bk = pt.replace('.png', '_prelip.png')
if not os.path.exists(bk): cv2.imwrite(bk, cv2.imread(pt))
tex = cv2.imread(bk).astype(np.float32) / 255.0; H, W = tex.shape[:2]
cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); cov = r2[0, ..., 3] > 0
P, _ = dr.interpolate(Vb[tri[sel]].reshape(-1, 3).contiguous()[None], r2, ti); N, _ = dr.interpolate(nrm[tri[sel]].reshape(-1, 3).contiguous()[None], r2, ti); P = P[0][cov]; N = F.normalize(N[0][cov], dim=-1)
Wt, _ = dr.interpolate(T(wv)[tri[sel]].reshape(-1, 1).contiguous()[None], r2, ti); wz = Wt[0][cov][:, 0].cpu().numpy()
HF = float(Aa.get('hf', 1)); HSIG = float(Aa.get('hsig', 2.5)); HFN = float(Aa.get('hfn', 0.45)); HG = float(Aa.get('hg', 1.0)); CZ = float(Aa.get('cz', 1)); CSIG = float(Aa.get('csig', 1.2)); CZL = float(Aa.get('czl', 2.5)); CZU = float(Aa.get('czu', 5.5)); CZR = float(Aa.get('czr', 1.5))
_col = np.full(len(st['Vb']), -1.0); _col[HL] = np.arange(38)
for r in range(7): _col[OUT[:, r]] = np.arange(38)
_d = np.minimum(np.minimum((_col - 13) % 38, (13 - _col) % 38), np.minimum((_col - 25) % 38, (25 - _col) % 38)); _low = (_col > 13) & (_col < 25); _d0 = np.where(_low, CZL, CZU)
_t = np.clip((_d - _d0) / CZR, 0, 1); czv = np.where(_col >= 0, 1 - _t * _t * (3 - 2 * _t), 0).astype(np.float32)
Ct, _ = dr.interpolate(T(czv)[tri[sel]].reshape(-1, 1).contiguous()[None], r2, ti); czt = Ct[0][cov][:, 0].cpu().numpy() * CZ
_rg = np.full(len(st['Vb']), 1.0, np.float32); _rg[HL] = 0.0
for r in range(7): _rg[OUT[:, r]] = (r + 1) / 7.0
Rt, _ = dr.interpolate(T(_rg)[tri[sel]].reshape(-1, 1).contiguous()[None], r2, ti); rgt = Rt[0][cov][:, 0].cpu().numpy()
CD = float(Aa.get('cd', 1)); CD0 = float(Aa.get('cd0', 0.30)); CD1 = float(Aa.get('cd1', 0.60)); TAILR = float(Aa.get('tail', 0.009)); TAILIN = float(Aa.get('tailin', 0.004))
acc_lo = None; hi_f = None; hi_ok = None; hi_w = None; a_c = None; c_ok = None
lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4); srgb = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, None) ** (1 / 2.4) - 0.055)
RZ = 2048; best = np.zeros(len(P), np.float32); alb = np.zeros((len(P), 3), np.float32); PW = float(Aa.get('pw', 3)); FW = float(Aa.get('fw', 1)); acc = np.zeros((len(P), 3), np.float32); wsum = np.zeros(len(P), np.float32)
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
    samp = lambda im: cv2.remap(im, np.pad(mx, (0, k_)).reshape(-1, 2048), np.pad(my, (0, k_)).reshape(-1, 2048), cv2.INTER_CUBIC).reshape(-1, 3)[:n_].astype(np.float32) / 255.0
    toalb = lambda rc: srgb(np.clip(lin(rc[:, ::-1]) / shade, 0, 1))[:, ::-1]
    a_lo = toalb(samp(cv2.GaussianBlur(clean, (0, 0), HSIG))) if HF > 0 else a_
    if acc_lo is None: acc_lo = np.zeros_like(alb); hi_w = np.zeros_like(alb); hi_f = np.zeros_like(alb); hi_ok = np.zeros(len(P), bool); a_c = np.zeros_like(alb); c_ok = np.zeros(len(P), bool)
    take = vis & (nz > best); alb[take] = a_[take]; best[take] = nz[take]; hi_w[take] = (a_ - a_lo)[take]
    if v == 'head_front':
        hi_f = a_ - a_lo; hi_ok = vis & (nview[:, 2].cpu().numpy() > HFN)
        a_c = toalb(samp(cv2.GaussianBlur(clean, (0, 0), CSIG))); c_ok = nview[:, 2].cpu().numpy() > -2.0
    if PW > 0: w_ = np.where(vis, np.clip(nz - NV, 0, None) ** PW, 0).astype(np.float32) * (FW if v == 'head_front' else 1.0); acc += a_ * w_[:, None]; wsum += w_; acc_lo += a_lo * w_[:, None]
    print('LIPPAINT25', v, 'texels seen', int(vis.sum()), 'taken', int(take.sum()), flush=True)
if PW > 0: ok_ = wsum > 1e-6; alb[ok_] = acc[ok_] / wsum[ok_][:, None]
if PW > 0 and HF > 0: hi = np.where(hi_ok[:, None], hi_f, hi_w); alb[ok_] = np.clip(acc_lo[ok_] / wsum[ok_][:, None] + HG * hi[ok_], 0, 1)
if CZ > 0:
    if CD > 0:   # inner rings of the corner columns = the side walls of the OPEN mouth (pale flaps in sing / surprised; magenta probe rap): parting-line dark there, hidden in the closed groove
        ln_ = (czt < 0.01) & (rgt < 0.08) & (best > 0); dark = np.median(a_c[ln_], 0) if ln_.sum() > 50 else a_c.min(0); t_ = np.clip((rgt - CD0) / (CD1 - CD0), 0, 1); k_d = (1 - t_ * t_ * (3 - 2 * t_)) * CD
        a_c = a_c * (1 - k_d[:, None]) + dark[None] * k_d[:, None]; print('LIPPAINT25 corner dark bgr', (dark * 255).round(), flush=True)
    m_ = (czt * c_ok)[:, None]; alb = alb * (1 - m_) + a_c * m_; best = np.maximum(best, (czt * c_ok > 0.5).astype(np.float32))
    if Aa.get('dbg'): alb[czt > 0.5] = (1.0, 0.0, 1.0); alb[(czt <= 0.5) & (wz < 0.99)] = (0.0, 1.0, 0.0)   # probe: corner zone magenta, outer ring fade green
    print('LIPPAINT25 corner zone texels', int((czt > 0.5).sum()), 'hf front texels', int(hi_ok.sum()), flush=True)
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
m = cv2.GaussianBlur(wpad * (den > 0), (0, 0), 0.8)[..., None]; out = tex * (1 - m) + painted * m
if TAILR > 0:   # r23 mouth2: the dark parting TAIL beyond the corner is outside the rim island (probe rap): face-texture texels blended from three drawings, the 3/4-left one draws a long crease.
    Vn = st['Vb']; cnr = [Vn[OUT[13, 6]], Vn[OUT[25, 6]]]; dmin = np.minimum(np.linalg.norm(Vn - cnr[0], axis=1), np.linalg.norm(Vn - cnr[1], axis=1))
    t_ = np.clip((dmin - TAILIN) / (TAILR - TAILIN), 0, 1); wt_v = (1 - t_ * t_ * (3 - 2 * t_)).astype(np.float32)
    sel2m = skin & ~selm & ~R['gum'] & (wt_v[trn] > 0).any(1) & ~inz[trn].all(1); sel2 = torch.nonzero(T(sel2m, torch.bool))[:, 0]
    cuv2 = S.buv.reshape(nT, 3, 2)[sel2].reshape(-1, 2); cl2 = torch.cat([cuv2 * 2 - 1, torch.zeros_like(cuv2[:, :1]), torch.ones_like(cuv2[:, :1])], 1); ti2 = torch.arange(len(sel2) * 3, device=DEV).reshape(-1, 3).int()
    r3, _ = dr.rasterize(ctx(), cl2[None], ti2, (H, W)); cov2 = r3[0, ..., 3] > 0
    P2, _ = dr.interpolate(Vb[tri[sel2]].reshape(-1, 3).contiguous()[None], r3, ti2); N2, _ = dr.interpolate(nrm[tri[sel2]].reshape(-1, 3).contiguous()[None], r3, ti2); P2 = P2[0][cov2]; N2 = F.normalize(N2[0][cov2], dim=-1)
    W2, _ = dr.interpolate(T(wt_v)[tri[sel2]].reshape(-1, 1).contiguous()[None], r3, ti2); w2 = W2[0][cov2][:, 0].cpu().numpy()
    v = 'head_front'; p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    t = target(v); clean = cv2.GaussianBlur(defreckle(t['raw'], t['masks'])[0], (0, 0), CSIG); _, pix, _ = project(P2, cam, 1024); nview = N2 @ B.T
    mx = pix[:, 0].cpu().numpy().astype(np.float32); my = pix[:, 1].cpu().numpy().astype(np.float32); n_ = len(mx); k_ = (-n_) % 2048
    rc = cv2.remap(clean, np.pad(mx, (0, k_)).reshape(-1, 2048), np.pad(my, (0, k_)).reshape(-1, 2048), cv2.INTER_CUBIC).reshape(-1, 3)[:n_].astype(np.float32) / 255.0
    shade = (sh9(nview)[:, :, None] * sh[None]).sum(1).clamp(min=SHMIN).cpu().numpy(); a2 = srgb(np.clip(lin(rc[:, ::-1]) / shade, 0, 1))[:, ::-1]
    w2 = w2 * (nview[:, 2].cpu().numpy() > 0.3); y2, x2 = np.nonzero(cov2.cpu().numpy()); y2 = H - 1 - y2
    n2 = np.zeros((H, W, 3), np.float32); m2 = np.zeros((H, W), np.float32); n2[y2, x2] = a2; m2[y2, x2] = w2; c2 = np.zeros((H, W), np.float32); c2[y2, x2] = 1
    d2_, i2_ = _ndi.distance_transform_edt(c2 < 0.5, return_indices=True); pad2 = (c2 < 0.5) & (d2_ < 2.5); n2[pad2] = n2[i2_[0][pad2], i2_[1][pad2]]; m2[pad2] = m2[i2_[0][pad2], i2_[1][pad2]]
    m2 = cv2.GaussianBlur(m2, (0, 0), 0.8)[..., None]; out = out * (1 - m2) + n2 * m2; print('LIPPAINT25 tail patch tris', int(sel2m.sum()), 'texels', int(cov2.sum()), flush=True)
cv2.imwrite(pt, (out * 255).clip(0, 255).astype(np.uint8))
ys, xs = np.nonzero(cvm > 0); y0, y1, x0, x1 = ys.min() - 20, ys.max() + 20, xs.min() - 20, xs.max() + 20
cv2.imwrite(f'{W15}/log/lippaint25_{TAG}.jpg', (np.hstack([tex[y0:y1, x0:x1], out[y0:y1, x0:x1], np.repeat(cvm[y0:y1, x0:x1, None], 3, 2)]) * 255).clip(0, 255).astype(np.uint8))
print('LIPPAINT25', TAG, 'rim tris', int(selm.sum()), 'texels', int(cvm.sum()), 'painted', int((best > 0).sum()), 'filled', int(((best <= 0)).sum()), flush=True)
