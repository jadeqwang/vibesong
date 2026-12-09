# Jade body · Astra J6

**Keep `aj60` sleeve, `aj61` chest and `aj62` feet on `oj_core_j1c`.** The front badge now matches the drawing’s width, a narrow rim shows from behind, and the grey line between the zipper and chest dot is close to the drawing’s contrast. Both readers still preferred Opus’s badge in three-quarter view. The finished body won the whole-figure comparison 5–3. Its head scored **39/39 unmasked and 39/39 garment-masked**, with **0 changed pixels above the collar** in all nine head shots. [Four-view drawing and final sheet](tmp/astra_j6/aj_jade_sheet.jpg) · [Final GLB](tmp/astra_j6/build/aj6_core_j1c.glb) · [Checkpoint log](tmp/astra_j6/LOG.md)

## Sleeve badge

Each cell gives **(centre x, centre y) · width × height** in the registered 448 × 1024 drawing panel. The last column locates the centre across the visible sleeve at that row, from its screen-left edge (0) to its screen-right edge (1), in drawing / before / after order. The approved reference is the four-view body turnaround. The archived `oj_core` and freshly rendered `oj_core_j1c` gave the same four badge boxes. [Drawing](../../assets/concepts/jade_turn_r2/body_turn.png) · [Pixel measurements](tmp/astra_j6/audit/patch.json) · [Sleeve edges](tmp/astra_j6/audit/sleeve_position.json)

| View | Drawing | Before | Final | Centre across sleeve |
|---|---|---|---|---|
| Front | (334.5, 322.5) · 30 × 48 | (340, 324.5) · 27 × 46 | **(337.5, 322.5) · 30 × 50** | .75 / .79 / .77 |
| Three-quarter | (323.5, 321) · 36 × 49 | (322, 320) · 37 × 47 | (320.5, 317.5) · 40 × 48 | .72 / .67 / .68 |
| Profile | (231, 322) · 43 × 51 | (213.5, 325.5) · 40 × 48 | **(218.5, 323) · 44 × 49** | .49 / .28 / .35 |
| Back | (110.5, 331) · 24 × 47 | No coherent badge | **(102, 322) · 11 × 37** | .11 / — / .07 |

The drawing boxes include the visible outer ink, hand-read to about 1–2 px. This accounts for their modest difference from Opus’s nominal disc sizes. For the renders I used Opus’s >40 channel-difference cutoff and 5 × 5 close against a matching render with the ink removed. At least four connected raw pixels establish a footprint. The old back produced two isolated pixels, four rows apart. The final back produced 182 connected pixels. The completed stack and isolated `aj60` gave identical measurements in all four views.

The fitted left sleeve gives the badge a flatter front face and a rounded turn onto the rear of the arm. The texture samples the original costume **sleeve_patch_1420MHz.png** once onto that surface. The right sleeve, rig and skin remain byte-identical in this tag. In profile, median left/right black-rim thickness across the middle nine rows was **3/2 px drawing, 1/3 before, 2/3 final**. An exploratory wider wrap reached 9 px on the far rim and was discarded. [Sleeve construction](tmp/astra_j6/sleeve.py) · [Accessor and image checks](tmp/astra_j6/audit/stack.json)

The estimated share of the original printed area facing each camera was **97% → 83% front, 100% → 86% three-quarter, 100% → 100% profile, and 3% → 17% back**. These estimates weight the source artwork area on the sleeve and check coverage against a rendered sleeve ID. An almost edge-on surface contributes little screen width. The front print now spans three more pixels and reads more clearly. The three-quarter print is 4 px wider than drawn and its outside rim still turns out of view. The profile centre remains 12.5 px forward. The back sliver is smaller and 9 px higher than drawn, with little lettering visible. [Facing measurements](tmp/astra_j6/audit/facing.json)

At rest the fitted cloth cleared all 142 sampled upper-arm skin vertices by at least 3.8 mm. Across the six sampled poses, none of 2,234 upper-sleeve vertices exceeded Opus’s 1 mm penetration threshold. A separate shoulder/elbow pose trial brought the profile badge centre to x=227, but both readers preferred the original elbow and wrist overall. The shipped rig retains that arm pose. [Pose checks](tmp/astra_j6/audit/sleeve_rom.json)

## Grey mark by the blue dot

**The dark line on the dot’s zipper side is painted into the jacket base colour.** A constant jacket albedo reduced its contrast to 0. Removing the headphones left it at 39, and imposing a constant torso normal left it at 36. The jacket material has no normal map or AO map, and SSAO is off in the look. In the open white cloth between the line and the dot (x259–267, y253–285), the starting render’s minimum mean RGB was 246.3/255. I found no separate broad grey blotch in that interval.

`aj61` fades the duplicate facing line and softens the stronger painted armhole line on the other side of the dot. It retains the zip teeth, stripe and dot. The patch changes 18,600 neutral atlas texels and zero blue texels. The measure below is the median local cloth-to-line contrast in 8-bit mean RGB at dot height. The outer line ended softer than its drawn counterpart. [Ablation and bun lighting measurements](tmp/astra_j6/audit/chest.json) · [Texture edit](tmp/astra_j6/chest.py)

| Front chest measure | Drawing | Before | Final |
|---|---:|---:|---:|
| Zipper-side line contrast | 4.3 | 39.0 | **3.0** |
| Outer line contrast | 47.7 | 61.3 | 16.7 |

The isolated chest pass changed **672 / 760 / 478 / 0** registered pixels in front / three-quarter / profile / back. Applying it to the Astra 3D bun and rendering with that build’s viewer and `out/look_b.json` gave exactly the same per-channel changes in all four views.

## Feet and pockets

| Measure | Drawing | Before | Final or trial |
|---|---:|---:|---:|
| Profile shoe toe x | 101 | 79 | **101** |
| Profile shoe centre x | 188.0 | 164.1 | **186.0** |
| Profile heel x | 298 | 267 | 289 |
| Profile shoe-mask overlap (IoU) | 1.000 | .623 | **.700** |
| Three-quarter shoe centre x | 208.6 | 199.3 | **207.5** |
| Front thigh / calf outline excess, px | 0 / 0 | 11.2 / 9.9 | 3.6 / 3.6 in rejected pocket trial |

`aj62` moves both shoes and their foot/toe pivots 41 mm rearward with a smooth shin and trouser-hem transition. The best horizontal shift for the profile shoe mask dropped from +22 to 0 px. The soles keep their floor height. The three-quarter shoe IoU went from .458 to .457. Whole-body IoU below row 229 went **.8684 → .8690 front, .8134 → .8186 three-quarter, .8655 → .8599 profile, .8313 → .8319 back**. One whole-figure reader preferred the earlier profile trouser drape. Gait and foot-plant animation were not tested. [Shoe measurements](tmp/astra_j6/audit/shoes.json) · [Whole-body comparison](tmp/astra_j6/audit/aj6_core_j1c_comparison.json)

The pocket trial compressed the outer bellows and webbing together, retaining the original textures and topology. The front thigh-pocket width went from 56.6 to 49.4 px against approximately 52 px drawn. Profile width held at 90.2 px against approximately 72 px drawn. All six decisive votes favoured the original, particularly its straighter hanging straps. The final build retains the starting pockets. [Pocket measurements](tmp/astra_j6/audit/pockets.json)

## Blind readers

Each round used two fresh readers, opposite side assignments, the drawing in the middle, shuffled cases and one identical-pair control per reader. Both controls tied in every row. Counts exclude controls. [Per-card choices and decoded outcomes](tmp/astra_j6/audit/readers.json)

| Comparison | Candidate / earlier / tie | Result |
|---|---:|---|
| Sleeve fit `aj60` vs start | **6 / 2 / 0** | Won front, profile and back. Lost three-quarter twice. |
| Chest `aj61` vs start | **6 / 0 / 0** | Won both reads in all three views that show the chest. |
| Feet `aj62`, tight shoe crops | 0 / 0 / 8 | Readers saw the shoes and cuffs move together and could not establish placement. |
| Feet, hip-to-floor crops with fixed drawing toe/heel guides | **4 / 0 / 4** | Won both profile and three-quarter reads. Front and back tied. |
| Pocket trial vs start | 0 / 6 / 2 | Dropped. |
| Arm pose trial vs start / added to fitted sleeve | 1 / 7 / 0 in each round | Dropped. |
| Shallower sleeve variant vs start / vs kept sleeve | 6 / 2 / 0 versus start, 0 / 8 / 0 versus kept sleeve | Dropped. |
| Completed stack, whole figure vs `oj_core_j1c` | **5 / 3 / 0** | Won both front and back reads, lost both three-quarter reads, split profile. |

## Head gates and transfer

The judged pocket, arm-pose and shallower-sleeve alternatives also passed both head gates and the zero-pixel collar check. Diagnostic material ablations and unjudged previews were used only to investigate the defects. [Rejected-candidate head gates](tmp/astra_j6/audit/other_gates.json)

The start, each of the three kept tags, and the final build separately scored **39/39 unmasked and 39/39 garment-masked**. The masked scorer replaced visible garment ID pixels with the matching bare render before running the canonical metric. Each kept build had **0 RGB pixels changed above row 700** against matched J1c head renders in all nine shots. The first difference anywhere in the finished stack was row 806. All four registered full-body renders also had zero changes above the top-of-collar plane. Across the nine complete head frames, every changed pixel fell within the union of the rendered before/after garment ID masks. Opus’s independent geometry stencil, projecting both the old and new clothing silhouettes, also covered every change. Its seven protected meshes and 33 head-related joints passed byte/matrix checks. [Garment ID pixel proof](tmp/astra_j6/audit/garment_id_pixels.json) [Canonical scores](tmp/astra_j6/audit/gates.json) · [Exact pixel counts](tmp/astra_j6/audit/head_pixels.json) · [Independent geometry guard](tmp/astra_j6/audit/aj6_core_j1c_head_guard.json)

The following commands run from the repository root. Pass each tag as a separate argument. `aj60` and `aj61` can be applied independently. Include `aj62` when the foot correction is wanted. The script reads the pinned J1c body and original costume artwork, checks mesh topology and existing values at the edit sites, and merges only the selected deltas. Reordering tags produced the same active data. Reapplying all tags to the finished build preserved its JSON and binary chunk exactly. [Stacking script](tmp/astra_j6/combine.sh) · [Implementation](tmp/astra_j6/j6.py)

```bash
J6=work/jade_r15/tmp/astra_j6
START=work/jade_r15/tmp/opus_j5/build/oj_core_j1c.glb
"$J6/combine.sh" "$START" "$J6/build/aj6_core_j1c.glb" aj60 aj61 aj62

BUN=work/jade_bun/3d_astra/build/oj_core_j1c_bun3d_b.glb
"$J6/combine.sh" "$BUN" "$J6/build/bun_transfer.glb" aj60 aj61
```

The same jacket command was tested on the `3d_opus` bun. On both buns it changed only jacket positions, normals and base colour. The Astra bun lighting and nine head views were rendered. Its original and transferred GLBs both scored **30/39 unmasked** against the hair-down references. Applying the bun team’s independent hair/pencil mask to the transferred frames gave **39/39**. The transfer changed **0 pixels above the collar** against the starting bun. The Astra and Opus B inputs had identical SHA-256 hashes, as did the two transferred outputs. Dry runs on the distinct Opus k24 and kc inputs also passed. Their existing non-jacket buffer views were byte-identical after transfer. Those two later variants were checked at the GLB level only. [Bun compatibility checks](tmp/astra_j6/audit/bun_compat.json) [Bun proof](tmp/astra_j6/audit/bun_pixels.json) · [Astra bun test GLB](tmp/astra_j6/build/bun_transfer.glb)
