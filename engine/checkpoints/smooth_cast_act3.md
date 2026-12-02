# smooth_cast_act3: the band on the SMOOTH glTF cast after the drop (86.385-123.35), Godot. Agent started 2026-12-02 ~17:10.
Decision (Jade, 2026-12-02): after 86.385 Jade/Max/Charlie = the smooth glTF cast Godot uses before 86.385 (bakeoff/common/characters/*.glb),
not the master's r10 voxel figures. `--drop_heroes oracle` (voxel replay) stays the interim/default until this lands.

## SURVEY (17:25)
### glTF cast today, 81.367-86.385
- Motion source = GVHMR SMPL-22 takes (engine/out/dev/walk_mix/takes/<hero>.json: P world pos, Q global quats, rest, contact flags) ->
  bakeoff/common/tools/retarget.py (= playthru motion/retarget.py, numpy-only without --render) -> anim/<clip>{,_song}.glb (song time via
  timemap_<hero>.json). Engine (core/heromodels/cast_gltf.js, ?gltf=v7) and Godot (bakeoff/godot*/scripts/hero.gd, native copy in
  bakeoff/godot_native/scripts/hero.gd; playthru PlaythruCharacter in bakeoff/godot2/cast/*.json) both PLAY those baked clips + their own
  runtime layers: root = rigid 2D fit of the clip hips onto the engine hips path (scene_82_86.json, world = engine units / 44.375, no
  rotation), v8 feet (--feet blend: blended engage/release, contact-median lock height, soft reach, drift cap), springs (Spring_* chains),
  guitar strap + hand IK / fret hold, Jade's ballistic flight, Charlie's hat throw.
- heroes_engine_82_86.json (tools/heroes_engine_table.py from the engine qa dump bakeoff/qa/dumps/raw_r15_v2.json.gz) = only the engine
  hips/hand/head/strum table for beam origins; not the cast motion.
- QA: tools/qa_v8.py -> bakeoff/qa/check.py on a bakeoff-pose-v1 dump (pose_dumper.gd / native_pose_dump.gd): d_pops, c_feet (slide, sinks), gravity.
### voxel figures after 86.385 (engine)
- cast=r10 -> heromodels/cast_r10.js buildR10Figure: joints body(pelvis)->chest->head(+spring parts bun/cap/hairBack/hairTop),
  chest->shoulder/elbow/wrist/hand R/L, root->legs->hip/knee/ankle/toe R/L. NOT SMPL-22 (no spine2/3, neck, collars; rest = arms down,
  faces +x). root.userData.F = F (F.J joints, F.model.r10.vname). No face rig (setFace no-op). Jade's pencils are baked into her bun.
- MotionFigure.apply (figure.js): mocap Pose (11 local quats, UAL clips) -> layers (keyed voxfig poses / clips: draw_graphite, throw,
  parachute, chord, sustain, interact) -> split rig -> life (breath, weight shift) -> look-at -> root -> foot locks + leg IK + pelvis drop ->
  hand IK (contacts.js press/hold/carry/onJoint/place, guitar playGuitar47) -> springs. Then drop_r5 adds slashPose/slashSettle, Charlie's
  glide y/roll, cap lift. => the only complete source is the FINAL joint world matrices after the frame (F.J matrixWorld).
- Scenes: drop_r5 (86.385-94.204: MotionFigures; heroes small in A1/A1F/A3, absent 91.335-92.975, dance.s1 video 93.0-94.23);
  verse2_r5 (94.204-107.15: MotionFigures; Room 2 vault/poke/trampoline/lift hop; Room B plug/tripod carry+hold/cap place; first person
  102.77-104.80); stage/rap = battle.js (107.15-123.35: world Actor voxel figures, keyed procedural poses only, no mocap/IK/springs; k09
  flood 117.5-121.6 swaps in a MotionFigure Jade with a giant pencil); card05 = video insert (no 3D heroes).
- Existing dumper: bakeoff/qa/tools/dump_engine.mjs (120 Hz F.J matrixWorld of the first visible figure per hero + guitar frame) ->
  convert_engine.py (bakeoff-pose-v1).

## ROUTE (17:30): (b') engine final-skeleton dump -> take -> retarget (bake) -> Godot plays the clip with its own feet/springs/guitar layers
- Not (a) "drive the glTF rig in the engine with the same motion sources": the motion is ~10 procedural layers deep per scene (IK presses,
  slash poses, glide), re-implementing them on a new rig = per-scene work, and the engine's headless glTF loading is broken past 86.385.
- Dump the evaluated voxel skeleton (every layer baked in), convert to a SMPL-22 take (rest = the voxel rest pivots, Q = joint world rot
  relative to rest, made-up spine/neck/collar joints), retarget with the existing retarget.py in WORLD placement (xz kept, heights scaled
  about the ground), play in Godot through the same hero runtime (feet blend, springs, guitar). Hand-object contacts: hand IK in Godot to
  the engine's dumped hand/prop points (hard-shots: hands drive, objects supported), per shot, only where a hand touches something.

## BUILD log (clock times = machine clock)
- 17:00 bakeoff/act3_cast/ (new): tools/dump_skel.mjs (engine, headless, post.render stubbed: 120 Hz F.J world matrices of the first
  VISIBLE r10 figure per hero + guitar holder + per-variant rest pivots / soles; 1.7 s of song in ~2 s) -> skel/drop_a1.json (86.3917-88.05).
  Proportions (world): voxel leg length jade 0.698 m, charlie 0.691, max 0.622; glTF retarget scale s = 1.053 / 0.989 / 1.208.
  Guitars in the engine: Max strat in front (hanging, not played in A1/A1F); Charlie's acoustic in front until 86.700 then SNAPS onto his
  back at 86.708 (walkMix slung getter, clk <= 86.7) - visible in A1 (cut 86.819) in the master too.
  Engine source glitches found: Jade's slash poses switch up to 97 deg in 1/120 s (head 36 cm/step at 86.783: keyed slashPose snaps);
  Max's left knee flips 177 deg / 45 cm at 88.025 (leg IK flip as he starts running, last A1F frames).
- tools/r10_skel.py (dump -> playthru-skel-v1), r10_smpl_map.json (r10 -> SMPL-22 map data).
- playthru (generic): motion/skel2take.py NEW (any rig's evaluated joint world matrices + a map file -> playthru-take-v1; contacts from
  sole points; --max-deg-s despike = local Gaussian smoothing where a joint turns faster than a body can); motion/retarget.py
  --place world [--world_ground]: take already in the target world (x/z kept, heights scaled by s about the ground);
  instrument.gd "carry" windows (mode slung: instrument on the back, hands = clip, eased in/out, clearance solved off the skinned torso).
- tools/make_cast.py -> cast/{jade,max,charlie}.json (playthru-character-v1, placement none, feet_ik blend, springs; Max strat front +
  both hands free; Charlie acoustic front in A1, carry slung from the A1->A1F cut 86.819) + cast/tm_drop_a1_<hero>.json (contacts).
- godot_native/tools/act3_cast_dump.{gd,tscn}: headless 120 Hz bakeoff-pose-v1 dump of the cast -> playthru qa/run.py.
- tools/build_seg.sh <seg> [tag] = the whole chain. QA (out/act3_cast/qa_*.md):
  sc1 (no despike): feet slide charlie 0.38 / jade 3.02 (WARN) / max 0.07 cm; pops jade FAIL 3 (right hand 38 cm, slash snaps), max FAIL 1
  (left leg 88.034, engine knee flip); slung guitar torso_pen 7.5 cm.  sc2: carry clearance solve -> torso_pen PASS.
  sc3 (DESPIKE 1000 deg/s, sigma 0.03): pops PASS 0 / 0 / 0, feet 0.34 / 3.01 WARN / 0.05 cm, no sinks, hover 0.
  Open in QA: arms of the free hands pass through the front-hanging guitars (Max forearm 2.3 cm, thigh 5 cm; Charlie in A1 hand 8.8 cm).
- 17:25 native_main.gd (# (smooth), 4 small marked additions): --drop_heroes smooth builds the playthru cast from --smooth_cast DIR
  (default ../act3_cast/cast) under hero_parent, hero look + hero mask (incl. k8 pair-grade bit) like the bake-off cast, visible + posed
  from DROP_T0 only; the bake-off cast and the r10 replay are hidden (existing rules). Default stays oracle.
- stills sm1 (0,6,12,20,35,45; drop world, native all + bhv): blocking matches the master (same world paths; Jade / Charlie / Max
  order and spacing, A1F Jade left of the amp, Charlie's acoustic on his back). Heroes look washed out / pale vs the master's saturated
  voxel heroes: the half-2 k8 look on hero materials (the r10 oracle replay in out/act3a_drop shows the same paleness) -> look owner.
  Master shows Charlie's acoustic slung through A1 too -> carry window from the drop (make_cast.py). QA sc4: feet 0.34 / 3.01 WARN /
  0.05 cm, pops 0 / 0 / 0, Charlie guitar torso / thighs PASS; Max: forearm 2.4 cm + thigh 5.5 cm into the hanging strat (WARN).
  Pre-existing (same in 82-86 pt_godot_v8): a geometry "detached pts" FAIL on all three glbs.
- dance.s1 (93.0-94.233) is a paper-style AI video insert (dance_inserts.js): no 3D heroes, nothing to do. card05 likewise.

## PLAN + EFFORT for the rest (agent-days, $0: no paid mocap needed)
Chain per segment = dump_skel (seconds) -> tools/build_seg.sh (1 min) -> per-shot prop/contact work in Godot -> stills + QA -> clip.
Generic gaps to build once (playthru): (1) segments joined in time (several clips per hero: config clip list or one long dump per
scene),
(2) hand-held prop layer (prop follows a hand grip frame; two-hand holds; hard-shots: hand drives, object supported, grip from a solved
fret-hold-like pose), (3) hand IK to world contact points from the dump (plug into the amp jack, poke the housing, press), (4) variable
ground (Room A deck vs plate / lip / Room 2 terrace: per-foot ground from the dump's sole heights instead of one ground_y),
(5) carry <-> play switches for the guitars (Max: front-hanging -> playing at the amp; Charlie: slung -> played in Room B?).
- act3.drop rest 88.05-94.204 (A2 glide: Charlie throw + parachute on his hat (hatless hair swap, cap = canopy prop), landing on the
  plate; Max to the amp, plug-in hand IK + cable, chord / sustain / re-hit strums (instrument play windows + fret hold); Jade bridge run;
  A4 heroes absent; A5 crossing): ~1.5 d.
- verse2 94.204-107.15 (Room 2: vault jump, Jade's pencil poke, Charlie's cap throw + trampoline bounce (feet on the cap), Max's lift
  hop; Room B: plug-in, tripod carry + two-hand hold, spare cap placed on the plate, hat tip; first person 102.77-104.80 = Jade's own
  hands + tripod as viewmodel): ~2.5-3 d.
- stage / rap / battle 107.15-123.35 (world Actor figures, keyed procedural poses (idle / sing / sustain / throw / shield / pull / jump /
  chord), no mocap, no foot IK: dumpable the same way (root.userData.F), but snappy keyed poses read robotic on smooth bodies; sing
  sections want mocap-like acting (subtext + one shift); k09 flood Jade with the giant pencil in both hands): ~3 d.
- Integration (render_act3 / render_clip ranges, review page, QA gate per segment): ~1 d.  TOTAL ~8-9 agent-days.
- 17:16 clip sm2 (drop frames 0:50 = 86.4-88.033, A1 + A1F, preroll 6, --drop_heroes smooth, native all + bhv, v8 preset):
  bakeoff/godot_native/out/sm2/drop_a1_smooth.mp4 (+ song) and drop_a1_master_vs_smooth.mp4 (master left | smooth right). 0 script errors.
  Stills / sheets: out/sm1/cmp/c{0,6,12,20,35,45}.png (master | smooth). playthru tools/scan.py: 0 findings.
## DECISIONS for Jade (recommendations)
1. Jade's in-hand pencils: the master's voxel Jade holds two pencils (slash, later the poke and the flood's giant pencil); the glTF Jade
   has none (only the bun pencils). Rec: one canonical pencil model (her canon colours) held by a hand-grip layer (hard-shots).
2. Charlie's acoustic slung on his back from the drop (as the master; the cut at 86.385 hides the change). Rec: yes (built).
3. Max's strat hangs in front while he walks; his thigh / forearm clip it (QA 5.5 / 2.4 cm). Rec: right hand resting on the body while
   walking (hand-on-object layer), or slung to his side until he plays at the amp.
4. Engine motion glitches inherited (Jade's slash pose snaps up to 12,000 deg/s, Max's knee flip at 88.025) are smoothed by the despike
   (1000 deg/s, 30 ms): the slash is a hair softer than the master. Rec: accept.
5. Stage / rap / battle heroes are keyed procedural poses (robot-like on smooth bodies). Rec: keep their timing/blocking, layer free
   mocap (catalogued 100STYLE / CMU, $0) for idles and singing (subtext + one shift); no paid mocap.
Coordinator (not Jade): heroes read washed out under the half-2 k8 look (also the r10 replay in out/act3a_drop) vs the master's
saturated heroes -> look owner.
