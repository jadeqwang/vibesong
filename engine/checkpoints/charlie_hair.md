# charlie_hair: hatless hair for Charlie (glTF cast, Godot + engine --gltf v2), 2026-11-27
Brief: hair under the cap (curl clumps, fringe) in charlie.glb via pipeline script, hidden while cap on; remove cap-edge ring;
wire hero.gd + cast_gltf_guitar.js; stills; mesh/guitar QA; re-render; page versions Godot v4 / engine v3. No publish, no commit. fal cap $2.

## Log
- start: read godot_fix_guitar.md, engine_gltf.md, characters README, cfg/charlie.json, hero.gd _split_cap (dome = SphereMesh 1d1713).
- design: new mesh object `hair_hatless` in charlie.glb (same skin; Head + Spring_HairBack blend), built by tools/hair_hatless.py
  (union of curl clumps / ringlets / fringe locks via voxel remesh, cavity-shaded colours baked to a texture). Standalone on
  _work/charlie/rig.blend + hook in rig.py (cfg "hatless_hair"). Runtime: hidden while cap on, nocap drops ALL cap-weighted faces (ring).
  Engine mkMat keeps only map/color (no vertex colours) -> texture bake needed. mesh_qa reads first skinned node -> keep body first.
  Dumper (godot) + dump_gltf.mjs sample all skinned meshes -> skip hair_hatless there.
  Geometry facts (Blender, Z up, front -Y): cap w>=.5 z 1.469-1.594; ring 0<w<.5 z 1.455-1.515; eyes ~z1.485, brim ~1.50; Head 1.40-1.555.
- wired (backups *.pre_hair.bak): hero.gd _split_cap/_cap (hair_hatless hidden; shown instead of dome; nocap drops ring faces),
  dumper.gd + engine dump_gltf.mjs skip hair_hatless; engine cast_gltf_guitar.js splitCap/cap same; cast_gltf.js hides hair by default (v1).
- tools/hair_hatless.py written; preview loop: scratchpad h/run_prev.sh <tag> (build --preview blend + prev.py renders sheet).
- procedural v1-v3 previews (scratchpad): read as a smooth helmet / afro with noodles, not the sheet's loose curls -> switching to
  image route: nano-banana edit (hatless head-and-shoulders, curls) -> Hunyuan3D v3.1 pro -> align to Charlie's head, graft hair.
  hair_hatless.py keeps the procedural builder as fallback (mode 'proc'); procedural script copy scratchpad h/hair_v1.py.
- fal: nano-banana edit charlie_hatless_nb (2 imgs, ledger 0.039; billed likely 0.078), hy31 pro charlie_hatless_hy31 0.375 (1st try downstream error, 0). raw in _raw/bakeoff_3d/charlie_hatless_hy31/
- 01:10 multiview: nano back+left views (0.039 each; left unused: unclear side), hy31 front+back = charlie_hatless_fb_hy31 running
- 01:30 graft mode in hair_hatless.py works (src _raw/bakeoff_3d/charlie_hatless_fb_hy31, front+back views): sim-ICP on face (rms 6 mm),
  cut above cap-hole rim, tuck edges, bake 2048 tex, colour gains; body faces to hide listed in hair node extras 'hide_body_verts'
  (quantised glTF positions *5000) -> runtimes must drop faces touching those + cap>=0.5. Preview g2 good curls; TODO colour darker,
  replace the old black hair band entirely (hide old dark head faces, keep G hair down to the nape).
- 01:55 graft iterations g1-g9 (scratchpad h/g*_big.png). Hiding the old black hair band leaves seams/holes (neck, brows). Next: 'wig' approach: keep old hair, G cut above rim (+dark at sides/back), wrap G's lower band onto/outside the body (old hair, forehead), tuck edge. Copy of g9 script: scratchpad h/hair_g9.py
- 02:20 EXPORTED charlie.glb with hair_hatless (graft g13 settings; backup characters/charlie.glb.pre_hair.bak; rig.py/cfg backups .pre_hair.bak, rig.py hook + cfg hatless_hair {}). body data identical; skin identical -> no anim rebake. NEXT: runtimes use node extras hide_body_verts.
- 02:50 g14 settings exported (temple: ray coverage only -> old black sideburn kept, no holes). Godot head cam added (main.gd --cam head:<hero>:<front|q34|side|back>:<dist>, backup main.gd.pre_hair.bak); stills bakeoff/godot/out/hair/, engine out/dev/engine_gltf/hair/. Engine hide list wired + synced.
- 03:05 Godot stills OK (bakeoff/godot/out/hair/h2/sheet_85.1.png, sheet_ctx.png: cap on at 84.5 unchanged). mesh_qa charlie.glb == pre_hair
  (body node identical; holes 0, strands WARN 104 same as before). Godot render.sh v4 running (out/v4). NEXT: engine QA+render (GV=v2 tag h1),
  Godot QA on out/v4 dump, pages (Godot VER 2026-11-27bk3 + v4 button; engine 2026-11-27eg3 + v3 button), still sheets.
- 03:20 Godot v4 rendered (out/v4), QA godot_v4 == current-tool rerun of v3 dump (identical; guitar FAILs come from new guitar_natural checks added to the QA tool by another agent, same on v3). Godot page VER 2026-11-27bk3 written (v4 button, charlie_hatless_v4.png). make_page.py backup .pre_hair.bak. Engine render h1 running.
- 03:50 DONE. Engine render h1 (clips/{show,trio}_h1.mp4), QA h1 == current-tool rerun of g7 (identical). Engine page VER 2026-11-27eg3
  (versions + Godot v4 + engine v3 default; still charlie_hatless_engine_<VER>.png; notes engine/out/dev/engine_gltf/notes_h1.html;
  make_page.py backup .pre_hair.bak; args: 2026-11-27eg3 h1 --qa h1 --godot3 --godot4 --etag1 v2 --qa1 v3 --etag2 g7 --qa2 g7 --elabel ... --notes ... --img ...).
  Godot page VER 2026-11-27bk3. Spend fal ~$0.91 (nano x3 calls/4 imgs, hy31 x2; 1 failed hy31 free). Not committed, not published.
  Weak: jagged nape seam (G neck patch), flat black old sideburn block in front of ears, thin old-fringe band above brows, curls greyer in Godot
  than the sheet; hair mesh itself is an open cut shell (mesh_qa only checks the body node); rig.py hook path untested end-to-end (standalone used);
  r10 voxel cast hatless "filled dome" untouched.
