# nosepaint.py TAG [nv=0.08] : r19 nose base / philtrum / lip parting repainted by projection of the FRONT drawing, texel by texel with a view-space visibility test
# (z-buffer of the front camera): a texel takes the drawing's colour only if the front camera really sees that surface point, so nothing bleeds onto other skin.
# Run after sculpt19 'nose' (nostril openings closed to pits: the drawn nostril shadow is painted on the membrane). Edits build/TAG_tex_final.png. Debug log/nosepaint_TAG.jpg
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; DY = float(os.environ.get('NOSEDY', '0.004'));   # r3 Max: nose base / lips sit 4 mm higher than Jade's (fitted landmarks)
Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); NV = float(Aa.get('nv', 0.08))
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); Vb = T(st['Vb']); tri = S.btri.long(); nT = len(tri); skin_t = S.tri_inner < 0.5; nrm = vnormals(Vb, S.ntri); sh = T(st['sh'])
v = 'head_front'; p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
t = target(v); clean = defreckle(t['raw'], t['masks'])[0]; RZ = 2048
fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); front_t = (fn @ B.T)[:, 2] > 0
clip, _, _ = project(Vb, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]; tf = tri[front_t].int(); rast, _ = dr.rasterize(ctx(), c[None], tf, (RZ, RZ)); qz = ((Vb - tgt) @ B.T)[:, 2:3].contiguous(); zb, _ = dr.interpolate(qz[None], rast, tf)
zb = torch.where(rast[0, ..., 3] > 0, zb[0, ..., 0], torch.full_like(zb[0, ..., 0], -9.0))
pt = f'{W15}/build/{TAG}_tex_final.png'; tex = cv2.imread(pt).astype(np.float32) / 255.0; H, W = tex.shape[:2]
def sstep(a, b_, x): tt = np.clip((x - a) / (b_ - a), 0, 1); return tt * tt * (3 - 2 * tt)
cen = Vb[tri].mean(1); sel = torch.nonzero(skin_t & (cen[:, 0].abs() < 0.034) & (cen[:, 1] > (1.392 + DY)) & (cen[:, 1] < (1.458 + DY)) & (cen[:, 2] > 0.07))[:, 0]
cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); cov = r2[0, ..., 3] > 0
P, _ = dr.interpolate(Vb[tri[sel]].reshape(-1, 3).contiguous()[None], r2, ti); N, _ = dr.interpolate(nrm[tri[sel]].reshape(-1, 3).contiguous()[None], r2, ti); P = P[0][cov]; N = F.normalize(N[0][cov], dim=-1)
_, pix, _ = project(P, cam, 1024); q = (P - tgt) @ B.T; nview = N @ B.T; ix = (pix[:, 0] * (RZ / 1024)).long().clamp(0, RZ - 1); iy = (pix[:, 1] * (RZ / 1024)).long().clamp(0, RZ - 1)
vis = (q[:, 2] >= zb[iy, ix] - 0.0005) & (nview[:, 2] > NV)
mx = pix[:, 0].cpu().numpy().astype(np.float32); my = pix[:, 1].cpu().numpy().astype(np.float32)
def samp(img, interp): n_ = len(mx); k_ = (-n_) % 2048; o_ = cv2.remap(img, np.pad(mx, (0, k_)).reshape(-1, 2048), np.pad(my, (0, k_)).reshape(-1, 2048), interp); return o_.reshape(-1, *o_.shape[2:])[:n_]
refc = samp(clean, cv2.INTER_CUBIC).astype(np.float32) / 255.0
shade = (sh9(nview)[:, :, None] * sh[None]).sum(1).clamp(min=0.35).cpu().numpy()   # the underside of the nose is in shade in the drawing AND in the SH light: divide, but never by less than .35
lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4); srgb = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, None) ** (1 / 2.4) - 0.055)
alb = srgb(np.clip(lin(refc[:, ::-1]) / shade, 0, 1))[:, ::-1]; Pn = P.cpu().numpy()
# authored zone: nose base + philtrum + the lip parting line; fades out sideways and towards the nose tip / the lips proper
wz = sstep(0.030, 0.020, np.abs(Pn[:, 0])) * sstep((1.452 + DY), (1.444 + DY), Pn[:, 1]) * sstep(float(Aa.get('y0', (1.413 + DY))), float(Aa.get('y0', (1.413 + DY))) + 0.006, Pn[:, 1])   # stops above the lips: front-projected lip paint cost the 3/4 lip cells (lips contour 1.02 %, dE 3.4)
valid = vis.cpu().numpy() & (wz > 0); yv, xv = np.nonzero(cov.cpu().numpy()); yi = H - 1 - yv
if 'fix' in sys.argv:
    # CLOSED LOOP (second pass, after a first build + render): albedo *= drawing / Godot render at front-visible zone texels. The open-loop projection above left the nose-base
    # island pale (shade model of steep, down-facing texels does not match Godot exactly); the ratio needs no shade model. Hidden island texels are filled from visible ones.
    rend = cv2.imread(f'{W15}/metric/out/{TAG}/head_front.png'); assert rend.shape == clean.shape, (rend.shape, clean.shape)
    bl = lambda im: cv2.GaussianBlur(im.astype(np.float32) / 255.0, (0, 0), 1.2); rat = np.clip(lin(bl(clean)) + 0.004, 0, 1) / np.clip(lin(bl(rend)) + 0.004, 0, 1); rs = np.clip(samp(rat, cv2.INTER_LINEAR), 0.3, 3.0)
    wf = sstep(0.032, 0.022, np.abs(Pn[:, 0])) * sstep((1.452 + DY), (1.444 + DY), Pn[:, 1]) * sstep((1.392 + DY), (1.398 + DY), Pn[:, 1]); vz = vis.cpu().numpy() & (wf > 0)
    R_ = np.ones((H, W, 3), np.float32); k_ = np.zeros((H, W), np.float32); w_ = np.zeros((H, W), np.float32); cvm = np.zeros((H, W), np.float32); R_[yi, xv] = rs; k_[yi, xv] = vz; w_[yi, xv] = wf; cvm[yi, xv] = 1
    isl = np.zeros((H, W), bool); isl[int(H * (1 - 0.15)):, int(W * 0.69):int(W * 0.96)] = True; ic = isl & (cvm > 0) if os.environ.get('NOSEUV') else np.zeros((H, W), bool)
    m = cv2.GaussianBlur(w_ * k_, (0, 0), 0.8)[..., None]; tex2 = srgb(np.clip(lin(tex) * R_, 0, 1)).astype(np.float32); tex = tex * (1 - m) + tex2 * m
    if ic.any():
        src = (k_ > 0) & ic; fill = np.zeros_like(tex); den = np.zeros((H, W), np.float32); sf = src.astype(np.float32)
        for sg in (2, 5, 12, 30):
            a_ = cv2.GaussianBlur(tex * sf[..., None], (0, 0), sg); d_ = cv2.GaussianBlur(sf, (0, 0), sg); use = (den < 1e-3) & (d_ > 1e-3); fill[use] = a_[use] / d_[use][:, None]; den[use] = 1
        hid = ic & ~src & (den > 0); tex[hid] = fill[hid]
        from scipy import ndimage as _ndi
        dist_, idx_ = _ndi.distance_transform_edt(~ic, return_indices=True); pad = isl & ~ic & (dist_ < 9); tex[pad] = tex[idx_[0][pad], idx_[1][pad]]
    cv2.imwrite(pt, (tex * 255).clip(0, 255).astype(np.uint8)); print('NOSEPAINT fix', TAG, 'texels', int(k_.sum()), 'ratio p5 p50 p95', np.percentile(rs[vz], [5, 50, 95]).round(2), flush=True); sys.exit()
newc = np.zeros((H, W, 3), np.float32); kn = np.zeros((H, W), np.float32); wim = np.zeros((H, W), np.float32); newc[yi, xv] = alb; kn[yi, xv] = valid; wim[yi, xv] = wz
# texels of the zone the front camera does not see (membrane facing down, folds): filled from their painted neighbours (they kept old pale fold texels: shards under the
# nostrils). Isolated visible / hidden texels are noise of the grazing z-test: majority-filtered first.
k8 = cv2.morphologyEx(cv2.morphologyEx(kn.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).astype(np.float32); cvm = np.zeros((H, W), np.float32); cvm[yi, xv] = 1.0
lumn = newc @ np.array([0.114, 0.587, 0.299], np.float32); src = k8 * (kn > 0); fill = np.zeros_like(newc); den = np.zeros((H, W), np.float32)
for sg in (3, 7, 16, 40):
    a_ = cv2.GaussianBlur(newc * src[..., None], (0, 0), sg); d_ = cv2.GaussianBlur(src, (0, 0), sg); use = (den < 1e-3) & (d_ > 1e-3); fill[use] = a_[use] / d_[use][:, None]; den[use] = 1
painted = np.where(src[..., None] > 0.5, newc, fill); m = cv2.GaussianBlur(wim * cvm * den, (0, 0), 1.0)[..., None]; before = tex.copy()
if os.environ.get('NOSEUV'):   # the nose-base uv island (fitlib.new_uvs) is painted whole, and padded 8 texels outwards
    isl = np.zeros((H, W), bool); isl[int(H * (1 - 0.15)):, int(W * 0.69):int(W * 0.96)] = True; ic = isl & (cvm > 0); m = np.maximum(m, ic[..., None].astype(np.float32))
tex = tex * (1 - m) + painted * m
if os.environ.get('NOSEUV') and os.environ.get('NOSEAUTH'):
    # the island is AUTHORED, not projected (projection / shade division left pale glassy shards with dark rims there; a closed-loop ratio pass rang the same way: the
    # zone is ~5 px wide in the drawing and the render is 1-2 px off): one skin albedo (median of the philtrum texels next to it) darkened to the drawn nostril colour by
    # the drawing's DARKNESS only (blurred luminance), hidden texels by their distance to the pit.
    Lb = cv2.GaussianBlur(clean.astype(np.float32) / 255.0, (0, 0), 1.3); rb = samp(Lb, cv2.INTER_LINEAR); lr_ = rb @ np.array([0.114, 0.587, 0.299], np.float32)
    isl0 = np.zeros((H, W), bool); isl0[int(H * (1 - 0.15)):, int(W * 0.69):int(W * 0.96)] = True; inis = isl0[yi, xv]; vnp = vis.cpu().numpy()
    ring = (~inis) & vnp & (wz > 0.5) & (Pn[:, 1] < (1.440 + DY)); skinc = np.median(tex[yi, xv][ring], 0); Ls = np.median(lr_[ring]); iv = inis & vnp; Ld = np.percentile(lr_[iv], 2); darkc = np.percentile(rb[iv & (lr_ <= np.percentile(lr_[iv], 4))], 50, axis=0) / 0.8
    Dk = np.clip((Ls - lr_) / max(Ls - Ld, 1e-3), 0, 1); Dk = Dk * Dk * (3 - 2 * Dk)
    b_ = S.D['Body']; tmn = b_['tri_mat']; pv = np.unique(b_['tri'][tmn == list(b_['mats']).index('MH_Inner')]); pvp = st['Vb'][pv]; pvp = pvp[(np.abs(pvp[:, 0]) < 0.02) & (pvp[:, 1] > 1.42) & (pvp[:, 1] < 1.46) & (pvp[:, 2] > 0.09)]
    from scipy.spatial import cKDTree as _KD
    dpit = _KD(pvp).query(Pn)[0] if len(pvp) else np.full(len(Pn), 1.0); Dh = 1 - sstep(0.0010, 0.0045, dpit); Dk = np.where(vnp, np.maximum(Dk, 0.0), Dh)
    # skin albedo of the island = harmonic fill, on the mesh, of the albedo the surrounding (non-island) triangles have at the island's border vertices: continuous at the
    # border (one constant colour read as a pale patch)
    import scipy.sparse as _sp, scipy.sparse.linalg as _spl
    nzt = nose_zone_tris(b_); trn = b_['tri']; zv = np.zeros(len(st['Vb']), bool); zv[trn[nzt]] = True; uvn = S.buv.reshape(nT, 3, 2).cpu().numpy(); acc = np.zeros((len(zv), 3)); cnt = np.zeros(len(zv))
    skn = S.tri_inner.cpu().numpy() < 0.5
    for ti_ in np.nonzero(skn & ~nzt & zv[trn].any(1))[0]:
        cu = uvn[ti_].mean(0)
        for k_ in range(3):
            v_ = trn[ti_, k_]
            if zv[v_]: u_ = 0.6 * uvn[ti_, k_] + 0.4 * cu; acc[v_] += tex[int(np.clip((1 - u_[1]) * H, 0, H - 1)), int(np.clip(u_[0] * W, 0, W - 1))]; cnt[v_] += 1
    bd = cnt > 0; Cv = np.zeros((len(zv), 3)); Cv[bd] = acc[bd] / cnt[bd][:, None]; inn = zv & ~bd; e_ = np.concatenate([trn[nzt][:, [0, 1]], trn[nzt][:, [1, 2]], trn[nzt][:, [2, 0]]])
    A_ = _sp.coo_matrix((np.ones(len(e_) * 2), (np.r_[e_[:, 0], e_[:, 1]], np.r_[e_[:, 1], e_[:, 0]])), shape=(len(zv), len(zv))).tocsr(); A_.data[:] = 1; L_ = _sp.diags(np.asarray(A_.sum(1)).ravel()) - A_
    ii = np.nonzero(inn)[0]; bb = np.nonzero(bd)[0]
    if len(ii): Cv[ii] = np.stack([_spl.spsolve(L_[ii][:, ii].tocsc(), -(L_[ii][:, bb] @ Cv[bb, c_])) for c_ in range(3)], 1)
    Cv[~zv] = skinc; Ct, _ = dr.interpolate(T(Cv.astype(np.float32))[tri[sel]].reshape(-1, 3).contiguous()[None], r2, ti); skim = np.zeros((H, W, 3), np.float32); skim[yi, xv] = Ct[0][cov].cpu().numpy()
    Dim = np.zeros((H, W), np.float32); Dim[yi, xv] = Dk * inis; Dim = cv2.GaussianBlur(Dim, (0, 0), 2.0)[..., None]; auth = skim * (1 - Dim) + np.minimum(darkc[None, None], skim) * Dim
    icm = isl0 & (cvm > 0); tex[icm] = auth[icm]
    from scipy import ndimage as _ndi
    dist_, idx_ = _ndi.distance_transform_edt(~icm, return_indices=True); pad = isl0 & ~icm; tex[pad] = tex[idx_[0][pad], idx_[1][pad]]; print('NOSEPAINT border verts', int(bd.sum()), 'inner', len(ii)); print('NOSEPAINT island skin', (skinc[::-1] * 255).round(), 'dark', (darkc[::-1] * 255).round(), 'pit verts', len(pvp), flush=True)
if os.environ.get('NOSEUV') and not os.environ.get('NOSEAUTH'):
    from scipy import ndimage as _ndi
    dist_, idx_ = _ndi.distance_transform_edt(~ic, return_indices=True); pad = isl & ~ic & (dist_ < 9); tex[pad] = tex[idx_[0][pad], idx_[1][pad]]
# the lip parting line: front-visible texels that the drawing shows as the dark line between the lips take its colour (pale inner-lip texels read as a white line)
lm_ = cv2.dilate(t['masks']['lips'].astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; Lr = clean.astype(np.float32) @ np.array([0.114, 0.587, 0.299], np.float32)
line = (lm_ & (Lr < 0.72 * np.median(Lr[t['masks']['lips']]))).astype(np.uint8); nl, ll, stl, _ = cv2.connectedComponentsWithStats(line)
if nl > 1:
    line = (ll == 1 + np.argmax(stl[1:, cv2.CC_STAT_WIDTH])).astype(np.float32); line = cv2.GaussianBlur(cv2.dilate(line, np.ones((3, 3), np.uint8)), (0, 0), 0.8)
    wl = samp(line, cv2.INTER_LINEAR) * vis.cpu().numpy() * (np.abs(Pn[:, 0]) < 0.03) * (Pn[:, 1] > (1.395 + DY)) * (Pn[:, 1] < (1.422 + DY)); ml = np.zeros((H, W), np.float32); ml[yi, xv] = wl
    ml = cv2.GaussianBlur(ml, (0, 0), 0.7)[..., None]; tex = tex * (1 - ml) + newc * ml; print('NOSEPAINT lip parting texels', int((ml > 0.5).sum()), flush=True)

if os.environ.get('NOSEUV') and nl > 1:   # swatch of the lip-contact triangles (fitlib.lip_line_tris): the drawn parting-line colour
    lc = np.median((clean.astype(np.float32) / 255.0)[line > 0.6], 0) if (line > 0.6).any() else np.array([0.2, 0.25, 0.45]); tex[int(H * 0.95):int(H * 0.99), int(W * 0.96):] = lc; print('NOSEPAINT lip line colour', (lc[::-1] * 255).round(), flush=True)
if os.environ.get('NOSEUV'):   # pad the whole island rectangle with the nearest island colour (mip levels and sliver triangles on the island rim sampled the background: brown specks)
    from scipy import ndimage as _ndi
    R0, C0, C1 = int(H * 0.85), int(W * 0.69), int(W * 0.955); icp = (cvm[R0:, C0:C1] > 0); icp = cv2.erode(icp.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; sub = tex[R0:, C0:C1]
    if icp.any(): _, ix_ = _ndi.distance_transform_edt(~icp, return_indices=True); sub[~icp] = sub[ix_[0][~icp], ix_[1][~icp]]
cv2.imwrite(pt, (tex * 255).clip(0, 255).astype(np.uint8))
ys, xs = np.nonzero(kn > 0); y0, y1, x0, x1 = ys.min() - 20, ys.max() + 20, xs.min() - 20, xs.max() + 20
cv2.imwrite(f'{W15}/log/nosepaint_{TAG}.jpg', (np.hstack([before[y0:y1, x0:x1], tex[y0:y1, x0:x1]]) * 255).clip(0, 255).astype(np.uint8))
print('NOSEPAINT', TAG, 'texels painted', int(kn.sum()), 'of', int((wim > 0).sum()), flush=True)
