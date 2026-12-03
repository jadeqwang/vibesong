# Faceit headless spike (2026-12-03) - DONE

Question: can agents drive Faceit 2.3.73 end to end with `blender -b`, or does Jade have to do some steps by hand?
Answer: **all of it runs headless.** The one interactive step (landmark placement) is replaced by a script; 52 ARKit shape keys baked.
Work dir: `bakeoff/faceit_spike/` (tools/ tracked, out/ + *.blend gitignored). CPU only, $0, nothing committed.
Rerun everything: `cd bakeoff/faceit_spike && ./tools/run_all.sh` (~9 s wall).

## Test head
A neutral CC0 MakeHuman head built by MPFB2 (`tools/s01_head.py`), cropped at the neck, with MH high-poly eyes, teeth_base and tongue01.
No character .glb was touched.

## Step table
| Faceit step | Headless? | How |
|---|---|---|
| Register objects | yes | select parts, `faceit.add_facial_part('EXEC_DEFAULT')` |
| Assign vertex groups (main, L/R eyeball, upper/lower teeth, tongue) | yes | `faceit.assign_group('EXEC_DEFAULT', vertex_group=..., is_pivot_group=True for eyeballs)` in object mode assigns the whole object, so multi-part proxies are split into one object per group first (Eye.L/R by x sign, Teeth.U/L by loose part z) |
| Generate landmarks (`faceit.facial_landmarks`) | **no** (modal, mouse-driven; its execute needs `context.area`) | replaced: load `facial_landmarks` from Faceit's `resources/FaceitLandmarks.blend` (41 verts plus a mirror modifier) |
| Place landmarks (chin/height/width + edit-mode fine-tune) | replaced | CPU Cycles orthographic front render -> MediaPipe FaceLandmarker (478 pts, `uv run --with mediapipe`, model `face_landmarker.task`) -> 31 of the 41 template verts mapped to MediaPipe indices (eye lids/corners inset 4%, lips, brows, nose, chin, jaw contour) -> thin-plate-spline warp for the other 10 -> midline x=0 |
| Project landmarks (`faceit.project_landmarks`) | partly (calls `view3d.view_selected`) | replaced: +Y BVH raycast onto the main mesh (same as Faceit's Y shrinkwrap), set `lm["state"]=4`, `scene.faceit_asymmetric=False` |
| Eye/jaw pivots | yes | automatic from the eyeball vertex groups inside generate_rig (`PivotManager.initialize_pivots`) |
| Generate rig | yes | `faceit.generate_rig('EXEC_DEFAULT')` -> FaceitRig, 199 bones |
| Bind (smart weights) | yes | `faceit.smart_bind('EXEC_DEFAULT')` -> 83 DEF groups |
| Load ARKit expressions | yes | `faceit.append_action_to_faceit_rig('EXEC_DEFAULT', expressions_type='ARKIT', load_method='OVERWRITE')` -> 52 expressions |
| Bake shape keys | yes | `faceit.generate_shapekeys('EXEC_DEFAULT')` -> Head has Basis + 52 ARKit keys (other parts get their own) |
| ARKit mocap import (Live Link Face CSV; Audio2Face JSON uses the same importer base) | yes | `faceit.load_live_link_face_csv_file(filepath=...)` then `faceit.import_epic_mocap` EXEC: shape-key action created (tested on a synthetic CSV) |
| Init retargeting list | yes* | `faceit.init_retargeting` fills the 52 targets, then throws on a UI redraw (`context.area` None); ignore the error |

Gotcha: after baking, Faceit leaves `faceit_bake_test_action` on the shape keys. It overrides any values you set, so clear `shape_keys.animation_data.action` before rendering or exporting.

## Evidence
- `out/s04_log.json` (per-step result), `out/shape_keys.json` (53 names), `out/landmarks.json`
- `out/contact_sheet.jpg`: landmark overlay front+side, neutral, jawOpen, blink L/R, smile L/R, funnel, pucker, brows, eyeWide, cheekPuff, frown, mouthLeft, mouthClose, upperUp, rollLower, sneer, squint.
  All show the right deformation on the right side. Raw quality notes: jawOpen at 1.0 is very wide; eyeWideLeft shows the lid
  pulling off the iris edge; puff/rollLower are subtle. That is normal Faceit-default amplitude (tune per expression).

## Recipe for route B
1. Build the head copy; split eyes/teeth/tongue into one object per Faceit group (or write the vertex groups directly).
2. Front ortho CPU render -> MediaPipe -> landmarks (s02, s03, s04 landmark block). For a cute/stylised head, check MediaPipe
   still finds it; if eyes are oversized, the eye-loop mapping still uses lid points, so it adapts.
3. generate_rig -> smart_bind -> ARKIT (+ PHONEMES and TONGUE sets for singing visemes, same operator) -> generate_shapekeys.
4. QA: contact sheet (s05/s06). Tune expressions only where the sheet shows problems.
5. Optional human step: landmark fine-tune in the GUI (only if the sheet shows misplaced lids/lips), about 5-10 min per character.
