---
name: character-pipeline
description: Team process for building a 3D game-style music-video character that matches approved concept art - who does what (Fable, Hunyuan3D, Astra, Opus waves), stage gates, coordinator duties, the Astra hard-items queue, shared machine rules and brief templates. Use when starting or planning a new game-style MV character, when coordinating a multi-agent character round, or when briefing leads or Astra. For the technical method (metric bars, cameras, wrap, fit, eye cards, judges) use the character-face-match skill.
---

# Character pipeline: team process from canon to game model

_Master copy: /home/jade/Documents/vibesong/docs/character_pipeline_skill.md. The skill in
~/.claude/skills/character-pipeline/ is a copy; update both._

The technical method lives in the `character-face-match` skill (docs/character_face_match_skill.md). This file is the
who, when and how-handed-over. Built from the vibesong Jade/Max/Charlie rounds, 2026-12-03 to 12-06.

Jade's target for next time: "Fable to call image models to build the first set of concept art model turnarounds,
hunyuan to do a first pass of the 3d model, Astra to do the next pass, then multiple waves of Opus on refinement while
queuing up the hard parts for Astra."

The team is heterogeneous, not a benchmark. Every model's lessons go into the method skill and get relayed to the others.

## Stage 0. Canon sheet (before any art)
- **Owner:** coordinator with Jade.
- **Inputs:** script, concept art, Jade's notes. Real photos stay local and are never sent to any model.
- **Output:** a short rules file, e.g. a memory like jade-character-rules.md plus a "Rulings" list in the coordinator
  handoff. Cover hair shape and variants, props (pencils, caps), clothing and logos, skin rules (freckles, pore grain),
  ears, forbidden items. Mark every rule "never re-litigate".
- **Gate:** Jade approves the list. Later rulings get appended with date and time.
- **Cost:** minutes.

## Stage 1. Concept turnarounds (Fable orchestrating image models)
- **Owner:** Fable. Default: gpt-image through Codex on the ChatGPT plan (no 5-hour limits since Jade's 2026-12-06
  upgrade; Astra's hard items still come first). Use Cloudflare with tools/gen/cf.py (unified catalog, e.g.
  `openai/gpt-image-2.5-sunburst`, `google/nano-banana-pro`) when a call needs many reference images or a newer model.
- **View list** (downstream needs all of these; 1024x1024 heads, light-grey bg, even light):
  head_front, head_q34_l/r, head_profile_l/r, head_q34_high/low, head_high_front, head_back,
  head_front_blink, head_front/q34_smile, head_front/q34_sing, head_front_surprised, body_turn, plus prop sheets
  (body_guitar) and hair variants (bun). Naming: `_l` = nose points image-left.
- **Method:**
  - Generate one master (2 takes), Jade picks. Make every other view as an **edit of the approved view**, with the
    master as a second reference. Variants (bun, earlobes, collar) are edits of the approved set, never fresh draws.
    Example: assets/concepts/jade_turn_r2_bun/NOTES.md (padded canvas, one bun master reused as reference).
  - Normalise framing: eye line y=404, chin ~665, so sets overlay across characters. Log scale/shift per file.
  - **Canon audit** at 2-4x crops of every view: logos, snaps, earlobes, hair partings, props. List "known
    inconsistencies" in the README and say which view wins (jade_turn_r2/README.md: throat tab).
  - **Measure the reference's own consistency floor** (drawing vs itself shifted 2 px + JPEG; cross-view landmark RMS).
    Jade's set was 0.4-0.8 % RMS. This is the best any model can score.
- **Outputs:** assets/concepts/<char>_turn_rN/ with README (model, refs sent, framing, table of files), ledger.json,
  raw/*.json prompts, sheet.jpg. Credit line in docs/credits_models.md only if the images reach the screen.
- **Gate:** Jade approves the sheet (review page, open decisions only).
- **Cost/time:** 18-33 calls, $2-3.2 per character, about 1-2 h with retakes.

## Stage 2. Hunyuan3D multi-view first pass
- **Owner:** an Opus or Fable agent (one per character). fal.ai key in ~/.config/fal/env, never printed. Drawings only.
- **Method:** bake-off of multi-view generators (Hunyuan3D v3.1 Pro 6 views, Tripo, Rodin) scored by skin-mask
  overlay IoU against the turnaround at front/q34/profile. Jade r13d: Hunyuan .87/.75/.60 beat Tripo .86/.68/.40 and
  Rodin .84/.68/.47; Charlie repeated it. Then wrap a rig-ready base (MakeHuman via MPFB2: rig, shape keys, eyes,
  teeth) onto the winner. Tools: work/jade_r13_mh/d/{gen3d.py,eval_views.py,ov.py}, tools_d/wrap.py. Copy, don't edit.
- **Outputs:** build/<char>_r1.glb, ledger.json, IoU table in the checkpoint, HANDOFF.md for stage 3.
- **Gate:** front skin IoU in frame >= ~.85, wrapped head keeps all shape keys, base renders in Godot.
- **Cost/time:** $1.3-1.9 on fal, 30 min to 2.5 h (Charlie blockout 27 min; Jade r13d with wrap and hair 2.5 h).

## Stage 3. Astra second pass (GPT-6.2-Astra via Codex)
- **Owner:** Astra, launched by the coordinator in tmux. Brief = the same method skill plus a character brief
  (example docs/briefs/charlie_character_r1_facematch_astra.md).
- **Usage windows are short** (4-22 min of work, then a ~5 h reset). So:
  - Every step is resumable from files. "Write your handoff line early and often" goes in every prompt.
  - Resume the existing session: `codex exec resume <session-id> -m gpt-6.2-astra -c model_reasoning_effort=high
    -c sandbox_mode=danger-full-access "$(cat prompt.txt)" | tee -a astra.log; echo ASTRA_X_EXITn $? >> astra.log`.
    Examples: work/max_r1/astra_w4.sh, work/jade_r15/astra_eyes_resume.sh. Bump the exit marker each launch.
  - One prompt file per launch, one problem per prompt (work/max_r1/astra_w4_prompt.txt).
  - Set TMPDIR inside the work dir. Codex sandbox has no GPU, so GPU work needs full access.
- **Full access** only in the scope Jade approved (here: Charlie anything, Max eyes, Jade eyes). Ask her again for
  anything else.
- When Astra hits its limit, tell Jade at once (she may spend a reset) and launch an Opus cover from its handoff.
- Astra rarely writes lessons: mine its log for them.
- **Gate:** delivered build that passes the bar's primary cells, judged by fresh Opus judges.

## Stage 4. Opus refinement waves
- **Shape:** one coordinator (no building) + one Opus lead per character, each running up to 3 parallel forks, one per
  region (eye, nose+lips, ear, jaw/neck silhouette, hair outline, skin tone). At most 3-4 leads on one GPU.
- **Rounds are ordered by Jade.** This project: fixed views (front, 3/4) -> profile -> orbit + expressions.
  Each round has a short brief (docs/briefs/profile_round_2026-12-06.md, orbit_expr_round_2026-12-06.md).
- **Each lead:** measure first (per-region LPIPS/IoU/dE, fresh judges list tells), rank regions, fork, then:
  - judges are fresh vision subagents, position-balanced (both A/B orders must agree; discard runs with >70 % one
    side), own seed per pack, pixel-diff first;
  - merge winners as **exact unions** (frozen per-fork data applied in a fixed order; rebuild must be bit-exact);
  - **whole-head check** of the merge against the previous pin before delivery;
  - guards: primary cells stay 39/39; fixed-view LPIPS may not rise > ~.002 without a judge win there.
- **Delivery:** record rollback, republish the page, `echo TAG > docs/pages/faces_local/pin_<char>.txt`,
  `bash tools/update_faces.sh`.
- **Checkpoints:** dated lines in engine/checkpoints/<char>.md after every judge result; a
  `**<round> HANDOFF (...)**` line with start build, best tag, recipe command, traps and a too-hard list.
- **Context exhaustion:** leads do run out. The coordinator launches a "cover N" lead from the last HANDOFF line.
- **No hard stop** unless Jade sets one: go until no region has a judged win in reach.
- **Wave cost/time:** 2.5-3 h per wave; 10 lead rounds across three characters overnight 12-05/06.

## Stage 5. Hard-items queue to Astra
- File: docs/astra_queue.md. Sections: Running / Queued (top = next) / Needs Jade's approval / Done.
- Leads append an item after real Opus attempts fail (two tries is the usual bar). Out-of-scope items go under
  "Needs Jade's approval" and are not worked until she rules.
- One item at a time, launched right after each reset. Next item only after the exit marker appears in the log.
- **Region lock:** while Astra works a region of a character, no Opus lead touches it.
- Astra's candidate is judged and folded in by the character's Opus lead (Max aw3i: 9-0-3, adopted; aw1glint: lost
  on stills, not adopted).

## Coordinator duties (on each report)
1. Commit with `git add` limited to touched paths, no binaries. Push only if Jade has approved pushing for the project.
2. Pin the build and run tools/update_faces.sh.
3. Add lessons to the method skill before its "- Agents run out of context on long rounds:" line (re-read just
   before editing; others edit it), then cp to ~/.claude/skills/character-face-match/SKILL.md. Also into any
   Astra brief.
4. Relay findings to running leads (SendMessage) and into Astra's next prompt.
5. Update docs/COORDINATOR_HANDOFF.md: Running now, Latest builds, Morning report at the top after overnights.
6. Notify Jade when Astra or Claude usage limits hit, with the reset time. Decisions only she can make go on the
   decisions page (open cards only, newest on top).

## Shared infrastructure
- **GPU:** one blocking lock, /tmp/vibesong-gpu.lock, short holds. Never wrap a script that takes the lock itself
  (godot/render.sh does). Remove a stale lock only when no Godot/torch runs.
- **Godot:** every project.godot has `window/size/no_focus=true`; launch with `--position 7680,2160`. Jade works on
  the same machine.
- **Disk:** check `df` at each wave. Leads delete only their own rejected tags, by name. Never glob-delete build/.
  Never delete pinned, delivered or recipe-input tags. Anything else: ask Jade.
- **Review pages:** in the desktop app's browser pane file:// pages don't load images. Serve the repo with
  `python3 -m http.server 8765 --bind 127.0.0.1` via .claude/launch.json ("pages") and open
  http://127.0.0.1:8765/docs/pages/... Use docs/pages/_lib/abswitch.js, cache-bust, version label.
  Faces page: docs/pages/faces_local/ (pins + optional preview_<char>.txt "TAG|label").
- **Commits:** scripts, docs, checkpoints, page html/jpg. Never glb/blend/npz, venvs or page mp4 hard links.
- **Privacy/spend:** real photos never leave the machine. fal and paid tools need a cap in the brief. Name proven
  paid tools (Faceit, R3DS Wrap) with price up front.

## Templates (copy, then fill)

Lead brief (real example: docs/briefs/max_character_r1_facematch_opus.md):
```
You are an expert professional character artist. Character: <char>. Turnaround: assets/concepts/<char>_turn_rN.
Method: skill character-face-match. Checkpoint: engine/checkpoints/<char>.md (read newest HANDOFF).
Start build: <TAG>. Tags: <prefix>*. Work dir: work/<char>/ only.
Rulings (never re-litigate): <list>. Astra is on <region>: don't touch it.
Forks: up to 3 parallel Opus subagents, one region each. Judges fresh + position-balanced.
Deliver: exact-union merge, whole-head check, pin + update_faces.sh. HANDOFF lines early and often.
Too-hard items -> docs/astra_queue.md. No commits. Stop: <time or "no hard stop">.
Final reply (<250 words): tag, guards, deltas, judge tallies, too-hard list.
```

Round brief (real example: docs/briefs/orbit_expr_round_2026-12-06.md):
```
ROUND GOAL (Jade <date>): <views/regions>. MEASURE FIRST: <renders + judges listing tells>.
GUARDS: <primary cells, LPIPS tolerance, continuity check>. SHARED RULES: GPU lock, no_focus, disk, photos.
ASTRA: queue file + region lock. CONTEXT: HANDOFF lines. DELIVERY: as previous lead. STOP: <rule>.
```

Astra prompt (real example: work/max_r1/astra_w4_prompt.txt):
```
Your usage has reset (<time>). Single problem: <one tell, views, yaw/pitch>.
What Opus tried: <tags + tallies>. Base build: <TAG> (recipe <path>). Work in <dir>, tags <prefix>*.
Don't touch: <regions/files other agents own>. How to check: <renders, zoom, guards>.
Write your handoff line early and often (usage windows are short). Finish with <REPORT.md> and touch <done file>.
```

Queue entry (in docs/astra_queue.md under Queued):
```
N. <CHAR> <REGION>: <tell, views>. Opus tried: <tag tally, tag tally>. Why hard: <root cause>.
   Start build <TAG> (recipe <path>). Probes/tools: <paths>. Don't touch: <regions>.
```

## What went wrong, and the fix
- **Usage pauses** (three in one night; Astra limits after 4-22 min): every stage resumable from files, HANDOFF lines
  after each result, resume scripts with bumped exit markers, tell Jade right away.
- **Disk crunch** (down to 2.6 GB; a cleanup agent deleted beyond its approval): per-lead budgets, delete own
  rejected tags by name only, lists of what was deleted, more disk early (moved repo to a 3.6 TB drive).
- **Judges biased by position** (3 of 4 picked "A" on many-small-edge changes): both orders must agree, discard
  >70 % one side, stack A-over-B for small regions, pixel-diff first.
- **Leads running out of context:** short tool output, delegate render/score loops to forks, cover leads from HANDOFF.
- **Orphan forks after a lead ends:** a lead's forks keep running after it stops and collide with the cover's new forks (same tag prefix, `rm -f build/TAG*` deleted the other's builds; Charlie 2026-12-06). Before launching a cover, list running agents and stop or adopt the old forks; give every fork a unique tag prefix; never glob-delete another prefix.
- **Renders differing between runs:** freeze each fork's result as data (npz), rebuild bit-exact, pixel-diff the
  untouched views, pin by tag.
- **Drawings that conflict between views** (Max throat corner, chin height; Jade throat tab): record it in the
  turnaround README, pick one view or use view-gated shape keys, and put the choice on the decisions page for Jade.
