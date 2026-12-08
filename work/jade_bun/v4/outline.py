#!/usr/bin/env python3
"""outline.py OUT VIEW IMG: IMG with the v3 hair/bun silhouette outline (red) drawn over it, crop of the head."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
R = "/home/jade/Documents/vibesong"; o, v, f = sys.argv[1:4]
def sil(p):
    a = np.asarray(Image.open(p).convert("RGB")).astype(float); m = ndimage.binary_opening((a @ [0.3, 0.59, 0.11]) < 70, iterations=2)
    return m
m = sil(f"{R}/assets/concepts/jade_turn_r2_bun/head_{v}.png"); e = m & ~ndimage.binary_erosion(m, iterations=2)
a = np.asarray(Image.open(f).convert("RGB")).copy(); a[e] = (255, 0, 0)
Image.fromarray(a).crop((0, 120, 1024, 900)).resize((614, 468)).save(o, quality=90)
