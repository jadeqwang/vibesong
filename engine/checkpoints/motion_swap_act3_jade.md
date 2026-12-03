# motion_swap_act3_jade: JADE fork of the motion-swap unit (drop + verse 2, 85.8-107.2). Started 2026-12-03 10:40. $0, no commits.
## Log
- 10:45 paths (tools/path.py): drop A2 dump = turn 88.0-88.4 then RUN 2.7 m/s to GLAM (15.33,-0.17) by 89.5; bridge paint run 92.0-93.0
  at up to 5.3 m/s (4.3 m). 100STYLE peaks: Elated_FR 2.44 / Skip_FR 2.69 m/s source (x0.849 = ~2.1-2.3 world) -> the paint run cannot
  match the dump; drop paint + cross camera follow the ENGINE track (drop_bhv.gd hero('jade')) -> she lags them (card).
- specs: ms_drop_jade (85.8-90.1: n2 segments verbatim with profile_space 'source' -> identical picks TR1@17.30 / ID@15.43; turning start,
  Elated run to GLAM, stop; slash arms layered from drop_a1, clear 0.26, gaze slab -> GLAM), ms_drop2_jade (89.8-93.6, joined in the
  LZ-insert hide: idle (glance at Max), Skip push-off 91.2 (0.8 s before the 92.02 hit), Skip run, painting R arm from drop_a2 w 0.8;
  arc marks = the dump path SHAPE at the capture's own pace), ms_v2r2_jade (95.0-101.05 after the dump vault: Elated FR turning stop +
  steer 55 deg to face the cog at 0.32 m, planted poke, turning start, Elated walk, turning stop at the gate, idle), ms_v2rb_jade
  (101.0-107.25: idle + nod (dump Neck/Head), FP carry-walk, stop facing the tripod, settle turn, push-off 105.5, Elated run).
- TOOL CHANGES (additive): swap.py mark type {"t","arc_from","w","k"} (point on the dump hip path at the capture's arc length);
  swap.py "warp_anchor" -> take_fit.py --warp-anchor (no turn/stretch at the first mark: junction with a dump clip there).
  (profile_space 'source' was added concurrently by another fork; I use it.) v2_cast.py (# (ms), Jade only): MS_POKE {lean 80, knee
  dip 0.10 m body offset over the poke; plant lean 45 + dip 0.08}, FP piecewise eye-track offsets from cast/v2_fp_offset.json
  "windows" (MS_OFF=1 -> old constant). v2_fp_offset.py: skip None (hidden) frames, window to 104.57. NEW motion_swap/tools/fp_track.py.
- QA jade_6 (86.392-107.15): feet slide 1.16 cm PASS (runtime), pops 4 (96.60 R hand 15 cm at the reach release just before the C2 cut;
  103.79 hips = FP eye-track offset step, FP hidden body), angles WARN Spine_bend 69.5 (FP). v2_feet: worst 32.7 cm at 103.62 + hover
  53 cm 103.80 = FP offset windows (legs out of frame); sink -7.0 cm at 96.18 (poke dip).
  Contacts: poke tip 11.4 cm from target (10.7 cm high) [before 5.3] = REGRESSION: upright Elated idle + reach lean (proportional, not
  capped) cannot get the tip 0.41 m above the terrace; tried dip 0.16 (9.5 cm, feet sink 8 cm), dump arm+spine layer (13 cm).
  Tripod carry R med 0.0 (max 3.4) [before 7.2], L med 13.7 [8.9]; plant R 8.6 [4.8], L 23.8 [1.2].
