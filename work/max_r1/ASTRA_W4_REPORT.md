# Max eyes · aw4w on r18x5

**Candidate for review, 6 December 2026.** The far eye now narrows behind the nose. Across 42 left/right views, skin-coloured pixels beyond the opaque head fell from **102,146 to 1,004**. The high-front render gained three passing cells, including iris and sclera colour. Front and both scored quarters retain **39/39**. Independent blind votes are pending.

## Visual evidence

[Turntable, with r18x5 above aw4w](tmp/astra_w4/delivery/aw4w/turntable.jpg) · [Far-eye detail at ±55°](tmp/astra_w4/delivery/aw4w/far55.jpg) · [High front at 2×](tmp/astra_w4/delivery/aw4w/head_high_front_2x.jpg) · [High-front handover at pitch +15°](tmp/astra_w4/delivery/aw4w/high_handover.jpg) · [Partial blink, full blink, smile and sing](tmp/astra_w4/delivery/aw4w/expression_spot.jpg).

Each still sheet places r18x5 on the left and aw4w on the right. Yaw advances in 5° steps. Each eye crop is enlarged 2× from its original render.

| Signed yaw | Pitch | 40–65° | 70–90° |
|---|---:|---|---|
| − | -15° | [Sheet 1](tmp/astra_w4/delivery/aw4w/still_-1_-15_1.jpg) | [Sheet 2](tmp/astra_w4/delivery/aw4w/still_-1_-15_2.jpg) |
| − | +0° | [Sheet 1](tmp/astra_w4/delivery/aw4w/still_-1_+00_1.jpg) | [Sheet 2](tmp/astra_w4/delivery/aw4w/still_-1_+00_2.jpg) |
| − | +15° | [Sheet 1](tmp/astra_w4/delivery/aw4w/still_-1_+15_1.jpg) | [Sheet 2](tmp/astra_w4/delivery/aw4w/still_-1_+15_2.jpg) |
| + | -15° | [Sheet 1](tmp/astra_w4/delivery/aw4w/still_+1_-15_1.jpg) | [Sheet 2](tmp/astra_w4/delivery/aw4w/still_+1_-15_2.jpg) |
| + | +0° | [Sheet 1](tmp/astra_w4/delivery/aw4w/still_+1_+00_1.jpg) | [Sheet 2](tmp/astra_w4/delivery/aw4w/still_+1_+00_2.jpg) |
| + | +15° | [Sheet 1](tmp/astra_w4/delivery/aw4w/still_+1_+15_1.jpg) | [Sheet 2](tmp/astra_w4/delivery/aw4w/still_+1_+15_2.jpg) |

The main blind pack has 66 orbit pairs plus high front. Five additional pairs cover the frontal handover at pitch +15°. Each camera has both A/B orders, giving each build exactly one left and one right placement. The keys sit one directory above the images. [Blind order 1](tmp/astra_w4/delivery/aw4w/blind/) · [Blind order 2](tmp/astra_w4/delivery/aw4w/blind_reverse/) · [High-angle order 1](tmp/astra_w4/delivery/aw4w/high_blind/) · [High-angle order 2](tmp/astra_w4/delivery/aw4w/high_blind_reverse/).

## What changed

**Far eye.** The strip between the far brow and iris on GLB images 3 and 6 extended beyond the face. An alpha cut or a skin-weighted depth trim left brow and iris pigment floating over the background. I registered the outgoing quarter card to the actual socket over 35–50° and transferred its art to the far globe and inner lining over 42–54°. That lets the nose occlude the drawing. Two small rounded surfaces derived from the lid rim, lining and globe fill the temporal notch as the eye turns edge-on. A camera table fitted to 350 surface-ID captures covers the two sides, 25 yaws and seven pitches. Nine sampled lid positions across each drawing drive the upper and lower margins through partial blink. The native brow takes over where the floating quarter brow disappears.

**High front.** Two feathered cards carry the approved high-front drawing. Their grids follow the fitted high-front camera and lid depth. Skin at the outer feather is matched to r18x5. Near the front, they enter over 0–3° of elevation, with a later entry toward the quarters. The front and quarter artwork become fully registered before the yaw handover ends at 15.75°. Registration uses a bounded fit to the lid and iris motion between camera views. The shader separates the existing painted highlight from its local pupil colour and places it on the incoming highlight during the handover. Blink suppresses the high card and exposes the animated lid. The approved dark brow art remains in use. [One-degree high yaw sweep](tmp/astra_w4/delivery/aw4w/high_yaw_1deg.jpg) · [One-degree frontal pitch sweep](tmp/astra_w4/delivery/aw4w/high_pitch_1deg.jpg).

## Measurements

The control uses the pinned r18x5 GLB, its own look, fitted cameras, expressions and a separate snapshot of the Godot project. Scores use the existing reference preparation, thresholds, posed masks and expression cameras. The primary total counts front, q34_l and q34_r. Thirteen of the fourteen scored comparisons had identical LPIPS. On high front the landmark error fell from 2.06% to 1.41%, iris ΔE from 21.80 to 1.73, and sclera ΔE from 12.62 to 0.70.

| Camera | r18x5 LPIPS | Candidate LPIPS | Change | Cells |
|---|---:|---:|---:|---:|
| front | 0.04065 | 0.04065 | +0.00000 | 13/13 → 13/13 |
| q34_l | 0.05383 | 0.05383 | +0.00000 | 13/13 → 13/13 |
| q34_r | 0.05653 | 0.05653 | +0.00000 | 13/13 → 13/13 |
| profile_l | 0.08255 | 0.08255 | +0.00000 | 8/11 → 8/11 |
| profile_r | 0.07526 | 0.07526 | +0.00000 | 8/11 → 8/11 |
| q34_high | 0.05770 | 0.05770 | +0.00000 | 10/13 → 10/13 |
| q34_low | 0.06873 | 0.06873 | +0.00000 | 10/13 → 10/13 |
| high_front | 0.06695 | 0.05252 | -0.01442 | 5/13 → 8/13 |
| front_blink | 0.05736 | 0.05736 | +0.00000 | 10/11 → 10/11 |
| front_smile | 0.06049 | 0.06049 | +0.00000 | 11/13 → 11/13 |
| front_sing | 0.07228 | 0.07228 | +0.00000 | 10/13 → 10/13 |
| front_blink (expression) | 0.05085 | 0.05085 | +0.00000 | 10/11 → 10/11 |
| q34_smile | 0.06534 | 0.06534 | +0.00000 | 8/13 → 8/13 |
| q34_sing | 0.08351 | 0.08351 | +0.00000 | 5/13 → 5/13 |

The silhouette check compares eye-region pixels against a render with the opaque head and its native socket. At yaw magnitudes 55, 60, 65, 68, 70, 75 and 77, and three pitches, the negative-yaw count fell **45,356 → 697** and the positive-yaw count **56,790 → 307**. This is a 99.0% reduction in skin-coloured foreground over native background. The original bright gap and striped overhang close in the stills. A small angular step remains at the exposed lid corner, particularly at +55° viewed from below. [Per-camera counts](tmp/astra_w4/delivery/aw4w/silhouette.json) · [Counting code](tmp/astra_w4/metrics.py).

The 384-pixel orbit sweep covers both sides from 40° through 90° inclusive at −15°, 0° and +15° pitch. The near-eye catchlight coordinates matched r18x5 in all 306 frames. Its largest step through the 75–84° handover was 3.00 px/degree. The full sweep peaked at 3.16 px/degree near profile at +15° pitch on both builds. [One-degree sheets and eye bands](metric/out/aw4w/aw1_orbit/) · [Per-track measurements](metric/out/aw4w/aw4_motion.json).

## Rebuild and merge

Run from `work/max_r1` with a fresh aw4 tag.

```sh
.venv/bin/python tmp/astra_w4/recipe/rebuild.py r18x5 aw4merge
```

The command writes the tagged GLB, look and links to the base's fitted metadata. It patches a copy of the current Godot project at `tmp/astra_w4/aw4merge_godot`. To start from another isolated renderer, pass `--project PATH`. The tested reproduction tag is `aw4wverify`. Its GLB and look matched aw4w byte-for-byte, and its project files matched the rendered project. GLB SHA-256 is `aa61a27b7270873a24606b7129cb205b8d860684156354d3f2cc4a260b683932`. [Rebuild script](tmp/astra_w4/recipe/rebuild.py) · [Candidate GLB](build/aw4w.glb) · [Candidate look](build/aw4w_look.json).

| Component | Merge contents |
|---|---|
| GLB | Append four meshes, materials, images, textures and four Armature children in this order, `aw4Highr`, `aw4Highl`, `aw4Socketl`, `aw4Socketr`. Each uses skin 0 and its side’s existing eye-closure target. The high-card target receives the closure signal through the viewer. The socket target physically retracts. All 58,499,060 original binary bytes and original meshes, materials and images match r18x5. |
| Look | Enable far registration/trim on `r6q34_l0 / r6q34_r1` (material names in the delta), socket shading on `JadeSkinPaint` and `JadeEyePaint`, and signed far-layer fade on the two sleeves, backings and four Upper/Lower materials. Add the four new material records. [Exact material keys and values](tmp/astra_w4/recipe/look_delta.json). |
| Godot | Patch `viewer.gd`, `paint_lash.gdshader`, `paint_eye.gdshader` and `paint_skin.gdshader`. Add `aw4_socket.gdshader`, `aw4_surface.gdshaderinc`, `aw4_aperture.bin`, `aw4_high_align.bin`, and `aw4_clean_0.bin` / `aw4_clean_1.bin`. These supply the signed aperture fit, high-view alignment and pupil donors used during glint transfer. [Shader and viewer diff](tmp/astra_w4/recipe/eye.patch) · [New runtime files](tmp/astra_w4/recipe/shaders/) · [GLB append manifest](tmp/astra_w4/recipe/append.json). |

The page, live project, pin and delivered GLB were left at r18x5. The comparison includes its ear, h6f1, and r18 sideburn, crown and hair settings.

## Remaining tells and lessons

- The far corner can look angular at 2×, and a strong off-axis blink still exposes the inherited comb-like lash edge. At high front the fully closed pose can show a thin pale lid rim. The glint softens slightly over the first two degrees of positive frontal pitch. The high-front drawing is also the source of its new cards, so the additional orbit and expression views matter when judging the scored gain.
- The optional image-28 trial moved the inner shadow toward the lid using adjacent skin from the same view. I could still see the smudge. The profile brow-stub depth trial changed only one pixel by more than three RGB levels across 24 frames. I left both trials out. The near-side inner-corner pocket crease remains. [Image-28 trial crop](tmp/astra_w4/aw4_shadow_trial.jpg).
- Align eye ownership while both representations still have a complete iris. Trimming unsupported skin alone strands the pigment. For the high view, fitting to an intermediate frame where the renderer temporarily exposes the globe reproduces that defect. Register to the fully visible front and quarter drawings. Keep the glint coherent across that change, then inspect the frames halfway between the original test angles.
