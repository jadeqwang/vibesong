#!/usr/bin/env python3
"""comp.py VIEW TAKE: align raw/head_VIEW_TAKE.png onto the padded v4 pick (in/base_VIEW.png; tools/align.py on face/jacket edges),
crop to 1024x1280 and composite: v4 pixels EXACTLY (hard, weight 0) in the face core (v4 skin eroded 34 px), the jacket (below chin
+ 0.10 H) and the pencil mask (in/pmask_VIEW.png); feathered only outward from those. New pixels for the hair (locks, bun) and the
background around the head; on the outer cheeks/temples only where the take paints hair over v4 skin (the locks).
Reports: changed px vs v4 inside the face core and the pencil mask (must be 0), and pencil-coloured px the take added outside the
pencil mask in the hair/background zone (extra/moved pencils). -> al/head_VIEW_TAKE.png, al/..._mask.png, al/comp.jsonl"""
import sys, json, subprocess, numpy as np
from PIL import Image
from scipy import ndimage
R = "/home/jade/Documents/vibesong"; D = R + "/work/jade_bun/v5"
v, t = sys.argv[1], sys.argv[2]; n = f"head_{v}_{t}"
base = f"{D}/in/base_{v}.png"; raw = f"{D}/raw/{n}.png"; alp = f"{D}/al/{n}_al.png"
L = json.load(open(R + "/work/jade_bun/v2/landmarks.json"))[f"head_{v}"]; H = L["chin"] - L["top"]
y0 = (L["chin"] - 40 if v == "back" else L["top"] + int(0.45 * H)) + 128
o = subprocess.run([R + "/.venv/bin/python", R + "/work/jade_bun/tools/align.py", base, raw, alp, str(y0)], capture_output=True, text=True).stdout.split()
A = np.asarray(Image.open(f"{R}/assets/concepts/jade_turn_r2_bun/v4/head_{v}.png").convert("RGB")).astype(float)
N = np.asarray(Image.open(alp).convert("RGB")).astype(float)[128:1408]
Cap = np.asarray(Image.open(f"{D}/in/pmask_{v}.png")) > 127            # wide capsule around each pencil piece
P = np.asarray(Image.open(f"{D}/in/ptight_{v}.png")) > 127             # tight pencil body (v4 pixels kept exactly)
lum = lambda a: a @ [0.3, 0.59, 0.11]
def skin(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r - b > 35) & (r > 140) & (g > 80) & (a.max(2) - a.min(2) < 150) & ~((r > 150) & (g > 100) & (b < 110) & (r - b > 90))
def face_core(a):
    sA = ndimage.binary_opening(skin(a), iterations=2)
    lab, k = ndimage.label(sA); sz = ndimage.sum(sA, lab, range(1, k + 1))
    f = ndimage.binary_fill_holes(np.isin(lab, 1 + np.nonzero(sz > 4000)[0])); f[L["chin"] + 40:] = False
    return f, (ndimage.binary_erosion(f, iterations=34) if v != "back" else np.zeros_like(f))
faceA, core = face_core(A)
hairN = lum(N) < 75
keep = np.zeros(A.shape[:2], bool); keep[int(L["chin"] + 0.10 * H):] = True; keep |= core | P      # hard v4 regions
r_, g_, b_ = N[..., 0], N[..., 1], N[..., 2]                                   # ghost pencil paint by the take beside the v4 pencil
penN = ((r_ > 140) & (r_ - b_ > 60) & (g_ > 0.45 * r_)) | ((r_ > 200) & (r_ - g_ > 45) & (r_ - b_ > 40)) | ((b_ > 160) & (b_ - r_ > 40)) | ((r_ > 185) & (g_ > 135) & (b_ > 95) & (r_ - b_ > 30))
ghost = ndimage.binary_dilation(penN & Cap & ~P, iterations=3) & Cap & ~P
keep |= ghost
m = ~keep & ~(faceA & ~core & ~ndimage.binary_dilation(hairN & ~core, iterations=3))
w = ndimage.gaussian_filter(m.astype(float), 4.0)
w = np.minimum(w, 1 - ndimage.gaussian_filter(keep.astype(float), 3.0)); w[keep] = 0           # feather only outward from keep
out = (A * (1 - w[..., None]) + N * w[..., None]).round().astype(np.uint8)
Image.fromarray(out).save(f"{D}/al/{n}.png"); Image.fromarray((w * 255).astype(np.uint8)).save(f"{D}/al/{n}_mask.png")
Ai = A.astype(np.uint8); diff = np.any(out != Ai, 2)
o2 = out.astype(float); r, g, b = o2[..., 0], o2[..., 1], o2[..., 2]
pen = ((r > 190) & (g > 0.62 * r) & (b < 0.38 * r)) | ((r > 210) & (r - g > 70) & (r - b > 70) & (g < 170)) | ((b > 180) & (b - r > 60) & (b > g + 10))
zone = np.zeros_like(P); zone[:int(L["top"] + 0.70 * H)] = True; zone &= ~ndimage.binary_dilation(faceA, iterations=6) & ~ndimage.binary_dilation(Cap, iterations=4)
hairbg = ((lum(A) < 75) | ((A.max(2) - A.min(2) < 20) & (lum(A) > 170)))       # v4 hair or background (not skin, not pencil)
extra = ndimage.binary_opening(pen & zone & ndimage.binary_erosion(hairbg, iterations=2), iterations=1)
rec = {"take": n, "align": o, "face_core_px": int(core.sum()), "face_core_changed": int((diff & core).sum()), "pencil_px": int(P.sum()),
       "pencil_changed": int((diff & P).sum()), "ghost_px": int(ghost.sum()), "extra_pencil_px": int(extra.sum()), "hair_changed_px": int(diff.sum())}
dbg = out.copy(); dbg[ndimage.binary_dilation(extra, iterations=2)] = [0, 255, 0]; Image.fromarray(dbg).save(f"{D}/al/{n}_extra.jpg", quality=80)
open(f"{D}/al/comp.jsonl", "a").write(json.dumps(rec) + "\n"); print(json.dumps(rec))
