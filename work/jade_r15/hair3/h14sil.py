# h13sil.py OUT.jpg NAME [NAME..] : silhouette probe on the 5 full views of out/h14x_NAME: head+hair foreground mask (not background grey) of drawing vs render; prints IoU of the upper part (rows < 620, above the jacket)
# and outline roughness (mean abs second difference of the outline x per row, px) for the left / right outline in rows 150..600; overlay: drawing outline green, render outline red.
import sys, cv2, numpy as np
H = '/home/jade/Documents/vibesong/work/jade_r15/hair3/out'; V = ['head_front', 'head_q34_l', 'head_q34_r', 'head_profile_l', 'head_profile_r']
def fg(im):
    b = np.median(np.concatenate([im[:40, :40].reshape(-1, 3), im[:40, -40:].reshape(-1, 3)]), 0); d = np.abs(im.astype(np.float32) - b).max(2); m = (d > 22).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + np.argmax(st[1:, 4]); m = (lab == k).astype(np.uint8)
    inv = 1 - m; n, lab, st, _ = cv2.connectedComponentsWithStats(inv); keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 0] == 0 or st[i, 1] == 0 or st[i, 0] + st[i, 2] >= m.shape[1] or st[i, 1] + st[i, 3] >= m.shape[0]: keep[lab == i] = 1
    return 1 - keep
def rough(m, r0=150, r1=600):
    L = []; R = []
    for y in range(r0, r1):
        xs = np.nonzero(m[y])[0]
        if len(xs): L.append(xs[0]); R.append(xs[-1])
    f = lambda a: float(np.abs(np.diff(np.array(a, float), 2)).mean()); return f(L), f(R)
rows = []
for n in sys.argv[2:]:
    line = [n]; tiles = []
    for v in V:
        a = cv2.imread(f'{H}/h13ref/{v}.png'); b = cv2.imread(f'{H}/h14x_{n}/{v}.png'); ma, mb = fg(a), fg(b); io = (ma[:620] & mb[:620]).sum() / max((ma[:620] | mb[:620]).sum(), 1)
        ra, rb = rough(ma), rough(mb); line.append(f'{v[5:]} iou {io:.3f} rough d {ra[0]:.2f}/{ra[1]:.2f} r {rb[0]:.2f}/{rb[1]:.2f}')
        o = (b * 0.6 + 100).clip(0, 255).astype(np.uint8); ca, _ = cv2.findContours(ma, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cb, _ = cv2.findContours(mb, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(o, ca, -1, (0, 200, 0), 2); cv2.drawContours(o, cb, -1, (0, 0, 255), 1); tiles.append(o)
    print(' | '.join(line)); rows.append(np.hstack(tiles))
cv2.imwrite(sys.argv[1], cv2.resize(np.vstack(rows), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
