# nz_nosepaint.py TAG : Max r5 nz port of Jade r22 tools/nosepaint23.py (zone = NOSE5UV / build/nz_alar.npz; Max literals: nose/lip 4 mm higher (ybot 1.4205), philtrum ellipse off
# by default (prx=0), 4096 atlas (pad 8)). Run after jawpaint, before apply_fit. Backup TAG_tex_final_prenz.png. Original header:
# nosepaint23.py TAG [zone=build/alar23_zone.npz fall=0.005 pcy= prx= pry= ybot= blend= nv= views=] : r22 nose. Paints the alar-crease uv islands (fitlib.new_uvs N23_ALARUV,
# tools/alarzone23.py) WHOLE by projection of the drawings (front + both 3/4, z-test, facing-weighted blend, de-lit with the fitted SH light = lippaint22's method), and
# blends the same projection into the neighbouring texels (vertex weight 1 on the island, smooth to 0 over 'fall' metres of 3D distance; plus an ellipse on the philtrum
# column: its steep sides were painted from the front drawing only = pale vertical seam in 3/4) so no tone step is left on the island border.
# Run after lippaint21 (lip rim wins below 'ybot'), before earpaint22 / neckalpha21. Edits build/TAG_tex_final.png (backup TAG_tex_final_prenz.png). Debug log/nz_nosepaint_TAG.jpg
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr
from scipy.spatial import cKDTree
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fa = lambda k, d: float(Aa.get(k, d)); NV = fa('nv', 0.15); SHMIN = fa('shmin', 0.75); VIEWS = Aa.get('views', 'head_front,head_q34_l,head_q34_r').split(',')
Z = np.load(Aa.get('zone') or os.environ.get('NOSE5UV') or f'{W15}/build/nz_alar.npz'); alar = Z['alar']
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); Vb = T(st['Vb']); tri = S.btri.long(); nT = len(tri); nrm = vnormals(Vb, S.ntri); sh = T(st['sh'])
vb = st['Vb']; trn = tri.cpu().numpy(); zv = np.unique(trn[alar]); d = cKDTree(vb[zv]).query(vb)[0]; w = np.clip(1 - d / fa('fall', 0.005), 0, 1); wv = w * w * (3 - 2 * w)
if fa('prx', 0) > 0:   # philtrum column
    rr = np.sqrt((vb[:, 0] / fa('prx', 0.011)) ** 2 + ((vb[:, 1] - fa('pcy', 1.4285)) / fa('pry', 0.010)) ** 2); IN = fa('pin', 0.5); wp = np.clip((1 - rr) / (1 - IN), 0, 1); wv = np.maximum(wv, wp * wp * (3 - 2 * wp) * (vb[:, 2] > 0.085))
if fa('ucx', 0) > 0:   # the steps running down from each wing base (steep to every view: dark 'fangs' under the wings): ellipse per side
    for sx_ in (1, -1): ru = np.sqrt(((vb[:, 0] - sx_ * fa('ucx', 0)) / fa('urx', 0.005)) ** 2 + ((vb[:, 1] - fa('ucy', 1.4315)) / fa('ury', 0.006)) ** 2); wu = np.clip((1 - ru) / 0.5, 0, 1); wv = np.maximum(wv, wu * wu * (3 - 2 * wu) * (vb[:, 2] > 0.085))
if fa('bx', 0) > 0:   # box=whole nose base: |x| < bx, y < by1, soft 4 mm edges
    sb_ = lambda t: np.clip(t / 0.004, 0, 1) ** 2 * (3 - 2 * np.clip(t / 0.004, 0, 1)); wv = np.maximum(wv, sb_(fa('bx', 0) - np.abs(vb[:, 0])) * sb_(fa('by1', 1.450) - vb[:, 1]) * (vb[:, 2] > 0.085))
wlow = np.clip((vb[:, 1] - fa('ybot', 1.4205)) / 0.003, 0, 1); wv = wv * wlow; wv[zv] = 1.0
_pu = f'{W15}/build/{TAG}_fit_prenzunf.npz'
if fa('unf', 1) > 0 and os.path.exists(_pu):   # Max r5 nz: verts moved by tools/nz_unfold.py (sill / upper-lip fold) carry stale texels: re-project them too (weight 1, smooth fall-off 'ufall' m)
    mvd = np.linalg.norm(vb - np.load(_pu)['Vb'], axis=1) > 0.0003; du = cKDTree(vb[mvd]).query(vb)[0]; wu_ = np.clip(1 - du / fa('ufall', 0.003), 0, 1); wv = np.maximum(wv, wu_ * wu_ * (3 - 2 * wu_)); print('NZPAINT unfold-moved verts', int(mvd.sum()), flush=True)
wv = wv.astype(np.float32)
uvn = S.buv.reshape(nT, 3, 2).cpu().numpy(); e1 = uvn[:, 1] - uvn[:, 0]; e2 = uvn[:, 2] - uvn[:, 0]; au = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0])
skin = (S.tri_inner.cpu().numpy() < 0.5); selm = skin & (wv[trn].max(1) > 0) & (au > 1e-9); sel = torch.nonzero(T(selm, torch.bool))[:, 0]
pt = f'{W15}/build/{TAG}_tex_final.png'; bk = pt.replace('.png', '_prenz.png')
if not os.path.exists(bk): cv2.imwrite(bk, cv2.imread(pt))
tex = cv2.imread(bk).astype(np.float32) / 255.0; H, W = tex.shape[:2]
def rast_uv(ids):
    cuv = S.buv.reshape(nT, 3, 2)[ids].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(ids) * 3, device=DEV).reshape(-1, 3).int()
    r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); return r2, ti
r2, ti = rast_uv(sel); cov = r2[0, ..., 3] > 0
P, _ = dr.interpolate(Vb[tri[sel]].reshape(-1, 3).contiguous()[None], r2, ti); N, _ = dr.interpolate(nrm[tri[sel]].reshape(-1, 3).contiguous()[None], r2, ti); P = P[0][cov]; N = F.normalize(N[0][cov], dim=-1)
Wt, _ = dr.interpolate(T(wv)[tri[sel]].reshape(-1, 1).contiguous()[None], r2, ti); wz = Wt[0][cov][:, 0].cpu().numpy()
isl_t = T(alar, torch.bool)[sel][(r2[0, ..., 3][cov] - 1).long()].cpu().numpy()   # texel belongs to an island triangle
FACEN = fa('facen', 0)   # r23 nose2 (default 0 = q4): 1 = the facing test / blend weight also use the triangle's GEOMETRIC normal (min with the interpolated one): a steep sliver next to well-facing triangles borrowed their vertex normals, counted as well seen and took the wing-edge shading of a grazing view (hard dark wedge = the 'tick' beside the ala)
if FACEN > 0: _fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); FN = F.normalize(_fn[sel][(r2[0, ..., 3][cov] - 1).long()], dim=-1)
lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4); srgb = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, None) ** (1 / 2.4) - 0.055)
RZ = 2048; best = np.zeros(len(P), np.float32); BLEND = fa('blend', 2); asum = np.zeros((len(P), 3), np.float32); wsum = np.zeros(len(P), np.float32)
for v in VIEWS:
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    t = target(v); clean = defreckle(t['raw'], t['masks'])[0]
    fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); front_t = (fn @ B.T)[:, 2] > 0
    clip, _, _ = project(Vb, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]; tf = tri[front_t].int(); rast, _ = dr.rasterize(ctx(), c[None], tf, (RZ, RZ)); qz = ((Vb - tgt) @ B.T)[:, 2:3].contiguous(); zb, _ = dr.interpolate(qz[None], rast, tf)
    zb = torch.where(rast[0, ..., 3] > 0, zb[0, ..., 0], torch.full_like(zb[0, ..., 0], -9.0))
    _, pix, _ = project(P, cam, 1024); q = (P - tgt) @ B.T; nview = N @ B.T; ix = (pix[:, 0] * (RZ / 1024)).long().clamp(0, RZ - 1); iy = (pix[:, 1] * (RZ / 1024)).long().clamp(0, RZ - 1)
    zbias = 0.0004 + fa("zslope", 1.5) * (torch.exp(p[3]) / RZ) * torch.sqrt((1 - nview[:, 2] ** 2).clamp(min=0)) / nview[:, 2].clamp(min=0.05)   # slope-scaled: a fixed 0.4 mm z tolerance fails on every other texel of a steep triangle (stripes of another view's colour = hatching)
    vis_t = (q[:, 2] >= zb[iy, ix] - zbias) & (nview[:, 2] > NV)
    if fa('occ', 0) > 0:   # (default OFF: na8 = orange blotches, it rejects good views too) occlusion-boundary guard: a texel within 3 px of a NEARER surface (the wing in front of the crease) took that surface's colour through the slope bias (orange saw-tooth specks)
        zmx = F.max_pool2d(zb[None, None], 7, 1, 3)[0, 0]; tanv = torch.sqrt((1 - nview[:, 2] ** 2).clamp(min=0)) / nview[:, 2].clamp(min=0.05); vis_t = vis_t & (q[:, 2] >= zmx[iy, ix] - (0.0008 + 1.2 * 3.5 * (torch.exp(p[3]) / RZ) * tanv))
    nzf_ = (FN @ B.T)[:, 2] if FACEN > 0 else None
    if FACEN > 1: vis_t = vis_t & (nzf_ > NV)
    vis = vis_t.cpu().numpy(); nz = nview[:, 2].cpu().numpy() * (fa('frontw', 2.0) if v == 'head_front' else 1.0)
    mx = pix[:, 0].cpu().numpy().astype(np.float32); my = pix[:, 1].cpu().numpy().astype(np.float32); n_ = len(mx); k_ = (-n_) % 2048
    o_ = cv2.remap(clean, np.pad(mx, (0, k_)).reshape(-1, 2048), np.pad(my, (0, k_)).reshape(-1, 2048), cv2.INTER_CUBIC); refc = o_.reshape(-1, 3)[:n_].astype(np.float32) / 255.0
    shade = (sh9(nview)[:, :, None] * sh[None]).sum(1).clamp(min=SHMIN).cpu().numpy(); a_ = srgb(np.clip(lin(refc[:, ::-1]) / shade, 0, 1))[:, ::-1]
    w_ = np.where(vis, np.clip(nz, 0, None) ** BLEND, 0).astype(np.float32); asum += a_ * w_[:, None]; wsum += w_; best = np.maximum(best, np.where(vis, nz if nzf_ is None else np.where(isl_t, np.minimum(nz, nzf_.cpu().numpy()), nz), 0))   # facen: 'well seen' needs the geometric facing too; the blend weights stay smooth (interpolated normals)
    print('NZPAINT', v, 'texels seen', int(vis.sum()), 'island texels seen', int((vis & isl_t).sum()), flush=True)
alb = asum / np.maximum(wsum, 1e-6)[:, None]
yv, xv = np.nonzero(cov.cpu().numpy()); yi = H - 1 - yv
newc = np.zeros((H, W, 3), np.float32); kn = np.zeros((H, W), np.float32); wim = np.zeros((H, W), np.float32); cvm = np.zeros((H, W), np.float32); ism = np.zeros((H, W), np.float32)
# texels no view sees better than 'nvhi' (grazing: stretched drawing pixels = hatching, de-lit pale / dark streaks) take the neighbouring well-seencolour
newc[yi, xv] = alb; kn[yi, xv] = best > fa('nvhi', 0.4);  wim[yi, xv] = wz; cvm[yi, xv] = 1.0; ism[yi, xv] = isl_t; wim = np.maximum(wim, ism)
src = kn.copy(); fill = np.zeros_like(newc); den = np.zeros((H, W), np.float32)
for sg in (2, 4, 9, 20, 45):   # unseen texels: nearest seen colour (in uv space; on the island that is the neighbouring crease skin)
    a_ = cv2.GaussianBlur(newc * src[..., None], (0, 0), sg); d_ = cv2.GaussianBlur(src, (0, 0), sg); use = (den < 1e-3) & (d_ > 1e-3); fill[use] = a_[use] / d_[use][:, None]; den[use] = 1
if fa('fsg', 0) > 0:   # r23 nose2 (default 0 = q4): unseen ISLAND texels take a wide-neighbourhood mean instead (the nearest seen texels of a steep sliver are the dark groove line = the 'tick'); other texels keep the nearest fill (wide fill under the nostril steps gave a white speck, rb5)
    a_ = cv2.GaussianBlur(newc * src[..., None], (0, 0), fa('fsg', 0)); d_ = cv2.GaussianBlur(src, (0, 0), fa('fsg', 0)); use = (ism > 0.5) & (src < 0.5) & (d_ > 1e-3); fill[use] = a_[use] / d_[use][:, None]
painted = np.where(src[..., None] > 0.5, newc, fill)
from scipy import ndimage as _ndi
PAD = int(fa('pad', 8)); dist_, idx_ = _ndi.distance_transform_edt(cvm < 0.5, return_indices=True); pad = (cvm < 0.5) & (dist_ < PAD); wpad = wim.copy(); wpad[pad] = wim[idx_[0][pad], idx_[1][pad]]; painted[pad] = painted[idx_[0][pad], idx_[1][pad]]
isp = ism.copy(); isp[pad] = ism[idx_[0][pad], idx_[1][pad]]
if fa('med', 0) > 0: p8 = (painted * 255).clip(0, 255).astype(np.uint8); painted = np.where(isp[..., None] > 0.5, cv2.medianBlur(p8, int(fa('med', 0))).astype(np.float32) / 255.0, painted)   # island despeckle
if fa('fsm', 1.5) > 0: sm_ = cv2.GaussianBlur(painted, (0, 0), fa('fsm', 1.5)); kp_ = cv2.GaussianBlur(src, (0, 0), 1.0)[..., None]; painted = painted * kp_ + sm_ * (1 - kp_)   # filled texels: soft
m = np.maximum(cv2.GaussianBlur(wpad * (den > 0), (0, 0), 0.8), isp)[..., None]; out = tex * (1 - m) + painted * m
if 'mag' in sys.argv: out[isp > 0.5] = (1.0, 0.0, 1.0)   # probe: island texels magenta
cv2.imwrite(pt, (out * 255).clip(0, 255).astype(np.uint8))
ys, xs = np.nonzero(ism > 0); y0, y1, x0, x1 = ys.min() - 12, ys.max() + 12, xs.min() - 12, xs.max() + 12
cv2.imwrite(f'{W15}/log/nz_nosepaint_{TAG}.jpg', (np.hstack([out[y0:y1, x0:x1], np.repeat(kn[y0:y1, x0:x1, None], 3, 2)]) * 255).clip(0, 255).astype(np.uint8))
print('NZPAINT', TAG, 'tris', int(selm.sum()), 'island tris', int(alar.sum()), 'texels', int(cvm.sum()), 'island texels', int(ism.sum()), 'well seen', int((best > fa('nvhi', 0.4)).sum()), 'island filled', int(((best <= fa('nvhi', 0.4)) & isl_t).sum()), flush=True)
