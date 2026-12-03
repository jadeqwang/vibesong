# cast_fix_mc2: cast-fix unit (Jade Elated hand "voxel thorns" + Jade whole-character pass; Max Proud right arm + strap; Charlie upright
# + real hands-in-pockets). Page docs/pages/motion_canon_local mc2. $0, no commits. Started 2026-12-02 ~20:40.
Scratch: bakeoff/motion_canon/out/cf_mc2/ (gitignored). Tools: bakeoff/motion_canon/tools/cast_fix/.

## Log
- 20:45 read docs (motion_canon_act3, handoff r8, native_drop_a2_jade, characters README, memory, decisions).
- 20:55 Jade Elated thorns diagnosed (bench uses jade.glb): NOT skin-weight stretch (no hand vert mixes hand + non-arm weights; worst
  edge growth near hands < 2 cm). Close renders (Blender, anim/jade_elated.glb) show (a) radiating FAN of thin 'patch' triangles on
  both palms/finger sides = fill_cuts.py hole caps where the hands were cut off the cargo pockets (Right: 116 of 128 sliver tris near
  the hand are 'patch'), crumpling into spikes when the wrist flexes; (b) tiny loose shards/specks around the hands (dozens of small
  disconnected components near each hand). Elated lifts the hands to the face so they are seen.
- 21:00 coordinator scope add (drop3 answers): graphite RIGHT / blue LEFT whole drop, size 1.3x; a normal hand with a drummer grip,
  separate fingers; clean sleeve cuff; whole-Jade spike pass both models; hair-down eyes glitch check; drop clip 86.4-92.967
  (REUSE=bhv2 ./render_act3.sh <tag>).
- 21:05 delegated: Max (Proud right arm + strap) -> sub-unit, log engine/checkpoints/cast_fix_mc2_max.md; Charlie (upright + real
  pockets) -> sub-unit, log engine/checkpoints/cast_fix_mc2_charlie.md. I keep Jade + page.
- 21:10-22:00 Jade HANDS: the fused mitten can't make a drummer grip -> NEW bakeoff/common/tools/hand_graft.py (+ mh_hand_src.py):
  real hands with separate fingers from the MakeHuman CC0 base mesh (MPFB2 2.0.18 in Blender 4.5, offline; source blend
  common/_work/mh_hand/mh_body.blend, young adult female, game_engine rig). Similarity fit (wrist + 5 finger bases + thumb2) then
  each MH finger segment re-aimed onto Jade's finger joints (numpy LBS), one common scale for both hands (0.674); joined into the body
  mesh with renamed weights (hand_l->LeftHand, index_01_l->LeftHandIndex1, lowerarm_l->LeftForeArm), wrist stump 2.8 cm into the cuff,
  capped. Old hand removed: cuff hem found by vertex density (band = sparse tube, skin = dense), faces bisected on that plane (clean
  straight hem, weights/UVs interpolated), everything distal deleted; pants fabric that was weighted to the old hand (the pocket
  contact) re-weighted to the nearest leg-only vertex, verts bridging it to the arm deleted; any face mixing arm- and leg-dominant
  verts deleted; loose verts/edges + small shards near the hands deleted. Skeleton untouched. Materials hand_skin (median old-hand
  texel, sRGB->linear) + hand_nails (old fingertip colour). Iterations hg1..hg10 in bakeoff/motion_canon/out/cf_mc2/hg (scratch),
  close renders out/cf_mc2/hr/. Lessons: fill-cut 'patch' faces have no UVs (treat as neutral colour); shadowed sleeve texels read
  as 'navy' at b-r>0.02 (use 0.06).
- 22:30 hem fixed (bisect cut verts inherited a deleted vertex's id -> jagged; now clean straight cuffs, hem cut where the low-poly
  band meets the dense wrist skin); sleeve verts' Hand weight -> ForeArm (cuff sheets stretched to the hand on wrist flex).
- EYES (hair-down + bun models): the face-side lock springs Spring_HairL1/R1 weighted the outer eye corners/brows (133+33 verts
  y<-0.04, w up to 0.89: dark eye texels matched the lock mask) -> eyes/lids moved with the swinging locks. reweight_boxes moves them
  to Head. Plus the scan's jagged eyelash/lid shards: Taubin smooth_boxes over both eye regions (852 verts, rest geometry only).
  Config common/tools/cfg/jade_hands.json.
- Drummer grip: playthru prop/hand_prop.gd NEW option thumb_mode "along" (thumb along the prop to its tip, pad on its side; grid
  search flex x opposition, no penetration > soft, distal gap <= thumb_gap_m). Backup of the pre-change file in out/cf_mc2/.
  Grip spec: cap_side pinky (eraser out of the heel of the hand), tip out between thumb and index, tilt 30-45 deg.
- 23:00 texture padding: NEW common/tools/tex_pad.py (+ hand_graft cfg pad_texture_px 16): the body atlas had no padding round its
  UV islands (30 % of 4096^2 empty) -> mipmapped seam bleeding = dark/white specks that flicker round the eyes in motion. Fill = nearest
  island texel, 16 px. Patch fans beautified (edge flips only; 1162 edges). Grip variants A-F (out/cf_mc2/gs_*/sheet.png): pencil
  diagonal across the palm, eraser out of the heel (pinky side), tip between thumb and index; thumb search still tends to splay.
- 23:40 CHARLIE sub-unit DONE (log cast_fix_mc2_charlie.md). Hunch = skeleton Hips joint 10 cm forward of the hip joints -> his
  Hips->Neck axis leans back 9.8 deg in rest, retarget aligned it to the actor's upright axis -> whole trunk tipped ~10 deg forward;
  plus 100STYLE neck flexion (+20 deg head-down for everyone). SHARED CHANGE: charlie.glb root extras playthru_retarget
  {torso_base hipmid, rest_pitch_deg Neck 8 Head 12} (binary byte-identical; backup charlie.glb.pre_upright.bak), playthru
  retarget.py reads it (--calib). Walk lean 10.9 -> 2.1 deg (actor 1.7), neck-head 29.6 -> 7.1. Real pockets: reach.gd target space
  "skin". Clips out/r_charlie_up_{neutral,proud,pockets}/bench.mp4. NOTE for natural-motion unit: its candidates already used it.
- 00:10 INSTALLED (SHARED CHANGE for every unit using Jade): common/characters/jade.glb + jade_down.glb rebuilt by hand_graft.py with
  cfg common/tools/cfg/jade_hands.json (backups *.glb.pre_cf_hands.bak; blends _work/jade/rig_cf_hands.blend, rig_down_cf_hands.blend).
  glbcmp: 61/67 joints, TRS + inverse binds identical (0 diff) -> existing anims play unchanged. Rebuild:
  blender -b -P common/tools/hand_graft.py -- _work/jade/rig.blend <out.blend> characters/jade.glb common/tools/cfg/jade_hands.json
  (same with rig_down.blend -> jade_down.glb). Fragment act3_jade/jade_cast_fragment.json: drummer grip (cap_side pinky, tilt 40,
  fist [35,55,45], thumb_mode along, gap 6 mm), lead forearm_share 0.25; merged into act3_cast/cast/jade.json (before-copies in
  out/cf_mc2/). Drop render running: REUSE=bhv2 ./render_act3.sh cf_jade1. Bench: jade_elated_fix (+ "hands" close shot).
  Page generator tools/make_page_mc2.py (merges natural/page_card).
- 00:40 renders DONE: drop with fixed Jade bakeoff/godot_native/out/cf_jade1/act3.mp4 (81.4-92.967, 11.6 s; render 1785 s);
  bench out/r_jade_elated_fix/{bench,hands}.mp4, before close out/r_jade_elated_hands/hands.mp4 (old model via hard link
  out/cf_mc2/hg/jade_before_cf.glb). QA jade_elated_fix: self PASS 0/0, pops 0, angles PASS, feet FAIL 10.7 cm (same as mc1 Elated:
  walk<->run crossfade). Grip solve (bench): contact pts index 160-166, pen <= 2 mm. Drop 3x crops out/cf_mc2/drop/crops.png.
  Page docs/pages/motion_canon_local mc2-2026-12-02 built (6 open cards; Max card added when its sub-unit reports).
  Known residual: inner-sleeve fill patches near the right cuff show as faint translucent sheets when the forearm twists (lead) and as
  starburst shading on the puffy sleeves when the arms lift (scan geometry); not fixed this round.
- 01:30 MAX sub-unit DONE (log cast_fix_mc2_max.md): Proud's near-straight clip right arm -> ill-conditioned bend plane -> arm_ik
  twisted the upper arm 17..157 deg; playthru instrument.gd opt-in elbow_hinge (fixed rig axis) -> -8..14 (Heavyset -10..20). Strap:
  new playthru instrument/strap_taut.gd ("taut": over the left shoulder, across the back, per-frame skin fit, 1.2 % sag). Open:
  PlaythruStrapSurface.gaps runs one frame late (false 3 cm penetration while walking). Page rebuilt with the Max card:
  docs/pages/motion_canon_local mc2-2026-12-02, 7 open cards (jade_fix, jade_elated, max, charlie, natural_drop, pushoff, tempo2),
  decided mc1 + drop3 behind the toggle, abswitch, ?v= cache-busters, versioned media names. playthru scan.py 0 findings. DONE.
