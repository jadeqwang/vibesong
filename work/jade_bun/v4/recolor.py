#!/usr/bin/env python3
"""recolor.py IMG OUT TIPX TIPY BASEX BASEY [LEN]: make the pink-eraser pencil's point a plain graphite core: inside the cone from
the sharpened point back LEN px (default 34) toward the base, saturated non-wood pixels (the rainbow stripes the model keeps
painting) become dark grey with their shading kept. Only touches pixels within 12 px of the axis."""
import sys, numpy as np
from PIL import Image
f, o = sys.argv[1:3]; tx, ty, bx, by = map(float, sys.argv[3:7]); Lc = float(sys.argv[7]) if len(sys.argv) > 7 else 34
a = np.asarray(Image.open(f).convert("RGB")).astype(float)
yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(float)
u = np.array([bx - tx, by - ty]); u /= np.linalg.norm(u); n = np.array([-u[1], u[0]])
s = (xx - tx) * u[0] + (yy - ty) * u[1]; t = (xx - tx) * n[0] + (yy - ty) * n[1]
cone = (s > -4) & (s < Lc) & (abs(t) < 3 + s * 0.42)
sat = a.max(2) - a.min(2); lum = a @ [0.3, 0.59, 0.11]
wood = (a[..., 0] > 170) & (a[..., 1] > 130) & (a[..., 2] > 90) & (sat < 110) & (a[..., 0] - a[..., 2] < 120)
m = cone & (sat > 45) & ~wood
g = np.clip(lum * 0.45 + 25, 35, 110)
a[m] = np.stack([g[m], g[m], g[m] * 1.05], -1)
Image.fromarray(a.round().clip(0, 255).astype(np.uint8)).save(o); print("recoloured px", int(m.sum()))
