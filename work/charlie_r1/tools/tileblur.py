# Opus cover 3 2026-12-05: blur the SKIN tiles of Astra's nose/lip UV-tile atlases (32 px tile per MakeHuman quad), each tile on
# its own (reflect padding, no bleed). Skin tile = mean G/R > gmin and no dark pixel (gray > dmin): lip-red and nostril/parting
# tiles are left crisp. Removes the thin hair-like streaks under the nostrils / on the upper lip (blind-judge tell, c64).
# python tools/tileblur.py IN.png OUT.png [sigma=4] [gmin=.64] [dmin=90] [mode=blur|plane]
import sys, cv2, numpy as np
src, dst = sys.argv[1:3]; o = dict(a.split('=') for a in sys.argv[3:]); sg = float(o.get('sigma', 4)); gmin = float(o.get('gmin', .64)); dmin = float(o.get('dmin', 90))
a = cv2.imread(src).astype(np.float32); out = a.copy(); t = 32; n = 0
for y in range(0, a.shape[0], t):
    for x in range(0, a.shape[1], t):
        tile = a[y:y + t, x:x + t]
        if tile.max() == 0: continue
        b, g, r = [tile[..., i].mean() for i in range(3)]
        if g / max(r, 1) > gmin and tile.mean(2).min() > dmin:
            if o.get('mode') == 'plane':   # least-squares colour plane per tile: drops every in-tile line, keeps the tile's gradient
                yy, xx = np.mgrid[:tile.shape[0], :tile.shape[1]]; A = np.c_[np.ones(xx.size), xx.ravel(), yy.ravel()]
                cf = np.linalg.lstsq(A, tile.reshape(-1, 3), rcond=None)[0]; out[y:y + t, x:x + t] = (A @ cf).reshape(tile.shape)
            else:
                pad = cv2.copyMakeBorder(tile, 8, 8, 8, 8, cv2.BORDER_REFLECT); out[y:y + t, x:x + t] = cv2.GaussianBlur(pad, (0, 0), sg)[8:-8, 8:-8]
            n += 1
cv2.imwrite(dst, out.clip(0, 255).astype(np.uint8)); print('tileblur', src, n, 'skin tiles')
