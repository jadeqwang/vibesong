# 3D bun i · Opus

**i keeps h's front and makes the bun a distinct round ball in both profiles and in all four quarter views.** Two fresh blind readers chose i over h in 17 of 18 votes across all nine cameras: 0 losses and 1 tie (high front). That includes the front at 2–0. Against b, i won 12–6. **Both readers still preferred b in both profiles.**

[Turnaround sheet](../../../assets/concepts/jade_turn_r2_bun/3d_i/sheet.jpg) · [Jacketed GLB (aj70 aj61 aj62)](build/oj_core_j1c_bun3d_i_aj7.glb) · [Bare GLB](build/oj_core_j1c_bun3d_i.glb) · [Work log](LOG.md) · [Sculpt](sculpt_i.py) · [Rebuild](rebuild_i.sh)

## What changed (hair and pencils only, starting from h's exact mesh)

1. **Crown lowered into a sweep.** h's crown had a solid shoulder underlay and the back-pushed crest, both topping out around 1.68 m. That was as high as the knot, so the profile read as a flat-topped helmet. Behind the frontal fold (z < +12 mm), the hair layers are now pressed radially toward the skull. Thickness tapers from 35 mm to 18 mm toward the knot. The scaling is per direction and keeps the layer order and the UVs. The frontal fold, face-framing locks and nape are untouched.
2. **Knot made a round ball.** The knot (core plus back turns) moves 14 mm back and 12 mm up. It is scaled ×1.1 and stretched ×1.3 in depth, along the back camera's axis, so the back outline is barely affected. A soft spherical clamp (radius 45 → 75 mm, tanh) pulls the sideways and rearward spikes into a ball. Loops that point **up** get +50 mm of extra allowance. This keeps a loopy tuft above the crown, which readers wanted in the front view; the first build without it lost the front 0–2.
3. **Seat kept.** Hair within 45–90 mm of the knot centre is dragged along with it, so the swept locks still enter the ball. There is no gap and no stalk.
4. **Pencils refit** with h's c2 search (`fit_h.py`, OCC=1, NTRY=18000, 1.4× width) on the new ball.

Profile top curve (world y in m at fixed depth stations, [table](out/topcurve_i.txt)): i runs from a 1.652 crown down a smooth saddle to 1.611 at z = −60 mm, then rises to a **1.675 ball top** at z = −100 mm. That puts the ball 6 cm above the saddle and 2 cm above the crown line. h was a flat 1.68 plateau from z = −30 to −60 mm, with no separate ball. b rises to its ball at 1.673.

## Measurements

Each cell is protrusion area (H²) / centroid height above the chin (H). These use the relay's established rule (largest connected hair area outside a 33 mm dilation of the skull) on the Godot renders. [measure.json](renders/i/measure.json)

| Camera | v5 | b | f | h | **i** |
|---|---|---|---|---|---|
| Front | .0479 / 1.063 | .0489 / 1.035 | .0463 / 1.043 | .0465 / 1.041 | **.0487 / 1.042** |
| High front | .1611 / .905 | .0457 / .910 | .0331 / .906 | .0413 / .915 | **.0536 / .926** |
| Three-quarter left | .1337 / .787 | .0533 / 1.010 | .0490 / 1.014 | .0648 / 1.006 | **.0733 / .984** |
| Three-quarter right | .1353 / .754 | .0617 / 1.044 | .0489 / 1.051 | .0581 / 1.029 | **.0763 / 1.019** |
| Profile left | .0944 / .723 | .0972 / .913 | .0927 / .738 | .1425 / .877 | **.1490 / .822** |
| Profile right | .0896 / .691 | .0906 / .871 | .0865 / .694 | .1314 / .827 | **.1374 / .773** |
| Back | .0053 / .987 | .0559 / 1.023 | .0492 / 1.025 | .0526 / 1.027 | **.0593 / 1.033** |

- **Front:** area +.0022 H² vs h, centroid +.001 H, inside the brief's .01 H window.
- **Quarter views and high front:** i gains area toward v5 (q34 .073 / .076 vs h .065 / .058, about 55% of v5) and its centroids moved down toward v5.
- **Profiles:** the centroid moves .055 H toward v5 on both sides. The area stays too large (.149 / .137 vs v5 .094 / .090). The whole hair envelope, including the wide side "brim" above the ear, is still bigger than painted. f and b match v5's area better.
- **Back:** area grew slightly (.0593 vs .0526). v5's back protrusion is nearly zero.

Cap rise above the highest hair (pink / blue, H):

| Camera | v5 | h | **i** |
|---|---|---|---|
| Front | −.034 / −.034 | −.032 / −.028 | **−.008 / −.002** |
| Profile left | +.099 / +.099 | −.051 / −.002 | **−.029 / +.023** |
| Profile right | +.125 / +.140 | −.005 / −.060 | **+.018 / −.035** |
| Back | +.076 / +.081 | −.026 / −.009 | **−.014 / +.001** |

The right-profile blue cap improved from −.060 to −.035 H, but is still far below v5's +.140. In front, both caps now sit about .03 H higher relative to the hair top than in v5 and h. Front shaft widths are 32.0 / 31.5 px for pink and 31.5 / 31.5 px for blue, against the painted 32.0 / 31.5. [widths](renders/i/width.log)

## Pencils (c2 constraints, placed pose)

| | Pink | Blue |
|---|---:|---:|
| Shaft span in hair | 138.9 mm | 174.1 mm |
| Tip beyond last hair hit | 37.7 mm | 21.2 mm |
| Rear shaft samples hidden | 7/7 | 7/7 |
| Axis clearance to skull (fit) | 53.9 mm | 24.7 mm |
| Rapier surface clearance to skull | +46.88 mm | +17.66 mm |
| Rapier distance to hair | −7.79 mm | −8.50 mm |

The closed core is watertight and both crossings lie inside it. Both tips are visible from behind the knot. Rapier pencil-to-pencil surface clearance is 2.69 mm. The axis gap at closest approach is 16.4 mm, so the pencils pass near each other inside the ball rather than truly crossing. Retention under animation is untested. [core](out/core_fit_i.json) · [fit](out/fit_i.json) · [tips](out/tips_i.json) · [Rapier](out/phys_i.json) · [fitted lines](out/pens_i.json)

## Blind comparisons

Round 2 is the delivered build, with fresh readers 3 and 4. Panels are side-swapped between readers, the v5 painting is in the middle, and the rear three-quarter views use the back painting. There were 18 real comparisons per reader plus 3 byte-identical controls (i|i front, i|i profile_r, h|h q34_l). Controls scored **5/6**: reader 3 called the h|h q34_l pair RIGHT. Reader 4 pixel-compared the panel crops with ImageMagick before voting. [key](round2/judges/key.json) · [control hashes](round2/judges/control_sha256.json) · [votes 3](round2/judges/votes1.json) · [votes 4](round2/judges/votes2.json) · [tally](round2/judges/tally.json)

| Camera | i vs h | i vs b |
|---|---|---|
| Front | i / i | i / b |
| High front | tie / i | i / b |
| Three-quarter left | i / i | i / i |
| Three-quarter right | i / i | i / i |
| Profile left | i / i | **b / b** |
| Profile right | i / i | **b / b** |
| Back | i / i | i / i |
| Rear three-quarter left | i / i | i / i |
| Rear three-quarter right | i / i | i / i |
| **Seven painted, i W–L–T** | **13–0–1** | **8–6–0** |
| **All nine, i W–L–T** | **17–0–1** | **12–6–0** |

The high-front tie came from reader 3 voting SAME on a real i/h pair.

**Round 1** (earlier build without the upward-loop allowance, lift 26 mm; [ballots](round1/judges/tally.json); build in `round1/`) went 15–3 against h. Both readers chose h's front (they said i's crown was flatter, with no tuft) and it split high front. Against b it went 10–8. Only 2 of 6 controls were called SAME in that round: the prompt allowed "EQUAL", and readers used it for identical pairs. Round 2 tightened the wording. Round 1 is not pooled into round 2.

## Gates (delivered build)

- **Uncovered pixels:** 0 changed pixels outside the union of the h and i hair/pencil ID masks, in all 9 sheet and 9 canonical frames. This holds for bare i vs bare h and for i_aj7 vs h_aj7. [pixels i](out/pixels_i.json) · [pixels i_aj7](out/pixels_i_aj7.json). The round-1 build had 5 background pixels in q34_r turned pencil-yellow, a 1-px sliver the ID pass missed; this build has none.
- **Eye zones:** 0 of 7,075 / 7,107 / 7,353 px changed in front / q34_l / q34_r, vs h and vs the pin, on both GLBs. [eyes](out/eyes_i.json)
- **Head scorer (canonical):** **39/39 masked** on i and i_aj7. **32/39 unmasked**, the same seven failure kinds as h:
  - front: LPIPS .099 and skin ΔE 2.17
  - q34_l: LPIPS .151 and ΔE 3.93
  - q34_r: landmark RMS 1.614% (aj7 1.616%; h 1.588%), LPIPS .146 and ΔE 5.14
  - [scores](proof/i/scores.json) · [masked](proof/i_masked/scores.json) · [aj7](proof/i_aj7/scores.json) · [aj7 masked](proof/i_aj7_masked/scores.json)
- **Jacket:** aj70 aj61 aj62 were re-applied with `work/jade_r15/tmp/astra_j7/combine.sh`, run in a bwrap mount with scratch in this folder. The same command on bare h reproduces h_aj7 byte-for-byte. i vs i_aj7: 0 above-collar pixels and 0 hair/pencil pixels in all 18 frames. [jacket](out/jacket_i.json)
- **Reproducible:** `./rebuild_i.sh` regenerates both GLBs byte-identically from h's sources. [release.sha256](out/release.sha256). The fal / Hunyuan spend was $0.

## Not fixed / open

- **Profiles still lose to b (0–4).** Readers' reasons: b's bun sits high and rounder, the sweep is smoother, and its pencils form a clear V. i's profile still has h's oversized hair envelope: a wide side brim above the ear and a long back. That is why profile area remains ~55% over v5.
- **Coordinator item 3 (clean-up) is not done.** The ragged short nape fringe and the stray strands crossing the ear come from h's Hunyuan scalp and cheek locks, and are unchanged. The compressed crown also shows some layered/scaly strand texture in profile, because squeezed layers sit close together.
- **The back knot is smoothed.** The spherize softened the spiral detail of h's knot, though readers still chose i's back 2–0 over h and over b.
- Pencils meet near each other inside the ball (16 mm axis gap) rather than crossing as a clean X.
- Retention under animation and expression poses is untested.
