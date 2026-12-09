# 3D bun h

[Turnaround sheet](../../../assets/concepts/jade_turn_r2_bun/3d_h/sheet.jpg) · [Jacketed GLB](build/oj_core_j1c_bun3d_h_aj6.glb) · [Bare GLB](build/oj_core_j1c_bun3d_h.glb) · [Work log](LOG.md)

**H preserves Jade’s front read.** Both blind readers tied h with f head-on and preferred h in high front, right three-quarter and back. Both preferred f and b in both profiles. Across all nine cameras h scored 10 wins, 6 losses and 2 ties against f.

## Sculpt and measurements

H keeps f’s full-height frontal fold and nape. The loose upper strand now curves diagonally in depth, making an arch in profile. A solid crown support and eight draped scalp locks close the gap ahead of the widened rear knot. Three tapered turns wind around the actual rear surface. Posterior scalp triangles use g’s strand-aligned texture coordinates. The front retains f’s original atlas and all 782 faces at the scalp-to-tendril boundary. All nine cameras use the same mesh. Existing relay meshes supplied the sculpt. Hunyuan/fal spend was **$0**. [Crown and knot](sculpt_h.py) · [Swept locks](sweeps.py)

Each cell gives protrusion area in H² followed by its centroid height above the chin in H. H is the painted chin-to-dome span for that camera. The relay measures the largest connected hair area outside a 33 mm dilation of the projected skull. V5 supplies seven matched paintings. [Camera measurements](renders/h/measure.json)

| Camera | v5 | b | d | f | h |
|---|---:|---:|---:|---:|---:|
| Front | .0479 / 1.063 | .0489 / 1.035 | .0481 / 1.056 | .0463 / 1.043 | **.0465 / 1.041** |
| High front | .1611 / .905 | .0457 / .910 | .0435 / .926 | .0331 / .906 | **.0413 / .915** |
| Three-quarter left | .1337 / .787 | .0533 / 1.010 | .0617 / .996 | .0490 / 1.014 | **.0648 / 1.006** |
| Three-quarter right | .1353 / .754 | .0617 / 1.044 | .0502 / 1.073 | .0489 / 1.051 | **.0581 / 1.029** |
| Profile left | .0944 / .723 | .0972 / .913 | .1017 / .837 | .0927 / .738 | **.1425 / .877** |
| Profile right | .0896 / .691 | .0906 / .871 | .0888 / .797 | .0865 / .694 | **.1314 / .827** |
| Back | .0053 / .987 | .0559 / 1.023 | .0553 / 1.042 | .0492 / 1.025 | **.0526 / 1.027** |

Front area changed by +.0002 H² and centroid by −.002 H. High front gained .0082 H², three-quarter left .0158, and three-quarter right .0092. They reach 26%, 48% and 43% of v5’s area. The quarter-view masses remain higher than painted. The back protrusion is also larger than f’s.

In profile the crown-to-knot notch closed. On a fixed chord sampled at 19 stations between the crown and the whorl, maximum downward deviation went from 106.5 / 112.7 px in f to 0.0 / 0.0 px in h. B measured 15.6 / 9.3 px. The filled sweep overshoots the painting in area and height. F has the closer profile area and centroid on both sides. Of 1,671 sampled columns across the lower core, 1,420 overlap gathered hair by at least 1 mm (85.0%, f 85.1%). Median overlap depth increased from 5.4 to 8.3 mm. [Profile curves](out/profile_curve.json) · [Attachment](out/seat.json)

## Pencil placement

The c2 search retained rigid library pencils at 1.4× width and checked rear-tip visibility. It fit the front eraser ends to rows 208 / 205 px against painted rows 205 / 205. Measured pink / blue front shaft widths are 32.0 / 32.0 px against the painted 32.0 / 31.5 px. [Fitted lines](out/pens_h.json) · [Shaft widths](renders/h/penwidth.json)

| Placed pose | Pink | Blue |
|---|---:|---:|
| Shaft through closed core | 116.9 mm | 113.0 mm |
| Tip beyond last hair hit | 27.9 mm | 32.3 mm |
| Rear shaft samples hidden | 7/7 | 7/7 |
| Rapier clearance to skull | +27.24 mm | +23.74 mm |
| Rapier signed distance to hair | −7.41 mm | −7.38 mm |

Both closest-approach points lie inside the watertight core. Both tips have a clear sightline from behind the knot. Rapier measured 2.65 mm of surface clearance between the shafts. Retention during animation remains untested. [Core containment](out/core_fit.json) · [Rear occlusion](out/fit_h.json) · [Tip rays](out/tips.json) · [Rapier](phys/out.json)

Against the **highest hair** in right profile, the blue cap rises from −.096 H in f to **−.060 H** in h, short of v5’s +.140 H. Measured above only the core and its wraps, that cap is +.002 H (f +.033 H). Highest-hair pink / blue heights are −.051 / −.002 H at left and −.005 / −.060 H at right. V5 has +.099 / +.099 H at left and +.125 / +.140 H at right. The paintings place pink image-left of blue in both profiles. The rigid pair agrees at left (pink/blue x746/876 versus 720/848) and reverses at right (342/217 versus 230/350). [Cap measurements](renders/h/measure.json)


## Blind comparisons

Two fresh readers saw 27 comparisons each with the painting centered and all candidate sides reversed between readers. Three byte-identical control pairs per reader were also verified in the assembled panel crops. All six controls were called identical. Both readers called the real front pair h/f **equally close**. [Key](out/judges/key.json) · [Control hashes](out/judges/control_sha256.json) · [Reader 1](out/judges/votes1.json) · [Reader 2](out/judges/votes2.json)

| Camera | h vs f | h vs b | h vs d |
|---|---|---|---|
| Front | tie / tie | h / b | d / d |
| High front | h / h | b / b | d / d |
| Three-quarter left | h / f | h / b | d / d |
| Three-quarter right | h / h | h / b | d / d |
| Profile left | f / f | b / b | h / h |
| Profile right | f / f | b / b | d / h |
| Back | h / h | h / h | h / h |
| Rear three-quarter left | h / h | h / h | h / h |
| Rear three-quarter right | h / f | h / h | h / h |
| **Seven painted views, h wins–losses–ties** | **7–5–2** | **5–9–0** | **5–9–0** |
| **All nine views, h wins–losses–ties** | **10–6–2** | **9–9–0** | **9–9–0** |

Both readers chose h over f in high front, right three-quarter, back and rear-left three-quarter. Left three-quarter and rear-right split. Both chose f and b over h in both profiles. Readers cited the more distinct rear oval and the visible V of the pencils. D won both ballots against h in high front and both painted three-quarters. V5 has no rear-quarter paintings. Those two comparisons used its back painting as the closest available reference. [Decoded ballots](out/judges/tally.json)

Three earlier builds were also blind-tested. Against f over the seven matched paintings, their wins–losses–ties were 4–10–0, 8–6–0 and 1–12–1. The deeper rear crest won all four profile votes in the first test but lost both frontal votes. The second build also lost both front votes. In the third, a reader identified interrupted cheek tendrils. Restoring the mixed-region triangles reduced the two cheek-region pixel differences against f from 4,216 / 3,300 to 18 / 15. No earlier ballot was pooled into the final result. [First test](round1/judges/tally.json) · [Second test](round2/judges/tally.json) · [Third test](round3/judges/tally.json) · [Cheek crops](out/front_lock_check.json)

A final pencil-only trial moved the pink cap farther back, with less than 2 px shift in its frontal projection. The longer visible shaft still lost all four profile votes to f, and the front pair split. That trial went 8–10 against f over all nine views. The build above retains the pair that scored 10–6–2. [Pencil trial ballots](out/exposure_judges/tally.json)

## Face, eyes and jacket

The delivered aj6 build changes **0 pixels outside the combined hair and pencil silhouettes** against f_aj6 in all 18 cameras. Front, left-quarter and right-quarter eye masks changed **0 of 7,075 / 7,107 / 7,353 pixels**, respectively. The bare build also passed. Above-collar changes inside the hair and pencil masks over the seven painting cameras, in table order, are 27,304 / 25,457 / 47,641 / 41,543 / 151,774 / 149,824 / 198,796 pixels. The audit includes the two rear angles and all nine canonical cameras. Each white pixel in the lossless change masks is an actual changed pixel in the jacketed release. [All counts](out/pixels_aj6.json) · [Change masks](out/diff_masks_aj6) · [Eye zones](out/eyes_h_aj6.json)

The canonical scorer gives **39/39 masked and 32/39 unmasked** on both h and h_aj6. The jacketed release missed the following seven thresholds.

| Camera | Unmasked failure | Limit |
|---|---|---|
| Front | LPIPS .099, skin ΔE 2.16 | .060, 2.0 |
| Three-quarter left | LPIPS .151, skin ΔE 3.95 | .060, 2.0 |
| Three-quarter right | Landmark RMS 1.588%, LPIPS .146, skin ΔE 5.13 | 1.5%, .060, 2.0 |

These are the same seven failure kinds as f. The masked run keeps the delivered jacket pixels. [Masked score](proof/h_aj6_masked/scores.json) · [Unmasked score](proof/h_aj6/scores.json)

Compared with the corresponding f release, only the bun and pencil mesh accessors changed. The aj60 + aj61 jacket step changed zero pixels above the collar in all 18 cameras, and zero hair or pencil pixels in the nine sheet cameras. Reapplying the two tags with j6’s `combine.sh` to the bare h produced the same mesh and image signatures as the delivered jacketed release. The separate aj70 badge placement remains for j7. [Mesh and texture check](out/mesh_check.json) · [Canonical jacket audit](out/jacket_h.json) · [Sheet-camera audit](out/jacket_sheet_h.json)

## Rebuild

Run `./prepare_h.sh`, `./rebuild_h.sh`, `./gates_h.sh` and `./release_checks.sh` in this folder. After the blind ballots are in place, `tally.py` decodes them and `verify_release.py` checks the publication and fit. The rebuild uses the checked-in fitted lines. Set `REFIT=1` to repeat the c2 search. The final search used the optional Embree ray backend. The independent fit and containment audits used the standard trimesh backend. From the repository root, the bare build accepts `work/jade_r15/tmp/astra_j6/combine.sh work/jade_bun/3d_astra_h/build/oj_core_j1c_bun3d_h.glb work/jade_bun/3d_astra_h/tmp/reapplied.glb aj60 aj61`. [Release hashes](out/release.sha256) · [Published view hashes](out/published.json)
