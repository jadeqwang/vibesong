# Opus cover 3 2026-12-05: cap (or SRC=hair/fringe.jpg etc.) texture tone. python tools/captone.py OUT.png C S G [warm]
# local contrast xC around a 12 px blur (felt grain), saturation xS, dark seam gashes lifted by G toward the blur,
# optional warm = multiply R,G,B by (1+warm, 1, 1-warm) (the drawn felt is warmer than the Rodin atlas)
import sys, cv2, numpy as np
from pathlib import Path
W = Path(__file__).resolve().parents[1]
out, C, S, G = sys.argv[1], *map(float, sys.argv[2:5]); warm = float(sys.argv[5]) if len(sys.argv) > 5 else 0
import os; rgb = cv2.imread(str(W / os.environ.get('SRC', 'hair/cap.jpg')))[:, :, ::-1].astype(np.float32) / 255
blur = cv2.GaussianBlur(rgb, (0, 0), 12); lum = rgb.mean(2); bl = blur.mean(2)
gash = np.clip(((bl - lum) / np.maximum(bl, 1e-3) - .2) / .3, 0, 1)
rgb = rgb + (blur - rgb) * (G * gash)[..., None]
rgb = blur + (rgb - blur) * C
m = rgb.mean(2, keepdims=True); rgb = m + (rgb - m) * S
rgb = rgb * np.array([1 + warm, 1, 1 - warm], np.float32)
cv2.imwrite(str(W / out), (np.clip(rgb, 0, 1)[:, :, ::-1] * 255).astype(np.uint8)); print('gash px', int((gash > .3).sum()))
