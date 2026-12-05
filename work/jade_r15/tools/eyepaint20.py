# eyepaint20.py : r20 (Jade) = Max r2's eyepaint (per-view eye cards CARDVIEWS, EYEHOLE=mp card hole from the mediapipe-drawn opening, EYEREACH) with Jade's r18 closed-card depth.
# eyepaint.py TAG [eyes=1,0] : r17 authored eye region. (A) periocular skin texels repainted by single-view projection of the front turnaround
# (albedo = reference / SH shade; texels the front view cannot see are filled with clean lid skin). (B) overlay card per eye draped over the lid surface:
# RGBA cut from the turnaround (opaque rim band around the eye opening + lash matte with the fan, hole at the opening).
# Edits build/TAG_tex_final.png in place (backup TAG_tex_final_pre17.png) and writes build/TAG_lash.npz / TAG_lash.png for apply_fit.py (object "Lash").
import sys, shutil, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; EYES = [1, 0]; REACH = int(os.environ.get('EYEREACH', '9'))   # r2: how far the card reaches into the opening (erode px; 1 = not at all)
for a in sys.argv[2:]:
    if a.startswith('eyes='): EYES = [int(x) for x in a[5:].split(',')]
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']
Vb = T(st['Vb']); tri = S.btri.long(); nT = len(tri); skin_t = S.tri_inner < 0.5; nrm = vnormals(Vb, S.ntri); sh = T(st['sh']); ec = st['ec']
E23FULL = {}
def view_setup(v):
    global paint_all, t, raw, clean, eye_all, hair, Ve, p, B, tgt, cam, fn, front_t, Vall, tri_all, clip, c, rast, qz_all, zb, covz, n_front_skin, is_skin_px, skin_px_t, eye_px
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    t = target(v); raw = t['raw']; clean = defreckle(raw, t['masks'])[0]; eye_all = cv2.dilate(t['eye_in'].astype(np.uint8), np.ones((5, 5), np.uint8)); hair = cv2.dilate(t['other'].astype(np.uint8), np.ones((5, 5), np.uint8)); paint_all = cv2.dilate(eye_all, np.ones((3, 3), np.uint8))
    if os.environ.get('EYEHOLE') != 'none' and (v != 'head_front' or os.environ.get('EYEHOLE') == 'mp') and os.path.exists(f'{W15}/metric/ref/{v}_mp.npy'):   # r2: card hole = the drawn opening (mediapipe eye contour grown onto sclera/iris pixels), not eye_in (iris only): the card never shows a drawn iris
        lm_ = np.load(f'{W15}/metric/ref/{v}_mp.npy'); hsv_ = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV).astype(np.float32); ns_ = (((hsv_[..., 1] < 70) & (hsv_[..., 2] > 150)) | (hsv_[..., 2] < 95)).astype(np.uint8); eye_all = np.zeros(raw.shape[:2], np.uint8)
        for ids_ in ([33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7], [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]):
            m_ = np.zeros(raw.shape[:2], np.uint8); cv2.fillPoly(m_, [np.round(lm_[ids_, :2]).astype(np.int32)], 1); m2_ = m_ | (cv2.dilate(m_, np.ones((7, 7), np.uint8)) & ns_)
            n__, lab_ = cv2.connectedComponents(m2_); eye_all |= (lab_ == lab_[int(lm_[ids_, 1].mean()), int(lm_[ids_, 0].mean())]).astype(np.uint8)
        if os.environ.get('HOLEGROW', '0') == '1':   # r20: mediapipe's 3/4 eye contours miss up to 8 px of the drawn opening (a static slab of drawn sclera stayed on the card). Grow the hole over connected PALE sclera pixels, and add the drawn iris disc where it lies within 6 px of that
            import eyelib20 as _el; pale_ = ((hsv_[..., 1] < 70) & (hsv_[..., 2] > 150)).astype(np.uint8); g_ = eye_all.copy()
            for _ in range(14): g_ = g_ | (cv2.dilate(g_, np.ones((3, 3), np.uint8)) & pale_)
            ir_ = np.zeros_like(g_)
            for (cx_, cy_, r_) in _el.drawn_iris(raw, lm_): cv2.circle(ir_, (int(round(cx_)), int(round(cy_))), int(round(r_ - 1)), 1, -1)
            eye_all = g_ | (ir_ & cv2.dilate(g_, np.ones((13, 13), np.uint8)) & (hsv_[..., 2] < 120).astype(np.uint8) & (cv2.dilate(eye_all, np.ones((17, 17), np.uint8))))
            eye_all = cv2.morphologyEx(eye_all, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); cv2.imwrite(f'{W15}/tmp/eyes/hole_{TAG}_{v}.png', np.where(eye_all[..., None] > 0, raw // 2 + np.array([0, 100, 0], np.uint8), raw))
        if os.environ.get('E27_OPEN'):   # r24 eyes: drawn opening = mediapipe polygon + the lower limbus ellipse, smoothed (tools/eyeopen27.py; the polygon cut the drawn iris bottom); card hole, skin-paint keep-off and E23FULL follow; unset = q10b
            import eyeopen27; eye_all = eyeopen27.improve(eye_all, raw, lm_, grow=float(os.environ.get('E27_HOLE_GROW', '0')))
        ke_ = int(os.environ.get('EYEHOLEERODE', '0'))
        paint_all = cv2.dilate(eye_all | cv2.dilate(t['eye_in'].astype(np.uint8), np.ones((5, 5), np.uint8)), np.ones((3, 3), np.uint8))   # r20: the SKIN paint keeps off the whole drawn opening (the eroded card hole let sclera/lash pixels onto the lid-rim skin: flakes)
        _full = eye_all.copy()
        if ke_ > 0: eye_all = cv2.erode(eye_all, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ke_ + 1, 2 * ke_ + 1)))
        if os.environ.get('E21_IRISHOLE') == '1':   # r21: the eroded hole left a band of DRAWN iris rim on the card (lower crescent, side arcs: a ghost iris when the gaze turns, the 3/4 blob / torn iris edge). The hole takes back the drawn iris disc inside the un-eroded opening
            import eyelib20 as _el; ir_ = np.zeros_like(eye_all)
            for (cx_, cy_, r_) in _el.drawn_iris(raw, lm_): cv2.circle(ir_, (int(round(cx_)), int(round(cy_))), int(round(r_ + float(os.environ.get('E21_IRISGROW', '1')))), 1, -1)
            eye_all = eye_all | (ir_ & cv2.dilate(_full, np.ones((3, 3), np.uint8)))   # r2: hole a little inside the drawn opening, so the whole drawn lash line stays on the card
    if os.environ.get('E23_IRISCARD') and '_full' in locals(): E23FULL[v] = (_full.copy(), lm_)   # r22 eyes: un-eroded drawn opening + landmarks for the limbus-hole cards
    Ve = S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + v]))
    fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); front_t = ((fn @ B.T)[:, 2] > 0)
    Vall = torch.cat([Vb, Ve]); tri_all = torch.cat([tri[front_t], S.etri.long() + len(Vb)]).int(); clip, _, _ = project(Vall, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]
    rast, _ = dr.rasterize(ctx(), c[None], tri_all, (RZ, RZ)); qz_all = qcoord(Vall)[:, 2:3].contiguous(); zb, _ = dr.interpolate(qz_all[None], rast, tri_all); zb = zb[0, ..., 0]; covz = rast[0, ..., 3] > 0
    zb = torch.where(covz, zb, torch.full_like(zb, -9.0))   # rows are image rows already (clip y negated)
    n_front_skin = int((front_t & skin_t).sum()); is_skin_px = ((rast[0, ..., 3].long() - 1) < int(front_t.sum())) & covz
    skin_px_t = (skin_t[front_t])[(rast[0, ..., 3].long() - 1).clamp(min=0, max=int(front_t.sum()) - 1)] & is_skin_px     # visible pixel is real skin (not bag)
    eye_px = (~is_skin_px) & covz
    if os.environ.get('E21_HOLE') == 'geo':   # r21 (use with the lid sculpt, EYEHOLEERODE=0 EYEREACH=1): card hole = where THIS view sees the eyeball through the sculpted lids, within 6 px of the drawn opening: no drawn iris/sclera copy stays on the card (ghost iris when the gaze turns)
        g_ = (cv2.resize(eye_px.cpu().numpy().astype(np.uint8) * 255, (1024, 1024), interpolation=cv2.INTER_AREA) > 127).astype(np.uint8); ke2_ = int(os.environ.get('E21_HOLEERODE', '0'))
        eye_all = g_ & cv2.dilate(eye_all, np.ones((13, 13), np.uint8))
        if ke2_ > 0: eye_all = cv2.erode(eye_all, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ke2_ + 1, 2 * ke2_ + 1)))
        if eye_all.sum() < 200: print('EYEPAINT E21_HOLE geo: empty hole in', v)
    return dict(paint_all=paint_all, t=t, raw=raw, clean=clean, eye_all=eye_all, hair=hair, B=B, tgt=tgt, cam=cam, zb=zb, skin_px_t=skin_px_t, eye_px=eye_px, eyepx_v=v)
def use_view(d):
    global t, raw, clean, eye_all, hair, B, tgt, cam, zb, skin_px_t, eye_px
    t, raw, clean, eye_all, hair, B, tgt, cam, zb, skin_px_t, eye_px = [d[k] for k in ('t', 'raw', 'clean', 'eye_all', 'hair', 'B', 'tgt', 'cam', 'zb', 'skin_px_t', 'eye_px')]
RZ = 2048
def qcoord(P): return (P - tgt) @ B.T
Q34AX = float(os.environ.get('Q34AX', '40')); CARDVIEWS = os.environ.get('CARDVIEWS', 'head_front').split(',')   # r2: eye cards cut from each of these drawings; the shader cross-fades them by horizontal view angle
VS = {cv_: view_setup(cv_) for cv_ in dict.fromkeys(['head_front'] + CARDVIEWS)}; use_view(VS['head_front']); v = 'head_front'; paint_all = VS['head_front']['paint_all']
# r20: the skin under the cards carries NO lashes or hair strands (the per-view cards draw them): dark pixels within LASHZ px of the opening, thin dark lines anywhere (stray strands near the sideburn) and the hair mask are not painted; those texels get clean skin fill
_g = cv2.cvtColor(clean, cv2.COLOR_BGR2GRAY).astype(np.float32); _sk = cv2.GaussianBlur(cv2.morphologyEx(_g, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27))), (0, 0), 4); _dk = ((_sk - _g) / (_sk + 1e-3) > float(os.environ.get('STRANDTHR', '0.10'))).astype(np.uint8)
_thick = cv2.dilate(cv2.morphologyEx(_dk, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))), np.ones((5, 5), np.uint8)); _dist = cv2.distanceTransform(1 - paint_all, cv2.DIST_L2, 5)
BAD = cv2.dilate(((_dk > 0) & ((_dist < float(os.environ.get('LASHZ', '34'))) | (_thick == 0))).astype(np.uint8), np.ones((3, 3), np.uint8)) | cv2.dilate(t['other'].astype(np.uint8), np.ones((9, 9), np.uint8))
_lm = np.load(f'{W15}/metric/ref/head_front_mp.npy'); _bp = np.zeros(raw.shape[:2], np.uint8)   # brows are kept (their thin tails counted as 'thin dark lines': front forehead lpips .027 -> .052)
for _ids in ([70, 63, 105, 66, 107, 55, 65, 52, 53, 46], [300, 293, 334, 296, 336, 285, 295, 282, 283, 276]): cv2.fillConvexPoly(_bp, cv2.convexHull(np.round(_lm[_ids, :2]).astype(np.int32)), 1)
_bp = cv2.dilate(_bp, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))); _n, _lab = cv2.connectedComponents(_dk); _keep = np.isin(_lab, np.unique(_lab[(_bp > 0) & (_dk > 0) & (_thick > 0)])) & (_lab > 0) & (cv2.dilate(_bp, np.ones((int(os.environ.get('KEEPGROW', '31')),) * 2, np.uint8)) > 0)
BAD = (BAD & ~cv2.dilate(_keep.astype(np.uint8), np.ones((5, 5), np.uint8)) & ~((_bp > 0) & (t['other'] == 0)).astype(np.uint8)).astype(np.uint8); cv2.imwrite(f'{W15}/tmp/eyes/bad_{TAG}.png', BAD * 255)
if os.environ.get('E23_BROW') == '1':   # r22 eyes (Jade): the brow keep window let the drawn hair strands that cross the brow tails into the skin (dark diagonal slabs under the tails) and the
    # tail ended in a hard step at the hair mask. (a) strands = dark pixels of the window that are neither brow body (survive a 7 px opening) nor inside the mediapipe brow outline:
    # BAD (clean skin fill); (b) the part of the brow outline the hair covers is AUTHORED in the source drawing with the brow's own dark colour, soft edge, and taken out of the hair mask.
    _pl = np.zeros(raw.shape[:2], np.uint8)
    for _ids in ([70, 63, 105, 66, 107, 65, 52, 53, 46], [300, 293, 334, 296, 336, 295, 282, 283, 276]): cv2.fillPoly(_pl, [np.round(_lm[_ids, :2]).astype(np.int32)], 1)
    _body = cv2.dilate(cv2.morphologyEx(_dk & _bp, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))), np.ones((3, 3), np.uint8)); _pld = cv2.dilate(_pl, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    _strand = ((_dk > 0) & (_bp > 0) & (_body == 0) & (_pld == 0)).astype(np.uint8); BAD = (BAD | cv2.dilate(_strand, np.ones((5, 5), np.uint8))).astype(np.uint8)
    _oth = cv2.dilate(t['other'].astype(np.uint8), np.ones((9, 9), np.uint8)); _tail = cv2.erode(_pl, np.ones((3, 3), np.uint8)) & _oth; _bc = np.median(clean[(_body > 0) & (_pl > 0) & (_oth == 0)], 0)
    _ta = cv2.GaussianBlur(_tail.astype(np.float32), (0, 0), 1.5)[..., None]; clean[:] = np.clip(clean * (1 - _ta) + _bc[None, None] * _ta, 0, 255).astype(np.uint8)
    BAD = (BAD & ~cv2.dilate(_tail, np.ones((3, 3), np.uint8))).astype(np.uint8); hair = (hair & ~cv2.dilate(_tail, np.ones((3, 3), np.uint8))).astype(hair.dtype); VS['head_front']['hair'] = hair; VS['head_front']['clean'] = clean
    cv2.imwrite(f'{W15}/tmp/eyes/bad_{TAG}.png', BAD * 255); print('EYEPAINT E23_BROW strand px', int(_strand.sum()), 'authored tail px', int(_tail.sum()), 'brow colour', _bc.round(0), flush=True)
if float(os.environ.get('E21_BROWGAIN', '1')) < 1:   # r21: rendered brows are lighter than drawn in every view (L 22 vs 17 front, 22/26 vs 15/16.5 in 3/4: thin dark feature + texture filtering): darken the brow pixels of the source drawing before projection
    _bw = cv2.GaussianBlur(((_dk > 0) & (_bp > 0) & (t['other'] == 0)).astype(np.float32), (0, 0), float(os.environ.get('E21_BROWSIG', '1.2'))); clean[:] = np.clip(clean.astype(np.float32) * (1 - _bw[..., None] * (1 - float(os.environ['E21_BROWGAIN']))), 0, 255).astype(np.uint8); print('EYEPAINT E21_BROWGAIN brow px', int((_bw > 0.5).sum()))
# ---------- (A) texture
pt = f'{W15}/build/{TAG}_tex_final.png'; bk = f'{W15}/build/{TAG}_tex_final_pre17.png'
if not os.path.exists(bk) or 'fresh' in sys.argv: shutil.copy(pt, bk)
tex = cv2.imread(bk).astype(np.float32) / 255.0; H, W = tex.shape[:2]
def sstep(a, b_, x): tt = np.clip((x - a) / (b_ - a), 0, 1); return tt * tt * (3 - 2 * tt)
cards = {}
for e in EYES:
    _mvt = torch.zeros_like(front_t)   # r21 E21_FILL=1: triangles the lid sculpt moved (> E21_FILLMM, default .4 mm, vs build/TAG_fit_prelid21.npz) were hidden behind the eyeball in the fit: where the front view cannot see them they get clean skin fill instead of keeping the fitted (garbage) texels = the pale streak fans beside the eye
    if os.environ.get('E21_FILL') == '1' and os.path.exists(f'{W15}/build/{TAG}_fit_prelid21.npz'):
        _mv = (Vb - T(np.load(f'{W15}/build/{TAG}_fit_prelid21.npz')['Vb'])).norm(dim=1) > float(os.environ.get('E21_FILLMM', '0.4')) / 1000; _mvt = _mv[tri].any(1)
    ce = T(ec[e]) + T([0.0, 0.002, 0.0]); sel = torch.nonzero(skin_t & (front_t | _mvt) & ((Vb[tri].mean(1) - ce).norm(dim=1) < 0.055))[:, 0]
    cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
    r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); cov = (r2[0, ..., 3] > 0)
    Pc = Vb[tri[sel]].reshape(-1, 3).contiguous(); Nc = nrm[tri[sel]].reshape(-1, 3).contiguous()
    P, _ = dr.interpolate(Pc[None], r2, ti); N, _ = dr.interpolate(Nc[None], r2, ti); P = P[0][cov]; N = F.normalize(N[0][cov], dim=-1)
    _, pix, _ = project(P, cam, 1024); q = qcoord(P); nview = N @ B.T
    ix = (pix[:, 0] * (RZ / 1024)).long().clamp(0, RZ - 1); iy = (pix[:, 1] * (RZ / 1024)).long().clamp(0, RZ - 1)
    _, pv3, _ = project(Vb, cam, 1024); tp = pv3[tri[sel]]; sa = ((tp[:, 1, 0] - tp[:, 0, 0]) * (tp[:, 2, 1] - tp[:, 0, 1]) - (tp[:, 2, 0] - tp[:, 0, 0]) * (tp[:, 1, 1] - tp[:, 0, 1])).abs()
    tu = S.buv.reshape(nT, 3, 2)[sel]; ua = ((tu[:, 1, 0] - tu[:, 0, 0]) * (tu[:, 2, 1] - tu[:, 0, 1]) - (tu[:, 2, 0] - tu[:, 0, 0]) * (tu[:, 1, 1] - tu[:, 0, 1])).abs() + 1e-12
    ratio = sa / ua; okt = ratio > 0.4 * ratio.median(); tid2 = (r2[0, ..., 3].long() - 1)[cov]
    vis = (q[:, 2] >= zb[iy, ix] - 0.0006) & (nview[:, 2] > 0.30) & okt[tid2]
    mx = pix[:, 0].cpu().numpy().astype(np.float32)[None]; my = pix[:, 1].cpu().numpy().astype(np.float32)[None]
    def samp(img, interp):
        n_ = mx.shape[1]; k_ = (-n_) % 2048; ax = np.pad(mx[0], (0, k_)).reshape(-1, 2048); ay = np.pad(my[0], (0, k_)).reshape(-1, 2048); o_ = cv2.remap(img, ax, ay, interp)
        return o_.reshape(-1, *o_.shape[2:])[:n_]
    refc = samp(clean, cv2.INTER_CUBIC).astype(np.float32) / 255.0; badm = samp(BAD.astype(np.float32), cv2.INTER_LINEAR); eyem = samp(paint_all.astype(np.float32), cv2.INTER_LINEAR); hm = samp(hair.astype(np.float32), cv2.INTER_LINEAR)
    shade = (sh9(nview)[:, :, None] * sh[None]).sum(1).clamp(min=0.2).cpu().numpy()   # RGB
    lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4); srgb = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, None) ** (1 / 2.4) - 0.055)
    alb = srgb(np.clip(lin(refc[:, ::-1]) / shade, 0, 1))[:, ::-1]   # BGR
    valid = vis.cpu().numpy() & (eyem < 0.3) & (hm < 0.3) & (badm < 0.2); wantfill = ((vis.cpu().numpy() & (eyem < 0.3)) | (~okt[tid2]).cpu().numpy()) & ~valid   # visible but lash / strand / hair: clean fill
    if bool(_mvt.any()): wantfill = wantfill | (_mvt[sel][tid2].cpu().numpy() & ~valid & (eyem < 0.3)); print('EYEPAINT E21_FILL eye', e, 'moved-triangle texels filled', int((_mvt[sel][tid2].cpu().numpy() & ~valid).sum()))
    d3 = (P - ce).cpu().numpy(); dd = np.sqrt((d3[:, 0] / np.where(d3[:, 0] * np.sign(float(ce[0])) > 0, float(os.environ.get('PAINTOUT', '0.046')), 0.037)) ** 2 + ((d3[:, 1] - 0.005) / 0.027) ** 2); wgt = sstep(1.0, 0.72, dd)   # r20: wider on the temple side (texels the eyeball used to hide)
    if bool(_mvt.any()): wgt = np.maximum(wgt, _mvt[sel][tid2].cpu().numpy().astype(wgt.dtype))   # r21 E21_FILL: sculpt-moved triangles are repainted wherever they lie (also outside the patch ellipse: formerly hidden texels dragged into view = the stripe fan)
    yv, xv = np.nonzero(cov.cpu().numpy()); yi = H - 1 - yv   # image row of each covered texel, same order as P
    newc = np.zeros((H, W, 3), np.float32); kn = np.zeros((H, W), np.float32); wim = np.zeros((H, W), np.float32); reg = np.zeros((H, W), np.float32)
    newc[yi, xv] = alb; kn[yi, xv] = valid.astype(np.float32); wim[yi, xv] = wgt; reg[yi, xv] = 1.0
    # fill for texels the front view cannot see: normalised convolution from painted texels that are skin-bright (no lash) 
    lum = newc @ np.array([0.114, 0.587, 0.299], np.float32); src = kn * (lum > 0.55 * np.median(lum[kn > 0]))
    fill = np.zeros_like(newc); den = np.zeros((H, W), np.float32)
    for sg in (6, 14, 30):
        a_ = cv2.GaussianBlur(newc * src[..., None], (0, 0), sg); d_ = cv2.GaussianBlur(src, (0, 0), sg); use = (den < 1e-3) & (d_ > 1e-3); fill[use] = a_[use] / d_[use][:, None]; den[use] = 1
    wf = np.zeros((H, W), np.float32); wf[yi, xv] = wantfill.astype(np.float32)
    painted = np.where(kn[..., None] > 0.5, newc, fill); m = (wim * reg * ((np.maximum(kn, den) > 0) if 'fillhidden' in sys.argv else ((kn > 0.5) | ((wf > 0.5) & (den > 0)))))[..., None]   # r17: texels the front view cannot see keep the fitted texture (the unfolded lids of the blink)
    m = cv2.GaussianBlur(m, (0, 0), 1.0)[..., None] if m.ndim == 2 else m
    tex = tex * (1 - m) + painted * m
    # closed-eye lash line: texels within ~1.2 mm of the UPPER lid rim are lash-dark (hidden under the card when the eye is open; they are the lash line of the blink)
    tm_ = b['tri_mat']; mats_ = list(b['mats']); tnp = b['tri']; Vn_ = st['Vb']
    def edges(tt): ee = np.concatenate([tt[:, [0, 1]], tt[:, [1, 2]], tt[:, [2, 0]]]); ee.sort(1); return set(map(tuple, ee))
    side = np.sign(ec[e][0]); bt = tnp[(tm_ == mats_.index('MH_EyeBag'))]; bt = bt[np.sign(Vn_[bt].mean(1)[:, 0]) == side]; sk_t = tnp[S.tri_inner.cpu().numpy() < 0.5]; sk_t = sk_t[np.linalg.norm(Vn_[sk_t].mean(1) - ec[e], axis=1) < 0.04]
    re = np.array(sorted(edges(bt) & edges(sk_t))); rv = np.unique(re); ax_ = np.abs(Vn_[rv, 0]); i_in = rv[ax_.argmin()]; i_out = rv[ax_.argmax()]
    def is_up(pp): tq = (np.abs(pp[:, 0]) - ax_.min()) / (ax_.max() - ax_.min()); return pp[:, 1] >= Vn_[i_in, 1] + tq * (Vn_[i_out, 1] - Vn_[i_in, 1]) + 0.0005
    ts = np.linspace(0, 1, 9)[None, :, None]; smp = (Vn_[re[:, 0]][:, None] * (1 - ts) + Vn_[re[:, 1]][:, None] * ts).reshape(-1, 3); smp = smp[is_up(smp)]
    dmin = torch.cat([torch.cdist(P[i:i + 20000], T(smp.astype(np.float32))).min(1).values for i in range(0, len(P), 20000)]).cpu().numpy()
    wl = np.zeros((H, W), np.float32); wl[yi, xv] = sstep(0.0014, 0.0007, dmin); pass   # r17: not applied (the lid UVs overlap: the dark texels also landed on visible skin under the eyes); the blink lash line is the closed-eye card below
    print('eye', e, 'texels', int(reg.sum()), 'front-painted', int(kn.sum()), 'rim-lash texels', int((wl > 0.5).sum()), flush=True)
    for cv_ in CARDVIEWS:
        use_view(VS[cv_])
        # ---------- (B) card
        qc = qcoord(ce[None])[0].cpu().numpy(); A = np.arange(-0.031, 0.0311, 0.001); Bb = np.arange(-0.016, 0.0191, 0.001); ga, gb = np.meshgrid(A, Bb); gx = qc[0] + ga; gy = qc[1] + gb
        Pg0 = tgt[None] + T(gx.reshape(-1, 1)) * B[0][None] + T(gy.reshape(-1, 1)) * B[1][None]; _, pg, _ = project(Pg0, cam, 1024); pgn = pg.cpu().numpy()
        jx = np.clip((pgn[:, 0] * (RZ / 1024)).astype(int), 0, RZ - 1); jy = np.clip((pgn[:, 1] * (RZ / 1024)).astype(int), 0, RZ - 1)
        zs = zb.cpu().numpy()[jy, jx].reshape(ga.shape); sk = skin_px_t.cpu().numpy()[jy, jx].reshape(ga.shape); ey = eye_px.cpu().numpy()[jy, jx].reshape(ga.shape)
        z = np.where(sk, zs, 0.0); known = sk.copy()
        for _ in range(600):   # harmonic fill across the opening
            zp = np.pad(z, 1, mode='edge'); kp = np.pad(known.astype(np.float32), 1, mode='edge')
            num = zp[:-2, 1:-1] * kp[:-2, 1:-1] + zp[2:, 1:-1] * kp[2:, 1:-1] + zp[1:-1, :-2] * kp[1:-1, :-2] + zp[1:-1, 2:] * kp[1:-1, 2:]; dn = kp[:-2, 1:-1] + kp[2:, 1:-1] + kp[1:-1, :-2] + kp[1:-1, 2:]
            upd = (~sk) & (dn > 0); z[upd] = num[upd] / dn[upd]; known = known | upd
        zsm = cv2.GaussianBlur(z.astype(np.float32), (0, 0), 1.2); skd = cv2.dilate(np.where(sk, zs, -9).astype(np.float32), np.ones((3, 3), np.uint8)); eyd = np.where(ey, zs, -9).astype(np.float32)
        # the card hugs the eyeball across the opening (little parallax against the iris in 3/4 views) and rides 1 mm above the skin elsewhere
        lo = np.maximum(np.where(skd > -1, skd + 0.0005, -9), np.where(eyd > -1, eyd + 0.0007, -9)); lo = np.where(lo > -1, lo, zsm + 0.0005)   # r18: 0.5 mm off the surface (was 1.0: parallax chips at the corners in 3/4)
        zc = np.maximum(cv2.GaussianBlur(lo.astype(np.float32), (0, 0), 0.7), lo)
        Pg = (Pg0 + T(zc.reshape(-1, 1)) * B[2][None]).cpu().numpy()
        # texture: reference crop x4 with alpha
        x0 = int(np.floor(pgn[:, 0].min())) - 2; x1 = int(np.ceil(pgn[:, 0].max())) + 3; y0 = int(np.floor(pgn[:, 1].min())) - 2; y1 = int(np.ceil(pgn[:, 1].max())) + 3
        lab_n, lab = cv2.connectedComponents(eye_all); _, pe, _ = project(T(ec[e][None]), cam, 1024); pe = pe[0].cpu().numpy(); ys_, xs_ = np.nonzero(eye_all); k = np.argmin((xs_ - pe[0]) ** 2 + (ys_ - pe[1]) ** 2); eye1 = (lab == lab[ys_[k], xs_[k]]).astype(np.uint8); eye1 = (cv2.GaussianBlur(cv2.morphologyEx(eye1, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(np.float32), (0, 0), 1.5) > 0.5).astype(np.uint8)
        dist = cv2.distanceTransform(1 - eye1, cv2.DIST_L2, 5); gray = cv2.cvtColor(clean, cv2.COLOR_BGR2GRAY).astype(np.float32)
        skl = cv2.GaussianBlur(cv2.morphologyEx(gray, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27))), (0, 0), 4)
        matte = sstep(0.07, 0.22, (skl - gray) / (skl + 1e-3)) * sstep(float(os.environ.get('LASHR', '32')), float(os.environ.get('LASHR', '32')) - 7.0, dist) * np.maximum(1 - cv2.dilate(t['other'].astype(np.uint8), np.ones((3, 3), np.uint8)), (dist < float(os.environ.get('LASHOTHER', '18'))).astype(np.float32))
        if os.environ.get('E26_SPECK'):   # r23 eyes3: isolated dark specks in the lash matte (a drawn freckle / stray mark 10-25 px above the lid: no freckles is canon) are stretched by the card into a dark TICK above the upper-lid crease: keep only matte components that reach within E26_SPECK px of the opening (the lash line and its fan); unset = q8
            _n26, _lb26 = cv2.connectedComponents((matte > 0.15).astype(np.uint8)); _mn26 = np.full(_n26, 1e9); np.minimum.at(_mn26, _lb26.ravel(), dist.ravel()); _keep26 = (_mn26 < float(os.environ['E26_SPECK']))[_lb26] & (_lb26 > 0)
            print('EYEPAINT E26_SPECK', cv_, 'eye', e, 'matte px dropped', int(((matte > 0.15) & ~_keep26).sum()), 'of', int((matte > 0.15).sum()), flush=True); matte = matte * cv2.GaussianBlur(cv2.dilate(_keep26.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.0)
        band = sstep(6.0, 3.0, dist); inner_ = cv2.erode(eye1, np.ones((REACH, REACH), np.uint8)).astype(np.float32)   # r18: narrower skin band (corner chips in 3/4), and the card reaches 4 px into the opening: the drawn lid shadow / rim sits on the card now that the eyeball texture is clean
        if os.environ.get('E27_BAND'):   # r24 eyes: the card's opaque drawn-skin band was 3-6 px: the upper-lid band + crease (10-16 px above the opening) and the caruncle surround were left to a part-alpha lash matte over stale rim texels = broken / doubled crease, pale hard-edged patches, tear-duct blob. Wider band: 'top0,top1,rest0,rest1' px (opaque to top0 / fading out by top1 above the opening, rest0 / rest1 at the corners and below); never over drawn hair; unset = q10b
            _b27 = [float(x_) for x_ in os.environ['E27_BAND'].split(',')]; _ys27 = np.nonzero(eye1)[0]; _yc27 = _ys27.mean(); _h27 = max(4.0, float(_ys27.max() - _ys27.min())); _yy27 = np.mgrid[0:eye1.shape[0], 0:eye1.shape[1]][0].astype(np.float32)
            _wt27 = np.clip((_yc27 + 0.15 * _h27 - _yy27) / (0.3 * _h27), 0, 1); _wt27 = cv2.GaussianBlur(_wt27 * _wt27 * (3 - 2 * _wt27), (0, 0), 3.0); _d0 = _b27[2] + (_b27[0] - _b27[2]) * _wt27; _d1 = _b27[3] + (_b27[1] - _b27[3]) * _wt27
            _t27 = np.clip((_d1 - dist) / np.maximum(_d1 - _d0, 1e-3), 0, 1); _hr27 = cv2.GaussianBlur(cv2.dilate(t['other'].astype(np.uint8), np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 2.0)
            band = np.maximum(band, _t27 * _t27 * (3 - 2 * _t27) * (1 - np.clip(_hr27 * 1.5, 0, 1)))
        alpha = np.maximum(matte, band) * (1 - cv2.GaussianBlur(inner_, (0, 0), 1.5))
        if os.environ.get('CARDCOVER', '1') == '1':   # r20: wherever this view sees EYEBALL outside its drawn opening (mesh opening wider than drawn / eyeball poking past the corner), the card is opaque and shows the drawing
            ev_ = cv2.resize(eye_px.cpu().numpy().astype(np.uint8) * 255, (1024, 1024), interpolation=cv2.INTER_AREA) > 40; cov_ = cv2.dilate((ev_ & (eye1 == 0)).astype(np.uint8), np.ones((7, 7), np.uint8)) * (dist > 1.5) * (dist < 40); cov_ = np.maximum(cov_, ((dist > 1.5) & (dist < float(os.environ.get('COVERRING', '0')))).astype(cov_.dtype))   # COVERRING px: opaque drawing ring round the opening, so small pokes exposed when expressions move the lids stay hidden
            alpha = np.maximum(alpha, cv2.GaussianBlur(cov_.astype(np.float32), (0, 0), 1.2) * (1 - cv2.GaussianBlur(inner_, (0, 0), 1.5)))
        if os.environ.get('E23_IRISCARD') and cv_ in E23FULL and (cv_ != 'head_front' or os.environ['E23_IRISCARD'] == 'all'):
            # r22 eyes (Jade): LIMBUS-HOLE card. The r20 hole (mediapipe opening eroded ~6 px) left a ragged window: the card carried drawn sclera, the lower third of the drawn iris and
            # bits of its sides (torn iris edge, blob at 4 o'clock, crescent beside the foreshortened eyeball iris in 3/4). Now the card is the whole drawn opening EXCEPT the drawn iris:
            # hole = drawn limbus ellipse (eyelib23, shrunk E23_HOLEIN px) where the drawing shows iris (not lid skin; upper half only inside the drawn opening, so the lash line stays
            # drawn) and where this view sees the eyeball; the eyeball's iris is warped onto the same ellipse by tools/iriswarp23.py (paint_eye warp) and shows through it.
            import eyelib23; _full, _lm = E23FULL[cv_]; _hsv = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV).astype(np.float32); _skin = (_hsv[..., 1] >= 70) & (_hsv[..., 2] > 135); _hin = float(os.environ.get('E23_HOLEIN', '1.5'))
            _els = eyelib23.drawn_ellipse(raw, _lm)
            if os.environ.get('E24_ELL'): import eyelimb24; _els = eyelimb24.limbus(raw, _lm)   # r23 eyes: hole on the dark-iris boundary ELLIPSE (far eye is narrower than tall; the r20 circle was too small and low there); use with E23_HOLEIN ~0.5 and the tilted iris plane (E24_CAP)
            _el = _els[int(np.argmin([np.hypot(q_[0] - pe[0], q_[1] - pe[1]) for q_ in _els]))]; _yy, _xx = np.mgrid[0:raw.shape[0], 0:raw.shape[1]].astype(np.float32)
            _in = (((_xx - _el[0]) / (_el[2] - _hin)) ** 2 + ((_yy - _el[1]) / (_el[3] - _hin)) ** 2) < 1.0; _up = cv2.dilate(_full, np.ones((3, 3), np.uint8)) > 0; _near = cv2.dilate(_full, np.ones((25, 25), np.uint8)) > 0
            _sk = cv2.morphologyEx(_skin.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
            _hole = _in & np.where(_yy < _el[1], _up, _near & ~_sk) & (cv2.erode(ev_.astype(np.uint8), np.ones((int(os.environ.get('E23_EVERODE', '5')),) * 2, np.uint8)) > 0 if 'ev_' in locals() else True)   # only where this view really sees the eyeball (2 px in from the mesh lids): where the mesh lid stands inside the drawn iris the card keeps the drawn iris (it lines up with the warped eyeball iris)
            if os.environ.get('E26_LOWIN'):   # r23 eyes3: the LOWER half of the hole was 'ellipse & not skin-coloured', which includes the drawn dark lower-lid line and reaches under it: the eyeball's iris showed BELOW the drawn lower lid as a dark jagged crescent ('iris overflows the lower lid'). Keep the lower half inside the drawn opening too (E26_LOWIN px in from its edge): the card keeps the drawn lid line and the cut-off bottom of the drawn iris; unset = q8
                _hole = _hole & (_yy < _el[1]) | (_hole & (cv2.erode((eye1 if os.environ.get('E26_LOWBASE') == 'eye1' else _full).astype(np.uint8), np.ones((2 * int(os.environ['E26_LOWIN']) + 1,) * 2, np.uint8)) > 0))   # E26_LOWBASE=eye1: the landmark opening (its lower edge is the drawn lid's inner edge; the grown opening _full includes the dark lid line)
            _hole = cv2.morphologyEx(_hole.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); _n, _lb, _stt, _ = cv2.connectedComponentsWithStats(_hole)
            if _n > 1: _hole = (_lb == 1 + int(np.argmax(_stt[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
            _a0 = np.maximum(np.maximum(matte, band), cv2.GaussianBlur(cov_.astype(np.float32), (0, 0), 1.2) if 'cov_' in locals() else 0); _a0 = np.maximum(_a0, (cv2.dilate(eye1, np.ones((5, 5), np.uint8)) > 0).astype(np.float32))
            if os.environ.get('E25_OPEN'):   # r23 eyes2: gaze-proof 3/4 cards: no drawn sclera / iris on the card at all, only the drawn rim (E25_RIM px inside the drawn opening, E25_TOP px under the upper lid = lash line + lid shadow); the eyeball shows through the whole opening, so a turned gaze (high / low 3/4, q34_smile) is not hidden under drawn sclera
                _op = ((_full > 0) | (eye1 > 0)).astype(np.uint8) if os.environ.get('E25_FULL', '1') == '1' else eye1; _din = cv2.distanceTransform(_op, cv2.DIST_L2, 5);   # E25_FULL: the whole drawn opening (E23FULL stash), eye1 alone misses half the sclera
                _wt = float(os.environ.get('E25_TOP', '4')); _wr = float(os.environ.get('E25_RIM', '2')); _tt = np.clip((_el[1] + 0.3 * _el[3] - _yy) / (0.6 * _el[3]), 0, 1); _tt = _tt * _tt * (3 - 2 * _tt)
                _open = (_din > _wr + (_wt - _wr) * _tt) & (cv2.erode(ev_.astype(np.uint8), np.ones((int(os.environ.get('E25_EVERODE', '3')),) * 2, np.uint8)) > 0 if 'ev_' in locals() else True)
                if os.environ.get('E25_OPEN') == 'only': _hole = _open.astype(np.uint8)
                else: _hole = np.maximum(_hole, _open.astype(np.uint8))
                print('EYEPAINT E25_OPEN', cv_, 'eye', e, 'hole px', int(_hole.sum()), 'opening px', int(_op.sum()), flush=True)
            if os.environ.get('E26_SMOOTH'):   # r23 eyes3: the hole's lower edge follows the rasterised eyeball-visibility mask and a skin-colour threshold = a jagged, stepped line across the lower iris ('iris overflows the lower lid with a jagged clipped rim'): smooth the hole outline (close + open with a round kernel, kept inside the limbus ellipse); unset = q8
                _k26 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(os.environ['E26_SMOOTH']),) * 2); _hole = cv2.morphologyEx(cv2.morphologyEx(_hole.astype(np.uint8), cv2.MORPH_CLOSE, _k26), cv2.MORPH_OPEN, _k26) & _in.astype(np.uint8)
            alpha = _a0 * (1 - cv2.GaussianBlur(_hole.astype(np.float32), (0, 0), float(os.environ.get('E23_HOLESOFT', '0.8'))))
            if os.environ.get('E26_LOWSOFT'):   # r23 eyes3: wider cross-fade on the LOWER part of the hole edge only (both sides are iris stroma there: eyeball iris above, the card's drawn iris below), so the hand-over line across the lower iris disappears; the upper / side edge keeps E23_HOLESOFT (lash line and limbus stay crisp); unset = q8
                _w26 = np.clip((_yy - (_el[1] + 0.25 * _el[3])) / (0.35 * _el[3]), 0, 1); _w26 = _w26 * _w26 * (3 - 2 * _w26); _h26 = _hole.astype(np.float32)
                alpha = _a0 * (1 - ((1 - _w26) * cv2.GaussianBlur(_h26, (0, 0), float(os.environ.get('E23_HOLESOFT', '0.8'))) + _w26 * cv2.GaussianBlur(_h26, (0, 0), float(os.environ['E26_LOWSOFT']))))
            print('EYEPAINT E23_IRISCARD', cv_, 'eye', e, 'limbus ellipse', np.round(_el, 1), 'hole px', int(_hole.sum()), flush=True)
        crop = clean[y0:y1, x0:x1]; ac = alpha[y0:y1, x0:x1].astype(np.float32); Z = 4
        rgb4 = cv2.resize(crop, None, fx=Z, fy=Z, interpolation=cv2.INTER_LANCZOS4); a4 = np.clip(cv2.GaussianBlur(cv2.resize(ac, None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC), (0, 0), 1.5), 0, 1)
        uv = np.stack([(pgn[:, 0] - x0) / (x1 - x0), 1 - (pgn[:, 1] - y0) / (y1 - y0)], 1)
        nr_, nc_ = ga.shape; tris = []; aq = cv2.dilate(ac, np.ones((5, 5), np.uint8))
        for r in range(nr_ - 1):
            for cc in range(nc_ - 1):
                i0 = r * nc_ + cc; i1 = i0 + 1; i2 = i0 + nc_; i3 = i2 + 1; cx = int(round(pgn[[i0, i1, i2, i3], 0].mean() - x0)); cy = int(round(pgn[[i0, i1, i2, i3], 1].mean() - y0))
                if aq[np.clip(cy, 0, aq.shape[0] - 1), np.clip(cx, 0, aq.shape[1] - 1)] > 0.02: tris += [[i0, i1, i2], [i1, i3, i2]]
        cards[(cv_, e)] = dict(P=Pg, uv=uv, tri=np.array(tris, np.int32), rgba=np.dstack([rgb4, (a4 * 255).astype(np.uint8)]), n=(B[2].cpu().numpy() if cv_ == 'head_front' else np.array([np.sign(float(B[2][0])) * np.sin(np.radians(Q34AX)), 0.0, np.cos(np.radians(Q34AX))])), kind=(0 if len(CARDVIEWS) == 1 else 3) if cv_ == 'head_front' else 2)   # r20: 3/4 cards carry a normal pushed out to Q34AX deg (shader paint_lash: single hand-over half-way to the front card, long hold towards profile)
        print('eye', e, 'card tris', len(tris), 'crop', (x0, y0, x1, y1), flush=True)
    use_view(VS['head_front'])
# ---------- (C) closed-eye cards: lid skin + lash arc cut from the BLINK drawing, placed on the closed lids of the x_blink shape. They sit 8 mm inside the head
# (behind the eyeball surface) in every other shape; only x_blink brings them out, while the open-eye cards sink.
import json as _json
xk = f'{W15}/build/{TAG}_xkeys.npz'
CLOSED = 'closedcards' in sys.argv or os.environ.get('CLOSEDCARDS') == '1'
if CLOSED:   # r3 (Max): no fitted x_blink -> the blink geometry is the rest shape + both MakeHuman closure keys at 1.0 (the cards ride those keys in apply_fit)
    xsp = f'{W15}/build/{TAG}_expr_shots.json'; xsp = xsp
    shb = [x for x in _json.load(open(xsp)) if x['name'] == 'head_front_blink'][0]; camb = shot_to_cam(shb); Bq = cam_basis(camb['yaw'], camb['pitch'], camb['roll']); tgb = camb['target']
    if os.path.exists(xk): Vk = Vb + T(np.load(xk)['x_blink'].astype(np.float32))
    else:
        kn_ = list(b['key_names']); Vk = Vb + T((b['keys'][kn_.index('u_eye-left-closure')] - b['keys'][0]) + (b['keys'][kn_.index('u_eye-right-closure')] - b['keys'][0]))
    tb_ = target('head_front_blink'); cleanb = defreckle(tb_['raw'], tb_['masks'])[0]; hairb = cv2.dilate(tb_['other'].astype(np.uint8), np.ones((5, 5), np.uint8))
    fnb = torch.cross(Vk[tri[:, 1]] - Vk[tri[:, 0]], Vk[tri[:, 2]] - Vk[tri[:, 0]], dim=1); tsel = tri[((fnb @ Bq.T)[:, 2] > 0)].int()
    clipb, _, _ = project(Vk, camb, RZ); cb_ = clipb.clone(); cb_[:, 1] = -cb_[:, 1]; rb, _ = dr.rasterize(ctx(), cb_[None], tsel.contiguous(), (RZ, RZ)); qzb = ((Vk - tgb) @ Bq.T)[:, 2:3].contiguous(); zbb, _ = dr.interpolate(qzb[None], rb, tsel.contiguous())
    zbb = zbb[0, ..., 0].cpu().numpy(); cvb = (rb[0, ..., 3] > 0).cpu().numpy()
    CLW = float(os.environ.get('CLW', '0.034')); CLH = float(os.environ.get('CLH', '0.0195')); CLDY = float(os.environ.get('CLDY', '-0.002')); CLOFF = float(os.environ.get('CLOFF', '0.0008'))
    for e in EYES:
        ce = T(ec[e]) + T([0.0, CLDY, 0.0]); qc = ((ce - tgb) @ Bq.T).cpu().numpy(); A = np.arange(-CLW - 0.002, CLW + 0.0021, 0.0015); Bb = np.arange(-CLH - 0.005, CLH + 0.0011, 0.0015); ga, gb = np.meshgrid(A, Bb)
        Pg0 = tgb[None] + T((qc[0] + ga).reshape(-1, 1)) * Bq[0][None] + T((qc[1] + gb).reshape(-1, 1)) * Bq[1][None]; _, pg, _ = project(Pg0, camb, 1024); pgn = pg.cpu().numpy()
        jx = np.clip((pgn[:, 0] * (RZ / 1024)).astype(int), 0, RZ - 1); jy = np.clip((pgn[:, 1] * (RZ / 1024)).astype(int), 0, RZ - 1); sk = cvb[jy, jx].reshape(ga.shape); zs = np.where(sk, zbb[jy, jx].reshape(ga.shape), 0.0)
        zf = cv2.inpaint(((zs - zs[sk].min()) / (np.ptp(zs[sk]) + 1e-9) * 255).astype(np.uint8), (~sk).astype(np.uint8), 3, cv2.INPAINT_TELEA).astype(np.float32) / 255 * np.ptp(zs[sk]) + zs[sk].min() if (~sk).any() else zs
        zc = cv2.dilate(np.where(sk, zs, zf).astype(np.float32), np.ones((5, 5), np.uint8)) + 0.0055   # Jade r18 closed-card depth
        Pg = (Pg0 + T(zc.reshape(-1, 1)) * Bq[2][None]).cpu().numpy()
        x0 = int(np.floor(pgn[:, 0].min())) - 2; x1 = int(np.ceil(pgn[:, 0].max())) + 3; y0 = int(np.floor(pgn[:, 1].min())) - 2; y1 = int(np.ceil(pgn[:, 1].max())) + 3
        yy, xx = np.mgrid[y0:y1, x0:x1]; _, pc_, _ = project(ce[None], camb, 1024); pc_ = pc_[0].cpu().numpy(); ppm = 1024 / float(camb['size'])   # px per metre
        el = np.sqrt(((xx - pc_[0]) / (CLW * ppm)) ** 2 + ((yy - pc_[1]) / (CLH * ppm)) ** 2); ac = (sstep(1.0, 0.70, el) * (1 - hairb[y0:y1, x0:x1] * (el > 0.62))).astype(np.float32)
        Z = 4; rgb4 = cv2.resize(cleanb[y0:y1, x0:x1], None, fx=Z, fy=Z, interpolation=cv2.INTER_LANCZOS4); a4 = np.clip(cv2.GaussianBlur(cv2.resize(ac, None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC), (0, 0), 2), 0, 1)
        uv = np.stack([(pgn[:, 0] - x0) / (x1 - x0), 1 - (pgn[:, 1] - y0) / (y1 - y0)], 1); nr_, nc_ = ga.shape; tris = []
        for r in range(nr_ - 1):
            for cc in range(nc_ - 1):
                i0 = r * nc_ + cc; i1 = i0 + 1; i2 = i0 + nc_; i3 = i2 + 1; cx = int(round(pgn[[i0, i1, i2, i3], 0].mean() - x0)); cy = int(round(pgn[[i0, i1, i2, i3], 1].mean() - y0))
                if ac[np.clip(cy, 0, ac.shape[0] - 1), np.clip(cx, 0, ac.shape[1] - 1)] > 0.02: tris += [[i0, i1, i2], [i1, i3, i2]]
        Ph = (Pg.mean(0) + (-0.030 * Bq[2]).cpu().numpy())[None] + 0.3 * (Pg - Pg.mean(0))   # hidden 3 cm behind its blink position, shrunk to 30 %
        cards[10 + e] = dict(P=Ph, uv=uv, tri=np.array(tris, np.int32), rgba=np.dstack([rgb4, (a4 * 255).astype(np.uint8)]), xb=Pg - Ph)
        print('eye', e, 'closed-eye card tris', len(tris), flush=True)
    # r18 (Jade): Godot quantises vertex positions inside the mesh's BASE bounding box; blend-shape positions outside it are clamped. One transparent triangle widens the box.
    allb = np.concatenate([c_['P'] + c_['xb'] for k, c_ in cards.items() if k in (10, 11)]); lo3 = allb.min(0) - 0.01; hi3 = allb.max(0) + 0.01
    cards[99] = dict(P=np.array([[lo3[0], lo3[1], hi3[2]], [hi3[0], lo3[1], hi3[2]], [0.5 * (lo3[0] + hi3[0]), hi3[1], hi3[2]]]), uv=np.array([[0.2, 0.2], [0.8, 0.2], [0.5, 0.8]]), tri=np.array([[0, 1, 2]], np.int32), rgba=np.zeros((8, 8, 4), np.uint8), xb=np.zeros((3, 3)))
# white-ish texels on skin (sclera or background white that the fit baked into the skin: specks, tear-duct flaps) -> inpainted from their surroundings
t8 = (tex * 255).clip(0, 255).astype(np.uint8); bb_, gg_, rr_ = [t8[..., i].astype(np.float32) for i in range(3)]
wm = ((bb_ > 0.74 * rr_) & (rr_ > 150)).astype(np.uint8); wm[int(0.80 * H):] = 0; wm = cv2.dilate(wm, np.ones((5, 5), np.uint8))
print('despeckle texels', int(wm.sum()), flush=True); cv2.imwrite(f'{W15}/build/{TAG}_despeckle_mask.jpg', cv2.resize(wm * 255, (1024, 1024)))
t8 = cv2.inpaint(t8, wm, 5, cv2.INPAINT_TELEA); tex = t8.astype(np.float32) / 255.0
cv2.imwrite(pt, t8)
# pack cards
Hc = max(c_['rgba'].shape[0] for c_ in cards.values()); Wc = max(c_['rgba'].shape[1] for c_ in cards.values()); atlas = np.zeros((Hc, Wc * len(cards), 4), np.uint8); Vs = []; Ts = []; UVs = []; XB = []; FOL = []; NRM = []; o = 0
skinv = np.unique(b['tri'][S.tri_inner.cpu().numpy() < 0.5]); Vnp = st['Vb']
for i, (e, c_) in enumerate(cards.items()):
    h_, w_ = c_['rgba'].shape[:2]; atlas[:h_, i * Wc:i * Wc + w_] = c_['rgba']; used = np.unique(c_['tri']); remap = -np.ones(len(c_['P']), np.int64); remap[used] = np.arange(len(used))
    uvp = c_['uv'][used].copy(); uvp[:, 0] = (i * Wc + uvp[:, 0] * w_) / (Wc * len(cards)); uvp[:, 1] = 1 - ((1 - uvp[:, 1]) * h_) / Hc; uvp[:, 0] = np.clip(uvp[:, 0], 0, 0.9995) + c_.get('kind', 0); NRM.append(np.tile(c_.get('n', np.array([0.0, 0.0, 1.0]))[None], (len(used), 1)))
    Vs.append(c_['P'][used]); UVs.append(uvp); Ts.append(remap[c_['tri']] + o); o += len(used); XB.append(c_['xb'][used] if 'xb' in c_ else np.zeros((len(used), 3))); FOL.append(np.full(len(used), 0.0 if 'xb' in c_ else 1.0))
LV = np.concatenate(Vs); LT = np.concatenate(Ts).astype(np.int32); LUV = np.concatenate(UVs)
# the cards follow the LID RIM only (2 nearest rim vertices, 2 repeated): in a blink the band and lashes ride down with the lid edge as a piece instead of stretching over the unfolding lid
mats_ = list(b['mats']); bagv = np.unique(b['tri'][b['tri_mat'] == mats_.index('MH_EyeBag')]); cand = np.intersect1d(bagv, skinv)
D_ = np.linalg.norm(LV[:, None] - Vnp[cand][None], axis=2); oi = np.argsort(D_, axis=1)[:, :2]; oi = np.concatenate([oi, oi], 1); FI = cand[oi]; FW = 1 / (np.take_along_axis(D_, oi, 1) + 1e-4); FW /= FW.sum(1, keepdims=True)
cv2.imwrite(f'{W15}/build/{TAG}_lash.png', atlas); np.savez(f'{W15}/build/{TAG}_lash.npz', V=LV, tri=LT, uv=LUV, fi=FI, fw=FW, xb=np.concatenate(XB), follow=np.concatenate(FOL), nrm=np.concatenate(NRM))
print('EYEPAINT', TAG, 'card verts', len(LV), 'tris', len(LT), 'atlas', atlas.shape)
