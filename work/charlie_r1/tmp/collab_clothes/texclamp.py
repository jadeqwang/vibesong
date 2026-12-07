"""Clamp garment-texture luminance to [LO, HI] x the median of the painted texels (xcc). Removes dark strips/specks picked up
from drawing shadows or inpaint seepage; keeps hue and fine grain (rescales RGB by the clamped/actual luminance ratio). Then pads islands 24 px outward.
usage: texclamp.py IN.png OUT.png [LO=0.72] [HI=1.3]"""
import sys, numpy as np, cv2
im = cv2.imread(sys.argv[1]).astype(np.float32); lo = float(sys.argv[3]) if len(sys.argv) > 3 else 0.72
hi = float(sys.argv[4]) if len(sys.argv) > 4 else 1.3
lum = im.mean(2); isl = lum > 4                       # islands (background of the atlas is black)
med = np.median(lum[isl]); cl = np.clip(lum, lo*med, hi*med)
r = np.where(isl, cl/np.maximum(lum, 1e-3), 1.0)
out = np.clip(im*r[..., None], 0, 255).astype(np.uint8)
# edge padding: grow island colours 24 px into the black atlas background (no dark bleed on UV seams via filtering/mipmaps)
from scipy.ndimage import distance_transform_edt
dist, (iy, ix) = distance_transform_edt(~isl, return_indices=True)
grow = (~isl) & (dist <= 24); out[grow] = out[iy[grow], ix[grow]]
print(sys.argv[1], 'median lum %.1f, texels clamped dark %.3f%% bright %.3f%%' % (med, 100*(isl & (lum < lo*med)).mean(), 100*(isl & (lum > hi*med)).mean()))
cv2.imwrite(sys.argv[2], out)
