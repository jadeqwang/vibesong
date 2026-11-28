# arms_r16: Max/Charlie stray arms + video-game arm rig (--arms v1), 2026-11-26
Brief: diagnose duplicate/rubbery arms on Max/Charlie (r10 cast, trio_r15_v2 ~84.9), fix behind --arms v1 (all else bit-identical),
LOCAL page docs/pages/arms_r16_local/. Work dir engine/out/dev/arms_r16/. No commits, $0.
Coordinator addendum: rig with Mixamo/Unity-humanoid style names (Shoulder/UpperArm/ForeArm/Hand per side), per-bone rigid/weighted
segments exportable to glTF later; note here what export would need (do not build exporter).
## Log
- start: read handoff r15, motion_fix_r15, cast_r10.js.
- SCOPE CHANGE (coordinator): diagnosis only, then STOP. No --arms v1, no review page. (Jade reconsidering a real game engine.)

## Diagnosis (done) -- evidence in engine/out/dev/arms_r16/
Tools: diag.mjs (trio close-up camera stills; --paint colours each r10 part mesh by bone, --hide hides part meshes; painting only works
for the FIRST time per run), grid.py (stills grid), asset_check.py -> asset_check.log (per-part voxel/skin counts of assets/cast_r10/*.bin).
Renders all with --cast r10 --pants v1 --walk mix --phys r15 at 84.9 unless noted (diag/*_crop.png are 2x crops of Max + Charlie).

ROOT CAUSE 1 (main, ASSET): the statue-pose arms are baked into the torso + guitar segments.
- diag/noarms_crop.png / noarms_nog_crop.png: all six arm part meshes (uarm/larm/hand R+L) hidden (and the guitar): Max's torso still
  carries a whole skin hand/forearm at the guitar body + tan statue-guitar pieces; Charlie's torso still has TWO forearm stubs (right chest,
  left side). These stay fixed to the chest while the rigged arms move -> the "extra hand near Max's chest", the stub under Charlie's arm.
- asset_check.log: skin-like exposed voxels outside the arm parts: Max chest 9505 (clusters 2585 / 2501 neck / 2101 / 1168), Max PELVIS
  5181 (one 4773 cluster = the statue's strumming hand at the hip), Max guitar 2910 (1135 at the neck = baked fretting fingers); Charlie
  chest 7742 (4616 cluster at hero-left = left forearm, 2760 = neck), Charlie guitar 679. Arm parts are themselves partly sleeve-only
  (Max uarm 0% skin, larm 41-61%): the forearms were cut short by the segmenter.
- Why: tools/cast_r10/seg/seg.py labels voxels by nearest capsule (torso capsule radii 40/62 voxels vs arm r_la 14 / r_hand 12) on a
  statue whose forearms lie ACROSS the torso / guitar (playing pose); hands are additionally gated to skin colour and to the nearest
  surface; the guitar mask keeps fingers that lie on the neck ("neck stays whole through the fretting fist"). Hunyuan fused the arms to
  the body/guitar, so there is no clean surface between them. Applies to every animation path that uses --cast r10 Max/Charlie:
  diag/noarms_defwalk/ (no --walk) and noarms_keyA/ (--walk keyA) show the same baked pieces (variants_84.9.png).
ROOT CAUSE 2 (ANIMATION, makes it read as a "third arm"): at 84.68-85.32 Charlie's boomerang-hat THROW layer (src/scenes/act3/turn.js
  WL.charlie, HAT[2] = 84.98) takes his right arm (mask shoulderR/elbowR) off the chord layer and cocks it behind his head while the
  guitar stays in playing position and the left hand stays on the neck; the cap is still on his head until 85.02. diag/r15_paint_crop.png:
  it is ONE arm (green/purple/cyan = uarmR/larmR/handR), not a duplicate layer. Same family: Max's ka_fling (85.75-ish) after the last
  chord (seq_grid_b.png 85.80). No double evaluation of arm layers found (hypothesis b rejected: the layers blend into one pose per joint).
ROOT CAUSE 3 (ASSET + RIG, "rubbery"): rigid parts + "plug" balls at shoulder/elbow (export.py rball), arm parts meshed in statue pose and
  bind-rotated, short skin forearm segments with sleeve ends -> skin blobs and no continuous shoulder when the arm leaves the statue pose.
Stills grid: diag/seq_grid_a.png / seq_grid_b.png (82.6-86.1, current r15 trio camera).

## What a game engine would / would not fix
- Would NOT fix causes 1/3: they live in the character assets (Hunyuan fused mesh -> our voxel segmentation). Any engine needs a clean
  rigged mesh: re-generate Max/Charlie in an A/T-pose WITHOUT the guitar (guitar as a separate prop), auto-rig (Mixamo/AccuRig/Meshy rig)
  with standard humanoid bones, weight-skin it. Then two-bone IK grips the guitar prop.
- Would fix / simplify cause 2 only partly: it is an authoring choice (throw while "playing"); a game engine's animation layers + IK make
  it easier to blend (e.g. drop the guitar to the strap during the throw), but someone still has to author that.
- glTF export (for later, if staying in our engine): standard humanoid skeleton (Hips/Spine/Chest/Neck/Head, L/R Shoulder/UpperArm/
  ForeArm/Hand, UpLeg/Leg/Foot/Toe), bind pose (T/A), per-vertex joints+weights (rigid = weight 1), meshes from the voxel grids
  (meshVoxelGrid already gives BufferGeometry), vertex colours, inverse bind matrices from our part bind quats + pivots, guitar as a
  separate node parented to a socket bone; animations as per-bone quaternion tracks sampled from MotionFigure.
STOPPED here per coordinator. No source files changed (only out/dev/arms_r16/* and this checkpoint).
