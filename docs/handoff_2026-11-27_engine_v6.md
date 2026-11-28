# Handoff 2026-11-27: Godot fixes → engine + glTF cast v4/v5 (+ v6 in flight)

Follows docs/handoff_2026-11-26_bakeoff.md. Nothing committed. Review pages LOCAL only, never publish.
Scope of all this work: the 81.4-86.38 s trio walk-dance shot (Max + Charlie walking & strumming, Jade walk + spin-jump).

## Direction (Jade)
- DECIDED 2026-11-27: GODOT is the long-term platform (open source, lean); build a REUSABLE toolkit for future
  video-game music videos. Plan: docs/plan_godot_toolkit.md (Phase 0 look test first = go/no-go). Half 1 gets REBUILT in Godot before half 2.
  Toolkit name: playthru, PUBLIC repo https://github.com/jadeqwang/playthru (created, empty).
- Jade: "huge improvements … great general direction" with the engine glTF versions. Coordinator rec, not formally
  decided: keep OUR three.js engine (voxel look) + glTF cast; Godot was the test bed. Godot copy lags behind (no v4 walk,
  no strap fix).
- Arms "a lot better" after the natural-guitar pass. Charlie P13 hair approved ("better … where you copied it from his photo").

## Review pages (open with xdg-open)
- docs/pages/bakeoff_engine_local/index.html — OUR ENGINE, the main page (eg9+; v6 will be added). NOTE: built by
  engine/tools/gltf_cast/make_page.py PLUS additive patches engine/out/dev/jade_wings/page_patch.py and
  engine/out/dev/strap_fix/page_patch.py — re-run both after any make_page.py rebuild.
- docs/pages/bakeoff_local/index.html — Godot page (v3 guitar, v4 curls, v5 natural guitar, Charlie hair trims section, bk6+).
- docs/pages/walk_weight_local/index.html — real walks vs v3 vs v4, gait curves.
Jade once looked for the strap fix on the Godot page: say which page each change is on.

## Engine versions (flag --gltf, with --cast r10 --pants v1 --walk mix --phys r15)
- v2: glTF cast + Godot v3 guitar logic port.        checkpoint engine/checkpoints/engine_gltf.md
- v3: natural guitar (relaxed strumming arm, guitar hung to suit the arm, 8th-note forearm strum). guitar_natural.md
- v4: + real walk mocap for Max/Charlie legs/pelvis/spine (100STYLE "Monk", CC BY 4.0 — CREDIT REQUIRED:
      "100STYLE dataset – Ian Mason (CC BY 4.0)"). Jade's motion unchanged.          walk_weight.md
- v5: + Jade jacket "bat wings" fixed (rig.py "wings" option, strands 209→2).        jade_wings.md
- v5 --strap v2: straps draped on the skinned body surface (were floating 4 cm), tan colour.  strap_fix.md
- --hairlen curls|T1|T2|T3|P13 (Charlie hatless hair; Godot --hair).  charlie_hair*.md
- v6 IN FLIGHT (agent, checkpoint engine/checkpoints/mc_wings_p13.md):
  A) P13 default + cleanup (ear edge/elf ear, quiff spikes, forehead fleck, Godot tone, cheek patch)
  B) Max/Charlie jacket webbing fix (wings option; mesh QA WARN 117/104 strands)
  C) Jade 11-27: "straps seem to be flapping loosely behind them" → taut strap, no flutter, strap-jitter QA row.
  If interrupted: relaunch with "resume from engine/checkpoints/mc_wings_p13.md".
  STATUS at ~19:45 11-27 (agent stopped cleanly for Jade's restart; ALL final assets on disk):
  - A DONE: P13c default (Godot hero.gd; engine gltf=v6), ear/quiff/fleck/cheek fixed, darker tone, matte skin material.
  - B DONE: wings for Max/Charlie (jacket strands 82->2 / 34->1; Max apex .03 final, .07 made an armpit flap).
  - C DONE in code: Max strap jitter p95 174->12.7 m/s2 (WARN), vel p95 1.8->0.20 m/s PASS, gap 4-5 mm, pen p95 9 mm WARN.
  - LEFT (exact order in engine/checkpoints/mc_wings_p13.md "NEXT"): re-render Max v6 stills, full QA (GV=v6 qa.sh/qa3.sh
    &strap=v2), render GV=v6 mw1 + strap back-view clips, Godot stills of final Charlie, page eg10 on bakeoff_engine_local
    (v6 default), README note, delete tools/gltf_cast/_strapdbg.mjs. Godot strap port skipped.
  - After restart: tell the coordinator "resume v6 from engine/checkpoints/mc_wings_p13.md" (fresh agent; renders/QA/page only).

## Key facts learned
- Uncanny weight = the old walk clips (AI-video 1.5 s loop warped per beat: 113-118 steps/min vs real 69-91, crouched
  toe-first landings, 5 cm pelvis bob at wrong phase). Fixed by real mocap (v4).
- Downloadable mocap: no free licence-clear "walking while playing guitar" exists. CMU (free all uses) and 100STYLE (CC BY)
  OK; Bandai Namco/LaFAN1/AMASS/Motorica NOT OK (non-commercial). Mixamo needs Adobe login (Jade could check "guitar"/"strum").
- Real refs (reference only, never in renders): inputs/rna_band{,2,3}.png (Max striped shirt; Charlie flat cap; both
  mid-late 20s; guitars worn high on short straps), inputs/charlie_youtube_interview.png (2013 hair = P13 source).
  Web search for Charlie's name found nothing.
- QA now catches: pops, angles, penetration, pair clashes, landing; guitar grips/penetration (guitar_qa.py), arm
  ergonomics + mechanical motion (arm_posture.py, ergo_*/mech_* rows), mesh holes/strands (mesh_qa.py), strap gap
  (strap_* rows). Feet-slide threshold needs recalibrating (counts heel-toe roll as slide).
- Godot dumps before 11-26 were pre-IK (fixed in dumper.gd).

## Open / next candidates
- Wait for v6 → Jade review.
- Knee at heel strike 18-21° vs real 2-16° (retarget flattens foot early).
- Mitten/fused fingers; strumming hand reads as fist.
- Charlie hat throw: engine flying hat starts up to 20 cm from glTF hand; elbow pop 10 cm at 84.75; hand 2-4 cm into guitar.
- Max's Strat sits high/tilted back 20°, chest gap WARN.
- Optional upper-body "player carriage": HY-Motion text-to-motion ~$0.08/clip, or video-model mocap ~$2.5-5 (Veo best for trio).
- Godot port of v4 walk + strap (only if Jade wants Godot kept alive).
- Rolling the glTF cast into the rest of the video (only this shot uses it so far); r10 voxel Charlie still has hatless dome.
- Commit when Jade OKs (lots of uncommitted work: bakeoff/, engine heromodels, pages; ~867 MB deletable in
  engine/out/dev/guitar_nat/ref/raw/).

## Spend this round
fal: thigh $0, Charlie curls $0.91, P13 $1.50 (ledger $26.68). Everything else $0.
