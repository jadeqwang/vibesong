# native_drop_a2_jade: unit JADE (hair-DOWN Jade glb + canonical hand-held pencils + playthru hand-prop layer). Started 2026-12-02 18:09.
Rules: $0, no commits, no motion_canon*, don't overwrite characters/jade.glb, scratch off /tmp.

## 18:09 start: read checkpoints, handoff round 8, characters README, cfg/jade*.json, memory canon notes.

## 18:25 hair-DOWN glb v1 built: bakeoff/common/characters/jade_down.glb (new file; jade.glb untouched)
- Source of the loose hair: engine/out/review/chars3d_r7/gen3d/raw/ja_mv/hy31_mv4j (an EXISTING Hunyuan3D hair-down Jade from 2026-11-24,
  same outfit family as jade.glb's jp_mv source; $0 now). Master's voxel Jade (86.70 crop) = soft black hair to mid back: matches.
- Tool bakeoff/act3_jade/tools/make_down.py + config bakeoff/act3_jade/jade_down.json (Blender 4.5, ~25 s): opens _work/jade/rig.blend
  (re-export proven byte-identical skeleton to jade.glb), deletes bun (Spring_Bun weight>=0.15) + bun pencil faces + loose remnants,
  closes the bun hole with a sphere patch (own dark material bun_patch), imports the scan, similarity-ICP on face skin (rms 3.8 mm,
  s 1.30), keeps dark hair faces (face box out; below the jaw only what floats >=6 mm clear of the body), length trim z 1.12 (+-1.2 cm
  strand noise), shears the hanging hair to 1.5 cm off her back, sinks the body's old hair radially 4 mm under the graft (smoothed),
  pushes leftovers out, bakes the scan texture to 2048 + matches her hair colour (median 28,28,30). Skin: Head on the scalp, 3 new
  spring chains Spring_HairBack{L,C,R}{1,2} (roots z 1.40 -> 1.27 -> 1.14) for the hanging hair (gaussian-in-x blend, 5 cm Head ramp).
- glbcmp (tools/glbcmp.py): 61 shared joints identical TRS + inverse binds (0 diff); +6 bones; meshes body + hair_down (93k->40k tris).
- Sheets: bakeoff/act3_jade/views/s_g4.png (front/q34/side/back, head crop, head without graft).

## 18:38 pencils + playthru hand-prop layer (first QA pass, headless)
- Pencil: bakeoff/act3_jade/tools/make_pencil.py -> bakeoff/common/props/pencil.glb, ONE model, nodes pencil_blue (blue eraser, 6-wedge
  RAINBOW core) / pencil_pink (pink-orange eraser, GRAPHITE core); yellow hex body, wood cone, ribbed ferrule. Real HB pencil mm
  scaled K=1.3: 234.6 mm long, 9.4 mm across flats (open Jade question: real 1.0 vs stylised; master voxel pencils ~5 cm thick).
- playthru godot/addons/playthru/prop/hand_prop.gd (NEW, generic): character layer type "hand_prop" (1-line marked hook in
  character/character.gd layer match, "# (hand_prop)"). Per prop: glb node rides the hand grip frame; per-window grip spec
  (cap_side thumb|pinky, tilt, roll, depth); grip POSITION fitted into the hollow of the hand closed to a fist template (skinned
  palm + finger vertices: <= soft_m pressed in, max skin within 5 mm, palm contact required); fingers closed joint by joint
  (proximal first) until the skinned segment presses soft_m into the prop; thumb backs off until <= soft_m. Optional "lead":
  in stroke windows the forearm pronates/supinates (split forearm/hand, wrist angle untouched, <= 75 deg) so the tip leads.
  qa_frame(): finger/palm penetration, contact points, wrap angle, wrist flex/dev, speed, tip-lead.
- Fragment bakeoff/act3_jade/jade_cast_fragment.json; merge tool tools/merge_fragment.py; test cast dir bakeoff/act3_jade/cast/ (CAST's
  jade.json + fragment, absolute paths; max/charlie = absolute copies). Right = blue (rainbow), left = pink (graphite), as master
  86.66-87.13 (master 86.60 shows them swapped for a frame range: engine draw_graphite pose swaps geometry; not copied).
- QA godot_native/tools/jade_hand_qa.{gd,tscn} (headless) -> out/qa4.json, tools/qa_sum.py: pen max 3.8 mm (soft 1-4 mm), contact pts
  >= 361, wrap >= 338 deg, wrist flex 9..19 / -13..-4, dev 3..6 / -3..-1 deg; right-hand tip leads all 3 down-strokes
  (86.63/86.87/87.13: speed-weighted cos +0.71/+0.70/+0.62, 100 % of fast frames). Renders pending (GPU lock busy).

## WIRING for CAST (how to switch the act-3 Jade to the hair-down + pencils variant)
- Fragment: bakeoff/act3_jade/jade_cast_fragment.json (paths relative to bakeoff/act3_cast/cast/). Merge into cast/jade.json with
  `.venv/bin/python bakeoff/act3_jade/tools/merge_fragment.py bakeoff/act3_cast/cast/jade.json bakeoff/act3_jade/jade_cast_fragment.json bakeoff/act3_cast/cast/jade.json`
  (idempotent: replaces model, adds springs override HairBack + colliders (Spine2/Spine1/Neck capsules, chains HairBack only),
  surface_exclude hair_down, layers += hand_prop id jade_pencils, replacing an older one). make_cast.py should call it after
  writing jade.json (or keep these fields) so a regenerate does not drop them.
- Needs playthru: prop/hand_prop.gd + 2 marked edits in character/character.gd ("# (hand_prop)" layer type, "# (spring_colliders)").
- Godot test without touching CAST files: --smooth_cast ../act3_jade/cast (absolute-path copies of CAST's three configs + fragment).
- The hand_prop layer must stay LAST in "layers" (after reach / worn_prop that move the hands).

## 19:05 master hand check corrected + grip v2
- RE-READ of the master (back views: her RIGHT = image RIGHT): outside the slash the master has BLUE right / PINK left (voxfig pose()
  default), but during draw_graphite (86.51-87.48, the 3 slashes that carve FIXTURES) it SWAPS the geometry: PINK/GRAPHITE in the
  slashing RIGHT hand, blue left (frames 86.70, 86.867 vs 86.5, 87.567). Smooth cast: no teleporting swap -> fragment now holds PINK
  (graphite) RIGHT + BLUE (rainbow) LEFT for the whole drop (canon: graphite = fixtures). Jade question logged.
- CAST already merges my fragment in make_cast.py (cast/jade.json "_fragment"), so fragment edits flow in on their next regenerate.
- Grip v2: tilt 50 deg (cap up toward the wrist, like the master), fist template [60,70,40], max curl 100, joints that start pressed
  in open first (kept if opening does not clear: fused mitten skin). QA qa9: pen max 4.9 mm right / 4.5 mm left (fused pinky/palm skin;
  target 1-4), contact pts >= 239, wrap >= 328 deg, wrist flex 9..19 / -13..-4, dev 3..6 / -3..-1 deg; right tip leads all 3
  down-strokes (+0.54 / +0.47 / +0.48, 100 % of fast frames). Hair vs torso (qa7, 33 frames): min 3.4 mm, <= 5/150 hair samples within 8 mm.
- springs colliders (playthru character.gd "# (spring_colliders)"): Spine2/Spine1/Neck capsules for the HairBack chains.
- stills jd1 (native world) were unusable: the drop world currently renders giant voxel blocks near the camera (other units' WIP,
  not the cast); re-queued jd2.

## 19:18 renders
- Hand close-up sheet (Godot, playthru layer, t 86.45 / 86.85 / 87.6; palm | back | thumb | pinky + full body):
  bakeoff/act3_jade/shots/h2_sheet.png (tool godot_native/tools/jade_hand_shots.{gd,tscn}, tools/hand_sheet.py). Reads as two fists
  closed round the pencils, eraser caps up by the wrist, tips down out of the pinky side (as the master). Close-up weakness: the
  fused-mitten hand mesh shows thin skin shards at the fist sides and a melted-looking thumb (pre-existing mesh, README known weakness).
- Exported glb contact sheet: bakeoff/act3_jade/views/s_final_glb.png.
- stills jd1/jd2 broken (giant voxel blocks near the camera): stills.sh needs --oracle_map out/oracle_map_drop.json for the drop world
  (render_act3.sh passes it). Re-queued jd3 with it.

## 19:20 DONE (unit JADE)
- stills jd3 (drop world + --oracle_map out/oracle_map_drop.json, smooth cast from ../act3_jade/cast): bakeoff/godot_native/out/jd3/show
  f0003..f0045; master | Godot sheet bakeoff/act3_jade/cmp/all_jd3.png; Jade 3x crops bakeoff/act3_jade/cmp/jade_crops_jd3.png.
  Audit: hair long + loose, soft black, to mid back, NO bun / no bun pencils; both hands hold a yellow pencil through a closed fist,
  cap up by the wrist, tip down (as the master); jacket/pants/straps canon unchanged. At 540p the 9.4 mm pencils read as thin yellow
  sticks and the cap colours barely read (master's voxel pencils are ~5 cm thick) -> scale question for Jade.
- Applied the fragment to bakeoff/act3_cast/cast/jade.json (merge_fragment.py, before-copy act3_jade/out/cast_jade_before_merge.json)
  and 1 marked line in act3_cast/tools/make_cast.py ("# (jade) hair-vs-back capsules": springs_colliders) so regenerates keep it.
- playthru scan.py: 229 files, 0 findings. No commits.
