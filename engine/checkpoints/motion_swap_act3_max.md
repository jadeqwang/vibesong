# motion_swap_act3_max: MAX fork of the motion-swap unit (parent log motion_swap_act3.md). Started 2026-12-03 09:01. $0, no commits.
## Log
- 09:08 drop spec ms_drop_max (n2 picks reproduced: TR1@40.83 / FW@82.85 / FR@58.78; + FR run, TR1 stop (peak decel 6 m/s2), ID idle, TR1 turnaround -98 -> +10 deg (engine +31), ID idle); Room 2 a/b refined (marks 95.3 w4, 97.0 w4); Room B ms_v2rB_max (FW walk + turning stop, ID idle, FR start 105.45 push-off, FR run). TOOL CHANGES: swap.py segment key profile_space:'source', spec key max_spread; take_fit.py --warp-min 0.3 (skip in-place stretches: fixed a spurious warp that twisted facing 90 deg) + --max-spread (cap residual lengthening per travel stretch, miss left at later marks). Proud run is slow (~2.0-2.3 m/s world) -> Max ends 0.57 m behind the master at 107.15.
- (time ~11:40) QA max_1 (tools/qa.sh, 86.392-107.15, all heroes' plans as composed then): MAX knee flip at 106.0 GONE (before
  RightKnee_hyperext 131 @106.033 FAIL -> after PASS 0.0; no pop near 106). Max pops 12 events, all known/hidden: 94.0 (hard switch
  in the dance insert), 97.9 (gate offset snap, C2 cutaway), 97.017 toe 10.8 cm (hop-off junction, cutaway), 90.06/91.47/92.38 forearm
  (strum strokes, pre-existing), 101.09 hand 12 cm (plug reach blend-in), 88.27 leg 7.9 (run). Feet worst 4.0 cm (89.37-90.0, the turn
  at the amp); slides > 1.5 cm: 94.63 3.9 (lift junction), 96.87 11.3 (hop-off junction, cutaway), 98.68 2.3, 101.0 2.7.
  Self arm-torso 0.136 m @89.48-89.76 (RightForeArm vs Spine, during the plug reach, LZ insert) = NEW vs dump 0.05 -> checking stills.
  Angles: RightElbow_backward 178.6 @91.5 (dump drop had 179 @89.8: pre-existing), LeftKnee_hyperext 140.7 @96.14 (lift crouch QA misread, pre-existing).
  Treadmill (Godot pose, tools/treadmill.py) before -> after: drop 86.8-87.4 203 spm/0.16 m TREADMILL -> B arrival (no bout); A2 run
  88.27-89.04 232 spm/0.42 m/1.64 m/s TREADMILL -> 87.88-89.13 145 spm/0.59 m/1.42 m/s; Room 2 terrace 137/0.47 -> 144/0.42 (Godot
  metric) and take-level 161 spm/0.36 m -> 104 spm/0.49 m; Room B 101.0-102.2 207 spm/0.21 m TREADMILL -> 101.09-101.78 173/0.25 (a
  0.6 m approach: 2 short steps + turning stop, feet match root); run 106.24-107.02 155/1.09 m @2.82 m/s -> 105.53-106.93 129/0.73 @1.56
  (Proud run is slower: ends 0.57 m behind the master's mark at 107.15, max_spread cap 8 %).
- stills mstl_1 queued (drop world_a2 idx 13,43,50,88,133 + v2a 8,29,137,185 + v2b 9,60,147,162,177).
- 09:28 PLUG CONTACTS: the upright Proud body could not reach the low jacks (drop plug tip 17.5 cm, Room B 32 cm; dump 0.9 / 2.4:
  the engine figure crouched 32 / 60 deg). Dump spine layer (take_layer Spine1-3 ref Pelvis) bent him SIDEWAYS (rest twist) -> dropped.
  Fix: swap.py spec key "lean" (NEW, additive): a baked hip-hinge toward a world point (Spine1..3 share the angle, eased window) +
  runtime reach lean caps in v2_cast.py (# (ms), Max only): drop plug 22 -> 30 (50 flipped the arm at the blend-out: 67 cm pop), Room B
  plug 45 -> 60. Room B facing fixed (approach from FW only, turning settle AFTER the plug like the dump; split rB1 walk/idle + rB2
  start/run, rB2 fix_yaw + warp_anchor so the standing facing matches at the 105.3 junction). Result QA max_5: plug tip -> jack 4.3 cm
  @89.69 (drop), 5.5 cm @101.28 (Room B).
- stills mstl_1 drop (world_a2 88.5/89.5/89.75/91.0/92.5): blocking OK, Max upright at the amp in the LZ insert, faces Jade in A3.
- 09:34 FINAL plan_max.json: drop_a1 + drop_a2 -> ms_drop_max (85.8-93.7; from 86.392 / 87.95), v2_room2 -> ms_v2r2a_max
  (94.208), ms_r2_lift = dump v2_room2 (95.3, blend 0.15: hop/ride/hop-off), ms_v2r2b = ms_v2r2b_max (96.95, 0.15: stand, start, walk,
  curve, turning stop, e-test leg layer, start through the gate), v2_roomB -> ms_v2rB1_max (101.0: approach + plug lean + settle + idle),
  ms_v2rB2 = ms_v2rB2_max (105.3, 0.2: push-off + Proud run). QA max_5 (Max): feet worst 4.0 cm, self arm-torso 0.113 m for 0.067 s
  (plug in/out, LZ insert), guitar vs thighs 0.029 PASS, knee flip gone, plugs 4.3 / 5.5 cm. Backups: out/v2_cast.py.pre_ms_max.bak.
