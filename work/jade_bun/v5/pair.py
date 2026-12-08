#!/usr/bin/env python3
"""pair.py OUT VIEW:TAKE ... : contact sheet v4 | takes (composited al/ images), head region, for picking."""
import sys
from PIL import Image, ImageDraw
R = "/home/jade/Documents/vibesong"; D = R + "/work/jade_bun/v5"
out, items = sys.argv[1], sys.argv[2:]; rows = {}
for it in items:
    v, t = it.split(":"); rows.setdefault(v, []).append(t)
TW, TH = 420, 470; nc = 1 + max(len(x) for x in rows.values())
W = Image.new("RGB", (TW * nc, TH * len(rows)), "white"); d = ImageDraw.Draw(W)
for r, (v, ts) in enumerate(rows.items()):
    srcs = [("v4", f"{R}/assets/concepts/jade_turn_r2_bun/v4/head_{v}.png")] + [(t, f"{D}/al/head_{v}_{t}.png" if not t.startswith("/") else t) for t in ts]
    for c, (lab, s) in enumerate(srcs):
        im = Image.open(s).convert("RGB").crop((60, 120, 964, 1130)).resize((TW, TH)); W.paste(im, (c * TW, r * TH)); d.text((c * TW + 4, r * TH + 4), f"{v} {lab}", fill=(220, 0, 0))
W.save(out, quality=88)
