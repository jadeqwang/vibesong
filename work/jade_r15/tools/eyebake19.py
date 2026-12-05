# eyebake19.py TAG : r19 clean eyeball for the sphere eyes (run after export_fit.py, before eyepaint.py).
#  1 the front drawing's eye is split into (a) an OCCLUSION layer = the soft lid shadow over the eyeball (alpha a, one shadow colour Cs; D = a Cs + (1-a) U), which stays
#    with the lids (eyepaint.py puts it on the rim card: build/TAG_occ.npz), and (b) the un-shadowed eyeball U: flat sclera white + the drawn iris with its highlights.
#  2 U is baked onto the sphere at the front gaze -> build/TAG_etex_final.png (2048x1024); iris texels the lid hides are point-mirrored through the iris centre.
#  3 the gaze of every other view (and of the expression shots) is re-solved for the new pivot: iris-mask IoU against the drawing, grid search then refine.
import sys, os, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; fp = f'{W15}/build/{TAG}_fit.npz'; st = dict(np.load(fp)); S = Scene(f'{W15}/build/r13d_base.npz'); EW, EH = 2048, 1024
ec = T(st['ec']); es = T(st['es']); etri = S.etri.long(); nE = len(etri)
def cam_of(v, st_=st):
    p = T(st_['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); return dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T(st_['camt_' + v]) + p[4] * B[0] + p[5] * B[1])
def lum(im): return im.astype(np.float32) @ np.array([0.114, 0.587, 0.299], np.float32)
def analyse(v, shot_cam=None):
    """per eye: opening mask, sclera white W, iris circle (cx, cy, r) in reference pixels, dark-iris mask"""
    t = target(v); clean = defreckle(t['raw'], t['masks'])[0]; L = lum(clean); n, lab = cv2.connectedComponents(t['eye_in'].astype(np.uint8)); cam = shot_cam or cam_of(v); out = {}
    _, pe, _ = project(ec, cam, 1024); pe = pe.cpu().numpy()
    for i in range(2):
        ys, xs = np.nonzero(lab > 0)
        if len(xs) == 0: continue
        k = np.argmin((xs - pe[i, 0]) ** 2 + (ys - pe[i, 1]) ** 2)
        if (xs[k] - pe[i, 0]) ** 2 + (ys[k] - pe[i, 1]) ** 2 > 45 ** 2: continue
        op = lab == lab[ys[k], xs[k]]; W = np.median(clean[op][L[op] >= np.percentile(L[op], 85)], 0).astype(np.float32); lw = float(lum(W[None])[0])
        dark = op & (L < 0.38 * lw); dark = cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
        nn, l2, stt, _ = cv2.connectedComponentsWithStats(dark)
        if nn < 2: continue
        dark = l2 == 1 + np.argmax(stt[1:, cv2.CC_STAT_AREA]); 
        # limbus points: dark pixels with bright sclera 3 px outwards (left / right / below), circle by least squares with trimming
        br = (L > 0.55 * lw) & op; pts = []
        for dx, dy in ((-3, 0), (3, 0), (0, 3), (-2, 2), (2, 2)): pts.append(np.argwhere(dark & np.roll(br, (-dy, -dx), (0, 1))))
        pts = np.concatenate(pts)[:, ::-1].astype(np.float64)
        if len(pts) < 12: cy_, cx_ = np.argwhere(dark).mean(0); r_ = np.sqrt(dark.sum() / np.pi); out[i] = dict(op=op, W=W, c=(cx_, cy_, r_), dark=dark, clean=clean); continue
        for _ in range(3):
            x = np.linalg.lstsq(np.c_[2 * pts, np.ones(len(pts))], (pts ** 2).sum(1), rcond=None)[0]; r_ = np.sqrt(x[2] + x[0] ** 2 + x[1] ** 2); e_ = np.abs(np.linalg.norm(pts - x[:2], axis=1) - r_); pts = pts[e_ <= max(1.0, np.percentile(e_, 85))]
        # the least-squares circle follows the dark core and sits low (the lid hides the top). Refine: the circle whose rim has the strongest dark-inside / bright-outside
        # luminance step along the sides and the bottom (mean over the best 60 % of the arc: lids and lashes cover parts of it)
        Lb = cv2.GaussianBlur(L, (0, 0), 1.2); th = np.radians(np.arange(-35, 216, 5)); ct, sn = np.cos(th), np.sin(th); best = (-1e9, x[0], x[1], r_)
        def smp(X, Y): return Lb[np.clip(np.round(Y).astype(int), 0, 1023), np.clip(np.round(X).astype(int), 0, 1023)]
        for cy_ in x[1] + np.arange(-8, 4.1, 1.0):
            for cx_ in x[0] + np.arange(-4, 4.1, 1.0):
                for rr_ in np.arange(r_ * 0.95, r_ * 1.5, 0.5):
                    g_ = np.sort(smp(cx_ + (rr_ + 2) * ct, cy_ + (rr_ + 2) * sn) - smp(cx_ + (rr_ - 2) * ct, cy_ + (rr_ - 2) * sn)); sc_ = g_[int(0.4 * len(g_)):].mean()
                    if sc_ > best[0]: best = (sc_, cx_, cy_, rr_)
        x = np.array([best[1], best[2], 0.0]); r_ = best[3]
        out[i] = dict(op=op, W=W, c=(float(x[0]), float(x[1]), float(r_)), dark=dark, clean=clean)
    return out
# ---------- 1 occlusion layer + un-shadowed drawing (front view)
v = 'head_front'; cam = cam_of(v); an = analyse(v); A_occ = np.zeros((1024, 1024), np.float32); BAND = np.zeros((1024, 1024), np.float32); CS = np.zeros((1024, 1024, 3), np.float32); U = np.zeros((1024, 1024, 3), np.float32); yy, xx = np.mgrid[0:1024, 0:1024]; info = {}
for i, a in an.items():
    op, W, (cx, cy, r), clean = a['op'], a['W'], a['c'], a['clean'].astype(np.float32); rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2); scl = op & (rr > 1.08 * r)
    dif = (W[None] - clean[scl]); wgt = dif.sum(1).clip(0, None); dirv = (dif * wgt[:, None]).sum(0) / max(wgt.sum(), 1e-6); dirv = dirv / max(float(lum(dirv[None])[0]), 1e-6)   # shadow tint, unit luminance drop
    lw = float(lum(W[None])[0]); Cs = (W - dirv * 0.70 * lw).clip(0, 255); den = W - Cs
    al = ((W[None, None] - clean) * den[None, None]).sum(-1) / (den ** 2).sum(); al = np.clip(al, 0, 0.92)
    # over the iris (and under the lid edge) the shadow is a function of the distance to the lid edge, read off the sclera beside the iris: upper and lower lid apart
    opd = cv2.dilate(op.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0; dist = cv2.distanceTransform(op.astype(np.uint8), cv2.DIST_L2, 5); sc2 = op & (rr > 1.30 * r)
    ys_, xs_ = np.nonzero(op); top = np.full(1024, -1.0); bot = np.full(1024, -1.0)
    for x_ in np.unique(xs_): col_ = ys_[xs_ == x_]; top[x_] = col_.min(); bot[x_] = col_.max()
    dtop = np.clip(yy - top[None, :], 0, None); dbot = np.clip(bot[None, :] - yy, 0, None); upper = dtop < dbot
    def prof(sel, dd):
        pr = np.zeros(40, np.float32)
        for k in range(40): q_ = sel & (np.abs(dd - k) < 1.0); pr[k] = np.median(al[q_]) if q_.sum() > 3 else np.nan
        last = 0.0
        for k in range(39, -1, -1): pr[k] = last if np.isnan(pr[k]) else pr[k]; last = pr[k]
        pr = np.maximum.accumulate(pr[::-1])[::-1]; return cv2.GaussianBlur(pr[None], (0, 0), 1.0)[0]   # monotone: darkest at the lid edge
    pu = prof(sc2 & upper, dtop); pl = prof(sc2 & ~upper, dbot); par = np.maximum(pu[np.clip(dtop, 0, 39).astype(int)], pl[np.clip(dbot, 0, 39).astype(int)]) * (top[None, :] >= 0)
    par = np.where(op, par, 0.92 * opd)   # under the lid edge itself: full shadow (the card is opaque there anyway)
    # the drawn UPPER LASH BAND inside the opening (it crosses the top of the iris): per column the dark run below the lid edge; across the iris columns (where the run
    # would continue into the dark iris) its thickness is interpolated from the sclera columns either side. Opaque drawing on the card (eyepaint.py), not a shadow.
    Lc = lum(clean); cols = np.nonzero(top >= 0)[0]; Tb = np.full(1024, np.nan)
    for x_ in cols:   # lower edge of the dark lash band, measured from 12 px above the opening mask (the mask starts below most of the band), as an offset from the mask top
        if abs(x_ - cx) < 1.10 * r: continue
        y_ = int(top[x_]) - 12; e_ = y_ + 26
        while y_ < e_ and Lc[y_, x_] >= 0.42 * lw: y_ += 1
        while y_ < e_ + 8 and Lc[y_, x_] < 0.42 * lw: y_ += 1
        Tb[x_] = y_ if y_ < e_ + 8 else np.nan
    # ABSOLUTE row of the band's lower edge; across the iris columns a quadratic through the side samples (the opening mask bulges up into the band over the iris,
    # so an offset from the mask top would follow the bulge and leave an iris-shaped notch in the lash band)
    ok_ = cols[~np.isnan(Tb[cols])]; Ye = np.full(1024, -1.0)
    if len(ok_) > 6:
        pf = np.polyfit(ok_ - cx, Tb[ok_], 2); Ye[cols] = np.where(np.isnan(Tb[cols]), np.polyval(pf, cols - cx), Tb[cols]); Ye[cols] = cv2.GaussianBlur(Ye[cols][None].astype(np.float32), (0, 0), 2.5)[0]
    bandm = np.clip(Ye[None, :] - yy + 0.5, 0, 1) * (yy > top[None, :] - 14) * opd * (top[None, :] >= 0); BAND = np.maximum(BAND, cv2.GaussianBlur(bandm.astype(np.float32), (0, 0), 0.8))
    wS = np.clip((rr - 1.0 * r) / (0.06 * r), 0, 1) * op; al_f = cv2.GaussianBlur((al * wS + par * (1 - wS)).astype(np.float32), (0, 0), 1.0) * opd
    m = opd; A_occ[m] = al_f[m]; CS[m] = Cs; Ui = (clean - al_f[..., None] * Cs) / (1 - al_f[..., None]).clip(0.08); U[m] = Ui[m]
    info[i] = dict(W=W, Cs=Cs, c=(cx, cy, r)); print('eye', i, 'iris circle px', np.round([cx, cy, r], 1), 'sclera white', W.round(0), 'shadow colour', Cs.round(0), 'alpha p50/p95 on sclera %.2f %.2f' % (np.median(al[scl]), np.percentile(al[scl], 95)), flush=True)
np.savez(f'{W15}/build/{TAG}_occ.npz', a=A_occ, cs=CS, band=BAND)
# ---------- 2 bake onto the sphere at the front gaze
g0 = T(st['gaze_' + v]); Ve = S.eyes(ec, es, g0); cl = torch.cat([S.euv * 2 - 1, torch.zeros_like(S.euv[:, :1]), torch.ones_like(S.euv[:, :1])], 1); ti = torch.arange(nE * 3, device=DEV).reshape(-1, 3).int()
r2, _ = dr.rasterize(ctx(), cl[None], ti, (EH, EW)); cov = r2[0, ..., 3] > 0; P, _ = dr.interpolate(Ve[etri].reshape(-1, 3).contiguous()[None], r2, ti); P = P[0]
_, pix, _ = project(P.reshape(-1, 3), cam, 1024); pix = pix.reshape(EH, EW, 2).cpu().numpy(); B = cam_basis(cam['yaw'], cam['pitch'], cam['roll']); side = (P[..., 0] > 0).cpu().numpy(); covn = cov.cpu().numpy()
facing = (((P - torch.where(T(side)[..., None] > 0.5, ec[0], ec[1])) @ B.T)[..., 2] > 0).cpu().numpy()
etex = np.zeros((EH, EW, 3), np.float32); imask = np.zeros((EH, EW), np.float32)
for i, a in an.items():
    W, (cx, cy, r), op = info[i]['W'], info[i]['c'], a['op']; m = covn & (side == (i == 0)); px = pix[..., 0]; py = pix[..., 1]; rr = np.sqrt((px - cx) ** 2 + (py - cy) ** 2)
    ope = cv2.erode(op.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    def samp(img, X, Y): return cv2.remap(img, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_CUBIC if img.ndim == 3 else cv2.INTER_LINEAR)
    seen = (samp(ope, px, py) > 0.9) & (samp(A_occ, px, py) < 0.5) & (samp(BAND, px, py) < 0.05) & (samp(cv2.dilate(BAND, np.ones((13, 13), np.uint8)), px, py) < 0.05); col = np.minimum(samp(U, px, py), W[None, None] * 1.05)   # under a heavy lid shadow the un-shadowing blows up: those texels take the radial profile; seen2 = samp(ope, 2 * cx - px, 2 * cy - py) > 0.9; col2 = samp(U, 2 * cx - px, 2 * cy - py)
    ring = np.zeros((int(r * 1.3) + 2, 3), np.float32)   # radial colour profile from the visible lower half: last fallback
    rr_i = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2); lumU = lum(U); lw_ = float(lum(W[None])[0])
    for k in range(len(ring)):   # only pixels that are iris-dark and unshadowed: near the rim the lower half is mostly lid and sclera (they made a white crescent on the hidden top of the iris)
        sel = (np.abs(rr_i - k) < 0.7) & (yy > cy - 0.3 * r) & (ope > 0) & (lumU < 0.5 * lw_) & (A_occ < 0.3) & (BAND < 0.05); ring[k] = np.median(U[sel], 0) if sel.sum() > 4 and k <= r else (ring[k - 1] if k else 0)
    ws_ = np.clip(2 * cv2.GaussianBlur(seen.astype(np.float32), (0, 0), 5) - 1, 0, 1)[..., None] * seen[..., None]; iris_c = col * ws_ + ring[np.clip(rr, 0, len(ring) - 1).astype(int)] * (1 - ws_)   # feathered   # hidden iris texels: the radial profile (a point mirror copied the highlight)
    wI = 1 - np.clip((rr - 1.04 * r) / (0.08 * r), 0, 1); wI = wI * wI * (3 - 2 * wI); wI = wI * facing
    rad = 1 - 0.10 * np.clip((rr - 1.6 * r) / (2.0 * r), 0, 1)   # sclera a touch darker far from the iris (it only shows at extreme gaze)
    e_ = iris_c * wI[..., None] + (W[None, None] * rad[..., None]) * (1 - wI[..., None]); etex[m] = e_[m]; imask[m] = ((rr < r) & facing)[m]
imask_r = imask.copy(); etex = np.flipud(etex); imask = np.flipud(imask); covf = np.flipud(covn)
from scipy import ndimage as _ndi
_, idx_ = _ndi.distance_transform_edt(~covf, return_indices=True); etex = etex[idx_[0], idx_[1]]
cv2.imwrite(f'{W15}/build/{TAG}_etex_final.png', etex.clip(0, 255).astype(np.uint8))
# ---------- 3 gaze per view: turn the sphere so the baked iris centre lands on the drawn iris centre (circle fitted to the limbus), both eyes at once
from scipy.optimize import least_squares
Bf = cam_basis(cam['yaw'], cam['pitch'], cam['roll']); hf = float(cam['size']) / 2; Rg0 = rot_xy(g0[0], g0[1]); UL = {}; dbg = []
for i in info:
    cx, cy, r = info[i]['c']; qe = ((ec[i] - cam['target']) @ Bf.T).cpu().numpy(); dx = (cx / 512 - 1) * hf - qe[0]; dy = (1 - cy / 512) * hf - qe[1]; Rs = float(-es[i] * S.sR0[i]); dz = np.sqrt(max(Rs ** 2 - dx ** 2 - dy ** 2, 0))
    UL[i] = (T([dx, dy, dz]) @ Bf) @ Rg0   # iris centre direction in the eye's own frame (before gaze)
def solve(v_, cam_):
    an_ = analyse(v_, cam_); ks = [i for i in an_ if i in UL]
    if not ks: return None, 9.0, an_
    tg = np.array([an_[i]['c'][:2] for i in ks])
    def f(g):
        Rg = rot_xy(T(g[0]), T(g[1])); P = torch.stack([UL[i] @ Rg.T + ec[i] for i in ks]); _, px, _ = project(P, cam_, 1024); return (px.cpu().numpy() - tg).reshape(-1)
    best = None
    for y0 in (-0.5, 0.0, 0.5):
        r_ = least_squares(f, [float(g0[0]), y0], diff_step=1e-3); best = r_ if best is None or r_.cost < best.cost else best
    return best.x.astype(np.float32), float(np.sqrt((best.fun ** 2).mean())), an_
def show(v_, an_):
    im = cv2.imread(f'{R2}/{v_}.png')
    for a in an_.values(): cv2.circle(im, (int(round(a['c'][0])), int(round(a['c'][1]))), int(round(a['c'][2])), (0, 255, 0), 1)
    dbg.append(cv2.resize(im[330:480, 250:762], None, fx=2, fy=2))
show('head_front', an)
with torch.no_grad():
    for k in sorted(st):
        if not k.startswith('gaze_') or 'blink' in k or k == 'gaze_head_front': continue
        v_ = k[5:]; g, e_, an_ = solve(v_, cam_of(v_)); show(v_, an_) if 'q34_l' in v_ or 'q34_r' in v_ else None
        if 'profile' in v_: st[k] = st['gaze_head_front'].copy(); continue   # the profile eye is a drawn side card (sidecard.py); the ball behind it just looks ahead
        if g is not None and e_ < 8.0 and len(an_) == 2: print("gaze", v_, 'old', np.degrees(st[k]).round(1), 'new', np.degrees(g).round(1), 'iris centre err px %.1f' % e_, flush=True); st[k] = g
        else: print('gaze', v_, 'kept', np.degrees(st[k]).round(1), '(eyes found %d, err %.1f)' % (len(an_), e_), flush=True)
    xp = f'{W15}/build/{TAG}_expr_shots.json'
    if os.path.exists(xp):
        xs = json.load(open(xp))
        for sh in xs:
            if 'blink' in sh['name']: continue
            g, e_, an_ = solve(sh['name'], shot_to_cam(sh))
            if g is not None and e_ < 3.0 and len(an_) == 2: print('gaze', sh['name'], 'old', np.round(sh.get('gaze'), 1), 'new', np.degrees(g).round(1), 'err px %.1f' % e_, flush=True); sh['gaze'] = [float(x) for x in np.degrees(g)]
        json.dump(xs, open(xp, 'w'), indent=1)
np.savez(fp, **st)
# shots json again (export_fit wrote it with the old gaze)
sp = f'{W15}/build/{TAG}_shots.json'; shots = json.load(open(sp))
for sh in shots:
    if 'gaze_' + sh['name'] in st: sh['gaze'] = [float(x) for x in np.degrees(st['gaze_' + sh['name']])]
json.dump(shots, open(sp, 'w'), indent=1)
cv2.imwrite(f'{W15}/log/eyebake_{TAG}.jpg', np.vstack(dbg + [cv2.resize(etex.clip(0, 255).astype(np.uint8), (1024, 512)), cv2.resize(np.hstack([(A_occ * 255).astype(np.uint8)[330:480, 250:762]] * 1), (1024, 300))[..., None].repeat(3, 2)]))
print('EYEBAKE', TAG, 'done')
