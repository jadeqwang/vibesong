# Handoff 2026-11-28 (round 3): Godot move under way, playthru live

Read this first. Tree clean and pushed in both repos. Nothing running. Spend today $0 (fal ledger still $29.00).
Older context: docs/handoff_2026-11-28_round2.md (today's log), docs/plan_godot_toolkit.md (phases; has the scope change),
~/Documents/playthru/CHECKPOINT.md (private, gitignored: Phase 1 details, smoke-test commands, Phase 2 deferred list).

## Decided today (Jade)
- Phase 0 blind A/B: couldn't tell -> go Godot. World: FULL PORT (GDScript world builders, not the engine as a baker).
- SCOPE: everything before THE TURN (80.815 s, the 2D pixel acts) stays the current engine render, never ported. Godot = 3D only.
- Turn join: Godot from **81.367 s, 4-frame crossfade** (20/40/60/80 %), 100 % Godot from 81.500. Jade watched every variant on
  docs/pages/turn_join_local/ (tj1) and couldn't tell them apart -> closed. Tools + re-run: bakeoff/turn_join/, engine/checkpoints/turn_join.md.
- v7 stays the trio-walk default.
- playthru: MIT, copyright "Jade Wang"; fal_call.py stays (key only from env / ~/.config/fal/env, never printed — verified).

## Done today
- **playthru Phase 1** pushed: https://github.com/jadeqwang/playthru (public; commits f6ec57c, d723f29; CI scan green). Modules:
  qa/ (parity with bakeoff/qa: 123 verdicts + 1824 numbers identical on godot_v7), review/ (new/add-version/build/check, blind mode),
  godot/addons/playthru/ (look, character, instrument, fret hold, strap, camera, music clock, pose dumper, runner), cast/, motion/
  (catalog schema + downloaders, no data), templates/. Pre-commit hook runs tools/scan.py (secrets/assets/paths/names; the name deny
  list lives at ~/.config/playthru/name_denylist.txt, so CI skips the name scan; LICENSE copyright line is exempt).
- **Transparency bug fixed** (found by the turn-join test: the post quad painted out every transparent prop, e.g. the causeway's yellow-tick
  ruler): playthru Look (post quad render_priority -128 + new voxel_world_unlit_cutout.gdshader; look_smoke now renders a cutout + a
  glow, checked by eye) and bakeoff/godot_look/look (now ON by default; `--transpfix 0` = old l3). The l3 look-test renders/metrics were
  NOT re-run with the fix (16 min GPU); the turn-join j2 run shows it improves dE (81.40: 1.99 -> 1.78).

## Next session: suggested order (ask Jade which; all $0)
1. **Wire vibesong to playthru** (low risk): write the vibesong-side configs proposed in playthru CHECKPOINT.md (playthru.project.json,
   cast cfg/<id>.playthru.json x3, motion_bakes/picks, Godot run.json/shots.json/instrument + presets v6/v7), then run playthru qa/review
   on the v7 renders and confirm parity with the old tools. After that, new pages use `review.py add-version`, not page_patch scripts.
2. **Full world port, start**: GDScript builders for the act-3 3D world (source engine/src/scenes/act3/world/build.js + turn props),
   diffed against the engine export (bakeoff/godot_look exporter = oracle only) with tools/metrics_run.py; first target = 81.367–86.385
   rendered natively in Godot at parity with the l3/tj1 numbers. Estimate ~5–10 agent-days for act 3; then native scene behaviour
   (switches, shatter, sparks, HUD replayed from dumps today) ~1–3 days per act.
3. **Phase 2 addon**: swap homebrew for built-ins (TwoBoneIK3D palms, generic instrument + strum driver, Jolt straps/hat throw, Path3D root
   motion, MusicTimeline, camera rigs, Movie Maker presets). Full deferred list in playthru CHECKPOINT.md.
4. Second half then ports act by act (Phase 5); each act: engine render = reference, QA green, Jade A/B on a local page.

## Open / known issues
- Look: GTAO dark speckles on curved surfaces (visible on the smoke capsule). Far shadow edges residual from Phase 0.
- Godot-rebuild fix list (Jade round 1 + 2): Max armpit light-blue patch; Charlie pale temple patch + jagged nape collar; Jade's 7
  Godot-only pops; Charlie's Godot fret wrist 34.3° (limit 30).
- Turn join: one cypress dark green in engine vs pale in Godot at 81.833 (after the join; paint-state replay).
- QA debt: feet-slide counts heel-toe roll (recalibrate); knee at heel strike 18–21° vs real 2–16°; Godot Max strap pen 9 mm WARN;
  Charlie hat-throw start offset / elbow pop 84.75; Max Strat high/tilted; mitten fingers limit chords to A5.
- Render cost: Godot look ~16 min per 5 s 540p (show cam) on the shared 3090 — strictly sequential with the "proof" session.

## How Jade likes to work (unchanged; see memory dir)
Delegate to background agents, relay conclusions; agents $0 unless approved, checkpoint with timestamps, no commits (coordinator commits).
Reviews by watching switchable 540p variants (abswitch / playthru review). Decisions via media/decisions.html (Copy my answers -> chat;
take-in steps in docs/handoff_2026-11-28_round2.md). Deletes outside scratchpad: give her a `! rm ...` line.
