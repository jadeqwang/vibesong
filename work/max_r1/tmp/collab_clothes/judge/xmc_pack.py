# Judge pack: per drawing view one row [left render | DRAWING | right render], crops at the same figure scale.
# usage: xmc_pack.py TAG_A TAG_B OUTDIR  -> OUTDIR/pack_AB.jpg (A left) and pack_BA.jpg (B left) + key.json
import sys, json, cv2, numpy as np
A, B, OD = sys.argv[1:4]
ref = cv2.imread('callout/ref_body_turn.png')
VIEWS = [('front', 0, (40, 420)), ('q34', 24, (425, 760)), ('side', 85, (770, 1040)), ('back', 180, (1080, 1460))]
def crop_fig(im, bg=None):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(int); b = np.median(np.concatenate([g[:5].ravel(), g[-5:].ravel()]))
    m = np.abs(g - b) > 12; ys, xs = np.nonzero(m); return im[max(ys.min() - 10, 0):ys.max() + 10, max(xs.min() - 20, 0):xs.max() + 20]
H = 560
def fit(im):
    c = crop_fig(im); s = H / c.shape[0]; c = cv2.resize(c, (int(c.shape[1] * s), H), interpolation=cv2.INTER_AREA)
    pad = np.full((H, 300, 3), 235, np.uint8); w = min(300, c.shape[1]); x0 = (300 - w) // 2; pad[:, x0:x0 + w] = c[:, (c.shape[1] - w) // 2:(c.shape[1] - w) // 2 + w]; return pad
rows = {'AB': [], 'BA': []}
for nm, yaw, (x0, x1) in VIEWS:
    d = fit(ref[:, x0:x1]); a = fit(cv2.imread(f'audit/out/{A}/body/body_y{yaw:+04d}.png')); b = fit(cv2.imread(f'audit/out/{B}/body/body_y{yaw:+04d}.png'))
    sep = np.full((H, 8, 3), 255, np.uint8)
    rows['AB'].append(np.hstack([a, sep, d, sep, b])); rows['BA'].append(np.hstack([b, sep, d, sep, a]))
for k, r in rows.items():
    im = np.vstack([np.vstack([x, np.full((8, x.shape[1], 3), 255, np.uint8)]) for x in r])
    for i, t in enumerate(['LEFT', 'DRAWING', 'RIGHT']): cv2.putText(im, t, (10 + i * 308, 25), 0, 0.8, (0, 0, 200), 2)
    cv2.imwrite(f'{OD}/pack_{k}.jpg', im)
json.dump({'pack_AB.jpg': {'LEFT': A, 'RIGHT': B}, 'pack_BA.jpg': {'LEFT': B, 'RIGHT': A}}, open(f'{OD}/key.json', 'w'), indent=1)
print('PACK', OD)
