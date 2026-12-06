#!/usr/bin/env python3
"""Jade bun variant of jade_turn_r2: openai/gpt-image-2 edit via Cloudflare (tools/gen/cf.py), same model as r2.
usage: gen.py VIEW TAKE [--master PATH]   -> work/jade_bun/raw/VIEW_TAKE.png
refs: 1) r2 view padded on top (in/VIEW_pad.png)  2) bun master take (or r2 head_front for the master itself)  3) pencil drawing strip."""
import os, sys, json, time
ROOT = "/home/jade/Documents/vibesong"
sys.path.insert(0, ROOT + "/tools/gen"); import cf
D = ROOT + "/work/jade_bun"
view, take = sys.argv[1], sys.argv[2]
master = sys.argv[sys.argv.index("--master") + 1] if "--master" in sys.argv else None
P = lambda n: open(f"{D}/prompts/{n}.txt").read().strip()
second = master or "assets/concepts/jade_turn_r2/head_front.png"
if master:
    ref2 = ("The SECOND reference shows the SAME bun and the same two pencils from another angle (already approved for this sheet): "
            "match its bun size, height on the head, shape, twist and the pencils' angle and length exactly; take only the hair and pencils from it, "
            "everything else from the FIRST reference.")
else:
    ref2 = "The SECOND reference is her approved front view: keep her face identical to it."
ref3 = ("The THIRD reference shows the two pencils: yellow body, silver ferrule; the PINK eraser one has a graphite (black) tip, "
        "the BLUE eraser one a rainbow multicolour tip. Copy them, but stuck through the bun as described.")
prompt = "\n".join([P("_base"), ref2, ref3, P(view), P("_frame")])
size = "1536x1280" if view == "body_turn" else "1024x1280"
inp = {"prompt": prompt, "images": [f"file:work/jade_bun/in/{view}_pad.png", "file:" + os.path.relpath(second, ROOT) if second.startswith("/") else "file:" + second,
       "file:work/jade_bun/in/pencils_ref.png"], "quality": "high", "size": size, "output_format": "png"}
os.makedirs(f"{D}/raw", exist_ok=True)
out = f"{D}/raw/{view}_{take}.png"
t = time.time()
paths = cf.generate("openai/gpt-image-2", inp, out, tag=f"jade_bun_{view}_{take}", check=False)
json.dump({"model": "openai/gpt-image-2", "via": "Cloudflare unified catalog (tools/gen/cf.py)", "view": view, "take": take,
           "refs": [i[5:] for i in inp["images"]], "quality": "high", "size": size, "prompt": prompt, "out": paths,
           "secs": round(time.time() - t, 1), "at": time.strftime("%Y-%m-%d %H:%M:%S")}, open(out[:-4] + ".json", "w"), indent=1)
print(paths)
