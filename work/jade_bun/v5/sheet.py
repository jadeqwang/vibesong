#!/usr/bin/env python3
"""sheet.py: assets/concepts/jade_turn_r2_bun/v5/sheet.jpg. One row per view: RW origin bun sheet crop | paper turnaround crop |
v4 | v5 (the crops as given to the model: mirrored / eraser hues swapped to the one 3D layout where noted)."""
from PIL import Image, ImageDraw
R = "/home/jade/Documents/vibesong"; B = R + "/assets/concepts/jade_turn_r2_bun"; I = R + "/work/jade_bun/v4/in"
V = ["front", "high_front", "q34_l", "q34_r", "profile_l", "profile_r", "back"]
note = {"q34_l": "erasers swapped", "q34_r": "mirrored", "profile_l": "erasers swapped", "profile_r": "swapped+mirrored", "back": "paper mirrored; no origin back"}
TW, TH = 360, 420; W = Image.new("RGB", (TW * 4, 30 + TH * len(V)), "white"); d = ImageDraw.Draw(W)
for i, h in enumerate(["RW origin bun sheet", "paper turnaround", "v4", "v5"]): d.text((i * TW + 8, 8), h, fill=(0, 0, 0))
def fit(im):
    im = im.convert("RGB"); im.thumbnail((TW, TH)); c = Image.new("RGB", (TW, TH), "white"); c.paste(im, ((TW - im.width) // 2, (TH - im.height) // 2)); return c
for r, v in enumerate(V):
    y = 30 + r * TH
    tiles = [None if v == "back" else Image.open(f"{I}/rw_{v}.png"), Image.open(f"{I}/pt_{v}.png"),
             Image.open(f"{B}/v4/head_{v}.png").crop((0, 100, 1024, 1034)), Image.open(f"{B}/v5/head_{v}.png").crop((0, 100, 1024, 1034))]
    for c, t in enumerate(tiles):
        if t is not None: W.paste(fit(t), (c * TW, y))
    d.text((8, y + 6), v + ("  (" + note[v] + ")" if v in note else ""), fill=(200, 0, 0))
W.save(B + "/v5/sheet.jpg", quality=88); print("ok")
