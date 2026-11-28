# godot_world_port: native GDScript builders for the act-3 3D world (handoff round 3 item 2). Started 2026-11-28 11:35 (agent).
Brief: docs/handoff_2026-11-28_round3.md item 2; scope: Godot = 3D only from 81.367 (4-frame crossfade); FULL PORT = native
GDScript world builders; bakeoff/godot_look exporter = ORACLE only (diffing). First target: 81.367-86.385 native at l3/tj1 parity.
Rules: $0, no commits, shared GPU (nvidia-smi check + `flock /tmp/vibesong-gpu.lock`), don't touch playthru.project.json / cast cfg /
run/shots json / docs/playthru_usage.md (parallel agent).

## Layout
- bakeoff/godot_native/            Godot project (snapshot COPY of bakeoff/godot_look/{project.godot,look/,scripts/} at 11:35)
  - addons/playthru -> ~/Documents/playthru/godot/addons/playthru (relative symlink)
  - builders/act3/*.gd             vibesong-specific world builders (ports of engine/src/world.js, scenes/act3/world/*.js, turn_props.js)
  - tools/                         geometry parity (native vs oracle export), still metrics
  - cache/ out/                    regenerable (gitignored)
- ~/Documents/playthru/godot/addons/playthru/world/   generic helpers (three.js-compatible geometry, seeded RNG/noise, voxel mesher)

## Log
- 11:35 read handoff/plan/turn_join/playthru CHECKPOINT, look_main.gd, export_world.mjs, prep_godot.py, world.js, build.js,
  turn_props.js, detail.js (part). Oracle = bakeoff/godot_look/world (81.4-86.38, 257 used objects, 16.8M verts) and
  bakeoff/turn_join/world (81.30-83.00). Object -> builder map (oracle manifest index):
  2 meadow (makeMeadow, mirrored) | 3 tufts (inst) | 4 boulders | 5,6 ruins L/LD | 7,8 monument A/B | 9-17 avenue cypresses
  (voxelCypressGeo) | 18 clumps | 19,21 mesa sides, 20,22 mesa tops (inst) | 23 mesa-A grass (inst) | 24-39 props (buildProps:
  hanzi blocks 28-31, ...) | 40-100 props columns etc | 101-113 density (detail.js, 12M verts) | 114 compose | 115-122 inkStrokes |
  123-131 islands3 (compose) | 2122-2246 turnProps (causeway segments, lips, switches, pings, ruler/launch set, chute).
- 12:20 FRAMEWORK DONE + chunk 1 (terrain) + ruins:
  playthru addon world/ (generic, three.js-exact): rng.gd (mulberry32, hash2/vnoise/fbm, voxHash: JS int semantics), m4.gd (Matrix4
  compose/euler/normal matrix, column-major doubles), geo.gd (PlaythruGeo: Float32 storage, box/plane/cylinder/cone/sphere/
  polyhedron/icosahedron/octahedron/circle/lathe/torus, applyMatrix4, computeVertexNormals, toNonIndexed, prep, merge, to_mesh with
  CCW->CW flip), color3.gd (three Color hex/HSL/lerp in linear), voxel_mesher.gd (meshVoxelGrid: AO, diagonal flip, Int8 normals),
  shape.gd (Shape/Path points + ExtrudeGeometry no-bevel; caps via Godot ear clipping, holes bridged).
  vibesong builders/: native_world.gd (group cache cache/world/<g>.{bin,json}, key = addon + shared + module file hash; save_dump),
  act3/act3_world.gd (dispatcher over MODULES base_w, turn_w, detail_w, compose_w, props_w), act3/base_w.gd (groups meadow, tufts,
  boulders, ruins), act3/proto.gd (world.js port: terrain_height, cliff_top, meadow, tufts, boulders, arch kit column/entablature/
  pediment2/roof/stair/ashlar, ruins, monument), act3/mat.gd (material specs in oracle format, paint uniforms, key flags),
  act3/tex.gd (stone/rock/grass/marble textures: byte-identical to the engine's DataTextures, cached cache/tex/*.png).
  look/native_main.gd = look_main.gd + --native <groups>|all (replaces the oracle objects by manifest index, inherits their tracks),
  --oracle 0 (drop remaining oracle objects), --frames k1,k2 (stills, each with pre-roll), default --world ../godot_look/world.
  tools: build_world.gd (headless build + --dump, no GPU), geodiff.py (dump vs oracle export: per-vertex KD match, instances by keep
  list), still_metrics.py (native vs oracle Godot stills vs engine ref frames, world-only), stills.sh (flock GPU lock).
  GEOMETRY PARITY (geodiff): meadow, tufts (44536 inst), boulders, ruins L/LD, monument A/B: positions/colours/instances EXACT
  (max diff 0.0), normals <= 1e-3. Textures grass/rock/marble byte-identical. Build cost (GDScript): meadow 32-44 s, rest < 2 s.
  STILLS (k 6,30,54,78, full look, mblur 8): native(meadow,tufts,boulders,ruins) vs oracle Godot: world dE 0.000 (pixel-identical);
  vs engine ref: world dE 2.76 mean (= oracle-vs-engine, i.e. the l3 look gap, unchanged).
  Oracle object table: bakeoff/godot_native/out/oracle_objs.txt.
- 12:55 chunk 2 (base_w): avenue (9 voxel cypresses, oracle 9-17) + clumps (18), mesas A/B sides (19, 21: voxel cliffs) + tops
  (20, 22: instanced), mesa-A grass (23: 31918 instanced blades), sea (1). geodiff ALL OK: positions/instances exact; cypress
  colours <= 1 LSB (0.002 linear) on a few voxels (Math.hypot vs sqrt rounding, harmless). geodiff now resolves coincident
  vertices (voxel faces) by normal+colour. Build: avenue 12 s, mesas 23-26 s, grass 0.7 s.
  STILLS n2 (all base groups native, rest oracle): native vs oracle Godot world dE 0.000 again (pixel-identical); native-only
  sanity still out/n2only/show/f0030.png (--oracle 0) shows the native world rendering correctly.
  SPAWNED 3 sub-agents (12:35, headless only, own files): turn_w (turn_props.js + drawn strip causeway + canvas textures, oracle
  2122-2246), props_w (props.js minus drawn strip, oracle 24-100), detail_w + compose_w (detail.js + compose.js, oracle 101-131).
  Common brief: scratchpad brief_common.md (copied below under "Sub-agent brief" when they finish).
  t < 81.4 (the 81.3667 crossfade frame): tools/oracle_map.py maps godot_look indices -> bakeoff/turn_join/world indices (241/244
  matched; unmatched there: 2 empty instanced + 1 chute strip); native_main --world ../turn_join/world --oracle_map
  out/oracle_map_turn_join.json renders the native world with the turn_join tracks/cameras.
- 13:25 turn_w agent DONE: group turn_props = 116 objects (oracle 2122-2223, 2233-2246: bricks, 一 stroke, 5 causeway segments
  (drawn strip faces/top/end + caps), lips, switches, pings (incl. transparent ring + additive pillar), strings, launch set plates +
  yellow-tick wire strips (alphaTest 0.5), cubes2D). Files builders/act3/turn_w.gd, turn_canvas.gd (canvas emulator: addon
  candidate), tools/turn_localdiff.py. turn_localdiff: ALL GEO+MAT+TEX OK (local space; 72 objects are moved per frame by turn.js:
  their matrices come from the oracle tracks); 25 canvas textures byte-identical. NOT ported: 2224-2232 (chute canopy + voxel sprite
  figures of Charlie/Jade/Max = cast pipeline, art2d PL loader) -> stay oracle. Build 70 ms.
  native_main: native drawn-strip meshes now get the per-chunk saturation + maps.json texture swaps (were oracle-path only);
  module cache hash now includes <prefix>_*.gd helper files.
  STILLS n3 (base + turn_props native): native vs oracle world dE 0.012 (0.05% px > 2: switch 4 face = "off" natively; the oracle
  export froze it at "hit" for the whole window, the engine shows "off" -> native vs engine 2.918 vs oracle 2.928, slightly better).
- 13:50 props_w agent DONE: groups props_gate2 (24/25 rainbow 出发, Make Me a Hanzi glyph data -> builders/act3/props_hanzi.json),
  props_lamp (26), props_chant (28-31 BlockHanzi), props_actors (32-35 tramp/boomer Actor.voxel frames, ACTOR_FRAMES fixed by the
  export), props_beams (36-39), props_switches (40-53), props_mesa (54-98), props_voidwall (27), props_bursts (99/100): all
  geodiff-exact (tools/props_geodiff.py); files props_w.gd, props_hanzi.gd/.json, props_canvas.gd, props_dump.gd. Build 0.6 s.
  native_main now takes voidwall quads (CUSTOM0..2) and burst multimeshes for native objects.
  STILLS n4 (base + turn + props native = 216 objects): native vs oracle world dE 0.021 (k6: 0.34% px > 2 on a few void-wall
  shards, k30/54 ~0); vs engine 2.924 (oracle 2.928).
- 14:20 detail_w + compose_w agent DONE: groups detail_cypress (101), detail_hill1/2 (102/103), detail_arch (104/105/113),
  detail_stacks (106-112), compose_arcade (114), compose_ink (115-122), compose_islands (123-129), compose_isl_temples (130),
  compose_isl_cypress (131). detail_earcut.gd = faithful three r170 Earcut port (addon candidate; PlaythruShape.extrude should use
  it -> pediment caps exact too). tools/detail_ref.py + detail_cmp.py: bit-identical vs an unculled Node run of detail.js/compose.js
  (index buffers too) except pediment cap triangle start vertex (same triangle). Build ~110 s total. compose cache hash now
  includes detail_* files.
  ALL GROUPS (28 groups, 247 native objects; full build 183 s headless, cached load ~1 s): out/geo/all_geodiff.txt: 161 ok; the
  86 others = objects moved per frame by the scenes (matrix differs from build time by design; agents verified them in local
  space) + 2 empty burst multimeshes. Still oracle: 0 (sky sphere: Godot sky instead), 2224-2232 (chute canopy + voxel sprite
  figures = cast pipeline).
- 15:40 FULL CLIP DONE (GPU, flock): o1 = oracle world + transparency fix (render_clip.sh o1, 968 s), nat1 = NATIVE world
  (render_clip.sh nat1 --native all: 247 native objects; only the sky sphere (Godot sky) and the 9 chute/sprite-figure meshes
  2224-2232 still come from the export; 1531 s incl. cache load), nat1tj = native 81.3667 join frame from the turn_join export
  (--world ../turn_join/world --oracle_map out/oracle_map_turn_join.json).
  METRICS (tools/clip_metrics.py, l3 definitions, 150 frames 81.40-86.37, mp4 vs mp4):
    | clip vs engine v7 | world dE (p95) | world SSIM (min) | full dE | full SSIM |
    | l3 (look test, no transp fix) | 2.28 (3.18) | .920 (.857) | 2.87 | .889 |
    | o1 oracle + transp fix        | 2.224 (3.13) | .922 (.860) | 2.81 | .892 |
    | nat1 NATIVE world             | 2.218 (3.13) | .922 (.860) | 2.80 | .892 |
  native vs oracle on PNGs (every 3rd frame): world dE 0.018 mean (max 0.064), 0.14% of world px > dE 2 (void-wall shards in
  a few frames; switch-4 face "off" natively = engine-correct). mp4-vs-mp4 native/oracle = 1.15 = encoder noise. Join frame
  81.3667 native vs j2 oracle: dE 0.12. -> PARITY REACHED (native is marginally closer to the engine than the oracle).
  PAGE docs/pages/godot_world_port_local/index.html, version gw1: engine | Godot oracle world | Godot NATIVE world, 79.8-86.37
  with the decided join (engine to 81.3667, 4-frame crossfade), stills sheet, metrics table. Headless check: 3 videos ready,
  switching OK. Re-make: .venv/bin/python tools/make_page.py nat1 nat1tj o1 gw1.

## HOW TO RE-RUN (from bakeoff/godot_native/)
  G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
  timeout 3000 $G --headless --path . -s tools/build_world.gd -- --groups all --dump out/geo/all     # 183 s fresh, CPU only
  ../../.venv/bin/python tools/geodiff.py out/geo/all       # 161 ok + 86 scene-moved (matrix by design) + 2 empty bursts
  ../../.venv/bin/python tools/turn_localdiff.py out/geo/all; ../../.venv/bin/python tools/props_geodiff.py out/geo/all  (local-space checks)
  ./stills.sh <tag> 6,30,54,78 --native all ; ../../.venv/bin/python tools/still_metrics.py <tag> o0     # ~2.5 min GPU
  ./render_clip.sh <tag> --native all ; ../../.venv/bin/python tools/clip_metrics.py <tag> [o1]          # ~25 min GPU
  Sub-agent brief (conventions for porting more builders): kept at the top of each module file header + this log.

## NEXT / REMAINING
  1. Native scene behaviour (today replayed from the oracle tracks.json/maps.json/bursts.json/ui plates by oracle index):
     port turn.js / act3 scene update code (segment raises, switches, pings, steps, stroke bend, void-wall shatter uT, bursts,
     HUD plates, paint/colour-script globals, camera from the shot list) -> ~1-3 agent-days for the turn shot, then per act.
  2. 2224-2232 chute canopy + voxel sprite figures: art2d PL actor voxeliser (props_w already has Actor.voxel for tramp/boomer;
     extend to PL records) ~0.5 day, or replace by the Godot cast.
  3. Move generic helpers into the playthru addon: turn_canvas/props_canvas (merge), detail_earcut (+ use it in
     PlaythruShape.extrude), V8 hypot, dist_to_edge8 / scale2x / voxelize_frame, Actor.voxel; then a public-repo scan.
  4. Rest of act 3 / acts 4-5 worlds (compose shot groups s88/s101/s108, parapets, k08b world pass buildK8 + r5cols for t >= 86.385)
     with the same oracle-diff method: export the later ranges with bakeoff/godot_look/tools/export_world.mjs --from/--to.
  5. Render cost: native clip 1531 s vs oracle 968 s (world load only 4 s from cache): the native meshes are whole (the export was
     triangle-culled to the shot) and the GPU was shared; options: per-chunk meshes + Godot visibility ranges / occlusion culling.

## Round 2: sprite voxeliser (chute canopy + Charlie/Jade/Max chute figures, oracle 2224-2232). Agent started 2026-11-28 (session 2).
- [t+0:25] PORTED + GEODIFF EXACT. New generic addon file ~/Documents/playthru/godot/addons/playthru/world/sprite_voxel.gd
  (PlaythruSpriteVoxel: load_strip = art2d stripOf (strip image or per-frame files, hard alpha, manifest/bottom-centre anchor,
  bbox), strip_frame (PixelLab texel-res path), upscaled_frame (deOutline + Scale2x path), dist_to_edge8, scale2x, de_outline,
  pillow/half_n, frame_mesh(F, back, {scale, den, depth, ao}) = Actor.voxel frameMesh incl. the mirrored back-strip half;
  meshes through PlaythruVoxelMesher). Only ADDED (no existing playthru file edited).
  Vibesong side: builders/act3/chute_w.gd (group turn_chute; art2d manifest resolution props_hi < anim_manifest, heroMat,
  DEPTH {3, 2.2, 18}, frame order of the export matched once by vertex count: canopy 1,0 / charlie 2,0,1 / jade 0,1 / max 1,0;
  dyn = turn.js moves the groups) + act3_world.gd MODULES += chute_w.
  props_geodiff out/geo/chute: ALL OK, 9/9: positions/normals 0.0, colours <= 1 LSB (0.002 linear, same as cypresses),
  ntri identical, materials match. Build 1.6 s.
  NOTE: adding an addon file changes every group's cache hash -> the next --native all run rebuilds everything (~3 min).
- [t+0:55] full build all groups (29 groups, 256 objects, 182 s fresh: the new addon file invalidated every cache):
  out/geo/all2_geodiff.txt = 161 ok + 95 scene-moved (86 as before + the 9 chute frames, exact in local space above).
  STILLS (GPU, flock) nat2s = --native all (256) vs nat1s = the 28 gw1 groups (chute from the export), k 2,6,9,30,54,78
  (chute visible k 0-11): PIXEL-IDENTICAL (dE max 0.000 in every frame).
  tools/oracle_map.py: second pass maps A objects the in-order alignment skipped onto unmatched B objects of the same signature
  -> 2228 (charlie carry frame 1) now -> turn_join 223 (was None; old map kept in scratchpad). 242 matched.
- [t+1:05] clip render nat2 (--native all, 256 objects) + join still nat2tj (turn_join world, new oracle map) launched in the
  background (flock queue; other agents' short eyeball jobs share the lock). Log out/clip_nat2.log (ends with DONE).
  Page tooling for gw2: tools/make_page_v2.py + tools/page_tmpl_v2.html (keeps gw1's engine/oracle/native clips, adds
  native_gw2.mp4, 4-way switch, PNG-level gw2-vs-gw1 numbers). Run after the render:
  ../../.venv/bin/python tools/clip_metrics.py nat2; ... nat2 o1; ... nat2 nat1; ../../.venv/bin/python tools/make_page_v2.py nat2 nat2tj gw2 gw1 nat1 o1
- [t+1:50] DONE. Clip nat2 (--native all = 256 native objects, nothing from the export but the sky sphere -> Godot sky;
  1036 s GPU) + join still nat2tj (turn_join world, 241 objects mapped).
  METRICS (clip_metrics.py, mp4 vs mp4, 150 frames): nat2 vs engine world dE 2.218 (p95 3.13) / SSIM .922 / full 2.80 / .892
  = identical to nat1; nat2 vs nat1 = 0.000 / SSIM 1.000 (frame-identical). PNG level nat2 vs nat1: dE 0.000 in all 150
  frames (incl. chute frames 0-11). Join frame nat2tj vs nat1tj: 0.079 mean, frame-wide noise (single-still temporal noise),
  not localised on the chute.
  PAGE gw2: docs/pages/godot_world_port_local/index.html (4-way switch: engine | oracle | native gw1 | native gw2, gw1 media
  kept; media/native_gw2.mp4, stills_gw2.jpg, metrics_gw2.json). Re-make: ../../.venv/bin/python tools/make_page_v2.py nat2 nat2tj gw2 gw1 nat1 o1
  Disk (coordinator: root nearly full): deleted my out/geo/all2.{bin,json} dump (619 MB, geodiff txt kept), chute_dynsub,
  out/nat2/show_mp4 decode. out/nat2/show PNGs (~200 MB) kept for re-metrics; delete if space is needed.
  REMAINING from this item: none. Suggestions (not done, existing files): props_w.gd actor_frame/de_outline/scale2x/
  dist_to_edge8 duplicate PlaythruSpriteVoxel -> switch props_w to the addon (re-verify props_geodiff); addon README/usage
  note for sprite_voxel.gd for the parallel playthru agent's scan.
