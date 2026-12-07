#!/usr/bin/env python3
"""Manual alignment (scale s, shift dx dy) of a take onto the r2 padded frame, same convention as tools/align.py.
usage: place.py PAD TAKE OUT s dx dy"""
import sys, numpy as np
from PIL import Image
pad, take = Image.open(sys.argv[1]).convert("RGB"), Image.open(sys.argv[2]).convert("RGB")
s, dx, dy = float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
t = take.resize((round(take.size[0] * s), round(take.size[1] * s)), Image.LANCZOS)
bg = tuple(int(c) for c in np.median(np.asarray(pad)[:20].reshape(-1, 3), 0))
out = Image.new("RGB", pad.size, bg); out.paste(t, (dx, dy)); out.save(sys.argv[3])
