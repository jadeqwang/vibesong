# fret_hold: static anatomically-correct fretting-hand chord pose (Godot --fret hold, then engine ?fret=hold), 2026-11-27
Brief: Jade "strumming hand fine, fretting hand funny"; OK to hold ONE chord the whole shot. Max power chord, Charlie open chord.
Reusable data: chord -> per-finger string/fret targets; guitar geometry config separate. QA rows: tip-string dist, neck penetration, wrist.
Pages additive (abswitch, new VER, backup). Defaults unchanged. $0, sequential renders, no commit, don't modify shared GLBs.
## Log
- 23:03 start: read checkpoints guitar_natural, guitar_natural_godot, godot_v6, mc_wings_p13.
- 23:17 baseline stills (Godot v6 args, new main.gd cam fret:<hero>:<face|player|top|below|side>:<dist>) bakeoff/godot/out/fret/base/.
  Backups *.pre_fret.bak: main.gd hero.gd dumper.gd render.sh qa.sh. hero.gd: var fret + fret_cam_x() (stub).
- FINDING (fused fingers): rig finger chains are short and sit BETWEEN the mesh fingers; weights blend neighbouring chains
  (Charlie ring mesh finger driven by Pinky3, Max thumb tip by Index1, Max Index2/3 own no verts). => solve contacts on the
  skinned MESH (LBS of the hand verts), not on bone tips. Plots scratchpad handmesh2.png / bonesover.png / tips.png.
- data: bakeoff/common/fret/guitars.json (tools/fret_geom.py from prop GLBs: strings y/z, nut/bridge -> scale 0.648/0.645,
  board/neck box; no fret wires in the models -> equal temperament), chords.json (A5,E5,G,Em,C,D,A), hands.json (tip hints).
  tools/fretlib.py: Glb reader, neck_sdf, SkinHand (LBS hand verts, mesh tip anchors auto-detect + hints).
- 23:38 tools/fret_solve.py (LBS hand on the mesh; least_squares with softplus hinges + penalty continuation, elbow swivel var,
  multi-init). Lessons: (1) mesh stretch from ANY curl is huge on these rigs (uniform 30/40/28 curl -> edge p95 41%, max 385%) so the
  stretch term may only catch >100% tears, else fingers stay straight; (2) fat fingers (core r ~7.5 mm) can't stack ring+pinky on
  adjacent strings at one fret -> Max A5 = TWO-finger power chord (index 6/5, ring 5/7; A5_3 kept in chords.json); (3) fret target
  = window behind the wire (wire+2 mm .. 0.7 spacing). Max A5 test: tips 4/6 mm, wrist flex 28, min sdf +0.3 mm.
- 23:48 CHORDS: Max A5 two-finger (tips 3.5/5.8 mm, wrist flex 27 (22-33 over the shot), min sdf +0.3 mm, thumb behind);
  Charlie G failed (middle 18 mm, pen 2.9 mm), D failed; Charlie = C major x32010 (tips 4/10/2 mm, sdf +0.07, wrist 27.5).
  Poses: bakeoff/common/fret/pose_max_strat_A5.json, pose_charlie_acoustic_C.json (+ solve_*.png plots). cast.json updated.
- Godot: scripts/fret_hold.gd (new) + hero.gd hooks (load_for always: QA-only w/o flag; pose after the guitar layer),
  dumper.gd extra.fret {labels,pos,targets} per frame, main.gd fret cam.
- 23:52 engine: src/core/heromodels/cast_gltf_fret.js (new; loadFret/setupFret/poseFret/fretSamples), cast_gltf.js 4 hook lines
  (import, D.fret = loadFret(), this.fret = setupFret, poseFret after the guitar layer), render.js passes --fret (doc line),
  dump_gltf.mjs extra.fret, closeup.mjs --gdir/--gup (guitar-frame cams). Backups engine/out/dev/fret_hold/*.pre_fret.bak.
  assets/fret/ = copies of bakeoff/common/fret/{cast,chords,guitars}.json + the 2 pose files.
- QA: bakeoff/qa/fret_qa.py <label>=<dump> ... --out bakeoff/qa/out/fret_<tag>. Sheet: bakeoff/common/tools/fret_sheet.py.
- RUNNING: Godot stills before/after bakeoff/godot/out/fret/stills.sh -> out/fret/{base,hold}/ (slow, ~1.5 min per Godot run).
- 00:13 Godot stills before/after: bakeoff/godot/out/fret/{base,hold}/, sheet out/fret/sheet_godot.jpg. Max reads as a fretting claw;
  Charlie C (v1) looked WRONG in Godot: knuckles 1-2 cm in front of the board, straight fingers lying across the strings.
  -> solver anatomy priors (knuckles at/below the board face, <= 2.5 cm under the treble edge, pressing PIP >= 30); knuckle-x
  prior (anat_x) conflicts with Charlie's fanned mesh fingers -> off. Charlie C = C2 (tips 5.7/13.8/3.3 mm, pen 1.5 mm, wrist 22).
  Old C1 kept at scratchpad pose_charlie_C1_keep.json. Godot render out/v7fret (show/trio) was made with C1 -> must re-render.
- 00:32 Charlie C2 still read as an open fan of straight fingers in Godot face view; tried A5 (tips 11/8 mm, sdf -0.5, wrist 28,
  clear fretting claw in the plot) and D5 (worse). DECISION: Charlie = A5 two-finger power chord too (same riff shape as Max).
  cast.json -> pose_charlie_acoustic_A5.json (C pose files kept). QA tool works: Godot before/after_C1 table printed fine.
- 00:37 RUNNING (bg nohup): Godot chain: render.sh v7fret (HEADLESS= ; show/trio/dump) then out/fret/clips.sh base/hold (face+player
  close-up clips) -> log out/fret/chain.log (ALLDONE). NEXT: engine/out/dev/fret_hold/run_engine.sh (dumps base/hold, stills, clips,
  render fret1) then fret_qa (godot: before=out/v6fq, after=out/v7fret; engine: base/hold .pose.json.gz) -> bakeoff/qa/out/fret_{godot,engine}.md,
  engine sheet, then bakeoff/common/tools/fret_page_patch.py godot|engine (VER bk8 / eg11).
- 01:04 Godot DONE: out/v7fret/{show,trio}.mp4 + dump (Charlie A5); clips out/fret/clips/{base,hold}_fret_<h>_{face,player}_0.42.mp4;
  sheet out/fret/sheet_godot_final.jpg; QA bakeoff/qa/out/fret_godot.md (Max tips p95 84->3.5 mm PASS, pen 14->0 mm, Charlie 8.6 WARN,
  pen 0.7 PASS; wrist p95 ~30 WARN both; rigid 0.5 mm). check.py godot_v7fret: unchanged vs v6 except old guitar_qa fret_gap_m
  (assumes palm ON the neck) Max WARN 4.2 cm -- superseded by fret_qa palm-gap. Engine smoke still OK (same grip).
- RUNNING: engine/out/dev/fret_hold/run_engine.sh (log run.log, 'ENGINE ALLDONE').
- 01:23 Engine DONE: dumps engine/out/dev/fret_hold/{base,hold}.pose.json(.gz), stills st/{base,hold}, clips clips/{base,hold}_<h>_face.mp4,
  render engine/out/dev/engine_gltf/clips/{show,trio}_fret1.mp4, sheet sheet_engine.jpg. QA bakeoff/qa/out/fret_engine.md = Godot numbers
  (Max tips p95 85.5->3.5 PASS, Charlie 92.6->8.7 WARN, pen ~14 mm->0/0.8 PASS, wrist p95 ~30-31 WARN, rigid 0.5 mm). check.py engine_fret1:
  pops 0, feet as mw1 (Charlie 6.93 pre-existing).
- PAGES: docs/pages/bakeoff_local VER 2026-11-28bk8 (backup index.html.pre_2026-11-28bk8.bak), docs/pages/bakeoff_engine_local VER 2026-11-28eg11
  (backup index.html.pre_2026-11-28eg11.bak; eg10 assets hard-linked as eg11) via bakeoff/common/tools/fret_page_patch.py godot|engine.
  "Fretting hand" section first/above v6: abswitch stage (clip x before/after, F key), stills sheet, how-built, fused-finger note, solver
  views, QA table. Headless check (engine/out/dev/fret_hold/pagecheck.mjs): all videos ready, no errors, A/B switch OK. Defaults unchanged.
- Coordinator: Jade approved A5 for both; v7 step will make it default. ALL DONE (no commit).
