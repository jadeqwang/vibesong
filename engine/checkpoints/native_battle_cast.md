# native_battle_cast: unit CAST of the native_battle port (smooth band, s160-s356 = 112.4667-119.0). Started 2026-12-03 14:20.
Parent log: engine/checkpoints/native_battle.md. Template: native_stage_cast.md. Output cast: bakeoff/act3_cast/cast_bt1 (CAST_OUT). $0, no commits.

## 14:20 start
- Read COMMON_BRIEF, native_stage_cast.md, motion_swap_act3.md, make_cast.py, st_cast.py, groove.gd, character.gd ref_range.
- Canonical motion sources = cast/motion_sources.json (cast_ms2 built from it; cast/*.json == cast_ms2/*.json byte-identical).
- Dump queued: skel/bt.json 112.40-119.05 (log out/bt/dump_bt.log).

## 14:16 STOPPED on coordinator order (battle direction undecided: dance-battle brief). Final state:
- EXISTS (new files only, nothing references them; make_cast.py default SEGS does not include 'bt'):
  skel/bt.json (engine dump 112.40-119.05 @120 Hz, 799 samples, log out/bt/dump_bt.log), skel/bt.skel.json, takes/bt_{jade,max,charlie}.json,
  anim/bt_{jade,max,charlie}.glb (built with CONTH=0.05 tools/build_seg.sh bt; 2 cm finds almost no contacts).
- Dump findings: every move is an airborne glide (no contacts): Charlie 113.49-113.69 (T2->PARTY 1.04 m), 115.29-115.55 (PARTY->T4
  1.62 m), 116.69-117.13 (T4->PARTY->CFRONT hop, 3.3 m zig-zag), 117.55-117.86 (CFRONT->PARTY 1.73 m); Jade + Max STEP 117.29-117.66
  (1.58 / 1.74 m, 4-5 m/s); Jade leap 118.42-118.73 = k09 MotionTrack jump onto the disc (same rig, vname jade_down). Charlie caps:
  variant charlie_nohat 112.95-113.35 and 117.125-117.5; his acoustic goes slung->front (playing) at 118.6 (cut s342 = 118.533).
- Plan drafted (not built): Charlie = one canonical swap 111.95-119.05 (Neutral ID/FR, marks at T2/PARTY/T4/CFRONT, run T4->CFRONT
  straight, arms from the dump as layers for throw 112.8-113.15 / pull+throw 115.68-116.3 / shield 117.12-117.5 / hats 118.24-118.6,
  needs a merged ref take st_t1+bt); Jade + Max local swaps 117.0-118.3 / 117.0-119.05 (Elated / Proud FR) joined with foot_match;
  cap worn_prop off/held/external windows for the throws; Max strum windows EH / run ring / 8ths from 118.52; Charlie plays 118.52+.
- playthru: feet_ik.ref_ranges (per-range ankle refs) was written then REVERTED (character.gd restored byte-for-byte to the
  coordinator's groove version); patch kept at bakeoff/act3_cast/out/bt/character_ref_ranges.patch (untested, never run in Godot).
- NOT touched: make_cast.py, dump_skel.mjs, st_cast.py, cast/, cast_st2. No cast_bt1 built. No background processes running.

# DANCE (resumed 14:52, brief bakeoff/godot_native/out/db/DANCE_BRIEF.md; window 110.45-119.0; cast dir cast_db1)
## 14:52 plan
- Segments per hero (motion_sources db_* entries = hooks): db_idle 110.45 (canonical 100STYLE ID + groove + gaze at the bugs),
  db_c 113.683 (bars 69-70: own CMU dance, tempo-locked), db_d 116.915 (bars 71-72: unison CMU 143_35 Macarena). Hard switches at
  the bar-line cuts 113.683 / 116.915. Stage <= 110.45 = cast_st2 config (ST_REF=stage); battle-only feet refs via ref_ranges.
- Clip picks from stick strips (out/db/strip_*.png): Jade C = 55_27 (6.8 s+, side-to-side 'ant'), Max C = 93_08 Charleston,
  Charlie C = 141_12 Twist, D all = 143_35 Macarena (stationary, one move per beat).
## 14:58 built (CPU)
- idle: swap.py specs bakeoff/motion_swap/specs/db_idle_{jade,max,charlie}.json (Elated_ID / Proud_ID / Neutral_ID, 110.35-114.0, hips on
  db/spots.json, heading -65.9, gaze at the bug row) -> motion_swap/takes/db_idle_*.final.json + anim.
- dances: NEW playthru motion/take_tempo.py (accents = body-relative speed minima; constant rate + phase search onto the beats, then
  accents snapped within 60 ms by a monotone warp inside the rate band) + tools/db_dance.py (tempo -> take_fit scale/yaw/spot -> retarget):
  db_c_jade 55_27 rate 1.234 accents 10 median 15.5 ms | db_c_max 93_08 (8ths) rate 1.142, 13 accents 0 ms | db_c_charlie 141_12 rate 0.981,
  8 accents 22.5 ms | db_d_* 143_35 Macarena unison rate 0.908, 7 accents 0 ms.
- configs: tools/db_cast.py (DB=1 hook in make_cast.py, marked (db)), tools/db_motion_sources.py -> db/motion_sources_db1.json (hooks:
  st_t1 override = idle, db_dance_c, db_dance_d per hero). playthru character.gd feet_ik.ref_ranges re-applied (+ explicit {from, rest,
  planted} entries, print_refs flag). Probing cast_st2's refs headless (cast_dbprobe copy) for db/stage_refs.json.
## 15:14 cast_db1 built + QA db1
- Feet refs: cast_st2 probed headless (feet_ik.print_refs) -> db/stage_refs.json (jade 0.094454/0.098705, max 0.089878, charlie
  0.089586/0.089630); cast_db1 feet_ik.ref_ranges = [{from -1e9: those}, [110.45, 1e9]]. Instrument solve_range [109.6, 110.45].
- NOTE headless cast dumps run WITHOUT the GPU lock (dummy renderer, CPU only; as the motion-swap unit's qa.sh). Renders take the lock.
- REGRESSION vs cast_st2 (109.6-110.4333, 101 frames): Max 0.00 cm, Jade body 0.01 cm (springs 0.29), Charlie 0.21 cm (guitar 0.10 cm:
  the acoustic's placement solve sees [109.6, 110.45] instead of [109.6, 112.47]). cast_st2 config rebuilt from the current tools = byte-identical.
- Facing: idle -65.9 (engine T1), dance C -32 (W camera C1), D -25 (D wide). Band spots spread to 0.9 m (db/spots.json): Jade 1457.7,
  Charlie 1497.7, Max 1537.6 (engine u x; z 495.6 / 490.6 / 499.8): W's spots on PARTY are 10-18 u off -> tell W.
- QA db1 (110.45-119.05): feet slide <= 0.3 cm (0 runs > 2 cm), sink -2.0, hover 3.0 (Charlie 116.94); pops = only the hard switches at
  the cuts 113.683 / 116.915 (hips 4-14 cm jumps, by design); pairs PASS (min hips 0.59 m); guitar_charlie torso PASS; guitar_max vs his
  hands FAIL 3.0 cm 115.875 (48 frames, Charleston arm through the strat), thighs 2.6 cm; Charlie Spine_bend 60 (twist crouch) WARN.
- Stills queued: render_db.sh cdb1 (s120, s200, s230, s260, s300, s335) --smooth_cast ../act3_cast/cast_db1.
## 15:34 switches aligned to W's cut frames + BUG DANCERS
- Hard switches moved between the frames around W's cuts: C 113.65 (s195|s196), D 116.885 (s292|s293) (db_dance / db_cast /
  db_motion_sources / db_bugs). Re-QA db1: frames after the cuts are stable (no settle), slides <= 0.4 cm, hover 2.8, sink -2.0.
- Bugs (tools/db_bugs.py; RIG proxies bakeoff/common/bugs): cast_db1_bugs (trip) + cast_db1_bugs_nt (no trip). Per bug two clips (ab
  110.35-116.985 glitch clock over CMU 55_27 tempo-locked; d 116.785-119.1 CMU 143_35 Macarena = the band's D tempo map) hard-switched
  at 116.885; positions = FXB bug_anchors 'p' (s100 / s300 = after FXB's D hop; firefly on the step, not hovering), facing +x (party) in
  A-C, 35 deg (toward the D camera) in D (caterpillar keeps 90: its followers replay it late). Glitch clocks: firefly half a beat late,
  caterpillar a beat late, beetle two-count loop, moth freeze on beat 3, ladybug stutter; each eased to the beat over FXB's lock window.
  Caterpillar trip 117.72 keyed (pitch over the toes, lie to 118.5, up by 118.85). Followers cat1-4 = caterpillar_seg.glb playing the
  lead's clips i beats late, 0.21 m behind (-z), no foot locks.
- native_main.gd (# (db)): --smooth_bugs DIR loads DIR/cast_list.json ids as extra smooth characters (plain lit, not hero-masked).
- QA dbb1: bug feet slide 0 (lead caterpillar 2.4 cm), sole sink >= -1.6 cm; hips jumps only at the 116.885 switch, followers 10.5 cm
  at their delayed clip switch (mid-shot, small: open).
## 15:47 spots tightened (C1 still cdb1 s230: Max behind the arch column): Jade x 32.95, Charlie 33.72 z 10.72 (0.33 m upstage:
  his Twist arms hit Max 6.6 cm at 0.75 m spacing), Max 34.45 (db/spots.json). QA db1 final: pairs PASS / charlie-max WARN 2.1 cm hand
  brush 114.48; feet slide <= 0.4, sink -2.0, hover 2.8; pops only at the switches; guitar_max vs his forearm 3.0 cm 115.875 (Charleston);
  regression vs cast_st2 <= 110.4333: Max 0.000, Jade body 0.010 (springs 0.40), Charlie 0.210 cm (acoustic placement solve range).
  playthru: README rows take_tempo.py + feet_ik ref_ranges; scan.py 241 files 0 findings.
## 15:54 HANDBACK (DANCE band + bugs)
- Render: --smooth_cast ../act3_cast/cast_db1 --smooth_bugs ../act3_cast/cast_db1_bugs --db_rig_bugs 1 (no-trip: cast_db1_bugs_nt + --db_notrip 1).
- Stills: out/cdb1/db f0120/f0200/f0230 viewed (pre-spot-tightening build); out/cdb2 (with bugs) still in the GPU queue at handback,
  and was queued before the final spot rebuild: re-render for a true read.
