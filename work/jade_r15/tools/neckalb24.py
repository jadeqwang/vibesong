# neckalb24.py TAG EXTRA : r23 skin. Extra share EXTRA of the frozen r22 neck albedo gain (S23_NECKMASK 'alb', linear-light log gain per texel) on build/TAG_tex_final.png, alpha kept.
# Run right AFTER neckpaint23 apply (which applies +0.5 of it) and BEFORE neckalpha21. Gate in the build: S24_NECKALB=-1.0 (total share = 0.5 + EXTRA = -0.5).
# Why: r22 applied +0.5 of the field (it darkens); tools/tonecheck.py's plain-neck disc then read render 4.5 / 3.9 / 3.0 L DARKER than the drawing (front / 3-4 l / 3-4 r).
# A share sweep on the n5 recipe was linear: total +1.0 -> dL -6.9, +0.75 -> -5.9, +0.5 -> -4.6, 0 -> -2.6, -0.5 -> -0.4 (neck dE00 4.4 -> 0.5 / 1.0 / 1.2), front lpips
# .0286 -> .0280, profile_r .0940 -> .0928, q34_low .0615 -> .0601 (q34_high +.001). neckpaint23 itself ignores alb <= 0, hence this separate step.
import sys, os, numpy as np, cv2
W = '/home/jade/Documents/vibesong/work/jade_r15'; TAG, ex = sys.argv[1], float(sys.argv[2]); g = np.load(os.environ.get('S23_NECKMASK', f'{W}/build/neck23_mask.npz'))
pt = f'{W}/build/{TAG}_tex_final.png'; tex = cv2.imread(pt, cv2.IMREAD_UNCHANGED); x = tex[..., :3].astype(np.float32) / 255; ln_ = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4) * np.exp(-g['alb'].astype(np.float32) * ex)
tex[..., :3] = (255 * np.where(ln_ <= 0.0031308, ln_ * 12.92, 1.055 * np.clip(ln_, 1e-6, None) ** (1 / 2.4) - 0.055)).clip(0, 255).round().astype(np.uint8); cv2.imwrite(pt, tex); print('NECKALB24', TAG, 'extra share', ex, 'texels touched', int((np.abs(g['alb']) > 1e-3).any(-1).sum() if g['alb'].ndim == 3 else (np.abs(g['alb']) > 1e-3).sum()), 'channels', tex.shape[2])
