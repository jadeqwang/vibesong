# h14probe.py DIR [DIR..] : outline probe in mm (render - drawing; + = render outside the drawing) on the 5 full views of out/DIR (e.g. h13_B1, h14x_a1): left / right outline per 40-row band (z from the shot),
# and the top outline per 64-px column. Masks as h14sil.py (foreground = not backdrop). CPU only.
import sys, json, cv2, numpy as np
H = '/home/jade/Documents/vibesong/work/jade_r15/hair3/out'; V = ['head_front', 'head_q34_l', 'head_q34_r', 'head_profile_l', 'head_profile_r']
S = {x['name']: x for x in json.load(open(H + '/../../build/r25dA_shots.json'))}
def fg(im):
    b = np.median(np.concatenate([im[:40, :40].reshape(-1, 3), im[:40, -40:].reshape(-1, 3)]), 0); d = np.abs(im.astype(np.float32) - b).max(2); m = (d > 22).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + np.argmax(st[1:, 4]); return (lab == k).astype(np.uint8)
def ext(m):
    L = np.full(1024, np.nan); R = np.full(1024, np.nan); Tp = np.full(1024, np.nan)
    for y in range(1024):
        xs = np.nonzero(m[y])[0]
        if len(xs): L[y] = xs[0]; R[y] = xs[-1]
    for x in range(1024):
        ys = np.nonzero(m[:, x])[0]
        if len(ys): Tp[x] = ys[0]
    return L, R, Tp
for n in sys.argv[1:]:
    print('==', n)
    for v in V:
        mm = S[v]['ortho'] / 1024 * 1000; a = fg(cv2.imread(f'{H}/h13ref/{v}.png')); b = fg(cv2.imread(f'{H}/{n}/{v}.png')); La, Ra, Ta = ext(a); Lb, Rb, Tb = ext(b)
        io = (a[:620] & b[:620]).sum() / max((a[:620] | b[:620]).sum(), 1); rows = list(range(40, 640, 40)); z = [S[v]['target'][1] + (512 - r - 20) * mm / 1000 for r in rows]
        dl = [np.nanmean(La[r:r + 40] - Lb[r:r + 40]) * mm for r in rows]; dr = [np.nanmean(Rb[r:r + 40] - Ra[r:r + 40]) * mm for r in rows]
        cols = list(range(128, 896, 64)); dt = [np.nanmean(Ta[c:c + 64] - Tb[c:c + 64]) * mm for c in cols]
        print(f'{v[5:]:10s} iou {io:.3f}\n  z    ' + ' '.join(f'{q:5.2f}' for q in z) + '\n  left ' + ' '.join(f'{q:5.0f}' for q in dl) + '\n  right' + ' '.join(f'{q:5.0f}' for q in dr) + '\n  top by col ' + ' '.join(f'{q:4.0f}' for q in dt))
