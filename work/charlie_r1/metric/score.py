# Face-match scores for one (reference view, render) pair. See engine/checkpoints/jade_char_r15.md for the written bar.
#   iou      skin-silhouette IoU in the jaw band (below the lower lids to just under the chin; profiles: front half of the head), model WITHOUT hair vs reference face region
#   iou_head whole-head silhouette IoU: non-background mask of the render (WITH hair) vs non-background mask of the reference, rows y < 700 of 1024 (above the collar). Reported only, no bar
#   lm       mediapipe inner-landmark RMS between the two images, % of face height (FH = 408.34 px at reference scale)
#   contour  symmetric mean chamfer distance between dark-feature edges (lash lines, iris, brows, nostrils) inside the common face mask, % FH (truncated at 5 % FH)
#   lpips    LPIPS-alex / LPIPS-vgg on the 256 px face crop, everything outside the common face mask set to grey
#   dE       CIEDE2000 between mean colours of skin / cheeks / lips / iris / brows / sclera regions (regions from the reference)
#   cover    share of the reference face region (in the crop) that is actually compared (hair must not hide mismatches)
import sys, json, numpy as np, cv2, torch
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/metric')
from refprep import masks as cmasks
from detect import detect
from scipy.ndimage import distance_transform_edt as edt
from skimage.color import rgb2lab, deltaE_ciede2000
FH0 = 374.40625   # Max
OVAL = [10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
INNER = np.array([i for i in range(468) if i not in OVAL])
_lp = {}
def lpips_d(a, b, net):
    import lpips
    if net not in _lp: _lp[net] = lpips.LPIPS(net=net, verbose=False).to(__import__('os').environ.get('LPIPS_DEVICE','cuda'))
    f = lambda x: torch.tensor(x[..., ::-1].copy()).permute(2, 0, 1)[None].float().to(__import__('os').environ.get('LPIPS_DEVICE','cuda')) / 127.5 - 1
    with torch.no_grad(): return float(_lp[net](f(a), f(b)))
def edges(m): return m & ~cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
def chamfer(a, b, cap):
    ea, eb = edges(a), edges(b)
    if ea.sum() < 20 or eb.sum() < 20: return float('nan')
    da = np.minimum(edt(~ea), cap); db = np.minimum(edt(~eb), cap)
    return 0.5 * (db[ea].mean() + da[eb].mean())
def anchors(view, lm_ref, scale, H):
    FH = FH0 * scale
    if lm_ref is not None and 'profile' not in view:
        return float(lm_ref[[33, 133, 362, 263], 1].mean()), float(lm_ref[152, 1]), float(lm_ref[[105, 334], 1].min())
    return 404 * scale * H / 1024, 665 * scale * H / 1024, 330 * scale * H / 1024
def band_of(view, face, eye_y, chin_y, brow_y, FH):
    H, W = face.shape; band = np.zeros((H, W), bool)
    if 'profile' in view:
        band[int(brow_y - 0.05 * FH):int(chin_y + 0.10 * FH)] = True
        rows = face[int(eye_y):int(chin_y)]
        cx = np.nonzero(rows.any(0))[0]
        if 'profile_l' in view: band[:, int(cx.min() + 0.5 * FH):] = False
        else: band[:, :int(cx.max() - 0.5 * FH)] = False
    else: band[int(eye_y + 0.08 * FH):int(chin_y + 0.10 * FH)] = True
    return band
def score(ref, ren, view, lm_ref=None, lm_ren=None, ren_face_nohair=None, ren_face_vis=None, scale=1.0, dbg=None):
    """ref, ren: BGR uint8 same size. scale = px per reference px (FH = FH0*scale). ren_face_* : bool masks from the model (None -> colour segmentation of ren)"""
    FH = FH0 * scale; H, W = ref.shape[:2]
    mr = cmasks(ref); mm = cmasks(ren)
    if ren_face_nohair is None: ren_face_nohair = mm['face']
    if ren_face_vis is None: ren_face_vis = mm['face']
    if lm_ref is None: lm_ref = detect(ref)
    if lm_ren is None: lm_ren = detect(ren)
    prof = 'profile' in view
    ys, xs = np.nonzero(mr['face'])
    if lm_ref is not None and not prof:
        eye_y = float(lm_ref[[33, 133, 362, 263], 1].mean()); chin_y = float(lm_ref[152, 1]); brow_y = float(lm_ref[[105, 334], 1].min())
    else:
        eye_y, chin_y, brow_y = 404 * scale * H / 1024, 665 * scale * H / 1024, 330 * scale * H / 1024
    out = {}
    band = band_of(view, mr['face'], eye_y, chin_y, brow_y, FH)
    A = mr['face'] & band; B = ren_face_nohair & band
    out['iou'] = float((A & B).sum() / max(1, (A | B).sum()))
    nh = ~mr['other']   # corrected variant: reference hair/outfit pixels excluded (a hairless model has skin where the reference has hair in front of the face)
    out['iou_x'] = float((A & B & nh).sum() / max(1, ((A | B) & nh).sum()))
    # whole-head silhouette (reported only, no bar): everything that is not background (hair, face, ears, neck, clothes), rows above the collar (y < 700 of 1024), as in hair2/sheet.py
    top = np.zeros((H, W), bool); top[:int(round(700 * H / 1024))] = True
    HA = ~mr['bg'] & top; HB = ~mm['bg'] & top
    out['iou_head'] = float((HA & HB).sum() / max(1, (HA | HB).sum()))
    # --- landmarks
    if lm_ref is not None and lm_ren is not None and not prof:
        d = np.linalg.norm(lm_ref[INNER, :2] - lm_ren[INNER, :2], axis=1)
        out['lm'] = float(np.sqrt((d ** 2).mean()) / FH * 100); out['lm_med'] = float(np.median(d) / FH * 100)
    else: out['lm'] = None
    # --- common mask + crop
    M = cv2.erode((mr['face'] & ren_face_vis).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    y0 = int(max(0, brow_y - 0.14 * FH)); y1 = int(min(H, chin_y + 0.06 * FH))
    rows = mr['face'][y0:y1]; cx = np.nonzero(rows.any(0))[0]; x0, x1 = cx.min(), cx.max()
    s = max(y1 - y0, x1 - x0); xc = (x0 + x1) // 2; x0 = max(0, xc - s // 2); x1 = min(W, x0 + s); y1 = min(H, y0 + s)
    Mc = M.copy(); Mc[:y0] = False; Mc[y1:] = False; Mc[:, :x0] = False; Mc[:, x1:] = False
    refc = mr['face'].copy(); refc[:y0] = False; refc[y1:] = False
    out['cover'] = float(Mc.sum() / max(1, refc.sum()))
    def crop(im):
        c = im.copy(); c[~Mc] = 128
        return cv2.resize(c[y0:y1, x0:x1], (256, 256), interpolation=cv2.INTER_AREA)
    ca, cb = crop(ref), crop(ren)
    out['lpips'] = lpips_d(ca, cb, 'alex'); out['lpips_vgg'] = lpips_d(ca, cb, 'vgg')
    out['l1'] = float(np.abs(ca.astype(np.float32) - cb.astype(np.float32)).mean() / 255 * 100)
    # --- feature contours
    Me = cv2.erode(Mc.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    out['contour'] = float(chamfer(mr['dark'] & Me, mm['dark'] & Me, 0.05 * FH) / FH * 100)
    # Max: lips compared only inside a box round the reference mouth (his loose lips colour rule also catches the reddish inner ear)
    Ml = Me.copy()
    if lm_ref is not None:
        _mx = lm_ref[[61, 291, 0, 17], :2] * (ren.shape[0] / 1024) if lm_ref.max() > 0 else None
        Ml[:] = False; _x0, _y0 = (_mx.min(0) - 0.08 * FH).astype(int); _x1, _y1 = (_mx.max(0) + 0.08 * FH).astype(int); Ml[max(0, _y0):_y1, max(0, _x0):_x1] = True; Ml &= Me
    out['lips_contour'] = float(chamfer(mr['lips'] & Ml, mm['lips'] & Ml, 0.05 * FH) / FH * 100)
    # --- colour per region (regions defined on the reference, same pixels sampled in both)
    la = rgb2lab(ref[..., ::-1] / 255.0); lb = rgb2lab(ren[..., ::-1] / 255.0)
    reg = {}
    feat = cv2.dilate((mr['dark'] | mr['sclera'] | mr['lips']).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
    reg['skin'] = Me & ~feat
    if lm_ref is not None and not prof:
        ck = np.zeros((H, W), np.uint8)
        for i in (205, 425): cv2.circle(ck, (int(lm_ref[i, 0]), int(lm_ref[i, 1])), int(0.07 * FH), 1, -1)
        reg['cheeks'] = ck.astype(bool) & Me & ~feat
    eyebox = np.zeros((H, W), bool); eyebox[int(eye_y - 0.12 * FH):int(eye_y + 0.12 * FH)] = True
    reg['lips'] = mr['lips'] & Ml
    reg['iris'] = mr['dark'] & Me & eyebox & cv2.dilate(mr['sclera'].astype(np.uint8), np.ones((31, 31), np.uint8)).astype(bool)
    reg['sclera'] = mr['sclera'] & Me & eyebox
    bb = np.zeros((H, W), bool); bb[int(brow_y - 0.06 * FH):int(eye_y - 0.10 * FH)] = True
    reg['brows'] = mr['dark'] & Me & bb
    out['dE'] = {}
    for k, m in reg.items():
        if m.sum() < 30: out['dE'][k] = None; continue
        out['dE'][k] = float(deltaE_ciede2000(la[m].mean(0), lb[m].mean(0)))
    # per-pixel skin dE (shading pattern, not just the mean)
    m = reg['skin']; out['dE_skin_px'] = float(np.median(deltaE_ciede2000(la[m], lb[m]))) if m.sum() > 30 else None
    if dbg:
        e = np.zeros((H, W, 3), np.uint8); e[..., 2] = edges(mr['dark'] & Me) * 255; e[..., 1] = edges(mm['dark'] & Me) * 255
        e[edges(A)] = (255, 0, 255); e[edges(B)] = (255, 255, 0)
        cv2.imwrite(dbg, np.hstack([cv2.resize(ref[y0:y1, x0:x1], (384, 384)), cv2.resize(ren[y0:y1, x0:x1], (384, 384)), cv2.resize(ca, (384, 384)), cv2.resize(cb, (384, 384)), cv2.resize(e[y0:y1, x0:x1], (384, 384))]))
    out['crop'] = [int(x0), int(y0), int(x1), int(y1)]
    return out
def fmt(o):
    de = o['dE']; f = lambda x: '  - ' if x is None else f'{x:4.1f}'
    return (f"iou {o['iou']:.3f}/{o['iou_x']:.3f} head {o['iou_head']:.3f} lm {f(o['lm'])}% contour {o['contour']:.2f}% lips {o['lips_contour']:.2f}% lpips {o['lpips']:.3f} vgg {o['lpips_vgg']:.3f} "
            f"dE skin {f(de.get('skin'))} cheek {f(de.get('cheeks'))} lips {f(de.get('lips'))} iris {f(de.get('iris'))} brows {f(de.get('brows'))} sclera {f(de.get('sclera'))} px {f(o['dE_skin_px'])} cover {o['cover']:.2f}")
