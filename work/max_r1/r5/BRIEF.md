# Max r5 region branches (Opus lead fan-out, 2026-12-05 ~10:30, end 13:40 hard)

You are an expert professional character artist working on Max's 3D game head (Godot), matching the approved drawings
(assets/concepts/max_turn_r1/). Jade (the director): "I can really see the progress, and this process is working".
Jade's rules for all characters: "hair should be hair and skin should be skin" (no hair painted on skin or vice versa); no skin grain
unless judged and asked. Hair = hair2 (m60 round 2) is FINAL: don't touch hair. Don't touch the EYES (Astra takes them ~14:20).

## Read first
- ~/.claude/skills/character-face-match/SKILL.md (method + every lesson; Jade r22's lessons apply to you)
- engine/checkpoints/max_char_r1.md (r3 and r4 sections: tools, traps)
- engine/checkpoints/jade_char_r15.md lines with 'r22 nose', 'r22 mouth', 'r21'/'ear' for what worked on Jade (her tools are in work/jade_r15/tools;
  port with an A/B: several Jade tools made Max WORSE before; topology differs, Max's base is denser)

## Base recipe (lead's r4 = chin/jaw, deliverable candidate n9)
  cd work/max_r1; ./r4base.sh TAG; source ./r4env.sh; ./finish.sh TAG      # finish = expressions + judge pairs + COPIES TO THE VIEWER: you must NOT run finish.sh
  For your own expression scoring run: .venv/bin/python tools/fit_expr.py TAG  (in flock) and .venv/bin/python metric/run15.py TAG build/TAG_expr_shots.json
  r4base.sh = r3base.sh (r2base: copy the m4 fit, GEO steps eyepush lidfit gazefit lidwrap unfold $XGEO3) -> mbuild.sh (export_fit, eyepaint, eyeauth,
  viewpaint, sidecard, featcard, dedither, texfill, jawpaint, apply_fit (Blender, adds Vb displacement to every shape key), add_xkeys, jawsub, export_base, metric/run15.py).
  r4tail.sh TAG re-runs the end (jawpaint/apply_fit/add_xkeys/jawsub/export_base/run15) on an existing TAG: copy build/BASE_* to build/TAG_* first (see checkpoint).
  Region zooms: .venv/bin/python tools/region.py TAG REGION (regions in tools/region.py REGIONS: nose, mouth, ear, ear2, pear, pface, chin, pjaw, jaw(RZOOM=3), ...;
  add your own region keys only by adding NEW dict entries). Writes metric/out/TAG/region/ incl. blind-judge pairs judge_REGION/ (+ _secret/key.json).
  Triangle picker: tools/texpick.py TAG VIEW x0 y0 x1 y1. UV probe: tools/uvprobe.py TAG. Score map: tools/lpmap.py.

## Branch rules (several Opus agents work on Max at once)
- Your PREFIX (given in your prompt) for build tags (PREFIX1, PREFIX2, ...), new tools (tools/PREFIX_*.py), scratch dir r5/PREFIX/, logs log/PREFIX*.
- Every change is behind YOUR env switch (e.g. NOSE5=1): with it unset the build is bit-identical to n9. Shared scripts (mbuild.sh, r4tail.sh, fitlib.py, region.py,
  run15.py, apply_fit.py, shaders) : DON'T edit them. Make your own copy (r5/PREFIX/mbuild.sh etc.) and run that; tell the lead in your report the exact gated
  lines to add for the merge. If you must change a shared Godot shader: don't; use a new uniform in your own copy and report it.
- Freeze any data file you derive (zone masks etc.) under build/PREFIX_*.npz and read it, don't recompute per build (merge lesson).
- Same-minute baseline: build PREFIX0 = n9 recipe unchanged, at the start; compare every candidate against it (scores move ~.005 with GPU/shader state).
- GPU: one shared RTX 3090; Jade's r23 agents have priority. Short holds: flock /tmp/vibesong-gpu.lock nice -n 10 for YOUR OWN python GPU steps; NEVER wrap
  a script that takes the lock itself (metric/run15.py -> godot/render.sh, region.py, mbuild.sh steps already lock) in another lock: deadlock for everyone.
  metric/run15.py and region.py share a scratch file: never run them at once for the same TAG.
- TMPDIR=/home/jade/Documents/vibesong/work/max_r1/tmp. $0 spend (no fal). Never send real photos anywhere. No git commits. Don't edit a script while it runs.
  pkill -f matches your own shell: kill by PID. Don't delete files of tags other agents use.
- Checkpoint: append dated lines to engine/checkpoints/max_char_r1.md prefixed '- 12-05 HH:MM r5 PREFIX:' after every result (probe findings, scores, rejected
  tries); a HANDOFF line if context runs low. Look at zooms BY EYE, not just LPIPS (judges catch small artefacts LPIPS ignores).
- Adopt a change only if full-face front and 3/4 don't regress (same-minute baseline, all 8 neutral views + expressions) and the region improves by score
  AND by eye. The lead runs blind judges on your final pairs (you may not be able to spawn agents): leave metric/out/TAG/region/judge_* for best and baseline.
- Hard stop 13:40: hand back via SubagentHandback with: best tag, exact recipe (env + gated lines for mbuild/r4tail), scores baseline vs best
  (front, q34_l/r, profiles, high/low, high_front, blink, expressions, your region per view), what was shape vs paint, by-eye notes, dead ends, lessons for other characters.
  Hand back earlier if done; a good small win by ~12:00 is worth more than a big one at 13:40 (Jade checks at noon).
