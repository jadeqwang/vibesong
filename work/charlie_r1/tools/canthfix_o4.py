# canthfix_o4.py SRC DST [thr=10] (Opus cover 4): the pale ticks / dark notch at the inner eye corners (judge tell) are stretched sliver texels in the skin
# texture at UV ~(.467,.68) and (.533,.68) (UV-coded probe render). In two small texel boxes, pixels whose luminance deviates from a 41 px median background
# by more than thr are replaced by that background (feathered).
import sys, cv2, numpy as np
from pathlib import Path
root = Path(__file__).resolve().parents[1]; src, dst = sys.argv[1:3]; o = dict(a.split('=') for a in sys.argv[3:]); thr = float(o.get('thr', 10))
t = cv2.imread(str(root / f'build/{src}_tex_final.png')); out = t.astype(np.float32)
BOX = [(1890, 1960, 1225, 1365), (2135, 2205, 1225, 1365)] + ([(1715, 1752, 1305, 1360), (2352, 2382, 1280, 1335)] if o.get('extra') == '1' else [])   # extra: dark shards under the outer eyes (judge 'blotch under the eye')
for x0, x1, y0, y1 in BOX:
    P = 30; c = t[y0 - P:y1 + P, x0 - P:x1 + P]; bg = cv2.medianBlur(c, 41).astype(np.float32)
    d = np.abs(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY).astype(np.float32) - cv2.cvtColor(bg.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32))
    m = np.zeros(d.shape, np.float32); m[P:-P, P:-P] = (d[P:-P, P:-P] > thr); m = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5))), (0, 0), 1.5) * 1.5, 0, 1)
    out[y0 - P:y1 + P, x0 - P:x1 + P] = c * (1 - m[..., None]) + bg * m[..., None]
cv2.imwrite(str(root / f'build/{dst}_tex_final.png'), out.clip(0, 255).astype(np.uint8)); print('CANTHFIX', src, dst, o, flush=True)
