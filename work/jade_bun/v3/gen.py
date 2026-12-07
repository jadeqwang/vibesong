#!/usr/bin/env python3
"""Jade bun v3: pencils inserted low at the bun base (Jade 2026-12-06 23:55) + slightly messier bun (23:58).
Edits the current v2 view (assets/concepts/jade_turn_r2_bun/v2a/VIEW.png) with openai/gpt-image-2 via Cloudflare.
usage: gen.py VIEW TAKE [--ref PATH:LABEL ...] [--extra TEXT] -> work/jade_bun/v3/raw/VIEW_TAKE.png
Refs after the first are given with a one-line description each (LABEL is a prompt key in prompts/_refs.json or free text)."""
import os, sys, json, time
ROOT = "/home/jade/Documents/vibesong"
sys.path.insert(0, ROOT + "/tools/gen"); import cf
D = ROOT + "/work/jade_bun/v3"
a = sys.argv; view, take = a[1], a[2]
refs = [a[a.index("--base") + 1] if "--base" in a else "assets/concepts/jade_turn_r2_bun/v2a/" + view + ".png"]
descr = []
REF = json.load(open(f"{D}/prompts/_refs.json"))
for i, x in enumerate(a):
    if x == "--ref":
        p, lab = a[i + 1].split(":", 1); refs.append(p); descr.append(REF.get(lab, lab))
extra = a[a.index("--extra") + 1] if "--extra" in a else None
P = lambda n: open(f"{D}/prompts/{n}.txt").read().strip()
ords = ["SECOND", "THIRD", "FOURTH", "FIFTH", "SIXTH"]
lines = [P(a[a.index("--pbase") + 1] if "--pbase" in a else "_base")] + [f"The {ords[k]} reference: {d}" for k, d in enumerate(descr)] + [P(view)]
if extra: lines.append(extra)
lines.append(P("_frame"))
prompt = "\n".join(lines)
inp = {"prompt": prompt, "images": ["file:" + r for r in refs], "quality": "high", "size": "1024x1280", "output_format": "png"}
out = f"{D}/raw/{view}_{take}.png"
t = time.time()
paths = cf.generate("openai/gpt-image-2", inp, out, tag=f"jade_bun_v3_{view}_{take}", check=False)
json.dump({"model": "openai/gpt-image-2", "via": "Cloudflare (tools/gen/cf.py)", "view": view, "take": take, "refs": refs,
           "prompt": prompt, "out": paths, "secs": round(time.time() - t, 1), "at": time.strftime("%Y-%m-%d %H:%M:%S")},
          open(out[:-4] + ".json", "w"), indent=1)
print(paths)
