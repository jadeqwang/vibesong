# lashstub_o4.py SRC DST (Opus cover 4): the dark vertical line beyond the far eye's outer corner in 3/4 (judge tell 'lash/lid fragments') is a sliver of the
# drawing's HAIR cut into two 3/4 far-eye cards of the lash/eye-card atlas (build/c49_lash.png, 6672x428) at their outer edge. Clear alpha of dark texels in
# two hand-picked texel boxes (x0,x1,y0,y1), found by viewing the atlas over grey.
import sys, cv2, numpy as np
src, dst = sys.argv[1:3]; a = cv2.imread(src, -1); n = 0
for x0, x1, y0, y1 in ((752, 787, 172, 275), (3851, 3875, 160, 300)):
    c = a[y0:y1, x0:x1]; L = cv2.cvtColor(c[..., :3], cv2.COLOR_BGR2GRAY); m = ((L < float(sys.argv[3]) if len(sys.argv) > 3 else L < 75) & (c[..., 3] > 0)).astype(np.uint8)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8)); c[..., 3] = (c[..., 3] * (1 - m)).astype(np.uint8); n += int(m.sum())
cv2.imwrite(dst, a); print('LASHSTUB', src, dst, 'texels cleared', n, flush=True)
