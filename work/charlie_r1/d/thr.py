"""thr.py EVALDIR : supervised cap/skin threshold for a generated model, from its aligned front (al_front.png from a first ov.py pass):
cap pixels = warm pixels in rows < 250 (above the drawing's brim), face pixels = warm pixels in rows 400-650; threshold on (R-G)/(G-B)
minimising misclassification. Prints the threshold (pass it as ov.py's 3rd arg)."""
import sys, numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1] + '/al_front.png').convert('RGB')).astype(float); R, G, B = a[..., 0], a[..., 1], a[..., 2]
w = (R > 140) & (G > 80) & (B > 50) & (R - B > 30) & (R - G > 12); r = (R - G) / np.maximum(G - B, 1)
c = r[:250][w[:250]]; f = r[400:650][w[400:650]]
if len(c) < 500: print(0.0); sys.exit()
ts = np.arange(0.9, 2.0, 0.01); err = [(c > t).mean() + (f <= t).mean() for t in ts]; i = int(np.argmin(err))
print(round(float(ts[i]), 2), file=sys.stdout); print('cap n', len(c), 'face n', len(f), 'err', round(err[i], 3), file=sys.stderr)
