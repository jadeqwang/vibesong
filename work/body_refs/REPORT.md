# Body / shoulder diagnosis + standard references (2026-12-07)

Jade: "why are the shoulders so weird? ... follow something standard".

## 1. Diagnosis
### Root cause (Max and Charlie): the MPFB body was forced onto Jade's r12 skeleton by LBS
All three characters share one skeleton (identical joints in xmc31.glb, charlie_r1.glb, jade r38x1.glb): Neck z 1.313,
LeftArm (shoulder joint) x **0.108**, LeftForeArm x 0.328, T-pose (arm 2.6 deg below horizontal).
work/max_r1/r13/tools_c/fit_body.py (max_char_r1.md line 7) maps MPFB male -> that skeleton with one affine per bone + linear blend skinning.
Bone dump (tools/bones.py, CPU Blender):

| | MPFB male (r13/base/mh_b.blend) | Jade r12 skeleton (all three) |
|---|---|---|
| shoulder joint | x 0.170 z 1.258 | x 0.108 z 1.274 |
| shoulder-joint spacing | 0.340 m (1.48 head heights) | **0.216 m (0.94 hh)** |
| upper arm | 48.7 deg down (A-pose) | 2.6 deg down (T-pose) |
| Shoulder bone | 31 deg down | 8 deg down |

Shoulder verts blend Spine2 (no rotation, chest squeezed x0.84 = sp2_cx), Shoulder (~23 deg) and Arm (~46 deg up, 6.2 cm inward):
textbook LBS collapse, the top of the deltoid folds over itself.

Evidence:
- img/max_xmc31_shoulder.jpg (CPU rest-pose render, bottom row backfaces red): flap of inverted tris standing up at the arm root; arm tube
  plugged into a flat box shoulder, no deltoid. Inverted-tri test in the shoulder box: 88 L / 78 R; their verts weighted Arm .67 / Spine2 .13 / Shoulder .11 / Spine1 .07.
- img/max_r13c_shoulder.jpg: same flap in the first fitted Max (r13/build/max_r13c.glb) -> fit_body, not later rounds.
- Godot poses the arms 68 deg down from that rest (audit/body.json): the flap becomes the epaulette cap; its back side (doubleSided material)
  is the jagged grey line. img/xmc31_torso_front_side.jpg.
- Round-3 transplant can't touch it: xmc_transplant asserts nothing moves above z 1.235; shoulder top is z 1.25-1.33. measure.py gives identical
  neck/shoulder numbers for r24x1 and xmc31.
- Not: holes (8 boundary edges in the shoulder box, all duplicated seam edges), texture, head scale.
- Charlie had the same ring and it is fixed: charlie_char_r1.md 12-05 18:45 "pleat ring of 92-94 inverted faces per arm" -> p9h03
  (work/charlie_r1/tmp/p9h pleat2.py / psmooth.py / fill.py). img/charlie_r1_shoulder.jpg is clean.

### Per character
- Max: (1) inverted pleat ring = epaulette + grey jag; (2) shoulder joints 0.216 m apart + chest squeezed to meet them = narrow box shoulders,
  flat shelf, no deltoid; (3) thin neck (0.62 cranium width), shallow trapezius ~20 deg.
- Charlie: pleat repaired; still narrow (bideltoid 1.33 hh), steep trapezius ~30 deg after the o8 lift, short wide neck (0.16 hh long, 0.72 cranium width),
  low-poly proxy shirt (checkpoint already says "needs a real shirt/trapezius remodel").
- Jade: Body = head+neck only, body is the jacket; r33 epaulettes = jacket modelling (astra_queue.md l.58). Her skeleton is the source of the 0.216 m
  spacing, narrow even for a female (~0.30 m real).

## 2. Measurements (tools/measure.py -> measure.json; img/measure_overlay.jpg)
| | Max xmc31 | Charlie p29x1 | Standard |
|---|---|---|---|
| height (crown, no hair) | 1.606 m = 7.0 heads | 1.605 = 6.8 | 7-7.5 average (Richer), 8 ideal (Loomis); stylised young adult 6.5-7.5 |
| head height / cranium width | 0.230 / 0.160 | 0.235 / 0.159 | |
| shoulder-joint spacing | 0.94 hh | 0.94 hh | ~1.45 hh (MPFB male 1.48) |
| bideltoid width | 0.342 m* = 1.49 hh | 0.313 m (shirt) = 1.33 hh | male 2.0 hh incl. deltoids (Richer), 2.33 (Loomis); female 1.67 |
| neck width / cranium width | 0.62 | 0.72 | ~0.55-0.65 slim stylised (real male ~0.75) |
| neck front length / hh | 0.30 | 0.16 | ~0.25-0.35 |
| trapezius slope | ~20 deg | ~30 deg | ~15-25 deg slim young male |
*widest point is the flap tips.

Heads are not oversized (7 heads tall is normal); the bodies are 25-35 % too narrow at the shoulders for their head size.

## 3. References (details: web/web_findings.md)
Free, CC-BY, no login (credit "(CC) Blender Foundation | studio.blender.org"):
1. Snow v4 https://studio.blender.org/characters/snow/v4/ (106 MB, Blender 4.1): stylised male teen/young adult -> Max/Charlie.
2. Rain v3/v4 https://studio.blender.org/characters/rain/v4/ (64 MB): Pixar-ish young woman, large head -> Jade.
3. Jay (Sprite Fright) https://studio.blender.org/characters/jay/v1/ (13.6 MB): young adult male cartoon. Also Ellie / Victoria.
Others: Blender Human Base Meshes (CC0, unrigged), Quaternius Universal Base Characters (CC0; .blend source $19.99+), Kenney (CC0, too blocky),
VRoid (commercial video OK; sample terms unconfirmed), Mixamo (Adobe login), MetaHuman (any engine since 6/2025, free <$1M, realistic),
**Reallusion CC5 ~$299 perpetual (bundles ~$479-499, ~$29/mo)** - not needed. Ready Player Me: shutting down (Netflix).
Proportions: Proko on Loomis/Richer/cranial units (https://proko.com/course-lesson/human-proportions-average-figure/notes,
https://proko.com/course-lesson/human-proportions-cranial-units/notes).
Not done: measuring the Blender Studio rigs (scripted download blocked by permissions; free/no login, so download Snow/Rain/Jay into work/body_refs/dl/).

## 4. Recommended path
1. Stop fitting bodies onto Jade's r12 skeleton; each character gets the skeleton of its own body (MPFB male cfg b exported with its own
   Mixamo-named game rig, posed in MPFB, no baked LBS re-pose). Godot retargets by bone name, so per-character joint positions are fine.
2. Keep MPFB (CC0, in pipeline, has shoulder/neck sliders); targets: bideltoid 1.8-2.0 hh (~0.41-0.46 m), joints ~0.32-0.34 m apart,
   neck 0.55-0.65 cranium width, trapezius 15-25 deg, rounded deltoid cap (bulge ~1/3 down the upper arm), no ledge. Check against Snow/Jay/Rain.
3. Attach the head with the existing transplant approach (head band untouched), seam in the lower neck; refit garments after.
4. Interim for the current Max pin: port Charlie's p9h pleat repair - removes the epaulette/grey jag, does not widen the shoulders.
