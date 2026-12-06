# r6/m/cornerclean.py TAG [thr=14 box=u0,u1,v0,v1 dil=2 rad=6 out=] : r6 mouth fork. The lip-corner / inner-lip-rim texels hidden in the neutral fold are per-texel speckle
# (dark/pale blocks); they open up in sing/smile/3-4 and read as crease ticks. Texels in the mouth UV box whose local (5x5) luminance std exceeds thr are inpainted from smooth neighbours.
import sys, cv2, numpy as np
W15 = '/home/jade/Documents/vibesong/work/max_r1'; TAG = sys.argv[1]
A = dict(a.split('=') for a in sys.argv[2:]); thr = float(A.get('thr', 14)); u0, u1, v0, v1 = [float(x) for x in A.get('box', '0.445,0.555,0.505,0.585').split(',')]
p = f'{W15}/build/{TAG}_tex_final.png'; t = cv2.imread(p); H, W = t.shape[:2]
y0, y1, x0, x1 = int((1 - v1) * H), int((1 - v0) * H), int(u0 * W), int(u1 * W); c = t[y0:y1, x0:x1].copy()
g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY).astype(np.float32); m = cv2.blur(g, (5, 5)); sd = np.sqrt(np.maximum(cv2.blur(g * g, (5, 5)) - m * m, 0))
mk = (sd > thr).astype(np.uint8); mk = cv2.morphologyEx(mk, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); mk = cv2.dilate(mk, np.ones((2 * int(A.get('dil', 2)) + 1,) * 2, np.uint8))
fx = cv2.inpaint(c, mk * 255, float(A.get('rad', 6)), cv2.INPAINT_TELEA); fx = cv2.GaussianBlur(fx, (0, 0), 1.2)
a = cv2.GaussianBlur(mk.astype(np.float32), (0, 0), 1.5)[..., None]; c2 = (c * (1 - a) + fx * a).astype(np.uint8); t[y0:y1, x0:x1] = c2
out = A.get('out', p); cv2.imwrite(out, t); print('MOUTH6CLEAN', TAG, 'texels', int(mk.sum()), 'box px', (x0, y0, x1, y1), '->', out)
if A.get('dbg'): cv2.imwrite(A['dbg'], np.hstack([cv2.resize(c, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST), cv2.resize(c2, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)]))
