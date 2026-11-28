# Handoff 2026-11-28 (round 2): receive Jade's decisions on Phase 0 + v7

Read this first. Tree is clean and pushed (last work commit 8a4cb52). Nothing is running. Spend this round $2.32 (fal ledger $29.00).
Older context: docs/handoff_2026-11-28.md (full log of the night), docs/handoff_2026-11-27_engine_v6.md, docs/plan_godot_toolkit.md.

## What Jade will do
Open `media/decisions.html`, answer the 4 round-2 cards, press "Copy my answers", paste into the chat. The paste starts with
"Decisions (from vibesong media/decisions.html):" — that pasted text is Jade's answer; act on it.

## How to take the answers in (same as round 1)
1. In media/decisions.html: move the answered cards out of `D` (leave `let D = [\n\n];` if all are answered), add a round to `DONE`
   (`DONE_DATE` = "<date> (round 2)"; keep the round-1 entries), set the intro `<p class="note">` to "No open questions right now
   (round 2 answers taken in, <date>)", bump `KEY` ('vibesong-decisions-v3' -> 'v4') so stale picks don't show.
2. Record the answers + resulting plan in a new handoff section, point docs/RESUME.md at it, commit + push.
3. New questions later -> new cards in `D` (fields: sec, id, title, ctx, imgs?, vids?, links?, opts, rec; paths via `R('<repo path>')`).
   Headless check: engine/node_modules/puppeteer-core with /usr/bin/google-chrome (`--allow-file-access-from-files`): all cards render,
   no `.missing`, no page errors.

## The 4 open cards and what each answer leads to
1. **p0blind — blind A/B verdict** (page docs/pages/godot_look_local/ gl1).
   - "go ahead" (either variant) -> proceed with the move (cards 2–3 decide how).
   - "tune residuals first" -> one agent on bakeoff/godot_look: AO noise, far-field shadow edges, first 30 frames (shatter), each < 0.5 day;
     re-run metrics (tools/metrics_run.py) + page (tools/fill_findings.py, tools/make_page.py) as gl2.
   - "not close enough" -> write up options (new art direction for half 2 / composite Godot heroes over engine-rendered world) as cards.
2. **p0world — world into Godot**: "baker" (suggested) = generalise bakeoff/godot_look/tools/export_world.mjs (+ state dumps, prep_godot.py)
   to any scene/time range, ~1–2 agent-days. "full port" = GDScript world builders, ~5–10 agent-days for act 3 + 1–3 per act behaviour.
3. **p0next — next step**: "Phase 1" (suggested) = toolkit extraction into https://github.com/jadeqwang/playthru (public, empty) per
   plan_godot_toolkit.md Phase 1 table: cast/ motion/ godot/ qa/ review/ + the Look addon from bakeoff/godot_look/look/ (~0.5–1 day for
   Look alone). Keep vibesong-specific names out of toolkit code. Then Phase 4 = rebuild half 1 in Godot.
4. **v7review — v7 default OK?**
   - "keep v7" -> nothing to do; Charlie's Godot fret wrist (34.3°) goes on the Godot-rebuild list.
   - "fix near-limit arms now" -> one agent: engine Max strum upper arm 36.1° (limit 36, from carriage vB2) + fret wrist 31.2° (limit 30),
     Godot Charlie fret wrist 34.3° (re-solve with bakeoff/common/tools/fret_solve.py against a Godot vB2 dump, add a per-runtime
     `pose_by_carriage` entry in cast.json). Log engine/checkpoints/v7.md.

## Current state, in one place
- **Default shot render (81.4–86.38 trio walk)**: engine `--gltf v7` (= v6 + strap v2 + carriage vB2 + fret hold; table
  engine/src/core/heromodels/cast_gltf_preset.js; any flag overridable, `none` disables). Godot: bakeoff/godot `./render.sh <tag>` uses
  presets.json v7 (`PRESET=v6` for v6). Strap dumps need a window (handled automatically with --strap v2).
- **Review pages**: engine docs/pages/bakeoff_engine_local/ eg12; Godot docs/pages/bakeoff_local/ bk9; carriage docs/pages/carriage_local/ c2;
  look test docs/pages/godot_look_local/ gl1; decisions media/decisions.html.
- **Checkpoints**: engine/checkpoints/{mc_wings_p13, godot_v6, carriage, fret_hold, v7, godot_look_test}.md — each has re-run commands.
- **Deferred to the Godot rebuild (Jade, round 1)**: Max armpit light-blue patch, Charlie pale temple patch + jagged nape collar, Jade's 7
  Godot-only pops, Charlie's Godot fret wrist. Engine hair "helmet" look: let go.
- **QA debt**: feet-slide check counts heel-toe roll (Charlie FAIL ~6.7–6.9 cm is that); Godot Max strap pen 9 mm WARN; knee at heel strike
  18–21° vs real 2–16°; Charlie hat-throw start offset / elbow pop 84.75; Max Strat high/tilted; fused mitten fingers (hand weights) limit
  chords to A5.
- **Credits if shipped**: Veo 3.1 + HY-Motion (motion reference only), 100STYLE (CC BY, Ian Mason) -> docs/credits.md.
- **Git**: heavy regenerable outputs are gitignored (Godot out/, pose dumps, cast/carriage GLBs ~2.4 GB, *.blend, *.bak, godot_look world/ out/).
  No LFS; those stay local only. Paid-source raw downloads in bakeoff/common/_raw/ have no off-machine backup (offer R2/Drive if asked).

## How Jade likes to work (see memory dir too)
- Delegate to background agents; relay conclusions, not raw output. Agents: $0 unless approved, checkpoint with timestamps, no commits
  (coordinator commits only the finished agent's files; exclude other agents' in-progress files).
- Another Claude session works on a different music video ("proof") on this machine: one RTX 3090 shared -> renders strictly sequential.
- Jade has a 5-hour usage window; she may ask to pause until it resets (pause agents at a clean point with a PAUSED/NEXT note in their
  checkpoint; schedule the resume with a one-shot CronCreate — session-only, so also note it in the handoff).
- Reviews by watching: switchable 540p variants on one page (docs/pages/_lib/abswitch.js), version label + cache-bust.
- Deletes outside the scratchpad may be blocked by auto mode: give Jade a pasteable `! rm ...` line.

## ROUND 2 ANSWERS TAKEN IN (2026-11-28)
- p0blind: "Couldn't tell / close enough: go ahead with the move."
- p0world: **Full port to Godot** (not the suggested baker): GDScript world builders + native scene behaviour. Estimate ~5–10
  agent-days for act 3's builders + ~1–3 per act behaviour. Because half 1 is rebuilt first, acts 1–2 builders come first (Phase 4).
  bakeoff/godot_look's exporter stays only as the reference/oracle to diff ported builders against (metrics_run.py), not a pipeline.
- p0next: **Start Phase 1** (toolkit extraction into ~/Documents/playthru -> github.com/jadeqwang/playthru, public, empty).
- v7review: keep v7. Charlie's Godot fret wrist 34.3° joins the Godot-rebuild list.
- decisions.html: D empty, DONE round 2 added, KEY v4.

## PHASE 1 (running)
One agent builds ~/Documents/playthru locally per plan_godot_toolkit.md Phase 1 table + the Look addon from bakeoff/godot_look/look/.
Checkpoint: ~/Documents/playthru/CHECKPOINT.md. No pushes by the agent; coordinator scans (secrets, no cast/photos/audio/renders,
no hero names in code) before the first push to the public repo. Licence still OPEN (agent uses MIT placeholder; confirm with Jade).
If interrupted: relaunch with "resume Phase 1 from ~/Documents/playthru/CHECKPOINT.md".

## SCOPE CHANGE (Jade, 2026-11-28, after round 2)
"The part before the transition to the 3D world doesn't need to port to Godot." -> Everything before THE TURN (1:20.81 = 80.81 s,
the 2D pixel acts) stays the current engine render. Godot (and the full world port) covers only the 3D world from the turn on.
Phase 4 therefore = the turn + the rest of the first-half 3D (81.4–86.38 already in Godot); the pixel look need not exist in Godot.
OPEN: how the turn bridges engine -> Godot (full turn in Godot vs a cut/crossfade at a matched frame). Recorded in plan_godot_toolkit.md.

## TURN JOIN TEST (running, Jade OK 2026-11-28)
Coordinator rec: engine 80.815–~81.4, crossfade ~4–6 frames into Godot ~81.40–81.57 (mid-whip, pixel ~3 px, heavy blur; Godot already
at parity from 81.4). Agent renders 81.30–81.75 in both, picks the join frame by per-frame metrics, joined clips ~79.8–83.0.
Checkpoint engine/checkpoints/turn_join.md; page docs/pages/turn_join_local/. Risk: hero parity during the parachute descent.

## PHASE 1 DONE (2026-11-28)
~/Documents/playthru built, NOT committed and NOT pushed (auto mode blocked the local commit; Jade to commit or allow). Smoke tests pass
(qa parity: 123 verdicts + 1824 numbers identical to bakeoff/qa godot_v7; review page builds; Look + Godot addon load headless).
scan.py: 0 secrets/assets/names; 1.7 MB, no media. Details + resume: ~/Documents/playthru/CHECKPOINT.md (gitignored, private).
Before first public push Jade decides: licence (MIT placeholder) + copyright line; keep fal_call.py (paid helper, dry-run default)
public or not. Coordinator defaults: commit .uid files, CHECKPOINT stays private. Proposed vibesong-side configs listed in CHECKPOINT,
not written. Known: Look GTAO speckles on curved surfaces (Phase 2).

## TURN JOIN DONE (2026-11-28) — awaiting Jade
Page docs/pages/turn_join_local/ (tj1; 5 variants in context 79.8–83.0 + quarter-speed 81.2–81.9 + frame strips). Suggested: Godot from
81.367 s, 4-frame crossfade, 100% Godot from 81.500 (mean dE 1.92 vs 2.15 for 81.40+5f; noise floor 0.96; whip moves 10–15 dE/frame).
End the fade by 81.50: sea glitter/railings/sky glow raise the gap from ~81.53. Heroes fine at the join (only Charlie's parachute = same mesh).
BUG FOUND (also in the l3 look test): transparent props invisible in Godot (post quad reads opaque-only screen texture) -> fixed only in
bakeoff/turn_join/look/ behind --transpfix 1 (SCISSOR for alpha-tested; post quad render_priority -128). MUST port to
playthru godot/addons/playthru/look/ (and bakeoff/godot_look/look/). Log engine/checkpoints/turn_join.md. Cypress colour mismatch 81.833.
JADE 2026-11-28: watched all fade variants, can't tell them apart -> DECIDED: use the metric pick (Godot from 81.367, 4-frame crossfade,
100% Godot from 81.500). The seam is invisible; join question closed.
JADE 2026-11-28: MIT, copyright "Jade Wang"; keep fal_call.py (key stays in ~/.config, never printed - verified); allowed git in playthru.
playthru committed locally f6ec57c (scan.py: LICENSE copyright line exempt from the name scan). Push REJECTED: gh token lacks `workflow`
scope (.github/workflows/scan.yml). Jade: `! gh auth refresh -h github.com -s workflow`, then push.
NEXT: port --transpfix (bakeoff/turn_join/look/) into playthru look addon + bakeoff/godot_look/look/ (Jade OK pending).
