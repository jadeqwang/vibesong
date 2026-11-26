#!/usr/bin/env python3
"""pencil_closeup.py <vox.npz (raw P1 grid)> <out.png> : 2x2 sheet of the bun + pencils (front / back / left profile / q34),
shared smooth renderer (render_r9d), bg #cececa. Window fixed in world units (r9 390-grid landmarks), so files line up."""
import sys
sys.path.insert(0, '/home/jade/Documents/vibesong/engine/out/review/chars3d_r7/r9d/jade/work')
import closeups_sm as C
from PIL import Image, ImageDraw
V = C.load(sys.argv[1]); out = sys.argv[2]
tiles = []
for name, yaw in [('front', 0), ('back', 180), ('side (her left)', 270), ('q34', 315)]:
    p = out[:-4] + f'_{yaw}.png'
    C.shoot(V, C.W([69, 378, 22]), 26 * C.REF_VS, yaw, p)
    im = Image.open(p).resize((480, 480)); ImageDraw.Draw(im).text((8, 8), name, fill=(40, 40, 40)); tiles.append(im)
S = Image.new('RGB', (960, 960))
for i, t in enumerate(tiles):
    S.paste(t, ((i % 2) * 480, (i // 2) * 480))
S.save(out)
