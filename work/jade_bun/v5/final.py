#!/usr/bin/env python3
"""final.py: copy the v5 picks (al/head_VIEW_TAKE.png) to assets/concepts/jade_turn_r2_bun/v5/head_VIEW.png and write
final/check.jsonl: face-core and pencil-mask changed px vs v4 (recomputed on the saved PNGs), extra pencil-coloured px, bun.py and
lock coverage."""
import json, shutil, subprocess, numpy as np
from PIL import Image
from scipy import ndimage
R = "/home/jade/Documents/vibesong"; D = R + "/work/jade_bun/v5"; B = R + "/assets/concepts/jade_turn_r2_bun"; py = R + "/.venv/bin/python"
PICK = {"front": "a", "high_front": "c", "q34_l": "d", "q34_r": "c", "profile_l": "d", "profile_r": "d", "back": "c"}
LM = json.load(open(R + "/work/jade_bun/v2/landmarks.json"))
def skin(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r - b > 35) & (r > 140) & (g > 80) & (a.max(2) - a.min(2) < 150) & ~((r > 150) & (g > 100) & (b < 110) & (r - b > 90))
out = open(D + "/final/check.jsonl", "w")
for v, t in PICK.items():
    shutil.copy(f"{D}/al/head_{v}_{t}.png", f"{B}/v5/head_{v}.png"); shutil.copy(f"{D}/al/head_{v}_{t}.png", f"{D}/final/head_{v}.png")
    L = LM[f"head_{v}"]
    A = np.asarray(Image.open(f"{B}/v4/head_{v}.png").convert("RGB")).astype(float); N = np.asarray(Image.open(f"{B}/v5/head_{v}.png").convert("RGB"))
    sA = ndimage.binary_opening(skin(A), iterations=2); lab, k = ndimage.label(sA); sz = ndimage.sum(sA, lab, range(1, k + 1))
    f = ndimage.binary_fill_holes(np.isin(lab, 1 + np.nonzero(sz > 4000)[0])); f[L["chin"] + 40:] = False
    core = ndimage.binary_erosion(f, iterations=34) if v != "back" else np.zeros_like(f)
    P = np.asarray(Image.open(f"{D}/in/ptight_{v}.png")) > 127; Cap = np.asarray(Image.open(f"{D}/in/pmask_{v}.png")) > 127
    diff = np.any(N != A.astype(np.uint8), 2)
    jack = np.zeros_like(P); jack[int(L["chin"] + 0.10 * (L["chin"] - L["top"])):] = True
    rec = {"view": v, "take": t, "face_core_px": int(core.sum()), "face_core_changed": int((diff & core).sum()), "pencil_mask_px": int(P.sum()),
           "pencil_changed": int((diff & P).sum()), "capsule_px": int(Cap.sum()), "capsule_changed": int((diff & Cap).sum()), "jacket_changed": int((diff & jack).sum())}
    rec["extra_pencil_px"] = [json.loads(l) for l in open(D + "/al/comp.jsonl") if f'"head_{v}_{t}"' in l][-1]["extra_pencil_px"]
    rec["bun"] = json.loads(subprocess.run([py, D + "/bun.py", f"{B}/v5/head_{v}.png", v], capture_output=True, text=True).stdout)
    out.write(json.dumps(rec) + "\n"); print(json.dumps({k: rec[k] for k in rec if k != "bun"}), {k: rec["bun"][k] for k in rec["bun"] if k.startswith("d_")})
