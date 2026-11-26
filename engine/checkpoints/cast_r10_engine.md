# cast_r10_engine: r10 statues into the turn (Unit B of docs/brief_r10_cast_and_half1_3d.md)

Status: IN PROGRESS (agent started 2026-11-25). Nothing committed. Work dir: engine/out/dev/cast_r10/.

## Inputs
- Max / Charlie: out/review/chars3d_r7/r9c/exp2/{max,charlie}/ meshyrt_520_cleanface npz.
- Jade: r9c P1_520canon_jk (switch to r10 jade when models_r7.md "## r10" lands).
- Current cut for comparison: out/review/half1_pl_v4.mp4 (page docs/pages/half1_v4_review/).

## Log
- read brief, handoffs, art2d_pl.md.
- 2026-11-25: coordinator: r10 final npz = out/review/chars3d_r7/r10/{jade,max,charlie}/vox/r10_520.npz (Jade geometry = P1_520canon_jk; Max/Charlie = r9c copies). Switched loader (out/dev/cast_r10/work/views.py SRC).
- Jade r10b (pencils moved to bun base) auto-picked by views.py src() when r10b_520.npz exists; re-run seg/export for jade then.
- Pipeline (out/dev/cast_r10/work/): views.py (load, engine axes i=x fwd, j=y, k=z right), guitar.py (guitar mask: PCA plane of wood
  colours + footprint + slab + nearest-surface labels), seg.py (bone-capsule assignment -> 17 parts + guitar), export.py
  (bind rotations to rest = limbs hanging, joint ball plugs, recolour cut-exposed voxels, -> engine/assets/cast_r10/<hero>.json/.bin).
  Per hero: joints_<h>.json (hand-annotated, voxel coords), cfg_<h>.json. Run: python seg.py <h>; python export.py <h>.
- Engine: src/core/heromodels/cast_r10.js (CAST flag ?cast=r10, loadCastR10, castR10Model, buildR10Figure). Hooks (all gated):
  voxfig.js figureModel / buildFigure / playGuitar47+guitarPick47 (U.g47 ||), prebattle_props.js ensureR4 (await loadCastR10),
  render.js + tools/models_shots.js (--cast passthrough). Pre-edit copies: out/dev/cast_r10/*.pre.js.
- Max exported + first stills OK (out/dev/cast_r10/st/sheet_a.png): renders, walks, plays.
- Jade source order: r10c_520 > r10b_520 > r10_520 (views.py src()); re-export jade before the final render.
- All four exported (jade, max, charlie, charlie_nohat). Charlie: acoustic slung on the back (cfg slung_at), nohat = cap colours
  removed above j0 + ellipsoid hair dome (export.py nohat()). Max: Strat on the chest at its statue pose; voxfig playGuitar47 uses
  holder.userData.g47 (export computes fret/pick from the statue's hands). Jade: bun pencils baked, NO hand pencils (hair canon).
  AO lowered to 0.16 for r10 (cast_r10.js LOOK10). No face rig (no blinks/look/visemes). bench.js preloads cast_r10 (no-op w/o flag).
- Bench sheets: out/dev/cast_r10/bench/sheet_*.png (models_shots --bench out/dev/cast_r10/bench_*.json --cast r10).
- Rendering turn clip out/dev/cast_r10/clips/turn_r10_a.mp4 (77.7-86.4) for motion review.
- IDENTITY (2026-11-25 ~14:40): r6 default (12 bench + ctx 101.5/150.5 vs out/review/chars3d_r7/body/work/ident/pre): 14x max diff 0
  (out/dev/cast_r10/ident/run_r6.sh). Half1 flag-off (--art2d pl, 10 stills 5-86 s) current tree vs pre-edit copies: 10x max 0;
  --cast r10 vs flag-off: identical up to 80.9, differs from the 81.62 landing on (expected). Script ident/run_half1.sh.
- Fixes so far: jade cache bug (models cached before the cast loaded) -> loadCastR10 also in sprites.js preloadAll; Charlie nohat
  hair dome no longer fills in front of the eyes; beige cap remnants recoloured; guitar remnants in the hands recoloured to skin.
- 14:50 seg fixes: hands = skin only (nearest-surface colour) + fingertips near the hand centre pulled back from hips/thighs (hand_grab);
  fingers on the guitar BODY stay with the hands (skin_a1max), the neck stays whole through the fretting fist; Jade bigger hip/knee
  plugs (cfg ball). Jade now from r10c_520.npz (manifest final_npz).
- Reference cut (current heroes, same tree): out/review/half1_cur_ref.mp4 (+ docs/pages/half1_r10_local/half1_pl_v4_540.mp4).
- Rendering r10 cut: out/review/half1_r10.mp4 (log half1_r10.log). Page: docs/pages/half1_r10_local/index.html (LOCAL only).
- 14:55 DONE. Cut: out/review/half1_r10.mp4 (1280x720, 0-86.4, audio, 0 art2d fallbacks). Command = half1_v3 build + `--cast r10`.
  Page (LOCAL, file://): docs/pages/half1_r10_local/index.html (r10 | current switch keeping the playhead; current = half1_cur_ref,
  the same tree without --cast). Identity results above (no engine edits after them; only assets/python changed).
- Known weak (also on the page): chute figures still 2D extruded (pop at landing); no face rig; Jade wide-pant seams at a high knee;
  Max picking-hand lumps / pickguard dent; Charlie's slung acoustic big, neck above head; hatless hair is a filled dome; smaller heads.
- Untested: --cast r10 in the second half (86.4+): poses there (shield cap, Charlie playing the acoustic, pencils) were not checked.
- Re-run: python seg.py/export.py <jade|max|charlie|charlie_nohat> in out/dev/cast_r10/work (Jade source = views.py src()).
- cast_r10_engine: 2026-11-25 r10d: jade re-exported from r10d_520 (eye whites, paint only); backups assets/cast_r10/jade.{json,bin}.r10c.bak; views.py src() r10d first. See models_r7.md '## r10d eyes'.

## half1_r11 (2026-11-25 evening)
- Rendering out/review/half1_r11.mp4 = half1_r10 command + `--act2fix v1 --jadetrans v1` (r10d eyes already in assets). Log half1_r11.log.
  Page target docs/pages/half1_r11_local/ (r11 | current v4 switch, files *_v1.mp4). Stills check in out/dev/half1_r11/.
- DONE. half1_r11.mp4 1280x720 86.4 s audio, 2592 frames, fallbacks same count as r10. 540p: docs/pages/half1_r11_local/half1_r11_540_v1.mp4
  (+ half1_v4_540_v1.mp4). Per-frame diff vs r10 (320x180, >20 px): only 53.03-53.43, 55.90-64.40, 67.00-67.73, 75.30-75.67; after that only
  Jade's eye pixels (84.5: eye whites brighter). Stills + pair sheet in out/dev/half1_r11/. Page uses docs/pages/_lib/abswitch.js.
