"""texclean.py TEXDIR [cfg.json]: skin.png from skin_raw.png + snap_mask.png (R = fit snap weight, G = feature zones).
Outside the feature zones (eyes, brows, lips, nose), texels that are not skin (fused hair locks, baked shadows, tear drips)
and texels where the fit did not snap (under the hair) are replaced by a smooth skin fill (normalised convolution of the
clean skin texels, so blush and gradients carry over). Inside feature zones the painted texture is kept. cfg delight=1
(default) uses the smooth fill for ALL plain skin, which removes baked light and hair-lock shadows."""
import sys, os, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
D = sys.argv[1]; C = json.load(open(sys.argv[2])).get('texclean', {}) if len(sys.argv) > 2 else {}
P = np.asarray(Image.open(os.path.join(D, 'skin_raw.png')).convert('RGBA')).astype(float) / 255
M = np.asarray(Image.open(os.path.join(D, 'snap_mask.png')).convert('RGB')).astype(float) / 255
snap, feat = M[..., 0], M[..., 1]; rgb, a = P[..., :3], P[..., 3] > 0.5
core = a & (snap > 0.95) & (feat < 0.05)
skin = np.median(rgb[core], 0)
dist = np.linalg.norm(rgb - skin, axis=2); lum = rgb @ [0.3, 0.59, 0.11]
good = a & (snap > C.get('snap_lo', 0.6)) & (dist < C.get('skin_tol', 0.13)) & (lum > skin @ [0.3, 0.59, 0.11] * C.get('lum_ratio', 0.72))
good = ndi.binary_erosion(good, iterations=2)
sig = C.get('fill_sigma', 24)
num = np.stack([ndi.gaussian_filter(rgb[..., k] * good, sig) for k in range(3)], -1); den = ndi.gaussian_filter(good.astype(float), sig)[..., None]
fill = np.where(den > 1e-3, num / np.maximum(den, 1e-6), skin)
fill = np.where(den > 0.02, fill, skin)
keep = np.clip(np.maximum(feat, good.astype(float) * (1 - C.get('delight', 1.0))), 0, 1)   # delight=1: all plain skin is the smooth fill (no baked shadows)
keep = ndi.gaussian_filter(keep, 1.5)
out = keep[..., None] * rgb + (1 - keep[..., None]) * fill
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(os.path.join(D, 'skin.png'))
Image.fromarray((keep * 255).astype(np.uint8)).save(os.path.join(D, 'keep_mask.png'))
print('TEXCLEAN skin', (skin * 255).round(), 'kept', float(keep.mean()))
