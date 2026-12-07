#!/usr/bin/env python3
"""Gridded crops (x 100-1000, y 100-900 of the r2 padded frame) of aligned takes for hand-measuring the bun. usage: bungrid.py OUT FILE..."""
import sys
from PIL import Image, ImageDraw
out = sys.argv[1]; tiles = []
for f in sys.argv[2:]:
    im = Image.open(f).convert("RGB").crop((100, 100, 1000, 900)); d = ImageDraw.Draw(im)
    for x in range(100, 1001, 20):
        X = x - 100; d.line([(X, 0), (X, 800)], fill=(255, 0, 0) if x % 100 == 0 else (255, 200, 200))
        if x % 100 == 0: d.text((X + 2, 2), str(x), fill=(220, 0, 0))
    for y in range(100, 901, 20):
        Y = y - 100; d.line([(0, Y), (900, Y)], fill=(0, 0, 255) if y % 100 == 0 else (200, 200, 255))
        if y % 100 == 0: d.text((2, Y + 2), str(y), fill=(0, 0, 220))
    d.text((300, 780), f.split("/")[-1], fill=(0, 0, 0))
    tiles.append(im.resize((630, 560)))
W = Image.new("RGB", (630 * min(3, len(tiles)), 560 * ((len(tiles) + 2) // 3)), "white")
for k, t in enumerate(tiles): W.paste(t, ((k % 3) * 630, (k // 3) * 560))
W.save(out)
