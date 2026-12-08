# Measure guitar placement in an image relative to the figure: figure bbox (non-background), guitar wood mask (honey hue),
# reports wood centroid / bbox as fractions of figure height (0 = head top, 1 = sole) and principal-axis angle of the wood+neck mask.
# usage: xmg_measure.py IMG [x0 x1]  (x-range crops one figure of a multi-figure sheet)
import sys, numpy as np, cv2
im = cv2.imread(sys.argv[1]); H, W = im.shape[:2]
x0, x1 = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, W)
im = im[:, x0:x1]; hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int)
bg = np.median(np.r_[im[:5].reshape(-1, 3), im[-5:].reshape(-1, 3)], 0)
fig = np.abs(im.astype(int) - bg).sum(2) > 40; fig = cv2.morphologyEx(fig.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
ys, xs = np.nonzero(fig); top, bot = ys.min(), ys.max(); h = bot - top
wood = (hsv[..., 0] >= 10) & (hsv[..., 0] <= 25) & (hsv[..., 1] > 90) & (hsv[..., 2] > 120)
skinlike = (hsv[..., 1] < 140) & (hsv[..., 0] < 14)
wood &= fig; wood = cv2.morphologyEx(wood.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
n, lab, st, cen = cv2.connectedComponentsWithStats(wood.astype(np.uint8)); k = 1 + np.argmax(st[1:, 4])
body = lab == k; wy, wx = np.nonzero(body)
print('figure top/bot/h px', top, bot, h, '| wood comp area', st[k, 4])
print('wood bbox y frac %.3f..%.3f, centroid y frac %.3f, x (rel figure centre, /h) %.3f' % ((wy.min() - top) / h, (wy.max() - top) / h, (wy.mean() - top) / h, (wx.mean() - xs.mean()) / h))
cv2.imwrite(sys.argv[1].rsplit('/', 1)[-1].replace('.png', '_woodmask.png').replace('.jpg', '_woodmask.png'), body.astype(np.uint8) * 255)
