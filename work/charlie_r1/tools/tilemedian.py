# Opus cover 3 2026-12-05: per-tile median filter of Astra's nose/lip UV-tile atlases (tools/nose_tiles.py: 32 px tiles).
# Removes the thin hair-like streaks the reprojection left under the nostrils / on the philtrum without bleeding across tiles.
# python tools/tilemedian.py IN.png OUT.png [k=5] [tile=32]
import sys, cv2, numpy as np
src, dst = sys.argv[1:3]; opt = dict(a.split('=') for a in sys.argv[3:]); k = int(opt.get('k', 5)); t = int(opt.get('tile', 32))
a = cv2.imread(src); out = a.copy()
for y in range(0, a.shape[0], t):
    for x in range(0, a.shape[1], t):
        tile = a[y:y + t, x:x + t]
        if tile.max() == 0: continue
        pad = cv2.copyMakeBorder(tile, k, k, k, k, cv2.BORDER_REFLECT)
        out[y:y + t, x:x + t] = cv2.medianBlur(pad, k)[k:-k, k:-k]
cv2.imwrite(dst, out); print('tilemedian', src, '->', dst, 'k', k)
