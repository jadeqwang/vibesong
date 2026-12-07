# COLLAB clothes: Charlie (tags xcc*, this folder) — STATUS

Brief: docs/briefs/clothes_collab_2026-12-07.md. Phase 1 (stop at Jade's approval gate): body cameras, callout sheet, library survey.
No garment modelling until the callout sheet is approved. GPU only via tools/collab/gpu_yield.sh.

## Log
- 2026-12-07 start: read brief, handoff, skills, concept art, shirt proxy recipe (tmp/p12s/RECIPE.txt).
- seg.py: class segmentation of body_turn.png -> seg_body_turn.{npz,json,png} (0 bg 1 skin 2 shirt 3 jeans 4 boots 5 cap 6 hair). Done.
- glbpose.py: CPU glb loader + skinning (viewer.gd pose convention). Done.
- camsolve.py: per-panel ortho camera + arm/leg spread solve by silhouettes (CPU). Running: `camsolve.py seg_body_turn xcc_cam1` -> xcc_cam1.{json,log}, _shots.json, _overlay.png.
- Drawing floor (vertical landmarks across the 4 ortho panels, px of ~880 px figure height): cap top 64-71 (7), sole 945-953 (8),
  shirt hem 497-499 (2), collar 226-227 (1), jeans hem 883-895 (12, foot perspective). => ~1% of height.
- Callout: crops of the drawing in callout/ (refs for Codex). Job file callout/job_xcc_callout.md (next).

## RESUME (if interrupted)
1. If xcc_cam1.json missing: rerun `cd work/charlie_r1/tmp/collab_clothes && ../../.venv/bin/python camsolve.py seg_body_turn xcc_cam1` (CPU, ~20 min).
2. Callout: if callout/xcc_callout_v1.png missing, run the Codex job (tmux session xcc-codex, see callout/job_xcc_callout.md).
3. Library survey -> library_draft.md. 4. Final report to coordinator.
- Callout DONE (Codex gpt-image, $0): callout/xcc_callout_v1.png (+ v1b near-identical take). Note: Codex image tool takes max 5 refs.
  Known flaws: label typo "SOLE TREAID"; boot shaft drawn as a 6-inch boot with padded collar (drawing hides shaft under jeans).
- Library survey DONE (sonnet subagent, nothing downloaded): library_draft.md.
- Cam solve: panel 0 front yaw .2 pitch -10 (pitch weakly constrained), 538 px/m, uncovered IoU .756; panel 1 3/4 yaw ~31.5 at 518 px/m.
- xcc_cam1 INVALID (fillPoly even-odd holes); fixed raster (splat), rerunning as xcc_cam2 (yaw inits 0,32,92,180).

## Proxy-replacement proposal (not done; for the coordinator)
Facts: the shirt/jeans are Body surfaces (materials Charlie_Charcoal_Proxy 2365 v, Charlie_Denim_Proxy 3191 v; feet are Denim too),
plus the crew-collar ZONE painted in JadeSkinPaint_Neck (charcoal rows; z2p moved 79 zone faces to the shirt material).
The Body is no longer pure MakeHuman topology (38.6k split / 28.6k unique verts; head/jaw/ear locally subdivided), so .mhclo bindings
cannot be applied to it directly.
1. Garments = separate skinned meshes (own glb/node, same skeleton), weights transferred from Body (Blender Data Transfer, nearest face
   interpolated), attached at the end of the chain by the viewer/build script; Body untouched.
2. Fit route: fit the MakeHuman .mhclo garment on a clean MH basemesh in MPFB2, then move it onto Charlie's Body with Surface Deform /
   shrinkwrap-with-offset against the solved silhouettes (xcc_cam*_shots.json). Keep >= 2.5 mm skin clearance for every pose (Jade
   turtleneck lesson).
3. Hiding the proxy WITHOUT editing the Body: at load time give the Body's two proxy surfaces a material override (Godot
   surface_override_material on the Body MeshInstance, set by the garment attach step / look json key, NOT the shared viewer) that
   discards fragments inside an "inner mask" (a 2nd-UV or vertex-position mask = proxy region shrunk ~1 cm from every garment
   opening). Near the openings (sleeve hems, collar, waist, jeans hem) the proxy stays visible under the garment so no hole can show;
   the garment rim sits outside it. Alternative with zero Body-side change: keep proxies as-is and rely on the clearance + a small
   depth offset; risk = poke-through at shoulders/elbows/knees in the ROM test.
4. FLAG: the collar. The real tee's neckband sits exactly over the painted collar zone, which is inside the head metric
   (rows >= 690). Either (a) the neckband covers the zone exactly (zone stays as an under-layer; check head cells unchanged), or
   (b) the head lead re-paints the zone as skin/hidden. Needs the coordinator / head lead's call before any collar work.

## Camera solve xcc_cam2 (valid; CPU silhouettes; files xcc_cam2.json, xcc_cam2_shots.json (render.sh shots at each panel crop), xcc_cam2_overlay.png)
| panel | yaw | pitch | roll | px/m | arm down L/R | leg out L/R | uncovered IoU | model-outside-drawing px | drawn-uncovered-missed px |
|---|---|---|---|---|---|---|---|---|---|
| front | -0.0 | -9.2 | 0.3 | 539 | 67.4/67.3 | 6.6/6.2 | .77 | 998 | 1273 |
| 3/4 | 30.0 | 0.8 | -0.4 | 525 | 66.0/69.6 | 5.2/8.6 | .75 | 1105 | 1248 |
| profile | 96.1 | 0.2 | 0.2 | 518 | 84.6/49.7 | 9.7/-9.2 | .70 | 1581 | 353 |
| back | 182.4 | 4.8 | 0.4 | 534 | 68.0/67.6 | 7.1/6.2 | .74 | 1124 | 1079 |
(half-res pixel counts; nU = 6.7-8.6k uncovered px per panel)
Reading: front/back overlay well (arms, hands, legs inside the jeans, boots around the feet). The 3/4 near arm and the profile are weak:
in profile the model's chest sits ~2 cm in front of the drawn shirt and its cap/curls extend behind the drawn head -> the drawn body
is thinner front-to-back than the model (drawing is slimmer in depth than in width), and the profile arms swung (84/50) to compensate.
Front pitch -9 is weakly constrained by silhouettes (ortho); treat pitch as ~0 +- 10.
Floor: drawing's vertical landmarks agree to ~1 % of figure height across panels; solved scale spreads 518-539 px/m (4 %) although
ortho views must share one scale -> width/depth inconsistency between the drawn views is ~3-4 %, the practical silhouette floor.
Next: joint solve with ONE shared scale + mediapipe landmarks to pin the 3/4 near arm; GPU check of the CPU skinning convention
(val_cam2/ via gpu_yield, isolated godot copy in ./godot).
- GPU check DONE (gpu_yield + isolated ./godot copy, 4 shots): val_cam2/xcc_body_p*.png, side-by-side val_cam2_sbs.jpg (drawing | render | blend).
  Godot render pixels inside the drawn silhouette: front .968, 3/4 .962, profile .917, back .966 -> CPU skinning/camera convention matches
  Godot; the profile is the weak view (model torso deeper than the drawn one, figure sits ~2-3 cm forward of the drawing).
  Side note for the head team: in the default look the Denim proxy renders dark charcoal-grey, not blue.

## Open questions for Jade (art ambiguities)
1. Boot height: the drawing hides the shaft under the jeans; the callout drew 6-inch work boots with a padded collar. OK, or lower (chukka)?
2. Waist: the tee covers the waistband in every view. Belt or no belt (callout: belt loops, one button, no belt)?
3. Tee fabric: keep the visible heather speckle/pilling texture of the drawing, or a cleaner flat charcoal?
4. Jeans length: one soft break resting on the boot (callout), or more stacking?
5. Boot wear: keep the scuffed, lighter toes from the drawing?
6. Charlie in profile is drawn thinner front-to-back than the 3D body; fit the garments to the front/back widths and accept a fuller profile, or slim the profile?

## RESUME
Phase 1 complete; waiting at the approval gate (callout/xcc_callout_v1.png). After approval: joint camera solve with one shared scale +
landmarks; MPFB2 garment bases (library_draft.md); fit; weights from Body; ROM incl. body_guitar pose; guitar (CC-BY Sketchfab) at real size.
