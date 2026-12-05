# viewpaint.py TAG [views=head_profile_l,head_profile_r] [lo=0.55 hi=0.85] : r17 authored side paint. Skin texels that FACE a given turnaround view (n.v between lo and hi
# -> weight 0..1) are repainted by single-view projection of that drawing (albedo = reference / SH shade). Where the drawing shows hair over those texels
# (temple, behind the ear) they get clean skin filled in from their painted neighbours. Edits build/TAG_tex_final.png in place (run after eyepaint.py).
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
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
    if v == 'head_front': wv = sstep(1.385, 1.360, Pn[:, 1]) * np.ones_like(nz)   # r18: the front drawing paints only the NECK (below the jaw); where it shows collar or hair the neck gets clean skin filled in
    ec_ = st['ec']; el_ = np.minimum(*[np.sqrt(((Pn[:, 0] - ec_[k_][0]) / 0.037) ** 2 + ((Pn[:, 1] - ec_[k_][1] - 0.005) / 0.027) ** 2) for k_ in (0, 1)])
    wv = wv * sstep(0.95, 1.30, el_); visn = vis.cpu().numpy()   # the eye-and-brow patch authored from the front drawing (eyepaint.py) stays whole: no seam through the brow
    valid = visn & (okr > 0.9) & (hm < 0.2) & (em < 0.2) & (dm < 0.2) & (wv > 0)
    under_hair = visn & ((hm > 0.5) | (dm > 0.5)) & (em < 0.2) & (wv > 0)          # the drawing has hair here: give the skin a clean fill
    if v == 'head_front': valid = valid & (nz > 0.25); under_hair = (~valid) & (wv > 0)   # neck: every texel the drawing does not show as plain skin (under the chin, behind the collar, grazing) gets the clean fill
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
zv = wz > 0; col = VC / np.maximum(VW, 1e-6)[:, None]; src = zv & (VW > 0.3) & (wz > 0.6)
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
for sx in (1, -1):
    e = ear_all & (_V0[:, 0] * sx > 0); zone_e = geoclean.grow(e, _A, 4) & (np.abs(_N).sum(1) > 0); inner_e = geoclean.grow(e, _A, 1); behind_ = (Vn[:, 2] < Vn[e][:, 2].mean()) & (Vn[:, 1] < Vn[e][:, 1].mean() + 0.005) & (np.abs(_N).sum(1) > 0); inner_e = inner_e | (geoclean.grow(e, _A, 6) & behind_); zone_e = zone_e | geoclean.grow(inner_e, _A, 3) & (np.abs(_N).sum(1) > 0); border = geoclean.grow(zone_e, _A, 2) & ~zone_e & (np.abs(_N).sum(1) > 0)   # r19: the skin behind / below the lobe (pale unpainted shards in the profiles) joins the authored field
    srcv = border & (Vn[:, 2] > Vn[e][:, 2].max() - 0.004) & (Vn[:, 1] > Vn[e][:, 1].min()) & (Vn[:, 1] < Vn[e][:, 1].max()) & ~ear_all   # cheek skin just in front of the ear
    sc_ = texb[((1 - vuv[srcv, 1]) * H2).astype(int).clip(0, H2 - 1), (vuv[srcv, 0] * W2).astype(int).clip(0, W2 - 1)]; lum_ = sc_.sum(1); keep_ = lum_ > np.percentile(lum_, 30); base = np.median(sc_[keep_], 0) * np.array([0.90, 0.93, 0.97], np.float32)   # the drawn ear is a touch deeper and warmer than the cheek
    lap = (_A @ Vn) / np.maximum(deg, 1)[:, None] - Vn; el_ = np.sqrt(((_A @ (Vn ** 2).sum(1)) / np.maximum(deg, 1)) - 2 * ((_A @ Vn) / np.maximum(deg, 1)[:, None] * Vn).sum(1) + (Vn ** 2).sum(1)).clip(1e-5)   # rms edge length
    cav = (lap * nn).sum(1) / el_
    for _ in range(2): cav = 0.5 * cav + 0.5 * (_A @ cav) / np.maximum(deg, 1)
    ax = np.abs(Vn[:, 0]); dep = (ax[e].max() - ax) / (ax[e].max() - ax[e].min() + 1e-6); facing = np.clip(nn[:, 0] * sx, 0, 1)
    shade = 1 - float(os.environ.get('EAO_DEP', 0.34)) * sstep(0.12, 0.80, dep) * sstep(0.2, 0.7, facing) * e   # r19: only a soft depth gradient stays per vertex (the inside of the ear deepens towards the head, as drawn in the front / 3-4 views);
    for _ in range(2): shade = np.where(e, 0.5 * shade + 0.5 * (_A @ shade) / np.maximum(deg, 1), shade)
    # the r18 concavity shade is replaced by the per-texel sky-visibility bake below (EARAO=0 brings the r18 shade back)
    if 0: pass   # r19: the per-vertex depth / concavity shade is replaced by the per-texel sky-visibility bake below (EARAO=0 brings the r18 shade back)
    if os.environ.get('EARAO', '1') == '0':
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
    a_ = np.flipud(a_[0].cpu().numpy()); cov_ = np.flipud((r2[0, ..., 3] > 0).cpu().numpy()); m = (a_[..., 3] * cov_)[..., None]
    if os.environ.get('EARAO', '1') != '0':
        # r19 ear relief paint, per texel: sky visibility of every ear texel (and of the skin around / behind the ear) against the sculpted ear + head, from orthographic depth maps
        # in EAO_N directions over the sphere (cosine-weighted about the texel normal). The paint shader has no shadows (texture x soft SH light), so the hollows (concha, fossa,
        # scapha, behind the tragus, the crease behind the ear) are painted in: darker AND warmer with depth, as measured on the drawings (lit skin -> deepest hollow is
        # x(.62, .45, .32) in R, G, B = s, s^1.55, s^2.05), and exposed convex skin (helix rim, antihelix crest, lobe) gets a soft warm lift.
        covt = r2[0, ..., 3] > 0; Pt, _ = dr.interpolate(Vb[tri[sel]].reshape(-1, 3).contiguous()[None], r2, ti); Nt, _ = dr.interpolate(nrm[tri[sel]].reshape(-1, 3).contiguous()[None], r2, ti); Pt = Pt[0][covt]; Nt = F.normalize(Nt[0][covt], dim=-1)
        ce_ = Vb[T(e, torch.bool)].mean(0); occ_t = tri[skin_t & ((Vb[tri].mean(1) - ce_).norm(dim=1) < 0.10)].int(); occ_fn = torch.cross(Vb[occ_t[:, 1].long()] - Vb[occ_t[:, 0].long()], Vb[occ_t[:, 2].long()] - Vb[occ_t[:, 0].long()], dim=1); ND = int(os.environ.get('EAO_N', 240)); RA = 1024; half = 0.075
        k_ = torch.arange(ND, device=DEV) + 0.5; zz = 1 - 2 * k_ / ND; ph = k_ * 2.399963; dirs = torch.stack([torch.sqrt(1 - zz * zz) * torch.cos(ph), torch.sqrt(1 - zz * zz) * torch.sin(ph), zz], 1)
        num = torch.zeros(len(Pt), device=DEV); den_ = torch.zeros(len(Pt), device=DEV)
        for d_ in dirs:
            cs_ = (Nt @ d_).clamp(min=0)
            if float(cs_.max()) <= 0: continue
            r_ = F.normalize(torch.cross(d_, T([0.0, 1.0, 0.0]) if abs(float(d_[1])) < 0.9 else T([1.0, 0.0, 0.0]), dim=0), dim=0); u_ = torch.cross(d_, r_, dim=0); Bd = torch.stack([r_, u_, d_])
            qa = (Vb - ce_) @ Bd.T; cl_ = torch.cat([qa[:, :2] / half, -qa[:, 2:3] / 0.25, torch.ones_like(qa[:, :1])], 1); oc_ = occ_t[(occ_fn @ d_) > 0]; ra, _ = dr.rasterize(ctx(), cl_[None], oc_, (RA, RA)); zm, _ = dr.interpolate(qa[:, 2:3].contiguous()[None], ra, oc_)   # only faces turned to the light occlude (Godot culls back faces: inside-out folds are never seen)
            zm = torch.where(ra[0, ..., 3] > 0, zm[0, ..., 0], torch.full_like(zm[0, ..., 0], -9.0)); qt = (Pt - ce_) @ Bd.T; ix_ = ((qt[:, 0] / half * 0.5 + 0.5) * RA).long().clamp(0, RA - 1); iy_ = ((qt[:, 1] / half * 0.5 + 0.5) * RA).long().clamp(0, RA - 1)
            zloc = torch.stack([zm[(iy_ + dy_).clamp(0, RA - 1), (ix_ + dx_).clamp(0, RA - 1)] for dy_ in (-1, 0, 1) for dx_ in (-1, 0, 1)]).min(0).values   # 3x3 min: no self-shadow acne on slopes
            vis_ = (qt[:, 2] >= zloc - 0.0006).float(); num += vis_ * cs_; den_ += cs_
        ao = np.zeros((H, W), np.float32); ao[covt.cpu().numpy()] = (num / den_.clamp(min=1e-6)).cpu().numpy(); ao = np.flipud(ao); cf_ = cov_.astype(np.float32)
        gb = lambda x_, sg: cv2.GaussianBlur(x_ * cf_, (0, 0), sg) / np.maximum(cv2.GaussianBlur(cf_, (0, 0), sg), 1e-4)
        ao_s = gb(ao, float(os.environ.get('EAO_BLUR', 2.6))); ao_w = gb(ao, 9.0); A0 = float(os.environ.get('EAO_REF', 0.93)); x_ = np.clip(ao_s / A0, 0, 1)
        s_ = 1 - float(os.environ.get('EAO_K', 0.58)) * (1 - x_) ** float(os.environ.get('EAO_P', 0.9))
        lift = 1 + float(os.environ.get('EAO_LIFT', 0.05)) * sstep(0.02, 0.18, ao_s - ao_w)       # convex, open skin against its hollow surroundings: the soft warm rim light of the drawing
        sh3 = np.stack([s_ ** 1.80 * lift ** 0.6, s_ ** 1.50 * lift ** 0.9, s_ * lift], -1)   # BGR
        a_[..., :3] = a_[..., :3] * sh3; aw_ = np.clip(a_[..., 3:4], 0, 1) * cov_[..., None]
        tex = tex * (1 - m) + a_[..., :3] * m; mo = aw_ * (1 - m) * 0                              # (outside the painted weight the existing texture is kept as is)
        print('VIEWPAINT ear AO', 'L' if sx > 0 else 'R', 'texels', int(cov_.sum()), 'ao p5 %.2f p50 %.2f p95 %.2f' % tuple(np.percentile(ao_s[cov_], [5, 50, 95])), flush=True)
        cv2.imwrite(f'{W15}/log/earao_{TAG}_{"L" if sx > 0 else "R"}.png', (np.clip(ao_s, 0, 1) * 255).astype(np.uint8)[H - 300:H - 20, 700:1340])
    else: tex = tex * (1 - m) + a_[..., :3] * m
    print('VIEWPAINT ear', 'L' if sx > 0 else 'R', 'zone verts', int(zone_e.sum()), 'cheek source verts', int(srcv.sum()), 'base colour', (base * 255).round(0), flush=True)
# r18 creases pass (darken the skin by vertex ring around nostril openings and the lip parting): REJECTED and removed. The rim triangles share texels with visible
# skin in the unfolded-pose UV, so dark blocks landed beside the mouth and on the nostril wings (nose region lpips .10 -> .19). Needs a per-pixel mask in view space instead.
# ear uv islands: pad 6 texels outwards so bilinear / mip sampling at the island border never reads the neighbouring texture (dotted seam line down the front of the ear)
from scipy import ndimage as _ndi
et_ = torch.nonzero(skin_t & T(ear_all[_tri].all(1), torch.bool))[:, 0]; cuv = S.buv.reshape(nT, 3, 2)[et_].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(et_) * 3, device=DEV).reshape(-1, 3).int()
r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); cm = np.flipud((r2[0, ..., 3] > 0).cpu().numpy()); dist_, idx_ = _ndi.distance_transform_edt(~cm, return_indices=True); pad = (~cm) & (dist_ < 7); tex[pad] = tex[idx_[0][pad], idx_[1][pad]]
cv2.imwrite(pt, (tex * 255).clip(0, 255).astype(np.uint8))
