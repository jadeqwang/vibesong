# motion_canon_act3: canonical locomotion sets for the smooth glTF cast, act 3 (86.385-123.35). Agent started 2026-12-02 18:06.
Brief (coordinator): design doc docs/motion_canon_act3.md (per character x beat: natural walk / dance-walk / run / strut, switches,
canonical sets reused across scenes + future MVs, free mocap with licences, beat timing, foot lock/root motion, playthru vs vibesong);
test clips (2-3 candidate walk sets per character, smooth cast, Godot, same camera, 540p; + current dumped-voxel vs recommended over
86.385-88.033); local page docs/pages/motion_canon_local/ (open decisions, abswitch). $0, no commits. Do NOT edit drop builders /
hero appearance code (other agent: bakeoff/godot_native drop A2-A5 + hair/pencils/hand-on-guitar).

## Log
- 18:06 read handoff r8, smooth_cast_act3, motion survey, r14/r15, walk_mix/mocapB/walkref_r12, walk_weight (100STYLE Monk_FW already
  used for Max/Charlie walkreal 82-86; 14 _FW BVHs on disk in engine/out/dev/walk_weight/ref/100style), playthru motion/ (catalog,
  zipget, make_take, retarget, timemap), memory notes. Beat grid analysis/timing.json: act 3 ~146 BPM, beat 0.411 s
  (86.408, 86.819, 87.230 ...); half-time pulse = 73 spm. 100STYLE has per style FW/FR/ID/TR1/SW/BW/BR/SR -> a full per-style set.
- 18:12 survey subagent DONE (engine act-3 blocking per hero/beat): 86.4-107.15 MotionFigures on MotionTrack paths (talos_plan.js
  roomATracksR5 L369 / room2TracksR5 L407 / roomBTracksR5 L442), UAL Walk/Jog/Sprint/Idle loops (track.js L42-48 speeds: stroll 0.9,
  walk 1.3, brisk 1.75, jog 2.8, run 4.6, sprint 7.2 m/s), walk cycles NOT beat-locked, events are. 107.15-123.35 battle.js heroesAt()
  L353-444 = keyed Actor poses flipped on 8ths, no mocap (except k09 flood Jade). Max jogs to amp 87.84-89.0; Charlie runs to lip
  88.0-88.15 then glide; Jade walks to GLAM 88.05-89.5, sprints bridge 92.02; Max sprints after 93.76; verse2: vault/hop/trampoline,
  Max walks brisk playing chord 96.7-100.1, Charlie duck at 'because', Room B carry tripod (first person 103.58-104.80), runs across
  105.75-106.25+. Battle: Charlie steps out/back with 'run' frames, Jade runs 117.3-117.65.
- 18:15 downloaded 100STYLE FW/FR/ID x 10 styles (Elated Strutting Neutral Monk Proud HandsInPockets SwingShoulders Heavyset Skip
  Rushed) via playthru zipget -> ~/.cache/playthru/mocap/100style_r3/ (flat, 92 MB, outside git).
- 18:20 100STYLE capture volume is small: straight runs <= ~2.5 s -> game-style approach instead of long takes: NEW playthru
  motion/loco_compose.py (locomotion SET json: idle/walk/run per style + beat SEQUENCE json -> one take in song time): gait = ONE
  seamless stride auto-found (L strike -> L strike, loop error + straightness + speed), looped with root motion, strikes warped onto
  beats (walk = every 2 beats = 73 spm, run = every beat = 146 spm); idle = stillest source window; synced crossfades (same foot on the
  boundary beat), root-continuous. Neutral: walk 90 spm -> rate 0.82, run 153 spm -> 0.96 (runs fit the beat almost for free).
- 18:25 bench: bakeoff/motion_canon/ (sets/, takes/, anim/, cast/, godot/ = playthru runner project + bench.tscn checker floor,
  tools/{make_cfg.py,build_cand.sh,godotw.sh}). test_neutral on Jade: QA feet WARN 3.9 cm (real walks score 4.6-5), pops 0, angles PASS.
  Render 11.4 s 960x540 in ~11 s (render.sh + flock + godotw --position). Candidates: Jade Elated/Strutting/Neutral, Max Proud/
  Heavyset/Neutral, Charlie HandsInPockets/SwingShoulders/Neutral (seq_demo: idle 1 bar, walk 2, run 2, walk 1, idle 1 at 94.204).
- 18:35 9 candidates built + rendered (out/r_<cand>/bench.mp4, 94.204-105.6 with the song). Gait facts (source strides): Neutral walk
  90 spm 0.93 m/s (rate 0.82 at half-time) / run 153 spm (0.96 on every beat); Strutting 89 / 131; Elated 103 spm 1.7 m/s walk (lunge-y
  at half-time) / run 112 spm loop err 22 deg (worst); Proud 95 / 141; Heavyset 92 / 122; HandsInPockets 91 / 164; SwingShoulders 81 /
  129 (its idle swings an arm out). QA feet worst 3.9-10.7 cm (walk<->run crossfades; real walks score 4.6-6.6), pops 0.
  Look: HandsInPockets hands hover in front of Charlie's thighs (needs pocket IK targets); Charlie's runs lean forward a lot.
- 18:40 recommended sets sets/{jade,max,charlie}_rec.json (Strutting / Proud / HandsInPockets idle+walk + Neutral run). NEW playthru
  motion/take_layer.py (upper body of one take over another, relative to Spine1, eased windows). Drop first stretch:
  drop/seq_<hero>.json (arrive on beat 205/206, idle, Max+Charlie push off 87.85 toward the amp / lip), drop/build_drop.py (compose +
  Jade's slashes layered from the engine dump + retarget + fixed placement = engine hips at 87.5) -> drop/cast/. Frozen copy of the
  current dumped-voxel cast -> drop/cur_cast + drop/cur_anim (hard links). drop/render_drop.sh <tag> <cast> = native drop world, show cam.
  Bench comparison run_drop_{cur,rec}.json (front camera on the checker floor). QA rec: feet <= 5.5 cm, pops 0 FAIL, jade-max overlap
  only at 85.5 (pre-roll, paths cross while walking in).
- 18:55 design doc docs/motion_canon_act3.md written (recs, sources+licences, beat table, root/feet, playthru vs vibesong, effort, questions).
- 19:05 playthru (uncommitted, coordinator commits): motion/loco_compose.py + take_layer.py NEW, README rows, catalog.example.json +23
  100STYLE clips (ID/FR/FW of the 10 styles; sha256; schema OK). tools/scan.py: 226 files, 0 findings. Extra candidates jade_strutting_onbeat
  (walk on every beat) + jade_skip (Skip walk = dance-walk option) + charlie_rec. Page generator tools/make_page.py + page_template.html
  (open-decision cards, one abswitch per card, V/space on the active card). Renders queued behind other agents on the GPU lock.
- 19:10 drop renders: native_main resolves --out / --smooth_cast relative to godot_native (an absolute path got prefixed -> frames landed
  in godot_native/home/...: moved into out/drop_{cur,rec}/show and the stray dir removed). render_drop.sh now passes relative paths.
  out/drop_cur.mp4 + out/drop_rec.mp4 (show cam, 86.4-88.033, 960x540, song). Bench close-up re-shot from front-left 3/4
  (out/rb2_drop_*; first front angle stacked the trio). Waiting on GPU queue for jade_onbeat / jade_skip / rb2.
- 19:30 BUG fixed in take_layer.py: the engine-dump take's Q is relative to ITS rest (voxel rest = arms down), the 100STYLE take's to a
  T-pose -> layered arms came out T-posed. Now per-bone rest correction (swing base-rest dir -> over-rest dir); arm direction of the
  layered Jade = the dump's (cos 0.87-0.89 both). build_drop.py now copies the CURRENT act3_cast appearance (jade_down + pencil hand-prop
  layer from the other agent) with paths re-based, for both drop/cast (canonical) and drop/cur_cast (frozen current motion), so the
  comparison differs only in motion. Note: never `pkill -f` a pattern that is in your own command line (killed my shell twice).
  drop/render_all.sh = the 4 comparison clips (running).
- 20:15 DONE. All clips rendered; page docs/pages/motion_canon_local/index.html (version mc1-2026-12-02, 6 cards: canon approach,
  Jade / Max / Charlie sets, walk tempo + dance, drop first stretch cur vs canonical x 2 cameras), media = 16 hard links, JS syntax
  checked (node --check); a headless browser check was not allowed here. Doc section 8 lists the clips.
  Left: pocket IK for Charlie, start/stop clips, CMU sprint, UAL glb->take, groove layer, Godot real-time locomotion controller.
