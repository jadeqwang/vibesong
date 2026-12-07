# Jade sheet: drawing | newest render per view (4 views), plus crops of the bottom/top for judging.
# usage: xmc_judge_sheet.py TAG SET OUT.jpg
import sys, cv2, numpy as np
TAG, SET, OUT = sys.argv[1:4]
im = cv2.imread('/home/jade/Documents/vibesong/assets/concepts/max_turn_r1/body_turn.png')
win = dict(front=(40, 440), q34=(425, 770), side=(770, 1060), back=(1060, 1480)); rv = dict(front='body_y+000', q34='body_y+045', side='body_y+090', back='body_y+180')
def fig(img, x0=0, x1=None):
    c = img[:, x0:x1]; m = (np.abs(c.astype(int) - c[5, 5].astype(int)).sum(2) > 40); ys, xs = np.nonzero(m)
    return c[ys.min():ys.max() + 1, max(xs.min() - 10, 0):xs.max() + 10]
H = 900; cols = []
for v, (x0, x1) in win.items():
    d = fig(im, x0, x1); r = fig(cv2.imread(f'/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/audit/out/{TAG}/{SET}/{rv[v]}.png'))
    d = cv2.resize(d, (int(d.shape[1] * H / d.shape[0]), H)); r = cv2.resize(r, (int(r.shape[1] * H / r.shape[0]), H))
    cols += [d, r]
sheet = np.hstack([np.pad(c, ((0, 0), (5, 5), (0, 0)), constant_values=255) for c in cols])
cv2.imwrite(OUT, sheet, [cv2.IMWRITE_JPEG_QUALITY, 88]); print(sheet.shape)
