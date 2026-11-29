# Handoff 2026-11-28 (round 4): playthru wired, act-3 world native in Godot, eyeball check

Read this first. Both repos committed; vibesong not pushed (local only, as before), playthru pushed. Nothing running. Spend today $0.
Older context: docs/handoff_2026-11-28_round3.md. Machine is SHARED with another Claude session (different music video):
GPU renders go through `flock /tmp/vibesong-gpu.lock <cmd>` after checking `nvidia-smi`; the disk ran down to 1.6 GB free
mid-session (60 GB free at the end), so keep outputs small.

## Done this session
- **Item 1, vibesong wired to playthru** (48a7dee; log engine/checkpoints/playthru_wire.md, how-to docs/playthru_usage.md).
  Configs: playthru.project.json, bakeoff/common/tools/cfg/{max,charlie,jade}.playthru.json, bakeoff/common/motion_{bakes,picks}.json,
  bakeoff/godot2/ (run/shots/presets v6+v7/cast/instruments). QA parity with the old tools: 0 differences on godot v7, engine v7,
  engine current, r15_v2. `review.py add-version` works on pages made with `review.py new`; hand-built pages (no review.json) crash it ->
  re-create with `new`. arm_report has no defaults: pass `--from 82.4 --to 86.38 --characters max,charlie --skip charlie:84.6,85.45`.
- **Item 2, native Godot act-3 world** 81.367–86.385 (51baee7 gw1, dcf3c65 gw2; log engine/checkpoints/godot_world_port.md has re-run
  commands). Project bakeoff/godot_native/, builders in builders/act3/, renderer look/native_main.gd `--native all`.
  All 256 world objects built natively (gw2 added the parachute canopy + chute figures via a sprite voxeliser); only the sky is Godot's own.
  Geometry exact vs the oracle export; world dE vs engine v7 2.218 (oracle 2.224, l3 2.28), SSIM .922. Page
  docs/pages/godot_world_port_local/ (gw2: engine | oracle | native gw1 | native gw2). Build output cached in gitignored cache/ (Jade OK'd).
- **playthru** pushed: ee13b17 (world/ helpers rng, m4, geo, color3, voxel_mesher, shape + README; three.js MIT notice added to
  NOTICE.md / docs/ATTRIBUTION.md; CI scan green) and eab15a0 (world/sprite_voxel.gd; scan 0 findings).
- **Eyeball check** page docs/pages/eyeball_check_local/ (2026-11-28i, 4b87d76; log engine/checkpoints/eyeball_check.md):
  A rebuilt cast/motion vs shipped: Max + 6 motion clips identical; Jade identical once the config source was fixed (done, it pointed at
  the rejected A-pose jade_hy31); Charlie hatless hair differs slightly (playthru hair_variants, not only cheekfix): 18–50 px after cap-off.
  Guess: not visible. B Charlie cheekfix off: thin pale sliver before the ear; visible only in a face close-up. C Jade right leg snaps ~40 cm
  in one frame at 82.31 s IN THE SHIPPED GODOT v7 TOO (not in engine v7). Cause likely hero.gd `_feet()` releasing the foot lock with no blend
  when the heel lifts. Guess: clearly visible in the trio cam.

## Waiting on Jade (she has the eyeball page open)
1. Fix Jade's toe snap (blend the foot-lock release in hero.gd / playthru foot lock) and sweep her other 6 Godot-only pops?
2. Add Charlie's `cheekfix` (and the hair_variants difference) to the playthru cast schema?
3. Add the walkreal / carriage vB2 clips that v7 actually uses for Max/Charlie to motion_bakes.json?

## Next options (all $0)
- Native scene behaviour for 81.367–86.385: raises, switches, shatter, bursts, HUD and paint are still replayed from oracle tracks;
  port turn.js + scene updates (~1–3 agent-days).
- Native render cost: 1531 s vs 968 s oracle per clip (no per-shot culling) -> per-chunk meshes with visibility ranges.
- Addon tidy-up: move canvas emulator, Earcut, V8 hypot, Actor voxeliser helpers from props_w.gd into playthru (~0.5 day).
- Rest of act 3 from 86.385 (k08b world pass), then acts 4–5, same oracle-diff method; Phase 2 addon (round-3 handoff item 3).

## Open / known issues (carried over)
See round-3 handoff "Open / known issues" (GTAO speckles, Godot-rebuild fix list, cypress paint state 81.833, QA debt).
New: godot2 configs have no set scene / project.godot yet (godot_native is where the world lives; wire godot2 to it).

## How Jade likes to work (unchanged; see memory dir)
Delegate to background agents, relay conclusions; agents $0 unless approved, checkpoint with timestamps, coordinator commits.
Reviews by watching switchable 540p variants. Deletes outside scratchpad: give her a `! rm ...` line.
