# dedither.py TAG [dsig=1.5] : r3 (from Jade r19 tonefix de-dither). The fitted texture carries texel-to-texel noise (dashed stripes on the cheeks: texels finer than a
# reference pixel, nothing constrained them). On plain skin (no edge nearby) texels take a DSIG-texel Gaussian; features (brows, lash, lips, nostrils) keep every texel.
import sys, cv2, numpy as np
W = '/home/jade/Documents/vibesong/work/max_r1'; TAG = sys.argv[1]; A = dict(a.split('=') for a in sys.argv[2:] if '=' in a); DS = float(A.get('dsig', 1.5))
def sstep(a, b_, x): tt = np.clip((x - a) / (b_ - a), 0, 1); return tt * tt * (3 - 2 * tt)
pt = f'{W}/build/{TAG}_tex_final.png'; tex = cv2.imread(pt).astype(np.float32) / 255.0
b2 = cv2.GaussianBlur(tex, (0, 0), 2.0); b6 = cv2.GaussianBlur(tex, (0, 0), 6.0); edge_ = cv2.GaussianBlur(np.abs(b2 - b6).max(-1), (0, 0), 3.0)
wd = (1 - sstep(float(A.get('e0', 0.012)), float(A.get('e1', 0.030)), edge_))[..., None]; tex = tex * (1 - wd) + cv2.GaussianBlur(tex, (0, 0), DS) * wd
cv2.imwrite(pt, (tex * 255 + 0.5).clip(0, 255).astype(np.uint8)); print('DEDITHER', TAG, 'share smoothed', round(float(wd.mean()), 3))
