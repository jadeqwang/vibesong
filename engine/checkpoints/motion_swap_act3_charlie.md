# motion_swap_act3_charlie: Charlie fork of the motion-swap unit (parent log motion_swap_act3.md). Started 09:01 2026-12-03. $0, no commits.
## Log
- 09:04 drop specs built: ms_drop1_charlie (B with HandsInPockets: TR1 arrive @57.0, ID idle, TR1 start @57.6 push-off 87.6, planted at the lip 88.2; throw = R arm from drop_a2 88.02-88.32) and ms_drop2_charlie (ID idle on the plate from 89.0, HiP turn on the spot ~137 deg 89.6-90.5, ID idle to 93.65). take_fit warp guard for tiny displacements was already added by another fork (warp_min) - not mine.
- 09:07 verse-2 specs ms_v2r2a/b_charlie, ms_v2rba/b_charlie; plan_charlie.json (8 segments); pockets tool tools/charlie_pockets.py -> act3_cast/cast/charlie_extra.json. Running qa charlie_1.
- 09:17 qa charlie_2/3: foot_match at dump junctions (slides 26-41 cm -> <= 9 cm), catch arm layer + clear 0.24, duck weight 0.6; pockets QA median 0.7 L / 1.4 R cm. stills cstl_1 running.
- PLAN (specs/plan_charlie.json): drop_a1<-ms_drop1_charlie (85.8) | drop_a2 dump from 88.2 (glide) | ms_drop2 (89.15) | v2_room2<-ms_v2r2a_charlie
  (94.208) | ms_r2_tramp dump v2_room2 from 95.1 (cap step/boing/flight) | ms_v2r2b (95.85) | v2_roomB<-ms_v2rba_charlie (101.0) | ms_v2rbb (106.2).
- GAIT swap vs dump (take level, swap.py reports): drop1 85.8-88.2 130 spm / 0.52 m/s / 0.24 m (dump 203 / 0.58 / 0.17); drop2 plate idle +
  turn: 2 turn steps (dump 267 spm shuffle); v2 cap walk 94.21-95.1 120 / 0.57 / 0.28 (dump 300 / 1.12 / 0.22: a 0.5 m reposition, not a
  run); terrace pockets walk 96.6-99.9 148 / 1.29 / 0.52 (dump 117 / 1.34 / 0.69; HiP FW at rate 1.15 to make the master's 1.4 m/s;
  bar lock 97.55->97.476); gate: stop 99.85, turn on the spot, Neutral FR turning start, 2.3-2.7 m/s through the gate (dump loops back);
  plate step 102.9-103.5 one 0.23 m step (dump 4 shuffles 309 spm; idle spot 0.3 m nearer the plate than the master, hidden by the 101.0
  cut); crossing 106.2-107.2 turning start + Neutral FR 1.15 m/s mean, ~1.4 peak (master sprints 3 m/s: 100STYLE runs can't; end 0.8 m short).
- QA charlie_2 (86.392-107.15): feet PASS 0.74 cm (qa/run), slides > 2 cm 10 of 29 runs, worst 9.4 (88.89-89.65 glide landing ->
  ms_drop2 junction); pops: only pre-existing (97.909 gate-offset snap in the C2 cutaway, 105.275 cap-drop flick) + 2 WARN; angles PASS;
  self arm-torso 0.087 (charlie_3) at 100.76-100.97 (Neutral run arms + dump duck, C4 ladybug close-up on the cap) + 96.08 (catch) +
  105.87 (tip end), short. Pockets (tools/pocket_qa.py, frames fully in): palm-target median 0.69 L / 1.38 R cm (p95 1.5 / 2.0),
  wrist max 45 deg, finger samples outside the denim 0.2 % L / 6.1 % R (worst 2.9 / 1.6 cm).
- 09:55 (wall clock) stills cstl_1 (bakeoff/act3_cast/out/cstl_1_sheet.jpg, 13 frames master | Godot): blocking matches the master in all
  rows; Charlie reads as a person walking (94.5), planted for the cap step (95.1), pockets idle in Room B (102.0), stepping onto the
  plate (103.2), cap trick lean (105.4), crossing run (106.5, frame edge as master). No visible pops / arm-through-body in the sheet.
- DONE. Charlie entries live in bakeoff/act3_cast/cast/motion_sources.json (via tools/qa.sh compose) + cast/charlie_extra.json
  (pockets). Revert: MS_OFF=1 compose.py charlie + tools/charlie_pockets.py --off, then make_cast.
- Files: specs/plan_charlie.json, specs/ms_{drop1,drop2,v2r2a,v2r2b,v2rba,v2rbb}_charlie.json, tools/charlie_pockets.py, tools/pocket_qa.py
  (copy of cast-fix pocket_qa for act3 dumps), tools/takepath.py; swap.py + "foot_match" (additive, spec-keyed).
