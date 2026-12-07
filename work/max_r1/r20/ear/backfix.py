# collab_ear/backfix.py SRC TAG [sg=10] [mode=all|dev] [thr=4] : GLB tail: clean back-of-ear PAINT marks (A5: dark smudge behind the ear, pale
# shelf + diagonal line under the lobe; flat-grey probe pr_grey proved they are Body paint, not geometry). Texel mask = hand-placed ellipses
# in the R120/L120 2x ear crops mapped through the decoded UV maps (uv/uv_NAME.npz), closed + dilated in texture space (mask frozen to
# data/backmask.npz on first run). Inside the feathered mask texels -> smooth reference (median 41 -> Gaussian sg) of the surroundings.
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/r9/m'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbio import *; from earlib import box, H
W = '/home/jade/Documents/vibesong/work/max_r1'; D = os.path.dirname(os.path.abspath(__file__))
src, tag = sys.argv[1:3]; A = dict(a.split('=', 1) for a in sys.argv[3:]); SG = float(A.get('sg', 10)); assert tag.startswith(('xm', 'r20'))
ELL = {'R120_p+00': [(148, 170, 14, 24), (140, 278, 36, 20)], 'L120_p+00': [(308, 180, 14, 24), (310, 275, 22, 16)]}
MF = f'{D}/data/backmask.npz'
if os.path.exists(MF): M = np.load(MF)['m']
else:
    M = np.zeros((4096, 4096), np.uint8)
    for n, es in ELL.items():
        x0, y0 = box(n); u = np.load(f'{D}/uv/uv_{n}.npz'); sl = np.s_[y0:y0 + 2 * H, x0:x0 + 2 * H]; tx, ty, pu = u['tx'][sl], u['ty'][sl], u['pure'][sl]
        yy, xx = np.mgrid[0:2 * H, 0:2 * H]
        for cx, cy, rx, ry in es:
            e = (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1) & pu
            X = np.clip(np.round(tx[e]).astype(int), 0, 4095); Y = np.clip(np.round(ty[e]).astype(int), 0, 4095); M[Y, X] = 1
    M = cv2.dilate(cv2.morphologyEx(M, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), np.ones((7, 7), np.uint8))
    os.makedirs(f'{D}/data', exist_ok=True); np.savez_compressed(MF, m=M)
j, v = read_glb(f'{W}/build/{src}.glb'); T = img(j, v, 0); O = T.copy()
ys, xs = np.where(M); x0, x1, y0, y1 = xs.min() - 60, xs.max() + 60, ys.min() - 60, ys.max() + 60
sub = T[y0:y1, x0:x1].astype(np.float32); ref = cv2.GaussianBlur(cv2.medianBlur(sub.astype(np.uint8), 41).astype(np.float32), (0, 0), SG)
w = cv2.GaussianBlur(M[y0:y1, x0:x1].astype(np.float32), (0, 0), 3)[..., None]
T[y0:y1, x0:x1] = np.clip(np.round(sub * (1 - w) + ref * w), 0, 255).astype(np.uint8); setimg(j, v, 0, T)
print(tag, 'mask texels', int(M.sum()), 'bbox', (x0, y0, x1, y1), 'changed', int((np.abs(T.astype(int) - O).sum(2) > 0).sum()))
write_glb(f'{W}/build/{tag}.glb', j, v); copy_side(src, tag)
