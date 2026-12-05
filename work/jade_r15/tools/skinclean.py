# skinclean.py TAG [again] [do=hair,neck,lines] [k=v ..] : r20 skin agent. Last texture step (after tonefix / nosepaint, before apply_fit): edits build/TAG_tex_final.png in place
# (backup build/TAG_tex_final_preclean.png; `again` restarts from it). The skin texture must carry NO hair and NO hair shadow: the hair mesh carries hair.
#   do=hair  : a BAND next to the hair (within band=150 texels of scalp-black or of skin no camera sees past the hair mesh): texels DARKER (thr=3 L) than the clean-skin
#              field carried in from the open face (hair shadow, baked strands, the crack line in front of the ear) are replaced by that field. Features (brows / eyes /
#              nostrils / lips of the front drawing, the T zone) are protected; eyepaint's eye-and-brow ellipse is left alone unless eyepatch=1. Texels the hair mesh leaves
#              EXPOSED from some camera (yaw +-120, pitch -10..20; hair cards taken as opaque) are forced to skin even when the fit made them scalp-black; scalp that no
#              camera sees stays black (gaps in the hair read as hair). hairao=K (default 0) adds a smooth contact shade next to the covered skin.
#   do=neck  : neck / jaw underside = low-pass of the existing neck paint (kills the vertical streaks) blended (neckmodel=0.3, front texels only: neckaz0/1, neckside) with an
#              authored field: skin tone x soft under-chin shadow from a sky-visibility bake. neckmodel=0 = streak removal only (profiles untouched), 1 = full authored shadow
#              (front/3-4 fine, profiles lose .01 lpips: the profile drawings draw the neck lit).
#   do=lines : chin / below the mouth corners: pale ridges and ticks (patch borders between the front paint and the neck field) removed by a low-pass (linesig=9 texels).
#   every option can also be given as env SKC_<NAME> (e.g. SKC_DO=neck,lines); build20_skin.sh passes $SKINCLEAN as arguments; NOSKINCLEAN=1 skips the step.
#   hairnpz=auto (newest build/*_base.npz younger than $HAIRBLEND) | path of any built tag's base npz with the current hair: source of the JadeHair mesh for the exposure test
# Previews (fit shading, no hair): log/skinclean_TAG/{pre,post}_VIEW.png, masks.jpg
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools'); os.environ.setdefault('NOSEUV', '1')
from fitlib import *
import nvdiffrast.torch as dr, geoclean
from r15lib import load as _load
TAG = sys.argv[1]; A = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fa = lambda k, d: float(A.get(k, os.environ.get('SKC_' + k.upper(), d)))
DO = A.get('do', os.environ.get('SKC_DO', 'hair,neck,lines')).split(',')
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']
Vb = T(st['Vb']); tri = S.btri.long(); nT = len(tri); skin_t = S.tri_inner < 0.5; nrm = vnormals(Vb, S.ntri); sh = T(st['sh']); nV = len(Vb)
pt = f'{W15}/build/{TAG}_tex_final.png'; p0 = f'{W15}/build/{TAG}_tex_final_preclean.png'
if 'again' in sys.argv and os.path.exists(p0): tex0 = cv2.imread(p0)
else: tex0 = cv2.imread(pt); cv2.imwrite(p0, tex0)
H, W = tex0.shape[:2]; tex0 = tex0.astype(np.float32) / 255.0
etex = T(cv2.imread(f'{W15}/build/{TAG}_etex_final.png')[::-1, :, ::-1].copy() / 255.0)
def sstep(a, b_, x): tt = np.clip((x - a) / (b_ - a), 0, 1); return tt * tt * (3 - 2 * tt)
lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4); srgb = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, None) ** (1 / 2.4) - 0.055)
lab = lambda im: cv2.cvtColor(im.astype(np.float32), cv2.COLOR_BGR2LAB)
_V0, _tri, _A, _N, _sk = geoclean.topo(); deg = np.maximum(np.asarray(_A.sum(1)).ravel(), 1); Vn = Vb.cpu().numpy(); nn = nrm.cpu().numpy()
# ---- UV raster of the spherical island (face + neck skin, no ears / nose-base island / lip-line swatch), outermost surface owns the texel (hidden tongue etc. lose)
nzm = np.zeros(nT, bool); nzm[nose_zone_tris(b)] = True; llm = np.zeros(nT, bool); llm[lip_line_tris(b)] = True
sph = S.cls['face'] & ~S.cls['ear'] & ~nzm & ~llm & (skin_t.cpu().numpy())
sel = torch.nonzero(T(sph, torch.bool))[:, 0]; cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2)
rad = (Vb - T([0.0, YC, AXZ])).norm(dim=1)[tri[sel]].reshape(-1, 1); cl = torch.cat([cuv * 2 - 1, (0.9 - rad * 4.0).clamp(-0.95, 0.95), torch.ones_like(cuv[:, :1])], 1)
ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int(); r_uv, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); covt = (r_uv[0, ..., 3] > 0)
def interp(f):
    a_, _ = dr.interpolate(T(f)[tri[sel]].reshape(-1, f.shape[-1]).contiguous()[None], r_uv, ti); return a_[0]
Pt_ = interp(Vn); Nt_ = F.normalize(interp(nn), dim=-1)
fl = lambda x: np.flipud(x.cpu().numpy() if torch.is_tensor(x) else x).copy()   # raster rows (v up) -> image rows
cov = fl(covt); Pi = fl(Pt_); Ni = fl(Nt_); cf = cov.astype(np.float32)
def nblur(x, w, sg):
    d = cv2.GaussianBlur(w, (0, 0), sg); n = cv2.GaussianBlur(x * (w[..., None] if x.ndim == 3 else w), (0, 0), sg); return n / np.maximum(d[..., None] if x.ndim == 3 else d, 1e-6), d
def fillfrom(x, w, sgs=(6, 14, 30, 70, 160)):
    out = np.zeros_like(x); den = np.zeros(x.shape[:2], bool)
    for sg in sgs:
        f_, d_ = nblur(x, w, sg); use = (~den) & (d_ > 0.08); out[use] = f_[use]; den |= use
    f_, d_ = nblur(x, w, 400); out[~den] = f_[~den]; return out
def cam_of(v):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]
    return dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt), B, tgt
def preview(texnp, pre):
    o = f'{W15}/log/skinclean_{TAG}'; os.makedirs(o, exist_ok=True); tx = T(texnp[::-1, :, ::-1].copy()); ims = []
    for v in ('head_q34_l', 'head_front', 'head_q34_r', 'head_profile_l', 'head_profile_r'):
        cam, B, tgt = cam_of(v); Ve = S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + v]))
        with torch.no_grad(): col, m_all, _, _ = S.render(Vb, Ve, cam, tx, etex, sh, 1024)
        im = col.cpu().numpy()[..., ::-1] + (1 - m_all.cpu().numpy()[..., None]) * (209 / 255.0); cv2.imwrite(f'{o}/{pre}_{v}.png', (im * 255).clip(0, 255).astype(np.uint8)); ims.append(im)
    return ims
def front_px():
    cam, B, tgt = cam_of('head_front'); P = T(Pi[cov]); _, pix, _ = project(P, cam, 1024); nz = (T(Ni[cov]) @ B.T)[:, 2].cpu().numpy(); pix = pix.cpu().numpy()
    return pix, nz
tex = tex0.copy(); pre_ims = preview(tex0, 'pre'); dbg = []
# ---- feature protection from the front drawing: brows / eyes / nostril zones, lips, the T zone between them
t = target('head_front'); pixf, nzf = front_px(); pxi = pixf.round().astype(int).clip(0, 1023)
zone_img = np.zeros((1024, 1024), np.uint8)
for idx_, dil_ in ((BROW[:10], int(fa('browpx', 7))), (BROW[10:], int(fa('browpx', 7))), (EYE_L, int(fa('eyepx', 40))), (EYE_R, int(fa('eyepx', 40)))):
    z_ = np.zeros((1024, 1024), np.uint8); cv2.fillConvexPoly(z_, cv2.convexHull(t['lm'][idx_, :2].astype(np.int32)), 1); zone_img |= cv2.dilate(z_, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dil_, dil_)))
cv2.circle(zone_img, (int(t['lm'][2, 0]), int(t['lm'][2, 1])), 44, 1, -1); lips_img = cv2.dilate(t['masks']['lips'].astype(np.uint8), np.ones((25, 25), np.uint8))
tz = np.zeros((1024, 1024), np.uint8)
if t['lm'] is not None:
    ys, xs = np.nonzero(t['masks']['lips']); pts = np.concatenate([t['lm'][EYE_L, :2], t['lm'][EYE_R, :2], t['lm'][2:3, :2], np.stack([xs, ys], 1)[::7], np.array([[xs.mean(), ys.max() + 45]])]).astype(np.int32)
    cv2.fillConvexPoly(tz, cv2.convexHull(pts), 1); tz = cv2.dilate(tz, np.ones((21, 21), np.uint8))
prot_px = (zone_img | lips_img | tz) > 0
prot = np.zeros((H, W), np.float32); prot[cov] = prot_px[pxi[:, 1], pxi[:, 0]] & (nzf > 0.05)
prot = cv2.GaussianBlur(cv2.dilate(prot, np.ones((5, 5), np.uint8)), (0, 0), 2)
ec_ = st['ec']; el_ = np.minimum(*[np.sqrt(((Pi[..., 0] - ec_[k_][0]) / 0.037) ** 2 + ((Pi[..., 1] - ec_[k_][1] - 0.005) / 0.027) ** 2) for k_ in (0, 1)]); el_ = np.where(Pi[..., 2] > 0.02, el_, 9.0)
eyew = np.ones((H, W), np.float32) if fa('eyepatch', 0) > 0 else sstep(0.95, 1.30, el_)   # eyepaint's authored eye-and-brow patch belongs to the eyes agent
# ---- which texels can a camera see past the hair mesh
def exposure():
    hp = A.get('hairnpz', os.environ.get('SKC_HAIRNPZ', 'auto'))
    if hp == 'auto':   # newest built base npz that is younger than the hair snapshot in use (HAIRBLEND); the hair mesh is the same for every tag built on that snapshot
        import glob; c_ = sorted(glob.glob(f'{W15}/build/*_base.npz'), key=os.path.getmtime, reverse=True); hb = os.environ.get('HAIRBLEND'); c2 = [x for x in c_ if hb and os.path.exists(hb) and os.path.getmtime(x) > os.path.getmtime(hb) and 'r13d' not in x]; hp = (c2 or [x for x in c_ if 'r13d' not in x])[0]
    print('SKINCLEAN', TAG, 'hair mesh from', os.path.basename(hp), flush=True); Dh = _load(hp)['JadeHair']; Vh = T(Dh['V']); th = T(Dh['tri'], torch.int32)
    P = T(Pi[cov]); N = T(Ni[cov]); c0 = T([0.0, 1.47, 0.02]); half = 0.20; RA = 2048; cnt = torch.zeros(len(P), device=DEV)
    bt = tri[skin_t].int(); fnb = torch.cross(Vb[bt[:, 1].long()] - Vb[bt[:, 0].long()], Vb[bt[:, 2].long()] - Vb[bt[:, 0].long()], dim=1)
    for yaw in range(-120, 121, 10):
        for pitch in (-10, 0, 10, 20):
            ya, pi_ = np.radians(yaw), np.radians(pitch); d_ = T([np.sin(ya) * np.cos(pi_), np.sin(pi_), np.cos(ya) * np.cos(pi_)])   # towards the camera
            r_ = F.normalize(torch.cross(T([0.0, 1.0, 0.0]), d_, dim=0), dim=0); u_ = torch.cross(d_, r_, dim=0); Bd = torch.stack([r_, u_, d_])
            def zmap(V_, t_):
                q = (V_ - c0) @ Bd.T; c_ = torch.cat([q[:, :2] / half, -q[:, 2:3] / 0.5, torch.ones_like(q[:, :1])], 1); ra, _ = dr.rasterize(ctx(), c_[None], t_, (RA, RA)); z, _ = dr.interpolate(q[:, 2:3].contiguous()[None], ra, t_)
                return torch.where(ra[0, ..., 3] > 0, z[0, ..., 0], torch.full_like(z[0, ..., 0], -9.0))
            zh = zmap(Vh, th); zb = zmap(Vb, bt[(fnb @ d_) > 0]); qt = (P - c0) @ Bd.T
            ix = ((qt[:, 0] / half * 0.5 + 0.5) * RA).long().clamp(0, RA - 1); iy = ((qt[:, 1] / half * 0.5 + 0.5) * RA).long().clamp(0, RA - 1)
            cnt += ((N @ d_ > 0.2) & (qt[:, 2] >= zb[iy, ix] - 0.0012) & (qt[:, 2] > zh[iy, ix] + 0.0002)).float()
    e = np.zeros((H, W), np.float32); e[cov] = (cnt > 0).float().cpu().numpy(); return e
if 'hair' in DO:
    THR = fa('thr', 3.0); SIG = fa('sig', 28)
    expo = exposure(); expo_d = cv2.GaussianBlur(cv2.dilate(expo, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(fa('grow', 21)),) * 2)), (0, 0), 4) * cf
    L = lab(tex); dark = (L[..., 0] < fa('darkl', 52)).astype(np.float32)
    # the zone: face above the jaw line (the neck / underside has its own pass), not protected features, not the eye patch
    zone = cf * (1 - np.clip(prot, 0, 1)) * eyew * sstep(1.372, 1.385, Pi[..., 1]) * (1 - sstep(-0.35, -0.6, Ni[..., 1]))
    nlab, labs, stats, _ = cv2.connectedComponentsWithStats((dark > 0.5).astype(np.uint8), connectivity=8); big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA])); dark = (labs == big).astype(np.float32)   # only the scalp itself (brows, lash lines, nostrils, the lip parting are dark too: not hair)
    scalp = cv2.GaussianBlur(cv2.dilate(dark, np.ones((5, 5), np.uint8)), (0, 0), 2)
    # r20 (second design; a global "differs from the smooth field" test flattened eye sockets and cheeks: front lpips .046 -> .059): only a BAND next to the hair is
    # touched (within `band` texels of scalp-black or of texels no camera sees past the hair), and only texels DARKER than the clean-skin field carried in from the
    # open face (hair shadow and strands only ever darken). The field comes from texels outside the band, so the shadow itself never feeds it.
    hairish = np.maximum(np.clip(scalp, 0, 1), cf * (1 - np.clip(expo_d, 0, 1)) * (Pi[..., 1] > 1.43)) > 0.5
    dist = cv2.distanceTransform((~hairish).astype(np.uint8), cv2.DIST_L2, 5); BAND = fa('band', 150); bandw = sstep(BAND, BAND * 0.7, dist) * cf
    okc = cf * (1 - np.clip(scalp * 3, 0, 1)) * (1 - np.clip(prot * 2, 0, 1)) * (el_ > 1.3) > 0.9
    trust = (okc & (dist > BAND) & (Pi[..., 1] > 1.40) & (Pi[..., 2] > 0.0)).astype(np.float32)
    ref = fillfrom(L, trust, (SIG * 2, SIG * 5, SIG * 12)); drop = ref[..., 0] - L[..., 0]; dE = np.clip(drop, 0, None)
    dirty = sstep(THR * 0.6, THR * 1.4, drop) * bandw
    force = np.clip(expo_d, 0, 1) * np.clip(scalp, 0, 1)                         # scalp-black texels a camera can see past the hair
    dirty = cv2.dilate(dirty, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))); keep_scalp = np.clip(scalp, 0, 1) * (1 - np.clip(expo_d, 0, 1))
    m = np.clip(np.maximum(dirty * (1 - keep_scalp), force), 0, 1) * zone; m = cv2.GaussianBlur(m, (0, 0), 2.5)
    # the replacement colour is carried in from the nearest clean texels (band included), so the side of the head keeps its own tone (the open-face field is a touch
    # lighter than the profile-painted side: it left a pale polygon in front of the ear); the open-face field is only the detector
    loc = ((cf * (1 - np.clip(scalp * 3, 0, 1)) * (1 - np.clip(prot * 2, 0, 1)) > 0.9) & (cv2.dilate(dirty, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) < 0.05) & (el_ > 1.3)).astype(np.float32)
    fill_bgr = fillfrom(tex, loc if fa('localfill', 1) > 0 else trust, (10, 24, 60, 150))
    tex = tex * (1 - m[..., None]) + fill_bgr * m[..., None]
    if fa('hairao', 0.0) > 0:   # optional soft contact shade next to the hair-covered skin (smooth, from the hair MESH coverage, no strands): what real-time characters bake under a hairline
        covd = cf * (1 - np.clip(expo_d, 0, 1)) > 0.5; dh = cv2.distanceTransform((~covd).astype(np.uint8), cv2.DIST_L2, 5); aoh = sstep(fa('aor', 40), 0, dh) ** 1.5 * zone * (1 - keep_scalp)
        tex = srgb(lin(tex) * np.exp(-fa('hairao', 0.0) * aoh[..., None] * np.array([1.5, 1.25, 1.0]))).astype(np.float32)
    print('SKINCLEAN', TAG, 'hair: exposed texels %.3f, dirty share of the zone %.3f, forced scalp texels %d, mean mask %.3f' % (expo[cov].mean(), (dirty * zone)[cov].sum() / max(zone[cov].sum(), 1), int((force * zone > 0.5).sum()), m[cov].mean()), flush=True)
    dbg += [x_[..., None].repeat(3, -1) for x_ in (expo, prot.clip(0, 1), zone, trust, m, np.clip(dE / 20, 0, 1))]
# ---- neck / jaw underside: authored field = clean skin x soft shadow from two sky-visibility bakes, amounts regressed on what the drawings show
def skyvis(P, N, key, nd=256, half=0.26, RA=1024, kpow=2):
    """per point: ao = cosine-weighted visibility about its normal; lv = share of the light dome about `key` (cos^2 lobe) that reaches it, whatever its normal"""
    c0 = T([0.0, 1.38, 0.02]); bt = tri[skin_t].int(); fnb = torch.cross(Vb[bt[:, 1].long()] - Vb[bt[:, 0].long()], Vb[bt[:, 2].long()] - Vb[bt[:, 0].long()], dim=1); key = F.normalize(T(key), dim=0)
    k_ = torch.arange(nd, device=DEV) + 0.5; zz = 1 - 2 * k_ / nd; ph = k_ * 2.399963; dirs = torch.stack([torch.sqrt(1 - zz * zz) * torch.cos(ph), torch.sqrt(1 - zz * zz) * torch.sin(ph), zz], 1)
    n1 = torch.zeros(len(P), device=DEV); d1 = torch.zeros(len(P), device=DEV); n2 = torch.zeros(len(P), device=DEV); d2 = 0.0
    for d_ in dirs:
        cs_ = (N @ d_).clamp(min=0); wk = float((d_ @ key).clamp(min=0) ** kpow)
        r_ = F.normalize(torch.cross(d_, T([0.0, 1.0, 0.0]) if abs(float(d_[1])) < 0.9 else T([1.0, 0.0, 0.0]), dim=0), dim=0); u_ = torch.cross(d_, r_, dim=0); Bd = torch.stack([r_, u_, d_])
        qa = (Vb - c0) @ Bd.T; cl_ = torch.cat([qa[:, :2] / half, -qa[:, 2:3] / 1.2, torch.ones_like(qa[:, :1])], 1); oc_ = bt[(fnb @ d_) > 0]; ra, _ = dr.rasterize(ctx(), cl_[None], oc_, (RA, RA)); zm, _ = dr.interpolate(qa[:, 2:3].contiguous()[None], ra, oc_)
        zm = torch.where(ra[0, ..., 3] > 0, zm[0, ..., 0], torch.full_like(zm[0, ..., 0], -9.0)); qt = (P - c0) @ Bd.T; ix_ = ((qt[:, 0] / half * 0.5 + 0.5) * RA).long().clamp(0, RA - 1); iy_ = ((qt[:, 1] / half * 0.5 + 0.5) * RA).long().clamp(0, RA - 1)
        zloc = torch.stack([zm[(iy_ + dy_).clamp(0, RA - 1), (ix_ + dx_).clamp(0, RA - 1)] for dy_ in (-1, 0, 1) for dx_ in (-1, 0, 1)]).min(0).values
        vis_ = (qt[:, 2] >= zloc - 0.0015).float(); n1 += vis_ * cs_; d1 += cs_; n2 += vis_ * wk; d2 += wk
    return (n1 / d1.clamp(min=1e-6)).cpu().numpy(), (n2 / max(d2, 1e-6)).cpu().numpy()
if 'neck' in DO:
    from tonecheck import plain
    KEY = [float(x) for x in A.get('key', '0,0.75,0.66').split(':')[0].split(',')]; _tongue = geoclean.zone_tongue(_V0, _N, _A)
    wz = np.maximum(sstep(1.380, 1.372, Vn[:, 1]) * sstep(0.050, 0.036, Vn[:, 2]), sstep(-0.45, -0.75, nn[:, 1]) * (Vn[:, 1] < 1.40) * (Vn[:, 2] < 0.092)) * (Vn[:, 1] > 1.20) * ~_tongue   # = viewpaint's neck / underside zone
    for _ in range(int(fa('neckgrow', 2))): wz = np.maximum(wz, 0.5 * wz + 0.5 * (_A @ wz) / deg) * ~_tongue      # soften / widen the border by a ring
    KEY2 = [float(x) for x in A.get('key2', '0,0.30,0.95').split(',')]; KP2 = int(fa('kpow2', 6))
    # Calibration (r20, de-lit drawing / open lower-face skin, linear RGB, front and both 3/4 drawings agree): deepest under-chin skin x(.42,.33,.24), lower front of the
    # neck x(.68,.57,.47). Two smooth geometric terms carry it: A = occlusion of the top-front light dome (about constant over the neck: the head hangs over it) and
    # B = occlusion of a narrow frontal lobe (the chin over the top of the neck, the jaw underside). Albedo = base x exp(-(cA*gA + cB*gB)).
    nk = (wz > 0.8) & (Vn[:, 1] > 1.29) & (np.abs(Vn[:, 0]) < 0.06); opn = (wz < 0.02) & (Vn[:, 1] > 1.39) & (Vn[:, 1] < 1.44) & (Vn[:, 2] > 0.06) & (np.abs(Vn[:, 0]) < 0.05)
    _, lvA = skyvis(Vb, nrm, KEY); _, lvB = skyvis(Vb, nrm, KEY2, kpow=KP2); fAo = float(np.median(1 - lvA[opn])); fBo = float(np.median(1 - lvB[opn]))
    low = nk & (Vn[:, 1] < 1.33) & (Vn[:, 2] > 0.0) & (nn[:, 2] > 0.5); top = (wz > 0.5) & (np.abs(Vn[:, 0]) < 0.04) & (Vn[:, 1] > 1.355) & (Vn[:, 1] < 1.385) & (nn[:, 2] > 0.4)   # the top of the visible neck, where the drawings are darkest (not the down-facing jaw underside: that made a dark line under the chin)
    gA_low = float(np.median(1 - lvA[low])) - fAo; gB_low = max(float(np.median(1 - lvB[low])) - fBo, 0); gA_top = float(np.median(1 - lvA[top])) - fAo; gB_top = float(np.median(1 - lvB[top])) - fBo
    t_low = -np.log(np.array([float(x) for x in A.get('necklow', '.68,.57,.47').split(',')])); t_top = -np.log(np.array([float(x) for x in A.get('necktop', '.42,.33,.24').split(',')]))
    # one term is enough (the frontal lobe B came out with a zero amount in the two-term solve; kept as a printed diagnostic): albedo = base x exp(-c * gA^p), p and c from the two calibration points
    PW = float(np.clip(np.mean(np.log(t_top / t_low)) / np.log(max(gA_top, 1e-3) / max(gA_low, 1e-3)), 0.4, 1.5)); PW = fa('neckpow', PW); cA = t_top / max(gA_top, 1e-3) ** PW; coef = np.stack([cA, cA * 0 + PW], 1)
    tb = lab(tex); bm_ = np.zeros((H, W), bool); bm_[cov] = True; bm_ &= (Pi[..., 1] > 1.385) & (Pi[..., 1] < 1.43) & (Pi[..., 2] > 0.06) & (np.abs(Pi[..., 0]) < 0.05) & (prot < 0.05)
    base = lin(np.median(tex[bm_], 0)[::-1])   # RGB linear: the open skin of the chin / lower cheeks as it is in the texture now (so the field joins it without a step)
    print('SKINCLEAN', TAG, 'neck: base RGB', (srgb(base) * 255).round(0), 'open fA %.2f fB %.2f | lower neck gA %.2f gB %.2f | under-jaw gA %.2f gB %.2f | (c, p) per channel' % (fAo, fBo, gA_low, gB_low, gA_top, gB_top), coef.round(2).tolist(), flush=True)
    # per texel
    wzt = fl(interp(wz[:, None].astype(np.float32)))[..., 0] * cf; zm_ = wzt > 0.002; aot = np.zeros((H, W), np.float32); lvt = np.zeros((H, W), np.float32)
    Pz = T(Pi[zm_]); Nz = T(Ni[zm_]); _, l_ = skyvis(Pz, Nz, KEY); aot[zm_] = l_; _, l_ = skyvis(Pz, Nz, KEY2, kpow=KP2); lvt[zm_] = l_; zf = zm_.astype(np.float32); sgb = fa('neckblur', 3.0)
    g1 = np.clip(1 - nblur(aot, zf, sgb)[0] - fAo, 0, None); g2 = np.clip(1 - nblur(lvt, zf, sgb)[0] - fBo, 0, None)
    # the drawings disagree on the neck: front and 3/4 views draw it deep in shadow, the profiles draw its side lit. The shadow amount follows the azimuth about the
    # neck axis (full at the front, `neckside` of it at the sides) = what the r18 paint did by letting each drawing paint the texels facing it, but smooth
    zc = float(np.median(Vn[(wz > 0.8) & (Vn[:, 1] < 1.33)][:, 2])); az = np.degrees(np.arctan2(np.abs(Pi[..., 0]), Pi[..., 2] - zc)); frontness = sstep(fa('neckaz1', 55), fa('neckaz0', 20), az); kaz = fa('neckside', 0.10) + (1 - fa('neckside', 0.10)) * frontness
    model = srgb(base[None, None] * np.exp(-(np.clip(g1, 0, 1.0 * gA_top)[..., None] ** PW * cA)))[..., ::-1].astype(np.float32)   # BGR
    side = nblur(tex, zf, fa('sideblur', 14.0))[0]; fr_ = (fa('neckside', 0.10) + (1 - fa('neckside', 0.10)) * frontness)[..., None]; fr_ = fr_ * fa('neckmodel', 0.3); model = side * (1 - fr_) + model * fr_   # sides: what the profile drawings painted, low-passed (streak-free)
    NG = fa('neckgate', -1.0)
    model_r20 = model
    if NG >= 0:   # r21 skin: VIEW-GATED neck shadow. The albedo carries only the share NG of the authored shadow at every azimuth (= the lit neck of the profile drawings); the rest
        # is a shader term (paint_skin.gdshader neck_*): exp(-gate(camera yaw) * mask * neck_rgb), mask = build/TAG_neckmask.png -> alpha of the skin texture (tools/neckalpha21.py)
        import json as _json
        if fa('neckvert', 1) > 0:   # occlusion per VERTEX (smoothed over the mesh), interpolated: the per-texel bake leaves vertical streaks where the neck uv is stretched
            gv = 1 - lvA
            for _ in range(int(fa('necksm', 3))): gv = 0.5 * gv + 0.5 * (_A @ gv) / deg
            sg2 = fa('neckblur2', 24.0); g1 = np.clip(cv2.GaussianBlur(fl(interp(gv[:, None].astype(np.float32)))[..., 0] * zf, (0, 0), sg2) / np.maximum(cv2.GaussianBlur(zf, (0, 0), sg2), 1e-6) - fAo, 0, None)   # wide blur: the neck triangles are long fans, linear interpolation alone shows them
        gg = np.clip(g1, 0, 1.0 * gA_top) ** PW
        if fa('neckshc', 1) > 0:   # the SH light already darkens skin that faces down (chin underside): take that off the authored amount or the chin rim gets a dark line
            shn = st['sh'].astype(np.float64); n_ = Ni.astype(np.float64); bas = np.stack([np.ones_like(n_[..., 0]), n_[..., 1], n_[..., 2], n_[..., 0], n_[..., 0] * n_[..., 1], n_[..., 1] * n_[..., 2], 3 * n_[..., 2] ** 2 - 1, n_[..., 0] * n_[..., 2], n_[..., 0] ** 2 - n_[..., 1] ** 2], -1)
            lum = np.clip((bas @ shn).mean(-1), 1e-3, None); nr_ = np.array([1, 0, 1.0, 0, 0, 0, 2.0, 0, 0]); lref = float((nr_ @ shn).mean()); ext = np.clip(-np.log(lum / lref), 0, None) * fa('neckshc', 1) * zf
            ext = cv2.GaussianBlur(ext, (0, 0), sgb); tot = float(t_top.mean()) * gg / max(gA_top, 1e-3) ** PW; gg = gg * np.clip(tot - ext, 0, None) / np.maximum(tot, 1e-4)
        model = srgb(base[None, None] * np.exp(-NG * gg[..., None] * cA))[..., ::-1].astype(np.float32)
        if fa('neckprof', 1) > 0: model = side * (1 - kaz[..., None]) + model * kaz[..., None]   # sides of the neck keep what the profile drawings painted (low-passed)
        KEEP = fa('neckkeep', 0) > 0; model = model_r20 if KEEP else model   # neckkeep=1: the albedo stays the r20 compromise (authored share neckmodel at the front, profile paint at the sides); the shader adds the rest
        mk = np.clip(wzt, 0, 1) * fa('neckk', 1.0) * gg / max(gA_top, 1e-3) ** PW; mk = mk * (1 - fa('neckmodel', 0.3) * kaz) if KEEP else mk; cv2.imwrite(f'{W15}/build/{TAG}_neckmask.png', (255 * (1 - np.clip(mk, 0, 1))).round().astype(np.uint8))
        pl_ = f'{W15}/build/{TAG}_look.json'; look = _json.load(open(pl_)); amt = (fa('neckamt', 1.0) if KEEP else (1 - NG)) * t_top
        # the lower neck / body (class 'body', below the face island) samples one flat swatch: give it the shadow amount and the lit colour of the island's lower rim,
        # so the neck does not step where the island ends
        bt_ = S.cls['body'] & skin_t.cpu().numpy(); tn = tri.cpu().numpy(); vb_ = np.zeros(nV, bool); vb_[tn[bt_].ravel()] = True; vf_ = np.zeros(nV, bool); vf_[tn[sph].ravel()] = True; from scipy.spatial import cKDTree as _KD; vbo = vb_ & ~vf_; rim = vf_ & (Vn[:, 2] > -0.02) & (Vn[:, 1] < 1.36); rim[rim] = _KD(Vn[vbo]).query(Vn[rim])[0] < 0.004; print('SKINCLEAN', TAG, 'neck gate: rim verts', int(rim.sum()), 'body tris', int(bt_.sum()), flush=True)
        if rim.any() and fa('neckswatch', 1) > 0:
            uvr = S.buv.reshape(nT, 3, 2).cpu().numpy()[sph].reshape(-1, 2)[np.isin(tn[sph].ravel(), np.nonzero(rim)[0])]; rr = ((1 - uvr[:, 1]) * H).astype(int).clip(4, H - 1) - 3; cc = (uvr[:, 0] * W).astype(int).clip(0, W - 1)
            mk_r = float(np.median(mk[rr, cc])); col_r = np.median(model[rr, cc], 0); x0_ = int((SW['body'][0] - 0.025) * W); x1_ = int((SW['body'][0] + 0.025) * W); y0_ = int((1 - SW['body'][1] - 0.025) * H); y1_ = int((1 - SW['body'][1] + 0.025) * H)
            mkim = cv2.imread(f'{W15}/build/{TAG}_neckmask.png', 0); mkim[y0_:y1_, max(x0_, 0):x1_] = int(round(255 * (1 - mk_r))); cv2.imwrite(f'{W15}/build/{TAG}_neckmask.png', mkim); _swatch_fix = (y0_, y1_, max(x0_, 0), x1_, col_r)
            print('SKINCLEAN', TAG, 'neck gate: body swatch mask %.2f colour' % mk_r, (col_r[::-1] * 255).round(0).tolist(), 'rim verts', int(rim.sum()), flush=True)
        look['paint'].update(dict(grain_iso=fa('grainiso', 1.0), neck_amount=1.0, neck_r=round(float(amt[0]), 4), neck_g=round(float(amt[1]), 4), neck_b=round(float(amt[2]), 4), neck_yaw0=fa('neckyaw0', 35.0), neck_yaw1=fa('neckyaw1', 65.0))); _json.dump(look, open(pl_, 'w'), indent=1)
        print('SKINCLEAN', TAG, 'neck gate: albedo share %.2f, shader log amounts' % NG, amt.round(3).tolist(), flush=True)
    m = (np.clip(wzt, 0, 1) * fa('neckk', 1.0))[..., None]; tex = tex * (1 - m) + model * m
    if NG >= 0 and fa('neckpad', 1) > 0:   # r21: the texels just outside the island's lower border carry collar-black from the drawings (a black line): bilinear / mip sampling
        # pulled it into the rim triangles as dark vertical streaks at the base of the neck. Pad the border with the neck colour.
        padz = (cv2.dilate((wzt > 0.5).astype(np.uint8), np.ones((41, 41), np.uint8)) > 0) & ~cov; fp_ = fillfrom(tex, cf * (wzt > 0.5), (4, 10, 24)); tex[padz] = fp_[padz]
        mkim = cv2.imread(f'{W15}/build/{TAG}_neckmask.png', 0).astype(np.float32); fm_ = fillfrom(np.dstack([mkim] * 3), cf * (wzt > 0.5), (4, 10, 24))[..., 0]; mkim[padz] = fm_[padz]; cv2.imwrite(f'{W15}/build/{TAG}_neckmask.png', mkim.round().astype(np.uint8))
        print('SKINCLEAN', TAG, 'neck gate: padded border texels', int(padz.sum()), flush=True)
    if '_swatch_fix' in globals(): tex[_swatch_fix[0]:_swatch_fix[1], _swatch_fix[2]:_swatch_fix[3]] = _swatch_fix[4]
    dbg += [x_[..., None].repeat(3, -1) for x_ in (aot, lvt, wzt)]
    print('SKINCLEAN', TAG, 'neck: texels', int(zm_.sum()), 'domeA p5/50/95 %.2f %.2f %.2f lobeB %.2f %.2f %.2f' % (*np.percentile(aot[zm_], [5, 50, 95]), *np.percentile(lvt[zm_], [5, 50, 95])), flush=True)
if 'lines' in DO:
    # chin / below the mouth corners: the pale ridges and ticks there are patch borders (front paint vs neck field), the drawing has only soft form shading -> low-pass
    lipy = Vn[b['w_lips'] > 0.5][:, 1].min() if 'w_lips' in b else 1.40; lm_ = np.zeros((H, W), np.float32); lm_[cov] = lips_img[pxi[:, 1], pxi[:, 0]] & (nzf > 0.05)
    wl = cf * sstep(lipy + 0.004, lipy - 0.006, Pi[..., 1]) * sstep(1.345, 1.362, Pi[..., 1]) * sstep(0.115, 0.085, np.abs(Pi[..., 0]) + 0 * Pi[..., 2]) * (Pi[..., 2] > 0.02) * (1 - cv2.GaussianBlur(cv2.dilate(lm_, np.ones((9, 9), np.uint8)), (0, 0), 3).clip(0, 1))
    sm, _ = nblur(tex, cf * (1 - lm_), fa('linesig', 9.0)); wl = cv2.GaussianBlur(wl, (0, 0), 3) * fa('linek', 1.0); tex = tex * (1 - wl[..., None]) + sm * wl[..., None]
    dbg += [wl[..., None].repeat(3, -1)]
    print('SKINCLEAN', TAG, 'lines: texels smoothed', int((wl > 0.5).sum()), 'lip bottom y %.3f' % lipy, flush=True)
if 'alar' in DO:
    # r21: nostril-wing scratch lines seen in 3/4 = thin pale / dark slivers in the albedo at the alar crease (steep fold triangles of the muzzle uv island and its rim).
    # Despeckle only: inside a 3D box round each wing, texels that differ from a median-smoothed copy are replaced by it; smooth form shading stays.
    sel2 = torch.nonzero(T(nzm & skin_t.cpu().numpy(), torch.bool))[:, 0]; Pi2 = np.zeros_like(Pi); cov2 = np.zeros_like(cov)
    if len(sel2):
        cuv2 = S.buv.reshape(nT, 3, 2)[sel2].reshape(-1, 2); cl2 = torch.cat([cuv2 * 2 - 1, torch.zeros_like(cuv2[:, :1]), torch.ones_like(cuv2[:, :1])], 1); ti2 = torch.arange(len(sel2) * 3, device=DEV).reshape(-1, 3).int()
        r2, _ = dr.rasterize(ctx(), cl2[None], ti2, (H, W)); a2, _ = dr.interpolate(Vb[tri[sel2]].reshape(-1, 3).contiguous()[None], r2, ti2); cov2 = fl(r2[0, ..., 3] > 0); Pi2 = fl(a2[0])
    Pa = np.where(cov2[..., None], Pi2, Pi); ca = cov | cov2; ax = np.abs(Pa[..., 0])
    box = ca * sstep(fa('alarx0', 0.009), fa('alarx0', 0.009) + 0.003, ax) * sstep(fa('alarx1', 0.032), fa('alarx1', 0.032) - 0.004, ax) * sstep(fa('alary0', 1.418), fa('alary0', 1.418) + 0.003, Pa[..., 1]) * sstep(fa('alary1', 1.452), fa('alary1', 1.452) - 0.004, Pa[..., 1]) * (Pa[..., 2] > fa('alarz', 0.080))
    t8 = (tex * 255).clip(0, 255).astype(np.uint8); med = cv2.GaussianBlur(cv2.medianBlur(t8, int(fa('alarmed', 13))), (0, 0), 1.5).astype(np.float32) / 255.0
    dE_ = np.linalg.norm(lab(tex) - lab(med), axis=-1); wa = cv2.GaussianBlur(sstep(fa('alarthr', 1.5), fa('alarthr', 1.5) * 2.5, dE_) * box, (0, 0), 1.0) * fa('alark', 1.0); tex = tex * (1 - wa[..., None]) + med * wa[..., None]
    if fa('alarsm', 8.0) > 0:   # magenta probe (alarmag=1): the scratches are sphere-island triangles standing steep to the uv sphere at the alar crease (sliver uvs, a few texels
        # smeared over millimetres). A smeared sample of a smooth field is smooth: low-pass the sphere-island texels of the box (uncovered sliver texels included).
        bs = cv2.dilate(((box > 0.3) & ~cov2).astype(np.float32), np.ones((9, 9), np.uint8)) * (~cov2); w2 = cv2.GaussianBlur(bs, (0, 0), 3.0) * (~cov2); sm2, _ = nblur(tex, (~cov2).astype(np.float32), fa('alarsm', 8.0)); tex = tex * (1 - w2[..., None]) + sm2 * w2[..., None]
    if fa('alarmag', 0) > 0: tex[(box > 0.5) & cov2] = (1.0, 0.0, 1.0); tex[(box > 0.5) & cov & ~cov2] = (1.0, 1.0, 0.0)   # probe: nose-island texels magenta, sphere-island texels cyan
    dbg += [box[..., None].repeat(3, -1), wa[..., None].repeat(3, -1)]
    print('SKINCLEAN', TAG, 'alar: box texels', int((box > 0.5).sum()), 'despeckled', int((wa > 0.5).sum()), 'nose-island texels in box', int(((box > 0.5) & cov2).sum()), flush=True)
cv2.imwrite(pt, (tex * 255).clip(0, 255).astype(np.uint8))
post_ims = preview(tex, 'post'); o = f'{W15}/log/skinclean_{TAG}'
cv2.imwrite(f'{o}/sheet.jpg', (np.vstack([np.hstack(pre_ims[:3]), np.hstack(post_ims[:3])]) * 255).clip(0, 255).astype(np.uint8))
cv2.imwrite(f'{o}/sheet_p.jpg', (np.vstack([np.hstack(pre_ims[3:]), np.hstack(post_ims[3:])]) * 255).clip(0, 255).astype(np.uint8))
if dbg:
    while len(dbg) % 3: dbg.append(np.zeros_like(dbg[0]))
    cv2.imwrite(f'{o}/masks.jpg', cv2.resize((np.vstack([np.hstack(dbg[k_:k_ + 3]) for k_ in range(0, len(dbg), 3)]) * 255).astype(np.uint8), None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA))
cv2.imwrite(f'{o}/tex.jpg', cv2.resize((np.hstack([tex0, tex]) * 255).astype(np.uint8), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
print('SKINCLEAN', TAG, 'done', DO, flush=True)
