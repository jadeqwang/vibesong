# r5/lp/corner.py OUT REGION SHOT x0 y0 x1 y1 TAG... : crop the same box (fraction of the zoom image) from ref + each TAG, 3x
import sys, cv2, numpy as np
W = '/home/jade/Documents/vibesong/work/max_r1'; out, reg, s = sys.argv[1:4]; b = [float(x) for x in sys.argv[4:8]]; tags = sys.argv[8:]
ims = []
for t in ['REF'] + tags:
    im = cv2.imread(f'{W}/metric/out/{tags[0]}/region/{reg}_{s}_ref.png' if t == 'REF' else f'{W}/metric/out/{t}/region/{reg}_{s}.png'); h, w = im.shape[:2]
    c = im[int(b[1] * h):int(b[3] * h), int(b[0] * w):int(b[2] * w)]; c = cv2.resize(c, None, fx=600 / c.shape[1], fy=600 / c.shape[1], interpolation=cv2.INTER_NEAREST); cv2.putText(c, t, (6, 24), 0, .8, (0, 0, 0), 2); ims.append(c)
cv2.imwrite(out, np.vstack(ims)); print(im.shape)
