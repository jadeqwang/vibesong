CLOSED 2026-12-09 (xcc chain handed to the coordinator's c-rounds c9/c11). Best: body xcc_dnb (approved: docked neck + bake, 39/39); dressed xcc_dnbw (look_dnbm.json: drawn crew neckline via neckfit_d, napefix, hemfix, WorkBoot + jeansover). Known-off: arm skin is the pin's flat yellow paint; WorkBoot reads lighter than the drawn brown; jeans hem jagged at the back over the boots; faint tee back-hem band; neckline front ~0.7 cm high vs the drawing (side 0.5 low); small light stripe on the exposed nape (head texture); guitar prepped (guitar/prep.py: 1.040 m, brand painted out) but body_guitar pose, strap mesh, Rapier strap sim (guitar/simprep.py only), credits, judges/TT/ROM NOT done.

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

# PHASE 2 (approved by Jade via coordinator, 2026-12-07)
Decisions: callout v1 approved; 6-inch work boots; no belt; heather tee; one soft break; scuffed lighter toes; fit to front/back widths
(fuller profile accepted); library picks approved (CC-BY Yamaha with brand removed; simple strap + CC0 leather).
C8: tee neckband sits exactly over the painted neck-texture collar; NO head repaint; prove 39/39 + every head LPIPS row identical to the
pin + maxdiff render audit. Build on pin p29x1. Route: MPFB2 fit on clean MH base -> surface deform/shrinkwrap onto Charlie Body
(>= 2.5 mm) -> separate skinned meshes, weights from Body -> proxy hidden by load-time material override in the garment attach step
(viewer changes only as a patch) -> ROM incl. body_guitar pose -> guitar real size, hard-shots contact, strap physics (Rapier/Jolt).
Judge whole body + turntable first, then close-ups. Licences -> docs/credits_models.md. Milestone reports: garments fitted; guitar posed.
## Phase 2 log
- MH packs downloaded (public, no login) to ~/opt/dl/mhpacks_xcc (shirts01 CC0, pants02 CC-BY, shoes01 CC0). MPFB2 v2.0.18 already
  installed; its system clothes (male_casualsuit01-06, CC0) also available.
- KEY FINDING: Charlie Body (p14x02 blend, and p29x1 glb: 0 of 13380 verts moved) keeps MakeHuman hm08 vertex order for verts 0..13379,
  so .mhclo bindings apply directly (mhclo.py: own numpy fitter; helpers = MPFB default + IDW body displacement). No MPFB runtime needed.
  mpfb_base.npz = MPFB default human (bl/mpfb_probe.py); ch14.npz = p14x02 Body dump (bl/dump_groups.py).
- fitall.py TAG GLB -> garments_TAG.npz (Godot coords); garments.json lists candidates.
- dress.py: clearance push (>= 2.5 mm, layers body<boots<jeans<tee, only within 3 cm), weights = IDW of 6 nearest Body verts (top 4),
  per-corner UV split; glbappend.py appends garment nodes (skin 0) to the pinned glb without changing its existing JSON/bin.
- rend.sh GLB SHOTS OUT: gpu_yield + isolated godot copy, look = build/p29x1_look.json.
- xcc01 = p29x1 + boots_toigo + jeans_pd + tee_crude, flat colours (build/xcc01.glb, not in git). Rendering r_xcc01.
- Guitar: Sketchfab downloads need a logged-in account/API token -> ask coordinator (or Jade's Chrome session).
- Weights now via the mhclo binding (fitall.py Wdense: sum of binding weights x Body weights of the bound MH verts) -> inner-thigh
  verts follow the correct leg (xcc01's IDW made the jeans a skirt when legs spread).
- Variant compare (debug colours, classcmp.py = per-class IoU vs drawn tee/jeans/boots at the solved cams):
  A crude tee + punkduck jeans: tee .554 jeans .705 boots .404; B MPFB male_casualsuit04 (CC0, split into tee + jeans): .667/.764/.400 -> B.
- gfit.py: silhouette fit of each garment (symmetric RBF normal offsets + hem drop + sleeve extension), panel weights F1 Q.7 P.25 B1.
  gf_tee1 (hem 6.6 cm, sleeve 5.4 cm), gf_jeans1. Boots: toigo is a slim Chelsea boot; the drawn boots are chunky lace-up work boots
  -> need a real work-boot model (Sketchfab WorkBoot CC-BY needs a logged-in download; Poly Haven has none). Ask coordinator.
- xcc03 = suit04 tee/jeans fitted + toigo boots (render r_xcc03, debug r_xcc03d).
- projtex.py: projects the drawing onto each garment's UV through the solved cams (z-buffer of Body+garments, drawn class only,
  facing^2 weights, large-scale de-light, inpaint fill). tex/{tee,jeans,boots}_p2.png (not in git). Jeans picks up the drawn pockets,
  seams and topstitching; tee the heather and hem stitching. suit04's own texture is NOT used (logo, faded denim, branded patch).
- neckfit.py: tee neck opening snapped to the lower edge of the painted collar zone (JadeSkinPaint_Neck / Charcoal_Proxy shared
  verts, y 1.30-1.35), 1.5 mm out, 6 cm falloff (moves 25 mm mean: suit04's neckline was a low scoop).
- rom.py: CPU range-of-motion coverage test (8 poses incl. sit, stride, reach, approx guitar): Body proxy verts not hit by a ray along
  their normal into a garment within 6 cm = exposed. garments_c: tee 268-393 of 2365 exposed (sleeve underside / shoulder top /
  around the neck, to locate), legs 38-63 of 3191.
- audit.sh TAG GLB: C8 head audit (registers xcc TAG in build/, renders TAG + pin with the same isolated copy, run15 scores, auditcmp.py
  = row-by-row identity + pixel maxdiff in each view's crop -> metric/out/TAG/c8_audit.json).
- rend.sh: no outer timeout any more (the gate can wait long: another collab agent + the main session share the GPU).
- RESUME: current best = garments_c.npz + spec_c2.json -> build/xcc05.glb. Next: look at r_xcc05/r_xcc05d, fix exposures,
  run audit.sh xcc05, then milestone report (garments fitted) + ask for Sketchfab access (WorkBoot CC-BY, Yamaha F310 CC-BY).
- xcc06/xcc07: hidemask.py now hides the proxy only where covered in all ROM poses AND rest |x| < 0.15 (never inside sleeves:
  discard there showed see-through gaps), margin 22 texels; projtex --hp 3 (flat class median x fine detail) -> tex/*_p3.png, spec_c3.
  xcc07 close-ups still show sharp dark blotches: the tee texture is clean, so they are proxy poke-through. Cause: tee edges 30-55 mm,
  chord sag under the convex chest/shoulder exceeds the per-vertex 2.5 mm clearance.
- subdiv.py: midpoint subdivision + Taubin smoothing (boundaries smoothed along their own loop -> rounder neckline).
  garments_d = garments_c with tee x2 levels (7 mm edges), jeans x1 -> build/xcc08.glb (spec_c3). rom_d: tee exposed 228-352 (was 268-393).
- NOTE: the session scratchpad is shared with other agents: write views to ./view/, not the scratchpad.
- RESUME: current best candidate = garments_d + spec_c3 -> build/xcc08.glb (render r_xcc08, view/close8.jpg). Next: check blotches gone,
  then sleeve length vs proxy sleeve (dark band below the tee sleeve = proxy sleeve longer than tee), audit.sh, judges, milestone report.
- xcc09: sleeve extension (sleevext.py) removed the dark band under the sleeves but per-bin moves made a zigzag hem.
  xcc10: garments_f = garments_c -> subdiv tee:2:40 jeans:1:6 (garments_f0) -> sleevext v2 (straight hem perpendicular to the arm
  at proxy end + 1 cm, smooth per-angle remap) ; masks_f, look_xcc_f.json. Zigzag + most blotches gone; sleeves puffy (30-37 mm gap).
  romwhere.py: rest exposures = crotch inside jeans (66, invisible), painted collar zone above the neckband (67, by C8 design),
  armpit/torso 28, arm 3.
- taper.py: sleeve gap blended to 16 mm (garments_g -> build/xcc11.glb, masks_g, look_xcc_g.json). Render r_xcc11 + r_pinback
  (bare pin, close back: checks whether the dark dome on the upper back is the head/cap shadow of the pin look, not the tee).
- RESUME: current best candidate = garments_g + spec_c3 + look_xcc_g -> build/xcc11.glb. Next: view/close11.jpg, valcmp sbs,
  classcmp (debug colours), audit.sh xcc11 build/xcc11.glb p29x1 look_xcc_g.json, judges, milestone report.
- xcc11 (taper 16 mm): sleeves now fitted like the drawing. r_pinback: the bare pin shows the same dark dome on the upper back ->
  it is the pin look's lighting (head/cap shadow), not the tee.
- drape.py: Laplacian contraction + push (cloth spans concavities, no pec/rib clinging) with the low-frequency change restored
  (keeps the fitted widths). garments_h = drape(garments_g, tee 60 it, lam .5, 4 mm, lowpass 400). tex/tee_p4.png re-projected
  on garments_h (stretched sleeves), spec_c4.json -> build/xcc12.glb, masks_h, look_xcc_h.json.
- RESUME: candidate = xcc12 (garments_h + spec_c4 + look_xcc_h). Compare view/close12.jpg (xcc12 4 views + xcc11 front/q34).
- JUDGED (judge12/, judgesheet.py, drawing in the middle, both orders, fresh agents): xcc12 beats the pin in every view and the
  turntable, 10/10 votes at confidence 5. Shared flaws: (1) boots melted/no laces (interim toigo; need the real work boot),
  (2) tee reads glossy and lumpy, clings to chest, (3) ragged sleeve/hem edges and dark gaps at the right side seam /
  right thigh (yaw 315). Diagnosing (3) with build/xcc12dbg.glb (flat colours, single-sided, proxy hidden all) -> view/dbg12.jpg.
- C8 AUDIT xcc12 (audit_xcc12.log, metric/out/xcc12/c8_audit.json, view/c8diff.jpg): pixel maxdiff inside the metric crop = 0 in 10/13
  views; high_front (12061 px, rows 736-816), profile_r (71 px, rows 722-726), q34_high (347 px, rows 721-729) change ONLY tee pixels
  at the crop's bottom edge (the pin's crop already contains the proxy shirt there). No face/skin/hair/cap pixel changes.
  pinref (pin re-rendered by my copy) == official pin renders except 4 expr views (maxdiff <= 8, render noise).
  Score rows: 0/13 identical, but all deltas ~1e-5..1e-4 incl. views with 0 crop pixels changed -> testing scorer determinism by
  re-scoring the official pin renders as tag xcc_pinrescore.
- look_xcc_h2/look_xcc_i: matte per-material entries (XCC_Tee like Charcoal_Proxy: spec 0, env_spec .04, rough 1, fuzz .06; denim;
  boots) -> fixes the glossy read (film_soft default spec .05 / env .2).
- garments_i = drape(garments_g, 150 it, lowpass 1500) + tex/tee_p5 (hp 1.5), spec_c5 -> build/xcc13.glb, masks_i, look_xcc_i.json.
- RESUME: candidate xcc13. Pending: view/close13.jpg + view/tt13.jpg, rescore noise result, then milestone report.
- C8 resolved baseline: recorded pin scores differ from a re-score of the SAME official pin renders by ~1e-5 (tag xcc_pinrescore).
  xcc12 vs re-scored pin: LPIPS identical in 10/13 rows; profile_r +3.7e-5 (71 tee px at crop bottom); q34_smile/q34_sing 1e-6/3e-6
  (render noise of my godot copy: pinref vs official maxdiff <= 8 in 4 expr views). lm/lm_med shift <= .043 (whole-image mediapipe
  sees the tee; values .39-1.55 %, far from bars). c8_audit.json (vs re-score) + c8_audit_vs_recorded_pin.json.
- xcc13: matte look killed the gloss AND the back dome (it was env specular on film_soft defaults). Debug build (flat colours,
  single-sided) shows no dark strips -> they were texture: UV-island borders dark (black atlas bleed) -> texclamp.py (lum clamp +
  24 px edge padding) -> tex/*_p6.png, spec_c6.json -> build/xcc14.glb (garments_i, look_xcc_i).
- RESUME: candidate xcc14. Next: view/tt14.jpg; re-judge xcc14 vs xcc12 (turntable + panels); milestone report.
- JUDGED xcc14 vs xcc12 (judge14/): xcc14 wins every view + turntable in both orders (10/10, conf 3-4). Remaining tells: boots
  (interim model), bust-like chest in profile (drawing: straight boxy tee), ragged hem/sleeve edges, faint jeans back pockets.
  rom_i: tee exposed 148-277 (rest 148: crotch inside jeans + painted collar zone mostly), legs 33-51.
- hang.py (front only): tee front falls straight from the chest's most forward point (slope .10) -> garments_j, tex/tee_p7
  (re-projected + texclamp), spec_c7 -> build/xcc15.glb (look_xcc_i; masks_i still valid: tee only moved outward <= 16 mm).
- C8 audit of xcc14 running (audit_xcc14.log) -> compare with xcc_pinrescore.
- RESUME: candidates xcc14 (judged) / xcc15 (pending profile check view/prof15.jpg + judges). Then milestone report.
- JUDGED xcc15 vs xcc14 (judge15/): xcc14 wins in both orders (hang.py added a V crease on the chest; profile bulge = tie, it is
  the Body's own chest shape under the tee). xcc15 rejected. hang.py kept for reference (front only).
- RESUME: BEST = xcc14 (garments_i + spec_c6 + look_xcc_i). Waiting for audit_xcc14 -> milestone report "garments fitted".
- C8 AUDIT xcc14 (metric/out/xcc14/c8_audit.json, vs re-scored pin xcc_pinrescore): LPIPS identical in 10/13 rows incl. all
  primary views (front .0415, q34 .0586/.0497); profile_r +3.4e-5 (71 tee px at crop bottom); q34_smile/sing +1e-6/+3e-6 (render
  noise of the isolated copy). profile_l fully identical. Crop pixels: 0 in 10 views; high_front 11167 / q34_high 276 / profile_r 71,
  all tee pixels at the crop's bottom edge. No face/skin/hair/cap pixel changes. lm shifts <= .02 in primary views (lm .38/.59/.81 %).
- MILESTONE "garments fitted" reported: BEST xcc14, recipe_xcc14.sh.
- RESUME: next phase = guitar (needs Sketchfab answer) + real work boots; ROM incl. body_guitar pose; strap physics (Rapier/Jolt).
- COORDINATOR DECISIONS (after the garments-fitted milestone):
  1. C8 ACCEPTED: the only changed pixels inside the crops are tee pixels at the bottom edge; no head pixel moves.
  2. Proxy-hide viewer patch stays a patch (patch/viewer_xcc_hide.patch + mkshader twins); coordinator delivers it with the build.
  3. Sketchfab: agents cannot log in; Jade asked to download WorkBoot + Yamaha F310. Meanwhile: login-free CC0/CC-BY fallbacks
     (brown work boots, acoustic guitar) -> fallback_assets.md. No paid downloads.
  4. Chest bulge root cause = Charlie's male body squeezed onto Jade's r12 skeleton (work/body_refs/REPORT.md). Jade asked about
     per-character skeletons (B1); if yes, Charlie's body below the neck is rebuilt and garments refitted (recipe_xcc14.sh from
     fitall). DO NOT polish chest/garments further.
- RESUME: PAUSED after the fallback search (fallback_assets.md). Wait for: Jade's Sketchfab downloads and the B1 skeleton decision.

## B1: Charlie's own skeleton and body (Jade approved B1, 2026-12-07; candidate only)
Method = Max's agent's xmc42-45 (copied tools into male/, renamed xcc_*). Reports go to "main" via SendMessage.
- male/xcc_male_rig.py (MPFB male + mixamo rig/weights, CPU Blender), rig_*.json slider sets -> male/xcc_rig_*.npz.
- male/xcc_rigbody.py IN.glb RIG.npz OUT.glb [z0 z1 ra0 ra1 dx dy dz(GODOT axes: dy up, dz forward) smooth lat grow untangle]:
  ring align at scale 1, harmonic seam band, CharlieBody separate skinned mesh, Body prims keep seam tris (face skin prim 0
  always clipped to its bbox; grow=1,6 lets proxy shirt/neck paint grow), untangle = welded Laplacian on folded tris -> 0 folds.
- male/xcc_posefix.py converts pose dicts to the new rest (A-pose). male/xcc_bodymeas.py = CPU silhouette measures vs body_turn
  (camlib.raster now a dense barycentric splat: no holes, no wings). male/xcc_folds.py = folded tris + bideltoid/neck/trap.
  male/xcc_ba_overlay.py = before/after overlay with numbers in the header (zoom=1 neck close-up).
- audit_body.sh TAG GLB PIN = head proof for a new-body build (posefixes the head shots; pin rendered with its own shots).
- Slider rounds: rig_a..rig_i. Best so far rig_h (gender 1, age .5, muscle .35, weight .25, height .185, shoulder-dist-decr 1,
  torso-horiz-decr .6, upperarm-horiz-decr .6, napetowaist +.24, waisttohip +.24, neck-height-decr .5, neck-horiz-decr .3,
  upperleg-height-incr .13, torso-depth-decr .15) attached dy=.004 dz=.019 z0=1.24 smooth=200 grow=1,6 -> build/xcc_b8.glb:
  shoulder top cm front L+0.1 R+0.8, q34 L-0.6 R+1.0, back L+0.2 R+0.6; profile depth front 0.0 back -0.2 (p29x1: -3.9/-3.1);
  chin->shoulder 6.8 vs 6.3; nape->shoulder 6.7 vs 6.2; bideltoid (silhouette) 1.55 hh vs drawn tee 1.53; folds at rest 0
  (p29x1 had 18); feet y 0.000. Neck 0.73 of cranium (target .55-.65 not met: drawn neck is ~10 cm = .65; MPFB neck-horiz-decr .6
  (b9) made it WORSE at the seam). Trapezius 25 deg. Joint bideltoid (xcc_folds, A-pose mesh extent) 1.73 hh.
- FIXES: glbpose.bone_mats composed chained poses wrong (q applied after the parent); now viewer.gd semantics
  (global = Qparent*q*rest). Earlier CPU checks with chained poses (ROM) used the old maths.
  male/xcc_posematch.py: after posefix, re-aims Arm/UpLeg so Hand/Foot land on the ray to the old solved positions (wider
  shoulders/hips otherwise splay the limbs). bodymeas: legs_out_pct = bare-leg px (y .70-.12) outside the drawn figure.
- Head proof xcc_b8: CELLS 39/39 (pin re-score 39/39); diff images metric/out/xcc_b8/dbg_*: changed pixels are neck/body only,
  face + hair + cap identical (first changed row under the jaw in every view).
- rig_j/k: slimmer hips/thighs/calves (legs_out 20% -> 3%). rig_l: upperleg-height 0, lowerleg-height-decr .15 -> feet y .022-.025
  (room for the boot sole; drawing sole at floor).
- CANDIDATE xcc_b13 = rig_l, dy=.007 dz=.019 z0=1.24 smooth=200 grow=1,6: shoulder tops front -0.2/+0.5, q34 -0.8/+0.7,
  back -0.2/+0.3 cm; profile depth front 0.0 back -0.2 (pin -3.9/-3.1 = the bust); chin->sh 6.6 vs 6.3; nape->sh 6.5 vs 6.2;
  bideltoid silhouette 1.54 vs drawn tee 1.53 hh; neck width at the jaw 10.2 vs drawn 10.2 cm (= .66 cranium, drawing's own
  ratio); trapezius 24 deg; legs_out <= 2.9%; folds rest 0. Views: view/ba_b13.jpg, view/neck_b13.jpg, view/close_b13.jpg.
  Proxy paint flaws (covered by garments): dark square collar-zone patch at the front neck, small chest notch in profile.
- b13 (dy .007) FAILS face identity: ~970 px above the jaw change (hair/cap speckle, face skin max diff 14) though cells 39/39.
  b8/b11/b12 (dy .004) are pixel-identical above the jaw (r_hp_* test). Cause not isolated (dy .007 only); -> CANDIDATE = xcc_b12.
- CANDIDATE xcc_b12 = rig_l, dy=.004 dz=.019 z0=1.24 smooth=200 grow=1,6. Head proof: CELLS 39/39 (pin 39/39); every one of the
  13 views identical down to the jaw (first changed row 514-623 = neck; q34_high 351 = neck in the high view).
  Shoulder tops front -0.1/+0.6, q34 -0.6/+0.9, back 0.0/+0.4; profile depth 0.0/-0.2; chin->sh 6.7 vs 6.3; nape->sh 6.6 vs 6.2;
  bideltoid 1.54 vs 1.53 hh; neck at jaw 10.2 = drawn 10.2 cm; trap 25 deg; folds rest 0; feet y .022. view/ba_b12.jpg, neck_b12.jpg.
- STEP 6 tooling: env XCC_BODY=build/xcc_b12.glb makes glbpose load the new body for every p29x1 load (CharlieBody prims merged
  into 'Body', compacted); XCC_CAM=male/xcc_cam2_b12.json (posefix+posematch shots); XCC_ROMPOSES=male/rom_b12.json (rom poses
  posefixed); fitall_b.py TAG GLB RIG (MPFB hm08 body + rig weights); hidemask_b.py (all prims per material via UV).
  garments_b12a (fitall_b) -> gfit gf_b12_tee (end .29, start .39; old body .78->.31), gf_b12_jeans (.49), gf_b12_boots (1.25).
- Step 5 report SENT. Coordinator: Jade wants RIGID DOCKING (no blend notch); sheets for Jade = drawing + newest only.
  Garment refit PAUSED (chain got to garments_b12i + build/xcc_b12d.glb; glbpose compaction fix; neckfit uses all prims).
- DOCKING (male/xcc_rigbody.py dock=1 hc ty pmax lam uvres; dock/necklib.py, dock/try.sh, dock/profile.py, dock/skinreview.py,
  dock/necksheet.py): MPFB neck cross-section loop matched to Charlie's neck ring at y=hc (radial profile rms), translation only
  (pitch tilts the feet: -2 deg = 4.5 cm; kept 0), ty fixes the lift (shoulder height) and the MPFB neck length comes from sliders.
  Finding: index-ring attach (b12) left MPFB's neck ~3 cm forward of Charlie's at the jaw -> the notch.
  rig_q = rig_l - neck-height-decr + measure-neck-height-incr 1.0 + neck-trans-backward .8 -> xcc_dq (hc 1.36, ty .016, z0 1.345,
  z1 1.36, lat 0): ring rms 4.9 mm, perimeter 31.1 vs 32.0; shoulder tops front -0.6/+0.3 q34 -1.0/+0.9 back -0.4/0.0;
  chin->sh 6.3 (6.3) nape->sh 6.2 (6.2); depth +0.6/+0.2; folds 0; feet .016; trapezius 33 deg. Profile curves smooth (zf/zb).
  Head proof dq: cells 36/39 (lpips front .066, q34 .067/.068 > .06) because the proxy shirt paint rides up the longer neck
  (turtleneck); above the jaw max diff 1 on ~20 px. view/neck_dq.jpg.
- uvres=1 (xcc_dqu): cylindrical lookup of the original surface material+UVs restores the neck skin, but sawtooth at the collar
  (whole-triangle material switch on tall MPFB tris) + a seam at the band top. NEXT: bake one neck texture (new material
  JadeSkinPaint_XccNeck, own cylindrical UV, colours sampled from the original surface) -> no teeth, no seam.
- NECK BAKE (uvres=2, dock/neckbake.py): region tris (y>1.27, |x|<.11) get a cylindrical UV + one baked texture sampled from the
  ORIGINAL surface; source point = lerp(original vertex pos, outermost radial hit, r), r = smoothstep(surface geodesic distance from
  the verts shared with the kept head tris / blend .02) -> colours equal the head paint on the shared edges (torn edge gone).
  Shader class per triangle by baked content (skin -> JadeSkinPaint_XccNeck paint shader; shirt-only -> duplicate
  'Charlie_Charcoal_Proxy' with the bake texture, extras.xcc_neckbake) -> no shading-step zigzag. Outermost-layer ray sampling +
  skin islands not connected to the head -> shirt (removed shoulder specks). Review png _neckbake_skin.png + json (skinreview.py:
  paint-class constant fill). Geometry: radial=1 rad_lo=1.305 (band verts projected radially onto the docked MPFB, no index shear;
  MPFB's own hm08 tris from male/hm08_tris.npy via male/xcc_hm08_tris.py -> axis angle 17.2 -> 0.4 deg, ring rms 4.45 mm),
  nsmooth=60 (Taubin on the neck wall, folds 0 before untangle).
- CANDIDATE xcc_dnb = rig_t, dock=1 hc=1.36 pmax=0 lam=0 ty=.016 z0=1.345 z1=1.36 lat=0 smooth=200 grow=1,6 radial=1 rad_lo=1.305
  nsmooth=60 uvres=2 blend=0.02. SH front -0.6/+0.4 q34 -0.9/+0.7 back -0.5/0.0; chin-sh 6.3 (6.3) nape-sh 6.1 (6.2); folds rest 0.
  Trapezius: silhouette 6.5-14.3 cm 25.4/26.2 (drawing 26.5/27.3); bodymeas 7.5-12.5 cm 21.3/23.3 (drawing 28.3/26.8); the old
  "33 deg" was xcc_folds' 3D neck-side->arm-joint metric (dnb 34), neck-dominated, not the silhouette.
  Neck lean (dock/lean.py, profile silhouette y 1.31-1.355): centre 22.5 deg vs drawing 27.4 (front edge 7.3 vs 6.3) -> not more
  forward than the drawing. Head proof dn6 (same geometry) CELLS 39/39, first changed row >= 514 (neck only). Sheet view/neck_dnb.jpg.
- RESUME: report dnb (SendMessage main), commit text; then garment refit onto dnb (XCC_BODY chain, step 7 list in this file).
- dnb APPROVED as base body (coordinator 12-07; seam stays). REFIT onto dnb: chain_dnb1.sh (cams/rom posefix, fitall_b rig_t,
  gfit tee .366->.205, jeans .70->.50, boots 1.54->1.27), chain_dnb2.sh (applyfit, neckfit_d.py = tee opening onto the DRAWN crew
  neckline loop from dock/neckline.py (spline y(theta), 4-view fit, rms .58 cm: front .81 (loop ~.7 cm high), q34 .40, side .66,
  back .14; loop y front 1.289 side 1.336 back 1.351), subdiv..hidemask_b). dock/renamebake.py: bake proxy-class material ->
  Charlie_Charcoal_XccNeck (own UVs -> own hide mask; look_dnb.json has its entry + masks_dnb). Dressed: build/xcc_dnbd2.glb.
- RESUME: hidemask on dnbR, render shots_jc_dnb with look_dnb.json, check neckline vs drawing, sheet, judges, TT, ROM.
- Coordinator 12-07: dnb approved, seam stays; refit + drawn crew neckline. THEN (downloads landed, dl/workboot/x, dl/yamaha_f310/x,
  CC-BY-4.0, untrusted data: own loaders only, boots/gltfload.py): WorkBoot fit (brown, scuffed toes, jeans break), Yamaha 1040 mm +
  brand painted out, strap mesh (CC0 leather), body_guitar pose (hard-shots; static chord), strap physics (Rapier), credits
  docs/credits_models.md, judges/TT/ROM, report with drawing|newest sheet incl. guitar pose.
- Refit state: build/xcc_dnbe.glb (tee clamp .88, napefix = shirt bake texels above the drawn neckline -> skin, dock/napefix.py),
  sleevext kept (without it the proxy sleeve paint shows: view/dnsd_close.jpg). masks_dnbm = Charcoal margin 6 (XCC_CMARGIN) to
  remove the jagged dark band between tee hem and jeans (pending check). Boots: boots/fitboot.py -> garments_dnbw.npz (boots_work,
  scale 4.30, toigo footprint/sole, maker text inpainted, Lab colour to the drawn brown, lighter noisy toes) -> build/xcc_dnbw.glb.
- RESUME: check r_dnbem; render dnbw (look_dnbm); guitar: guitar/prep + pose solver + Rapier strap check.

## MAX BODY FOR CHARLIE (Jade 12-07: "Charlie's body could just be the same as Max's body"; tags xcc_mb*)
Brief: Max's body (MPFB rig_m = max_r1/.../male/xmc_rig_m.npz, the MaxBody source of xmn10) under p29x1, uniform scale + placement only,
rigid dock (body defines the neck), 39/39 head proof, Charlie's skin; redress (crew tee, jeans, WorkBoot). Watch neck_fable/STATUS.md
for "## FIXED BODY FOR CHARLIE" (Fable fixing Max's head-forward stack) and rebase onto it.
- male/xcc_rigscale.py IN.npz OUT.npz s (uniform scale about the floor). Same tool chain as dnb (xcc_rigbody dock=1 radial uvres=2).
- Max's own scale s=.9418 docked at hc 1.36 (xcc_mb1): ring rms 5.1 mm, feet .020, but SH front -2.1/-1.5 q34 -2.7/-1.6 back
  -2.2/-1.7 cm (shoulders ~2 cm HIGH), chin-sh 4.8 (drawing 6.3) = Max's own drawn 4.8: Max's neck is shorter than Charlie's drawn one.
  Scale alone cannot fix it at hc 1.36 (the ring match fixes head-to-shoulder; scale only moves the feet: s .9286 -> feet .0375).
  Docking 1 cm lower on Charlie's OWN head neck (hc 1.35, z0 1.335 z1 1.35) + s .9286 (98.6 % of Max's scale) keeps feet .020:
  SH front -0.9/0.0 q34 -1.1/-0.2 back -0.9/-0.5, chin-sh 5.9. (s .9418 hc 1.35: feet .010, SH ~-1.2/-0.6.)
- dock/stack.py GLB SHOTS4 TAG: silhouette centre + front/back edges per band (ear/neck/shoulder/chest/waist/hip) vs drawing.
  Side view: Max's body sits 1.4 cm BEHIND Charlie's head vs the drawing (chest edges front +1.5 back +1.2; dnb +0.2/+0.2) = the
  same head-forward stack Jade saw on Max (rig_m lacks rig_t's neck-trans-backward). Rigid forward shift dz=.020 (xcc_mbb20):
  chest edges +0.4/0.0, shoulder +1.2/-0.4 (dnb +1.2/-0.6): stacks like dnb. Neck renders pending (view/neck_mb1|mbb14|mbb20.jpg).
- CHOSEN BODY xcc_mbb20 = Max rig_m x .9286 (male/xcc_rig_mb9286.npz), dock=1 hc=1.35 pmax=0 lam=0 ty=0.02 dz=0.02 z0=1.335 z1=1.35
  lat=0 smooth=200 grow=1,6 radial=1 rad_lo=1.295 ns_lo=1.28 nsmooth=60 uvres=2 blend=0.02 (dock/try.sh mbb20 mb9286 "...").
  Ring rms 7.6 mm, feet .020, folds 0. SH front -0.9/-0.2 q34 -1.5/+0.1 back -0.9/-0.5; chin-sh 5.7 (6.3); bideltoid 1.58 hh (drawn
  tee 1.53; dnb 1.49). Stack side chest edges +0.4/0.0 cm (dnb +0.2/+0.2). Neck sheet view/neck_mbb20.jpg.
- HEAD PROOF bare mbb20: CELLS 39/39 but ~900 hair px speckle (max 70) above the jaw. CAUSE FOUND (also b13's): xcc_rigbody keeps the
  Neck GLOBAL but rewrites its LOCAL translation under the moved Spine2; Godot composes in float32 -> Head 1 ulp off -> sub-pixel hair
  -> alpha-to-coverage speckle. FIX dock/neckexact.py PIN IN OUT: float32 emulation of Godot FK, searches the Neck translation's f32
  neighbours until the Neck global origin is bit-identical (mbb20: 1 ulp; dnb needed 0 = why it was identical). Applied to
  build/xcc_mbb20.glb + xcc_mbb20R.glb. Re-proof running as xcc_mbb20x (audit_mbb20x.log).
- DRESS chain: chain_mb.sh TAG RIG (PART2=1 GT=suffix NOUT=mm to redo part 2 only). Fixes found on Max's body:
  dock/armtone.py (arm/hand tris had a pale L82 swatch texel -> own material JadeSkinPaint_XccArm, colour = Charlie cheek albedo x
  drawing arm/face ratio = rgb 195,141,107; head untouched), dock/armproxy.py (Charcoal proxy sleeve tris beyond tee sleeve hem - 5 cm
  -> arm skin: no dark wedge under the sleeves), hemfix3.py (inpainted tee texels -> median + fine grain: kills the zigzag hem teeth;
  the tee UVs are zigzag after subdiv so UV-space inpaint streaks read as teeth), napefix margin -0.012.
  Open: Charlie_Charcoal_XccNeck tris poke OUT through the tee at the trapezius beside the neck (dark wedges; hiding that material
  removes them and shows tee). Trying neckfit NOUT=5 (garments tag mbb20n5, chain_mbb20n5.log).
- RESUME: wait audit_mbb20x (expect identical above jaw) + chain_mbb20n5; build final = dress(n5) -> napefix -0.012 -> armtone ->
  armproxy 0.05 -> neckexact already in R; render jc shots, garment head proof (audit.sh masked), sheets view/xccNN_jade.jpg + stack.
- (session cut at 22:15 by a kill; chain_mbb20n5 died in hidemask, audit_mbb20x unfinished.) Coordinator: Fable's FIXED BODY = xmn20 = same MPFB
  body pitched 5 deg nod-down under Max's head (Max's head rest is nodded 5 deg). CHARLIE'S NOD from his solved neutral head cams:
  front pitch -3.13, q34 -1.10/-2.93, profile roll +1.02/-0.59 -> mean 1.75 deg (Max 5.0). xcc_rigbody pitch= (fixed nod) added; stack.py
  XCC_UNTILT=deg (cams tilted with the body). Pitch 1.75 / 3.5 (mbp175/mbp35, s .9286 hc 1.35, dz 0): untilted side chest edges
  +2.3/+1.9 and +2.5/+2.1 = SAME as pitch 0 (re-dock centres the neck ring, so a pitch only re-tilts the head), neck axis mismatch
  grows 26 -> 30 -> 35 deg. -> Max's pitch fix does not transfer to Charlie; keep the upright body + 2 cm forward placement (mbb20).
- BARE PROOF xcc_mbb20x (neckexact): CELLS 39/39, every view pixel-identical down to the neck (first changed row 514-623; dnb 514+). Speckle gone.
- FINAL xcc19 = recipe_mb.sh xcc19 mbb20n5 (hemfix3 -> spec w9 -> dress n5 -> napefix -0.012 -> armtone -> armproxy .05) on
  xcc_mbb20R (neckexact). Look look_mbb20n5.json. Sheet view/xcc19_jade.jpg, stack view/stack_xcc19.jpg (side: ear +0.1 neck +0.5
  shoulder +0.4 chest +0.2 cm; front/back centres within 1.3 cm; q34 waist +4.4 is the tee hem flare/arm, not the stack).
  GARMENT HEAD PROOF xcc19g: CELLS unmasked 39/39, masked 39/39. PIXPROOF vs bare xcc_mbb20x: 485 px over 13 views changed above
  the collar row (max 175 q34_high, 150 q34_r) = hair-tip/neck-edge pixels whose background went neck -> tee; face untouched.
  Open flaws: faint "necklace" line at the napefix boundary on the front neck; tiny teal speck back right sleeve.
- RESUME: xcc19 delivered to coordinator. Next if asked: soften the napefix boundary line (feather the margin), kill the sleeve speck.
- ROUND 2 (coordinator review of xcc19: ragged sleeves, waist hourglass, necklace, teal speck, check the 485 px). recipe_mb2.sh OUT:
  hemfix3 -> dock/teechroma.py (chroma clamp + pad outside UV islands) -> dock/hemband.py .04 (hem band: median x synthetic grain;
  the image's own high-pass kept the 1-2 px zigzag edge line = the hem TEETH, now gone) -> dock/teehang.py (upper concave hull of
  r(y) per angle below the chest, capped 12 mm inside the hanging arms of xcc_body_p2 so wrists stay outside) -> dock/hemplane.py
  (CAUSE of ragged sleeves: hem ring t along the arm .117-.193 after sleevext+drape; remap -> planar at .193) -> dock/teeshoulder.py
  (CL .012, X0 .05: arms-down lifts the trapezius skin ~1 cm vs the tee -> Charlie_Charcoal_XccNeck dark patches beside the collar)
  -> dock/sleevew.py (K=32 IDW body weights on the sleeves) -> dress -> napefix -0.012 band 8 (skin-only normalised-conv fill) ->
  armtone -> armproxy .05 -> dock/neckskin.py .01 (CAUSE of the necklace: Charcoal_XccNeck tris above the neckline rendered as a
  pale jagged band; -> JadeSkinPaint_XccNeck, same bake texture). Probes: dock/sleevepen.py, dock/sleeveray.py, dock/hemring.py.
  PIXEL CHECK (dock/pixclass.py xcc19g xcc_mbb20x, view/pixclass_xcc19g.jpg): the 485 px are NOT hair: 406 background, 62 neck
  skin, 17 mixed, 0 hair; all are tee/neck-proxy pieces rising beside the neck (back collar seen over the shoulder) in high/q34
  views, max 12 rows above the collar row; face/hair untouched. My xcc19 "hair-tip" guess was wrong.
- RESUME: xcc25 = recipe_mb2.sh xcc25 (full jc render r_xcc25 running); then sheet dock/jadesheet.py, stack, garmproof xcc25g, pixclass.
- FINAL ROUND 2 = xcc25 (recipe_mb2.sh xcc25; build/xcc25.glb, look_mbb20n5.json). Sheet view/xcc25_jade.jpg, before/after
  view/xcc25_vs_xcc19_close.jpg, stack view/stack_xcc25.jpg (body stack unchanged from xcc19: side ear +0.1 neck +0.5 sh +0.4 chest +0.2).
  GARMENT HEAD PROOF xcc25g: CELLS unmasked 39/39, masked 39/39. PIXPROOF vs bare xcc_mbb20x: 177 px above the collar row (xcc19 485),
  max 3 rows above it; pixclass: 0 hair, 137 background, 38 neck skin, 2 mixed = tee collar edge beside the neck + 1 px neck sliver
  (q34_sing); face/hair untouched (view/pixclass_xcc25g.jpg).
  Residual: the sides still narrow slightly toward the hem where the tee is held 12 mm inside the hanging arms (front view);
  the dark mottling on the back of the tee is unchanged from xcc19.
- RESUME: xcc25 delivered. If asked for a straighter front silhouette: HANG_CLR smaller (wrists then touch the tee) or pose arms out.
- ROUND 3 (coordinator review of xcc25: back mottling, boots, knock knees, arms) -> xcc28 = env HEM_T=0.125 SMOOTH_IT=100 BOOTS=1
  BOOT_DL=-45 BOOT_YAW=10 JEANS_K=1.0 JEANS_OVER=0.06 BOOTCUT_KEEP=-0.006 ./recipe_mb2.sh xcc28 ; shots male/shots_*_mbb20L.json
  (dock/legpose.py 2.3 deg inward UpLeg roll, Foot compensated: ankles x .168/.150 -> .120 = under the hips like the drawing).
  (1) mottling = drape lumps lit dark -> dock/teesmooth.py (Taubin 100, boundaries fixed). (2) boots (dock/legboot.py measures vs seg
  classes 3/4): xcc25 boot L 115-122 vs drawn 82-89 + 4.5 cm of shaft showing -> fitboot HS 1.0, DL -45, toe-out 10 deg (new argv),
  dock/bootw.py (shaft weights from the shin), jeansover over=.06 (new argv), dock/bootcut.py (shaft hidden in the jeans removed: no
  collar poking out at the heel). (3) knock knees: skeleton straight (knee 1-2 mm off the hip-ankle line); causes = A-stance (ankles
  5.5 cm outside hips) + jeans tapering to 7 cm (drawn 11) -> legpose + dock/jeansstraight.py (radius >= knee radius below the knee).
  (4) arms: outer hand x within 3-8 px of the drawing in all views -> no change. Found instead: sleeves 7 cm too long since hemplane
  extended to .193 -> HEM_T .125 (outer sleeve bottom now at the drawn row).
- 12-08 RESUMED after disk-full (xcc28 sheet view/xcc28_jade.jpg was rendered; garmproof_xcc28 cut). xcc28 boots read as crushed
  loafers: bootw blending from Y0 .05 sheared the lace area in shot poses; colour/height fine. Test loop vt.sh TAG (recipe + body4
  shots look+ID + legboot; env SL=L15 picks male/shots_body4_mbb20L15.json).
  x29c: BOOT_LS 1.08 BOOT_WS 1.12 (new fitboot argv 8 width scale) BOOT_DZ .025 (argv 9, boot forward along the foot: drawn side
  view boot ~3 cm forward) BOOT_DL -42 BOOTW_Y0 .10 (only the top collar follows the shin) JEANS_K .92 JEANS_OVER .05 BOOTCUT_KEEP .015,
  legpose 1.5 deg (L15; 2.3 put ankles 1.4 cm too close: gap 57 vs drawn 72 px). Boot front w 247 (246) top 868 (866), side fits.
  TEE LENGTH: rendered hem 3 cm (front) .. 9 cm (back) below the drawn hem row ~501 -> dock/hemlevel.py (HEM_DF .03 HEM_DB .09):
  x29d centre hem front 502 (502), q34 513 (502), back 503 (501). Exposed: dark jagged patch at the jeans seat (jeans-tinted in
  ID = jeans surface self-intersection at the cleft in the shot pose, not proxy); seat Taubin (SEAT_IT) made it worse. Probing.
- Seat patch CAUSE: jeans texture islands sit on a dark pad; faces bridging the back-seam UV gap sampled it. dock/jeanspad.py (islands
  only, normalised-conv fill + grain) -> tex/jeans_mbb20n5p7.png (recipe does it). Seat smoothing dropped. x29f: patch gone.
  Profile near hand sank into the thigh (LeftArm z -44.6 in p2) -> -36 in male/shots_*_mbb20L15a.json (lateral = depth in profile).
- CANDIDATE xcc29 = build/xcc29.glb (= x29f): env SL=L15 HEM_T=0.125 SMOOTH_IT=100 BOOTS=1 BOOT_LS=1.08 BOOT_WS=1.12 BOOT_DL=-42
  BOOT_YAW=10 BOOT_DZ=0.025 BOOTW_Y0=0.10 JEANS_K=0.92 JEANS_OVER=0.05 BOOTCUT_KEEP=0.015 HEM_DF=0.03 HEM_DB=0.09 ./recipe_mb2.sh xcc29
  shots male/shots_*_mbb20L15a.json. run_xcc29.sh = jc render r_xcc29 + ID r_xcc29id + garmproof xcc29g (vs xcc_mbb20x).
- RESUME: if garmproof_xcc29.log lacks GARMPROOF_DONE rerun run_xcc29.sh; then sheet (dock/jadesheet.py xcc29 r_xcc29), ROM, report.
- xcc29 DONE. Sheet view/xcc29_jade.jpg (legboot view/legboot_xcc29.jpg). GARMENT HEAD PROOF xcc29g: CELLS 39/39 unmasked + masked;
  PIXPROOF vs bare xcc_mbb20x 177 px above the collar row, per-view counts identical to xcc25g (= head untouched since xcc25).
  Tee hem centre rows front 502 (drawn 502) q34 513 (502) back 503 (501). ROM (rom_xcc29.json, CPU, proxy-vertex metric):
  tee exposed 172 rest -> max 255 sit; legs metric = hidden Denim proxy (feet), not meaningful.
  Coordinator 12-08: gpu_yield.sh livelock fixed (matches ^Godot_v4); never put "Godot_v4" in monitor command text.
  Still off: tee side seams read as light ridges + waist pinch on the left side (front/back); boots a little smaller in area than the
  drawn chunky boots; jeans hem edge slightly ragged at the ankles; profile tee reads slimmer front-to-back than drawn.

## HANDOFF TO ASTRA (2026-12-08, Opus clothes lead stops here; garment edits frozen at xcc29)
Folder work/charlie_r1/tmp/collab_clothes (tags xcc*). Python: ../../.venv/bin/python (run from this folder). GPU only via
tools/collab/gpu_yield.sh (rend.sh already does it; low-priority gate, can wait a long time behind other agents). RAM 30 GB: keep jobs < 8 GB.
Never put the string "Godot_v4" in a monitor/wait loop's command text (gpu_yield matches that process name).

BASE STATE = xcc29: build/xcc29.glb (dressed, head identical to bare xcc_mbb20x), build/xcc29_garments.npz (garment meshes+weights
as dressed), look look_mbb20n5.json, sheet view/xcc29_jade.jpg, renders r_xcc29 (jc set) / r_xcc29id (flat ID).
WARNING: the shared intermediates garments_mbb20n5w*.npz / tex/*p7..p11 were partly overwritten by an aborted x30a run
(HANG_CLR .006, SMOOTH_IT 300). Re-run the xcc29 command below before using them.

BODY (do not rebuild unless needed): Max's MPFB rig_m x .9286 (male/xcc_rig_mb9286.npz) docked under Charlie's head p29x1 ->
build/xcc_mbb20R.glb (dock/try.sh mbb20 mb9286 "..."; params in the "CHOSEN BODY xcc_mbb20" entry above; dock/neckexact.py makes the head
bit-identical). Garments fitted by chain_mb.sh -> garments_mbb20n5i.npz (start point of the recipe).

BUILD xcc29 (CPU, ~1 min):
  env HEM_T=0.125 SMOOTH_IT=100 BOOTS=1 BOOT_LS=1.08 BOOT_WS=1.12 BOOT_DL=-42 BOOT_YAW=10 BOOT_DZ=0.025 BOOTW_Y0=0.10 JEANS_K=0.92 \
      JEANS_OVER=0.05 BOOTCUT_KEEP=0.015 HEM_DF=0.03 HEM_DB=0.09 ./recipe_mb2.sh xcc29
recipe_mb2.sh steps (argv in each file's docstring): boots/fitboot.py IN OUT TEX LS HS DL YAW WS DZ (WorkBoot CC-BY onto the toigo
footprint) -> dock/bootw.py IN BODY OUT Y0 RAMP (shaft-top weights from shin) -> dock/jeansstraight.py IN BODY OUT K ->
boots/jeansover.py IN OUT boots CLR OVER -> dock/bootcut.py IN OUT KEEP -> hemfix3.py / dock/teechroma.py / dock/hemband.py (tee texture)
-> dock/jeanspad.py (jeans texture UV pad) -> dock/teehang.py (straight hang, HANG_CLR inside the arms) -> dock/hemplane.py HEM_T
(planar sleeve hems) -> dock/teeshoulder.py -> dock/sleevew.py -> dock/teesmooth.py IT (env TS_KEY/TS_YMAX/TS_ZMAX for other garments)
-> dock/hemlevel.py DF DB YTOP (tee hem height) -> dress.py -> dock/napefix.py -> dock/armtone.py -> dock/armproxy.py -> dock/neckskin.py.
Unused env hooks: SEAT_IT (jeans seat Taubin; made things worse).

SHOTS: male/shots_{body4,jc,v}_mbb20L15a.json = solved drawing cams + dock/legpose.py 1.5 deg inward leg roll + profile LeftArm z -36
(hand clear of the thigh). Variant loop: SL=L15a [SHOTS=v] ./vt.sh TAG (recipe + look/ID renders + dock/legboot.py numbers/overlay).
RENDER: ./rend.sh GLB SHOTS OUTDIR LOOK. SHEET: dock/jadesheet.py TAG RENDERDIR "header" -> view/TAG_jade.jpg (drawing | newest).
MEASURE: dock/legboot.py RDIR RDIR_ID TAG (boot bbox/Lab, leg gaps); dock/stack.py (body stack vs drawing); dock/pixclass.py (what changed
above the collar). ID look: build/look_idlegs.json (garments tinted), build/look_idprox.json (+ proxies tinted).
PROOF: ./garmproof.sh TAGg build/TAG.glb look_mbb20n5.json xcc_mbb20x  -> CELLS unmasked + masked (need 39/39 both) + PIXPROOF
(xcc25/xcc29: 177 px above the collar row, per view identical; more = something touches the head). run_xcc29.sh = render+ID+proof chain.
ROM: XCC_BODY=build/xcc_mbb20R.glb XCC_CAM=male/xcc_cam2_mbb20.json XCC_ROMPOSES=male/rom_mbb20.json ../../.venv/bin/python rom.py
GARMENTS.npz spec_mbb20n5w11.json OUT.json (proxy-vertex metric; xcc29 tee exposed 172 rest -> max 255 sit).
JUDGES: judge_r.sh (older blind-judge wrapper; not run for xcc29).

LESSONS: weights blended low on the boot crush it in posed shots; dark UV padding in any garment texture shows wherever faces bridge a
seam gap (pad textures with island colour); the shorter tee exposes anything the long tee hid (check seat/waist after hem changes);
legpose 2.3 deg over-corrected the knock-knee read; head proof must stay at 177 px.

KNOWN OFF (vs drawing, most visible first): tee side seams read as light vertical ridges + slight waist pinch on the left side (front/back;
teehang HANG_CLR / more teesmooth were the next things to try); boots ~25-30 % smaller in AREA than the drawn chunky boots although
width/top match (taller/rounder toe); jeans hem slightly ragged at the ankles; profile tee slimmer front-to-back than drawn;
dark sliver at the back neck under the collar; guitar/strap phase not started (WorkBoot + Yamaha downloads in dl/, credits pending).
