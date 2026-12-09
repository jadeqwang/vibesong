# Max round 7 · Shirt

**am70 standing and am70g playing pass the deformation, hold and head gates. The final blind comparison tied 12–12.** The set-in sleeve starts near the drawn shoulder point, falls into a lower armhole, and gathers above a rolled cuff. The accepted collar stays on both rigs. One reader preferred the new shirt on ten plates and the other on two. They differed on whether the cuff folds or the straighter underarm drape better matched the drawing. [Drawing and model sheet](tmp/astra_max7/am_jade_sheet.jpg) · [Standing GLB](tmp/astra_max7/build/am70.glb) · [Guitar GLB](tmp/astra_max7/build/am70g.glb)

## Shoulder and armhole

Widths below are registered drawing pixels. At standing row 290 I intersected the projected shirt triangles with the scanline and retained the nearest visible panel at each pixel. For guitar I measured the picking sleeve in the R5 torso crop, at the lower of its two shoulder stations. I remeasured both starts with this same method. Prior reports using rendered material masks differ by up to a few pixels. [Measurement code](tmp/astra_max7/measures.py) · [Full data](tmp/astra_max7/audit/measurements.json)

| Sleeve cap width, px | Drawing | Before, om42a / am60 | After, am70 / am70g |
|---|---:|---:|---:|
| Standing front, image left / right | 26 / 26 | 46 / 47 | 25 / 23 |
| Standing three-quarter, left / right | 13 / 48 | 19 / 66 | 6 / 36 |
| Standing profile | 74 | 91 | 71 |
| Standing back, left / right | 31 / 32 | 34 / 38 | 28 / 32 |
| Guitar front, picking arm | 34 | 63 | 42 |
| Guitar three-quarter, picking arm | 41 | 73 | 49 |

| Shoulder outline | Drawing | Before | After |
|---|---:|---:|---:|
| Front shoulder crown, left (x, y), px | ≈ (135, 255) | (150, 245) | (141, 250) |
| Front shoulder crown, right (x, y), px | ≈ (337, 258) | (327, 244) | (341, 255) |
| Front armhole x at row 290, left / right, px | ≈ 146 / 325 | 170 / 306 | 148 / 330 |
| Front silhouette span, rows 282 / 300, px | 228 / 236 | 227 / 237 | 226 / 236 |
| Front shoulder slope, left / right | 28.3° / 28.3° | 29.4° / 26.0° | 28.3° / 26.0° |
| Shoulder outline RMS error, front / three-quarter, px | 0 / 0 | 2.09 / 3.03 | 1.56 / 2.75 |
| Shoulder outline RMS error, profile / back, px | 0 / 0 | 5.57 / 3.60 | 5.57 / 4.40 |
| Picking shoulder slope, front / three-quarter | 25.9° / 25.9° | 20.0° / 29.9° | 23.0° / 29.9° |

The outward shift brought the front and profile cap widths close to the drawing. Both three-quarter caps now run narrow. The drawing’s front seam disappears into the armpit crease near (153, 326) and (315, 321), with roughly 5 px uncertainty in height. Its lowest point is hidden. The lowest points of the model’s complete sewn loops moved from (170, 334) / (305, 334) to (155, 348) / (316, 345). These last coordinates include cloth behind the visible crease.

## Cloth and fit

I refit the metre-scale MakeHuman shirt already on Max. I cut 176 seam segments across the two armholes, redistributed the shoulder dome and underarm ease, and fitted a 26-vertex ring through each elbow. Two strips of fabric join the upper sleeve to the hem through that ring. I chose their triangulation against the posed skin, neighbouring cloth and the opposite edges of the fold. Six shaped rings form each rolled cuff. A short binding joins the sleeve opening to the roll. This also untwists the original guitar cuff. The two cuff rims follow the forearm in the playing hold. I separated the two overlapping fronts at the placket by advancing the facing 2 mm and recessing the underlap 6 mm. Both finished garments contain 6,115 triangles. [Cut and shaping](tmp/astra_max7/tailor.py) · [Cuff construction](tmp/astra_max7/roll.py) · [Elbow construction](tmp/astra_max7/elbow_gusset.py) · [Front fit](tmp/astra_max7/front_fit.py)

The sleeve, bodice and cuff carry separate grain. The final bake samples stripe colour, weave and elbow shading from the approved drawings, using front, side, back and picking-arm registrations. It retains the pocket, button stand, back yoke and collar. The new atlas belongs only to the shirt. Its geometry and fabric follow Max’s skin weights. [Drawn fabric](tmp/astra_max7/drawing_fabric.py)

**Licence and credit.** MakeHuman system garment *male_casualsuit03*, distributed with MPFB. Data Collection AB, Joel Palmius and Jonas Hauquier, CC0 1.0. The local material file names all three rights holders and records the September 2020 CC0 dedication. I reused that installed garment, retained Max’s scale, and used the project’s approved drawings for the new textile. [Project credit](../../docs/credits_models.md) · [MakeHuman asset catalogue](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html)

## Blind comparisons

Each reader saw four standing views and two guitar views at both figure scale and shoulder scale. The drawing sat in the centre. A and B swapped between readers. Two additional pairs per reader contained byte-identical decoded candidate panels. Eight fresh readers participated, two per comparison. [Final comparison key](tmp/astra_max7/audit/am70_key.json) · [First and final totals](tmp/astra_max7/audit/judging.json)

| Final view | Figure, new–start | Shoulder, new–start |
|---|---:|---:|
| Standing front | 1–1 | 1–1 |
| Standing three-quarter | 1–1 | 1–1 |
| Standing profile | 1–1 | 1–1 |
| Standing back | 1–1 | 1–1 |
| Guitar front | 1–1 | 1–1 |
| Guitar three-quarter | 1–1 | 1–1 |
| **Total** | **6–6** | **6–6** |

Both final readers tied both controls. Reader 1 preferred the new shirt everywhere except profile, citing elbow gathers and continuous folded cuffs. Reader 2 preferred the starts everywhere except profile, citing smoother underarms, rounder shoulder caps, a smoother back yoke and straighter torso stripes beside the guitar. The measured fit improved, but the exact delivery files have no blind visual majority. [Reader 1](tmp/astra_max7/audit/reader1.txt) · [Reader 2](tmp/astra_max7/audit/reader2.txt)

| Earlier comparison | New–start | Reason for another pass |
|---|---:|---|
| Native flat-pattern grain | 0–24 | Both readers saw pointed shoulders, angular elbow folds and sideways-pulling stripes. |
| Drawn fabric on the first elbow | 21–3 | Lost the profile figure twice and its close-up once. The sleeve also crossed itself in deep flexion. |
| Rebuilt elbow and separated front facings | 18–6 | Both readers preferred am60 in guitar three-quarter, and the back split. A single pair of standing sleeve triangles still touched at 30/32 of the elbows transition. |

For the last correction I shifted 0.003 of one corner’s skin weight from the right forearm to the upper arm while pinning the standing position and normal. Compared with the 18–6 version, 13 pixels changed in the full front render and 14 in standing three-quarter, by at most two 8-bit levels. The profile, back and guitar renders were unchanged. I used fresh readers on the exact corrected files. All four controls tied in each earlier comparison. [First trial](tmp/astra_max7/audit/first_reader1.txt) · [Second trial](tmp/astra_max7/audit/second_reader1.txt) · [Third trial](tmp/astra_max7/audit/third_reader1.txt) · [Decoded results for all four comparisons](tmp/astra_max7/audit/judging.json)

## Deformation and guitar hold

I tested each exported GLB at 289 poses. These cover standing, nine endpoints including the D hold, and 31 intermediate rotations on each transition. Exact triangle tests returned zero shirt crossings against the torso/limb skin and neck meshes, and zero crossings for all six pairings of sleeve, bodice, roll and binding. Independent tests within each of those four groups also returned zero. The cloth-pair check excludes triangles with a sewn neighbour within 0.1 mm. The original sleeve/roll versus bodice test found crossings at 177 standing-build samples and 179 guitar-build samples. Continuous time between samples and arbitrary performance choreography remain untested. [Standing results](tmp/astra_max7/audit/am70_allcontacts.json) · [Playing results](tmp/astra_max7/audit/am70g_allcontacts.json) · [Between-panel test](tmp/astra_max7/allcontacts.py) · [Within-panel test](tmp/astra_max7/panel_check.py) · [Standing self-contact counts](tmp/astra_max7/audit/am70_panel_contacts.json) · [Playing self-contact counts](tmp/astra_max7/audit/am70g_panel_contacts.json)

| Static D hold or release | am60 | am70g |
|---|---:|---:|
| Shirt / strap intersecting triangle pairs | 0 | 0 |
| Collar / strap sampled clearance, mm | 10.54 | 10.54 |
| Cuff axial span, left / right, mm | 65.27 / 65.27 | 65.27 / 65.27 |
| Index / middle / ring pad to string, mm | 0.11 / 0.02 / 0.12 | 0.11 / 0.02 / 0.12 |
| Fretting vertices inside board | 0 | 0 |
| Forearm / lower bout, closest sampled distance, mm | 0.568 | 0.568 |
| Minimum axial forearm clearance, mm | 0.975 | 0.975 |
| Free pick displacement at 2 s, mm | 0.435 | 0.435 |
| Unpinned guitar origin / headstock at 6 s, R5 rigid supports, mm | 1.72 / 2.86 | 1.72 / 2.86 |

The six-second test keeps the R5 rigid support cells and strap chain, loads the final shirt’s torso surface, and ends at 0.00185 mm/s linear speed and 0.00083°/s angular speed. Rebuilding the coarse collision proxy from scratch gives **1.91 / 2.79 mm**, ending at zero linear and angular speed. The exact zero-intersection result is for the exported shirt and strap in the playing hold. [Garment triangles](tmp/astra_max7/audit/am70g_garments.json) · [Hold and both proxy runs](tmp/astra_max7/audit/hold_final.log)

## Head gates, eye merge and rebuild

Each GLB scores **39/39 unmasked and 39/39 masked**. The 13 canonical views have **0 changed pixels above either collar line** against their respective starts. The seven active playing views also have zero. The garment fit moves 762 covered MaxBody vertices and pins the neckline. Checks preserve the original head meshes and materials, original images, skeleton, and all 65 guitar animation channels byte-for-byte where stored as binary payload. [Standing pixel gate](tmp/astra_max7/audit/am70_canonical_pixels.json) · [Guitar pixel gate](tmp/astra_max7/audit/am70g_canonical_pixels.json) · [Playing pixel gate](tmp/astra_max7/audit/am70g_playing_pixels.json)

Run `work/max_r1/tmp/astra_max7/combine.sh INPUT.glb OUTPUT.glb` to apply the shirt to a compatible standing or guitar build. It checks the bind skeleton, starting shirt and edited skin positions. I applied it to the released am80 and am80g eye builds and verified that the merged shirt mesh, atlas and covered-skin delta match the corresponding round-7 file. Both round-8 eye payloads survived the merge. The two combined GLBs also scored 39/39 raw and masked, with zero changed pixels above either collar in all 13 canonical views against am80 and am80g. [Combine script](tmp/astra_max7/combine.sh) · [Standing merge proof](tmp/astra_max7/audit/am70_eyes_merge.json) · [Guitar merge proof](tmp/astra_max7/audit/am70g_eyes_merge.json) · [Merged standing head gate](tmp/astra_max7/audit/eyes_am70_head.log) · [Merged guitar head gate](tmp/astra_max7/audit/eyes_am70g_head.log)

The two exports reproduced byte-for-byte from the credited inputs and round scripts. The GLBs, sheet and rendered plates are local artifacts. The commit contains text only. [Rebuild](tmp/astra_max7/rebuild.sh) · [Verification](tmp/astra_max7/verify_release.sh) · [Release hashes](tmp/astra_max7/audit/release.sha256) · [Rebuild hashes](tmp/astra_max7/audit/rebuilt.sha256)
