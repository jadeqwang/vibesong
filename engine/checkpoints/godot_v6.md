# godot_v6: Godot bakeoff up to engine v6 parity (v4 real-mocap walk + strap v2), render out/v6, page "Godot v6", 2026-11-27
Brief (coordinator): port v4 walk (walkreal clips/timemaps) + strap v2 to bakeoff/godot, render show+trio out/v6 (540p review),
qa.sh + guitar_qa strap rows vs engine mw1, page docs/pages/bakeoff_local new default "Godot v6" + engine-v6 vs Godot-v6 abswitch.
Rules: $0, no edits to shared GLBs / engine source, no commits, don't touch carriage files. Renders sequential (shared 3090).
## Log
- start: read handoff_2026-11-27_engine_v6, walk_weight, strap_fix, mc_wings_p13, guitar_natural_godot, bakeoff_godot.
  bakeoff/common/characters/{jade,max,charlie}.glb == engine jade_w/max_w/charlie_w (md5) -> characters already v6.
  v6 engine loads: max_w/charlie_w + {max,charlie}_walkreal{,_song}.glb + timemap_<h>_walkreal.json (LOOPW [0.5,2.1], walk_weight.place,
  no root fit, no SPREAD), jade_w + jade_walkjump_w (== bakeoff anim/jade_walkjump*). Godot n1 = v5-equivalent baseline (--guitar natural).
- 22:30 copied engine walkreal clips + timemaps into bakeoff/common/anim/ (NEW files, cp -p): {max,charlie}_walkreal{,_song}.glb, timemap_{max,charlie}_walkreal.json.
  Backups: scripts/{hero,dumper}.gd.pre_v6.bak, render.sh/qa.sh.pre_v6.bak.
- hero.gd: `--walk real` (clip/timemap/loopw [0.5,2.1] per hero if files exist; _fit_root -> place from tm.walk_weight.place),
  `--spread engine` (engine SPREAD for non-real heroes = Jade), `--strap v2` -> NEW scripts/strap_v2.gd; dump => strap QA rows (old strap too).
  strap_v2.gd: torso sub-mesh sharing the Skin, MeshInstance3D.bake_mesh_from_current_skeleton_pose + TriangleMesh.intersect_segment
  (5-ray ball envelope) for casts, engine sdf (4-nearest samples, grid) for push-out/edge conform/QA gaps; same path construction as engine.
  GOTCHA: bake fails under --headless (dummy renderer registers no skins) -> dumps must run windowed. ~0.25 s/frame extra.
  dumper.gd: props.guitar_<id>.strap {t, rows, pos, gap} at surf samples (guitar_qa.py _strap_rows "engine exact").
- coordinator 22:3x: other sessions share CPU/GPU -> sequential only; v6 committed f952a66 (my Godot edits left uncommitted).
- 22:45 stills out/v6t/sheet_st.jpg OK (tan strap on shoulder/back, real walk). main.gd close cam: facing from torso frame for real heroes
  (backup main.gd.pre_v6.bak). render.sh/qa.sh: HEADLESS= env -> windowed dump. strap QA only when not headless.
- 22:46 RUNNING: HEADLESS= GARGS="--guitar natural --walk real --strap v2 --spread engine" ./render.sh v6 (log out/v6_render.txt)
  then: QA (check.py + guitar_qa on out/v6/godot.pose.json), baseline windowed dump n1s (GARGS="--guitar natural") for old-strap rows.
- 22:40 first v6 render+QA: parity close to engine mw1 except Max strap_jitter WARN p95 15.3 (engine 2.75): cause = samples ~52-55 at the right-back
  flank: (1) binary push-out on/off at the contact end f1 (point crossing it jumped 1-2 cm) -> weight ramp EDGE_BAND 0.06; (2) sdf normal from the
  UNDERSIDE of Max's untucked shirt hem (pointing down) pushed the strap 2 cm down -> push/conform only off skin facing away from the torso axis
  (RAD_MIN 0.2), gated below Spine1 only (gating at the shoulder broke Charlie: pen 1.3 cm). Ray bundle now centre + 2 rings x 8.
  Window test 82.5-83.2: Max jitter p95 7.0 PASS, pen p95 9 mm WARN (engine same WARN); Charlie all PASS.
- 22:58 re-rendering v6 (same command), then baseline windowed dump n1s (GARGS="--guitar natural") for old-strap rows.
- 22:58 DONE render out/v6/{show,trio}.mp4 (960x540, 150 fr) + godot.pose.json; baseline n1s (v5, old strap measured). QA bakeoff/qa/out/godot_v6.md,
  godot_n1s.md; arm out/v6/arm.txt. v6 vs engine mw1: pops Max/Charlie 0/0 (=engine; Godot v5 6/3), strap shoulder/rest gap 4 mm PASS both,
  Max strap_pen WARN p95 9 mm (= engine p95 9 mm; 78% vs 27% frames), Max jitter PASS p95 6.0 (engine 2.75), Charlie strap all PASS;
  feet Max WARN 4.8 / Charlie FAIL 6.6 (engine 4.7 / 6.9; known heel-toe calibration), Jade 7 pops unchanged from Godot v5 (engine 0).
  Godot v5 old strap: rest gap 3.8-3.9 cm FAIL, pen 2.1-2.9 cm FAIL.
- 23:01 page docs/pages/bakeoff_local/index.html VER 2026-11-27bk7 via bakeoff/godot/page_patch_v6.py (backup index.html.pre_2026-11-27bk7.bak):
  default "Godot v6", "engine v6" button (eg10 egltf7 clips copied as {show,trio}_eng6_v6.mp4), A/B button + E key, v6 section (notes,
  v6_ab.jpg, crop_85.jpg, v6_strap.jpg, v6_sheet.jpg, QA table out/v6/page/qa_table.html). pagecheck: 27 videos ready, no errors, A/B works.
- Visible: Godot P13c hair reads as brown hair at 85.15 trio (engine: dark helmet-like); no motion blur in Godot; set differs (plain blocks vs voxel world).
