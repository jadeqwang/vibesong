# lipspeck_o4.py SRC DST [k=7] [d=18] [dark=80] (Opus cover 4): pale specks along the closed-lip parting line (judge tell 'jagged lip seam') sit in the
# lip UV-tile atlas (tools/atlasgutter.py layout, 32 px tiles): tiles holding dark parting pixels (min luminance < dark) also hold pale texels that render as
# dashes. In those tiles, pixels brighter than the tile-local k x k median by more than d are replaced by the median.
import sys, cv2, numpy as np
src, dst = sys.argv[1:3]; o = dict(a.split('=') for a in sys.argv[3:]); K = int(o.get('k', 7)); D = float(o.get('d', 18)); DK = float(o.get('dark', 80))
im = cv2.imread(src); out = im.copy(); T = 32; n = 0
for ty in range(0, im.shape[0], T):
    for tx in range(0, im.shape[1], T):
        t = im[ty:ty + T, tx:tx + T]; l = cv2.cvtColor(t, cv2.COLOR_BGR2GRAY).astype(np.float32)
        if t.max() < 5 or l.min() >= DK: continue
        med = cv2.medianBlur(cv2.copyMakeBorder(t, K, K, K, K, cv2.BORDER_REPLICATE), K)[K:-K, K:-K]
        lm = cv2.cvtColor(med, cv2.COLOR_BGR2GRAY).astype(np.float32); m = (l - lm) > D
        out[ty:ty + T, tx:tx + T][m] = med[m]; n += int(m.sum())
cv2.imwrite(dst, out); print('LIPSPECK', src, '->', dst, o, 'px', n, flush=True)
