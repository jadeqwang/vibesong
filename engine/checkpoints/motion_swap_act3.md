# motion_swap_act3: replace the interim dump->retarget locomotion with canonical, motion-matched motion in the approved Godot act-3
# windows (drop 86.385-94.204: B first stretch + A2-A5; verse 2 94.2-107.15). Started 2026-12-03 09:40. $0, no commits.
Canon (decisions.md 2026-12-03): Jade Elated, Max Proud (elbow hinge + taut strap), Charlie HandsInPockets walk (real pockets) + Neutral
run (upright calib); drop 86.4-88.033 = natural n2 (brisk walk-in); Max/Charlie accelerate into A2; one locked heel strike per BAR.
Coordination: stage unit owns >=107.15 + st_* motion_sources entries + docs/pages/godot_drop_local; no character-mesh edits.
Work dir: bakeoff/motion_swap/ (tools, specs, takes, anim, out). Page: docs/pages/motion_swap_local/.

## Log
- 09:40 read decisions, motion canon doc/log, natural_drop, cast_fix_mc2*, native_verse2*, native_drop_a2*, make_cast/v2_cast, playthru
  mm_search/take_layer/take_gaze/take_clear/retarget. motion_sources.json does not exist yet (make_cast reads it if present).
- Treadmill BEFORE (tools/v2_gait.py on the dump takes; cadence spm / root m/s / step m):
  drop_a1 all three 203 / 0.54-0.61 / 0.16-0.18 TREADMILL | drop_a2 jade 88.08-90.12 235/1.28/0.33 T, max 88.25-89.01 237/1.72/0.43 T,
  max 90.12-90.55 277/0.04 (shuffle in place), charlie 89.79-90.24 267/0.10 (shuffle) | v2 max 94.82-95.83 238/0.97/0.24 T,
  max 96.69-100.68 181/0.87/0.29 T, charlie 94.49-95.61 269/2.03/0.45 T, charlie 97.22-100.82 150/1.37/0.55 short, jade 104.48-104.97
  244/0.5/0.12 T (FP), max 101.44-102.41 186/0.61/0.20 T, charlie 103.39-103.98 309/0.65/0.13 T; ok: jade terrace 128/1.38/0.65,
  bridge runs jade 186/3.21/1.04, max 164/2.81/1.03.
- 10:05 TOOLS (playthru, generic, uncommitted): motion/mm_search.py + per-segment `only_src` (style per state) + per-segment `rates`;
  NEW motion/take_beatlock.py (lock chosen strikes onto beats with a monotone warp, rate band +-12 %, pins); NEW motion/take_fit.py
  (scale to the hero, rigid fit onto blocking marks, --warp = orientation + stride warping between marks over TRAVEL (nothing turns or
  stretches while standing), residual spread over travel, per-foot ground from a reference take, ground added to heights for
  retarget --place world).
- vibesong: bakeoff/act3_cast/tools/make_cast.py (# (ms), 3 lines): a motion_sources.json override / added segment may carry its own
  "take" (contacts + per-foot ground track); backup bakeoff/motion_swap/out/make_cast.py.pre_ms.bak.
  NEW bakeoff/motion_swap/: tools/swap.py (spec -> mm_search -> beatlock (1 strike per bar) -> take_fit --warp (marks = dump hips) ->
  take_layer (story arms / legs from the dump) -> unplant -> take_clear -> take_gaze -> retarget --place world), tools/compose.py
  (specs/plan_<hero>.json -> motion_sources.json, only entries marked _ms; MS_OFF=1 reverts to the dump), tools/qa.sh <tag> [a b]
  (serialised on /tmp/vibesong-ms-cast.lock: compose + make_cast + headless dump (no GPU lock: dummy renderer) + qa/run.py +
  treadmill.py + v2_feet.py), tools/treadmill.py (cadence vs root travel from a Godot pose dump), tools/path.py (dump blocking
  printout), tools/slides.py. Hero scales (leg ratio vs 100STYLE): jade 0.849, max 0.864, charlie 0.787 (out/scale_<hero>.json).
- 10:30 PROOF Max Room 2: plan_max.json = v2_room2 override (ms_v2r2a: Proud FW few steps to the lift foot) + dump lift hop/ride/hop-off
  (95.35) + ms_v2r2b (96.75-101.05: stand, real start, Proud walk, curve, turning stop, e-test = the dump's RIGHT LEG layered over the
  planted stance (take_layer joints R_Hip..R_Foot ref Pelvis + unplant R), real start through the gate). Gait 97.2-101.0: swap 104 spm /
  0.86 m/s / 0.50 m steps vs dump 161 / 0.97 / 0.36. QA ms2: pop at 100.0 (dump e-test re-entry: feet 44 cm apart, facing 80->107 in
  0.1 s) GONE with the leg-layer approach; Max slides 4.5 cm (95.35 lift junction), 29 cm at 96.75 (hop-off junction, C2 cutaway: hidden).
  LESSONS: (1) profiles are WORLD speeds -> divide by s (else the warp stretches strides 1.3x); (2) re-entering the dump for a short
  special pops (feet/facing differ): do small specials as LAYERS over planted mocap (legs too, + unplant), keep dump segments only for
  big ones (vault, lift, trampoline, glide), joined where BOTH stand still with a high-weight mark there; (3) restrict walk segments to
  FW/TR1/ID (only_src) or mm picks run clips for brisk walks; (4) mm junctions re-align later segments' headings (heading_deg is lost
  after the first): rely on take_fit --warp + marks for the path shape.
- Absolute-path bug (as motion_canon): act3_cast_dump.gd prefixes absolute --dump paths with the project dir -> qa.sh uses relative paths.
- 10:45 forked three hero units (Jade / Max / Charlie; logs engine/checkpoints/motion_swap_act3_<hero>.md). Me: page + renders + integration.
- 11:00 frozen PRE-swap cast = bakeoff/act3_cast/cast_cur/ (MS_OFF compose + make_cast under the ms-cast lock, then restored). Render 'current' drop: REUSE=bhv2 render_act3.sh ms_cur_drop --smooth_cast ../act3_cast/cast_cur (bg, log motion_swap/out/render_ms_cur_drop.log). Current verse 2 = existing v2f3 (pre-swap cast + 1.3x hats).
- 11:10 page generator bakeoff/motion_swap/tools/{make_page.py,page_template.html,sbs.sh}; playthru README rows (take_beatlock, take_fit, mm_search only_src/rates); scan.py 239 files 0 findings. Waiting on forks + current-drop render.
- 09:26 JADE fork DONE (motion_swap_act3_jade.md): plan_jade = ms_drop_jade (drop_a1+a2) + ms_drop2 (89.9) + dump vault + ms_v2r2 (95.0) + ms_v2rb (101.0). Regressions: poke 5.3 -> 11.4 cm, tripod L palm 8.9 -> 13.7 carry, plant L 1.2 -> 23.8; Skip paint run lags the dump's camera/paint by ~2 m at 92.97 (dump sprint 5.3 m/s). Coordinator to decide reverts.
- 09:47 MAX fork report (motion_swap_act3_max.md): plan_max = ms_drop_max (drop_a1+a2) + ms_v2r2a + dump lift (95.3) + ms_v2r2b (96.95) + ms_v2rB1 (101.0) + ms_v2rB2 (105.3). Treadmills gone, knee flip 106.0 PASS; plug 0.9->4.3 cm (drop), 2.4->5.5 (Room B); bridge run ends 0.49 m short of the master mark at 107.15. No CMU used. Verse-2 stills mstl_1 queued.
- 09:58 CHARLIE fork DONE. Coordinator: Jade poke + pickup/carry/plant back on the dump (plan_jade: dump to 96.667 cut, dump 103.2-105.3; MS_POKE = dump values; FP offset file restored from cast_cur, fork's in motion_swap/out/v2_fp_offset.jade_swap.json): poke 5.3 cm, tripod carry 7.2/8.9 = as before (not fixed: dump arm at full reach; deeper press does nothing). playthru character.gd (teleport) feet-blend reset when the clip jumps > 0.35 m (room cut 101.0: feet eased 60 cm down over 0.1 s for all three). QA coord_2 (86.392-107.15) in motion_swap/out/qa. Frozen swap cast act3_cast/cast_ms; renders ms_drop1 + ms_v2_1 queued (bg).
- 10:59 STAGE relay: feet_ik.ref_range [-1e9, end_before:st_band] + solve_range [t0, 107.2] (st_cast) were missing in my frozen cast_ms (snapshot predates them): feet differ up to 6.6 cm (median ~0) vs a build with them. Killed the cast_ms verse-2 render; cast_ms2 (CAST_OUT build, has ref_range + solve_range) = the shipping config; re-rendering ms_drop2 + ms_v2_2 from it (bg, logs motion_swap/out/render_ms_*2.log). The ms_drop1 render (cast_ms) is superseded. Final QA dump out/qa/ref_cast_ms2.pose.json.
- 11:00 ref_range check: final QA on cast_ms2 = coord_2 numbers (my QA already had ref_range: no 2-5 cm artefacts in it). Stage window 107.15-112.43, MS_OFF build (act3_cast/cast_off) vs swap build (cast_ms2): hips identical, feet differ only at the cut frames 109.6 / 110.45 (<=3 cm) and Jade 111.70-111.75 (2.4 cm), Charlie 112.33 (3.4 cm): residual because ref_range [-1e9, end_before:st_band] measures the planted-ankle refs over the drop/verse-2 clips that this swap replaces. Fully isolating the stage would need a stage-own ref range (stage unit's call).
- 12:15 DONE. Renders from cast_ms2 (0 script errors): canonical drop godot_native/out/ms_drop2/review/ms_drop2_godot_81.400-94.204_540p.mp4,
  canonical verse 2 out/ms_v2_2/review/ms_v2_2_godot_94.200-107.133_540p.mp4; current = out/ms_cur_drop (cast_cur) + v2f3. Side by sides
  motion_swap/out/sbs_{drop,v2}.mp4; stills sheets out/sheet_{drop,v2}.jpg. Visual check: blocking matches; Max does run in Room B (his
  stills sheet was from a stale cast), slower than the master; Jade's Skip paint run lags the paint line (visible 92.4-92.97).
  PAGE docs/pages/motion_swap_local/ ms1-2026-12-03: open cards drop (rec keep), paint_run (rec a: paint/camera follow her), v2 (rec keep),
  cross_speed (rec natural run); decided behind toggle; abswitch, ?v=, version label; JS node --check OK; media = gitignored hard links.
  credits_models.md: 100STYLE row lists the styles. playthru scan 0 findings (uncommitted: character.gd teleport, mm_search, take_beatlock,
  take_fit, READMEs; instrument.gd + godot/README are other units').
- 12:20 FOLLOW-UP (coordinator): ms1 answered (keep canonical drop + v2; natural bridge run OK; cast_ms2 committed). Tasks: (1) restage Max's FUNCTIONS power chord ~89.9-90.1 (no lean back; planted, knee dip, torso into the guitar, strum arm down; same hit frame); (2) paint run (a): rainbow line + camera follow Jade's Skip body 92.0-93.0. Page ms2-2026-12-03.
- 12:22 Jade (relay): power chord = real mocap, not hand-keyed. Research subagent launched (free + paid guitar mocap; stop before building if paid). My hand-keyed 'hit' accent (swap.py hit_pose) built once and REVERTED (take bit-exact restored); kept only as fallback spec specs/fallback_hit_max.json. Paint-run follow going ahead.
- 12:24 paint run (a): drop_bhv.gd (ms) LIVE track (data/drop_live_jade.json from motion_swap/tools/live_track.py on the cast_ms2 dump): paint front = her right hand, A5 cross rig shifted by her offset from the old track (--jade_live 0 = old). Rendering act3 k310-347 (ms_paint1).
- 12:24 guitar mocap research (subagent, web only, no motion watched): no free commercial-usable rock-guitar mocap (CMU none found, Bandai-Namco NC-ND, academic sets NC). Paid (Fab): IM3D 'MetaHuman Cinema Pack: Music Mocap' $99.99 (36 guitar clips, Xsens 60 fps, flagged 'AI usage not allowed' -> ask seller), spaceblock 'Music Performer Animation Pack' $40.99 (5 electric, fingers), Ursa 'Guitarist | Animations' $24.99 (59 clips, unknown capture), Ailive 'Play Instruments' $4.99 (1 electric clip, AI: No). Widened interaction search running.
- 13:xx INTERACTION MOCAP SHORTLIST (research subagent; listing text only, no previews watched): free = CMU (commercial use OK, no raw
  redistribution; 120 fps, no fingers) for squat/pick-up 69_70-75, carry 111_36 / 113_26, set-down 69_68/72, ledge/flip 88_02 / 83_03,
  frisbee throw 124_09, catch 141_10 / 22_22, cap on 79_28 / 80_22, bounce 49_02, ledge drop 82_02-04, typing 79_85, joy 142_08/09,
  bolt-in 62_24 (plug); Quaternius UAL1/2 (CC0) melee combos (slashes), parkour. Bandai-Namco NC-ND = unusable. Mixamo: free commercial,
  login needed, names unconfirmed. PAID shopping list: IM3D 'MetaHuman Cinema Pack: Music Mocap' (Fab) $99.99 (guitar 36, rap 52,
  crowd/victory 87; 'AI usage: No' flag -> ask seller first); Quick Motion 'NPC Carry & Lift Kit' (Fab) $7.99 (box lift/carry/put-down,
  AI flag Yes); optional XM3 'Object Interaction Pack #01' $28.99 (AI No), MC Skydive (Unity) $39.99. Core $107.98, all $176.96.
- 14:xx paint follow: drop_bhv.gd (ms) live track + paint gated on her hand reaching the plank foot; renders ms_paint1 (k310-347) + ms_paint2
  (k325-347), spliced into ms_drop4 (ms_drop2 frames elsewhere) -> godot_native/out/ms_drop4/review/*. FINDING: before/after look almost the
  same: she reaches the plank only as the dance insert cuts in (93.0); the rainbow strip on the plank end at 92.86-92.97 is the plank's own
  colour edge (in the master too), not her paint. Follow camera only matters on the last frame before the insert (A4 pull-back is
  receiver-framed in the master).
- PAGE docs/pages/motion_swap_local ms2-2026-12-03: open cards paint_follow (rec: fine as is) + mocap_buy (shopping list, rec: core $107.98
  after IM3D confirms AI use); ms1 answers folded into Decided. JS OK. ms1 cards saved in bakeoff/motion_swap/page/cards_ms1.json.
  Power chord NOT changed yet (waits on the purchase); hand-keyed fallback spec only (specs/fallback_hit_max.json).
