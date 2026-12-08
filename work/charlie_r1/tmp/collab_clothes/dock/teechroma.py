"""Tee texture chroma clamp (xcc20): the charcoal tee is near-neutral; projected texels with colour fringes (teal / red streaks
from the drawing, e.g. the speck on the back right sleeve) are pulled to the median tee chroma. Luminance untouched. Also pads outside the UV islands (no dark mipmap bleed = no hem teeth).
usage: teechroma.py IN.png OUT.png [keep=0.25] [cap=4]  (a,b = med + keep*(a,b - med), then |delta| capped at cap Lab units)"""
import sys, numpy as np, cv2
im = cv2.imread(sys.argv[1]); K = float(sys.argv[3]) if len(sys.argv) > 3 else 0.25; C = float(sys.argv[4]) if len(sys.argv) > 4 else 4
lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32); ab = lab[..., 1:]
valid = im.sum(-1) > 0; med = np.median(ab[valid], 0)
d = (ab - med)*K; n = np.linalg.norm(d, axis=-1, keepdims=True); d *= np.minimum(1, C/np.maximum(n, 1e-6))
before = np.linalg.norm(ab - med, axis=-1)[valid]
lab[..., 1:] = med + d; out = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
# xcc25: pad outside the UV islands with the tee's median colour (nearest-island fill, 2 passes) - the black background
# bled into the mipmaps along the zigzag island borders = the dark 'teeth' at the hem
iv = valid.astype(np.uint8); fill = cv2.inpaint(out, (1-iv)*cv2.dilate(iv, np.ones((3, 3), np.uint8), iterations=24), 5, cv2.INPAINT_TELEA)
near = cv2.dilate(iv, np.ones((3, 3), np.uint8), iterations=24) > 0
medc = np.median(out[valid], 0).astype(np.uint8)
out = np.where(valid[..., None], out, np.where(near[..., None], fill, medc)); cv2.imwrite(sys.argv[2], out)
print('TEECHROMA med ab', med.round(1), 'chroma dev p99 %.1f max %.1f -> cap %.1f' % (np.percentile(before, 99), before.max(), C), '->', sys.argv[2])
