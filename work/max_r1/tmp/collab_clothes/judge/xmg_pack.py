# Absolute guitar judge pack: [render front | DRAWING body_guitar.png | render q34]. usage: xmg_pack.py TAG OUTDIR
import sys, cv2, numpy as np
T, OD = sys.argv[1:3]
def crop_fig(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(int); b = np.median(np.concatenate([g[:5].ravel(), g[-5:].ravel()]))
    m = np.abs(g - b) > 12; ys, xs = np.nonzero(m); return im[max(ys.min() - 10, 0):ys.max() + 10, max(xs.min() - 20, 0):xs.max() + 20]
def fit(im, H, crop=True):
    c = crop_fig(im) if crop else im; s = H / c.shape[0]; return cv2.resize(c, (int(c.shape[1] * s), H), interpolation=cv2.INTER_AREA)
d = cv2.imread('/home/jade/Documents/vibesong/assets/concepts/max_turn_r1/body_guitar.png'); H = 1000; sep = np.full((H, 12, 3), 255, np.uint8)
def pack(a, dd, b, name):
    im = np.hstack([a, sep, dd, sep, b])
    for x, t in [(10, 'RENDER front'), (a.shape[1] + 22, 'DRAWING'), (a.shape[1] + dd.shape[1] + 34, 'RENDER q34')]: cv2.putText(im, t, (x, 34), 0, 1.0, (0, 0, 200), 2)
    cv2.imwrite(f'{OD}/{name}', im)
R = lambda n: cv2.imread(f'audit/out/{T}/xmg_body_guitar/{n}.png')
pack(fit(R('body_guitar_y+000'), H), fit(d, H), fit(R('body_guitar_y+024'), H), 'pack_guitar_all.jpg')
pack(fit(R('torso_guitar_y+000'), H, False), fit(d[60:600], H, False), fit(R('torso_guitar_y+024'), H, False), 'pack_guitar_torso.jpg')
print('XMG_PACK', OD)
