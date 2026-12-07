#!/usr/bin/env python3
"""Alignment + measurement sheet for aligned takes: r2 | take | 50% blend, and the take gridded (20 px, labels every 100)
with the r2 landmarks drawn (hair top, chin, target bun-centre height 0.76 H in cyan). usage: check.py OUT VIEW:FILE ..."""
import sys, json
from PIL import Image, ImageDraw
V = "/home/jade/Documents/vibesong"; L = json.load(open(V + "/work/jade_bun/v2/landmarks.json"))
out = sys.argv[1]; rows = []
for arg in sys.argv[2:]:
    view, f = arg.split(":", 1)
    r2 = Image.open(f"{V}/work/jade_bun/in/{view}_pad.png").convert("RGB"); t = Image.open(f).convert("RGB")
    bl = Image.blend(r2, t, 0.5)
    g = t.copy(); d = ImageDraw.Draw(g); l = L[view]; H = l["chin"] - l["top"]
    for x in range(0, g.width, 20): d.line([(x, 0), (x, g.height)], fill=(255, 0, 0) if x % 100 == 0 else (255, 190, 190))
    for y in range(0, g.height, 20): d.line([(0, y), (g.width, y)], fill=(0, 0, 255) if y % 100 == 0 else (190, 190, 255))
    for x in range(0, g.width, 100): d.text((x + 2, 2), str(x), fill=(200, 0, 0))
    for y in range(0, g.height, 100): d.text((2, y + 2), str(y), fill=(0, 0, 200))
    for y, c in ((l["top"], (0, 160, 0)), (l["chin"], (0, 160, 0)), (l["chin"] - 0.76 * H, (0, 200, 220)), (l["top"] - 0.13 * H, (220, 120, 0))):
        d.line([(0, y), (g.width, y)], fill=c, width=3)
    if l.get("ear"): ex, ey = l["ear"]; d.ellipse([ex - 8, ey - 8, ex + 8, ey + 8], outline=(0, 160, 0), width=3)
    crop = (0, 0, 1024, 1100)
    row = [im.crop(crop).resize((410, 440)) for im in (r2, t, bl)] + [g.crop(crop).resize((700, 752))]
    rows.append(row)
W = Image.new("RGB", (410 * 3 + 700, 752 * len(rows)), "white")
for k, row in enumerate(rows):
    for j, im in enumerate(row): W.paste(im, (410 * j, 752 * k))
W.save(out); print(out)
