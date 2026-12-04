# free_mocap_charlie (fork, round 2) 2026-12-03
- 16:20 start: cap throw/bounce/catch (R2) + glide landing
- 16:31 cap: splice.py (CMU 49_02 jump on dump xz/ground, flight 95.30-95.65 on dump ballistic) + 141_10 toss arms; catch = separate fm_catch seg (141_10 @3.2s) 95.68; armik.py aims R arm at ms2 palm (iterated vs headless dump). glide: CMU 82_02 landing 88.78->ms_drop2 89.45. cast_fm2_charlie built
- 16:37 catch IK: release 94.97 2.9 cm / catch 95.8 9.8 cm palm vs current palm; renders queued (fm2c_cap_new/now, fm2c_glide_new/now)
- 17:49 cap render done: free_mocap/render/fm2_charlie_cap.mp4 (+ _slow quarter speed). Read: real deep squat + tucked jump + crouched landing; catch mostly framed out in both. glide renders queued (GPU lock)
- 17:50 found L foot sliding 18 cm at the 96.12 junction into ms_v2r2b (planted elsewhere); fixed by leg IK foot-match (armik --chain Hip,Knee,Ankle --at 96.1) -> cast_fm2_charlie2: landing slide L 3.6 / R 1.3 cm (now 0.1 / 5.3); release 2.9, catch 9.9 cm. Re-render fm2c_cap_new2 queued
- 19:01 DONE. render/fm2_charlie_cap.mp4 (from cast_fm2_charlie2), fm2_charlie_glide.mp4 (+ _slow), page/cards_fm2_charlie.json. Sources: specs/fm2/motion_sources_charlie.json (cast_fm2_charlie2 = final; cast_fm2_charlie = glide render + pre-footmatch cap). Tools: splice.py, take_xfade.py, armik.py; build loop out/fm2_ik_iter.sh
