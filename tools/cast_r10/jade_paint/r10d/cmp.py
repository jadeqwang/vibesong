#!/usr/bin/env python3
"""cmp.py out.png box(x0,y0,x1,y1) scale img... : crop the same box from each image, side by side"""
import sys
from PIL import Image
out = sys.argv[1]; b = tuple(int(v) for v in sys.argv[2].split(',')); s = float(sys.argv[3]); ims = sys.argv[4:]
cs = [Image.open(p).convert('RGB').crop(b) for p in ims]
cs = [c.resize((int(c.width * s), int(c.height * s)), Image.NEAREST) for c in cs]
W = Image.new('RGB', (sum(c.width for c in cs) + 8 * (len(cs) - 1), cs[0].height), (255, 255, 255)); x = 0
for c in cs: W.paste(c, (x, 0)); x += c.width + 8
W.save(out)
