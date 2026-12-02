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
