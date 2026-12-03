# cast_fix_mc2 MAX sub-unit: Proud right arm + strap. Scratch bakeoff/motion_canon/out/cf_mc2/max/. $0, no commits.
## Log
- 20:49 read bench scripts, playthru instrument.gd (guitar_and_hands, reach/arm_ik, strap ribbon) + strap_surface.gd. bench addons = symlink to playthru.
- 21:05 DIAGNOSIS right arm (evidence): IK'd joint positions Proud vs Heavyset are near identical (elbow flex med 60 vs 56 deg, elbow
  pole dir same, wrist-strum 9-11 cm both; out/cf_mc2/max/arm_stats.py). The difference is the UPPER-ARM ROLL: playthru arm_ik twists the
  upper arm so the CLIP's bend plane (cross(E0-S, W0-E0)) maps onto the IK bend plane. Proud's clip right arm is nearly straight (elbow
  flex med 6.8 deg, p5 2.7; Heavyset 41-63 deg), so its bend normal is ill-conditioned: in the upper-arm frame it swings -122..+12 deg
  (idle stretches ~-110 deg) vs Heavyset 27..43 deg (Blender sampling of anim/*.glb, out/cf_mc2/max/clip_arm.py). => the upper arm is
  rolled ~110-150 deg off in Proud's idle/slow stretches -> candy-wrapped shoulder/deltoid skin (crop tiles show the bloated twisted
  shoulder worst at the idle frames). Not the reach target, not the pole, not a layer leak.
- 21:05 STRAP: mode "ribbon" = Catmull-Rom through 9 guide points (fixed chest/back depths + shoulder joint +7 cm): overshoots into an S
  loop in front of the chin and stands off the back. Plan: new generic strap mode "taut" (bone-bound anchors, extents solved over the
  solve poses, straight free spans with slight sag) in playthru (new file instrument/strap_taut.gd) + opt-in elbow_hinge "auto".
- (times above are approximate; clock was ~20:50 at the diagnosis)
- 20:58 PLAYTHRU CHANGED (shared, coordinator please note): instrument/instrument.gd (+ opt-in `elbow_hinge: "auto"`; + strap mode
  "taut" hook; defaults unchanged) and NEW instrument/strap_taut.gd (PlaythruStrapTaut). Bench: tools/cast_fix/{max_cfg.py (post-make_cfg:
  strap taut + elbow_hinge auto), max_build.sh (build_cand + max_cfg), max_close.py (adds a 'close' front-right 3/4 shot following
  Spine2 to shots_<cand>.json), max_render_close.sh}. Bugs hit: (1) Neck skin (collar) lifted the shoulder arc above the head -> Neck
  dropped from the strap skin bones; (2) setup read joints after the extent solve moved the pose (9 m of travel) -> fixed.
- 20:59 max_proud_fix built + bench + close rendered; close for max_proud (before, current code with defaults = old path) and heavyset.
  Visual: shoulder bloat gone; strap lies flat diagonally across the chest to the left shoulder.
- 21:05 NOTE r_max_proud_fix/bench.mp4 from 20:56 was STALE (pre-Neck-fix strap above the head): re-rendering. Queued on the GPU lock:
  back view (proud_fix), windowed strap qa_gaps dumps (tools/cast_fix/max_qa_gaps.sh) for proud_fix + proud, max_heavyset_fix build +
  bench + close. Own QA script out/cf_mc2/max/qa_max.py (coarse; trust the qa_gaps one). Other units have uncommitted playthru edits
  (reach.gd, runner.gd, retarget.py, take_layer.py): not mine. scan.py: 0 findings.
- 21:20 ROLL evidence (out/cf_mc2/max/roll.py: Kabsch fit of the RightArm-skinned surface points vs the chest, ref heavyset f0):
  proud before roll 17..157 deg (med 74, steps up to 54 deg per 2 frames = pops); proud_fix (auto hinge) 17..40 (med 24, step <=14);
  heavyset -10..20 (med 0.6). Heavyset auto hinge = (0.779,0,0.627) vs Proud's solved (0.989,0,0.145): added optional
  elbow_hinge.axis {"Right": [..]} (rig hinge measured on a well-bent clip) -> max_cfg.py --hinge-right to try matching heavyset.
- 21:20 STRAP QA (windowed qa_gaps, engine-exact sdf): taut v1 (static max-over-poses anchors) strap_pen 2.8 cm med FAIL (before ribbon
  also 2.7 cm FAIL); anchors 1-5 cm proud at the front and -2.5 cm into the back once walking: the IK'd right arm + shoulders deform
  the back beyond the clip solve poses. -> taut FIT (default): per-frame re-fit of each anchor along its ray to the CPU-skinned torso
  samples near it (rolled-ball envelope). Fixed a PackedInt32Array copy bug. Also: taut set up before strap_surface (no double samples).
  r_max_heavyset_fix (bench/close) rendered with taut v1 = STALE, rebuild later.
- 21:25 FINDING (playthru QA, for the coordinator): strap qa_gaps / strap_pen_m ("engine exact", PlaythruStrapSurface.gaps) lags ONE
  FRAME behind the pose (bake_mesh_from_current_skeleton_pose returns the last rendered skin): with the strap points shifted by the
  hips' frame-to-frame motion the walking gaps match the idle ones (0.1-3.3 cm, min -0.3) instead of -2.8..+7 cm. So strap_pen
  FAILs on moving characters (also the old ribbon's 2.7 cm) are largely this lag; strap mode "surface" would also be built on the
  lagged surface while walking. Not fixed here (scope); my numbers use the lag-compensated debug (PLAYTHRU_STRAP_DEBUG=lag).
- 21:25 taut fit tuned (CLEAR 5 mm, RB 8 cm, lateral <= 4.5 cm); building max_proud_fix (auto hinge) + max_proud_fixh (hinge axis
  from heavyset's solved hinge 0.7787,0,0.6274).
- 21:40 HINGE choice: auto (12..30 blend) roll 17..40 med 24; axis+blend 12..30 med 7 but 38 deg steps (toggles clip plane <-> axis);
  axis always (blend 179,180) roll -8..14 med -0.9, max step 14.9 = matches heavyset (-10..20, med 0.6, step 16). FINAL = axis always
  (max_cfg.py defaults: --hinge-right 0.778728,0,0.627361 --hinge-blend 179,180). Rebuilding max_proud_fix + max_heavyset_fix and
  rendering bench + close (+ back for proud_fix) -> out/cf_mc2/max/final.log. (max_proud_fixh = intermediate test, ignore.)
- 22:35 STRAP ribbon twist bug found + fixed: in-place normal smoothing propagated the first row's normal down the whole strap (ribbon
  edge-on across the back, narrow strip in the back view). Removed scratch debug (kept PLAYTHRU_STRAP_DEBUG=1|lag anchor-gap print).
  scan.py 0 findings. Running tools/cast_fix/max_final.sh (rebuild proud_fix + heavyset_fix, bench/close/back renders, qa_gaps + lag
  gaps) -> out/cf_mc2/max/final2.log.
- 23:40 DONE. Final candidates max_proud_fix + max_heavyset_fix (elbow_hinge axis always, strap taut with per-frame fit).
  Roll vs heavyset: proud before 17..157 (med 74, steps 54) -> proud_fix -8..14 (med -0.9, step 15); heavyset -10..20.
  Strap anchors (lag-compensated, engine sdf): min -0.6 cm, med 1.2, p99 3.5 cm (shoulder-top bridge 2-3 cm); jitter p95 2.2 m/s2.
  Clips: out/cf_mc2/max/close_{proud_before,proud_fix,heavyset,heavyset_fix}.mp4, back_{proud_fix,heavyset_fix}.mp4 (hard links);
  bench: out/r_max_proud_fix/bench.mp4, out/r_max_heavyset_fix/bench.mp4. Before untouched: out/r_max_proud/bench.mp4.
  Open: playthru strap qa_gaps one-frame lag (QA bug, not fixed); max_proud_fixh = scratch test, ignore.
