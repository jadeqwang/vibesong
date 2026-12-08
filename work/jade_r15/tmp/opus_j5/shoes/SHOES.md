# oj_sh — Jade sneakers vs turnaround (Opus J5 shoes sub-agent, 2026-12-08)

Tag = aj12 + shoe-only delta. Changed: JadeShoes2 POSITION (same vertex count, skin untouched), images JadeShoes2_tex + JadeShoeSole_tex.
All other meshes, accessors, images, nodes, skins and materials are byte-identical to aj12 (checked). Head untouched.

## What changed
1. **Colour lift** (main win): pale texels of the upper and sole get per-channel gains measured from renders
   (upper x1.18/1.16/1.14 BGR, sole x1.14/1.12/1.10), blended to identity below luminance 95 so the dark eyestay,
   stripe accents and black outsole keep their value.
2. **Toe box lowered**: upper height above the sole top scaled x0.7, blended in over the front ~55% of the foot
   (smoothstep from mid-foot). Removes the tall flat toe slab; laces now show in front/q34 as in the drawing.
   Sole untouched, so the floor contact is the same (lowest point -0.0800 both). No body-foot vertex newly exposed
   (72 = 72 ankle-region verts above the upper, same as aj12). Hems unchanged and still cover in all four views.

## Measurements (registered feet region rows 880-1024; drawing / aj12 / oj_sh)
Script: shoes/measure_shoes.py (drawing shoe mask = non-neutral fg with floor shadow removed; pants = navy; dark = lum<90 neutral).

| view | shoe IoU | upper BGR median | pale-sole BGR median | dark band median / p90 px |
|---|---|---|---|---|
| front | - / .657 / .656 | 197,200,208 / 167,173,182 / 195,199,207 | 203,206,214 / 178,184,194 / 202,205,213 | 9/26 , 13/24 , 13/24 |
| q34 | - / .450 / .458 | 195,198,206 / 169,174,184 / 195,199,207 | 208,211,219 / 179,185,195 / 203,206,214 | 7/26 , 10/25 , 10/25 |
| profile | - / .596 / .623 | 208,210,219 / 173,179,190 / 201,204,214 | 221,224,231 / 184,191,201 / 209,212,221 | 5/11 , 6/11 , 6/11 |
| back | - / .526 / .526 | 182,186,195 / 158,162,171 / 179,181,188 | 187,191,200 / 151,156,164 / 172,174,180 | 7/14 , 8/13 , 8/13 |

## Tried and dropped (measured loss / no effect)
- Sole pulled in flush with the upper (angular max: mean 9 mm; convex hull: mean 4.4 mm): IoU -0.003..-0.013 in all views. Flag --sole-in.
- Blacker outsole (24,24,26): no measurable change. Flag --lugs.
- Toe x0.8 (ct): profile .617, q34 .455 — x0.7 is slightly better.

## Findings to relay
- The dark outsole band is NOT thinner than the drawing by this metric (median/p90 match within 1-4 px); the "slab" read was the grey colour and the tall flat toe box.
- Remaining silhouette gaps are placement, not shoe shape: profile best shift +22 px (render shoes sit ~22 px toe-ward of the drawing, roughly 3.5 cm), q34 render shoes 20 px higher (shoe_bottom 955 vs 975; registration/camera, not the floor). Both need foot/leg placement or cam registration, so they are not fixed here.
- Front: drawing feet are more toe-out (medial side visible); a few more degrees of toe-out would be a foot-placement change.

## Files
- build/oj_sh.glb ; patch: shoes/make_oj_sh.py IN.glb OUT.glb (defaults = oj_sh; flags --no-color --no-toe --toe K --sole-in --lugs)
- renders: shoes/render_oj_sh, shoes/chroma_oj_sh (copied from the byte-identical ct7 build renders), baseline shoes/render_aj12, shoes/chroma_aj12
- crop sheets: shoes/crops_drawing_aj12_oj_sh.jpg (crops.py, all regions), shoes/feet_drawing_aj12_oj_sh.png (feet, 2x)
- metrics: shoes/metrics_aj12_oj_sh.json ; helpers shoes/rr.sh, dcrop.py, overlay.py, dbg.py ; log shoes/LOG.md
