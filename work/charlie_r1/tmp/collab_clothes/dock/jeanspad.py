"""Pad the jeans texture outside its UV islands with the islands' own denim (xcc29+): the islands sit on a dark grey/black pad, and
faces that bridge the back-seam UV gap (seat, crotch) sampled it -> dark jagged patch on the seat once the shorter tee exposed it.
Valid = denim texels (blue clearly above red, not dark); the rest is filled by repeated masked blur (normalised convolution) + grain.
usage: jeanspad.py IN.png OUT.png"""
import sys, numpy as np, cv2
T = cv2.imread(sys.argv[1]).astype(np.float32); b, g, r = T[..., 0], T[..., 1], T[..., 2]
ok = (b > r + 18) & (b > 60) & (g > r) & (g < b)
Lm = np.median(T[ok].mean(1)); ok &= T.mean(2) > 0.75*Lm                      # dark pad texels are not denim
n_, lab, st, _ = cv2.connectedComponentsWithStats(ok.astype(np.uint8), 8); big = np.flatnonzero(st[1:, 4] > 0.02*ok.sum()) + 1
ok = np.isin(lab, big).astype(np.float32); ok = cv2.morphologyEx(ok, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
ok = cv2.erode(ok, np.ones((5, 5), np.uint8))   # islands only (no stray pad specks), minus their dark rim
num = T*ok[..., None]; den = ok.copy(); out = T.copy(); filled = ok > 0
for s in (2, 4, 8, 16, 32, 64, 128):
    n = cv2.GaussianBlur(num, (0, 0), s); d = cv2.GaussianBlur(den, (0, 0), s)
    new = (~filled) & (d > 1e-3); out[new] = n[new]/d[new][:, None]; filled |= new
rng = np.random.default_rng(5); out[ok == 0] += rng.normal(0, 4, (int((ok == 0).sum()), 1))
cv2.imwrite(sys.argv[2], np.clip(out, 0, 255).astype(np.uint8)); print('JEANSPAD valid %.1f %% -> %s' % (ok.mean()*100, sys.argv[2]))
