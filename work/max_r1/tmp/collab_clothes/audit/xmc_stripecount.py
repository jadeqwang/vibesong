# Count shirt stripe pairs across the front chest (between the armpits) in the drawing and a render, at the row 30 % down
# the figure from the top of the head... uses blue-red channel peaks along the row, chest = shirt span at that row.
import sys, cv2, numpy as np
from scipy.signal import find_peaks
def count(img, frac):
    m = (np.abs(img.astype(int) - img[5, 5].astype(int)).sum(2) > 40); ys, xs = np.nonzero(m); y0, y1 = ys.min(), ys.max(); H = y1 - y0
    res = []
    for f in frac:
        y = int(y0 + f * H); row = img[y - 2:y + 3].astype(float).mean(0); b = row[:, 0] - row[:, 2]
        xm = np.flatnonzero(m[y]); c = (xm.min() + xm.max()) // 2; half = int(0.085 * H)   # chest half width ~ 0.085 H
        seg = b[c - half:c + half]; seg = np.convolve(seg, np.ones(3) / 3, 'same')
        pk, _ = find_peaks(seg, prominence=6, distance=4); res.append(len(pk))
    return res
d = cv2.imread('/home/jade/Documents/vibesong/assets/concepts/max_turn_r1/body_turn.png')[:, 40:440]
fr = [0.27, 0.30, 0.33]
print('drawing blue stripes across 0.17H chest', count(d, fr))
for p in sys.argv[1:]: print(p, count(cv2.imread(p), fr))
