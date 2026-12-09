# 3D bun f · Astra

**Jade should look at f first for the attached knot and back wrap. Keep b beside it for the smoother profile sweep and d for the front crest.**

[Turnaround sheet](../../../assets/concepts/jade_turn_r2_bun/3d_f/sheet.jpg) · [GLB with aj60 and aj61](build/oj_core_j1c_bun3d_f_aj6.glb) · [Work log](LOG.md)

## Crown attachment

The round core and six twisted back wraps come from e. I moved the center 12 mm forward and 26 mm down, widened the body by 5%, and pulled the nape and side hair toward the seat. Fifteen tapered locks follow the actual scalp surface and tuck into the knot. The upper Hunyuan fold from d crosses the gathered crown to recover frontal volume. The same mesh serves all nine cameras. The final GLB is an accessory splice directly on e’s aj6 release. [Sculpt](sculpt.py) · [GLB splice](build_f.py)

I measured the intersection independently of the painted outline. At 2 mm spacing across the lower half of the core, 88 of 1,436 sampled columns in e passed through at least 1 mm of both scalp hair and core. In f that increased from 6.1% to 85.1% (1,283 of 1,508). Among overlapping columns, median shared depth rose from 3.3 to 5.4 mm. This samples the physical hair envelopes. The reader ballots below assess the visible seam. [Intersection measurements](out/seat.json)

## Turnaround measurements

Each cell reads **v5 / b / d / e / f**. H is the painted chin-to-dome span in the corresponding camera. The established relay measure uses the largest connected hair silhouette outside the dilated skull. In back, most of the knot projects inside the skull outline. [Full-resolution results](renders/f/measure.json)

| Camera | Protrusion area, H² | Centroid above chin, H |
|---|---|---|
| Front | .0479 / .0489 / .0481 / .0296 / **.0463** | 1.063 / 1.035 / 1.056 / 1.040 / **1.043** |
| High front | .1611 / .0457 / .0435 / .0386 / **.0331** | .905 / .910 / .926 / .920 / **.906** |
| Three-quarter left | .1337 / .0533 / .0617 / .0507 / **.0490** | .787 / 1.010 / .996 / .976 / **1.014** |
| Three-quarter right | .1353 / .0617 / .0502 / .0523 / **.0489** | .754 / 1.044 / 1.073 / 1.017 / **1.051** |
| Profile left | .0944 / .0972 / .1017 / .1281 / **.0927** | .723 / .913 / .837 / .810 / **.738** |
| Profile right | .0896 / .0906 / .0888 / .1159 / **.0865** | .691 / .871 / .797 / .769 / **.694** |
| Back | .0053 / .0559 / .0553 / .0386 / **.0492** | .987 / 1.023 / 1.042 / 1.030 / **1.025** |

The profile centroids are within .015 H left and .003 H right of the paintings. The front clears the .040 H² goal. In high front and both front three-quarters, f loses projected area from e and remains well short of the drawing.

## Pencil fit

Both straight library pencils retain c’s 1.4× width. The search retained c2’s geometric constraints and added a cost for cap height above the projected ball. Both closest-approach points lie in the watertight core. The raw fitter reports false for blue’s all-surface parity flag, which counts intersecting open strand layers. The independent closed-core containment and rear-facing occlusion tests both pass for blue. Both tips emerge below their respective exits in the back camera, with a clear sightline past the hair. [Fit](out/fit_f.json) · [Closed core](out/core_fit.json) · [Back tip rays](out/tips.json)

| At the release pose | Pink | Blue |
|---|---:|---:|
| Shaft path inside closed core, mm | 115.3 | 115.6 |
| Exposed tip past last hair hit, mm | 22.4 | 15.5 |
| Rear shaft samples hidden by knot | 7/7 | 7/7 |
| Rapier surface clearance to skull, mm | +19.33 | +17.93 |
| Rapier surface distance to hair, mm | −7.77 | −7.69 |

Pencil-to-pencil surface clearance is **3.67 mm**. Front shaft widths are 32.0 / 31.4 px against 32.0 / 31.5 px painted. In right three-quarter the sampled blue shaft segment is fully covered. Rapier tested the placed pose. Retention during character animation remains untested. [Rapier](phys/out.json) · [Shaft widths](renders/f/penwidth.json)

Measured above the **round knot**, the pink / blue caps rise .072 / .101 H at left and .115 / .033 H at right. E measured .002 / .009 and .048 / −.049. The right blue cap falls short. The recovered crown crest sits above the ball. Against the **highest hair anywhere in the frame**, f measures −.063 / −.034 H at left and −.015 / −.096 at right, versus the paintings’ +.099 / +.099 and +.125 / +.140. [Knot measurements](out/seat.json) · [Whole-hair measurements](renders/f/measure.json)

The paintings place pink to image-left of blue in both opposing profiles. F matches the left drawing (pink x719, blue x875, painted 720 / 848). At right, f reverses the painted order (pink x370, blue x219, painted 230 / 350). One rigid pencil pair serves both views.

## Blind comparisons

Two fresh readers judged 27 comparisons each. Both saw the same drawings in the middle with candidate sides exchanged. All three control pairs used byte-identical left and right PNGs, and their corresponding panel crops were pixel-identical. Each reader called all three SAME (**6/6**). The seven matched paintings and the two rear views are totaled separately. V5 has no rear three-quarter paintings, so those two rows used its back painting as a labeled reference. [Blinding key](out/judges/key.json) · [Control hashes](out/judges/control_sha256.json) · [Reader 1](out/judges/votes1.json) · [Reader 2](out/judges/votes2.json)

| Camera | f vs b | f vs d | f vs e |
|---|---|---|---|
| Front | f / f | d / d | f / f |
| High front | b / b | d / d | f / f |
| Three-quarter left | f / b | d / d | e / e |
| Three-quarter right | b / b | d / d | e / e |
| Profile left | b / b | f / f | f / f |
| Profile right | b / b | f / f | f / f |
| Back | f / f | f / f | f / f |
| **Seven matched drawings, wins–losses for f** | **5–9** | **6–8** | **10–4** |
| Rear three-quarter left | f / f | f / f | f / f |
| Rear three-quarter right | f / f | f / f | f / f |
| **All nine views, wins–losses for f** | **9–9** | **10–8** | **14–4** |

Readers saw the lower edge nestle into the gathered back hair, with the spiral covering the pencil crossing and both tips visible. They preferred f’s seated oval over e in both profiles. Both still preferred b there because the scalp sweeps into the bun without f’s intervening ridge. Both preferred d’s front crest, and both chose e over f in the painted front three-quarters. [Decoded votes](out/judges/tally.json)

## Face and jacket audits

The material-tag comparison of the delivered aj6 GLB to its aj6 starting build found **0 changed pixels outside hair and pencils** in all 18 cameras. Exact above-collar changes within those silhouettes in the seven painting cameras, in table order, were 57,111 / 53,049 / 79,326 / 76,622 / 178,286 / 176,721 / 213,374 pixels. Counts for all nine canonical cameras and both additional rear cameras are in the audit. The primary iris/sclera zones had **0 changed pixels** across 7,075 front, 7,107 left three-quarter and 7,353 right three-quarter sampled pixels. [Release-to-release pixels](out/pixels_aj6.json) · [Comparison with hair-down pin](out/pixels_f.json) · [Eye audit](out/eyes_f.json)

The separate aj60 + aj61 jacket comparison found **0 above-collar pixels** changed in each of nine canonical and nine sheet cameras. All nine sheet cameras also had zero changed hair or pencil pixels from that step. Only the jacket positions, normals and texture differed between the two f GLBs. [Canonical jacket audit](out/jacket.json) · [Sheet-camera jacket audit](out/jacket_sheet.json) · [Mesh and texture signatures](out/mesh_check.json)

The canonical scorer returns **39/39 hair/pencil-masked and 32/39 unmasked** for both builds. The release masked run retains the actual jacket pixels. [Masked release score](proof/f_aj6_masked/scores.json)

Both unmasked runs miss the full 39/39 gate. The failed fields repeat e’s seven failures. On the delivered jacket build they are:

| Primary camera | Unmasked failure | Limit |
|---|---|---|
| Front | LPIPS .099, skin ΔE 2.16 | .060, 2.0 |
| Three-quarter left | LPIPS .151, skin ΔE 3.95 | .060, 2.0 |
| Three-quarter right | Landmark RMS 1.677%, LPIPS .146, skin ΔE 5.13 | 1.5%, .060, 2.0 |

The bun-only right three-quarter landmark RMS is 1.669%. The detailed scores include the secondary cameras. [Unmasked release score](proof/f_aj6/scores.json)

## Rebuild and files

From this work folder, run `./prepare_f.sh` to restore the local relay inputs, then `./rebuild_f.sh` for both GLBs using the frozen fitted lines. Set `REFIT=1` for a new constrained search. `./gates_f.sh` renders the views, writes the blind packs and sheet, and runs the canonical scores. `./release_checks.sh` repeats the silhouette, width, geometry, Rapier and jacketed pixel checks. Godot and the torch scorer use the shared GPU yield wrapper.

| Release | SHA-256 |
|---|---|
| Bun f | `cda38e2861f98f08889596a3f8231514addaefa624be6c3beef17f26cad83ffe` |
| Bun f with aj60 and aj61 | `934ebeede2025471c1f28d04b56195e6995ae3d804b3fde01c2556ee135452ee` |
