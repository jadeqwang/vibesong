# collab_ear/rootfix.py SRC TAG [thr=10] [sg=10] : GLB tail: Body image 0 texel clean-up at the ear-TOP root (A2 dark tick + blot, L pale strip).
# In each box, texels whose luminance deviates from a robust smooth reference (median 41 -> Gaussian sg) by > thr (dark or light) are
# replaced by the reference (keeps the reference's low frequency), mask dilated 2 px + feathered. Touches ONLY image 0 texels in the boxes.
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/r9/m'); from glbio import *
W = '/home/jade/Documents/vibesong/work/max_r1'; src, tag = sys.argv[1:3]; A = dict(a.split('=', 1) for a in sys.argv[3:])
THR, SG = float(A.get('thr', 10)), float(A.get('sg', 10)); assert tag.startswith(('xm', 'r20'))
BOX = [(1040, 955, 1160, 1120), (2936, 955, 3060, 1120)]   # (x0, y0, x1, y1): R ear-top root, mirrored L
j, v = read_glb(f'{W}/build/{src}.glb'); T = img(j, v, 0); O = T.copy(); tot = 0
for x0, y0, x1, y1 in BOX:
    m = 40; sub = T[y0 - m:y1 + m, x0 - m:x1 + m].astype(np.float32)
    ref = cv2.GaussianBlur(cv2.medianBlur(sub.astype(np.uint8), 41).astype(np.float32), (0, 0), SG)
    L = sub.mean(2); Lr = ref.mean(2); bad = (np.abs(L - Lr) > THR).astype(np.uint8)
    bad[:m, :] = 0; bad[-m:, :] = 0; bad[:, :m] = 0; bad[:, -m:] = 0
    bad = cv2.dilate(bad, np.ones((5, 5), np.uint8)); w = cv2.GaussianBlur(bad.astype(np.float32), (0, 0), 2)[..., None]
    w[:m] = 0; w[-m:] = 0; w[:, :m] = 0; w[:, -m:] = 0
    new = sub * (1 - w) + ref * w; T[y0 - m:y1 + m, x0 - m:x1 + m] = np.clip(np.round(new), 0, 255).astype(np.uint8); tot += int((w > .01).sum())
setimg(j, v, 0, T); print(tag, 'texels changed', int((np.abs(T.astype(int) - O).sum(2) > 0).sum()))
write_glb(f'{W}/build/{tag}.glb', j, v); copy_side(src, tag)
