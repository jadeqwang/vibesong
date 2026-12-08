# Judge packs, drawing in the middle, whole body first. usage: xmc_pack2.py TAG_A TAG_B OUTDIR [SET=body_x63]
#  -> OUTDIR/pack_{AB,BA}_all.jpg (4 views stacked, whole body) + pack_{AB,BA}_{front,q34,side,back}.jpg (one view, larger) + key.json
import sys, json, cv2, numpy as np
A, B, OD = sys.argv[1:4]; SET = sys.argv[4] if len(sys.argv) > 4 else 'body_x63'
ref = cv2.imread('callout/ref_body_turn.png')
VIEWS = [('front', 0, (40, 420)), ('q34', 24, (425, 760)), ('side', 85, (770, 1040)), ('back', 180, (1080, 1460))]
def crop_fig(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(int); b = np.median(np.concatenate([g[:5].ravel(), g[-5:].ravel()]))
    m = np.abs(g - b) > 12; ys, xs = np.nonzero(m); return im[max(ys.min() - 10, 0):ys.max() + 10, max(xs.min() - 20, 0):xs.max() + 20]
def fit(im, H, Wd):
    c = crop_fig(im); s = H / c.shape[0]; c = cv2.resize(c, (int(c.shape[1] * s), H), interpolation=cv2.INTER_AREA)
    pad = np.full((H, Wd, 3), 235, np.uint8); w = min(Wd, c.shape[1]); x0 = (Wd - w) // 2; pad[:, x0:x0 + w] = c[:, (c.shape[1] - w) // 2:(c.shape[1] - w) // 2 + w]; return pad
def row(nm, yaw, xr, H, Wd, order):
    d = fit(ref[:, xr[0]:xr[1]], H, Wd); r = {t: fit(cv2.imread(f'audit/out/{t}/{SET}/body_y{yaw:+04d}.png'), H, Wd) for t in (A, B)}
    L, R = (A, B) if order == 'AB' else (B, A); sep = np.full((H, 10, 3), 255, np.uint8); return np.hstack([r[L], sep, d, sep, r[R]])
def label(im, Wd):
    for i, t in enumerate(['LEFT', 'DRAWING', 'RIGHT']): cv2.putText(im, t, (12 + i * (Wd + 10), 34), 0, 1.0, (0, 0, 200), 2)
    return im
for order in ('AB', 'BA'):
    rows = [row(nm, yaw, xr, 520, 300, order) for nm, yaw, xr in VIEWS]
    im = np.vstack([np.vstack([x, np.full((10, x.shape[1], 3), 255, np.uint8)]) for x in rows]); cv2.imwrite(f'{OD}/pack_{order}_all.jpg', label(im, 300))
    for nm, yaw, xr in VIEWS: cv2.imwrite(f'{OD}/pack_{order}_{nm}.jpg', label(row(nm, yaw, xr, 1000, 560, order), 560))
json.dump({'AB': {'LEFT': A, 'RIGHT': B}, 'BA': {'LEFT': B, 'RIGHT': A}}, open(f'{OD}/key.json', 'w'), indent=1)
print('PACK2', OD)
