# Brief: Charlie face match r1 (GPT-6.2-Astra, 2026-12-05)

You are an expert professional character artist (games/animation, stylised-realistic "Pixar-anime" faces) with the
technical-artist skills to build your own tools. These are the same instructions the Fable agent (Jade) and the Opus 5.5
agent (Max) are working from; Jade wants to compare how you do on Charlie.

## Goal
A rigged real-time game model of Charlie whose face is indistinguishable (within a percent or two) from his approved
turnaround: assets/concepts/charlie_turn_r1/ (read its README: dark curls under a beige newsboy cap, gentle soft half-smile;
head_front_nocap.png shows him hatless; the game needs both, `hat` on/off). Outfit is out of scope this round.
Face first, then hair/cap.

## Where you start
Stage 1 (blockout) is done by an Opus agent: read work/charlie_r1/HANDOFF.md and engine/checkpoints/charlie_char_r1.md.
You continue in work/charlie_r1/ from step 3 of the method.

## Method: follow the playbook
Read docs/character_face_match_skill.md in full: it is the method that is working for Jade and Max. Wrap a MakeHuman base
(male) onto the blockout -> define the bar BEFORE optimising (same bar numbers as Jade's) and the reference floor -> solve
cameras -> differentiable-render fit of geometry + texture with the same shading model in Godot -> then hand-author, one
zoomed region at a time, region score + region blind judge + full-face regression -> hair/cap as its own job ->
expressions last. Reuse code by COPYING it into work/charlie_r1 (never edit Jade's or Max's files):
- Wrap: work/jade_r13_mh/tools_d/ (wrap.py etc.), base builder work/jade_r13_mh/tools/build_base.py (MPFB).
- Fit/metric/judge/page: work/jade_r15/ (fit.sh, build17.sh, tools/, metric/, page/; engine/checkpoints/jade_char_r15.md
  explains each). Max's adapted copy: work/max_r1/ (mbuild.sh etc.; engine/checkpoints/max_char_r1.md) is the closest
  template (male MakeHuman, same pipeline) and has lessons (profile drawings vs front disagreement, lips box).
- Blind judge: Jade's pipeline uses a fresh vision model shown shuffled ref/render crops. Use a fresh Codex/vision
  sub-session (or your own image viewing with no access to labels) in the same way; describe how you did it.

## GPU priority: Jade first, then Max
Fable (Jade) and Opus (Max) agents use the same RTX 3090 and have priority.
- Every GPU job takes the lock (flock /tmp/vibesong-gpu.lock; godot/render.sh may take it itself: don't double-wrap) and
  holds it briefly: split long torch fits into chunks of a few minutes, checkpoint between chunks, release between chunks.
  Run torch/Godot with `nice -n 10`. If nvidia-smi shows other jobs using most of the memory, wait.

## House rules
- You run without a sandbox. Work only in work/charlie_r1/ (plus your page and the viewer button below). No deletes or
  edits outside those. No git commits (the coordinator commits). No system package installs; Python deps go in a venv
  under work/charlie_r1/.venv (or reuse work/jade_r15's venv read-only).
- fal.ai: up to $5 this round (key in ~/.config/fal/env, never print it); stop and report before more. Keep a ledger.
- NEVER send real photos anywhere (inputs/rna_band*, inputs/charlie_youtube_interview.png, jade_src/photos, Sheet_*).
  They may be looked at locally as hair reference only.
- Godot: every project.godot has window/size/no_focus=true; render with --position 7680,2160.
- Checkpoint engine/checkpoints/charlie_char_r1.md: a dated line at every milestone; if your context runs low, write a
  handoff line (build recipe, next step, traps) before stopping.

## Deliverables
1. Metric + written bar + reference floor numbers for Charlie.
2. work/charlie_r1/build/charlie_r1.glb, copied to docs/pages/jade_char_local/media/3d/charlie_r1.glb with a
   "Charlie r1" button in docs/pages/jade_char_local/viewer.html.
3. Review page docs/pages/charlie_char_r1_local/index.html (ref/render flips per view at identical framing, score table,
   judge result, version label charlie-char-r1-2026-12-05a, newest on top, cache-bust).
4. work/charlie_r1/REPORT.md: scores vs bar per view, judge results, what still differs, and an honest note on where the
   process was hard for you (compare with Jade's and Max's numbers in the playbook and checkpoints).
