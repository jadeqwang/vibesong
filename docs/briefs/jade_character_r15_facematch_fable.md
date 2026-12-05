# Brief r15: Jade face match (Fable, 2026-12-04)

You are an expert professional character artist (games/animation, stylised-realistic "Pixar-anime" faces), with the
technical-artist skills to build your own tools. You own this round end to end.

## Goal (Jade's words)
"Make a video game model face that is indistinguishable (within a percent or two) of the approved turnaround face."

- Reference: assets/concepts/jade_turn_r2/ (head_front, head_q34_l/r, head_profile_l/r, head_q34_high/low, head_high_front,
  expressions head_front_smile/sing/surprised/blink, q34_smile/sing). README + ledger there.
- Canon rules (memory ~/.claude/projects/-home-jade-Documents-vibesong/memory/jade-character-rules.md, 3d-face-direction.md):
  NO freckles (the turnaround shows some: ignore them), textbook earlobes, "surprised forehead remainder = default forehead",
  soft cheeks/jaw, big crisp eyes, no sunken sockets. Outfit and hair are NOT the scope of this round (keep r13d hair as the
  frame; mask hair/outfit out of the metric), but hair must not hide face mismatches.
- It must stay a real game model: Godot render, rigged, shape keys for blink/smile/sing/surprised still working, sane tri count,
  one texture set. Pixel-matching via a camera-locked trick (e.g. a billboard of the reference) is not acceptable.

## Step 0: define and build the metric first (before any modelling)
"Within a percent or two" needs a number. Build a harness (work/jade_r15/metric/) that, for each reference view, renders the
model in Godot at the matching camera and lighting and scores the FACE region only:
1. Camera solve per view: the turnaround views are AI-drawn, so cameras are unknown and views may not be perfectly consistent
   with each other. Solve a camera (yaw/pitch/FOV/distance) per view against the model from landmarks; report the residual
   cross-view inconsistency of the reference itself (= the floor below which no single 3D model can go). Say plainly if
   "1-2%" is below that floor for some view.
2. Scores per view: (a) face skin silhouette IoU; (b) landmark/contour error in % of face height (eye lid contours, iris,
   brows, nose tip/alae, lip line/corners, jawline, ear); (c) perceptual distance on the face crop (LPIPS or DISTS, plus
   a colour delta-E per region: skin, cheeks, lips, iris, brows). Calibrate (c) with a noise floor: the reference vs itself
   slightly shifted/re-compressed, and reference vs a gpt-image re-draw of the same face, so a number means something.
3. A blind judge: a fresh vision subagent shown shuffled pairs (ref crop vs render crop, same view) asked which is the
   render and how confident. Target: near chance on front and 3/4.
Define the pass bar in writing in your checkpoint before you start optimising, then don't move it.

## Approach (your call; suggestions, not orders)
Starting point r13d: work/jade_r13_mh (./d2.sh, tools_d/, godot_d/, build/jade_r13d.glb). Known problems: orange skin with
baked-light patches, neck patches, 3/4 jaw heavy, nose in 3/4 lumpy, eye whites/iris and lash line off, brows too dark/thick,
temple fill, smile-corner tears. Earlier rounds' lessons are in engine/checkpoints/jade_char_r13_mh.md (read it: e.g. concept
eyes are taller not wider; sphere-blended custom normals were the biggest shading win; morph normals off).
Ideas that get numerically close and are standard practice:
- Geometry fit by differentiable rendering (nvdiffrast or pytorch3d, RTX 3090 available; install torch in a venv under
  work/jade_r15/.venv) against silhouettes + feature contours in all solved views, with Laplacian/ARAP regularisation on the
  wrapped MakeHuman head so topology and shape keys survive (re-derive shape keys by deformation transfer afterwards).
- Texture by multi-view projection/optimisation from the de-freckled reference, de-lit with the estimated reference light, on
  clean UVs; painted eye/iris/lash/brow layers where projection blurs. Then a Godot shader + light rig that reproduces the
  reference's soft shading (one shading model used both in the fit and in Godot).
- An art pass by eye at the end: the metric is a guide, appeal is the judge (memory godot-better-wins: if the model looks
  better than the ref in some detail, flag it rather than degrade it).
Paid tools: name any with price before relying on them (R3DS Wrap trial, Faceit is owned). fal.ai allowed up to $5 this round
(key ~/.config/fal/env, never print); stop and report before more. gpt-image via Codex in tmux is preferred for image edits.
Never send real photos (inputs/rna_band*, jade_src/photos, Sheet_*) to any service.

## Rules of the house
- Godot: every project.godot has window/size/no_focus=true; render with --position 7680,2160; take the GPU lock
  (flock /tmp/vibesong-gpu.lock) for every GPU render or torch job.
- Checkpoint as you go: engine/checkpoints/jade_char_r15.md (append a dated line at each milestone, with paths). Work dir
  work/jade_r15/. Don't modify r13d files; fork.
- Delegate sub-jobs (hair touch-ups, page building) to subagents if useful; keep your own judgement on the face.
- Don't commit. Don't delete anything outside work/jade_r15.

## Deliverables
1. Metric harness + written pass bar + reference floor numbers.
2. r15 model: build/jade_r15.glb (also copy to docs/pages/jade_char_local/media/3d/jade_r15.glb and add an r15 button to
   docs/pages/jade_char_local/viewer.html).
3. Review page docs/pages/jade_char_r15_local/index.html (open decisions only, newest on top, use docs/pages/_lib/abswitch.js
   for ref/render flips at identical framing per view, cache-bust, version label jade-char-r15-2026-12-04a), with the score
   table per view (r13d vs r15 vs pass bar) and the blind-judge result. Serve at http://127.0.0.1:8765/jade_char_r15_local/.
4. Final report (short): scores vs bar per view, what still differs and why, what it would take to close it.
Stop early and report if you find the goal is unreachable with this base (e.g. the wrap topology can't hold the shape).
