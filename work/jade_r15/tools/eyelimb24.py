# eyelimb24.py (library form of tmp/r24_eyes/drawnlimb.py) : r23 eyes. Robust drawn limbus = axis-aligned ellipse fitted to the dark-iris boundary of the LOWER 60 % of the iris (left / right run ends per row + bottom run ends
# per column; the top is under the lid), two rounds of outlier rejection -> tmp/r24_eyes/drawnlimb.json (cx, cy, rx, ry per view / image eye, order as eyelib20.drawn_iris) + overlay jpg
import sys, os, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
import numpy as np, cv2, eyelib20
W15 = '/home/jade/Documents/vibesong/work/jade_r15'
from fitlib import target
def fit(P):
    A = np.c_[P[:, 0] ** 2, P[:, 0], P[:, 1] ** 2, P[:, 1]]; a, b, c, d = np.linalg.lstsq(A, np.ones(len(P)), rcond=None)[0]; cx, cy = -b / (2 * a), -d / (2 * c); k = 1 + a * cx * cx + c * cy * cy
    return cx, cy, np.sqrt(k / a), np.sqrt(k / c)
def measure(raw, c, thr=125):
    L = cv2.GaussianBlur(raw.astype(np.float32) @ np.array([0.114, 0.587, 0.299], np.float32), (0, 0), 0.8); cx, cy, r = c; iy, ix = int(round(cy)), int(round(cx)); dk = L < thr; P = []
    y = iy
    while dk[y + 1, ix] and y < iy + 50: y += 1
    yb = y; y0 = int(yb - 1.2 * r)   # rows from 1.2 r above the bottom (just under the widest row) down
    for y in range(y0, yb - 2):
        x = ix
        while dk[y, x - 1] and x > ix - 45: x -= 1
        x2 = ix
        while dk[y, x2 + 1] and x2 < ix + 45: x2 += 1
        P += [(x - 0.5, y), (x2 + 0.5, y)]
    for x in range(ix - int(0.5 * r), ix + int(0.5 * r) + 1):
        y = iy + 8
        while dk[y + 1, x] and y < iy + 50: y += 1
        P.append((x, y + 0.5))
    P = np.array(P, np.float64); P0 = P.copy(); e = fit(P)
    for _ in range(3):
        res = np.abs(np.sqrt(((P0[:, 0] - e[0]) / e[2]) ** 2 + ((P0[:, 1] - e[1]) / e[3]) ** 2) - 1) * (e[2] + e[3]) / 2; P = P0[res < max(1.0, np.percentile(res, 70))]; e = fit(P)
    return e, P0
def limbus(raw, lm, thr=125):
    """per image eye [image-left, image-right]: (cx, cy, rx, ry) px of the drawn limbus (dark-iris boundary ellipse, lower part fitted)"""
    return [tuple(float(a) for a in measure(raw, c, thr)[0]) for c in eyelib20.drawn_iris(raw, lm)]
