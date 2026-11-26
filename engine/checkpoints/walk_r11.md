# walk_r11: HY-Motion text-to-motion + auto-rig skinning for the end-of-half-1 walk-dance (2026-11-25)

Brief (coordinator, Jade approved survey options 1+2): walk-dance ~82.2-86.4 with `--cast r10`. fal cap $3, PixelLab 0. No commits.
Work dir: engine/out/dev/walk_r11/ (work/ scripts, fal raw under out/review/chars3d_r7/gen3d/raw/r11_*/).
Deliverable page: docs/pages/walk_r11_local/index.html (LOCAL).

## Log
- 17:01 read handoff r10, cast_r10_engine, survey, motion.md. No Blender installed. r10d_520.npz exists (other agent, eye whites) -> use for Part 2.
- 17:03 fal HY-Motion x4 ($0.32, ledger tag r11_hymo: kpop_walk, strut, twirl_step, groove_walk; 5 s each, FBX 16.8 MB w/ SMPL-H mesh).
- FBX->glb: tools/motion/fbx2glb.mjs (NEW; three FBXLoader in node, DOM stubbed; skeleton+anim only) -> assets/mocap/hymo/*.glb.
- tools/motion/mocap_extract.mjs: `--src hymo` mode (HY table of windows, HY_MAP SMPL-H bone map, velocity contacts, loop cross-fade,
  travel de-trend) -> assets/mocap/hymo/hymo_rig.json. DEFAULT run re-checked: ual_rig.json md5 3e95338e... unchanged (pre copy out/dev/walk_r11/).
- Engine: NEW src/core/motion/hymo.js (WALK_R11 from ?walk=, addHymoClips). turn.js hooks (R11 table: gait swap per hero via MotionTrack
  gaits, groove layer only where R11.groove, Jade twirl limbs from hy_spin). render.js passes --walk / --skin. Pre copies out/dev/walk_r11/{turn,render}.pre.js.
- Clips 960x540 81.4-86.4: out/dev/walk_r11/clips/{cur,hymo_a}.mp4 (+grid_*.png). Render 30 s each.
- 17:12 contacts tuned (HYC v 0.8 m/s, ankle +0.08, toe +0.06: duty ~0.5; at 0.35 the gait model doubled the knee lift). ual_rig md5 still 3e95338e.
  Variants (turn.js R11): hymo = Jade hy_skip (arms out, joyful/flappy), Max+Charlie hy_strut; hymo2 = Jade hy_strut, Max+Charlie hy_skip, UAL groove kept.
  Clips out/dev/walk_r11/clips/{hymo_b,hymo2_b}.mp4 (+dense_*.png). hymo_a = old contacts (exaggerated knees), superseded.
- 17:11 hyper3d/rigging human template, shell ($0.20, tag r11_rig/jade_h3d_human) on r9 source mesh gen3d/raw/jp_mv/hy31_mv4j_s7/model_glb.glb -> model_mesh.glb 52 MB.
  Mesh->r10 grid: mesh2vox yaw 0, off=(bbox cx, min y, bbox cz), rawgrid origin/voxel_size in r10d_520_rawgrid.npz; engine (i,j,k) = (z, y, NX-1-x).
- 17:40 Part 2 skin: out/dev/walk_r11/work/skin_r11.py -> assets/cast_r10/jade_skin.{json,bin} (r10d). Hyper3D joints sit off ours (neck 409 vs 445,
  shoulder 373 vs 412, wrist 246 vs 290, knee 156 vs 140 voxel rows) so weights are constrained: side-locked, per-part allowed influence sets
  (hands by the pockets dragged pants), head above jaw + hands/feet/toes locked rigid; 3 mesh groups (body / R arm / L arm) closed at the cut.
  Engine: cast_r10.js SKIN (?skin=jade): SkinnedMesh per group on the existing joints, rigid parts hidden. Pre copy out/dev/walk_r11/cast_r10.pre.js.
  Stills out/dev/walk_r11/st/cmp5.png: twirl tuck pants continuous (no seam); crotch opens jaggedly when a leg swings back.
- 17:45 deliverables rendered: docs/pages/walk_r11_local/walk_r11_{cur,hymo,hymo2,skin,skinhymo2}_v1.mp4 (render script out/dev/walk_r11/render_all.sh).
  NEXT: review grids, identity (flag off + --cast r10 alone vs pre copies), page.
- 17:50 identity: out/dev/walk_r11/ident.sh (flag off + --cast r10, 8 stills each, current vs pre copies): 16/16 max diff 0.
- 17:55 DONE. Page docs/pages/walk_r11_local/index.html (LOCAL; 5 switchable clips + seam stills walk_r11_seam_v1.png). Spend fal $0.52 (4x HY $0.08 +
  1x hyper3d $0.20; ledger total $19.54), PixelLab 0. Nothing committed. Files touched: tools/motion/mocap_extract.mjs (--src hymo), NEW
  tools/motion/fbx2glb.mjs, NEW src/core/motion/hymo.js, src/scenes/act3/turn.js (R11 hooks), render.js (--walk/--skin passthrough),
  src/core/heromodels/cast_r10.js (SKIN), NEW assets/mocap/hymo/*, NEW assets/cast_r10/jade_skin.*.
  Verdicts: HY A goofy (Jade airplane arms), HY B livelier than current but generic; skin fixes the pants seam on the tuck, new ragged
  crotch gap on back swings; wide shots barely differ. Max/Charlie NOT auto-rigged (Jade's result is mixed; wait for Jade's call).
  If Jade's npz changes: re-run out/dev/walk_r11/work/skin_r11.py (uses views.src()).
