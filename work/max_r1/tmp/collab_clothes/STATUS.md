# COLLAB clothes: Max (xmc*) — status

Agent: opus-clothes (Max). Folder: work/max_r1/tmp/collab_clothes/. Brief: docs/briefs/clothes_collab_2026-12-07.md.
Phase: pre-approval (cameras, callout sheet, library survey). NO garment modelling until Jade approves the callout.

## Log
- 2026-12-07 start: read brief + refs. Pinned Max build aw4w: Body = full MakeHuman body in T-pose (x ±0.74 m), head ~1.61 m; no clothes.
- Art read written: ART_READ.md (stripe period ~33 mm, 1:1 duty, colours, garment details). Crops in crops/.
- Callout take a (Codex gpt-image, ref body_turn.png only): callout/xmc_callout_a.png. Good overall; WRONG: back yoke stripes vertical (art: horizontal), stripes ~1.5x too wide (~14 across front vs ~21 in art). Take b = edit of a fixing those (running in tmux xmc_callout_b).
- Library survey delegated to a subagent -> library_draft.md.
- Cameras: pose landmarks detected (cam/xmc_pose_detect.py, mediapipe heavy), Body+bones exported CPU-only (cam/xmc_bl_export.py -> xmc_body_rest.npz, not committed).
- Floor (drawing-only BA, cam/xmc_floor.py -> cam/xmc_floor.json): ALL 0.65 % of figure height RMS (front .64, q34 .45, side .87, back .67; max 1.6 %). Drawing-only yaw/pitch poorly constrained (q34 ~ -29, side ~ -95).
- Model camera solve running: cam/xmc_cam_solve.py (landmarks + shared A-pose on aw4w Body, CPU) -> cam/xmc_body_cams.json + overlays.

- Floor v4 (final, yaw priors so the ortho front/back mirror minimum can't win; mediapipe back labels kept as detected, a swap test made it far worse): ALL 0.64 % RMS of figure height (front .64, q34 .45, side .84, back .66; max 1.6 %). cam/xmc_floor.json
- Model camera solve v6 (cam/xmc_cam_solve.py -> cam/xmc_body_cams.json, overlays cam/xmc_overlay_*.jpg, residuals cam/xmc_resid_mm.json):
  landmarks + shared A-pose + ONE shared scale (one sheet) + hair-top silhouette anchor, pitch/roll priors.
  yaw front -0.6, q34 -23.9, side -85.1, back 179.3; pitch -2..+2; scale ~545 px/m.
  landmark RMS 2.1-3.5 % (ALL 2.9 %) vs floor 0.64 % -> the gap is PROPORTION, not camera: model shoulders ~5 cm narrower each side,
  model elbows/wrists 5-7 cm HIGHER than drawn (drawn arms longer / hang lower), drawn shoes toe-out 6-9 cm. Head-region IoU .83/.90/.79/.90,
  hair top within 1-6 px except side (6 px). Body-vs-clothed full IoU .44-.59 (expected: clothes ease; becomes the garment target).
  Solved A-pose: arms abducted ~68 deg down from T, elbows ~7-10 deg, legs ~5 deg apart.
  FINDING: Body's torso has a female bust (side view: chest front at z 1.1-1.2 m is 5 cm proud of the belly; Body inherited from Jade's base?). Must be resolved before shirt fitting (not my mesh: ask coordinator).
- Callout take b: callout/xmc_callout_b.png = CANDIDATE for Jade (narrower stripes ~20 across, yoke stripes horizontal). Take a kept for comparison.

## RESUME (phase 1, superseded)
Done: ART_READ.md; callout a+b (b = candidate); floor; model cam solve v6; residuals.
Done: library survey -> library_draft.md (top picks: male_casualsuit03 CC0, punkduck_male_classic_jeans CC-BY, punkduck_tennis_shoes CC-BY, krio302 Strat CC BY 4.0).
Next: commit text only; final report to coordinator; WAIT for Jade's callout approval + Body questions before any modelling.

## PHASE 2 (approved 2026-12-07 by Jade via coordinator)
Decisions: male torso on Body (option a, candidate under xmc*, below-neck only, head pixel-identical vs r24x1 proven by maxdiff audit on scored shots + whole-head orbit; Astra w10 on eyes: touch nothing above collar);
callout b approved; cream sneakers; horizontal yoke stripes; sleeves mid-forearm; shoulders built out to drawing; keep dark line under collar; gold topstitch; library picks approved.
Pin: r24x1. Milestones to report: male torso done / garments fitted / guitar posed.

### Phase 2 log
- Body diagnosis: Max Body below the neck = male MH squeezed onto Jade's r12 skeleton (r13/tools_c/fit_body.py: spine cross-sections .84-.87, torso_dy) and CLAMPED inside Jade's crop top (midriff z .90-1.22 pulled in up to 5.4 cm) -> chest 17 cm forward of the neck line with a 6 cm undercut = the bust read.
- Torso tools (torso/tools): xmc_glb.py (in-place GLB accessor patch, every other byte kept), xmc_torso.py (spatial transfer of fit_body unclamp/male fields; rejected: unclamp barely helps, 'male' refit pushes the chest past the bbox),
  xmc_torso2.py (CHOSEN approach: front-half depth rescale per height to a slim male front profile, z .88-1.24 only, side fade |x| .10-.19, normals rotated, bbox kept), xmc_cpuview.py (CPU preview).
- Candidates: build/xmc0.glb = r24x1 round-trip through xmc_glb (control), build/xmc3.glb = torso2 default (chest -0.150, belly -0.125): 646 verts, max 4.2 cm, nothing moved above z 1.237.
- Audit: audit/run_audit.sh TAG GLB [scored orbit body] (gpu_yield + isolated godot_xmc copy of work/max_r1/godot taken 2026-12-07; shots audit/{scored(14 = 9 scored + 5 expr), orbit(30), body(12)}.json, look = build/r24x1_look.json). Running: audit/run1.log.
- Garment sources found locally (MPFB system assets, CC0, "explicitly released as CC0 in september 2020"): male_casualsuit03 = striped button-up + jeans in one asset (use for BOTH shirt and jeans). Sneakers: system shoes01-06 unsuitable -> punkduck_tennis_shoes (CC-BY, free MH asset pack download) still to fetch.

- Torso iterations (CPU preview torso/tools/xmc_cpuview.py; side-silhouette vs drawing): xmc3 chest -.150 (still bust-ish), xmc4 chest -.125/belly -.110 (pec still proud at 1.10), xmc5 = xmc4 + prot=1 (profile = most protruding point over |x|<.08) -> flat male side profile. CANDIDATE = xmc5:
  `../../.venv/bin/python torso/tools/xmc_torso2.py ../../build/r24x1.glb build/xmc5.glb chest=-0.125 belly=-0.110 prot=1` (637 verts, max 5.7 cm, nothing at/above z 1.237).
- Audit so far: control xmc0 (round-trip) vs r24x1: ALL_IDENTICAL on the 13 scored/expr renders (renderer deterministic). xmc5 renders queued (audit/after1.sh -> audit/run2.log). Compare: `../../.venv/bin/python audit/xmc_maxdiff.py audit/out/r24x1/<set> audit/out/xmc5/<set> audit/out/xmc5_<set>_diff.json`.
- BUG fixed: cv2.fillPoly over a list of overlapping triangles cancels overlaps (wireframe holes) -> per-triangle fillConvexPoly. Phase-1 silhouette IoUs were understated: body-vs-clothed now .63/.66/.69/.64, head region .83/.90/.79/.90 (cams unchanged).
- Garments (garm/): xmc_mh_suit.py (CPU Blender: MH male cfg_b + MPFB male_casualsuit03 -> xmc_suit_mh.npz), xmc_transfer.py (bind to MH body w/ normal agreement -> fit_body Max space -> re-anchor on candidate glb body, ease cap shirt 2 cm / jeans 1.2 cm, 4 mm clearance),
  xmc_shirtfit.py (sleeve roll fold at 48 % elbow->wrist, roll band, shoulder build-out 2.5 cm), xmc_posed.py + xmc_fitcheck.py (A-pose LBS at solved cams, IoU vs drawing class masks).
  fit_v5 (xmc5 + suit_fit): shirt IoU .71/.74/.62/.72, jeans .64/.68/.55/.64 (front/q34/side/back). Known: side view model ~4 cm deeper than the drawing (drawn Max slimmer front-back); jeans legs narrower than drawn straight leg.
- Sneakers: dl/shoes02 (MH pack shoes02_ccby.zip) -> punkduck_tennis_shoes, CC BY 3.0, author punkduck (white, sock to drop, repaint cream).
- Guitar: Sketchfab picks need a login (no sign-ups allowed) -> look for a login-free CC0/CC-BY source or ask.

- TORSO AUDIT (xmc5 vs r24x1, same renderer, control xmc0 = ALL_IDENTICAL): scored 13 renders: diffs ONLY in the bottom rows (chest below the collar, rows >= 899/1024; red-overlay check /tmp scratch); head_high_front 0 px. Orbit 30: all 20 pitch-0 / +-15-at-0/180 frames identical; the +-15 pitch frames at 45/90 differ only in rows >= 715/768 (chest). Head LPIPS rows: audit/xmc_score.py (run15 metric on existing renders, private scratch npz) via audit/score_pair.sh -> audit/out/{r24x1,xmc5}/scored/scores_head.json (queued behind other GPU users, log audit/score1.log).
- Jeans: straight-leg widening in xmc_shirtfit.py (jk .0075 knee, jh .0175 hem per side, x only) -> fit_v6 jeans IoU front .685 (was .635), q34 .735, back .70.
- Textures (garm/xmc_tex.py -> garm/tex/xmc_suit_diffuse.png): MPFB suit UV islands (raster CCs), stripe grain from the source structure tensor, 33 mm pairs per island (UV px/m from area), back yoke (back panel above z 1.255) horizontal, AO multiplied, buttons redrawn, jeans recoloured to stonewash, back label patch inpainted.
- Shoes: garm/xmc_mh_suit.py now takes `-- ASSET.mhclo OUT.npz`; xmc_shoes.py = per-foot similarity MH foot -> Max foot (rms 1.6 mm, pitch 13.9 deg), socks dropped, local smoothed push out of the body (inside_after 4). garm/xmc_shoetex.py: cream, all prints (blue dp logos, sole lettering) painted out.
- Dress: garm/xmc_dress.py (uses garm/xmc_glbappend.py, copied from the Charlie xcc agent) -> build/xmc6.glb = xmc5 + MaxShirt/MaxJeans/MaxShoes skinned on skin 0, weights from the Body at each anchor. Render: audit/run_audit.sh xmc6 build/xmc6.glb body (log audit/run3.log).
- Guitar: no login-free Strat found (Sketchfab needs login; poly.pizza only low-poly CC-BY; Smithsonian API: Frankenstein record CC0 but no 3D file link). ASK: Jade downloads Sketchfab krio302 Strat (CC BY 4.0) into dl/guitar/, or approve poly.pizza low-poly.

- HEAD METRIC (audit/xmc_score.py, run15 metric on the renders): r24x1 vs xmc5, 13 rows: iou, head, contour, lips, lpips, vgg, all dE, px, cover IDENTICAL. Only MediaPipe 'lm'/'lm_med' move by <= 0.009 percentage points (the face-landmark detector sees the whole frame, so chest pixels at the frame bottom nudge it). Overlay audit/xmc5_headdiff_overlay.jpg: changed pixels all on the chest.
- Dress iterations: xmc6 (first dress) -> skin showed through at the front armpits and back shoulder blades. xmc8: weights from the Body under each FINAL cloth vertex (fixed the armpits). xmc9/10: hid Body triangles under the cloth (index list only; vertex count/UV/weights/morphs unchanged; head never touched, zmax 1.36). xmc11: the hide test is (cloth outward by body normal OR cloth within 15 mm) AND (rest AND CPU A-pose), with a 5 cm margin from cloth openings. 7189/35948 tris hidden. Godot render clean: audit/xmc11_sheet.jpg (audit/out/xmc11b/body).
- CPU poke check in pose: garm/xmc_posedz.py GLB OUT.jpg [1].
- Credits written: docs/credits_models.md (male_casualsuit03 CC0; punkduck tennis shoes CC BY 3.0, credit required).

- ROUND 2 (coordinator 2026-12-07: xmc5 + hidden-under-cloth approved; guitar on hold): crisp shirt, standing collar, pocket, cuffs, looser straight jeans + break, chunkier longer sneakers, 4 cm profile depth; then turntable + judges + ROM.
  garm/xmc_crisp.py (panels: polar radius field that hangs straight below z 1.22; Taubin smoothing; collar re-laid as stand + leaf), garm/xmc_straight.py (jeans straight leg + break), xmc_shoes.py len_s=1.15 wid_s=1.08 sole=0.018 (drawing: shoe 0.27 m, sole ~4.5 cm; the sole now goes 2.6 cm below the old floor = root offset), xmc_tex.py (stripe ppm along the stripe normal, chest pocket on +x with gold topstitch, collar islands without AO), audit/rom.json (8 poses x 3 views, Godot model-space Euler per bone), audit/sheet.py TAG.
  xmc13 = first round-2 build (collar too tall/grey, front slit); xmc14 = collar lowered + AO fix (rendering body+rom, log audit/run14.log).

- Round 2 iterations xmc13-xmc22: new collar = built strip (stand up the neck at the back, leaf laid on the shirt surface by closest point, 4.2 cm + 2.2 cm at the points), own UV patch at the texture's top-right corner (collarUV); shirt lengthened 7.5 cm with a curved shirt-tail hem (hem z .83 -> .79) and worn over the jeans; stripe period recalibrated on the RENDER (FFT): drawing 36 mm/pair at the solved scale -> tex period 0.039; hide test: AND of rest/A-pose except upper back (OR) + neckline margin 1.5 cm (collar covers it).
  Head guard tool: audit/xmc_cells.py (bar primary cells from page/publish.py) -> r24x1 39/39, xmc5 39/39.
  Judges round j2: judge/j2 (xmc11b vs xmc22, packs AB/BA, key.json); 4 fresh sonnet judges dispatched.

## RESUME (phase 2, superseded by round 3)
CANDIDATE round 2: build/xmc22.glb. Rebuild: xmc_crisp.py build/xmc5.glb garm/xmc_suit_fit.npz garm/xmc_suit_crisp.npz -> xmc_straight.py ... garm/xmc_suit_crisp2.npz -> xmc_tex.py garm/xmc_suit_crisp2.npz garm/tex -> xmc_dress.py build/xmc5.glb garm/xmc_suit_crisp2.npz garm/xmc_shoes_max2.npz build/xmc22.glb
NEXT: judge tally (judge/j2), ROM renders audit/out/xmc22/rom (log audit/run22r.log), head scored render + xmc_score + xmc_cells on the handed-back glb, then report to the coordinator.

## RESUME (round 3, current: clean male body transplant)
- Coordinator round 3: replace the edited female torso with a clean MPFB male below the neck; head pixel-identical; sheet; then refit garments + round-2 fixes.
- male/xmc_male_body.py (CPU Blender MPFB): `blender -b --offline-mode --factory-startup -P male/xmc_male_body.py -- OUT.npz ['{"weight":..}']` -> OUT.npz + OUT_settings.json (exact sliders).
  - a: gender 1, age .5, muscle .45, weight .42, asian 1, no extra targets (height 1.629 before scale).
  - b: same but weight .36, muscle .50  <- preferred (slimmer, flatter chest).
- male/xmc_transplant.py IN.glb MALE.npz OUT.glb [z0 z1]: glb->base NN map via build/r24x1_base.npz, neck-ring scale (0.9765), per-joint Procrustes, smoothstep band z0..z1, asserts nothing moves above z1 (zmax_moved 1.2348), bbox clipped.
  - build/xmc30.glb = r24x1 + male a, band 1.12-1.235.
  - build/xmc31.glb = r24x1 + male b, band 1.17-1.235  <- candidate body.
- Body sheet: audit/body_sheet_xmc31.jpg (r24x1 | xmc5 | xmc30 | xmc31 | Charlie p29x1 ref). bodysheet.py cols now y0/45/90/180 + torso.
- Head proof xmc31: run_audit scored+orbit, maxdiff vs r24x1 (audit/out/xmc31_*_diff.json), score_pair -> scores_head.json, xmc_cells (need 39/39).
- Next: refit garments onto xmc31 (transfer -> shirtfit sh_out=.012 -> crisp -> straight -> tex -> shoes -> dress BODY=build/xmc31.glb), judge vs xmc23, ROM (audit/rom.json). Guitar on hold.
- xmc31 head proof (scored): pixel diffs only in frame rows >=936/1024 (chest; profile max 81); 278 metric values, 18 differ, all MediaPipe lm/lm_med, max 0.0023; CELLS 39/39. Orbit render still queued on GPU (bfj076y6h chain) - check audit/out/xmc31_orbit_diff.json.
- ROUND 3 refit (coordinator: xmc31 approved as working body, on Jade's page): chain on build/xmc31.glb ->
  xmc_transfer.py build/xmc31.glb garm/xmc_suit_max31.npz -> xmc_shirtfit.py ... garm/xmc_suit_fit31.npz sh_out=0.012 -> xmc_crisp.py build/xmc31.glb garm/xmc_suit_fit31.npz garm/xmc_suit_crisp31.npz -> xmc_straight.py build/xmc31.glb garm/xmc_suit_crisp31.npz garm/xmc_suit_crisp2_31.npz -> xmc_tex.py garm/xmc_suit_crisp2_31.npz garm/tex -> xmc_shoes.py build/xmc31.glb garm/xmc_shoes_max31.npz inflate=0 len_s=1.15 wid_s=1.08 sole=0.018 -> xmc_dress.py build/xmc31.glb garm/xmc_suit_crisp2_31.npz garm/xmc_shoes_max31.npz build/xmc32.glb
  xmc32 = first dressed build on the male body (7822 tris hidden). CPU posedz similar/cleaner than xmc23. Rendering body set (audit/run32.log). Then: judges (xmc32 vs xmc23), ROM, turntable, head proof on xmc32.

## RESUME (round 3b, current: MPFB male on ITS OWN skeleton; candidate, NOT delivered)
Coordinator 3b (body_refs/REPORT.md): epaulette = inverted pleat ring from fit_body squeezing MPFB onto Jade's r12 skeleton (joints 0.216 m apart);
torso ~5 cm in front of the head/neck. Build the body on MPFB's own Mixamo rig; seam in the lower neck; head proof; ROM; sheet. Garment polish paused.
Also found (round 3, before 3b): shirt shoulders lopsided 2-3 cm in the A-pose = asymmetric shirt WEIGHTS (one-triangle lookups: L .92 vs R .69 Arm);
 fixed in garm/xmc_dress.py (graph-smoothed + mirror-averaged weights, 'wsym=0' to disable) + garm/xmc_symm.py (geometry mirror) -> tilt 13 px -> 6 px.
- male/xmc_male_rig.py: MPFB male + mixamo rig + weights -> male/xmc_rig_c.npz (+_settings.json): macros gender 1, age .5, muscle .50, weight .36,
  asian 1; targets l/r-upperarm-shoulder-muscle-incr .35, measure-shoulder-dist-incr .15.
- male/xmc_rigbody.py r24x1.glb RIG.npz OUT.glb [z0=1.30 z1=1.36 dy dx split=1]: scale (Neck z - floor)/MPFB Neck z = 0.942, xy-shift so the MPFB
  neck tube is centred on Max's neck at the seam (+3.9 cm back, dy -0.008 fwd tweak); seam blend z 1.30-1.36 (+ lateral |x|>7-11 cm pure MPFB);
  weights MPFB (names map 1:1 to the glb skin); body joints moved to MPFB joints; Neck/Head/eyes/HeadTop/Spring_* keep original bits
  (node TRS + IBM float32 bits) -> head skinning bit-identical. split=1: Body primitive keeps only head+band tris inside its ORIGINAL bbox
  (Godot quantises in the surface AABB; growing it = 1-3 level face noise, tested xmc40), rest -> new skinned mesh 'MaxBody' (same skin+material).
- male/xmc_posefix.py OLD.glb NEW.glb IN.json OUT.json: shot pose dicts (written for the T-pose rest) -> new A-pose rest (limbs only; clavicle,
  spine, neck, head R=I). Verified: limb directions identical (0.0 deg) in all ROM shots. audit/body_x42.json, rom_x42.json.
- build/xmc42.glb = candidate body. 3D stack (audit/xmc_align3d.py, mm fwd of chest centre @armpit): ear +7 neck +2 (drawing +5/+5; r24x1 -52/-58).
  audit/xmc_shoulders.py (A-pose): bideltoid 2.06 hh, joints 0.339 m, trapezius 22 deg, neck 0.59 cranium. audit/xmc_inverted.py: rest 0/0 folds (r24x1 56/40).
  Head proof (scored): face pixel-identical (only 12-29 hair-tip px at 1-2 levels); neck below the jaw + chest change by design; CELLS 39/39;
  metric rows that include neck pixels move slightly (mean iou +.0002, lpips -.0001, l1 +.0085, dE +.012; lm <=.08 pp).
- Sheet: audit/xmc42_ba_overlay.jpg (audit/xmc_ba_overlay.py; masks from audit/xmc_stack.py ... _masks.npz). Renders: audit/out/xmc42/{body_x42,rom_x42,orbit}.
- Skeleton differences vs the shared r12 skeleton (for Godot retarget by name): same 62 joint names/order; body joint POSITIONS = MPFB; rest = A-pose
  (arms 46 deg down, forearms bent fwd 55 deg rel. to the old rest, legs 9 deg out); Neck/Head unchanged.
- NEXT: Godot sheet (bodysheet r24x1,xmc31,xmc42,charlie) + shoulder close-ups; report the body milestone; then refit garments onto xmc42
  (garment scripts read meshes[0] Body only -> need Body+MaxBody combined).

## RESUME (round 3c: neck, current) 2026-12-07
Jade: neck abnormally long + shoulders below the turnaround's. Standard practice: head sits ON the body's natural neck; move the body, not the neck.
- male/xmc_rigbody.py new params: attach=1 (align MPFB upper-neck ring z 1.37-1.40 to Max's in x,y,z), s= (fixed scale), dz=, smooth=N (harmonic seam-displacement smoothing; fixed the neck-side folds).
- Rig k = rig h + measure-napetowaist-dist-incr .24 + measure-waisttohip-dist-incr .24 (torso lengthened, no scaling) -> feet on floor.
- build/xmc45.glb = r24x1 + rig k, attach=1 s=0.9418 z0=1.345 z1=1.40 dz=-0.008 smooth=80. Body raised ~3.5 cm.
  chin->shoulder line front 4.5 cm (drawing 4.8, xmc42 7.6); nape->shoulder back 7.3 (drawing 6.3, xmc42 10.4)
  shoulder-top offset (audit/xmc_shtop.py, + = body below drawing): front -0.2/-0.4, back +1.1/+0.9, q34 -1.0/+1.5 (xmc42: +2.8, +4.1, +2.1/+4.5)
  bideltoid 1.95 hh, trap 26, 6.95 hh tall, chin-crotch/crotch-floor .90 (drawing .90). Folds rest 0/1.
  Head proof: face pixels identical above the jaw; CELLS 37/39 (q34_l/r lpips .0604/.0607 vs bar .06): raised shoulders + neck enter the head frames.
- OPEN: seam band under the jaw looks crumpled (texture compressed) + ridge at the back of the neck in profile (audit/xmc45_neck_renders.jpg). Fix next, then trims/refit.
- Sheets: audit/xmc45_ba_overlay.jpg, audit/xmc45_neck_closeup.jpg, audit/xmc45_neck_renders.jpg. Tools: audit/xmc_neck.py (auto, unreliable), audit/xmc_shtop.py.
- Arm check done (no trim: shoulder->wrist 1.98 hh vs drawing 2.0-2.1; overreach was lateral from the shared pose + width).
### 3c update: xmc50 = current candidate (seam fixed)
- Rig m = rig k + measure-neck-circ-decr .6 + neck-scale-horiz-decr .5 (neck 0.59 cranium, shoulders unchanged).
- build/xmc50.glb = r24x1 + rig m, attach=1 s=0.9418 z0=1.31 z1=1.36 dz=-0.008 smooth=600 (harmonic squeeze of Max's neck 1.31-1.36; skin above 1.36 untouched).
- CELLS 39/39, q34 lpips .0538/.0563 (r24x1 .0539/.0565). LPIPS crop = brow..chin+0.06FH, so ANY change under the jaw costs score: keep z1<=1.36.
- Rejected: xmc45/46/47/49 (band up to 1.40 -> under-jaw crumple; UV spatial resample crossed seams / tone steps; z0 1.29-1.30 flattens trapezius; neck-height-incr drops shoulders +2 cm).
- Residue: squeeze ring at neck base (z~1.345-1.36), folds rest 8/2 on neck sides, under collar. Sheets audit/xmc50_ba_overlay.jpg, xmc50_neck_closeup.jpg, xmc50_neck_renders.jpg.
- NEXT: refit garments on xmc50 (T-space plan), judges, turntable, ROM.
### 3c update 2: xmc54 = current candidate (clean open-collar neck)
- Recipe (2 passes): xmc_rigbody.py r24x1.glb male/xmc_rig_m.npz P1.glb attach=1 s=0.9418 z0=1.31 z1=1.36 dz=-0.008 loft=1 smv=1
  -> male/xmc_bodytex.py r24x1.glb P1_maxbody.npz garm/tex/xmc_maxbody_skin.png (ramp + _uv.npz)
  -> xmc_rigbody.py ... build/xmc54.glb (same args) tex=$PWD/garm/tex/xmc_maxbody_skin.png
- loft=1: monotonic neck loft (displacement s(t)*E_ring(angle), slope<=1.2) replaced graph-harmonic smoothing (that lifted verts past the ring -> folds).
- smv=1: every moved triangle -> MaxBody; Body = untouched skin only.
- Max's body below z1.30 is UV-COLLAPSED onto one flat swatch texel -> triangles mixing head-atlas and swatch UVs smeared the atlas = the jagged ring.
  MaxBody now has its own ramp texture (u = angle around neck, v = harmonic blend): head-ring colour by angle -> neck tone (body graded to neck tone).
- Material MUST be named JadeSkinPaint* (viewer.gd picks the paint_skin shader by name prefix; other names -> film_skin = wrong tone).
- CELLS 39/39, head lpips = r24x1 (q34 .0538/.0565). Neck-zone folds: 3 sub-3 mm slivers at the ring. Sheet audit/xmc54_neck_sheet.jpg (audit/neck.json shots).
- Fold audit: xmc_inverted.py takes za=Z (box centre); old xmc42 numbers never covered the neck (box ended z 1.338).
- NOTE: audit/scored.json arm pose is old-T semantics (head proof unaffected); neck/body/rom sets are posefixed per build.
### 3c update 3 (tone, refit, docking)
- xmc55 = xmc54 + body tone = face lit skin (forehead+cheek texels), blend only ~3 cm under the ring (bodytex zlo=1.33).
- Refit plumbing (works): male/xmc_tbody.py BUILD BUILD_maxbody.npz BUILD_T.glb (T-space proxy + _skin.npz + _fb.npz);
  export XMC_FB=build/xmcNNT_fb.npz (garm/xmc_transfer.py + xmc_shoes.py read the build's fit body; default = old xmc_fb_clamp = OLD Max legs/feet -> holes/bare heels);
  chain on the proxy (xmc_straight crotch_z=0.69 knee_z=0.44 for MPFB) -> garm/xmc_dress.py -> male/xmc_redress.py BUILD maxbody skin DRESSED_T OUT (inverse LBS + hidden tris to Body/MaxBody).
  build/xmc56.glb = dressed xmc55 (legs covered, shoes on, CELLS 39/39). Log audit/refit56.log.
- Docking (Jade): xmc_rigbody dock=1 docklam=1000 = translation-only ICP of the body neck tube to the head seam ring:
  ring residual rms 7.5 -> 5.1 mm (mean -4.1 -> +0.8), body shift 13 mm back + 3 mm x; shoulder tops still <=1.2 cm; ear +4 -> +17 mm fwd of chest (drawing +5).
  Tilt ICP (docklam .02) tilts the legs (knee/ankle +26 mm) -> rejected. build/xmc57.glb = docked xmc55 (bare), CELLS 39/39.
  Packs: audit/xmc57_dock_pack.jpg (xmc55 vs xmc57, own), audit/xmc57_neck_jade.jpg (drawing + newest only, Jade rule).
- Jade presentation rule: her sheets = drawing + NEWEST only (no r24x1/old tries); overlays = new outline only.
- OPEN (dressed): collar fails the open-collar check on xmc56 (crumpled stand, leaf flaps out in profile, V narrower than drawing) - audit/xmc56_neck_dressed.jpg. Pre-existing (xmc32 too). Next: rebuild collar in garm/xmc_crisp.py (stand + leaf laid on the new neck, top two buttons open V to sternum), after coordinator picks xmc55 vs xmc57 body.
### 3c update 4: anatomical docking attempt (coordinator: pivot the body neck, taper, feather) -> NOT clean, escalated
- xmc_rigbody loft=2 (per-angle cubic Hermite tube from MPFB base loop to head ring, tangents per-angle surface or axis (axistan=1), tan=,
  Max detail fade below ring, target detail fade above base). build/xmc58.glb (tan .5): WORSE than xmc55 (crumpled base band, throat collapses in profile).
  Axis estimates from slices are unstable (neck not isolated from clavicle/trapezius; MPFB slice axis flips sign with radius).
- Root constraints found: (1) the visible neck between ring and base is MAX topology (band verts), so MPFB's neck tube can't simply be pivoted
  and used; Max's extra 3.5 cm of neck has to be squeezed by index correspondence; (2) head-side tone feather impossible without editing the head
  texture (forbidden) or moving head-textured tris into MaxBody (they'd lose the head atlas detail under the jaw = LPIPS crop).
- Best so far remains xmc55 (loft=1): faint ring/crease front+q34, small back shelf in profile, hard tone stop at the ring.
- male/xmc_build2.sh TAG args... = two-pass build (geometry -> bodytex -> textured). Pack (own): audit/xmc58_vs_xmc55_neck_pack.jpg.
- Redress PAUSED (coordinator). Collar plan approved but must go on the settled neck.
### 3c update 5: non-neck garment work on xmc55 body (neck -> Fable, neck_fable/ xmn*; don't touch)
- build/xmc60.glb = xmc55 + refit: jeans straight (xmc_straight ease_knee .013 ease_thigh .010 hem_scale .92 hem_drop .035 break_amp .010), shoes sole .028,
  yoke_z 1.225; posefix now keeps FEET at the body's own rest angle (old r24x1 foot pitch 29 deg vs MPFB 17 lifted the heels) -> shoe fit rot 0.3 deg, rms 0.5 mm.
  Pose sets audit/body_x60.json / rom_x60.json (feet fix). Judge pack audit/xmc60_judge_full.jpg (renders flank the drawing).
- Open: shoe asset looks melted (puffy slipper, collapsed dark heel from behind; same in xmc32) -> needs a better CC0/CC-BY shoe or a rebuilt sole/heel;
  rolled-cuff ragged bits (shirtfit roll band); shirt back hem bulges over the seat; white stripes brighter than drawing's cream (period OK: 31-38 vs 31-35 mm).
- Collar waits for Fable's neck; then redress onto its candidate with the xmc60 settings (tbody -> chain -> dress -> redress, XMC_FB).
### 3c update 6: library shoes, clean cuffs, straight back hem, cream (xmc61 = xmc55 body; neck untouched)
- SHOES: "Shoes" by Poly by Google, CC-BY 3.0, https://poly.pizza/m/0ASn5OTnrkz (shoe_lib/pp_shoes, CREDIT REQUIRED).
  garm/xmc_libshoe.py BODY_T OUT.npz TEX [len=.27 sole_add=0 clear=.004 its=16]: one shoe of the pair (mirrored for the other foot),
  rigid onto the T-proxy foot, 270 mm, sole ~36 mm under the foot; palette texture repainted cream (no logos in the source).
  dress: shoetex=garm/tex/xmc_shoes_lib_diffuse.png hidefoot=0.065 (the shoe throat is open -> foot hidden inside the footprint).
  Other candidates (shoe_lib/pp_sneakers = high-top, pp_trainer = 474 tris) rejected.
- CUFFS: garm/xmc_cuff.py (after xmc_symm): folded faces dropped, end ring snapped flat, separate roll-band tube (UVs borrowed per column).
- dress: neckline 15 mm hide margin limited to |x|<.15 (T-proxy forearms at z 1.27 had holes below the cuffs); hang=1 straight back hem.
- TEX: cream BGR 198/205/218, blue 203/181/169 (drawing chest cream 220/225/236 at front light ~1.16x).
- Chain: xmc_cuff symm55b -> cuff55; xmc_tex cuff55 yoke_z=1.225; xmc_libshoe; xmc_dress ... shoetex= hidefoot=0.065; redress -> build/xmc61.glb (log audit/refit61.log).
- Head: pixels identical above the shirt (diff starts at row 657 of 1024, shirt only); CELLS 37/39: q34 lpips .068/.076 vs .06 because
  the warmer shirt enters the LPIPS frame (xmc56 .054/.057). Flagged to coordinator.
- Sheet for Jade: audit/xmc61_jade_sheet.jpg (drawing | xmc61, 4 views). ROM audit/out/xmc61/rom_x60.
### 3c update 7: coordinator fixes + redress onto Fable's xmn10 (dressed milestone candidate build/xmc68.glb)
- Adapter male/xmn_adapt.py (xmn maxbody -> idx/V/J/W for xmc_tbody; glb2base/base_idx for xmc_redress hide). tbody takes MaxBody J/W;
  redress hides MaxBody tris by sorted MH-base triples (strip never hidden). Proxy build/xmn10T.glb (+_skin, _fb).
- Shirt: xmc_takein.py (chest/waist/upper sleeve ease k .55 c 7 mm); xmc_lapel.py (open V, before crisp; collar only on the unfolded
  neckline); crisp params gap_deg/leaf_out/leaf_len/tip_len/surf_d; tex: period .029, cream 190/195/206 blue 194/173/161 (BGR),
  grain from 3D per face (sleeve along arm, torso vertical), smoothed over face neighbours, 45-deg bins per UV island; yoke back side only.
  stripe3d (texel->3D) tried and OFF: shirt UVs overlap. Jeans recolour muted (drawing thigh BGR 109/81/52..159/128/101).
- Matte: audit/xmc_look.json = r24x1 look + MaxShirt/MaxJeans/MaxShoes (spec 0, env 0); run_audit.sh honours XMC_LOOK.
  Blown chest texels 3.3 % -> 0.01 %. Delivery viewer needs these 3 look entries (or the matte params).
- Shoes: dress crease normals (shoe_crease=40).
- Chain: garm/xmc_chain64.sh TAG CRISP_ARGS LAPEL_ARGS. xmc68 = "gap_deg=40 leaf_out=0.010 leaf_len=0.022 tip_len=0.012 surf_d=0.05
  leaf_drop_front=0.030" "z_v=1.215". Sets body_x63/rom_x63/neck_x63/turn_x63 (posefix on xmc63 = xmn10 skeleton).
- Head: CELLS 37/39 (q34 lpips .0607/.0724); texture/matte ablation (xmc68c/d) ~no change; narrower V (xmc69) worse (.066/.078).
  Drawing head views show the shirt darker: blue ~BGR 197/172/157 vs render 235/211/200.
- Neck folds (neck_fable/audit/xmn_folds.py): 6 (pre-existing head under chin) in rest + all ROM except guitar (110; guitar on hold).
- Sheets: audit/xmc68_jade_sheet.jpg, xmc68_turntable.jpg, xmc68_rom.jpg; judges judge/j68 (xmc61 vs xmc68, both orders).

- CORRECTION: xmc56 re-scored = 37/39 (q34 .069/.077); bare xmc55/xmn10 = .054/.057. All dressed builds fail q34 so far; best xmc68 .061/.072.
  xmc70 = xmc56-style closed collar on xmn10 (no lapel, crisp defaults) + straighter jeans (STR_ARGS ease_knee .018 ease_thigh .012 hem_scale 1.06): .071/.083.
  Row-hybrid test: rows >= 700 barely matter; cost = collar cloth at the neck sides ~rows 670-700. Testing low stand xmc71 (stand_h .016 neck_z 1.345).
- Guitar delegated to a helper agent (guitar/, tags xmg*). Sneakers wait for dl/sneakers/.
- xmc71 (low stand .016): unmasked 39/39 (= bare .0539/.0565) but reads as a band collar -> rejected (coordinator: keep the drawn collar).
- NEW HEAD PROOF for garment builds (coordinator 12-07): (1) pixel diff vs bare xmn10 scored renders: 0 above the collar line in all 13 shots
  (audit/xmc70_headproof_pixels.json; <=16 edge px below it outside the cloth mask); (2) audit/xmc_score_masked.py + score_masked.sh:
  cloth pixels (flat ID render, look audit/xmc_look_id.json = cloth tinted magenta, mask (B+R)/2-G>60, 3x3 dilate) removed from ren_face_vis.
  xmc70 drawn collar: unmasked 37/39 (.071/.083), MASKED 39/39 (q34 .0508/.0539, front .0377).
  Head drawings head_q34_l/r DO show collar cloth in rows 660-700 (cloth fraction ~ ours) -> no disagreement with body_turn.
- xmc70 = current candidate (drawn collar, straight jeans). Sheet audit/xmc70_jade_sheet.jpg.
### 3c update 8 (12-07 night): coordinator notes on xmc70 + sneakers + guitar -> candidate build/xmc84.glb
- COLLAR (far leaf stood up; back band high): root cause = crisp's `front` weight cos(rs/2)^2 stayed ~.2 at the collar ends (neckline spans
  rel 128-227 deg about the chin-biased neck centre), and leaf rows were stored as (radius, z) so any sideways/forward offset was lost.
  crisp new params: front_mode=1 (front normalised along the collar: 1 at both ends), rows kept in 3D, tip_drop/tip_side/tip_pow
  (points aim at a target on the FRONT panel found by a -y ray; closest-point snapping from inside the torso hit inner faces),
  leaf_off, leaf_smooth (smooth leaf rows along k and down, leaf kept outside the stand), base_smooth, stand_front.
  xmc84 crisp: "front_mode=1 neck_z=1.35 stand_front=0.5 leaf_off=0.008 surf_d=0.008 base_smooth=4 tip_drop=0.055 leaf_smooth=12 tip_pow=5 tip_side=0.03" (lapel none).
  Back band lower/narrower via neck_z 1.35 (was 1.372). CPU collar preview: tools_local/collar_view.py BODY_T OUT.png A.npz [B.npz..].
- JEANS halfway xmc68<->xmc70: STR_ARGS "ease_knee=0.0155 ease_thigh=0.011 hem_scale=0.99 hem_drop=0.035 break_amp=0.008".
- SNEAKERS: "White Sneakers" by Trinh Nguyen, CC-BY-4.0 (dl/sneakers/x, credit in docs/credits_models.md, CREDIT REQUIRED).
  garm/xmc_sk_decimate.py (CPU Blender) 40.7k -> 6k tris -> shoe_lib/sk_white/sk_dec6k.glb; garm/xmc_sk_tex.py: 8k albedo -> 2048,
  red heel stripe / leopard panel / dark prints inpainted (sat>40 or dark), toned cream RGB 214/199/188 keeping scan detail (floor .72)
  -> garm/tex/xmc_shoes_sk_diffuse.png. libshoe new opts: src= single=1 tex= ht_s= (0.85) min_cc= credit=; its=0 (no clearance push:
  it crumpled the toe; the foot is hidden instead). glTF v flipped for raw TEXCOORD. -> garm/xmc_shoes_sk63.npz.
  Chain env: SHOES=garm/xmc_shoes_sk63.npz SHOETEX=garm/tex/xmc_shoes_sk_diffuse.png DRESS_ARGS="shoe_crease=0" HIDEFOOT=0.13 XMC_HIDE_BELOW=0.10
  (redress: MaxBody foot tris whose quad diagonal differs from the glb Body never matched the hide triples -> skin flecks over the laces).
  dress: shoe coverage query limited to points near the shoes (12k-face shoe -> trimesh MemoryError otherwise).
- GUITAR (helper, guitar/NOTES.md): guitar/build/xmg1.glb on xmc70; xmg_append.py BUILD POSE OUT strap=; Rapier strap check settles
  (phys/xmg1_phys_summary.json); 110 neck folds = pre-existing head chin/lip tris entering xmn_folds' fixed box when the head pitches (0 new
  from the pose) -> audit fix, not Fable. xmg2 = xmc84 + guitar.
- audit/xmc_full_audit.sh TAG (body/feet/turn/rom/scored + id render + unmasked/masked cells + audit/xmc_headproof.py pixel proof).
- RESULT xmc84 (commit 129f491): CELLS 39/39 UNMASKED (front .0406, q34 .0539/.0565 = bare xmn10) and masked 39/39; pixel proof 0 diff above
  the collar line in 13/13 shots, <=9 px >8 below it outside the cloth (audit/xmc84_headproof_pixels.json). NOTE: head proof must use
  audit/scored.json (the set the bare xmn10 renders used); scored_x63 posefixes the shoulders -> 1 px neck-edge shift (false 128 diffs).
  Sheets: audit/xmc84_jade_sheet.jpg (drawing | xmc84 + body_guitar + feet), audit/xmc84_rom.jpg. Guitar on xmc84: guitar/build/xmg2.glb.
### 3c update 9 (12-07 late): coordinator round on xmc84 -> candidate build/xmc87.glb + guitar/build/xmg3.glb
- COLLAR root cause found: crisp's neck centre (head verts z 1.36-1.42, chin-biased) sat 2 cm OUTSIDE the front of the neckline ring, so the
  angles folded at the collar ends (crumpled/twisted ends, skin gaps, light inner-stand cloth). crisp centre_mode=1 = centroid of the neckline.
  xmc87 crisp: "front_mode=1 neck_z=1.35 stand_front=0.5 leaf_off=0.008 surf_d=0.008 base_smooth=4 tip_drop=0.055 leaf_smooth=12 tip_pow=5 tip_side=0.03 centre_mode=1".
- SNEAKERS clean: xmc_sk_tex.py clean=1 (low band compressed: smudges gone; mid band 1.2-12 px kept for laces; dark high-pass lines)
  -> garm/tex/xmc_shoes_sk_clean.png; libshoe smooth=8 smooth_zmin=0.3 (Taubin above the sole, welded by position) ht_heel=0.85 -> garm/xmc_shoes_sk85.npz.
- GUITAR xmg3: strap navy (tinted Poly Haven leather, BGR 78/56/40), GuitarMetal decimated 81k -> 6k tris except strings (guitar/xmg_metal_dec.py,
  CPU Blender; env XMG_METAL_TRIS=6000), guitar textures 512 (XMG_TEX=512). Guitar adds 2.8 MB (was ~17 MB): xmg3 71.7 MB = xmc87 68.9 MB
  (r24x1 head alone is 59 MB: hair/lash/eye textures, off-limits) + guitar.
- FOLDS: audit/xmc_folds_rest.py (copy of Fable's xmn_folds.py counting only tris not folded at rest): rom_x63 0 new; body_guitar 2 new (known slivers).
- HEAD xmc87: 39/39 unmasked + masked (.0406/.0539/.0565), pixel proof 0 above collar, <=10 px below (audit/xmc87_headproof_pixels.json).
- JUDGES judge/j87 (xmc70 vs xmc87) and judge/jg3 (xmg3 absolute): see judge/j87/verdicts.md. xmc70 wins 3:1 because the flat collar
  vanishes at body scale ("collarless V / mandarin"). Next: make the lying collar READ - taller visible stand edge, leaf edge shadow/outline,
  buttons on the placket, curved shirttail hem; strap flatter/matte on the shoulder.
- Sheets: audit/xmc87_jade_sheet.jpg (drawing | xmc87 + xmg3 | body_guitar | xmg3 + feet), audit/xmc87_rom.jpg.

## 2026-12-07 round xmc88-90 (coordinator: standing roll, hem, buttons, sneaker decal)
- xmc90 = candidate in progress. Crisp: front_mode=1 surf_d=0.008 base_smooth=4 tip_drop=0.055 leaf_smooth=12 tip_side=0.03 centre_mode=1
  buttons=1 stand_front=0.0 stand_h=0.03 neck_z=1.365 leaf_off=0.012 tip_pow=4 hem_ext=0.03 hem_side=1.3 (hem 0.768, sides lifted)
  TEX_ARGS="collar_edge_mm=2.5 collar_edge_k=0.35" (shade line under leaf edge); SHOETEX=garm/tex/xmc_shoes_sk_decal.png
- New: xmc_crisp buttons (5 cream discs on placket, UV texel block px 2032-2047 painted by xmc_tex button_bgr), hem_side param;
  xmc_cuff keeps button fragments; xmc_tex collar_edge_mm/k; garm/xmc_sk_decal.py (one canonical decal via shoe UVs: grey laces,
  eyelets, darker sole line; mirrored foot shares UVs). xmc88 (stand_front .2) / xmc89 (stand .03) previews; xmc89 settings chosen.
- Guitar helper a36e: measured xmg3 vs drawing - guitar already at drawing height; real gap was the long hem. Approved: keep height,
  LSQ fit (tilt 8->3, x -23 mm), longer webbing strap, hands, honey wood, cream guard, Rapier. Will rebase on xmc90.
- Pending: full audit xmc90 (running), tell helper xmc90, judges j90 (xmc90 vs xmc70 + xmg absolute), sheet, commit, report.
- xmc90 RESULTS: head proof 39/39 unmasked and masked, 0 px above collar (max_px_gt8 35 below collar: taller stand). Folds rom 0 new;
  rom_guitar 0 new folded / 1 new strict. Judges j90: xmc90 beats xmc70 4:0 (buttons, structured collar, sneakers). Remaining: collar
  now a bit tall/stiff "wing" + deep V; back-neck collar artifact at left shoulder; hem curve too subtle (reads straight); sneakers
  scuffed, laces faint; buttons a touch bright/large; shoulder stripe twist.
- xmg4 (helper; guitar/build/xmg4.glb on xmc90): drawing-fit placement (tilt 3, x -23 mm), 50x1.5 mm navy matte webbing strap
  (2-5 mm off shoulder), hands re-solved (scale verified symmetric), colours match drawing (body 92/152/213 vs 90/149/210, guard
  202/224/245 vs 205/222/239). Rapier: strap-only drops 35-50 mm; with XMG_PIN (neck held) best strap 0.94x -> 6.7 mm / 5.2 deg.
  jg4 absolute 5/10 x2 (down from 6): strum arm hangs vertical + mitt-like hand with grey pick blob; fretting hand blocky; left
  sleeve roll ragged at elbow (clothes skinning); strap reads wide slab. See judge/jg4/verdicts.md.
- Sheet: audit/xmc90_jade_sheet.jpg (drawing | xmc90 front+q34; body_guitar | xmg4; feet).

## 2026-12-07 round xmc91-95 (coordinator approved all 6 next-round items + arms/collar/strap/sheet additions)
- xmc95 = candidate (full audit running). Crisp B: front_mode=1 surf_d=0.008 base_smooth=4 leaf_smooth=12 centre_mode=1 stand_front=0.0
  neck_z=1.365 leaf_off=0.012 tip_pow=4 buttons=1 btn_r=0.0042 stand_h=0.02 tip_drop=0.072 tip_side=0.065 hem_ext=0.06 hem_side=1.5 leaf_len=0.034
  DRESS_ARGS="shoe_crease=0 sleeve_slab_x=0.30 zmax=1.31"; SHOETEX=garm/tex/xmc_shoes_sk_decal2.png (sk_tex clean=1 hp_k=.35 mid_k=.3 hp_clip=25
  + decal lace_w=.0028 lace_bgr=150,153,157 eye_bgr=105,108,112 sole_k=.72 sole_band=.0022); TEX_ARGS="collar_edge_mm=2.5 collar_edge_k=0.35 button_bgr=196,208,218"
- xmc_dress: sleeve_slab_x (sleeve verts take arm-slice mean weights -> cuff ring follows skin in guitar pose; fixed left elbow skin gap),
  zmax_front (unused), zmax=1.31 fixed the grey triangle on the neck (hidden neck skin exposed the collar end's inside).
- leaf_len .034 shrank the back-neck skin sliver to a small notch. Guitar helper: xmg5 (arms relaxed, strap 0.94x) on xmc95.
- j95 xmc95 vs xmc90: 2:2 (pure side bias). xmc95 hem read as pointed V, buttons too small -> xmc96 hem_pow=6 hem_ext .04 hem_side 1.6, btn_r .0052.
- xmc97 = xmc96 + bigger fold-over leaf (leaf_len .042 tip_len .046 leaf_out .045): reads as a turned-down collar in torso views.
  Full audit xmc97: unmasked 39/39 done; masked score + head proof NOT done - the background run was killed by the harness for low
  system memory (not a script failure). Re-run audit/xmc_full_audit.sh xmc97 when memory allows, then judges j97 (xmc97 vs xmc90).
- xmc97 full audit re-run (memory OK): 39/39 unmasked + masked, 0 px above collar, max_px_gt8 16. j97 xmc97 vs xmc90: xmc90 3:1 (weak,
  holds in both orders) -> xmc90 stays candidate. Shorter stand read as flatter mandarin; taller stand + upright point reads more collar.
- xmg5 (helper, on xmc97): relaxed arms, plectrum, strap 0.96x settled chain (Rapier 8.0 mm / 4.7 deg with neck held). jg5 6 and 5.5/10
  -> does not beat 6; per coordinator the arm pose goes to Fable. Sheet: audit/xmc97_xmg5_jade_sheet.jpg (matching views side by side).

## 2026-12-08 coordinator: guitar arm pose -> Fable (guitar_fable/, xmgf*); guitar/ frozen. Clothes round xmc98+
- xmc97 full audit re-run: 39/39 + 39/39, head proof 0 above collar. xmg5 rendered (audit/out/xmg5), packs judge/jg5 (not judged: handed to Fable).
- xmc98 = xmc90 collar + sleeve_slab + zmax 1.31 + hem_pow 6 (ext .04 side 1.6) + original buttons.
- Texture: xmc_tex stripe3d_sleeve=1 slx3=.155 slz3=1.20 cuffx3=.36 (3D stripes along the arm on sleeves+cap; angle wrap moved to
  the sleeve underside; cuff faces skipped - they reuse sleeve UVs) -> sleeve-cap chevron gone (xmcs7). jeans_lo_k=0.8 flattens the
  low-frequency fade blotches on the thighs. tools_local/xmc_retex.sh SRC NEW = tex+dress+redress only.
  TEX_ARGS now: "collar_edge_mm=2.5 collar_edge_k=0.35 jeans_lo_k=0.8 stripe3d_sleeve=1 slx3=0.155 slz3=1.20 cuffx3=0.36"
- Collar: helper building a real point collar (library transfer or pattern pieces + Blender cloth) -> garm/xmc_collar_real.py,
  output garm/xmc_suit_cuff_xmcR1.npz; notes tmp_collar/NOTES.md. Then retex -> xmc99, full audit, judges vs xmc90 (count only
  verdicts that hold in both orders), tidy sheet.

## 2026-12-08 real collar integrated: xmc99 (R1) -> xmc105 = CANDIDATE (beats xmc90 3:1, order-robust)
- xmc99 = R1 (garm/xmc_collar_real.py defaults) retexed with the xmc98 chain (SHOES sk85, SHOETEX decal2, DRESS_ARGS "shoe_crease=0
  sleeve_slab_x=0.30 zmax=1.31", HIDEFOOT .13, XMC_HIDE_BELOW .10). MaxShirt material already doubleSided (Godot: cull off). Full audit 39/39+39/39,
  head proof 0 above collar. In Godot the leaf vanished into the stripes (old collar_edge shaded one UV row = only the point tips).
- xmc_tex collar_edge_mask=1: shade by distance to the collar UV island boundary (back centre mirrored). Points: drawing tip-drop/V-depth ~.38,
  R1 ~.2, point_len .085 (xmc100) barely changed, .10 + spread .035 ~.42. Back-corner flick = overlap row kinked at the shoulder seam:
  xmc_collar_real row0_smooth / row0_spread (6.7 -> 4.5 mm; the shirt neckline itself has a 5.8 mm corner there, seam row stays on it).
- xmc105: garm/xmc_collar_real.py garm/xmc_suit_cuff_xmc98.npz garm/xmc_suit_cuff_xmcR6.npz point_len=0.10 point_spread=0.035 row0_smooth=6 row0_spread=40
  then xmc_retex.sh xmcR6 xmc105 with TEX_ARGS="collar_edge_mm=3 collar_edge_k=0.45 collar_edge_mask=1 jeans_lo_k=0.8 stripe3d_sleeve=1 slx3=0.155 slz3=1.20 cuffx3=0.36".
  Clearance (radial ray parity + unsigned distances, never Body normals: xmn10T neck normals wind inward): min body 4.15 mm, leaf >= 3.41 mm off shirt, 0 failing.
- Audit xmc105: 39/39 unmasked + masked, head proof 0 px above collar (max_px_gt8 19 below), ROM folds 0 new (guitar 1 strict, same as xmc90).
- j98R: xmc105 3:1 over xmc90 (judge/j98R/verdicts.md). Open: back view = tall plain stand, leaf barely seen (drawing: low band + leaf);
  points slightly big/stiff; side-view stripe swirl at the shoulder; straight hem; mottled jeans; scuffed sneakers.
- Sheets: audit/xmc105_jade_sheet.jpg (drawing | xmc105 x4 views + collar row), audit/xmc105_rom.jpg.

## 2026-12-08 resume after disk-full crash (new agent): xmc106-108 checked, xmc109-111
- Integrity: build/xmc105-108(.glb, T.glb) all parse (glTF length + BIN chunk consistent). xmc108.glb is BYTE-IDENTICAL to xmc107.glb
  (R9 = R8 + same_side_src skin-anchor fix; those anchors don't reach the GLB) -> xmc108 collar audit = xmc107's (identical renders). Drop xmc108.
- xmc107 (R8: side_w .032, ramp_lin, roll_drop .003, min_deg 15, band_smooth, collar_along stripes, stripe_vtx sleeves): BACK now reads
  low band + leaf with horizontal stripes (drawing-like); narrower classic points. BUT a spike/teeth on the wearer's LEFT front collar end
  near the neck (front + q34). Rest npz collar exactly symmetric -> spike made downstream.
- Root cause: xmc_dress clear_push (Body face normals, which wind inward round the xmn10T neck) dragged the left collar front 8-13 mm
  (GLB mirror-asymmetry 13 mm at x .024). Not Head weights (head2neck alone, xmc109, did not change it).
  Fix: xmc_dress clear_skip_collar=1 (collar verts from collar_grid frozen in clear_push; the collar has its own clearance) -> xmc111 collar
  mirror-asym 13 mm -> 0 (remaining 6-9 mm are sleeves). Also head2neck=1 (cloth Head weight -> Neck; 1106 verts had Head weight).
- Astra ab3 shirt findings adopted as TEXTURE only (different body xmn20, coordinator merges): drawing blue renders BGR 214/191/180,
  cream 220/224/234, blue sat ~41-47 (ours 221/199/189, 212/218/234, sat 37) -> TEX blue=188,166,153 cream=197,200,206.
  Stripe pitch (FFT, per figure height, chest rows .26-.36H): drawing .0203, xmc107 .0203 -> period kept. jeans_lo_k 0.8 -> 1.0 (mottle).
  Not adopted (would need the crisp/fit chain on Astra's body): shoulder slope/cap reshape, collar-opening widths, hem depth.
- xmc110 = xmc109 + colours/jeans; xmc111 = xmc110 + clear_skip_collar (CANDIDATE under test). Env: tools_local/xmc106_env.sh +
  DRESS_ARGS+=" head2neck=1 clear_skip_collar=1", TEX_ARGS+=" blue=188,166,153 cream=197,200,206", jeans_lo_k=1.0; xmc_retex.sh xmcR8 xmc111.
- xmc111 collar renders: spike gone, symmetric; back = low band + leaf with horizontal stripes; small flick at the back shoulder corners remains.
- j111 (judge/j111/verdicts.md): xmc111 beats xmc105 4:0, holds in both orders (readable pointed collar + open V; cleaner bolder stripes).
  Open (shared): straight/short hem (drawing curved shirttail), fitted chest, stiff cuffs, jeans baggy+mottled, sneakers blobby/laces faint,
  shoulder/sleeve stripe warp in side view (stripe_vtx sleeve field chops at the cap).
- Sheet: audit/xmc111_jade_sheet.jpg (drawing | xmc111 x4 views + collar row). Full audit: audit/full_xmc111.log.

## PORTABLE COLLAR (R8 real point collar -> another body/shirt build, e.g. Astra ah10c). Written 12-08 for the merge; merge NOT done.
What the collar is: a separate pattern band (stand) + leaf (fall) strip, sewn onto the shirt's neckline, folded at a roll line,
drape-marched, settled with Blender cloth, symmetrised, cleared; 24 cols x (5 band + fold + 10 leaf) rows = 882 verts, own UV patch.
Scripts (all in this folder; python = work/max_r1/.venv/bin/python, Blender 4.5 at /home/jade/opt/blender-4.5.17-linux-x64/blender, CPU only):
- garm/xmc_collar_real.py IN.npz OUT.npz [k=v] -- builds the collar (Blender stage runs itself headless). R8 args (= xmc111):
  `point_len=0.10 row0_smooth=6 row0_spread=40 band_h=0.024 leaf_w=0.045 side_w=0.032 point_c0=0.70 ramp_lin=1 point_spread=0.015
  roll_drop=0.003 min_deg=15 band_smooth=3` (exact params are stored in OUT.npz['collar_real_params']; xmcR8 log tmp_collar/R8.log).
- garm/xmc_tex.py collar painting: TEX_ARGS `collar_along=1 collar_edge_mm=3 collar_edge_k=0.45 collar_edge_mask=1` (stripes along
  the collar from collar_grid; dark line on the leaf top edge; edge shade by distance to the collar UV island boundary, back centre mirrored).
- garm/xmc_dress.py `clear_skip_collar=1 head2neck=1` (+ zmax=1.31 neck-skin hide limit); male/xmc_redress.py (T-proxy -> A-rest).
- Full chain for OUR line: source tools_local/xmc111_env.sh; tools_local/xmc_retex.sh xmcR8 TAG.
IN.npz contract (what xmc_collar_real reads): X (n,3) Blender-style z-up metres in the BODY's T/rest space (glTF (x,y,z) -> (x,-z,y));
lab (n) garment label per vert (shirt = label with highest mean z); SF (faces, object array of int lists) + SUV (per-face corner UVs, 0..1,
glTF v already flipped as in our npz); collarF (indices of the OLD collar faces to drop; may be empty); any other per-vertex arrays of
length n are extended for the new verts by copying from the nearest old shirt vert on the SAME side (same_side_src=1).
Outputs added: collarF (new), collarUV [x0,y0,ppm,w,h] texel patch, collar_grid [base,nR,K,leaf_root_row], collar_real_info (clearances).
Body: `body=` a glb whose mesh 0 is the bare Body in the SAME pose/space as X (ours: build/xmn10T.glb T-proxy).
Porting to Astra ah10c (MaxShirt 2645 v, MaxBody 10124 v, xmn20 body, A-rest space, no T-proxy npz):
 1. Extract ah10c MaxShirt (+ MaxJeans) -> npz in the contract above in A-REST space; body= a bare ah10c/ab3nm? glb (mesh 0 = Body).
    The collar zone (z > ~1.2) barely differs between T and A rest, so running in A-rest is fine; skip our dress/redress entirely.
    collarF = Astra's two "turned bands" faces (they must go, the new band sits on the bare neckline).
 2. Neckline detection needs: shirt boundary loop with verts z > 1.2, |x| < .12 around the back, and the front opening dropping
    steeply (dz < -dxy) where the collar ends. Check info['neckline_verts'] (~21) and neck_front_ends (x ~ +-0.02, z ~ 1.30 on ours);
    Astra reshaped the opening (front skin 50 px at row 245) -> point_c0 / point_len / point_spread may need re-tuning to her V.
 3. UV patch: collar goes to x 1688-2040, y 12-380 of the 2048 suit atlas. VERIFY that region is free in Astra's shirt atlas
    (image index 36) before painting, or pass a different corner (x0,y0 are hard-coded near line 390 of xmc_collar_real.py).
 4. Skin: Astra's build is final A-rest; give each new collar vert the weights of its nearest old shirt NECKLINE vert on the same
    side (x sign), Head weight moved to Neck (as head2neck). Append with male/xmc_glbappend2.py or patch MaxShirt in place (torso/tools/xmc_glb.py).
 5. Paint: the collar block of xmc_tex.py (collar_along + collar_edge_mask) needs S['collarUV'], S['collar_grid'], collar faces/UVs,
    period (0.029 at our scale, check her stripe pitch 17 px), blue/cream BGR (Astra 183,161,148 / 184,189,198; ours 188,166,153 /
    197,200,206) -> lift that block into a small painter that writes into her atlas.
 6. Gates: head proof (0 px above the collar line, 13 shots), 39/39 unmasked+masked, ROM folds (collar band vs neck in head turns).
Gotchas learned:
 - NEVER use Body face normals near the neck (xmn10T neck normals wind inward): signed-distance pushes drag the collar into spikes
   (xmc107 left-front spike = xmc_dress clear_push). Clearance = radial rays from the neck axis + unsigned distances only.
 - Skin anchors by plain nearest vertex jumped to the other front panel (placket overlap) -> same-side lookup.
 - Cloth Head weights on the collar -> head turns drag the band; move to Neck.
 - Blender 4.5 cloth ignores rest_shape_key; mm-scale collisions are unstable -> sim at x10 scale; gravity-only from a cone crumples.
 - L/R shirt pieces can share UV texels: anything painted per texel must be mirror-symmetric (|x|).
 - A flat leaf vanishes into the stripes at body scale: collar_edge_mask shade + collar_along stripe direction make it read.
 - The collar row0 (overlap on the shirt) kinks at the shoulder seam unless row0_smooth/row0_spread.

## 12-08 coordinator round: stripe tearing at the shoulder/sleeve seam + merge prep
- xmc111 FULL AUDIT (re-run after the gpu_yield livelock fix): 39/39 unmasked + 39/39 masked, head proof 0 px above the collar in 13/13
  (max_px_gt8 36 below it). xmc111 = clean candidate.
- New xmc_tex options (all off by default): stripe_drop=1 (one field: sleeve verts rotated about the shoulder pivot drop_px .165 /
  drop_pz 1.245 down by drop_deg 78, ramped over the cap; phase = |x'| + lateral * front depth, Astra ab3 style), drop_arc=1 (sleeve
  part = arc length round the dropped arm axis), drop_sleeve_only=1 (paint only sleeve texels, torso keeps its grain).
- xmc112 = stripe_drop (projection dead spots = wide blobs on the sleeves, not judged). xmc113 = stripe_drop + drop_arc on torso+sleeves:
  LOST 0:4 to xmc111 (judge/j113: fanning stripes over shoulders/yoke, blank panel at the side seam, wide white placket).
  xmc114 = drop_arc on sleeves only: LOST 0:4 to xmc111 (judge/j114: arched chevron cap stripes, puffy deltoid read).
  Finding: at body scale judges prefer near-vertical straight sleeve stripes even if chopped at the cap; continuous-but-curved loses.
  Next idea (not done): keep the xmc111 sleeve field, fix only the cap by using the dropped-space |x'| projection (straight lines
  along the hanging arm) in a narrow band above the armhole, or move the arm-axis angle seam off the visible cap top.
- CANDIDATE stays xmc111 (sheet audit/xmc111_jade_sheet.jpg). xmc112-114 GLBs kept for reference.
- PORTABLE COLLAR section written above (merge prep; merge not done).

## 12-08 MERGE (xmm*): R8 collar onto Astra ah10c -> merge does NOT win; ah10c stays ahead
Files: merge/ (ah10c.glb, ah10n.glb copies; never edited Astra's folders). Scripts:
- merge/xmm_extract.py AH10C AH10N shirt_in.npz body.npz: Astra MaxShirt main piece (1794 faces, welded per piece) -> collar input;
  her collar piece = the 1008-face component (dropped later); facings/cuffs/buttons kept as she built them. Body = Body+MaxBody+MaxNeckTop.
- garm/xmc_collar_real.py new opts: body_npz=, neck_steep/neck_zmin (Astra's V opens at the neck side: follow the V edge down),
  front_aim (points aimed toward -y instead of radial), lay_k/lay_d/lay_its (lay the leaf onto the shirt, then push out to lay_d),
  fallback_low. xmm8 collar = R8 args (merge/R8_args.txt) minus point_spread, + `neck_steep=99 neck_zmin=1.30 lay_k=1 front_aim=0.5 point_spread=0.035`.
- merge/xmm_insert.py AH10C shirt_in collar OUT [edge_mm=5 edge_k=0.55]: drops Astra's collar faces from the MaxShirt index list, adds
  mesh MaxCollar (skin 0, material 41 'MaxShirt'; weights = 4 nearest neckline-zone shirt verts on the same side, Head->Neck), paints
  the collar patch (x 1688-2040, y 12-380, freed by her collar) into a copy of her atlas, removes her baked collar-point shadow
  strokes (black-hat + Telea inpaint, upper front only) and paints a cast shadow along the new leaf edge.
- merge/xmm_collar_pack.py (collar close-up packs vs the head drawings), merge/xmm_audit.sh (scored_xmn20 head set for Astra's frame).
Results xmm8: neck folds identical to ah10c (rest + 24 ROM; the body is untouched). Pixel check vs ah10c on 13 head shots: first changed
  row 649-711 = the collar line (audit/xmm8_vs_ah10c_rows.json). Cells/masked/id-mask head proof were NOT finished: stopped after the judges ruled the merge out.
Judges: vs ah10c, figure scale ah10c 2:0 (holds in both orders); collar close-up 1:1 (follows the side shown). Vs xmc111, figure scale xmm8 2:0 (holds in both orders); collar 1:1.
Verdict: the merge does not beat ah10c -> ah10c (Astra's own collar) remains the better single Max candidate. Why ours lost: on her
  shirt the V opens at the neck side, so our band ends there and the leaf lies small and flat at figure scale; removing her baked collar
  shadows from the atlas leaves smudges. A real port would need her atlas re-painted without the collar shadows (ab_fabric.paint) and a
  pattern drafted for her neckline.
Sheet: audit/xmm8_jade_sheet.jpg (drawing | xmm8 x4 + collar row). Guitar re-apply notes (if a merged build is ever used): MaxCollar is a
  separate skinned mesh on skin 0 that shares the MaxShirt material, so any pose/re-bake step must carry it. Check the strap against the
  collar corner at the left shoulder, and include MaxCollar in any per-mesh hide or ID lists.

## HANDOFF (12-08, clothes lead ends)
- Canonical Max = Astra's ah10c (work/max_r1/tmp/astra_hair/build/ah10c.glb). No further xmc/xmm rounds.
- Our collar is portable if ever wanted: merge/xmm_extract.py -> garm/xmc_collar_real.py (body_npz, neck_steep/zmin, front_aim, lay_*) ->
  merge/xmm_insert.py adds it as a separate MaxCollar mesh. Before reuse: repaint Astra's texture without her collar shadows, and draft the pattern for her V-neck.
- xmc111 stays the best xmc build only for reference (env: tools_local/xmc111_env.sh).
