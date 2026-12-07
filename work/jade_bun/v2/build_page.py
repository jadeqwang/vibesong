#!/usr/bin/env python3
"""Review page docs/pages/jade_bun_local/index.html: survey contact sheet on top, then r2 | v1 | v2 per view."""
import time, os
V = "/home/jade/Documents/vibesong"; ts = time.strftime("%Y%m%d%H%M")
views = [("head_front", "front"), ("head_q34_l", "3/4, nose to image-left"), ("head_q34_r", "3/4, nose to image-right"),
         ("head_profile_l", "profile, nose left (v2 bun master)"), ("head_profile_r", "profile, nose right"), ("head_back", "back"),
         ("head_high_front", "front from above"), ("body_turn", "body turnaround")]
R = "../../../assets/concepts/"
summary = open(V + "/work/jade_bun/v2/page_summary.html").read() if os.path.exists(V + "/work/jade_bun/v2/page_summary.html") else ""
h = [f"""<!doctype html><html><head><meta charset="utf-8"><title>Jade bun variant v2</title>
<style>body{{font-family:system-ui,sans-serif;background:#222;color:#eee;margin:20px;max-width:1700px}} .row{{display:flex;gap:14px;align-items:flex-end;flex-wrap:wrap}}
figure{{margin:0}} img{{display:block;background:#ccc}} figcaption{{font-size:13px;color:#aaa;padding:4px 0}} h2{{font-size:16px;margin:28px 0 8px}} small{{color:#999;font-weight:normal}}
table{{border-collapse:collapse;font-size:13px}} td,th{{border:1px solid #555;padding:3px 7px;text-align:left}} a{{color:#9cf}}
.ver{{position:fixed;top:8px;right:12px;background:#a33;padding:4px 8px;border-radius:4px;font-size:12px;z-index:9}}</style></head><body>
<div class="ver">v2 &middot; {ts}</div>
<h1>Jade: updo bun with two pencils, v2 (bun moved into the range of her other bun drawings)</h1>
<p>Jade 2026-12-06 17:20: "the bun should be consistent (or within the range) of other depictions of Jade with 2 pencils in buns."
Survey and measurements: <code>assets/concepts/jade_turn_r2_bun/BUN_RANGE.md</code>; notes: <code>NOTES.md</code>. Same model and method as r2 and v1
(openai/gpt-image-2 edit via Cloudflare). All bun images are 1024x1280: the bottom 1024 rows are the r2 frame, aligned to the face.</p>
<h2>Survey: every existing drawing of Jade with the bun and pencils <small>(rewind-take-two origin first; v1 at the end for comparison)</small></h2>
<img src="{R}jade_turn_r2_bun/survey_contact.jpg?v={ts}" style="width:100%;max-width:1650px">
{summary}"""]
for v, lab in views:
    w = 520 if v == "body_turn" else 340
    h.append(f'<section><h2>{v} <small>{lab}</small></h2><div class="row">')
    for src, cap in ((f"{R}jade_turn_r2/{v}.png", "r2 (approved, hair down)"), (f"{R}jade_turn_r2_bun/v1/{v}.png", "v1 (top-knot, rejected)"),
                     (f"{R}jade_turn_r2_bun/{v}.png", "v2")):
        h.append(f'<figure><img src="{src}?v={ts}" style="width:{w}px" loading="lazy"><figcaption>{cap}</figcaption></figure>')
    h.append("</div></section>")
h.append("</body></html>")
open(V + "/docs/pages/jade_bun_local/index.html", "w").write("\n".join(h)); print("page", ts)
