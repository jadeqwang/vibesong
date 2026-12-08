#!/usr/bin/env python3
"""audit.py: assets/concepts/jade_turn_r2_bun/v5/audit_crops_v5.jpg: per view, the bun/pencil region of v5 at 2x, and the face + locks at 0.5x (v4 | v5)."""
from PIL import Image, ImageDraw
B = "/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2_bun"
box = {"front": (250, 160, 780, 480), "high_front": (250, 180, 780, 500), "q34_l": (520, 140, 1024, 720), "q34_r": (0, 140, 520, 720),
       "profile_l": (620, 180, 1000, 800), "profile_r": (60, 180, 480, 800), "back": (200, 160, 860, 760)}
tiles = []
for v, b in box.items():
    for src in (f"{B}/v5/head_{v}.png",):
        im = Image.open(src).convert("RGB").crop(b); k = min(2.0, 700 / im.width, 640 / im.height); tiles.append((v + " v5 pencils/bun (2x)", im.resize((int(im.width * k), int(im.height * k)))))
    for lab, src in (("v4 face", f"{B}/v4/head_{v}.png"), ("v5 face+locks", f"{B}/v5/head_{v}.png")):
        tiles.append((f"{v} {lab}", Image.open(src).convert("RGB").crop((112, 380, 912, 1160)).resize((400, 390))))
W = Image.new("RGB", (700 + 800, 660 * len(box)), "white"); d = ImageDraw.Draw(W)
for r in range(len(box)):
    t0, t1, t2 = tiles[3 * r:3 * r + 3]
    W.paste(t0[1], (0, r * 660 + 16)); d.text((4, r * 660 + 2), t0[0], fill=(200, 0, 0))
    W.paste(t1[1], (700, r * 660 + 16)); d.text((704, r * 660 + 2), t1[0], fill=(200, 0, 0))
    W.paste(t2[1], (1100, r * 660 + 16)); d.text((1104, r * 660 + 2), t2[0], fill=(200, 0, 0))
W.save(f"{B}/v5/audit_crops_v5.jpg", quality=88); print("ok")
