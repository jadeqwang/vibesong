# Max’s eye turn from three-quarter to profile

**Merge candidate — aw1glint, built on r9c2.** At handoff, r9c2 and build/max_r1.glb have SHA-256 86bfccf076fc2b998e5fbc12897bbb2e8c5b750b1498af885cb221c49d6a11f5. The candidate GLB has SHA-256 73cd8e88a5f2732ea8ea5232937f120c78c7493543ef4d264f15e684add5f2be. The candidate needs its named look and Godot patch. The delivered Max GLB, page, hair, ear and shared Godot project have been left in place.

## What caused the jump

The negative side lost its iris at −80° and the positive side at +78°. On either side of that blank frame the catchlight in the near eye changed position by 59–78 pixels over two degrees in the 384-pixel-wide diagnostic camera. The original cards faded between different screen positions. The deepest interior samples of the green socket ID were (216, 196) at -80° on Body triangle 1722, and (172, 197) at 78° on Body triangle 15073, both at socket UV (0.09, 0.95). [Ray picks](metric/out/aw1glint/aw1_source_picks.json). The reference profile puts the iris farther back along the temple. Increasing the overlap between these unregistered drawings gives two irises.

With drawing cards hidden, the old globe also left a direct view into the Body socket. A coloured-material check with the drawings on exposed a second issue at positive pitch, where globe and socket could show above the *far* lid. At −80° and −15° pitch, one surviving pixel in an intermediate repair projected to Eyes triangle 1031, UV (0.23618, 0.37242), above the scleral sleeve and the Body inner socket. The final backing has a 13 mm return behind the lid rim to cover that grazing ray.

## Change and merge

Run from work/max_r1. The helper makes a fresh isolated renderer, captures the source build’s own blink poses, rebuilds the eye tail, and audits the output.

```bash
aw1/merge.sh r9c2 aw1fresh
```

For the already built candidate use the [GLB](build/aw1glint.glb), [matching look](build/aw1glint_look.json) and [Godot patch](aw1/aw1_eye.patch). The coordinator can apply the two-file patch with `patch -p1 < aw1/aw1_eye.patch` from work/max_r1 in a merge checkout. On a newer source, run the helper against that tag and use its resulting GLB and look. The [merge helper](aw1/merge.sh) expects the same named eye cards, lid boundary and source camera convention. Existing r8 blink-driver and r9 changes are preserved. Full node, material, morph, UV-image and look-key inventory is in the [merge manifest](metric/out/aw1glint/aw1_merge.json).

| Addition per side | Geometry, deformation and draw order |
|---|---|
| aw1Bridgel / aw1Bridger | Limbus, pupil and lash contours share a registered chart at both ends. The head-skinned surface moves between the two drawings. Delta X/Z are in TEXCOORD_1 and delta Y in NORMAL.y. Its closure target has zero displacement. The shader interpolates the source rig’s 0/25/50/75/100% blink artwork. Priority 12. |
| aw1BridgeBrowl / aw1BridgeBrowr | Same angular morph for the adjoining brow, with its own chart. Its side’s closure target has zero displacement. Priority 12. |
| aw1Sleevel / aw1Sleever | Seven rings join the exact 32-point anatomical boundary to the globe shoulder. The ring order follows mesh edges through the folded canthus. The outer ring follows the Body lid’s closure delta and the inner ring retracts. Priority −12. |
| aw1LidBackingl / aw1LidBackingr | Lid-coloured surface behind the displaced drawing, with a return into the old aperture. It uses sampled adjacent skin and retracts on the corresponding closure target. Priority −11. |
| aw1BlinkGuardl / aw1BlinkGuardr | Feathered patch over the old lash location while the moved drawing closes. It follows the closure uniform and has a stationary closure morph. Priority 11. |

Every added mesh is Head-weighted and has a material named **JadeLashPaintA** followed by its mesh name. Left and right use u_eye-left-closure and u_eye-right-closure respectively. The original meshes, morphs, skin, accessors and material definitions compare exactly to r9c2. Four existing image descriptors gain a second atlas half for the cleaned backing, namely r6q34_l1, r6q34_r0, r7pbrowprofile_l and r7pbrowprofile_r. Their original texels are in the first half.

**Godot changes.** The patch modifies only shaders/paint_lash.gdshader and viewer.gd. The registered eye position follows smoothstep from 46° to 85°; it approaches the camera by 1.5 mm at the ends and up to 13.5 mm in the middle to clear the temple. The viewer sets the render priorities above and sends the corresponding closure weight to each new iris and blink guard. Its hide_lash diagnostic keeps the anatomical sleeves visible. The eye shader, globe vertices, gaze rig, global handover width and hair shader all retain their source values.

**Look changes.** The per-material `aw_role` values are 1 for the two near quarter cards, 2 for the new brows, 3 for r6profile_l1/r0 (native path), 4 for the sleeves, 5 for the profile brow backings, 6 for the profile brow stubs, 7 for the lid backings, 8 for the iris bridges and 9 for the blink guards. The bridge materials also carry aw_glint_q and aw_glint_p, each measured from the drawn catchlight in its own registered pupil. The shader brings both highlights to the same interpolated chart coordinate before blending. This last change addresses a smaller catchlight twitch at +69° that persisted after fixing the original +78° switch.

## Verification

The r7m8 version, aw1v8, preserved 39/39. On the delivered r9c2 base, aw1w1 also retained 39/39 and matched the drawn front, both three-quarter and both profile images pixel for pixel. The final candidate uses byte-identical geometry and refines highlight sampling within the iris.

- **Ordinary render.** The six baseline sheets in metric/out/aw1r9base/aw1_orbit and the six candidate sheets in metric/out/aw1glint/aw1_orbit each cover every integer yaw from 40° through 90°, both directions, at −15°, 0° and +15° pitch. Each folder also contains the original-resolution eye strip for every angle.
- **Raw socket.** With artwork and backings removed, the Godot material-ID pass measured **304,551 → 0** exposed socket-lining pixels over 306 views, including both eyes. See metric/out/aw1r9base/aw1_gap_dense and metric/out/aw1w1/aw1_gap_dense. The production hide_lash switch, using the production sleeve shader, also gave **0** in 42 card-off views between 45° and 75°. Colour and ID pairs are in metric/out/aw1w1/aw1_under/sheet.jpg. A separate CPU rasterizer counted one isolated sample at −54°/−15°. The Godot raster returned zero at that pixel.
- **With drawings visible.** The r9c2 baseline exposed 2,300 globe and 5,974 socket-lining pixels across the 306 views. The final material-ID sweep samples both sides and every integer yaw and pitch in the requested range. It counts highly saturated diagnostic pixels at 384×384, after normal card composition and depth testing.
- **Poses.** metric/out/aw1r9base/aw1_poses/sheet.jpg and metric/out/aw1glint/aw1_poses/sheet.jpg include open, half-blink, full blink, smile and sing at five yaw/pitch combinations per side. The full closed line retains some of the base model’s faceting, strongest toward profile. The static scored expressions use the delivered rig’s cameras and weights.

## Final scores and motion

**aw1glint retained 39/39 primary and every individual neutral, secondary and expression cell result.** The five drawn-angle anchor images are pixel-identical to r9c2. The largest image difference in any of the other scored outputs is one 8-bit channel value.

| View | r9c2 LPIPS | Candidate LPIPS | Cells before → after |
|---|---:|---:|---:|
| front | 0.04222 | 0.04222 | 13/13 → 13/13 |
| q34_l | 0.05294 | 0.05294 | 13/13 → 13/13 |
| q34_r | 0.05837 | 0.05837 | 13/13 → 13/13 |
| profile_l | 0.08327 | 0.08327 | 8/11 → 8/11 |
| profile_r | 0.08443 | 0.08443 | 8/11 → 8/11 |
| q34_high | 0.05397 | 0.05397 | 10/13 → 10/13 |
| q34_low | 0.06717 | 0.06717 | 10/13 → 10/13 |
| high_front | 0.06982 | 0.06982 | 5/13 → 5/13 |
| front_blink | 0.05961 | 0.05961 | 10/11 → 10/11 |
| front_smile | 0.06062 | 0.06062 | 11/13 → 11/13 |
| front_sing | 0.07215 | 0.07215 | 9/13 → 9/13 |
| front_blink (expression) | 0.05102 | 0.05102 | 10/11 → 10/11 |
| q34_smile | 0.06324 | 0.06324 | 8/13 → 8/13 |
| q34_sing | 0.08288 | 0.08288 | 5/13 → 5/13 |

Across the six sign/pitch runs the catchlight remained detectable in every frame. At the former blank frame, its displacement across two degrees fell from 59.0–78.2 px to 2.0–3.6 px. The maximum one-degree step was 3.0 px through the switch and 3.17 px across the complete 40–90° orbit. See [the paired turn in motion](metric/out/aw1glint/aw1_turn.webp), [the enlarged switch](metric/out/aw1glint/aw1_switch.jpg), [all six one-degree sheets](metric/out/aw1glint/aw1_all_sheets.jpg), and [per-side motion measurements](metric/out/aw1glint/aw1_motion.json).

Six shuffled, order-balanced pairs for a blind coordinator review are in [the eye judge pack](metric/out/aw1glint/region/judge_eye_aw1). No independent judges were run. A soft skin-tone transition remains between the old socket and the nose, and a full oblique blink can retain a second faint lid edge. Both are visible in the pose sheet.

## Notes for the next character

- Register the highlight as well as the pupil and limbus. An eye can track smoothly while two small white highlights exchange brightness inside it. Tracking the highlight at one-degree intervals exposed Max’s secondary +69° twitch.
- Walk the actual lid boundary edges through the canthus when stitching sclera to a stylised globe. Polar-angle sorting connected the folded rim in the wrong order and left small triangular gaps.
- Check both eyes with the cards on, then check the socket with the cards off. The first pass found the far-lid sliver above the drawing; the second located the anatomical hole. The native blink samples let the moving drawing retain the lead’s closure design.

**Final production-material result — 3,162/3,162 views clean.** Across both sides, every degree of yaw 40–90° and every degree of pitch −15° to +15°, the material test recorded zero exposed globe, zero inner socket and zero sleeve pixels above its colour-ID threshold. [Per-frame counts](metric/out/aw1glint/aw1_all_pitches/counts.json) · [ID contact sheet](metric/out/aw1glint/aw1_all_pitches/sheet.jpg). The normal render uses subpixel filtering, so this result is bounded by the stated test resolution and threshold.

## Anchored eye zooms

The team’s region.py framing and LPIPS-Alex metric give the following local scores. Before and after used the same renderer and gaze.

| Region | View | r9c2 | aw1glint |
|---|---|---:|---:|
| eye | front | 0.04359 | 0.04359 |
| eye | q34_l | 0.08272 | 0.08272 |
| eye | q34_r | 0.04108 | 0.04108 |
| eye2 | front | 0.04150 | 0.04150 |
| eye2 | q34_l | 0.03624 | 0.03624 |
| eye2 | q34_r | 0.10242 | 0.10242 |
| peye | profile_l | 0.32727 | 0.32727 |
| peye | profile_r | 0.36860 | 0.36860 |
