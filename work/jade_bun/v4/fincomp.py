#!/usr/bin/env python3
"""fincomp.py NAME TAKE: align raw/head_NAME_fTAKE.png onto fix/pad_NAME_pre.png, and take its pixels only inside the tip-fix
mask (fix/head_NAME_pre_fixmask.png, feathered); everything else stays the pre-fix composite. -> al/head_NAME_fTAKE.png"""
import sys, json, subprocess, numpy as np
from PIL import Image, ImageFilter
R = "/home/jade/Documents/vibesong"; D = R + "/work/jade_bun/v4"
n, t = sys.argv[1], sys.argv[2]; v = n.rsplit("_", 1)[0].replace("backw", "back")
L = json.load(open(R + "/work/jade_bun/v2/landmarks.json"))[f"head_{v}"]; H = L["chin"] - L["top"]
y0 = (L["chin"] - 40 if v == "back" else L["top"] + int(0.45 * H)) + 128
alp = f"{D}/al/head_{n}_f{t}_al.png"
o = subprocess.run([R + "/.venv/bin/python", R + "/work/jade_bun/tools/align.py", f"{D}/fix/pad_{n}_pre.png", f"{D}/raw/head_{n}_f{t}.png", alp, str(y0)], capture_output=True, text=True).stdout.split()
P = np.asarray(Image.open(f"{D}/fix/head_{n}_pre.png").convert("RGB")).astype(float)
N = np.asarray(Image.open(alp).convert("RGB")).astype(float)[128:1408]
m = Image.open(f"{D}/fix/head_{n}_pre_fixmask.png").filter(ImageFilter.GaussianBlur(6))
w = np.asarray(m).astype(float)[..., None] / 255
Image.fromarray((P * (1 - w) + N * w).round().astype(np.uint8)).save(f"{D}/al/head_{n}_f{t}.png")
print(n, t, "align", *o)
