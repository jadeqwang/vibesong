# viewpaint.py TAG [views=head_profile_l,head_profile_r] [lo=0.55 hi=0.85] : r17 authored side paint. Skin texels that FACE a given turnaround view (n.v between lo and hi
# -> weight 0..1) are repainted by single-view projection of that drawing (albedo = reference / SH shade). Where the drawing shows hair over those texels
# (temple, behind the ear) they get clean skin filled in from their painted neighbours. Edits build/TAG_tex_final.png in place (run after eyepaint.py).
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; A = dict(a.split('=') for a in sys.argv[2:] if '=' in a); VIEWS_ = A.get('views', 'head_front,head_profile_l,head_profile_r').split(','); LO = float(A.get('lo', 0.35)); HI = float(A.get('hi', 0.90)); LO2 = float(A.get('lo2', 0.88)); HI2 = float(A.get('hi2', 0.96))   # lo2/hi2: band for 3/4 views (only texels that face them squarely)
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']
Vb = T(st['Vb']); tri = S.btri.long(); nT = len(tri); skin_t = S.tri_inner < 0.5; nrm = vnormals(Vb, S.ntri); sh = T(st['sh'])
pt = f'{W15}/build/{TAG}_tex_final.png'; tex = cv2.imread(pt).astype(np.float32) / 255.0; H, W = tex.shape[:2]; RZ = 2048
def sstep(a, b_, x): tt = np.clip((x - a) / (b_ - a), 0, 1); return tt * tt * (3 - 2 * tt)
lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4); srgb = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, None) ** (1 / 2.4) - 0.055)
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
    Pn = P.cpu().numpy(); side_x = float(B[2][0]); earz = sstep(0.060, 0.068, Pn[:, 0] * np.sign(side_x)) * sstep(0.040, 0.030, Pn[:, 2]) * (Pn[:, 1] > 1.39) * (Pn[:, 1] < 1.52)   # the ear on this side: every texel the profile sees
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
    print('VIEWPAINT', v, 'painted texels', int(kn.sum()), 'filled under hair', int((uh * den).sum()), flush=True)
cv2.imwrite(pt, (tex * 255).clip(0, 255).astype(np.uint8))
