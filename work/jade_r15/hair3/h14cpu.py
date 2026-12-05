# h14cpu.py TAG [TAG..] : r14 CPU outline probe, no GPU. Rasterises skin + clothes (BASENPZ) + hair of out/TAG_hair.npz (faces with mean alpha > .5) in the 5 solved cameras (cpu8.idmap) and compares the
# foreground outline with the drawing's (as h14probe.py): mm, + = model outside the drawing; left / right outline per 40-row band, top per 64-px column, IoU of rows < 620. Needs env8.sh sourced (BASE8=u5A).
# SAVE=1 writes out/TAG_cpuo.jpg (model grey, drawing outline green).
import sys, os, cv2; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/hair3'); from lib import *; import cpu8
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
import warnings; warnings.simplefilter('ignore')
for T in sys.argv[1:]:
    print('==', T); tiles = []; tot = []
    for v in V5:
        c = cam(v); mm = c['S'] / 1024 * 1000; a = fg(cv2.imread(f'{R2}/{v}.png')); b = (cpu8.idmap(T, v) > 0).astype(np.uint8); La, Ra, Ta = ext(a); Lb, Rb, Tb = ext(b)
        io = (a[:620] & b[:620]).sum() / max((a[:620] | b[:620]).sum(), 1); rows = list(range(40, 640, 40)); z = [c['t'][1] + (512 - r - 20) * mm / 1000 for r in rows]; tot.append(io)
        dl = [np.nanmean(La[r:r + 40] - Lb[r:r + 40]) * mm for r in rows]; dr = [np.nanmean(Rb[r:r + 40] - Ra[r:r + 40]) * mm for r in rows]; cols = list(range(128, 896, 64)); dt = [np.nanmean(Ta[c_:c_ + 64] - Tb[c_:c_ + 64]) * mm for c_ in cols]
        print(f'{v[5:]:10s} iou {io:.3f}\n  z    ' + ' '.join(f'{q:5.2f}' for q in z) + '\n  left ' + ' '.join(f'{q:5.0f}' for q in dl) + '\n  right' + ' '.join(f'{q:5.0f}' for q in dr) + '\n  top by col ' + ' '.join(f'{q:4.0f}' for q in dt))
        if os.environ.get('SAVE'):
            o = np.where(b[..., None] > 0, 120, 215).astype(np.uint8).repeat(3, 2); ca, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(o, ca, -1, (0, 200, 0), 2); tiles.append(o)
    print('IOU5', T, ' '.join(f'{x:.3f}' for x in tot), 'mean %.4f' % np.mean(tot))
    if tiles: cv2.imwrite(f'{H3}/out/{T}_cpuo.jpg', cv2.resize(np.hstack(tiles), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])
