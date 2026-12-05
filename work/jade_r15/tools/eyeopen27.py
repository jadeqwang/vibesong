# eyeopen27.py : r24 eyes. The 'drawn opening' used by lidfit (front lid sculpt target) and the eye-card holes was the 16-point mediapipe eye contour grown 3 px onto
# sclera / dark pixels: a POLYGON that cuts the drawn iris ~3 px (1.3 mm) above its bottom, so the mesh lower lid was sculpted 1-1.4 mm too high and straight-edged across
# the lower iris (cards-hidden probe tmp/r27_eyes/probe_q10b.jpg; log/lidfit_q10.png) and the card had to show its own drawn iris bottom under the eyeball's = jagged double rim.
# improve(): add the LOWER half of the drawn limbus ellipse (eyelimb24: dark-iris boundary) to the opening and smooth the outline. grow = extra px on the lower half only
# (mesh lid a touch outside the drawn lid: the card's drawn lid line then makes the visible edge).
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
def improve(full, raw, lm, grow=0.0, inn=0.0, smooth=7):
    import eyelimb24
    out = (full > 0).astype(np.uint8); yy, xx = np.mgrid[0:raw.shape[0], 0:raw.shape[1]].astype(np.float32)
    try: els = eyelimb24.limbus(raw, lm)
    except Exception as e: print('EYEOPEN27 limbus failed', e); return out
    add = np.zeros_like(out)
    for (cx, cy, rx, ry) in els:
        if not (4 < rx < 60 and 4 < ry < 60): continue
        e = (((xx - cx) / (rx - inn + grow)) ** 2 + ((yy - cy) / (ry - inn + grow)) ** 2 < 1.0) & (yy > cy)
        if (e & (cv2.dilate(out, np.ones((15, 15), np.uint8)) > 0)).sum() < 0.5 * e.sum(): continue   # ellipse not at this opening: skip
        add |= e.astype(np.uint8)
    if grow > 0:   # lower half of the whole opening out by 'grow' px (below the mean row of each component)
        n, lab = cv2.connectedComponents(out); k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(np.ceil(grow)) + 1,) * 2); dil = cv2.dilate(out, k)
        for i in range(1, n):
            ys = np.nonzero(lab == i)[0]
            if len(ys) < 50: continue
            add |= (dil & (cv2.dilate((lab == i).astype(np.uint8), k)) & (yy > ys.mean() + 2)).astype(np.uint8)
    res = out | add
    if smooth > 1:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (smooth, smooth)); sm = cv2.morphologyEx(cv2.morphologyEx(res, cv2.MORPH_CLOSE, k), cv2.MORPH_OPEN, k)
        res = np.where(yy > np.nonzero(res)[0].mean() if res.any() else False, sm, res).astype(np.uint8) | out   # smooth the lower outline only; never lose the original opening
    return res
if __name__ == '__main__':   # eyeopen27.py OUT.jpg : overlay per view (green old opening, yellow improved), x6 crops of both eyes
    from fitlib import target, W15
    rows = []
    for v in ('head_front', 'head_q34_l', 'head_q34_r'):
        raw = target(v)['raw']; lm = np.load(f'{W15}/metric/ref/{v}_mp.npy'); hsv = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV).astype(np.float32); ns = (((hsv[..., 1] < 70) & (hsv[..., 2] > 150)) | (hsv[..., 2] < 95)).astype(np.uint8); r = []
        for ids in ([33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7], [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]):
            m = np.zeros(raw.shape[:2], np.uint8); cv2.fillPoly(m, [np.round(lm[ids, :2]).astype(np.int32)], 1); m2 = m | (cv2.dilate(m, np.ones((7, 7), np.uint8)) & ns); n_, lab = cv2.connectedComponents(m2)
            old = (lab == lab[int(lm[ids, 1].mean()), int(lm[ids, 0].mean())]).astype(np.uint8); new = improve(old, raw, lm, grow=float(os.environ.get('E27_OPEN_GROW', '1')))
            cx, cy = int(lm[ids, 0].mean()), int(lm[ids, 1].mean()); big = cv2.resize(raw[cy - 36:cy + 36, cx - 48:cx + 48], None, fx=6, fy=6, interpolation=cv2.INTER_CUBIC)
            for mk, col in ((old, (0, 255, 0)), (new, (0, 255, 255))):
                cs = cv2.findContours(cv2.resize(mk[cy - 36:cy + 36, cx - 48:cx + 48], None, fx=6, fy=6, interpolation=cv2.INTER_NEAREST), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]; cv2.drawContours(big, cs, -1, col, 1)
            r.append(big)
        rows.append(np.hstack(r))
    cv2.imwrite(sys.argv[1], np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 92]); print('EYEOPEN27', sys.argv[1])
