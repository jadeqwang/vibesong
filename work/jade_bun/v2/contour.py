#!/usr/bin/env python3
"""Draw the hair-silhouette contour (luma<70) in red on aligned views + 20 px grid, crop to head. usage: contour.py OUT FILE:x0,y0,x1,y1 ..."""
import sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
tiles = []
for arg in sys.argv[2:]:
    f, box = arg.split(":"); box = tuple(map(int, box.split(",")))
    im = Image.open(f).convert("RGB"); a = np.asarray(im).astype(float)
    m = (0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]) < 70
    m = ndimage.binary_closing(m, iterations=3); m = ndimage.binary_opening(m, iterations=2)
    lab, n = ndimage.label(m); s = ndimage.sum(m, lab, range(1, n + 1)); m = lab == (np.argmax(s) + 1)
    edge = m & ~ndimage.binary_erosion(m, iterations=2)
    b = np.asarray(im).copy(); b[edge] = (255, 0, 0); im = Image.fromarray(b).crop(box); d = ImageDraw.Draw(im)
    x0, y0 = box[:2]
    for x in range((x0 // 20 + 1) * 20, box[2], 20):
        d.line([(x - x0, 0), (x - x0, im.height)], fill=(0, 120, 255) if x % 100 == 0 else (190, 220, 255))
        if x % 100 == 0: d.text((x - x0 + 2, 2), str(x), fill=(0, 0, 200))
    for y in range((y0 // 20 + 1) * 20, box[3], 20):
        d.line([(0, y - y0), (im.width, y - y0)], fill=(0, 160, 0) if y % 100 == 0 else (200, 240, 200))
        if y % 100 == 0: d.text((2, y - y0 + 2), str(y), fill=(0, 120, 0))
    tiles.append(im.resize((560, round(560 * im.height / im.width))))
h = max(t.height for t in tiles); W = Image.new("RGB", (560 * min(3, len(tiles)), h * ((len(tiles) + 2) // 3)), "white")
for k, t in enumerate(tiles): W.paste(t, ((k % 3) * 560, (k // 3) * h))
W.save(sys.argv[1])
