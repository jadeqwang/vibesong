# Astra · 3D bun b

**Use `build/oj_core_j1c_bun3d_b.glb` for bun c.** The final Godot look is `out/look_b.json`. The local comparison sheet and all nine PNGs are in `assets/concepts/jade_turn_r2_bun/3d_b/`. Two blind readers preferred b in all seven painted views. The front mound and both profile areas are within .003 H² of v5. The main visible gap is the side placement in the three-quarter drawings.

## Geometry and fit

The starting point was Opus's final e mesh in `../3d/out/hair_fit_e.npz`. A continuous posterior warp carried the coil up and forward, widened the lower side layers, and tucked down the outer rear hair. The mean of the same labeled coil vertices moved **32.3 mm up and 60.0 mm forward**. A localized lift in the forward whorl retains a mound above the crown. Every camera sees the same geometry. The original central hairline, strand UVs and rigid head binding carry over. Two closed, tapered temple tresses give the sides of the arch a continuous edge. They have their own procedural strand texels in the hair atlas. The fuller lower cheek locks follow the jaw. The only look adjustment softened the bun hair highlights.

The CC0 Poly Haven pink and blue pencils were uniformly scaled from 19.39 to 24.24 cm. Both remain rigid, with erasers up. The metal cuffs have shallow crimp rings within the library ferrule radius. The pink pencil sits farther up its line to keep the far cap readable in left profile. All edits are hair or pencil geometry and materials. The original GLB binary buffer prefix and all 19 inherited non-hair mesh declarations, including their morph targets, are identical in the pin, a and b. No generation calls or spend on this turn.

## Silhouette and locks

Values in each triple are **v5 / delivered bun a / bun b**. H is the fixed landmark span from chin to the original hair dome. `measure.py` reports the area of the largest connected hair region outside the dilated skull silhouette above the chin, including connected flyaways. Its area and centroid are image measurements. The last column is the projection of the actual 3D coil centroid.

| View | Outside area, H² | Outside centroid above chin, H | Lock coverage, H² | 3D coil center, H (a / b) |
|---|---:|---:|---:|---:|
| front | 0.0479 / 0.0035 / 0.0489 | 1.063 / 0.999 / 1.035 | 0.1706 / 0.1042 / 0.1516 | 0.762 / 0.891 |
| high_front | 0.1611 / 0.0170 / 0.0457 | 0.905 / 0.877 / 0.910 | 0.1574 / 0.0909 / 0.1354 | 0.745 / 0.822 |
| q34_l | 0.1337 / 0.0246 / 0.0533 | 0.787 / 0.896 / 1.010 | 0.1577 / 0.1115 / 0.1493 | 0.767 / 0.890 |
| q34_r | 0.1353 / 0.0265 / 0.0617 | 0.754 / 0.925 / 1.044 | 0.1684 / 0.1268 / 0.1640 | 0.782 / 0.912 |
| profile_l | 0.0944 / 0.1508 / 0.0972 | 0.723 / 0.744 / 0.913 | 0.1362 / 0.1332 / 0.1623 | 0.745 / 0.870 |
| profile_r | 0.0896 / 0.1371 / 0.0906 | 0.691 / 0.703 / 0.871 | 0.1223 / 0.1320 / 0.1436 | 0.705 / 0.829 |
| back | 0.0053 / 0.0088 / 0.0559 | 0.987 / 0.976 / 1.023 | no face-side band | 0.774 / 0.892 |

The left and right three-quarter area deficits are **.0804 and .0736 H²**. The corresponding image centroids are 214 px and 246 px closer to the image center than the painted protrusions. The paintings turn the bun outward while the solved face cameras are near ±21°. Matching the front area also raises the apparent bun in back and profile. The left-profile centroid is .913 H against .723 H painted, despite the close area match. From high front the mound is still too small.

Lock coverage above uses the same `v5/lockcov.py` luminance measurement on all three RGB image sets. The brief's .115 front value is reproducible on Opus's earlier `renders/b`. The final e render released as bun a measures .1042. The right profile lock remains too full. For auditing, the separate geometry-label lock coverage from `measure.py` is preserved in each render's `measure.json`.

## Pencil caps and angles

Coordinates are absolute full-frame pixels (origin upper left, 1024 × 1280). Each triple is v5 / a / b. Angles are signed degrees from projected vertical, measured from cap to tip. The v5 points come from the shared hand-read pencil-piece table.

| View | Pink cap (x,y) | Blue cap (x,y) | Pink angle, ° | Blue angle, ° |
|---|---|---|---:|---:|
| front | (305,205) / (317,228) / (266,143) | (720,205) / (716,230) / (671,174) | 42.9 / 40.8 / 44.0 | -43.4 / -41.9 / -44.0 |
| high_front | (295,210) / (364,318) / (322,264) | (725,215) / (695,323) / (660,265) | 38.9 / 41.0 / 44.7 | -39.8 / -43.3 / -43.2 |
| q34_l | (558,172) / (388,223) / (292,139) | (895,185) / (774,219) / (762,162) | 40.0 / 42.3 / 46.5 | -42.4 / -39.0 / -46.7 |
| q34_r | (65,200) / (283,201) / (282,112) | (443,218) / (662,211) / (591,151) | 37.9 / 35.3 / 37.2 | -40.4 / -41.3 / -37.0 |
| profile_l | (720,250) / (778,273) / (656,195) | (848,250) / (783,249) / (867,197) | 16.5 / 9.7 / 16.5 | -24.6 / 2.6 / -24.6 |
| profile_r | (230,225) / (310,222) / (433,131) | (350,215) / (313,258) / (225,201) | 23.9 / -6.7 / -12.5 | -13.3 / -3.0 / 28.3 |
| back | (765,228) / (709,217) / (760,139) | (280,225) / (311,218) / (355,158) | -47.1 / -41.1 / -44.5 | 46.0 / 41.9 / 43.3 |

| View | Pink cap above top of hair, H (v5 / a / b) | Blue cap above top of hair, H (v5 / a / b) |
|---|---:|---:|
| front | -0.034 / 0.081 / 0.096 | -0.034 / 0.077 / 0.047 |
| high_front | 0.019 / 0.077 / 0.075 | 0.011 / 0.069 / 0.073 |
| q34_l | 0.119 / 0.075 / 0.087 | 0.099 / 0.081 / 0.052 |
| q34_r | 0.103 / 0.091 / 0.105 | 0.074 / 0.074 / 0.044 |
| profile_l | 0.099 / 0.057 / 0.068 | 0.099 / 0.096 / 0.065 |
| profile_r | 0.125 / 0.089 / 0.119 | 0.140 / 0.034 / 0.014 |
| back | 0.076 / 0.096 / 0.093 | 0.081 / 0.094 / 0.063 |

The front caps stand **60 px pink and 29 px blue** above b's highest hair pixel. The painting's highest dark flyaway is above both hand-read cap centers, giving its negative front values. Relative to the painted cap coordinates, b's pink front cap is 39 px left and 62 px high, and blue is 49 px left and 31 px high. The improvement in silhouette and readability came with a loss in absolute cap placement in several views.

The left-profile X opening is **41.1° / 7.1° / 41.1°**. Right profile is **37.2° / 3.7° / 40.8°**, with the colors leaning in the opposite order to the drawing. Bun a's prose estimated ~11°. The recomputed openings use the difference of the two signed `measure.py` angles. These are projected axis angles. The far shaft is partly hidden by the near side of the coil.

## Physics

Rapier used convex hulls of the placed pencil meshes and the head and hair triangle meshes. Positive separation is measured before the first dynamics step. A positive-distance contact prediction in a manifold is separated geometry.

| At the exported pose, mm | Bun a | Bun b |
|---|---:|---:|
| Pink surface to head | +36.00 | +12.70 |
| Blue surface to head | +22.58 | +8.25 |
| Pink surface to blue surface | +0.70 | +13.12 |
| Pink / blue hair penetration | −4.10 / −4.34 | −5.98 / −5.96 |

Both pencils are embedded. The ray-parity test puts each pencil's point of closest approach to its partner inside the hair. Pink passes through 117.9 mm of occupied hair intervals and blue through 123.8 mm. Exposed tips after the last surface crossing measure 24.5 and 8.6 mm. The final Rapier step recorded 10,105 pink–hair and 10,793 blue–hair manifold points. The static test covers the fitted pose. Dynamic grip, friction, animation and other engines were untested.

## Face and head gates

The canonical hair-down pin scores **39/39**. Bun a scores **32/39 unmasked, 39/39 masked**. Bun b scores **30/39 unmasked, 39/39 masked**. The fixed unmasked scorer compares against the hair-down face. The masked pass restores pin pixels only where independent Godot emission tags identify visible hair or pencils in either image, including MSAA edges. Both masked nine-shot sets reconstruct the pin exactly.

| Primary view | Bun a unmasked failures | Bun b unmasked failures |
|---|---|---|
| Front | LPIPS .093 | LPIPS .103, skin ΔE 2.34 |
| Three-quarter left | Contour 1.350%, LPIPS .160, skin ΔE 3.83 | Contour 1.175%, LPIPS .169, skin ΔE 4.41 |
| Three-quarter right | Contour 1.095%, LPIPS .154, skin ΔE 4.48 | Landmark RMS 1.737%, contour 1.098%, LPIPS .172, skin ΔE 5.57 |

The limits are .06 LPIPS, 2.0 skin ΔE, 1.0% contour and 1.5% landmark RMS. The extra b failures are front skin color and right three-quarter landmark detection. The exact change mask restricts those input differences to the hairstyle and props.

**All primary iris and sclera fields are identical** in the pin, a and b. The front / left / right iris ΔE values are .309496 / .440208 / .223762, and sclera values are .246403 / 2.003893 / 2.050382. There are zero changed RGB pixels in the primary iris/sclera sampling regions versus a. In the auxiliary unmasked profiles, hair occlusion changes iris/sclera ΔE from 2.823/34.766 to 2.417/31.673 on the left and 1.391/4.152 to 1.350/3.494 on the right. The auxiliary high three-quarter iris changes from 4.054375 to 4.054491. The masked pass restores the pin's fields throughout.

| Drawing camera | Core px | Core covered by hair/accessories (a / b) | Uncovered core px changed (a / b) | All RGB changes above collar, b vs a | Changes outside hair/pencils in full frame |
|---|---:|---:|---:|---:|---:|
| front | 87,598 | 802 / 2,468 | 0 / 0 | 179,926 | 0 |
| high_front | 56,612 | 557 / 2,586 | 0 / 0 | 138,634 | 0 |
| q34_l | 85,836 | 4,451 / 6,640 | 0 / 0 | 211,473 | 0 |
| q34_r | 90,063 | 2,964 / 5,456 | 0 / 0 | 223,067 | 0 |
| profile_l | 23,027 | 9,138 / 6,659 | 0 / 0 | 320,432 | 0 |
| profile_r | 28,817 | 9,925 / 7,252 | 0 / 0 | 331,069 | 0 |
| back | 0 | 0 / 0 | 0 / 0 | 271,654 | 0 |

Every independently tagged camera gives **0 changed full-frame pixels outside the two accessory silhouettes**. This includes both rear three-quarters and all nine canonical cameras. `out/pixels.json` records exact counts. The lossless binary masks in `out/diff_masks/` identify every changed pixel. The collar cut is canonical row 700, or 956 in the padded v5 frame. The rear camera sequence matters. Opus's archived first rear shot has a different full-frame appearance, so the rear comparison uses bun a rendered in b's exact shot order.

A nearest-triangle hair-to-head audit flagged 77 of 54,130 unique used hair vertices on the negative side of a nearest head triangle, including 28 deeper than 2 mm. Nearly all of the deeper points are the interior of the right cheek lock, up to 4.73 mm. One apparent −29.79 mm outlier is in front of the face at (0.0834, 1.4799, 0.1050) m. Nearest-normal signs on the open head mesh are ambiguous there. The counts are documented for bun c. They are separate from the pencil collision results.

## Blind comparison

Two fresh readers saw only randomized rows, each with the v5 painting in the middle and the two renders at the same scale. Left/right order was reversed between readers on every real pair. The hidden control was an identical pair for each reader. Both readers chose b in **front, high front, left and right three-quarter, left and right profile, and back**. That is **14 b, 0 a, 0 comparative ties**. Both answered SAME on the control. One reader preferred a's bun height specifically in back and left profile while choosing b overall. Rear three-quarter views have no target painting and received no preference vote. Panels, key and row-level choices are in `out/judges/`.

## Notes for Opus (bun c)

- Start from the shipped GLB and `out/look_b.json`. For geometry work, `out/hair_final.npz` contains the final hair and `out/pens_final.json` contains both true placed lines. All positions are glTF bind-space meters. From this work directory, `./rebuild.sh` regenerates the GLB using the frozen placement. The rebuilt binary was compared byte for byte against the delivered file.
- Keep the solved cameras. The tested wider cage improved quarter area at the cost of excess front and profile area. The taller whorl nearly matched front height but pushed the profile top too high. Try broadening **only the lower lateral coil** at the crown junction while retaining the current front peak. Inspect both quarter centroids as well as area. The current back/profile bun still reads high.
- The pink shaft sits behind the near side of the coil in left profile. The blue cap is only .014 H above the hair top in right profile. Next compare a small posterior-lobe reshaping around the shaft sightlines at fixed pencil angles. Preserve actual hull clearance, occupied centerline intervals and the hidden crossing. The two painted profiles disagree on the color ordering of the X.
- The fuller locks improved front and three-quarter coverage. Front is still .0190 H² short and left profile is .0261 H² over. Try narrowing their depth while maintaining their frontal width, and lengthening the taper down the neck to reduce the hooked tips. Keep the central arch and evaluate the right cheek's interior clearance. A return to the pre-clamp source x positions produced hooked forehead slivers. A radial silhouette warp alone bunched the old clamped triangles. The closed sweeps solved the visible step more cleanly.
- Eye clearance needs a zoom check. A previous sweep grazed 522 and 299 eye-mask pixels on the two primary oblique views. Raising the swept ends cleared both. `eye_zone.py` caches the exact sample masks via the canonical pin. Run it through the GPU yield gate. Preserve the final zero-pixel eye check when changing the fringe.
- From this directory, use `./proof.sh TAG build/NAME.glb` for the canonical unmasked score, `render.sh` with `out/shots.json` and `out/look_b.json` for turnarounds, and `phys_check.py out/hair_final.npz` after placing the matching pencils. `pixel_proof.py` uses material tags and matched reference renders. The first unbatched CPU ray search briefly reached about 9.4 GiB RSS. The corrected fitter queries 12 rays per batch and was run with a 3 GB cgroup cap. Keep that cap for future re-solves.
