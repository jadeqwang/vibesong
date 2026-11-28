# bakeoff/godot2: vibesong's playthru Godot project (configs only so far)

Written 2026-11-28 (playthru wiring pass). Translation of `bakeoff/godot/scripts/{main,hero}.gd` constants into the toolkit's config
formats (run / character / instrument / shots / presets). The old project `bakeoff/godot/` is untouched and stays the reference.

Not here yet (needs the world port, owned elsewhere): `set_82_86.tscn` (causeway, cypresses, temple, glyph; run.json points at
`res://set_82_86.tscn`), `project.godot`, `addons/playthru` link, the look preset. Until then use a scratch project (see
docs/playthru_usage.md "Run the configs headless"): `project.godot` from the toolkit example, a stub empty Node3D set scene, and
`addons` symlinked to `~/Documents/playthru/godot/addons`.

Files: `run.json`, `shots.json` (show/trio tracks from `../common/scene_82_86.json`), `cast/{max,charlie,jade}.json`,
`instruments/{strat,acoustic}.json`, `presets.json` (v6, v7 default). Paths relative to each file.

Known approximations: Charlie's hair/hat constants copied from the old checkpoint notes, not re-verified against `main.gd`;
`solve_range` is the numeric value of the old `max(present_from, tA-0.4)`; natural-layer params = hero.gd/guitar_natural.gd P3.
First run through these configs (scratch project, stub set, preset v7 incl. windowed strap v2, 120 Hz, 81.4-86.38) vs
`bakeoff/godot/out/v7/godot.pose.json`: playthru qa gives 129 verdicts, 0 differ; joint positions at identical times, mean 0.41 mm (max),
0.36 mm (charlie), 2.8 mm (jade; one frame at t=82.308, RightToeBase 407 mm, otherwise p99 54 mm); max 21 / 20 mm. The headless
no-strap run (`--strap v2` omitted) differs only in 8 strap rows (expected). Details: docs/playthru_usage.md.
