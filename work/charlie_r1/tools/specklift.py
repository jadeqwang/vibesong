# Opus cover 3 2026-12-05: remove pale specks along the lip parting (blind-judge tell 'ragged lip line') in Astra's lip UV-tile
# atlas. Only tiles holding the dark parting (min gray < dmax) are touched; within each, pixels brighter than the tile's own
# median (k px, reflect pad) by > thr are pulled down to that median. Dark line and lip-red tiles otherwise unchanged.
# python tools/specklift.py IN OUT [k=7] [thr=12] [dmax=90]
import sys, cv2, numpy as np
src, dst = sys.argv[1:3]; o = dict(a.split('=') for a in sys.argv[3:]); k = int(o.get('k', 7)); thr = float(o.get('thr', 12)); dmax = float(o.get('dmax', 90))
a = cv2.imread(src); out = a.copy(); t = 32; n = 0
for y in range(0, a.shape[0], t):
    for x in range(0, a.shape[1], t):
        tile = a[y:y + t, x:x + t]
        if tile.max() == 0 or cv2.cvtColor(tile, cv2.COLOR_BGR2GRAY).min() >= dmax: continue
        pad = cv2.copyMakeBorder(tile, k, k, k, k, cv2.BORDER_REFLECT); med = cv2.medianBlur(pad, k)[k:-k, k:-k]
        brighter = (tile.astype(np.int16).mean(2) - med.astype(np.int16).mean(2)) > thr
        out[y:y + t, x:x + t][brighter] = med[brighter]; n += 1
cv2.imwrite(dst, out); print('specklift', n, 'dark tiles')
