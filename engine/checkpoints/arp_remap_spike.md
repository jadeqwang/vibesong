# arp_remap_spike: Auto-Rig Pro Remap vs playthru motion/retarget.py on the smooth glTF cast. $0, no commits. Started 2026-12-03.
Workdir bakeoff/arp_spike/ (tools/, takes/, out/ gitignored, stills/). CPU-only blender -b, no GPU lock, no Godot.

## Log
- read retarget.py header, make_take.py (BVH -> take: Q = BVH global rotations, 100STYLE rest = T-pose), ARP src/auto_rig_remap.py.
  ARP Remap method: per target bone a helper bone parented to the source bone at the TARGET's rest orientation (copy-transforms
  chain) => target world rot = source world delta x target rest, so source rest must be made to match target rest first
  ("Redefine Rest Pose" + "Copy Bone Rest" = damped-track each source bone onto the target bone direction). FK only unless a bone is
  flagged ik (world-location IK, "accurate feet tracking"). Root: one bone "set_as_root" gets location, scaled by arp.auto_scale.
- NOTE Max Proud arm twist 17..157 deg was diagnosed (cast_fix_mc2_max.md) in playthru instrument.gd arm_ik (Godot guitar IK roll from
  the clip's ill-conditioned bend plane), NOT in retarget.py: ARP Remap cannot touch that. Here I compare the retarget output only.
- Source windows (straightest 4 s, inside Frame_Cuts): HandsInPockets_FW f5970-6210 (Charlie), Proud_FW f5220-5460 (Max). Same frames
  both ways: tools/bvh2take_raw.py -> takes/*.json (raw, no warp) -> retarget.py (default flags, glb calibration extras on);
  tools/arp_remap.py (headless ARP: build_bones_list, our map, auto_scale, redefine_rest_pose + copy_bone_rest on limbs, save_pose_rest,
  retarget, Blender glTF export). Gotchas: ARP's auto-detected map for 100STYLE names is garbage (Chest->RightToeBase, LeftHip->LeftHand,
  LeftAnkle->LeftArm); set_as_root's update callback only keeps the item at bones_map_index; glTF import needs scene fps 60 first.
- Map: bakeoff/arp_spike/bonemap_100style_mixamo.json (+ ARP .bmap export bonemap_100style_mixamo.bmap).
- ARP --ikfeet (map ik=True, ik_world, ik_create_constraints on Ankle->Foot): BROKEN on our non-ARP rig: legs locked straight
  (knee ~0 deg) and stretched (gaitlib Lleg 1.6 vs 0.82). Dropped.
- gaitlib (playthru qa) Max Proud: slide_cms src 0.53 / ours 0.00 / ARP 4.22; knee_hs src 4.6 / ours 21.3 / ARP 4.6; trunk_pitch(Hips->Neck)
  src 0.3 / ours 1.4 / ARP 4.7. Charlie HiP: slide 0.70 / 0.00 / 3.51; knee_hs 3.1 / 14.2 / 2.7; foot_pitch_hs 27.4 / 10.5 / 27.6.
- ARP root bug on 100STYLE: BVH Hips rest sits at the floor, ARP adds source hips height on top of the target rest hips => hips at
  1.65 m (feet 0.8 m in the air). GUI fix = Interactive Tweaks root Z offset; done in arp_remap.py as one constant world-Z offset
  (-0.80 Max, -0.75 Charlie) so the lowest toe touches. "Freeze source" (GUI default) crashes headless on 4.5 action slots (NoneType
  .identifier); not needed (source rot = 0).
- glTF export check (tools/gltf_compare.py): after keeping the armature name "Armature" and deleting the source action: same 56/58
  joints, same order, same parents, rest TRS equal to 1e-6, same nodes/meshes/materials/node extras => loads in PlaythruCharacter
  without rewiring. Differences: root glTF extras (charlie playthru_retarget calibration) dropped (harmless for a clip glb; the model glb
  is separate); ARP keys T/R/S on EVERY bone (168 ch vs our 23) incl. fingers + Spring_* (would override finger/spring layers unless
  stripped); armature node gets a 'yp_decal' extra (Ucupaint). Godot first_animation() takes the alphabetically first clip: the BVH
  source action must not be exported (it was, first try).

## Results (4 s, 240 f @60; tools/metrics.py -> out/metrics_*.txt, playthru qa gaitlib -> out/gait_*.txt)
| metric | Max src | Max ours | Max ARP | Charlie src | Charlie ours | Charlie ARP |
|---|---|---|---|---|---|---|
| trunk lean hipmid->neck mean deg | 0.7 | 0.8 | 3.6 | 8.5 | 8.4 | 10.4 |
| head (Head->HeadTop) pitch mean | 25.1 | 21.2 | 24.9 | 20.7 | 6.6 (calib) | 20.4 |
| head vs trunk | 24.4 | 20.3 | 21.3 | 12.2 | -1.8 | 10.0 |
| knee min / mean | 1.8-4.5 / 23-25 | 11.2 / 28-30 | = src | 1.8-2.7 / 21 | 11.2 / 27-29 | = src |
| gaitlib knee at heel strike | 4.6 | 21.3 | 4.6 | 3.1 | 14.2 | 2.7 |
| gaitlib foot pitch at HS | 24.2 | 18.4 | 24.2 | 27.4 | 10.5 | 27.6 |
| gaitlib slide cm/s | 0.53 | 0.00 | 4.22 | 0.70 | 0.00 | 3.51 |
| elbow angle | identical in all three (FK) | | | | | |
| upper-arm twist (local, deg) R | - | -5.3..1.9 | -6.5..0.7 | - | 7.3..10.0 | 1.1..3.9 |
| forearm twist offset vs ours | | | +9 deg const | | | +8 deg const |
ARP = exact FK copy of the actor (knees, foot pitch, head-down), plus the character's own rest trunk lean (+2-3 deg); feet slide
6x the source (root scaled by HEIGHT ratio, not leg ratio; no contact locks). Ours: contacts locked, posture calibrated, but knees
never straighter than 11 deg and the foot is flattened at heel strike (known qa debt). Neither shows any arm-twist pathology
(max step <= 3 deg/frame); Max's 17-157 deg twist lives in Godot arm_ik, not the retarget.
- Stills (Cycles CPU 12 spp, left = ours, right = ARP, side | 3/4): bakeoff/arp_spike/stills/sheet_{max,charlie}_f{030,090,150}.png.
  Visible: ARP Charlie/Max head bowed (actor looks down); otherwise near-identical bodies.

## Verdict: KEEP OURS (hybrid idea: copy ARP's one real win, the unflattened knee/heel-strike foot, into retarget.py; don't adopt ARP)
