"""Canonical forehead hairline from the approved hair-down build (front view): per image column, the lowest row above the brows
where the hair-down hair covers the head (base render differs from the bare render). Writes out/hairline_front.json {u: v}."""
import sys, json; sys.path.insert(0, '.'); from lib3d import *
a = cv2.imread('renders/base/head_front.png').astype(int); r = cv2.imread('renders/bare/head_front.png').astype(int)
cov = (np.abs(a - r).max(2) > 6)
cov = cv2.morphologyEx(cov.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
c = cams.cam('head_front'); brow = c.project(np.array([0, 1.515, 0.08]))[0][0][1]
out = {}
for u in range(300, 725):
    col = cov[:int(brow) - 10, u]; ys = np.nonzero(col)[0]
    if len(ys): out[u] = int(ys.max())
json.dump(out, open('out/hairline_front.json', 'w')); print(len(out), 'brow row', brow, 'centre', out.get(512))
