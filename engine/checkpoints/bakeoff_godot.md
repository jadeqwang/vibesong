# bakeoff_godot: capped TEST of Godot 4 for the 3D half (82-86 s trio walk-dance), 2026-11-26

Brief (coordinator): recreate 82-86 trio walk-dance in Godot 4, render, compare vs current / r15_v2. Engine-neutral assets in
bakeoff/common/, Godot project bakeoff/godot/, QA checks bakeoff/qa/, LOCAL page docs/pages/bakeoff_local/ (never publish).
No engine/ source edits. No commits. Disk budget < 10 GB. fal cap $3 (ledger engine/out/review/chars3d_r7/gen3d/raw/ledger.json, tag bakeoff_*).
Reference render: `--cast r10 --fig native --figres 2.5 --pants v1 --walk mix --phys r15` (tools/motion_r15/final.sh, form/final_b.sh).
Coordinator addendum (arms_r16 verdict): stray arms are IN THE ASSETS (r10 Max/Charlie voxels have old arms fused into torso/pelvis/guitar).
=> do NOT rig r10 Max/Charlie meshes; regenerate/clean bodies in a neutral pose WITHOUT guitar, auto-rig on humanoid skeleton, guitar a
separate prop held with two-bone IK. Charlie hat throw (84.68-85.32): hand leaves guitar, throws, comes back (don't copy the cocked pose).

## Shared spec (all agents)
- Units metres, +Y up, glTF conventions (character faces +Z in its own file). Heights: Jade 1.60 m; Max/Charlie from engine ratio (QA dump).
- Skeleton = Mixamo names, no prefix: Hips, Spine, Spine1, Spine2, Neck, Head, HeadTop_End, Left/RightShoulder, Left/RightArm,
  Left/RightForeArm, Left/RightHand (+ optional Mixamo finger bones Left/RightHand{Thumb,Index,Middle,Ring,Pinky}{1,2,3}),
  Left/RightUpLeg, Left/RightLeg, Left/RightFoot, Left/RightToeBase, Left/RightToe_End. Spring chains extra, prefixed Spring_ (e.g.
  Spring_Bun1, Spring_Cap1, Spring_HairBack1, Spring_HemL1). Rest pose any (A-pose preferred); retarget is rest-independent.
- Files: bakeoff/common/characters/<hero>.glb (mesh+skin, no anim), bakeoff/common/props/<guitar>.glb with empties grip_neck,
  grip_body, strum, strap_top, strap_bottom; bakeoff/common/anim/<hero>_<clip>.glb (animation on that hero's skeleton) + timemap json.
- Pose data format "bakeoff-pose-v1" (QA input, written by engine dumper and Godot dumper): see bakeoff/qa/README section in this file
  once the QA agent writes it.

## Log
- start: read handoff r15, motion r14/r15, engine_options, walk_r11/mix/mocapB, arms_r16 (assets are the cause).
- Takes: engine/out/dev/walk_mix/takes/{jade,charlie,max}.json (24 fps, 22 SMPL joints, P = world positions m, Q, contact, segs) + strum.json.
- Engine pose dumps (r15a): engine/out/dev/motion_r15/work/{mix,r15}_<hero>.json via out/dev/motion_r14/work/dump.mjs (joints only).
- DISPLAY=:1 present (Godot can render windowed for Movie Maker), no Xvfb. GPU 3090 free.
- Godot 4.7.2-stable (latest stable, sha512 verified): download ~/opt/godot-dl/godot.zip, binary ~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64.
  Has TwoBoneIK3D / FABRIK3D / CCDIK3D / SpringBoneSimulator3D / LookAtModifier3D / BoneConstraint3D / RetargetModifier3D / Jolt.
  Movie Maker verified: `godot --path P --write-movie out/f.png --fixed-fps 30 --quit-after N` on DISPLAY=:1 (window pops up briefly) -> PNG seq.
- Spawned 3 background agents (assets -> bakeoff/common/characters+props; QA -> bakeoff/qa + bakeoff/common/scene_82_86.json cameras;
  retarget -> bakeoff/common/tools/retarget.py + anim/*.glb + timemap). Each logs under its own "## ... agent" section below.
  I (coordinator of the test) own bakeoff/godot/ + the page.

## assets agent (rigged characters + guitar props), started 2026-11-26
- Plan: Max/Charlie: Codex gpt-image A-pose front (no guitar/strap) from r10 front renders -> fal hy31 pro front ($0.375 each) ->
  Blender 4.5 headless: own Mixamo armature placed from mesh landmarks, heat weights on a voxel-remesh proxy -> data-transfer to the
  textured mesh, cleaned (side lock). Jade: r9 source mesh gen3d/raw/jp_mv/hy31_mv4j_s7/model_glb.glb (arms down) + r10d voxel paint
  projected (pencils/eyes/back), same rig path. Guitars: built in Blender from real dimensions (Strat 990 mm, dreadnought/OM ~1000 mm).
- Dirs: bakeoff/common/{characters,props,tools,_raw (fal downloads, untrusted),_work (intermediates)}.

## retarget agent
- Scope: bakeoff/common/tools/{retarget.py,timemap.py,standin.py}, bakeoff/common/anim/. Never touches engine/ src, bakeoff/qa, other agents' files.
- Timing decision: REPRODUCE walkMix r15 (not pose matching): beatWarp knots rebuilt in Python from mix_rig.json strikes + analysis/timing.json
  beat grid + tA from the r15b log (out/dev/motion_r15/clips/show_r15_v2.log: jade/max tA 82.044, charlie 82.456), physWarp15 for Jade
  (flight take [2.0417,2.5417] -> song [83.952,84.352], crouch knot 1.8333@83.782, absorb 2.625@84.472). Validate vs the log's beat list.
- Retarget method: direct per-bone solve in numpy inside Blender (no constraints): bone world rot = G_smpl(f) * S_b * R_b(rest), S_b = minimal
  swing char-rest-dir -> SMPL T-pose dir (frame alignment for Hips); twist comes from GVHMR's global quats Q (xyzw). Hips translation from the
  hip midpoint scaled by leg ratio s; then analytic two-bone leg IK (FK knee as pole, no stretch) to the scaled ankle targets, contacts ->
  ankle locked + foot/toe flat (smooth ramps). Blender is Z-up: take (x,y,z) -> (x,-z,y).

## QA agent
- start (QA): read r14/r15/arms_r16 + dump.mjs/trio.mjs/sep.mjs/metrics.py. Plan: bakeoff/qa/tools/dump_engine.mjs (one puppeteer pass per config,
  all 3 heroes, joint matrixWorld @120 Hz, mesh matrices + skinned pants verts + cams @30 fps; trio cam emulates trio.mjs's __sm smoothing
  INCLUDING the --mblur 8 / shutter 0.33 call sequence used for the trio_*.mp4 clips) -> tools/convert_engine.py (engine u -> m at
  UPM 44.375 = 71/1.6 as r14 eng_ana, Mixamo names, synth Spine1/2, Shoulder, Head, HeadTop_End, Toe_End) -> bakeoff-pose-v1 -> check.py.
- Codex gpt-image hit 429 usage limit -> fal nano-banana/edit A-pose from r10 front renders ($0.039 x2, _raw/bakeoff_img/<h>_apose_nb)
  -> fal hy31 pro front ($0.375 x2, _raw/bakeoff_3d/<h>_hy31/model_glb.glb). Spend so far $0.828. Tools: tools/fal_call.py, render_views.py, sheet.py.
- (retarget) timemap.py DONE: bakeoff/common/anim/timemap_{jade,max,charlie}.json reproduce the r15b log exactly (beats list, Jade takeoff 83.952 /
  landing 84.352, spin arms 84.44-85.28, tauEnd 5.18/5.19/4.65). Stand-in: tools/standin.py -> _work/retarget/standin.glb (1.6 m A-pose, random rolls).
- retarget.py v1 on stand-in (take time): no stretch, 0 knee-back frames, elbow bend err p95 <0.5 deg, ankle 7.5 cm in contact (= rest), foot locks
  added (takes slide ~30-37 cm/s inside their contact flags!) -> contact slide med 0 / p90 4-7 cm/s, hips drop <= 6.5 cm. Sheets _work/retarget/sheet_*_r2.png OK.
- (retarget) song-time clips + Jade jump plan (port of root15 vertical: push from 30 cm-deep still crouch 83.782, ballistic 9.81 flight 83.952->84.352,
  absorb 84.472, hop 84.612-84.763; airborne ankles follow the re-planned hips). T-pose 1.8 m stand-in with other rolls gives the same motion
  (rest-independent). GODOT CHECK (scratch project, Godot 4.7.2 headless): anim glb imports as AnimationPlayer, tracks "Armature/Skeleton3D:Hips"
  etc. = same paths as the character glb; library played on the CHARACTER's own AnimationPlayer gives the same bone globals as Blender (exact).
- USAGE: bakeoff/common/tools/bake_anims.sh [hero..] (needs characters/<hero>.glb; CHAR_<hero>=path OUTDIR=dir for stand-ins) ->
  anim/<clip>.glb (take time 24 fps) + anim/<clip>_song.glb (60 fps, t0 = song 81.4) + .report.json; sheets _work/retarget/sheets/.
  Stand-in outputs: _work/retarget/standin_out/. Single: blender -b --python tools/retarget.py -- --char C --take T --out O [--timemap TM --song].
- Known: before tA (jade/max 82.044, charlie 82.456) the song clip HOLDS take frame 0 (Jade's frame 0 is mid-swing): Godot should blend in from
  its own walk at tA over 0.3 s like the engine. Charlie's take left (fretting) hand hangs at hip (take data) -> guitar IK must place it.
  Engine r15 stride factor S / heading to end marks / Max-Charlie leg-swing scaling NOT baked (values in timemap engine_r15_root).
- (QA) raw dumps OK: bakeoff/qa/tools/dump_engine.sh -> dumps/raw_{current,r15_v2}.json.gz (4.5 MB each, ~30 s per config incl. 35 s page init).
  convert: `.venv/bin/python bakeoff/qa/tools/convert_engine.py dumps/raw_X.json.gz dumps/X.pose.json --config X [--scene bakeoff/common/scene_82_86.json]`.
  Found: engine vertex colours are LINEAR (x AO) -> converter writes sRGB. Max's baked pelvis hand / guitar fingers are statue skin (204,164,122)
  while his rigged hands are pale (248,215,190): skin test must use hand + head/neck skin refs, not hands only.
- (retarget) max.glb arrived 16:08: auto-rig spine is crooked (Spine2 joint 12 cm forward, Head behind Neck) -> per-bone direction match bent the
  torso ~20-45 deg. FIX: spine/neck/head use ONE shared torso frame (SMPL pelvis->neck + left vs char Hips->Neck + left), keeping the rig's own
  rest bends. Upright now. anim/max_walkstrum{,_song}.glb baked (22 MB each: glb copy incl. mesh+skin). FOR THE CHARACTER AGENT: max.glb has
  39 verts (shirt hem) weighted to `neutral_bone` (outside the Hips tree, never animated) -> long spikes back toward the origin once the
  root travels (see _work/retarget/maxbig.png). Fix in the character (reweight to Hips/Spine), not in the anim.
- (QA) check.py working (3-4 s per file). Validated: mix pelvis pops Max 82.82/83.18/83.60/84.42/85.65 (13-17 cm), Jade 86.07 17 cm, r15 0;
  Jade jump g_com 4.61 mix (r14 4.34 with eng_ana COM) vs 9.75 r15 (r15b metrics 9.75); stray skin clusters flagged both configs (Max hip
  hand 0.33-0.38 m, Charlie chest forearm 0.16-0.20 m). Findings beyond r14: Charlie R forearm through chest 83.158-83.175 (elbow bent
  backward 173 deg), fretting wrists 113 (Max) / 144 (Charlie) deg, Jade small skin blobs at both hips (possible stray hand bits, WARN),
  all three overlap 81.6-82.9 in both configs. Cut at 86.385 (act3.drop) auto-detected; official reports use --to 86.38.
- (QA) scene json: bakeoff/common/scene_82_86.json written from r15_v2 (+ current cameras under cameras_by_config).
- (QA) DONE. Spec: bakeoff/qa/README.md. One command: bakeoff/qa/run_engine.sh [--no-dump] (dump ~1 min, convert+check ~15 s).
  Reports bakeoff/qa/out/{current,r15_v2}.{md,json} (window to 86.38, before the act3.drop cut), out/compare.md. Disk: dumps 60 MB.

### bakeoff-pose-v1 (short; full spec bakeoff/qa/README.md)
- JSON (.json or .json.gz); any array inline (nested lists, null = NaN) or {"$npz": key} into the sidecar named by top-level "npz".
- metres, +Y up, right-handed, song-seconds; same world frame as bakeoff/common/scene_82_86.json (engine world / 44.375, ground y 0).
- top: format "bakeoff-pose-v1", source, config, ground_y, cuts[], characters{}, props{}, cameras{}.
- character: joints [Mixamo names, no prefix; required Hips Spine Spine2 Neck Head + L/R Arm ForeArm Hand UpLeg Leg Foot ToeBase;
  recommended Spine1 HeadTop_End L/R Shoulder HandMiddle1 Toe_End; extras Spring_*], parents [], t [T] (120 Hz please), pos [T][J][3] world
  (null row = absent), height_m, radii{bone: m} optional, surface{labels[P] owning bone, colors[P][3] sRGB uint8, t[S] (30 fps ok),
  pos[S][P][3] world, null = hidden} (2-5k skinned points, >= 100 per hand, fixed subset).
- prop: kind, owner, t, visible[T], points{names, pos[T][K][3]} (guitar: grip_neck grip_body strum strap_top strap_bottom body_bottom
  body_top headstock_end), capsules[{name,a,b,radius}], grips{"LeftHand":["grip_neck"],"RightHand":["strum","grip_body"]}, surface.
- camera: t, pos, quat (x,y,z,w; looks down local -Z, +Y up), fov_y_deg (vertical), aspect, near, far.
- checks: `.venv/bin/python bakeoff/qa/check.py file.pose.json [--to 86.38] --out bakeoff/qa/out/name`; compare: `check.py --compare a.json b.json`.
- 2026-11-26 rig pipeline works for Max (characters/max.glb): tools/prep.py (scale/centre/decimate 120k -> _work/<h>/prep.blend) ->
  tools/rig.py tools/cfg/<h>.json (rough landmarks per hero refined to mesh slice centres; fingers from hand PCA; heat weights on a
  6 mm voxel-remesh proxy at x20 scale, data-transfer to mesh; arm = voxel-connected component (4 mm, dense face samples) below a cut
  plane across the upper arm, minus a separating cylinder (arm axis - 4.2 cm) in the fused upper-arm zone; arm verts lose all non-arm
  weights past the cut, others lose arm weights; faces bridging arm/body below the cut are deleted (fused Hunyuan contact) ->
  no strands; spring regions by mask exprs; 3 Laplacian passes; top-4 normalised) -> tools/check.py contact sheet.
  Lessons: heat fails at metre scale (scale x20); vertex-only occupancy is too sparse after decimation (use face samples).
- (me) QA agent DONE (report: bakeoff/qa/README.md, out/compare.md; run_engine.sh). Godot project started: bakeoff/godot/{project.godot,
  scripts/main.gd (args --cam show|trio --from --to --dump; set from scene_82_86.json; camera keyed from json)}. Next: scripts/hero.gd
  (glb runtime load, AnimationTree song clip + pre-tA in-place loop, root Procrustes fit to engine hips path, TwoBoneIK3D feet/hands,
  SpringBoneSimulator3D, CharacterBody3D jump for Jade), scripts/dumper.gd (bakeoff-pose-v1 with surface samples).
- (retarget) 16:27 REAL CHARACTERS BAKED (jade/max/charlie.glb of 16:24-16:26): anim/{jade_walkjump,max_walkstrum,charlie_walkstrum}{,_song}.glb
  + .report.json. QA all clips: stretch 0, knee-back 0, ankle in contact = rest flat height (9-10 cm), contact slide p90 <= 6 cm/s (take clips),
  0 (song clips); hips drop <= 6 cm; Jade song toe min -1.4 cm (one swing frame). scale s jade 0.946 max 0.964 charlie 0.878. Sheets
  _work/retarget/sheets/{jade,max,charlie}_both|song_*.png look right (crouch, tuck, landing, spins; guitarist arms in playing carriage).
  Godot 4.7.2 headless check on the real jade.glb + jade_walkjump_song.glb: plays, bone globals as expected.
  neutral_bone-weighted verts (spikes once the root travels): jade 30, max 12, charlie 0 -> character agent should reweight.
  Re-run after any character change: bakeoff/common/tools/bake_anims.sh [hero..] (~1 min/hero).
- assets DONE (16:40): characters/{jade,max,charlie}.glb (+check/<h>_contact.png, README.txt), props/{strat,acoustic}.glb
  (+props/check/guitars.png). Heights jade 1.600 / max 1.6257 / charlie 1.5936; 56-61 joints incl. 30 finger bones + Spring_*.
  Jade = r9 source mesh (arms-down rest, approved face) + texfix_jade.py (r10d canon paint projected into the texture) + rebuilt
  pencils; an A-pose Jade regen (_raw/bakeoff_3d/jade_hy31) was rejected (face lost likeness). No neutral_bone (zero-weight
  fallback to nearest spine bone in rig.py); verified by tools/verify_glb.py. Ran tools/bake_anims.sh jade max charlie after export.
  Guitar frame: neck +X (headstock +X), top/strings +Z, bass side +Y, origin body centre; empties grip_neck, grip_body, strum,
  strap_top, strap_bottom, body_bottom, body_top, headstock_end (identity rotation).
  fal spend (ledger tag bakeoff_img/bakeoff_3d): 3 x nano-banana $0.117 + 3 x hy31 $1.125 = $1.242. Disk bakeoff/common ~0.7 GB.
- (me) retarget agent DONE (anim/*_song.glb 60 fps t0 81.4; take clips 24 fps; timemaps). Godot scene WORKS: scripts/hero.gd (GLTFDocument runtime
  load, AnimationTree blend tree loop->song with TimeSeek nodes in MANUAL mode, rigid yaw+translation fit to engine hips path (dev Max 0.51 m,
  Charlie 0.20, Jade 0.06: Max's engine stride S 0.42 not reproduced on purpose), TwoBoneIK3D legs (ground clamp + contact lock) and arms
  (guitar grips; Charlie hat-throw IK path 84.68-85.32), SpringBoneSimulator3D on Spring_* chains, Jade flight CharacterBody3D gravity),
  scripts/dumper.gd (bakeoff-pose-v1 with CPU-skinned surface samples). GDScript gotcha: avoid `:=` on Variant values (parse errors).
  Render: bakeoff/godot/render.sh <tag> -> out/<tag>/{show,trio}.mp4 + godot.pose.json (headless 120 Hz). First test sheet out/sheet_t2.png OK.
- (me) DONE 16:45. Assets agent DONE (fal $1.242 total for the test; characters/{jade,max,charlie}.glb, props/{strat,acoustic}.glb, neutral_bone fixed,
  anims rebaked). Godot v2 render (fixes: pre-tA loop no longer wraps at tA -> pops 0; landing hand-back blend) = bakeoff/godot/out/v2/{show,trio}.mp4,
  pixel pass variant out/v2pix (--look pixel). QA: bakeoff/qa/out/godot_v2.md, compare3.md (current | r15_v2 | godot). Godot: pops 0/0/0,
  angles PASS, self-pen 0, Jade g_com 11.3 (g_hips 9.81), physics landing 84.350 vs bar 84.352.
- Page docs/pages/bakeoff_local/index.html (LOCAL; make_page.py; VER 2026-11-26bk1; clips {show,trio}_{cur,r15v2,godot,godotpix}_v1.mp4).
- Verdict: cleaner motion mostly from the new skinned assets + retarget (engine-neutral; three.js could use them); look does not match voxel world.
