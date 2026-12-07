# collab_ear/hairov.py SRC NAME OUT [flipz=0] : ear crop with hair boundary edges per class (1 mass=red, 2=green, 3=blue) projected
import sys; sys.path.insert(0, '.'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/r10/c'); from earlib import *; import hlib
src, n, out = sys.argv[1:4]; fz = len(sys.argv) > 4 and sys.argv[4] == '1'
j, v, p, Hh = hlib.load(src); P = Hh['P'].astype(float).copy()
if fz: P[:, 2] *= -1
s = allsh[n]; x0, y0 = box(n); im = crop('r_aw4w', n); S = 3
big = cv2.resize(im, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
u, w = proj(P, s['yaw'], s['pitch'], 1280)
for c, col in ((1, (0, 0, 255)), (2, (0, 200, 0)), (3, (255, 0, 0))):
    I = Hh['I'][Hh['cls'][Hh['I'][:, 0]] == c]; wid = hlib.weld(P, np.arange(len(P)))
    E = hlib.boundary(wid[I]); rep = {}
    for i in range(len(P)): rep.setdefault(wid[i], i)
    for a, b in E:
        a, b = rep[a], rep[b]; pa = (int((u[a] - x0) * S), int((w[a] - y0) * S)); pb = (int((u[b] - x0) * S), int((w[b] - y0) * S))
        if 0 <= pa[0] < 2 * H * S and 0 <= pa[1] < 2 * H * S: cv2.line(big, pa, pb, col, 1)
cv2.imwrite(out, big, [cv2.IMWRITE_JPEG_QUALITY, 88])
