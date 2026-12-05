# h13tone.py NAME [NAME..] : hair tone stats per shot (drawing vs render): V percentiles 10/50/90/98 of hair pixels (dark, unsaturated) and coarse contrast (std of the 16 px blurred V inside hair, x100).
import sys, os, glob, cv2, numpy as np
H = '/home/jade/Documents/vibesong/work/jade_r15/hair3/out'; regs = os.environ.get('REGS', 'head_,sideR,crown').split(',')
def st(im):
    f = im.astype(np.float32); v = f.max(2); m = (v < 125) & (f[..., 2] - f[..., 0] < 28); m = cv2.erode(m.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    if m.sum() < 500: return None
    bl = cv2.blur(v * m, (33, 33)) / np.maximum(cv2.blur(m.astype(np.float32), (33, 33)), 1e-3); p = np.percentile(v[m], [10, 50, 90, 98]) / 2.55
    return p, bl[m].std() / 2.55, v[m].mean() / 2.55
for r in regs:
    for f in sorted(glob.glob(f'{H}/h13ref/{r}*.png')):
        b = os.path.basename(f); a = st(cv2.imread(f)); line = f'{b[:-4]:26s} draw {a[0][0]:4.1f} {a[0][1]:4.1f} {a[0][2]:4.1f} {a[0][3]:4.1f} c{a[1]:4.1f} m{a[2]:4.1f}'
        for n in sys.argv[1:]:
            im = cv2.imread(f'{H}/h14x_{n}/{b}')
            if im is None: continue
            q = st(im); line += f' | {n} {q[0][0]:4.1f} {q[0][1]:4.1f} {q[0][2]:4.1f} {q[0][3]:4.1f} c{q[1]:4.1f} m{q[2]:4.1f}'
        print(line)
