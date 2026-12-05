# eyeauth.py TAG : r2 fully authored eyeball texture (replaces the fitted one, which had a ghost second iris, lash bands and skin baked in).
# Each half of the eye texture (left half = image-left eye) gets: soft white sclera darkening away from the iris; the iris + pupil + highlights resampled from the
# FRONT drawing's iris (mediapipe 468/473 centre, radius from 469-472), mapped onto the fitted iris circle (Hough on the fitted texture); drawing pixels that the
# drawn lid covers (outside the drawn opening) are taken from the mirrored lower half. Possible only after lidfit.py: the lid opening now matches the drawing, so
# no eyeball shows where the drawing has skin. Writes build/TAG_etex_final.png at 2x (2048x1024). Debug: log/eyeauth_TAG.jpg
import sys, os, cv2, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
W = '/home/jade/Documents/vibesong/work/jade_r15'; TAG = sys.argv[1]; Z = 2
src = cv2.imread(f'{W}/build/{TAG}_etex.png'); H, Wd = src.shape[:2]
ref = cv2.imread('/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2/head_front.png').astype(np.float32); lm = np.load(f'{W}/metric/ref/head_front_mp.npy')
RI = [[33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7], [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]]
hsv = cv2.cvtColor(ref.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); ns = (((hsv[..., 1] < 70) & (hsv[..., 2] > 150)) | (hsv[..., 2] < 95)).astype(np.uint8)
SCALE_IRIS = float(os.environ.get('IRISSCALE', '1.0'))
out = np.zeros((H * Z, Wd * Z, 3), np.float32); dbg = []; import eyelib20, json
CIRC = json.load(open(f'{W}/build/{TAG}_iriscal.json'))   # r20 Jade: written by gazefit.py (pupil uv + texture radius per half, drawn front iris circle)
tx_ = cv2.imread(f'{W}/build/{TAG}_tex.png').astype(np.float32); lt_ = tx_.sum(2) / 3; SKIN = np.median(tx_[(lt_ > np.percentile(lt_, 40)) & (lt_ < np.percentile(lt_, 90)) & (tx_[..., 2] > tx_[..., 0] + 25)], 0)
for h, ci in ((0, 473), (1, 468)):   # r20 Jade: texture half 0 (u = .25) is the eye at x > 0 = image right
    half = src[:, h * Wd // 2:(h + 1) * Wd // 2]; g = cv2.GaussianBlur(cv2.cvtColor(half, cv2.COLOR_BGR2GRAY), (0, 0), 2)
    cx, cy, R = [np.float32(x) for x in CIRC[h]['tex']]
    R *= SCALE_IRIS
    m_ = np.zeros(ref.shape[:2], np.uint8); cv2.fillPoly(m_, [np.round(lm[RI[1 - h], :2]).astype(np.int32)], 1); od = m_ | (cv2.dilate(m_, np.ones((7, 7), np.uint8)) & ns)
    od = cv2.erode(od, np.ones((3, 3), np.uint8)).astype(np.float32)   # keep off the lid rim / lash pixels
    cd = np.array(CIRC[h]['drawn'][:2], np.float32); Rd = np.float32(CIRC[h]['drawn'][2])   # mediapipe iris radius is a touch inside the limbus
    yy, xx = np.mgrid[0:H * Z, 0:Wd * Z // 2].astype(np.float32); dx = (xx + 0.5) / Z - 0.5 - cx; dy = (yy + 0.5) / Z - 0.5 - cy; r = np.sqrt(dx ** 2 + dy ** 2) / R
    sx = cd[0] + dx / R * Rd; sy = cd[1] + dy / R * Rd; sym = cd[1] - np.abs(dy) / R * Rd * np.sign(dy) * -1   # mirrored (lower half) sample
    sym = cd[1] + np.abs(dy) / R * Rd
    syu = cd[1] - np.abs(dy) / R * Rd; col = cv2.remap(ref, sx, sy, cv2.INTER_CUBIC); vis = cv2.remap(od, sx, sy, cv2.INTER_LINEAR)[..., None]
    cd_ = cv2.remap(ref, sx, sym, cv2.INTER_CUBIC); vd = cv2.remap(od, sx, sym, cv2.INTER_LINEAR)[..., None]; cu_ = cv2.remap(ref, sx, syu, cv2.INTER_CUBIC); vu = cv2.remap(od, sx, syu, cv2.INTER_LINEAR)[..., None]
    colm = np.where(vd >= vu, cd_, cu_)   # the mirror image (about the horizontal through the centre) that the drawn lids do not cover
    iris = col * vis + colm * (1 - vis)
    # radial colour profile from clearly visible drawn iris pixels (highlights excluded): used for the limbus ring and wherever neither sample is visible
    rs_ = np.linspace(0, 1.1, 45); prof = np.zeros((len(rs_), 3), np.float32); ang = np.linspace(0, 2 * np.pi, 180, endpoint=False)
    for k_, rr_ in enumerate(rs_):
        px_ = cd[0] + rr_ * Rd * np.cos(ang); py_ = cd[1] + rr_ * Rd * np.sin(ang); ok_ = cv2.remap(od, px_.astype(np.float32)[None], py_.astype(np.float32)[None], cv2.INTER_LINEAR)[0] > 0.95
        cc_ = cv2.remap(ref, px_.astype(np.float32)[None], py_.astype(np.float32)[None], cv2.INTER_LINEAR)[0]; lu_ = cc_.sum(1)
        sel_ = ok_ & (lu_ <= np.percentile(lu_[ok_], 85)) if ok_.sum() > 8 else np.ones_like(ok_)
        prof[k_] = np.median(cc_[sel_], 0)
    pr_img = prof[np.clip(np.round(r / 1.1 * (len(rs_) - 1)), 0, len(rs_) - 1).astype(int)]
    vbest = np.maximum(vis, np.maximum(vd, vu)); wr = np.clip((r - 0.80) / 0.12, 0, 1)[..., None]
    iris = (iris * vbest + pr_img * (1 - vbest)) * (1 - wr) + pr_img * wr
    iris = iris * float(os.environ.get('IRISGAIN', '1.0'))
    yh, xh = np.mgrid[0:H, 0:Wd // 2].astype(np.float32); rh = np.sqrt((xh - cx) ** 2 + (yh - cy) ** 2) / R; lh = half.astype(np.float32).sum(2) / 3
    ring = (rh > 1.25) & (rh < 2.0) ; scl0 = np.percentile(half[ring].astype(np.float32), float(os.environ.get('SCLPCT', '95')), axis=0)   # the fit's own de-lit sclera colour
    skin_far = SKIN   # the face skin colour: the oversized stylised eyeball's back pokes through the temple skin in 3/4 views; there it must read as skin
    if os.environ.get('SCLDRAWN', '1') == '1':   # sclera colour straight from the drawing's pale opening pixels (the eye shader renders texture ~1:1 near the front)
        pale = (od > 0) & (hsv[..., 1] < 70) & (hsv[..., 2] > 150); scl0 = np.median(ref[pale], 0) * float(os.environ.get('SCLGAIN', '1.0'))
    t = np.clip((r - 1.6) / 1.6, 0, 1)[..., None]; scl1 = scl0 * np.array([0.90, 0.92, 0.96], np.float32); sclera = scl0 * (1 - t) + scl1 * t
    sclera = sclera * (1 - float(os.environ.get('LIDSHADE', '0.16')) * np.clip((-dy / R - 0.35) / 0.9, 0, 1)[..., None])   # lid shadow over the upper sclera, as drawn
    tf = np.clip((r - 2.6) / 0.8, 0, 1)[..., None]; sclera = sclera * (1 - tf) + skin_far * tf   # far from the iris: the fit's hidden-eyeball colour (where the eyeball pokes through at the temple it reads as skin)
    a = np.clip((1.04 - r) / 0.08, 0, 1)[..., None]; a = a * a * (3 - 2 * a)
    out[:, h * Wd * Z // 2:(h + 1) * Wd * Z // 2] = iris * a + sclera * (1 - a)
    print('EYEAUTH', TAG, 'half', h, 'sclera', scl0.round(0), 'far', skin_far.round(0), 'fitted iris centre %.1f,%.1f R %.1f' % (cx, cy, R), 'drawn centre', cd.round(1), 'R %.1f' % Rd, flush=True)
o8 = np.clip(out, 0, 255).astype(np.uint8); cv2.imwrite(f'{W}/build/{TAG}_etex_final.png', o8)
cv2.imwrite(f'{W}/log/eyeauth_{TAG}.jpg', np.hstack([cv2.resize(src, (1024, 512)), cv2.resize(o8, (1024, 512))]))
