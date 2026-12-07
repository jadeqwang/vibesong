# collab_ear/backmask.py OUT.npz name1 name2 ... : texel mask of back-of-ear paint marks. For each decoded view (uv/uv_NAME.npz), pixels in
# the ear crop whose render luminance deviates from a 31-px median by > thr (default 6) and that map to head texels (not ear discs)
# are splatted (3x3) into a 4096^2 mask. Uses r_aw4w renders.
import sys; sys.path.insert(0, '.'); from earlib import *
out = sys.argv[1]; ns = sys.argv[2:]; THR = 6
M = np.zeros((4096, 4096), np.uint8)
for n in ns:
    x0, y0 = box(n); sl = np.s_[y0:y0 + 2 * H, x0:x0 + 2 * H]
    im = cv2.imread(f'r_aw4w/{n}.png')[sl]; L = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(float)
    med = cv2.medianBlur(im, 31); Lm = cv2.cvtColor(med, cv2.COLOR_BGR2GRAY).astype(float)
    u = np.load(f'uv/uv_{n}.npz'); tx, ty, pu = u['tx'][sl], u['ty'][sl], u['pure'][sl]
    ear = (tx > 1380) & (tx < 2720) & (ty > 3460)
    bad = (np.abs(L - Lm) > THR) & pu & ~ear & (L > 80)
    ys, xs = np.where(bad); X = np.clip(np.round(tx[ys, xs]).astype(int), 1, 4094); Y = np.clip(np.round(ty[ys, xs]).astype(int), 1, 4094)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): M[Y + dy, X + dx] = 1
    print(n, 'bad px', len(ys))
np.savez_compressed(out, m=M); ys, xs = np.where(M); print('texels', M.sum(), 'bbox x', xs.min(), xs.max(), 'y', ys.min(), ys.max())
