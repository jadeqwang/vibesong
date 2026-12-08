#!/usr/bin/env python3
"""grid.py IMG OUT x0 y0 x1 y1 [scale]: crop with a labelled 20/100 px grid (full-frame coordinates) for reading pencil points by hand."""
import sys
from PIL import Image, ImageDraw
f, o = sys.argv[1:3]; x0, y0, x1, y1 = map(int, sys.argv[3:7]); k = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
im = Image.open(f).convert("RGB").crop((x0, y0, x1, y1)); im = im.resize((int(im.width * k), int(im.height * k)))
d = ImageDraw.Draw(im)
for x in range((x0 // 20 + 1) * 20, x1, 20):
    X = (x - x0) * k; d.line([(X, 0), (X, im.height)], fill=(0, 200, 255) if x % 100 == 0 else (150, 220, 255), width=1 if x % 100 else 2)
    if x % 100 == 0: d.text((X + 2, 2), str(x), fill=(255, 0, 0))
for y in range((y0 // 20 + 1) * 20, y1, 20):
    Y = (y - y0) * k; d.line([(0, Y), (im.width, Y)], fill=(0, 200, 255) if y % 100 == 0 else (150, 220, 255), width=1 if y % 100 else 2)
    if y % 100 == 0: d.text((2, Y + 2), str(y), fill=(255, 0, 0))
im.save(o, quality=92)
