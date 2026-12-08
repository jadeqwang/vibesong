#!/usr/bin/env python3
"""v5 refs: drawings rw_/pt_ copied from v4/in (same crops). Edit base = the v4 pick padded 1024x1280 -> 1024x1536 (in/base_VIEW.png)."""
import numpy as np
from PIL import Image
R = "/home/jade/Documents/vibesong"; O = R + "/work/jade_bun/v5/in"
for v in ["front", "high_front", "q34_l", "q34_r", "profile_l", "profile_r", "back"]:
    base = Image.open(f"{R}/assets/concepts/jade_turn_r2_bun/v4/head_{v}.png").convert("RGB")
    bg = tuple(int(x) for x in np.median(np.asarray(base)[:40].reshape(-1, 3), 0))
    pad = Image.new("RGB", (1024, 1536), bg); pad.paste(base, (0, 128)); pad.save(f"{O}/base_{v}.png")
print("ok")
