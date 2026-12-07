#!/usr/bin/env python3
"""Jade bun v2 (bun lowered to the surveyed range, see assets/concepts/jade_turn_r2_bun/BUN_RANGE.md).
openai/gpt-image-2 edit via Cloudflare (tools/gen/cf.py), the same model and method as v1 and r2.
usage: gen.py VIEW TAKE [--canon PATH] [--master PATH] [--extra TEXT]  -> work/jade_bun/v2/raw/VIEW_TAKE.png
refs: 1) r2 view padded 256 px on top (work/jade_bun/in/VIEW_pad.png)  2) canonical bun drawing for this view
(work/jade_bun/v2/in/canon_VIEW.png)  3) pencil strip  4) optional: an approved v2 view (same bun, another angle)."""
import os, sys, json, time
ROOT = "/home/jade/Documents/vibesong"
sys.path.insert(0, ROOT + "/tools/gen"); import cf
D = ROOT + "/work/jade_bun/v2"
a = sys.argv; view, take = a[1], a[2]
opt = lambda k: a[a.index(k) + 1] if k in a else None
canon = opt("--canon") or f"work/jade_bun/v2/in/canon_{view.replace('head_', '')}.png"
master = opt("--master"); extra = opt("--extra")
P = lambda n: open(f"{D}/prompts/{n}.txt").read().strip()
base = opt("--base")
refs = [base or f"work/jade_bun/in/{view}_pad.png", canon, "work/jade_bun/in/pencils_ref.png"]
lines = [P("_base"),
 "The SECOND reference is the canonical drawing of this hairstyle (an anime drawing of the same girl): copy the bun's position on the head, size, "
 "loose twisted shape and the pencils' wide X, but render it in the 3D style of the first reference; take nothing else from it (not her face or clothes).",
 "The THIRD reference shows the two pencils: yellow body, silver ferrule; the PINK eraser one has a graphite (black) tip, the BLUE eraser one a rainbow "
 "multicolour tip. Copy them, but pushed through the bun as described."]
if master:
    refs.append(master)
    lines.append("The FOURTH reference is the SAME 3D character with this SAME bun and pencils from another angle (already approved for this sheet): "
                 "match its bun size, position on the head, shape and the pencils' length and angle exactly, turned to this view; take only the hair and pencils from it.")
lines.append(P(view))
if extra: lines.append(extra)
lines.append(P("_frame"))
prompt = "\n".join(lines)
size = "1536x1280" if view == "body_turn" else "1024x1280"
inp = {"prompt": prompt, "images": ["file:" + r for r in refs], "quality": "high", "size": size, "output_format": "png"}
os.makedirs(f"{D}/raw", exist_ok=True)
out = f"{D}/raw/{view}_{take}.png"
t = time.time()
paths = cf.generate("openai/gpt-image-2", inp, out, tag=f"jade_bun_v2_{view}_{take}", check=False)
json.dump({"model": "openai/gpt-image-2", "via": "Cloudflare unified catalog (tools/gen/cf.py)", "view": view, "take": take,
           "refs": refs, "quality": "high", "size": size, "prompt": prompt, "out": paths,
           "secs": round(time.time() - t, 1), "at": time.strftime("%Y-%m-%d %H:%M:%S")}, open(out[:-4] + ".json", "w"), indent=1)
print(paths)
