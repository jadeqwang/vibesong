#!/usr/bin/env python3
"""Gridded crops of RAW takes (own pixel coords; 20 px grid, labels every 100) for scale-free hand measurement. usage: rawgrid.py OUT FILE[:x0,y0,x1,y1] ..."""
import sys
from PIL import Image, ImageDraw
out = sys.argv[1]; tiles = []
for arg in sys.argv[2:]:
    f, _, box = arg.partition(":"); box = tuple(map(int, box.split(","))) if box else (150, 250, 900, 1000)
    im = Image.open(f).convert("RGB").crop(box); d = ImageDraw.Draw(im); x0, y0 = box[:2]
    for x in range((x0 // 20 + 1) * 20, box[2], 20):
        d.line([(x - x0, 0), (x - x0, im.height)], fill=(255, 0, 0) if x % 100 == 0 else (255, 205, 205))
        if x % 100 == 0: d.text((x - x0 + 2, 2), str(x), fill=(220, 0, 0))
    for y in range((y0 // 20 + 1) * 20, box[3], 20):
        d.line([(0, y - y0), (im.width, y - y0)], fill=(0, 0, 255) if y % 100 == 0 else (205, 205, 255))
        if y % 100 == 0: d.text((2, y - y0 + 2), str(y), fill=(0, 0, 220))
    d.text((10, im.height - 14), f.split("/")[-1], fill=(0, 0, 0))
    tiles.append(im.resize((600, round(600 * im.height / im.width))))
h = max(t.height for t in tiles); W = Image.new("RGB", (600 * min(3, len(tiles)), h * ((len(tiles) + 2) // 3)), "white")
for k, t in enumerate(tiles): W.paste(t, ((k % 3) * 600, (k // 3) * h))
W.save(out)
