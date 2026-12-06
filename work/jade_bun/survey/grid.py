#!/usr/bin/env python3
"""crop + grid for hand measurement. usage: grid.py IMG x0 y0 x1 y1 OUT [scale] [step]"""
import sys
from PIL import Image, ImageDraw
im = Image.open(sys.argv[1]).convert("RGB")
x0, y0, x1, y1 = map(int, sys.argv[2:6]); out = sys.argv[6]
sc = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0; st = int(sys.argv[8]) if len(sys.argv) > 8 else 20
c = im.crop((x0, y0, x1, y1)); c = c.resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS)
d = ImageDraw.Draw(c)
for x in range((x0 // st) * st, x1 + 1, st):
    if x < x0: continue
    X = (x - x0) * sc; big = x % (st * 5) == 0
    d.line([(X, 0), (X, c.height)], fill=(255, 0, 0) if big else (255, 160, 160), width=1)
    if big: d.text((X + 2, 2), str(x), fill=(200, 0, 0))
for y in range((y0 // st) * st, y1 + 1, st):
    if y < y0: continue
    Y = (y - y0) * sc; big = y % (st * 5) == 0
    d.line([(0, Y), (c.width, Y)], fill=(0, 0, 255) if big else (160, 160, 255), width=1)
    if big: d.text((2, Y + 2), str(y), fill=(0, 0, 200))
c.save(out)
