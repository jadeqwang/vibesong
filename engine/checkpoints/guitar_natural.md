# guitar_natural: Max/Charlie guitar playing look natural (engine --gltf v3, then Godot port), 2026-11-27
Brief: diagnose WHY guitar motion reads weird (evidence vs real players), fix behind --gltf v3 (v2 intact), mechanical-motion + ergonomics QA,
render v-next + page version with real-ref side-by-side; Godot port after hair agent DONE. No publish/commit. Spend cap $3.
Coordinator top priority (Jade): "strumming arm position feels unnatural, like they'd be in pain after half a song" -> static ARM POSTURE
(shoulder elev/abduction, elbow angle, pronation, wrist ext/dev, elbow vs upper bout, guitar distance). Adjust guitar hang to suit a relaxed arm.
Coordination: hair agent edits charlie.glb, hero.gd, cast_gltf.js, pages, ALSO wires cast_gltf_guitar.js -> re-read before editing; my v3 code in new file.
## Log
- start: read checkpoints, cast_gltf_guitar.js, dump format (g7.pose.json.gz has joints+hand+guitar frame 120 Hz).
- tools: bakeoff/qa/arm_posture.py (arm angles torso frame: elev/abd/flex/elbow/el_out, wrist ext/dev, pron, elbow in guitar frame,
  comfort() relaxed/strain bands, cycles/lag/frozen measures) + bakeoff/qa/arm_report.py <pose.json.gz> --json (Charlie hat window skipped).
  Out: engine/out/dev/guitar_nat/. Stills of v2 arm (front/right/3-4): out/dev/guitar_nat/cu_v2/sheet.png.
- MEASURED v2 (g7 dump, 82.4-86.38), strumming arm (Max | Charlie):
  upper arm elev 56 | 40 deg, FORWARD FLEX 53 | 40 (arm held up in front = deltoid load), abd 34 | 10, elbow interior 125 | 131 (reaching),
  elbow 27 | 21 cm lateral of Spine2 (torso half-width ~17: winged out ~10 cm), elbow above guitar upper edge: el_gy 0.30 vs edge b 0.165
  (Max elbow floats ~13 cm ABOVE the Strat, not resting on it) | 0.2 vs 0.195 (Charlie ok), wrist FLEXED 39 | 32 deg (p95 50 | 40;
  62% | 30% of frames past 35 = gooseneck). Cause: v2 pole = guitar (-0.10, b+0.06, z0-0.04) + elbow push steps (+Yg) and the hand is IK-locked
  to a pick point with the hand direction fixed in the guitar frame (wrist limiter 55 deg) -> the arm is posed FOR the guitar, upper arm forward.
  Fretting wrist flexed 48-50 (100% past 40), elbow 124-132. Clavicles ~ Jade's (no big shrug; Max R clav +4.5 deg during walk vs idle).
  Mech v2: strum-hand height cycles irregular (period CV 0.8, amp CV 1.0; taken from the mocap take's strum signal), hand travel 4.6 | 3.4 cm,
  wrist vs forearm lag none coherent (corr 0.3-0.4), guitar vs torso 17-33 mm ptp, shoulder response 10-16 mm (= walk clip).
- reference subagent launched (real footage -> GVHMR + hand model -> same arm_posture measures) -> engine/out/dev/guitar_nat/ref/.
- ROOT CAUSE found for Max's forward-reaching arm: v2 static clearance solve took the max over walk poses incl. Hips-weighted pelvis/thigh
  verts -> guitar pushed out by the stepping RIGHT THIGH at the lower rim; upper half then 5.5-12 cm off the chest (band analysis of
  t3 dump surface in guitar frame). Charlie's acoustic sits ok (gap 1.3 cm).
- v3 code: engine/src/core/heromodels/cast_gltf_guitar3.js (new) + cast_gltf.js 4 hook lines (backup out/dev/guitar_nat/cast_gltf.js.pre_v3.bak)
  + one appended `export const V2 = {...}` line in cast_gltf_guitar.js (backup .pre_v3.bak). setupGuitar3: torso-only clearance,
  top-tilt solve (lean back until upper half rests on belly: Max 26 deg, Charlie 10), relaxed upper-arm search (flex/abd grid, elbow
  over the front corner of the upper edge, guitar raised/lowered to put the edge under it), strum point from forearm reach; strap spring
  2.2 Hz z.32 + roll sway + one-sided thigh BUMP (lower bout swings out about the upper edge). Strum: 8th pendulum on beat grid
  (song = 2.08026 + 0.411355*beat), pattern accents/ghosts/up-lift, forearm-leads / pick-lags whip (40 ms), clavicle drop 3-4 deg + stroke
  response, spine twist on accents. Fretting: per-bar changes (+ a half-bar one), anticipated 0.17-0.2 s, staggered finger lift/land, drift.
- QA: tools/gltf_cast/qa3.sh <tag> [q] (dump + check.py + arm_report), armstills.sh <tag> <gv> (front/side/3-4 sheet).
  guitar_qa.py now adds ergo_* + mech_* rows (arm_posture.qa_rows; backup out/dev/guitar_nat/guitar_qa.py.pre_nat.bak); thresholds
  provisional until ref data.
- t5 (v3 first pass): Max R elev 56->43, flex 53->40, elbow 125->125, wrist flex -39->-19; Charlie wrist -32->-23. Pushes still 2-3 steps.
- REF DONE (subagent): engine/out/dev/guitar_nat/ref/summary.md (8 CC-BY YouTube players + 4 AI; GVHMR + MediaPipe; stills ref/stills/,
  overlays ref/overlay/). Real strumming arm: elev 41 abd 33 flex ~8 (weak depth; 3/4 clips 8-36) elbow 79-98 (69..134) wrist +5..+12,
  elbow 12-23 cm outside shoulder, 1-11 cm below Spine2; fretting elbow ~95, wrist ~-1. Strum = forearm+wrist about a quiet upper arm
  (upper-arm swing 3-7 deg, shoulder bob 2-8 mm); wrist height swing 5-14 cm. Electrics belt/hip, neck 25-40 up, top tilt 10-20.
- arm_posture RELAX/STRAIN + MECH recalibrated from ref (el_out_sh = elbow beyond shoulder; lag reported only).
- v3 iterations t6-t14: strum = IK once to neutral -> forearm swings about the resting elbow around the guitar normal (upper arm still) +
  whip hand rotation; measuring frame for the targets = arm_posture frame (Rap); forearm-through-edge depth in the search cost;
  neck up Max 24 / Charlie 24, fw 30/26, tilt cap 20/14, fret wrist limiter 55->30. Max gap 0.08 (electric lower, elbow above edge).
- t14 = candidate final. Strumming arm v2(g7) -> v3(t14): Max elev 56->46, flex 53->34, elbow 125->97, wrist -39->0; Charlie elev 41->42,
  flex 40->33, elbow 131->95, wrist -32->0. Fretting elbow 132/124 -> ~110/100, fret wrist -50/-48 -> -17/-19. QA guitar: no FAIL;
  WARNs: hand_y 3.3-3.5 cm (<4), Max torso_gap upper (19% >5 cm), Charlie hat-throw start 84.75 (pre-existing, = v2).
- hair agent DONE (pages now bk3 / eg3). Godot port delegated to a subagent (checkpoint engine/checkpoints/guitar_natural_godot.md).
- final engine params: + hingeMix 0.5 (swing axis mix guitar normal / elbow flexion), amp 0.09/0.085 -> QA t16: wrist height swing 5.2/4.6 cm
  (PASS, real 5-14), strum_gap WARN 9-11% frames (stroke extremes overshoot the QA strum zone, as real strokes do). Rendering n3.
- page assets so far: out/dev/guitar_nat/page/ (posture_{max,charlie}.png real|real|v2|v3, hands_*_v2_v3.mp4, real_vs_ours.mp4) -> redo for n3.
- renders n3 (final engine v3): engine/out/dev/engine_gltf/clips/{show,trio}_n3.mp4; hand close-ups out/dev/guitar_nat/hv/{max,charlie}_n3.mp4
  (v2: *_v2.mp4); stills cu_n3/sheet.png; QA final = out/dev/guitar_nat/qa/t16.md (copied as engine_gltf/qa/n3.md).
- PAGE eg4 DONE: docs/pages/bakeoff_engine_local/ VER 2026-11-27eg4, default button "engine + glTF v3 + natural guitar (--gltf v3)" (n3),
  hair version kept as egltf3 (h1). Notes: strum_posture png (real|real|v2|v3 per hero), before/after table vs real, hands v2|v3 videos,
  real-vs-ours video; hair notes appended. make_page.py additive args --etag3/--qa3/--elabel3/--extra (backup out/dev/guitar_nat/make_page.py.pre_nat.bak).
  Command: make_page.py 2026-11-27eg4 n3 --qa n3 --godot3 --godot4 --etag1 v2 --qa1 v3 --etag2 g7 --qa2 g7 --etag3 h1 --qa3 h1 --elabel "..." --notes out/dev/guitar_nat/page/notes_n3.html --img <hair png> --img page/strum_posture.png --extra page/{hands_max,hands_charlie,real_vs_ours}.mp4
  Headless check: all 21 videos readyState 4, images load, label eg4.
- Godot port: running in subagent (guitar_natural_godot.md).
- Godot port DONE (subagent; engine/checkpoints/guitar_natural_godot.md): bakeoff/godot/scripts/guitar_natural.gd + 3 hooks in hero.gd
  (--guitar natural; default byte-identical to v4), GARGS in render/qa/shots.sh. Godot n1: arm numbers within ~2 deg of engine t16; guitar
  FAIL->WARN; page docs/pages/bakeoff_local/ VER 2026-11-27bk4 (Godot v5 button default). Stills bakeoff/godot/out/n1/sheet_835.png checked.
- ALL DONE. Spend $0 (ref footage CC BY YouTube, local GVHMR/MediaPipe). raw/ downloads 867 MB in out/dev/guitar_nat/ref/raw (deletable).
