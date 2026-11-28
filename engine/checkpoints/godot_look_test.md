# godot_look_test: Phase 0 look test (Godot vs engine voxel world look, 81.4-86.38 show + trio), started 2026-11-28 ~04:40
Brief: docs/plan_godot_toolkit.md "Phase 0". Own dirs: bakeoff/godot_look/ (Godot project + tools), docs/pages/godot_look_local/.
Rules: $0, no edits to engine src / shared GLBs / bakeoff/godot scripts / other pages; sequential renders (shared 3090); no commit.
Reference: engine v7 renders engine/out/dev/engine_gltf/clips/{show,trio}_v7.mp4 (960x540 30fps, mblur 8 shutter 0.33, --look k08b+cs).
## Log
- 04:40 read plan/handoff/godot_v6/v7/world_look + engine src look/post/materials/voxel/env. NOTE: 81.4-86.38 < H2_T0 86.385,
  so the k08b LookPass is OFF for this shot (begin() returns null); what applies = base Post chain (GTAO, atmos, rays, DOF, bloom,
  final ACES/grade/pixel/outline/palette/vignette/grain) + colour script (+cs) + paint.js applyPaint (plaster) on world materials.
  Plan: M1 engine-side dump (puppeteer: scene graph -> glTF + sidecar json of materials/lights/post uniforms/camera per frame),
  M2 Godot project bakeoff/godot_look (heroes via symlinked bakeoff/godot/scripts, read-only), M3 match passes, M4 metrics + page.
- ~05:00 M1 DONE (engine-side export, tools in bakeoff/godot_look/tools/):
  eng_page.mjs (opens engine exactly like gltf_cast/render.sh v7 + hooks post.render), probe.mjs (scene listing),
  dump_frames.mjs (per output frame: every sub-frame camera of --mblur 8 + dynamic-state diffs + globals) -> out/frames_trio.json (trio cam = trio.mjs override),
  export_world.mjs -> world/{manifest.json, frames.json, bin/, tex/, shaders/} (show-cam run; 16.8M verts used, 257 objects, triangles culled to
  show+trio frustums + sun-shadow sweep), filter_vis.py (drop the 86.4 frame = cut to act3.drop), tracks.py -> world/tracks.json (per-object
  visibility/matrix/material timelines, lights, per-frame globals), dump_bursts.mjs -> world/bursts.json (3 Burst particle meshes per sub-frame),
  prep_godot.py -> world/gd/*.bin + index.json + world/png/ (Godot-ready arrays, CW winding, multimesh buffers). world/ is ~1.4 GB, regenerable.
  Facts: k08b LookPass off (<86.385) but CS on (sat3d .3 plaster tint .75 protSat .8, heroes/csTag exempt via alpha 0.5 mask); final: ACES expo .6
  (x1/0.6), sat 1.12, contrast 1.13, grade 1, vignette .38, grain .016; params ao 1, atmos .5 distOffset 650, rays .35, dof .15, bloom .35 (th 1.2,
  r .6). Lights: sun dir 3.6 (1,.68,.39) PCFSoft 4096 ortho +-700u, fill dir .95 from cam+200y, hemi .3, env PMREM of sky x0.55. r5 column cull
  active (54 columns). VOID wall shatter (InstancedBufferGeometry + shader), Burst particles, flying voxel bugs, parachute figure.
  Calibrated: Godot DirectionalLight energy E => albedo*E (three: albedo*I/pi) -> energy = I/pi; Godot sky ambient L => albedo*L (= three env).
- 05:33 M2+M3 (Godot project bakeoff/godot_look/, own copy of the bake-off hero scripts = snapshot of bakeoff/godot/scripts md5-identical
  at 05:00; heroes run with the v7 preset flags). look/look_main.gd builds the world from world/gd (1 s for 16.8M verts), heroes, and a
  nested SubViewport chain: SV3D (HDR, MSAA4, Godot lighting + shadows) -> post3d quad (port of GTAO + DOF + ATMOS + god rays) ->
  Unreal-bloom port (highpass + 5 mips h/v + composite) -> SVACC (8 sub-frames accumulated, = engine --mblur 8) -> final (ACES/grade/
  colour script with a hero/csTag mask pass, vignette, grain). Shaders: look/shaders/{world.gdshaderinc (MeshStandard+triplanar+paint
  +r5 cull+hero fill/rim), sky, sea, voidwall, post3d, bloom_*, accum, final}. Debug: gstill.sh <cam> <frame> <mode> vs
  tools/eng_still.mjs (modes full/nopost/noatmos/noao/sun0/fill0/amb0 combos), tools/cmp_still.py (sheet + metrics), tools/imgmetrics.py.
  Fixes found by A/B of light-isolated stills: Godot ignores ambient_light_energy for the sky part -> envInt applied in the sky shader's
  radiance pass (+ hemisphere light folded in as two-tone radiance); Godot light colours are sRGB -> linear_to_srgb(); NaN from the
  GTAO port -> sane(); tracks.py diffs are vs BASE (state = base + diff, not cumulative); texture swaps (switch faces) via
  tools/dump_maps.mjs; causeway chunk saturation (turn.js roadState closure) recomputed in Godot; Godot glow replaced by the Unreal bloom port.
  Still f46: nopost dE2000 2.1 / SSIM .90; full dE 2.3 / SSIM .82 (AO noise + hero pose diffs). f30 noao dE 1.46.
- 05:33 RUNNING ./render_look.sh l1 (out/l1/{show,trio}.mp4 + per-frame f/m pngs; log out/render_l1.log)
- 05:53 l1 render done (show 964 s, trio 208 s for 150 frames x 8 sub-frames). tools/metrics_run.py l1 -> out/l1/{metrics.json,csv,summary.md,
  stills_<cam>.jpg, stills/}. l1: show world-only dE2000 2.50 / SSIM .907, trio world-only dE 3.31 / SSIM .830 (full frame 3.04 / 3.90).
  Found + fixed after l1: (1) the engine's 2D HUD shatter overlay (turn_ui.js, drawn after post) -> tools/dump_ui.mjs plates world/ui/u*.png
  (16 frames), composited in final.gdshader; (2) material dicts were not interpolated across sub-frames (void-wall shards had no blur);
  (3) the engine's sun shadow is an ortho box +-700 u around the heroes (nothing beyond is shadowed): Godot shadow max distance set per
  frame to cam->target + 700 u (trio temple: sun-only dE 3.35 -> 1.28). Godot SSAO/glow replaced by ports (GTAO, Unreal bloom) earlier.
- 05:57 RUNNING ./render_look.sh l2 (log out/render_l2.log). Page tool: tools/make_page.py <tag> <version> [findings.html].
- 06:18 l2 done (+UI plates, sub-frame dict interpolation, shadow box). l2: show world-only dE 2.28 / SSIM .920; trio 2.61 / .872 (full 2.86 / 3.38).
  Baselines (same metric tool): engine v6 (mw1) vs engine v7 = noise floor: world-only dE 0.96 (show) / 1.27 (trio);
  old Godot bake-off v7 (plain-block set) vs engine: world-only dE 34.6 / 36.3. -> out/base_mw1/, out/base_bk7/.
  l3 changes: final-pass grain seeded like the engine (GL frag coords + frame uTime), GTAO 2 rotations/pixel. RUNNING ./render_look.sh l3.
## HOW TO RESUME / RE-RUN (all from bakeoff/godot_look/)
- Engine side (only if the engine scene changed; sequential GPU): node tools/dump_frames.mjs --cam trio --out out/frames_trio.json;
  node tools/export_world.mjs --out world --trio out/frames_trio.json; python3 tools/filter_vis.py world; python3 tools/tracks.py world;
  node tools/dump_bursts.mjs world/bursts.json; node tools/dump_maps.mjs world; node tools/dump_ui.mjs world/ui; .venv python tools/prep_godot.py world.
- Godot render: ./render_look.sh <tag> [--ao_k 0.8 --shadow_box 700 ...]  -> out/<tag>/{show,trio}.mp4 (+ f/m pngs per frame).
- Debug stills: ./gstill.sh <cam> <frame> <mode..> vs node tools/eng_still.mjs out/estill <frames> <cam> <modes>; .venv python tools/cmp_still.py out.jpg e.png g.png ...
- Metrics: .venv python tools/metrics_run.py <tag>  (baselines: metrics_run.py base_mw1 engine:mw1 <masktag>; base_bk7 path:<dir> <masktag>)
- Page: .venv python tools/fill_findings.py <tag>; .venv python tools/make_page.py <tag> <version> out/<tag>/findings.html; node tools/pagecheck.mjs <page>
- 06:40 l3 DONE (final for this round; same as l2 within 0.01 dE). Page docs/pages/godot_look_local/index.html, version 2026-11-28gl1
  (blind A/B, X/Y random per load + guess/reveal, stills sheets, metrics table, per-frame strips, findings). pagecheck OK (tools/pagecheck.mjs).
  bakeoff/godot_look/.gitignore keeps world/ (1.4 GB) + out/ (2 GB) + .godot/ out of git (all regenerable). Nothing committed.
## RESULT (l3, 150 matched frames per cam, both decoded from mp4)
| cam | region | SSIM mean (min) | dE2000 mean (p95 of frames) | dE p95 px (mean) | hist intersect | dL* mean |
|---|---|---|---|---|---|---|
| show | full frame | 0.889 (0.847) | 2.87 (3.56) | 8.1 | 0.885 | +0.11 |
| show | world only | 0.920 (0.857) | 2.28 (3.18) | 5.9 | 0.891 | -0.12 |
| show | heroes (dilated mask) | | 4.17 | | | |
| trio | full frame | 0.836 (0.803) | 3.37 (3.67) | 9.7 | 0.872 | +0.32 |
| trio | world only | 0.876 (0.852) | 2.60 (3.16) | 6.9 | 0.879 | -0.06 |
| trio | heroes (dilated mask) | | 4.52 | | | |
Baselines: engine v6(mw1) vs engine v7 world-only dE 0.96 (show) / 1.27 (trio) = metric noise floor; old Godot bake-off set (plain blocks) 34.6 / 36.3.
Stills (no mblur) f46: sun-only dE 1.32, fill-only 1.03, ambient-only 1.86, nopost 2.10; f30 nopost 1.61, noao 1.46.
OUTCOME (b): close, except (1) world is the engine's export, not rebuilt in Godot (keep engine as world baker: generalise exporter ~1-2 days;
or port builders ~5-10 days for act3), (2) scene behaviour replayed from dumps (native re-authoring ~1-3 days/act), (3) match needs the ported
post stack, not Godot built-ins (package as playthru Look addon ~0.5-1 day), (4) residuals: AO noise, far shadow edges, shatter frames (<0.5 day each),
(5) heroes differ (Godot v7 cast motion, Charlie cap beige vs dark) = blind-A/B giveaway but bake-off track, (6) render 954 s show / 208 s trio per 5 s 540p.
NEXT (if Jade wants more): tune residuals; Phase 1 extraction of look/ + tools/ into playthru; generalise export_world.mjs to any scene/time range.
