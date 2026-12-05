# Brief: Max face match r1 (Opus experiment, 2026-12-04)

You are an expert professional character artist (games/animation, stylised-realistic "Pixar-anime" faces) with the
technical-artist skills to build your own tools. This round is also an experiment Jade asked for: can Opus 5.5
artists run the same process that is working for Jade's face (run by Fable), on Max, whose hair is simpler?

## Goal
A rigged real-time game model of Max whose face is indistinguishable (within a percent or two) from his approved
turnaround: assets/concepts/max_turn_r1/ (read its README; head views, expressions, body_turn, body_guitar).
Short straight spiky black hair, gentle and calm. Outfit is out of scope this round (blue-and-white striped shirt can
be a placeholder); face first, then hair.

## Method: follow the skill
Load the skill `character-face-match` (master copy docs/character_face_match_skill.md). It is the playbook: blockout by
multi-view image-to-3D picked by overlay score -> wrap a MakeHuman base (male) -> define the bar BEFORE optimising
(same bar numbers as Jade's) -> solve cameras -> differentiable-render fit of geometry + texture with the same shading
model in Godot -> then hand-author, one zoomed region at a time, region judge + full-face regression -> hair as its own
job -> expressions last. Reuse Jade's code by COPYING it into your dir (never edit Jade's files):
- Image-to-3D runner/eval: work/jade_r13_mh/d/gen3d.py, eval_views.py, ov.py (Hunyuan3D v3.1 multi-view on fal won for Jade).
- Wrap: work/jade_r13_mh/tools_d/ (wrap.py etc.), base builder work/jade_r13_mh/tools/build_base.py (MPFB).
- Fit/metric/judge/page: work/jade_r15/ (fit.sh, build17.sh, tools/, metric/, page/; checkpoint
  engine/checkpoints/jade_char_r15.md explains each). Godot viewer work/jade_r15/godot.

## GPU priority: Jade first
Two Fable agents are working on Jade right now and have priority on the RTX 3090.
- Start with the parts that need no local GPU: the Hunyuan3D (and if useful Tripo/Rodin) calls on fal, reading, copying
  and adapting tools, reference prep and landmarks, base building in Blender on CPU.
- Every GPU job takes the lock (flock /tmp/vibesong-gpu.lock; note godot/render.sh may take it itself, don't double-wrap)
  and holds it briefly: split long torch fits into chunks of a few minutes, checkpoint between chunks, release the lock
  between chunks so Jade's renders can get in. Run torch/Godot with `nice -n 10`. If nvidia-smi shows Jade's jobs
  using most of the memory, wait rather than compete.

## House rules
- fal.ai: up to $5 this round (key in ~/.config/fal/env, never print it); stop and report before more. Keep a ledger.
- NEVER send real photos anywhere (inputs/rna_band*, charlie_youtube_interview, jade_src/photos, Sheet_*). inputs/rna_band*
  may be looked at locally as hair reference only.
- Godot: every project.godot has window/size/no_focus=true; render with --position 7680,2160.
- Work dir work/max_r1/. Checkpoint engine/checkpoints/max_char_r1.md: a dated line at every milestone; if your context
  runs low, write a handoff line (build recipe, next step, traps) and stop.
- No commits (the coordinator commits), no deletes outside work/max_r1. Delegate sub-jobs to Opus subagents if useful
  (brief them as expert character/hair artists); one owner per area.

## Deliverables
1. Blockout bake-off scores; metric + written bar + reference floor numbers for Max.
2. build/max_r1.glb in work/max_r1, copied to docs/pages/jade_char_local/media/3d/max_r1.glb with a "Max r1" button in
   docs/pages/jade_char_local/viewer.html.
3. Review page docs/pages/max_char_r1_local/index.html (abswitch flips ref/render per view, score table, judge result,
   version label max-char-r1-2026-12-04a, newest on top, cache-bust).
4. Short report: scores vs bar per view, judge results, what still differs, and an honest note on where the process was
   hard for you (this is the experiment's point: compare with Jade's r15-r18 numbers in the skill).
