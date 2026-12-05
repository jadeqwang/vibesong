# grain_o4.py SRC DST [amp=.03] [s1=1.2] [s2=4] [seed=7] (Opus cover 4): subtle NON-freckle pore grain baked into the skin texture (judge tell 'no pore grain').
# Multiplicative luminance noise: band-passed white noise (gauss s1 minus gauss s2, normalised to unit std) * amp, same factor on B,G,R (no hue speckle,
# no dark spots: clipped at +-2 std so nothing reads as a freckle). Canon: no freckles (metric/run15.py defreckles the drawings too).
import sys, cv2, numpy as np
from pathlib import Path
root = Path(__file__).resolve().parents[1]; src, dst = sys.argv[1:3]; o = dict(a.split('=') for a in sys.argv[3:])
amp, s1, s2, seed = float(o.get('amp', .03)), float(o.get('s1', 1.2)), float(o.get('s2', 4)), int(o.get('seed', 7))
tex = cv2.imread(str(root / f'build/{src}_tex_final.png')).astype(np.float32); H, W = tex.shape[:2]
n = np.random.default_rng(seed).standard_normal((H, W)).astype(np.float32); b = cv2.GaussianBlur(n, (0, 0), s1) - cv2.GaussianBlur(n, (0, 0), s2); b = np.clip(b / b.std(), -2, 2)
out = (tex * (1 + amp * b)[..., None]).clip(0, 255).astype(np.uint8); cv2.imwrite(str(root / f'build/{dst}_tex_final.png'), out); print('GRAIN', src, dst, o, flush=True)
