# eyeauth20.py TAG : r20 (Jade) authored eyeball texture by PROJECTION. (Max's eyeauth maps the drawn iris linearly onto a circle in the eye texture; Jade's stylised iris spans
# ~45 deg of a non-spherical MakeHuman eyeball, so the fitted iris is neither a circle nor centred where a linear map puts it: ghost arcs + cat-slit irises in 3/4.)
# 1 a CLEAN front eye image is synthesised in drawing space per eye: full iris disc (drawing pixels where the drawn opening shows them; where the lids/lashes cover it, the mirror
#   image about the horizontal through the centre, else the radial colour profile), on plain sclera (the drawing's median sclera colour, slightly shaded towards the upper lid).
# 2 every eye-texture texel is rasterised in uv space with its 3D position on the eyeball (front camera, fitted front gaze) and samples that clean image; texels facing away
#   from the front camera get sclera, fading to skin colour at the back.
# Writes build/TAG_etex_final.png (2048x1024). Debug log/eyeauth20_TAG.jpg. Env: IRISR (1.0 scale of the detected limbus radius), LIDSHADE (.12), EDGE (px, 1.6 limbus softness).
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr, eyelib20
TAG = sys.argv[1]; st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); v = 'head_front'; Z = 4; HT, WT = 1024, 2048
raw = target(v)['raw']; ref = raw.astype(np.float32); lm = np.load(f'{W15}/metric/ref/{v}_mp.npy'); DI = eyelib20.drawn_iris(raw, lm)
RI = [[33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7], [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]]
hsv = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV).astype(np.float32); ns = (((hsv[..., 1] < 70) & (hsv[..., 2] > 150)) | (hsv[..., 2] < 95)).astype(np.uint8)
clean = np.zeros((1024 * Z, 1024 * Z, 3), np.float32); cmask = np.zeros((1024 * Z, 1024 * Z), np.float32); dbg = []
SC = float(os.environ.get('IRISR', '1.0')); LS = float(os.environ.get('LIDSHADE', '0.12')); EDGE = float(os.environ.get('EDGE', '1.6'))
for i in range(2):   # image-left, image-right
    cx, cy, r = [np.float32(q) for q in DI[i]]; r = np.float32(r * SC); m_ = np.zeros(raw.shape[:2], np.uint8); cv2.fillPoly(m_, [np.round(lm[RI[i], :2]).astype(np.int32)], 1); od = m_ | (cv2.dilate(m_, np.ones((7, 7), np.uint8)) & ns)
    n_, lab = cv2.connectedComponents(od); od = (lab == lab[int(lm[RI[i], 1].mean()), int(lm[RI[i], 0].mean())]).astype(np.uint8); odv = cv2.erode(od, np.ones((5, 5), np.uint8)).astype(np.float32)
    if os.environ.get('E28_VIS'): odv = cv2.GaussianBlur(cv2.erode(od, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(os.environ['E28_VIS']) + 1,) * 2)).astype(np.float32), (0, 0), float(os.environ.get('E28_VISSOFT', '1.2')))   # r25 eyes: keep the drawn lid line / contact shadow out of the iris (dark chord inside the lower limbus = 'second iris ring')   # clearly visible part of the opening (off the lash line)
    pale = (od > 0) & (hsv[..., 1] < 70) & (hsv[..., 2] > 150); scl0 = np.median(ref[pale], 0)
    x0 = int(cx - 3.4 * r); x1 = int(cx + 3.4 * r); y0 = int(cy - 2.6 * r); y1 = int(cy + 2.6 * r); yy, xx = np.mgrid[y0 * Z:y1 * Z, x0 * Z:x1 * Z].astype(np.float32); X = (xx + 0.5) / Z - 0.5; Y = (yy + 0.5) / Z - 0.5
    dx = X - cx; dy = Y - cy; rr = np.sqrt(dx ** 2 + dy ** 2) / r; Ym = (cy + np.abs(dy)).astype(np.float32); dx = dx.astype(np.float32); dy = dy.astype(np.float32); rr = rr.astype(np.float32)   # mirror: the lower half is the uncovered one
    col = cv2.remap(ref, X, Y, cv2.INTER_CUBIC); vis = cv2.remap(odv, X, Y, cv2.INTER_LINEAR)[..., None]; colm = cv2.remap(ref, X, Ym, cv2.INTER_CUBIC); vm = cv2.remap(odv, X, Ym, cv2.INTER_LINEAR)[..., None]
    rs_ = np.linspace(0, 1.1, 45); prof = np.zeros((len(rs_), 3), np.float32); ang = np.linspace(0, 2 * np.pi, 180, endpoint=False)
    for k_, q_ in enumerate(rs_):
        px_ = (cx + q_ * r * np.cos(ang)).astype(np.float32)[None]; py_ = (cy + q_ * r * np.sin(ang)).astype(np.float32)[None]; ok_ = cv2.remap(odv, px_, py_, cv2.INTER_LINEAR)[0] > 0.95; cc_ = cv2.remap(ref, px_, py_, cv2.INTER_LINEAR)[0]; lu_ = cc_.sum(1)
        sel_ = ok_ & (lu_ <= np.percentile(lu_[ok_], 85)) if ok_.sum() > 8 else np.ones_like(ok_); prof[k_] = np.median(cc_[sel_], 0)
    pim = prof[np.clip(np.round(rr / 1.1 * (len(rs_) - 1)), 0, len(rs_) - 1).astype(int)]
    iris = col * vis + (colm * vm + pim * (1 - vm)) * (1 - vis)
    if os.environ.get('E28_VIS'):   # r25 eyes: hidden iris texels are interpolated along the ANGLE at the same radius between the visible texels (the drawn iris is lit, not radially symmetric: the radial profile left a pale crescent); the upper half then mirrors the filled lower half
        _c28 = (float((cx + 0.5) * Z - 0.5 - x0 * Z), float((cy + 0.5) * Z - 0.5 - y0 * Z)); _R28 = int(1.15 * r * Z); _A28 = 720; _fl = cv2.WARP_POLAR_LINEAR | cv2.INTER_LINEAR
        _pc = cv2.warpPolar(col, (_R28, _A28), _c28, _R28, _fl); _pv = cv2.warpPolar(vis[..., 0], (_R28, _A28), _c28, _R28, _fl) > 0.9; _pv[:, :8] = True
        _pf = _pc.copy(); _aa = np.arange(_A28)
        for _k in range(8, _R28):   # same radius, linear in angle between the visible ends (keeps the dark limbus ring and the stroma gradient; a radial fill smeared stroma over the ring)
            _m = _pv[:, _k]
            if _m.all() or _m.sum() < 8: continue
            _xa = np.concatenate([_aa[_m] - _A28, _aa[_m], _aa[_m] + _A28])
            for _c in range(3): _pf[~_m, _k, _c] = np.interp(_aa[~_m], _xa, np.tile(_pc[_m, _k, _c], 3))
        _cf = cv2.warpPolar(_pf, (col.shape[1], col.shape[0]), _c28, _R28, _fl | cv2.WARP_INVERSE_MAP); _base = col * vis + _cf * (1 - vis)
        _bm = cv2.remap(_base, ((X + 0.5) * Z - 0.5 - x0 * Z).astype(np.float32), ((Ym + 0.5) * Z - 0.5 - y0 * Z).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        iris = np.where((dy < 0)[..., None], col * vis + _bm * (1 - vis), _base)
    wr = np.clip((rr - 0.86) / 0.10, 0, 1)[..., None]; iris = iris * (1 - wr) + pim * wr   # the limbus ring itself from the radial profile (clean edge)
    scl = scl0[None, None] * (1 - LS * np.clip((-dy / r - 0.2) / 1.0, 0, 1))[..., None]; a = np.clip((1.0 - rr) * r / EDGE + 0.5, 0, 1)[..., None]; a = a * a * (3 - 2 * a)
    eyeim = iris * a + scl * (1 - a)
    if os.environ.get('SKINOUT'):   # variant B (no lid sculpt): outside the drawn opening the eyeball carries CLEAN skin (drawing with lashes/strands inpainted), as the fit did, so a poking eyeball reads as skin
        g_ = cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY).astype(np.float32); sk_ = cv2.GaussianBlur(cv2.morphologyEx(g_, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27))), (0, 0), 4)
        bad_ = (((sk_ - g_) / (sk_ + 1e-3) > 0.08).astype(np.uint8) | cv2.dilate(od, np.ones((9, 9), np.uint8))); bad_[:y0] = 0; bad_[y1:] = 0; bad_[:, :x0] = 0; bad_[:, x1:] = 0
        skin_ = cv2.GaussianBlur(cv2.inpaint(raw, cv2.dilate(bad_, np.ones((5, 5), np.uint8)), 7, cv2.INPAINT_TELEA), (0, 0), 1.5).astype(np.float32)
        ins = cv2.GaussianBlur(cv2.dilate(od, np.ones((2 * int(os.environ.get('SKINGROW', '8')) + 1,) * 2, np.uint8)).astype(np.float32), (0, 0), 1.2)
        insz = cv2.remap(ins, X, Y, cv2.INTER_LINEAR)[..., None]; eyeim = eyeim * insz + cv2.remap(skin_, X, Y, cv2.INTER_LINEAR) * (1 - insz)
    clean[y0 * Z:y1 * Z, x0 * Z:x1 * Z] = eyeim; cmask[y0 * Z:y1 * Z, x0 * Z:x1 * Z] = 1; dbg.append(cv2.resize(np.clip(clean[y0 * Z:y1 * Z, x0 * Z:x1 * Z], 0, 255).astype(np.uint8), (416, 352)))
    print('EYEAUTH20', TAG, 'image eye', i, 'limbus', np.round([cx, cy, r], 1), 'sclera', scl0.round(0), flush=True)
SCL = np.median(ref[(hsv[..., 1] < 70) & (hsv[..., 2] > 150) & (np.abs(np.arange(1024)[:, None] - DI[0][1]) < 22) & (np.abs(np.arange(1024)[None] - 512) < 260)], 0)   # sclera of both eyes
tx_ = cv2.imread(f'{W15}/build/{TAG}_tex.png').astype(np.float32); lt_ = tx_.sum(2) / 3; SKIN = np.median(tx_[(lt_ > np.percentile(lt_, 40)) & (lt_ < np.percentile(lt_, 90)) & (tx_[..., 2] > tx_[..., 0] + 25)], 0)
# 2 projection
p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
Ve = S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + v])); etr = S.etri.long(); nE = len(etr); euv = S.euv.reshape(nE, 3, 2); side = S.eye_side > 0.5
ecen = torch.stack([Ve[side].mean(0), Ve[~side].mean(0)]); cen = torch.where(side[:, None], ecen[0][None], ecen[1][None]); rad = (Ve - cen).norm(dim=1); rmax = float(rad.max())
cl = torch.cat([euv.reshape(-1, 2) * 2 - 1, (1 - rad[etr].reshape(-1, 1) / rmax) * 0.9, torch.ones(nE * 3, 1, device=DEV)], 1); ti = torch.arange(nE * 3, device=DEV).reshape(-1, 3).int()   # outermost layer wins the depth test
rast, _ = dr.rasterize(ctx(), cl[None], ti, (HT, WT)); cov = (rast[0, ..., 3] > 0).cpu().numpy(); P, _ = dr.interpolate(Ve[etr].reshape(-1, 3).contiguous()[None], rast, ti); C, _ = dr.interpolate(cen[etr].reshape(-1, 3).contiguous()[None], rast, ti)
P = P[0]; nrm = F.normalize(P - C[0], dim=-1); facing = (nrm @ B[2]).cpu().numpy(); _, px, _ = project(P.reshape(-1, 3), cam, 1024); px = px.cpu().numpy().reshape(HT, WT, -1)
mx = ((px[..., 0] + 0.5) * Z - 0.5).astype(np.float32); my = ((px[..., 1] + 0.5) * Z - 0.5).astype(np.float32); smp = cv2.remap(clean, mx, my, cv2.INTER_LINEAR); inm = cv2.remap(cmask, mx, my, cv2.INTER_LINEAR)
w = (np.clip((facing - 0.12) / 0.2, 0, 1) * inm)[..., None]; back = np.clip((0.0 - facing) / 0.5, 0, 1)[..., None]; base = SCL[None, None] * (1 - back) + SKIN[None, None] * back
if os.environ.get('SKINOUT'): base = np.broadcast_to(SKIN[None, None], base.shape).copy()   # variant B: anything not covered by the clean front image reads as skin
out = (smp * w + base * (1 - w))[::-1]   # file row 0 = top (checked: highlight up, like the fitted texture)
out[~cov[::-1]] = SCL; o8 = np.clip(out, 0, 255).astype(np.uint8); cv2.imwrite(f'{W15}/build/{TAG}_etex_final.png', o8)
src = cv2.imread(f'{W15}/build/{TAG}_etex.png'); cv2.imwrite(f'{W15}/log/eyeauth20_{TAG}.jpg', np.vstack([np.hstack([cv2.resize(src, (1024, 512)), cv2.resize(o8, (1024, 512))]), np.hstack(dbg + [np.zeros((352, 2048 - 832, 3), np.uint8)])]))
print('EYEAUTH20', TAG, 'done; sclera', SCL.round(0), 'skin', SKIN.round(0))
