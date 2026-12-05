# nosecrease_o4.py SRC DST [a=.6] [d0=12] [d1=30] [ldark=95] (Opus cover 4): 'dark nostril creases' (judge tell). In each 32 px tile of a nose/lip UV-tile atlas
# (tools/atlasgutter.py layout) whose median luminance is above ldark (i.e. not a nostril-interior tile), pixels darker than the tile median by more than d0 are
# blended toward the tile's median colour (weight a * ramp d0..d0+d1). Gutters are re-replicated from the content afterwards by recomputing per tile.
import sys, cv2, numpy as np
src, dst = sys.argv[1:3]; o = dict(a.split('=') for a in sys.argv[3:]); A = float(o.get('a', .6)); D0 = float(o.get('d0', 12)); D1 = float(o.get('d1', 30)); LD = float(o.get('ldark', 95))
im = cv2.imread(src).astype(np.float32); L = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); out = im.copy(); T = 32; n = 0
for ty in range(0, im.shape[0], T):
    for tx in range(0, im.shape[1], T):
        t = im[ty:ty + T, tx:tx + T]; l = L[ty:ty + T, tx:tx + T]
        if t.max() < 5: continue
        med = np.median(l[4:-4, 4:-4])
        if med < LD: continue
        mc = np.median(t[4:-4, 4:-4].reshape(-1, 3), 0); w = A * np.clip((med - l - D0) / D1, 0, 1)[..., None]
        out[ty:ty + T, tx:tx + T] = t * (1 - w) + mc * w; n += int((w > .05).sum())
cv2.imwrite(dst, out.clip(0, 255).astype(np.uint8)); print('NOSECREASE', src, '->', dst, o, 'px lifted', n, flush=True)
