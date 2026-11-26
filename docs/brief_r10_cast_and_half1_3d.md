# Brief 2026-11-25: r10 cast + first half with the new 3D cast

## Jade's r9d verdict (2026-11-25)
- Max + Charlie: r9c (`r9c/exp2/{max,charlie}` `meshyrt_520_cleanface`) beats r9d -> r10 lead = r9c as-is.
- Jade: the UNPAINTED r9 eyes (native Hunyuan bake from the paper sheet) beat the Meshy-retextured r9d; pencils need fixing.
  r9c `P1_520canon_jk` = r9 unpainted face + r9b approved pencils/sleeves/patch + r9c jacket back -> the r10 base.
- Her diagnosis of r9d: face SHAPE drift. RULE for r10+: lock the native face geometry; change only paint/props on top.
- Standing rules: no painted-on eyes; Jade from the PAPER sheet only (never inputs/jade_anime.png); canon in
  memory jade-character-rules (pencils X through bun, pink cap her RIGHT / blue her LEFT, caps up; one orange band per
  upper arm in line with the chest band; patch on her LEFT arm on the band; RARE EARTH just above the back hem, big blue dot).

## Unit A: r10 models (small)
Out: engine/out/review/chars3d_r7/r10/{jade,max,charlie}/ + manifest.json; add an r10 section at the TOP of the local page
docs/pages/r9_cast_local/index.html (builder engine/out/review/chars3d_r7/r9/make_page_r9.py). Local only, never publish.
Checkpoint: engine/checkpoints/models_r7.md "## r10".

## Unit B: engine wiring + first-half render (big)
The first half is 0-86.385 s. It is 2D (PixelLab sprites, `--art2d pl`) until THE TURN in act3.turn
(src/scenes/act3/turn.js, 77.757-86.385): the 2D HUD shatters at ~80.815, camera goes 3D, the heroes parachute/land and
walk-dance down the causeway trail 81.62-86.385 (v48 dance-walk: MotionFigures, core/motion, UAL mocap gait + groove,
beat-locked footfalls; Charlie hat tip, Jade hop-twirl, Max guitar accents). Those 3D heroes are the current rigged
voxel figures (core/voxfig.js + core/heromodels/heroes.js; rig bones hipR/kneeR/shoulderR/elbowR/body/head ...).
Goal: the same choreography with the r10 statues instead, which means segmenting each fused statue into the rig's parts
(head, torso, upper/lower arms, upper/lower legs, hands, guitar/instrument) and loading them as a new native model source
behind a NEW FLAG (e.g. `--cast r10`). Defaults must stay bit-identical (r6 identity check, max diff 0).
Checkpoint: engine/checkpoints/cast_r10_engine.md (write as you go). Deliverables: full first-half cut
(build command in docs/handoff_2026-11-24_half1_v3.md section 3, plus the new flag) and a local review page with the
current cut and the r10 cut switchable at 540p (Jade reviews by video; keep the playhead when switching).
