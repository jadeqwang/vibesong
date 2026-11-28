# carriage: optional upper-body "player carriage" layer for Max/Charlie (81.4-86.38 trio walk), 2026-11-27
Brief (coordinator; Jade approved trying it): candidate carriage takes (spine/neck/head/clavicles; arms stay guitar3 IK) layered over
the v4 real-mocap legs. Route A HY-Motion text-to-motion (fal), route B Veo reference video -> GVHMR (local) -> upper body.
Opt-in only (?carriage=<tag>), default untouched. Cap $8 paid. Dirs: engine/out/dev/carriage/ (scratch+renders),
bakeoff/common/anim/carriage/ (baked clips), docs/pages/carriage_local/ (page). Engine flag only after v6 eg10 is done
(mc_wings_p13.md). No commits. Do NOT touch engine/assets/cast_gltf/*, cast_gltf*.js (until v6 done), tools/gltf_cast/*, GLBs.
## Log
- 21:04 read handoff v6, walk_weight, walk_r11, walk_mocapB, guitar_natural, walkref_r12. Plan: reusable tool
  bakeoff/common/tools/carriage_layer.py (base take + carriage source take -> spine/neck/head/collar layer, phase-locked to the base
  heel strikes, modes osc (base mean + source oscillation x gain) / full (source posture + osc)); retarget with walk_weight retarget_ww.py.
  HY-Motion price checked via fal pricing API: $0.08 per generation (any duration 0.5-12 s).
- 21:12 HY-Motion x5 ($0.40, fal ledger tag carriage_hymo, 'dict' output = keypoints3d 52 + rot6d 22 + transl, 30 fps):
  ac_walk_strum (8 s s21), ac_walk_strum_s2 (s77), ac_stroll_sway (s5), el_walk_strum (s33), el_stage_walk (s8).
  Raw: engine/out/review/chars3d_r7/gen3d/raw/carriage_hymo/<name>/motion_json.json. Licence: HY-Motion outputs (Tencent Hunyuan
  community licence via fal; fal terms allow commercial use of outputs) -- same basis as walk_r11.
- 21:14 Veo x3 submitted via CF relay tools/gen/gen.py (google/veo-3.1-fast 720p 8 s, text-only, $0.64 each = $1.92, auto-logged in
  media/genlog.jsonl): V1 electric solo, V2 acoustic solo, V3 duo. ids engine/out/dev/carriage/src/veo/submit.log; waiting (wait.log).
  Spend so far $2.32.
- 21:20 Veo clips in (media/gen/carriage_V{1_el,2_ac,3_duo}_veo_*.mp4; sheets engine/out/dev/carriage/src/veo/). V1 electric + V2 acoustic
  = side-on walk across frame, good; V3 duo walks toward camera. GVHMR (mocap_r12 venv, STATIC=1, locked cam) -> post_smpl.py ->
  engine/out/dev/carriage/src/gv/V{1,2,3}/take_*.json (+overlay.mp4: fits well). V3 track1 = striped/electric, track2 = cap/acoustic.
- NEW reusable tools: bakeoff/common/tools/hymo2take.py (HY dict -> take; rot6d = row-interleaved 6D, local; keypoints3d have no
  transl; FK err 0.04 cm), bakeoff/common/tools/carriage_layer.py (step-synced concatenative upper-body layer, modes osc/full,
  jgain, hp, lean/head-down). Build: engine/out/dev/carriage/work/build.sh <tag> <maxsrc> "<opts>" <charliesrc> "<opts>" [render]
  -> bakeoff/common/anim/carriage/<hero>_walkreal_<tag>{,_song}.glb + copies in engine/assets/carriage/ (new dir, mine).
  Measures: work/posture.py (head-down from Head Q; base take P of neck/head is stale = pre pitch-corr, use Q measure).
- candidates built (Max src | Charlie src):
  hyA  HY el_walk_strum (Neck/Head x0.5) | HY ac_walk_strum_s2 (Head x0.7)      osc
  hyB  HY el_stage_walk (Head x0.5)       | HY ac_stroll_sway                     osc
  vA   Veo V1 solo electric               | Veo V2 solo acoustic                  osc (oscillation only, base posture)
  vB   Veo V3 duo track1 (Neck/Head .7)   | Veo V3 duo track2 (.6)                osc
  vC   Veo V1                             | Veo V2                                full post 0.7 (guitarist posture: head-down ~22 vs base 6)
  head-down p5-p95 range: base 4 deg; HY 23-49 (busy); Veo 8-25.
- NEXT: engine flag ?carriage=<tag> (wait for v6 eg10 in mc_wings_p13.md), QA dumps, renders, page.
- 21:24 offline take QA (work/takeqa.py; head vs chest angles all inside natural cervical range): head ang-vel p95 base 33-44 deg/s,
  vA/vC 57-76, vB ~100, hyA/hyB Max 197-209 (busy/jerky nodding), Charlie 100-140. Base has a constant head side-tilt 6-16 deg (Charlie);
  vC removes most of it. Scripts ready: work/qa.sh <tag|base>, work/render.sh <tag|base> [show trio hands] (outputs out/dev/carriage/{qa,renders}).
  Waiting for v6 (mc_wings_p13.md: at 21:18 still rendering back-view clips, temporarily swapping cast_gltf_strap.js) before the engine flag.
- 21:28 v6 page eg10 recorded DONE (mc_wings_p13.md 21:26) -> ENGINE FLAG added (minimal, opt-in): cast_gltf.js +4 lines (CARR const +
  cg() loader: /assets/carriage/<hero>_walkreal_<tag>{,_song}.glb when ?carriage=<tag> and v4+ Max/Charlie), render.js 'carriage' key
  (+doc line). Backups engine/out/dev/carriage/{cast_gltf,render}.js.pre_carriage.bak. IDENTITY: flag-off dump (qa/base) vs v6 mw1
  dump: 7,041,123 numbers, max diff 0.0.
- QA dumps qa/{base,hyA,hyB,vA,vB,vC}.* (work/qa.sh) + work/qacmp.py -> qa/cmp_all.md. Regressions vs base:
  hyA: Max strap jitter p95 2.8->25.7 (WARN, flutter back), strap vel .10->.56, fret elbow WARN 128, neck-forearm pen WARN 1.5 cm.
  hyB: strap jitter 13 / vel .22 WARN, mech_upper_elev WARN, neck pen WARN.  vA: ~= base (only Max mech_hand_period_cv WARN).
  vB: Max fret elbow WARN 134, neck pen WARN 1.8 cm; Max strap pen improves.  vC: Max strum flex WARN 38, strap jitter 10 WARN.
- 21:50 hyC built (= hyA gentler: collars x0.3, Spine3 x0.7, smooth 0.07 s) + queued; batch (qa hyC, renders vA vC vB hyC hyA hyB)
  running -> out/dev/carriage/renders/batch1.log. Base renders done: renders/{show,trio}_base.mp4, hands_{max,charlie}_base.mp4 (~10 min/set).
- carriage measures (work/measures.py, engine dumps 81.9-86.3 vs Veo GVHMR sources; ranges p5-p95 deg):
  | | trunk pitch rng | head pitch rng | trunk roll rng | shoulder-line roll rng | head speed p95 deg/s |
  | Veo real-ish walking players (4 tracks) | 4-8 | 6-15 | 6-9 | 7-10 | 10-24 (24fps, smoothed) |
  | base v6 Max/Charlie | 4.4/4.8 | 4.3/4.2 | 5.3/4.7 | 6.2/4.8 | 34/23 |
  | vA | 6.6/7.2 | 8.2/14.6 | 8.0/6.6 | 11.3/6.3 | 46/33 |
  | vB | 6.9/6.1 | 13.4/10.1 | 9.0/7.4 | 9.8/9.0 | 48/35 |
  | vC (posture) | 6.5/7.1 | 8.3/14.8 | 7.8/6.6 | 11.2/6.1 | 44/33 |
  | hyA | 9.3/6.9 | 28.1/17.5 | 9.0/8.6 | 16.6/12.1 | 96/52 |
  | hyB | 6.1/8.0 | 16.5/17.0 | 10.4/14.4 | 21.0/21.7 | 89/97 |
  => base upper body is stiffer than the Veo players (head/trunk/shoulder ranges ~half); Veo layers land in range; HY overshoots.
- 22:10 spend: fal HY 5 x $0.08 = $0.40 + Veo 3 x $0.64 = $1.92 (CF relay, media/genlog.jsonl; mirrored into fal ledger tag carriage_veo
  like walkref_r12) = $2.32 total; fal ledger total now $29.00. hyC QA: strap jitter p95 1.8 (status WARN from one spike), fret elbow WARN 131,
  neck-forearm pen WARN 1.5 cm; measures hyC Max/Charlie head rng 24.7/17.4, shoulder roll 13.5/11.8, head speed 74/46.
  Page generator work/make_page.py VER (7 tags x 4 cams + Veo overlay refs; notes from work/notes.html, measures work/measures_table.html).
  Renders ~13 min/set; batch still running.
- 22:45 all renders done (out/dev/carriage/renders/{show,trio}_<tag>.mp4 960x540 + hands_{max,charlie}_<tag>.mp4; frame dirs deleted).
  Looked at crops: hands stay on strings/neck in every candidate; vC visibly lowers the heads toward the guitars (player look);
  vA/vB subtle; HY: Max looks around/tilts back, Charlie drops head to the guitar.
- PAGE DONE: docs/pages/carriage_local/index.html VER c1 (work/make_page.py c1): 4 abswitch stages (shot cam, trio cam, Max hands,
  Charlie hands) x 7 versions (v6 now + vA vB vC hyC hyA hyB) + Veo/GVHMR overlay refs, measures table, QA diff table, notes + pick.
  Headless check: 31 videos ready, no errors, label OK.
- PICK: vC (Veo solo players, posture 0.7); runner-up vA (QA ~= base). HY not recommended (busy head, Max strap flutter hyA/hyB).
## STATUS DONE (22:45). Nothing committed. Engine edits uncommitted: cast_gltf.js (+4 lines CARR), render.js ('carriage' key).
Open: vC Max strap jitter spikes (84.33 etc., maybe step-join crossfade) + Max strum flex 38 (>36): try --post 0.5 or exclude
Spine3 from posture if Jade likes vC; Godot port not done; credits if shipped: Veo 3.1 (reference only, motion extracted), HY-Motion.
## vB2 round (Jade likes vB; "Charlie looks a little hunched")  $0
- diagnosis (work/diag_pitch.py, diag_sh.py; dumps 81.9-86.3, pitch + = forward): Charlie MEAN posture is NOT changed by vB (osc layer
  keeps base means): hip->neck pitch base -0.3 / vB -0.4 (Veo refs V3t2 -3.1, V3t1 -0.9, V2 -0.4, V1 -1.8), shoulder protraction
  identical. What changes: vB head pitch range 15-19 -> 6-23 and a SUSTAINED head/neck droop in the middle of the shot:
  83.6-85.6 s head pitch 21.2 vs 12.2 at the ends (base 17.4/16.5), neck 22.3 vs 18.1. Source: V3 track2's slow look-down
  (GVHMR from the toward-camera duo: pitch amplitude is not inflated vs side-on V2 (neck range 15 vs 15), but its slow component is).
  Plus base trunk 84.4-86.4 tilts +1..+2.6 forward (v6 pelvis). Max: same base bias (hip->neck +2.3 vs refs ~-1), vB adds range only.
- carriage_layer.py NEW options: --pitch-hp S (high-pass pitch part of the deviation only), --pitch-clamp DEG (soft cap forward
  pitch dev), --level S (cancel base pelvis slow pitch drift at Spine1; tried, caused Charlie guitar-vs-torso WARN 4.1 cm -> unused).
  backup engine/out/dev/carriage/carriage_layer.py.pre_vB2.bak.
- vB2 = vB + --pitch-hp 0.5 --pitch-clamp 3 + lean back (Max -4, Charlie -1.5; Charlie -2..-4 put his belly 4.1 cm into the guitar).
  Charlie: hip->neck -1.0, mid-shot head 17.5 (= base 17.4; vB 21.2), head max 21.1 (vB 23.6); roll/yaw/twist unchanged.
  Max: hip->neck 0.4 (vB 2.4). Max WARNs do NOT clear (fret elbow 136, neck-forearm pen 1.8 cm = from the vB layer, not the bias);
  new marginal Max strum flex 36.1 (limit 36). Charlie: no new WARN vs base (pen_body_RightForeArm WARN = base status).
- rendering vB2 (sequential), then page c2.
- 23:3x vB2 renders done (renders/{show,trio}_vB2.mp4, hands_{max,charlie}_vB2.mp4). PAGE c2: docs/pages/carriage_local/index.html
  (vB2 button next to vB in all 4 stages, c2 diagnosis notes on top, measures + QA tables incl. vB2; all files *_c2.mp4).
  Headless check: 35 videos ready, no errors. Spend this round $0. DONE (vB2 round). Nothing committed.
