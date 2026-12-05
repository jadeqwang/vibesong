"""lipring.py TAG [cx=2048 cy=1912 rx=74 ry=78 w=24] : Opus interim (2026-12-05). The inner-lip rim texels round the mouth hole of the atlas carry
bright specks from the fit (white/cyan dots); in the closed mouth they line the lip seam and read as a white glint (judges' "glossy lip seam").
Ring between the hole ellipse and +w texels: median-filtered (11) and clamped to the ring's 40th-percentile luminance (no bright specks).
Backup TAG_tex_final_pre_lip.png."""
import sys, shutil, cv2, numpy as np
W = '/home/jade/Documents/vibesong/work/charlie_r1'; TAG = sys.argv[1]; o = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a)
cx, cy, rx, ry, w = [float(o.get(k, d)) for k, d in (('cx', 2048), ('cy', 1912), ('rx', 74), ('ry', 78), ('w', 12))]
p = f'{W}/build/{TAG}_tex_final.png'; shutil.copy(p, f'{W}/build/{TAG}_tex_final_pre_lip.png'); a = cv2.imread(p)
yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
e_in = np.sqrt(((xx - cx) / (rx - 4)) ** 2 + ((yy - cy) / (ry - 4)) ** 2); e_out = np.sqrt(((xx - cx) / (rx + w)) ** 2 + ((yy - cy) / (ry + w)) ** 2)
ring = (e_in > 1) & (e_out < 1)
y0, y1, x0, x1 = int(cy - ry - w - 20), int(cy + ry + w + 20), int(cx - rx - w - 20), int(cx + rx + w + 20)
sub = a[y0:y1, x0:x1].copy(); med = cv2.medianBlur(sub, 11).astype(np.float32); rg = ring[y0:y1, x0:x1]
col = o.get('col'); cap = 0.0
if col: new = np.zeros_like(med) + np.array([float(v) for v in col.split(',')], np.float32)   # col=B,G,R : flat seam colour
else:
    lum = med.mean(2); cap = np.percentile(lum[rg], 60); new = med * np.minimum(1.0, cap / np.maximum(lum, 1))[..., None]
soft = cv2.GaussianBlur(rg.astype(np.float32), (0, 0), 2)[..., None]
sub = sub * (1 - soft) + new * soft; a[y0:y1, x0:x1] = np.rint(sub).clip(0, 255).astype(np.uint8); cv2.imwrite(p, a); print('lipring', TAG, int(ring.sum()), 'texels, cap', round(float(cap), 1))
