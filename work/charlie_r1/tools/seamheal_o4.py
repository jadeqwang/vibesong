# seamheal_o4.py SRC DST [band=24] [sigma=8] (Opus cover 4): the necksmooth mask boundary (build/necksmooth_uv.npz) leaves a faint line where the blurred
# under-jaw texture meets the untouched chin/jaw texels. Blend a normalised-conv blur (sigma px, valid texels = build/seamall_uv.npz faces) into a band of
# +-band px around that boundary, weight a smooth tent across the band.
import sys, cv2, numpy as np
from pathlib import Path
root = Path(__file__).resolve().parents[1]; src, dst = sys.argv[1:3]; o = dict(a.split('=') for a in sys.argv[3:]); bd = int(o.get('band', 24)); sg = float(o.get('sigma', 8))
tex = cv2.imread(str(root / f'build/{src}_tex_final.png')); H, W = tex.shape[:2]
def mask(n):
    z = np.load(root / f'build/{n}.npz'); m = np.zeros((H, W), np.uint8)
    for k in z.files:
        q = z[k]; cv2.fillPoly(m, [np.c_[q[:, 0] * W, (1 - q[:, 1]) * H].astype(np.int32)], 1)
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
mn = mask('necksmooth_uv'); va = mask('seamall_uv').astype(np.float32)
dist_in = cv2.distanceTransform(mn, cv2.DIST_L2, 5); dist_out = cv2.distanceTransform(1 - mn, cv2.DIST_L2, 5); d = np.where(mn > 0, dist_in, dist_out)
w = (np.clip(1 - d / bd, 0, 1) * va); w = cv2.GaussianBlur(w, (0, 0), 3) * va
f = tex.astype(np.float32); num = cv2.GaussianBlur(f * va[..., None], (0, 0), sg); den = cv2.GaussianBlur(va, (0, 0), sg)[..., None]; sm = num / np.maximum(den, 1e-3)
out = (f * (1 - w[..., None]) + sm * w[..., None]).clip(0, 255).astype(np.uint8)
cv2.imwrite(str(root / f'build/{dst}_tex_final.png'), out); print('seamheal texels', int((w > .05).sum()), flush=True)
