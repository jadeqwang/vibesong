#!/usr/bin/env python3
"""front map (first voxel from +z) of a box, scaled, with grid labels.  facemap.py npz x0 x1 y0 y1 out.png [S]"""
import sys, numpy as np
from PIL import Image, ImageDraw
p, x0, x1, y0, y1, out = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]
S = int(sys.argv[7]) if len(sys.argv) > 7 else 14
z = np.load(p); occ = z['occ'][x0:x1, y0:y1]; rgb = z['rgb'][x0:x1, y0:y1]
Z = occ.shape[2]; has = occ.any(2); zf = Z - 1 - np.argmax(occ[:, :, ::-1], 2)
im = Image.new('RGB', ((x1 - x0) * S, (y1 - y0) * S), (206, 206, 202)); d = ImageDraw.Draw(im)
for i in range(x1 - x0):
    for j in range(y1 - y0):
        if has[i, j]:
            c = tuple(int(v) for v in rgb[i, j, zf[i, j]]); py = (y1 - y0 - 1 - j) * S
            d.rectangle([i * S, py, i * S + S - 1, py + S - 1], fill=c)
for j in range(0, y1 - y0, 2): d.text((1, (y1 - y0 - 1 - j) * S), str(j + y0), fill=(255, 0, 0))
for i in range(0, x1 - x0, 4): d.text((i * S + 1, 1), str(i + x0), fill=(0, 160, 255))
im.save(out)
