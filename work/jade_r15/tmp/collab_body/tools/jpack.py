# Jade judge packs (Max lead recipe xmc_pack2): drawing in the middle, whole body, both orders.
# usage: jpack.py TAG_A TAG_B OUTDIR  -> OUTDIR/pack_{AB,BA}_all.jpg + pack_{AB,BA}_{view}.jpg + key.json (renders audit/out/TAG/body)
import sys, os, json, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cam
A, B, OD = sys.argv[1:4]; os.makedirs(OD, exist_ok=True); D = cam.drawing(); BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def crop_fig(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(int); b = np.median(np.concatenate([g[:5].ravel(), g[-5:].ravel()]))
    m = np.abs(g - b) > 12; ys, xs = np.nonzero(m); return im[max(ys.min() - 10, 0):ys.max() + 10, max(xs.min() - 20, 0):xs.max() + 20]
def fit(im, H, Wd):
    c = crop_fig(im); s = H / c.shape[0]; c = cv2.resize(c, (max(1, int(c.shape[1] * s)), H), interpolation=cv2.INTER_AREA)
    pad = np.full((H, Wd, 3), 225, np.uint8); w = min(Wd, c.shape[1]); x0 = (Wd - w) // 2; pad[:, x0:x0 + w] = c[:, (c.shape[1] - w) // 2:(c.shape[1] - w) // 2 + w]; return pad
def row(v, H, Wd, order):
    x0, x1 = cam.PANEL[v]; d = fit(D[:, x0:x1], H, Wd); r = {t: fit(cv2.imread(f'{BASE}/audit/out/{t}/body/{v}.png'), H, Wd) for t in (A, B)}
    L, R = (A, B) if order == 'AB' else (B, A); sep = np.full((H, 10, 3), 255, np.uint8); return np.hstack([r[L], sep, d, sep, r[R]])
def label(im, Wd):
    for i, t in enumerate(['LEFT', 'DRAWING', 'RIGHT']): cv2.putText(im, t, (12 + i * (Wd + 10), 34), 0, 1.0, (0, 0, 200), 2)
    return im
V = ('front', 'q34', 'profile', 'back')
for order in ('AB', 'BA'):
    rows = [row(v, 560, 300, order) for v in V]
    cv2.imwrite(f'{OD}/pack_{order}_all.jpg', label(np.vstack([np.vstack([x, np.full((10, x.shape[1], 3), 255, np.uint8)]) for x in rows]), 300))
    for v in V: cv2.imwrite(f'{OD}/pack_{order}_{v}.jpg', label(row(v, 1000, 560, order), 560))
json.dump({'AB': {'LEFT': A, 'RIGHT': B}, 'BA': {'LEFT': B, 'RIGHT': A}}, open(f'{OD}/key.json', 'w'), indent=1); print('JPACK', OD)
