# viewpaint.py TAG [views=head_profile_l,head_profile_r] [lo=0.55 hi=0.85] : r17 authored side paint. Skin texels that FACE a given turnaround view (n.v between lo and hi
# -> weight 0..1) are repainted by single-view projection of that drawing (albedo = reference / SH shade). Where the drawing shows hair over those texels
# (temple, behind the ear) they get clean skin filled in from their painted neighbours. Edits build/TAG_tex_final.png in place (run after eyepaint.py).
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; A = dict(a.split('=') for a in sys.argv[2:] if '=' in a); VIEWS_ = A.get('views', 'head_front,head_profile_l,head_profile_r').split(','); LO = float(A.get('lo', 0.35)); HI = float(A.get('hi', 0.90)); LO2 = float(A.get('lo2', 0.88)); HI2 = float(A.get('hi2', 0.96)); UNDER_NY = float(A.get('under', -0.35))   # lo2/hi2: band for 3/4 views (only texels that face them squarely)
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']
Vb = T(st['Vb']); tri = S.btri.long(); nT = len(tri); skin_t = S.tri_inner < 0.5; nrm = vnormals(Vb, S.ntri); sh = T(st['sh'])
pt = f'{W15}/build/{TAG}_tex_final.png'; tex = cv2.imread(pt).astype(np.float32) / 255.0; H, W = tex.shape[:2]; RZ = 2048
def sstep(a, b_, x): tt = np.clip((x - a) / (b_ - a), 0, 1); return tt * tt * (3 - 2 * tt)
lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4); srgb = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, None) ** (1 / 2.4) - 0.055)
VC = np.zeros((len(st['Vb']), 3), np.float32); VW = np.zeros(len(st['Vb']), np.float32)
for v in VIEWS_:
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    t = target(v); clean = defreckle(t['raw'], t['masks'])[0]; m_ = t['masks']
    ok_ref = cv2.erode(t['face'].astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32); hairm = cv2.dilate(t['other'].astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    if A.get('noghostear') and 'profile' in v:   # r3 (Max): the drawn ear sits ~2 cm off the mesh ear; its pixels painted a ghost ear on the cheek/temple skin. Treat them as hair (clean skin fill)
        ec_x = 622 if v.endswith('_l') else 450; em_ = np.zeros_like(hairm); cv2.ellipse(em_, (ec_x, 445), (int(A.get('earrx', 66)), int(A.get('earry', 90))), 0, 0, 360, 1.0, -1); hairm = np.maximum(hairm, em_)
    eyem = cv2.dilate(t['eye_in'].astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32); darkm = cv2.dilate((m_['dark'] & ~t['zone']).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)   # stray dark strands on skin (a wider near-black rule was tried: it erased the profile brows)
    Ve = S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + v])); fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); front_t = ((fn @ B.T)[:, 2] > 0)
    Vall = torch.cat([Vb, Ve]); tri_all = torch.cat([tri[front_t], S.etri.long() + len(Vb)]).int(); clip, _, _ = project(Vall, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]
    rast, _ = dr.rasterize(ctx(), c[None], tri_all, (RZ, RZ)); qz = ((Vall - tgt) @ B.T)[:, 2:3].contiguous(); zb, _ = dr.interpolate(qz[None], rast, tri_all); zb = torch.where(rast[0, ..., 3] > 0, zb[0, ..., 0], torch.full_like(zb[0, ..., 0], -9.0))
    sel = torch.nonzero(skin_t & front_t & (Vb[tri].mean(1)[:, 1] > 1.27))[:, 0]
    cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
    r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); cov = (r2[0, ..., 3] > 0)
    Pc = Vb[tri[sel]].reshape(-1, 3).contiguous(); Nc = nrm[tri[sel]].reshape(-1, 3).contiguous(); P, _ = dr.interpolate(Pc[None], r2, ti); N, _ = dr.interpolate(Nc[None], r2, ti); P = P[0][cov]; N = F.normalize(N[0][cov], dim=-1)
    _, pix, _ = project(P, cam, 1024); q = (P - tgt) @ B.T; nview = N @ B.T
    ix = (pix[:, 0] * (RZ / 1024)).long().clamp(0, RZ - 1); iy = (pix[:, 1] * (RZ / 1024)).long().clamp(0, RZ - 1)
    _, pv3, _ = project(Vb, cam, 1024); tp = pv3[tri[sel]]; sa = ((tp[:, 1, 0] - tp[:, 0, 0]) * (tp[:, 2, 1] - tp[:, 0, 1]) - (tp[:, 2, 0] - tp[:, 0, 0]) * (tp[:, 1, 1] - tp[:, 0, 1])).abs()
    tu = S.buv.reshape(nT, 3, 2)[sel]; ua = ((tu[:, 1, 0] - tu[:, 0, 0]) * (tu[:, 2, 1] - tu[:, 0, 1]) - (tu[:, 2, 0] - tu[:, 0, 0]) * (tu[:, 1, 1] - tu[:, 0, 1])).abs() + 1e-12
    ratio = sa / ua; okt = ratio > 0.3 * ratio[ratio > 0].median(); tid2 = (r2[0, ..., 3].long() - 1)[cov]
    vis = (q[:, 2] >= zb[iy, ix] - 0.0008) & okt[tid2]; nz = nview[:, 2].cpu().numpy()
    mx = pix[:, 0].cpu().numpy().astype(np.float32); my = pix[:, 1].cpu().numpy().astype(np.float32)
    def samp(img, interp):
        n_ = len(mx); k_ = (-n_) % 2048; ax = np.pad(mx, (0, k_)).reshape(-1, 2048); ay = np.pad(my, (0, k_)).reshape(-1, 2048); o_ = cv2.remap(img, ax, ay, interp); return o_.reshape(-1, *o_.shape[2:])[:n_]
    refc = samp(clean, cv2.INTER_CUBIC).astype(np.float32) / 255.0; okr = samp(ok_ref, cv2.INTER_LINEAR); hm = samp(hairm, cv2.INTER_LINEAR); em = samp(eyem, cv2.INTER_LINEAR); dm = samp(darkm, cv2.INTER_LINEAR)
    inframe = (mx > 2) & (mx < 1021) & (my > 2) & (my < 1021)
    shade = (sh9(nview)[:, :, None] * sh[None]).sum(1).clamp(min=0.25).cpu().numpy(); alb = srgb(np.clip(lin(refc[:, ::-1]) / shade, 0, 1))[:, ::-1]
    Pn = P.cpu().numpy(); side_x = float(B[2][0]); earz = 0.0 * Pn[:, 0]   # the ear on this side: every texel the profile sees
    wv = (np.maximum(sstep(LO, HI, nz), earz * (nz > 0.08)) if 'profile' in v else sstep(LO2, HI2, nz)) * inframe
    if A.get('protect') and v != 'head_front':   # r2 (Max): side / 3/4 paint may not touch texels the FRONT drawing paints (front-facing n.v_front above lo3..hi3)
        pf_ = T(st['cam_head_front']); Bf_ = cam_basis(pf_[0], pf_[1], pf_[2]); nzf_ = (N @ Bf_.T)[:, 2].cpu().numpy()
        wv = wv * (1 - sstep(float(A.get('lo3', 0.45)) - float(A.get('pmargin', 0.10)), float(A.get('hi3', 0.70)) - float(A.get('pmargin', 0.10)), nzf_))
    if v == 'head_front': wv = sstep(1.385, 1.360, Pn[:, 1]) * np.ones_like(nz)   # r18: the front drawing paints only the NECK (below the jaw); where it shows collar or hair the neck gets clean skin filled in
    FACEW = None
    if v == 'head_front' and A.get('face'):   # r2 (Max): the front drawing also repaints every face texel that faces it (n.v > lo3..hi3) above the jaw: fitted specks/stripes/strand ghosts go, hair over the forehead gets clean fill
        FACEW = sstep(float(A.get('lo3', 0.45)), float(A.get('hi3', 0.70)), nz) * sstep(1.360, 1.385, Pn[:, 1]) * (np.abs(Pn[:, 0]) < float(A.get('xmax', 0.062)))
        wv = np.maximum(wv * (0 if A.get('noneck') else 1), FACEW)
    ec_ = st['ec']; el_ = np.minimum(*[np.sqrt(((Pn[:, 0] - ec_[k_][0]) / 0.037) ** 2 + ((Pn[:, 1] - ec_[k_][1] - 0.005) / 0.027) ** 2) for k_ in (0, 1)])
    if not (A.get('sidebrow') and 'profile' in v): wv = wv * sstep(0.95, 1.30, el_)   # r2: with protect=1 the profiles may paint their own brow/eye side (front texels are protected)
    visn = vis.cpu().numpy()   # the eye-and-brow patch authored from the front drawing (eyepaint.py) stays whole: no seam through the brow
    valid = visn & (okr > 0.9) & (hm < 0.2) & (em < 0.2) & (dm < 0.2) & (wv > 0)
    under_hair = visn & ((hm > 0.5) | (dm > 0.5)) & (em < 0.2) & (wv > 0)          # the drawing has hair here: give the skin a clean fill
    if v == 'head_front' and FACEW is None: valid = valid & (nz > 0.25); under_hair = (~valid) & (wv > 0)
    elif v == 'head_front': valid = valid & (nz > 0.25)   # neck: every texel the drawing does not show as plain skin (under the chin, behind the collar, grazing) gets the clean fill
    yv, xv = np.nonzero(cov.cpu().numpy()); yi = H - 1 - yv
    newc = np.zeros((H, W, 3), np.float32); kn = np.zeros((H, W), np.float32); wim = np.zeros((H, W), np.float32); uh = np.zeros((H, W), np.float32)
    newc[yi, xv] = alb; kn[yi, xv] = valid; wim[yi, xv] = wv; uh[yi, xv] = under_hair
    fill = np.zeros_like(newc); den = np.zeros((H, W), np.float32)
    for sg in (8, 20, 45):
        a_ = cv2.GaussianBlur(newc * kn[..., None], (0, 0), sg); d_ = cv2.GaussianBlur(kn, (0, 0), sg); use = (den < 1e-3) & (d_ > 1e-3); fill[use] = a_[use] / d_[use][:, None]; den[use] = 1
    painted = np.where(kn[..., None] > 0.5, newc, fill); m = wim * np.maximum(kn, uh * den); m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]
    tex = tex * (1 - m) + painted * m
    # per-vertex samples for the neck / underside field (see below)
    pvn = pv3.cpu().numpy(); vx = (pvn[:, 0] * (RZ / 1024)).astype(int).clip(0, RZ - 1); vy = (pvn[:, 1] * (RZ / 1024)).astype(int).clip(0, RZ - 1); qv = ((Vb - tgt) @ B.T)[:, 2].cpu().numpy(); nzv = (nrm @ B.T)[:, 2].cpu().numpy()
    cb = cv2.GaussianBlur(clean, (0, 0), 2.0).astype(np.float32) / 255.0; xi = pvn[:, 0].round().astype(int).clip(0, 1023); yi_ = pvn[:, 1].round().astype(int).clip(0, 1023)
    bad_ = cv2.dilate(((ok_ref < 0.5) | (hairm > 0.5) | (darkm > 0.5)).astype(np.uint8), np.ones((9, 9), np.uint8))
    okv = (qv >= zb.cpu().numpy()[vy, vx] - 0.0015) & (nzv > 0.30) & (bad_[yi_, xi] == 0) & (pvn[:, 0] > 2) & (pvn[:, 0] < 1021) & (pvn[:, 1] > 2) & (pvn[:, 1] < 1021)
    shv = (sh9(nrm @ B.T)[:, :, None] * sh[None]).sum(1).clamp(min=0.25).cpu().numpy(); av = srgb(np.clip(lin(cb[yi_, xi][:, ::-1]) / shv, 0, 1))[:, ::-1]; wv_ = okv * nzv ** 2
    VC += av * wv_[:, None]; VW += wv_
    print('VIEWPAINT', v, 'painted texels', int(kn.sum()), 'filled under hair', int((uh * den).sum()), flush=True)
# r18: neck + jaw underside as a smooth per-vertex colour field. The spherical UV is badly stretched below the jaw (stripes, blocks, tongue texels on the same uv), so this
# zone is not painted in texture space: each zone vertex takes the de-lit colour of the drawings that see it (front, profiles; blurred 2 px), unseen vertices get the
# harmonic fill over the mesh, and the field is rasterised into the texture with a soft border at the jaw edge.
import geoclean
_V0, _tri, _A, _N, _sk = geoclean.topo(); _tongue = geoclean.zone_tongue(_V0, _N, _A); Vn = Vb.cpu().numpy(); nn = nrm.cpu().numpy()
wz = np.maximum(sstep(1.380, 1.372, Vn[:, 1]) * sstep(0.050, 0.036, Vn[:, 2]), sstep(-0.45, -0.75, nn[:, 1]) * (Vn[:, 1] < 1.40) * (Vn[:, 2] < 0.092)) * (Vn[:, 1] > 1.20) * ~_tongue
if A.get('noneck'): wz = wz * 0
zv = wz > 0; col = VC / np.maximum(VW, 1e-6)[:, None]; src = zv & (VW > 0.3) & (wz > 0.6)
if zv.any():
    import scipy.sparse as sp, scipy.sparse.linalg as spl
    Az = _A[zv][:, zv]; Lz = sp.diags(np.asarray(Az.sum(1)).ravel()) - Az; sz = src[zv]; cz = col[zv]
    M = (Lz + sp.diags(sz * 0.6 + 1e-6)).tocsc(); cz = np.stack([spl.spsolve(M, (sz * 0.6) * cz[:, k]) for k in range(3)], 1)   # soft data term: seen vertices are also smoothed a little
    col = np.zeros((len(Vn), 3), np.float32); col[zv] = cz
    sel = torch.nonzero(skin_t & T(zv[_tri].any(1) & ~_tongue[_tri].any(1), torch.bool))[:, 0]
    cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
    r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); att = torch.cat([T(col), T(wz)[:, None], T(zv.astype(np.float32))[:, None]], 1)[tri[sel]].reshape(-1, 5).contiguous(); a_, _ = dr.interpolate(att[None], r2, ti)
    a_ = np.flipud(a_[0].cpu().numpy()); cov_ = np.flipud((r2[0, ..., 3] > 0).cpu().numpy()); m = (a_[..., 3] * cov_)[..., None]; cz_ = a_[..., :3] / np.maximum(a_[..., 4:5], 1e-3)
    tex = tex * (1 - m) + cz_ * m
    print('VIEWPAINT neck/underside vertex field: zone verts', int(zv.sum()), 'seen', int(src.sum()), flush=True)
# r18: authored ears. The mesh ear (MakeHuman 'ears' group, placed by tools/earplace.py) does not register with the drawn profile ear, so projecting the drawings onto it
# gave shards. The ear and the skin within 4 vertex rings are painted as a per-vertex field instead: plain skin colour carried in from the cheek in front of the ear
# (harmonic), darkened and warmed in the hollows (depth below the ear's outer plane + local concavity). The geometry and the SH light do the rest.
ear_all = S.D['Body']['w_ears'] > 0.5; deg = np.asarray(_A.sum(1)).ravel(); H2, W2 = tex.shape[:2]
vuv = np.zeros((len(Vn), 2), np.float32); vuv[_tri.reshape(-1)] = S.buv.cpu().numpy()   # one uv per vertex (any corner)
texb = cv2.GaussianBlur(tex, (0, 0), 3)
for sx in (() if A.get('noears') else (1, -1)):
    e = ear_all & (_V0[:, 0] * sx > 0); zone_e = geoclean.grow(e, _A, 4) & (np.abs(_N).sum(1) > 0); inner_e = geoclean.grow(e, _A, 1); border = geoclean.grow(zone_e, _A, 2) & ~zone_e & (np.abs(_N).sum(1) > 0)
    srcv = border & (Vn[:, 2] > Vn[e][:, 2].max() - 0.004) & (Vn[:, 1] > Vn[e][:, 1].min()) & (Vn[:, 1] < Vn[e][:, 1].max()) & ~ear_all   # cheek skin just in front of the ear
    sc_ = texb[((1 - vuv[srcv, 1]) * H2).astype(int).clip(0, H2 - 1), (vuv[srcv, 0] * W2).astype(int).clip(0, W2 - 1)]; lum_ = sc_.sum(1); keep_ = lum_ > np.percentile(lum_, 30); base = np.median(sc_[keep_], 0) * np.array([0.90, 0.93, 0.97], np.float32)   # the drawn ear is a touch deeper and warmer than the cheek
    lap = (_A @ Vn) / np.maximum(deg, 1)[:, None] - Vn; el_ = np.sqrt(((_A @ (Vn ** 2).sum(1)) / np.maximum(deg, 1)) - 2 * ((_A @ Vn) / np.maximum(deg, 1)[:, None] * Vn).sum(1) + (Vn ** 2).sum(1)).clip(1e-5)   # rms edge length
    cav = (lap * nn).sum(1) / el_
    for _ in range(2): cav = 0.5 * cav + 0.5 * (_A @ cav) / np.maximum(deg, 1)
    ax = np.abs(Vn[:, 0]); dep = (ax[e].max() - ax) / (ax[e].max() - ax[e].min() + 1e-6); facing = np.clip(nn[:, 0] * sx, 0, 1)
    shade = 1 - 0.42 * sstep(0.35, 0.95, dep) * sstep(0.2, 0.7, facing) * e - 0.30 * sstep(0.05, 0.9, cav) * e
    for _ in range(2): shade = np.where(e, 0.5 * shade + 0.5 * (_A @ shade) / np.maximum(deg, 1), shade)
    colv = base[None] * np.stack([shade ** 1.5, shade ** 1.25, shade ** 0.85], 1)   # BGR: hollows go darker and warmer
    wv_e = np.where(inner_e, 1.0, 0.0)
    for _ in range(3): wv_e = np.where(inner_e, 1.0, (_A @ wv_e) / np.maximum(deg, 1))
    lumv = texb[((1 - vuv[:, 1]) * H2).astype(int).clip(0, H2 - 1), (vuv[:, 0] * W2).astype(int).clip(0, W2 - 1)].sum(1) / 3
    wv_e = wv_e * zone_e * np.where(e, 1.0, sstep(0.25, 0.40, lumv))   # scalp texels that export_fit made dark under the hair stay dark
    sel = torch.nonzero(skin_t & T(zone_e[_tri].any(1), torch.bool))[:, 0]
    cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
    r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); att = torch.cat([T(colv), T(wv_e)[:, None]], 1)[tri[sel]].reshape(-1, 4).contiguous(); a_, _ = dr.interpolate(att[None], r2, ti)
    a_ = np.flipud(a_[0].cpu().numpy()); cov_ = np.flipud((r2[0, ..., 3] > 0).cpu().numpy()); m = (a_[..., 3] * cov_)[..., None]; tex = tex * (1 - m) + a_[..., :3] * m
    print('VIEWPAINT ear', 'L' if sx > 0 else 'R', 'zone verts', int(zone_e.sum()), 'cheek source verts', int(srcv.sum()), 'base colour', (base * 255).round(0), flush=True)
# r18 creases pass (darken the skin by vertex ring around nostril openings and the lip parting): REJECTED and removed. The rim triangles share texels with visible
# skin in the unfolded-pose UV, so dark blocks landed beside the mouth and on the nostril wings (nose region lpips .10 -> .19). Needs a per-pixel mask in view space instead.
# ear uv islands: pad 6 texels outwards so bilinear / mip sampling at the island border never reads the neighbouring texture (dotted seam line down the front of the ear)
from scipy import ndimage as _ndi
et_ = torch.nonzero(skin_t & T(ear_all[_tri].all(1), torch.bool))[:, 0]; cuv = S.buv.reshape(nT, 3, 2)[et_].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(et_) * 3, device=DEV).reshape(-1, 3).int()
r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); cm = np.flipud((r2[0, ..., 3] > 0).cpu().numpy()); dist_, idx_ = _ndi.distance_transform_edt(~cm, return_indices=True); pad = (~cm) & (dist_ < 7); tex[pad] = tex[idx_[0][pad], idx_[1][pad]]
cv2.imwrite(pt, (tex * 255).clip(0, 255).astype(np.uint8))
