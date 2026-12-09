# 3D bun d · Astra

**Both blind readers chose d over b and c in front. Both still chose b in both profiles, and each older version beat d from the back.** The frontal mound measures .0481 H² against .0479 painted. In left profile the protruding hair sits .045 H lower than c, with .114 H still to go to the drawing.

[Turnaround sheet with the aj6 jacket](../../../assets/concepts/jade_turn_r2_bun/3d_d/sheet.jpg) · [Bun GLB](build/oj_core_j1c_bun3d_d.glb) · [Bun and aj6 jacket GLB](build/oj_core_j1c_bun3d_d_aj6.glb)

## Shape and pencil fit

I re-seated the isolated Hunyuan strands from b on c's cleaned scalp. Only triangles with all three vertices inside the old knot were eligible. This preserves c's removal of the 733 junction triangles. The upper whorl turns towards the crown, the lower fold extends down the back, and two tapered loops follow the upper surface. A closed core follows the actual cross-sections of the Hunyuan knot and sits 4 mm inside the sampled envelope. This closes the open underside where the pencil lines pass. The under-shell, nape cut and shaded hair material come from c. The lower side locks narrow in depth, bend back towards the neck and taper inward at the ends. One mesh serves every camera. No generation calls or spend.

The pure Hunyuan transfer left only about 7 mm of knot intersection per shaft. Trials with a separate crest produced a visible gap in profile. A fuller rear fold improved coverage over the blue shaft but raised the left-profile area to .129 H² and reduced the front mound to .043 H². I kept the inset core and the uninterrupted Hunyuan surface for release. [Release sculpt](rounded.py) · [Rebuild](rebuild.sh) · [Trial log](LOG.md)

| At the fitted pose | Pink | Blue |
|---|---:|---:|
| First hair hit from cap | 78.9 mm | 102.2 mm |
| Path inside closed core | 128.0 mm | 95.0 mm |
| Tip beyond last hair surface | 31.6 mm | 13.9 mm |
| Rear-facing shaft samples hidden by knot | 7/7 | 6/7 |
| Rapier pencil surface to skull | +19.54 mm | +10.08 mm |
| Rapier pencil surface to hair | −7.53 mm | −7.33 mm |

Both closest-approach points are inside the watertight core. Both tips emerge below the knot in back. Rapier measures **3.33 mm** between pencil surfaces. Pencil mesh accessors match c exactly, including the 1.4× cross-sections. Front shaft widths are 32.0 / 31.4 px pink / blue against 32.0 / 31.5 px painted. Back widths are 31.5 / 32.5 px against 33 / 32 px. The changed hair hides the sampled yellow segment of the pink pencil in left profile and the blue in right three-quarter. Caps and angles retain c's fit, including its profile-right color-order discrepancy. Grip and friction during animation remain untested. [Line checks](out/fit_d.json) · [Core intersections](out/core_fit.json) · [Rapier](phys/out.json) · [Shaft measurements](renders/d/penwidth.json)

## Turnaround measurements

Each cell lists **v5 / b / c / d**. H is the fixed painted chin-to-dome span for that view. Area and centroid use the largest connected hair protrusion outside the same dilated skull. Lock coverage uses the turnaround's luminance measurement in front of the ear. In back, the protrusion statistic measures only the hair outside the skull outline. The readers judged the visible knot itself. [Per-view measurements and cap coordinates](renders/d/measure.json) · [Lock coverage](out/lockcov.json)

| View | Protrusion area, H² | Centroid above chin, H | Lock coverage, H² |
|---|---|---|---|
| Front | .0479 / .0489 / .0505 / **.0481** | 1.063 / 1.035 / 1.029 / **1.056** | .1706 / .1516 / .1580 / .1533 |
| High front | .1611 / .0457 / .0498 / .0435 | .905 / .910 / .909 / .926 | .1574 / .1354 / .1427 / .1377 |
| Three-quarter left | .1337 / .0533 / .0530 / .0617 | .787 / 1.010 / 1.011 / .996 | .1577 / .1493 / .1482 / .1410 |
| Three-quarter right | .1353 / .0617 / .0664 / .0502 | .754 / 1.044 / 1.016 / 1.073 | .1684 / .1640 / .1604 / .1528 |
| Profile left | .0944 / .0972 / .1018 / .1017 | .723 / .913 / .882 / **.837** | .1362 / .1623 / .1495 / .1437 |
| Profile right | .0896 / .0906 / .0921 / .0888 | .691 / .871 / .838 / **.797** | .1223 / .1436 / .1479 / **.1415** |
| Back | .0053 / .0559 / .0602 / .0553 | .987 / 1.023 / 1.017 / 1.042 | — |

The frontal protrusion centroid has the same integer x-coordinate as the painting, 519 px. In three-quarter views it remains too central, especially on the right. The thinner lower locks move both profiles towards v5 and take coverage away from the already sparse front and three-quarter views.

## Blind comparison

Two fresh readers received inverse left/right orders for all 14 real pairs. The painting stayed in the middle, with identical crop and scale across each row. Both readers identified both hidden identical pairs, **4/4 controls**. Each cell below gives reader 1 / reader 2. The rear three-quarter views have no matched painting and appear on the sheet without votes. Judging used the bun-only build so the jacket was consistent across the renders. [Blinded row key](out/judges/key.json) · [Votes](out/judges/votes.json) · [Readers' visual reasons](out/judges/reasons.md)

| View | d vs b | d vs c |
|---|---|---|
| Front | d / d | d / d |
| High front | b / d | d / d |
| Three-quarter left | d / d | d / c |
| Three-quarter right | b / b | c / c |
| Profile left | b / b | d / d |
| Profile right | b / b | d / c |
| Back | b / b | c / c |
| **Total** | **5 d, 9 b** | **8 d, 6 c** |

Readers favored d's raised, uneven front loop. In left profile b showed both pencil caps more clearly. In right profile b sat closer against the gathered hair. In back, the earlier builds gave the readers a clearer central wrap and more convincing pencil entry points. Although d's crossing is physically hidden, the visible blue-ended shaft extends well across the upper back surface.

## Head and jacket gates

The material-tag audit found **0 changed pixels outside hair and pencils** against c in all 18 camera comparisons. Against the hair-down pin the result was also zero in all seven painting cameras and nine canonical cameras. In the seven painting frames, the exact above-collar changes against c, in table order, were 60,029 / 46,903 / 73,538 / 79,748 / 93,203 / 97,973 / 137,950 pixels. All were inside the authorized accessory silhouettes. The three primary iris/sclera masks had **0 changed pixels** against c and the pin across 7,075 / 7,107 / 7,353 sampled pixels. The only mesh with changed accessors from c to d is JadeBunHair. [Per-camera pixel audit](out/pixels_d.json) · [Eye audit](out/eyes_d.json) · [Mesh and texture comparison](out/mesh_check.json)

Bun d scores **32/39 unmasked** and **39/39 hair/pencil-masked**. Bun b scored 30/39 and c scored 31/39 unmasked. The seven failing unmasked cells are below. These comparisons use the canonical hair-down face reference. [Unmasked scores](proof/d/scores.json) · [Masked scores](proof/d_masked/scores.json)

| View | Failed unmasked fields |
|---|---|
| Front | LPIPS .099 (limit .060), skin ΔE 2.16 (limit 2.0) |
| Three-quarter left | LPIPS .151, skin ΔE 3.95 |
| Three-quarter right | Landmark RMS 1.637% (limit 1.5%), LPIPS .145, skin ΔE 5.13 |

The jacket build applies **aj60 + aj61** to d with Jade's J6 combiner. Only JadeJacket2 positions, normals and the jacket texture changed. There were **0 changed pixels above the collar** in all nine canonical cameras and all nine sheet cameras. All hair and pencil pixels in the sheet cameras also matched. The published sheet and PNGs show the jacket build. Its separately run scorer also gives **32/39 unmasked and 39/39 masked**, retaining jacket differences in the masked pass. It fails the same seven fields. The right three-quarter landmark RMS is 1.645% on this version. [Canonical jacket comparison](out/jacket.json) · [Sheet-camera jacket comparison](out/jacket_sheet.json)

**Release SHA-256**

| GLB | SHA-256 |
|---|---|
| Bun d | `4de6c8f29eb913fd806648d9448da225b8b442e1aadcd3e0eed842a3c9c5cecc` |
| Bun d with aj60 + aj61 | `5b12c6cb31475de5dd421af0d1c0867eacde484dabe34264a5ca43edb6cdeba2` |

## Notes for next turn

- Keep d's front crest and the fitted pencil geometry. The painted left-profile centroid is still .114 H below d and the right is .106 H below. Preserve the front measurement while rounding the low outer return in side view. Compare to b for how the hair settles onto the head and how much of each pencil remains visible.
- In back, use c's entry points as the visual reference. Bring loose hair over the exposed upper blue shaft close to the entry, without moving the caps. The tested broad rear overlay added too much profile area.
- Keep the right-profile lock taper under comparison with c. Coverage improved by .0064 H² and remains .0192 H² above the drawing. Check the front and both three-quarters whenever removing more lock volume.
