# Void objects (Act II set dressing) — CHECKPOINT
Started 2026-11-24. Budget cap 60 gens. Balance at start: 1674.75 remaining (325.25 used).
Rules: no engine/ edits, no commits, no deletes. Scripts: tools/sprites/void_objects/.
## Log
- Frames extracted to _work/frames/f_{t}.png from engine/out/review/full_v4.8.mp4.
- terrain.py (family A, 8 pieces) and programming.py (procedural family B) written; outputs at top level; sheets _work/terrain_x3.png, _work/programming_x3.png.
- Gen batch 1 (10 gens): from_style 64px x16, style = props_void crate/signpost/scaffold/desk_monitor, job 9beb6752-39ef-4377-965d-55889a0f8782 (duck, gizmo, checker cube, signpost, brace, bug, camera, T-pose, spinner, stack, capsule, broken image, semicolon, arrow, crate, cursor).
- Batch 1 DONE: all 16 usable, raw in _work/gen1/g{0..15}.png (order = prompt order), sheet _work/gen1/_sheet.png.
- Gen batch 2 (10 gens, total 20): job da200a33-f02e-47a1-aac9-f7ab45e77d44 -> _work/gen2/ (fallen brace, arrow cursor, warning sign, floppy, error dialog, terminal, hourglass, spawn flag, light gizmo, primitives, magnifier, gear, 404 tombstone, brackets, loop arrow, side bug).
- Batch 2 DONE: all 16 readable (_work/gen2/_sheet.png).
- Gen batch 3 (10 gens, total 30): from_style 96px x4 (style _work/style/scaffold96.png), job 9342bb57-06cd-49b4-8a46-ff6c19534112: giant {, toppled }, hero-size T-pose, blockout stairs.
- Procedural family B now writes to _work/proc/ (alternates); generated versions are primary. Next: genclean.py (dim to graphite ramp, text on sign/crate, spinner 8f, cursor 2f) -> top-level PNGs + manifest.
- Batch 3 DONE: all 4 strong (_work/gen3/_sheet.png). Total gens 30. No more generation planned.
- genclean.py + sheet.py written. Top level = core + reserve; cut/ = rejected. manifest.json has verdict per object.
- Scene findings: after 67.78 the camera is always right of x=-150 (pit at -96) -> no objects possible from the run onward; gate shot stays clean.
  Windows: page sky 41-44.6 (terrain), descent 44.6-47 (ghost, slab_missing+spinner, bug), huddle 47-55.9 (duck at x=-616 floor),
  S1 Charlie shot 61.3-62.9 (giant { top-left, x -876..-844, y 136..184), optional S3 TODO sign (x~-300, bends the build-zone rule).
- Next: mock.py (frames 45, 45.6, 54.5, 62.4, 66, 76) -> previews/void_in_context_*.png; placement.md.
- mock.py written; previews/void_in_context_*.png built and viewed. placement.md written.

## DONE (2026-11-24). Gens used: 30 of 60 cap (3 calls x 10). Balance 1674.75 -> see end line.
Deliverables: top-level PNGs (core + reserve, 31 objects), cut/ (22 rejected), manifest.json (verdict/layer/frames per object), placement.md,
previews/void_objects_sheet_{all,core,reserve,cut}.png, previews/void_in_context_*.png.
Ranking. Core: brace_open_giant, rubber_duck, spinner + terrain_slab_missing (missing_texture_tile), todo_sign, missing_texture_cube, bug_side, axis_gizmo;
terrain: slab3, column, ghost, bits_b. Reserve: brace_close_fallen, tpose_dummy, blockout_stairs, capsule_collider, semicolon_stone, tombstone_404,
text_cursor, null_crate, primitives, warning_sign, arrow_cursor, broken_image, gutter_breakpoint, terrain_tile/brick/step/bits_a. Cut: see cut/.
Rebuild (0 gens): .venv/bin/python -I tools/sprites/void_objects/{terrain,programming,genclean,sheet,mock}.py in that order
(terrain.py once more after programming.py if _work/proc was empty, for terrain_slab_missing).
Nothing under engine/ touched, nothing committed, no PixelLab assets deleted.
Balance at end: 1581.75 remaining (account delta 93 over the session; my receipts total 30, the rest is other agents generating concurrently).
