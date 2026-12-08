#!/usr/bin/env python3
"""ghost.py NAME IN OUT: remove faint ghosts of the moved pencil pieces: inside the old-piece areas (fix/head_NAME_pre_zones.npy,
dilated 8, minus the new piece dilated 3), pixels that are not hair-dark (lum > 95) are refilled from the surrounding plain
background (normalised Gaussian of nearby background-coloured pixels); hair strands stay."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
D = "/home/jade/Documents/vibesong/work/jade_bun/v4"
n, fi, fo = sys.argv[1:4]
a = np.asarray(Image.open(fi).convert("RGB")).astype(float)
zs = [np.load(f"{D}/fix/head_{n}_pre_zones.npy")]
if n == "backw_a": zs.append(np.load(f"{D}/fix/head_back_a_rot_zones.npy"))
old = np.any([z[0] for z in zs], 0); new = np.any([z[1] for z in zs], 0)
zone = ndimage.binary_dilation(old, iterations=8) & ~ndimage.binary_dilation(new, iterations=3)
lum = a @ [0.3, 0.59, 0.11]; bgc = np.median(a[:40].reshape(-1, 3), 0)
bgm = abs(a - bgc).max(2) < 10
bad = zone & (lum > 95) & ~bgm
good = bgm & ~zone
w = ndimage.gaussian_filter(good.astype(float), 10)
fill = np.stack([ndimage.gaussian_filter(a[..., c] * good, 10) for c in range(3)], -1) / np.maximum(w, 1e-3)[..., None]
fill = np.where((w < 0.05)[..., None], bgc, fill)
m = ndimage.gaussian_filter(bad.astype(float), 1.0)[..., None]
out = a * (1 - m) + fill * m
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(fo); print(n, "ghost px", int(bad.sum()))
