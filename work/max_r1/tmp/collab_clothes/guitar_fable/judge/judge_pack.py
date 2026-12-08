# Judge pack (neutral labels; order=dr|rd). usage: judge_pack.py TAG OUT.jpg order
# derived from jade_sheet: drawing | newest in matching views (full figure front + 3/4, torso front + 3/4 at the drawing's framing). usage: jade_sheet.py TAG OUT.jpg
import sys, cv2, numpy as np
T = sys.argv[1]; I = cv2.imread('/home/jade/Documents/vibesong/assets/concepts/max_turn_r1/body_guitar.png'); R = f'audit/out/{T}/{T}_match/'
def fit(im, h): return cv2.resize(im, (int(round(im.shape[1] * h / im.shape[0])), h), interpolation=cv2.INTER_AREA if im.shape[0] > h else cv2.INTER_CUBIC)
def lab(im, t): im = im.copy(); cv2.putText(im, t, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 150), 2); return im
def full(n):          # render 768x1024, ortho 1.85 m, target y 0.86: crop to the drawing's frame (figure h 939 px of 985 crop rows; top at row 23)
    im = cv2.imread(R + n + '.png'); s = 1024 / 1.85; h = 1.7014 * s; top = 512 - (1.66935 - 0.86) * s
    y0 = int(top - 23 / 939 * h); y1 = int(y0 + 985 / 939 * h); w = int(530 / 939 * h); x0 = 384 - int(w * 0.38)
    im = cv2.copyMakeBorder(im, 100, 100, 100, 100, cv2.BORDER_REPLICATE); return im[y0 + 100:y1 + 100, x0 + 100:x0 + w + 100]
row1 = [lab(fit(I[15:1000, 240:770], 1000), 'DRAWING front'), lab(fit(full('body_guitar_y+000'), 1000), 'RENDER front'),
        lab(fit(I[15:1000, 830:1360], 1000), 'DRAWING 3/4'), lab(fit(full('body_guitar_y+024'), 1000), 'RENDER 3/4')]
row2 = [lab(fit(I[150:620, 265:765], 760), 'DRAWING front'), lab(fit(cv2.imread(R + 'mt_front.png'), 760), 'RENDER front'),
        lab(fit(I[150:620, 850:1350], 760), 'DRAWING 3/4'), lab(fit(cv2.imread(R + 'mt_q24.png'), 760), 'RENDER 3/4')]
def row(ims):
    if sys.argv[3] == 'rd': ims = [ims[1], ims[0], ims[3], ims[2]]
    return np.hstack([cv2.copyMakeBorder(i, 0, 0, 0, 12, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for i in ims])
r1, r2 = row(row1), row(row2); w = max(r1.shape[1], r2.shape[1])
pad = lambda r: cv2.copyMakeBorder(r, 0, 12, 0, w - r.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255))
cv2.imwrite(sys.argv[2], np.vstack([pad(r1), pad(r2)]), [cv2.IMWRITE_JPEG_QUALITY, 92]); print('SHEET', sys.argv[2])
