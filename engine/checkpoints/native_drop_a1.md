# native_drop_a1: extend the native Godot render past 86.385 (act3.drop and on). Agent started 2026-12-02 ~15:20.
Brief (coordinator): port the rest of act 3 natively (world builders + behaviour modules + state parity + stills pixel parity), extend
render_clip.sh, render a clip; if too big, finish a coherent sub-range end to end. Rules: $0, no commits, GPU via the lock, Godot
--position 7680,2160, pre-turn 2D (<80.815) untouched, generic code -> playthru (scan.py), canonical engine textures.

## SURVEY (15:35)
- Show timeline (engine/src/show/main.js): act3.turn -> 86.385 | act3.drop 86.385-94.204 (T.bar(57)) | act3.verse2 94.204-107.15 |
  act3.stage 107.15-110.41 (+ card05 paper clip 107.23-109.62) | act3.rap 110.41-123.35 (Bridge) = END OF ACT 3. Overlays on top:
  dance.s1 video insert 93.0-94.233, type.zhan 94.204-..., type.wutai 109.58-110.41. ~37 s, five very different scenes.
- act3.drop default = drop_r5.js (R5() default on since v4; drop.js dispatches). Room A (talos_plan.js RA5). Shots (cuts):
  A1 reveal 86.385-86.833 (frames 2592-2604; cut at snap(CUT_FIX 86.819)) | A1F carved-slab FIXTURES 86.833-88.05 | A2 glide 88.05-89.69
  | (insert on Max 89.28-90.10) | A3 FUNCTIONS 89.69-91.335 | A4 firefly close-up / pull-back 91.335-92.975 | A5 crossing 92.975-94.204.
- What runs from 86.385 (drop_r5 frame()): turnCarry (turn.js: the 4th click = switch 4 hit/on/sink + the last causeway chunk
  664-1400 rising + sparks at the switch + segment dust; Max's click beam is HIDDEN in r5); Room A props (wall, amp+plinth, stub with
  eraser bite + lip + crumbs, stele `> level up reality`, plate, socket ring, receiver (below ground until 89.68), gate (field +
  3 lamps), conduit dashes, pads, the one slab = pier (rises at SLASH[0]+0.04 = 86.67) + leaf (86.91) + strut (87.17), carved
  FIXTURES/FUNCTIONS faces (carved_slab.js)); bursts (sea spray per slash, pier dust); cameraA5 (A1 = crane C.reveal->reveal1->reveal2
  on holdClock, shake pulses at each slab landing, focus rack stele -> gap); look: from 86.385 the r5 look (look.js: tilt-shift DOF,
  two-colour grade pair, column cull keep list) + LOOK({rays .3, dof .22, r5{dof .1, focus, beam 0}}) + per-frame world culls
  (compose root, s88, ruins, avenue cypresses x 560-1060, meshes / voxel instances in the box x 560-1060 z -340..-20 y > 8).
- HEROES (blocker for anything past 86.385): the engine's drop heroes are the r10 VOXEL MotionFigures (core/motion/figure.js:
  roomATracksR5 plans + mocap layers: slashes, throw, parachute, chord/sustain, IK plug/pick, looks), NOT the glTF cast. The engine
  itself swaps glTF -> voxel at 86.385. The Godot cast (bakeoff/godot hero.gd) has song clips only to 86.38. => Jade decision.
- Reusable: turn_bhv.gd roadState/switch faces (time range only), fx_bhv/PlaythruBurst (bursts are closed form: new emitter lists),
  PlaythruBeam, PlaythruThreeCam, look_glob.gd (colour script / k08b: k8 pre/post switch at 86.385 is NOT ported), the oracle export
  chain (bakeoff/turn_join/tools = FROM/TO-parametrised copies), native world builders (world objects already native; Room A is new).

## PLAN (15:40) sub-range = A1, 86.385-86.833 (13 frames 2592-2604) end to end; A1F next.
1. Oracle export of 86.4-88.033 (A1 + A1F) -> bakeoff/drop_oracle/world (export, maps, bursts, prep; tracks/filter_vis windowed).
2. World: Room A builders (builders/act3/rooma_w.gd) for what A1 shows; parity by geodiff vs the export; oracle_map for the
   old native objects in the new export's index space.
3. Behaviour: drop_bhv.gd (A1 camera, turnCarry continuation via turn_bhv, slab pier rise, bursts, gate field / socket ring), r5 look
   globals; state parity with bhv_diff vs the new tracks/frames.
4. Look: r5 post (look.js) in the Godot post chain if active in A1.
5. render_clip.sh: FRAMES range past 150 (+ world dir per range), stills + clip metrics vs engine.

## 15:52 oracle export + harness
- bakeoff/drop_oracle/ (run_chain.sh: export maps bursts prep; tools = FROM/TO-env copies of turn_join's, filter_vis/tracks windowed by
  TMIN/TMAX). world/ = 86.4-88.033 (50 frames 2592-2641; A1 = frame idx 0-12, A1F = 13-49): 2309 objs, 10.2M verts, 108 mats (ALL world
  materials now carry `|k8`), 32 tex. Groups: k08b_ground/* (~2100 chunk meshes: meadow, meadowFar, meadowFlowers(Far), strip, stripFar,
  stripEdge, stripFlowers(Big), mesaA(Far), mesaB), prebattle/talos_r4/* (Room A props + the r10 VOXEL HEROES r10_* meshes 2202-2254),
  density/, islands3/, compose/, parapets/, Group/... (old world, matched to native builders by tools/oracle_map.py ->
  bakeoff/godot_native/out/oracle_map_drop.json: 2167 matched).
- NOTE frames.json visibility for t >= 86.385 does NOT include drop_r5's per-frame world culls (hidden in scene.update, restored after
  render, i.e. before the snapshot): compose root, s88, W.ruins, avenue cypresses x 560-1060, meshes in box x 560-1060 z -340..-20 y>8
  (< 900 wide), voxel instances (InstancedMesh count >= 2000, unnamed) in that box. Godot must apply them itself.
- NOTE dump_frames glob snapshot has no K8M / K8U sky / LookPass / r5 uniforms (only on/off flags): extend before look parity.
- Harness (Godot oracle path, 51 s for 3 stills): cd bakeoff/godot_native; NATIVE= ./stills.sh <tag> 0,6,12 --world ../drop_oracle/world
  (k = frame index in the new export; native world: add `--native all --oracle_map out/oracle_map_drop.json`).
  Engine refs (mblur 8): bakeoff/drop_oracle/out/eng_a1/t86.400..t86.800.png (node bakeoff/godot_look/tools/eng_survey.mjs <out> <t,..> 86.385 88.05 8).
- First look (scratchpad da0.jpg): geometry + Room A in place; missing: world culls (big voxel cypress pillars in the foreground), the
  whole half-2 look (k8 sky/materials/fog/haze/r5 DOF), heroes (Godot cast frozen at 86.38 positions; engine = r10 voxel figures).

## rooma (sub-agent) — Room A props as native builders (builders/act3/rooma_w.gd)
- 15:56 started. Oracle = bakeoff/drop_oracle/world objs 2255-2308 (54 meshes, prebattle/talos_r4 minus r10_* heroes).
  The carved FIXTURES/FUNCTIONS faces (carved_slab.js) are NOT in the export (never visible in the snapshot); sprites (glow, crystal
  glow) are not exported either (Sprite != Mesh).
  CONVENTION PROPOSAL (half-2 objects): native object dict carries "oracle": -1 and "oracle_drop": <index in
  bakeoff/drop_oracle/world/manifest.json>; native_main._build_native uses oracle_drop when the --world is the drop export
  (no --oracle_map remap for it); objects with neither get uuid "native:<id>".

## look_k8 (sub-agent)
- 15:58 started: port of the half-2 look (k08b + r5, t >= 86.385) to the Godot renderer. Read look.js / env.js / paint.js / k08b.js / post.js / common.js / drop_r5 A1.
  Plan: (1) shaders: world.gdshaderinc applyPaintK8 + hero k8 rim behind global g_k8_on; sky_common k8 branch (g_k8_sky + TOD colours);
  sea K8SEA; new post3d_k8.gdshader (r5 tilt DOF 64 taps + protectL, AO/atmos/rays as post3d, LookPass warm / pair grade (hero mask) /
  split / height fog + shafts / streaks), swapped in for t >= 86.385; final.gdshader unchanged (values only). (2) builders/act3/look_k8.gd
  native globals (TOD, r5Frame, LookPass uniforms, DOF, final nudges, lights) + diff tool vs the extended oracle glob. (3) stills A1 0,6,12.
- 15:58 dump_frames.mjs snapshot extended (keeps every old key): glob.k8 = {look (LookPass uniforms), params, dof (active DOF
  material uniforms), dofR5, K8U, K8M, r5 (resolved r5Frame), tod key, cam} captured INSIDE the chain at the last LookPass.render of the
  frame (LookPass.begin restores everything after post.render, so the old after-frame snapshot only saw restored values);
  glob.fin8 = final-pass uniforms as drawn. Re-export: W=world_k8 ./run_chain.sh export prep (then copy frames/tracks into world/ if uuids match).

## coordinator log
- 15:52 sub-agents launched (background): look_k8 (half-2 k8/r5 look), k8ground (k08b_ground builders), rooma (Room A props).
- 15:56 world culls: bakeoff/drop_oracle/tools/dump_culls.mjs -> world/culls.json (snapshot INSIDE post.render vs after): 13 meshes hidden
  per frame (export objs 5, 6 = Group/Group ruins, 7-10 avenue cypresses, 88 compose, 3 never-exported, + 2196-2198 = switch 4 parts:
  they sit in the lens box, so the engine hides them too while turnCarry shows them); no voxel-instance culls in this range. native_main
  hides the union for t >= 86.385 (`# (drop)`), both paths. Native rule (box test) TODO; the list is world data like r5.
- 15:57 heroes: native_main --drop_heroes oracle (default) = the engine's r10 voxel figures replayed from the export (hero look +
  hero mask), Godot cast hidden from 86.385; `godot` keeps the Godot cast (no drop motion: placeholder); `none`.
- 16:00 builders/act3/drop_bhv.gd (registered in act3_bhv.gd; turn_bhv / fx_bhv / look_bhv return early from 86.385): turnCarry
  road state (via turn_bhv._road + the carry's hides), P.beam hidden, P.burst / P.sparks drop lists (they REPLACE turnCarry's sparks:
  Burst.run rebuilds), cameraA5 A1 + A1F, sea uTime. tools/bhv_dump.gd --oracle_map; tools/oracle_map.py --xz (same-signature
  turnProps boxes told apart by x/z: switch 4 / ping 3 were mapped to lip 1 / switch 1) + bursts paired by bursts.json order.
  STATE PARITY (50 frames 86.4-88.033, 400 sub-frames): camera p 5e-7 u, dir 8.5e-5 deg, fov 0, near 5e-14 (A1 + A1F);
  road (36 objects) v_bad 0, m_err 4.6e-5 u, map_bad 0; burst_burst count mismatch 0, pos err 0.001 u (= export rounding):
  slash_spray exact, pier_dust 0.001; sparks empty in both. Everything else in the window = oracle fallback (Room A props, heroes, glob).

## k8ground (sub-agent)
- 16:00 k08b GROUND layer ported: bakeoff/godot_native/builders/act3/k8ground_w.gd (group "k8ground", registered in
  act3_world.gd MODULES -> part of --native all). 12 layers, 3247 chunk objects (one per engine InstancedMesh, creation order), build
  10 s headless. tools/k8ground_map.py (dump vs drop export): all 2072 exported chunk meshes matched; positions / normals / colours /
  instance matrices max diff 0.0 in every layer; materials match. Writes builders/act3/k8ground_oracle.json (native id -> drop index).
  CONVENTION for half-2 objects: object fields oracle = -1, oracle_drop = index in bakeoff/drop_oracle/world/manifest.json,
  oracle_path = that record's path (native_main checks man.objs[oracle_drop].path == oracle_path before using it), t_on = 86.385.
- 16:02 builders/act3/k8ground_bhv.gd (registered LAST in act3_bhv.gd MODULES; make_ctx now passes o.k8 through): t < 86.385
  all chunks hidden; t >= 86.385 chunk visibility = pure fn of S.cam (scatter().update rule), mesa_grass hidden (k08b: replaced by
  the voxel tufts; NOT in the drop export -> without this the native mesa_grass shows in the drop), copyLP paint mirror
  (mesa_grass/mesaB_tops/meadow -> chunk mats) when a module drives those. State parity tools/k8ground_bhv_test.gd: 50 frames x 3247
  chunks = 162350 states, 0 mismatches vs tracks.json v, with the engine cameras AND with --chain 1 (drop_bhv's S.cam; cam diff 0.0).
  (k8ground_map.py: records with no kept instance (n=0) tie-break by that visibility rule; all others match by instances + geometry.)
- 16:02 engine headless refs: the CURRENT engine at 86.4 (eng_survey / pick, r10 cast, gltf=v7 query) draws only Jade's jacket + skirt
  (no head / legs, no Max / Charlie: GLTFLoader blob-texture / ERR_UNEXPECTED errors in headless Chrome); the approved master
  engine/out/master/full_v4.8b_1080p.mp4 shows the full trio at 86.4. The export still records every r10 mesh + matrix, and Godot
  draws all three (oracle replay). => hero pixels can't be compared to these refs; world metrics mask heroes (r10 now in the mask).
- 16:04 stills dbh1 (0,6,12; --native all --bhv native, drop world, culls, r10 heroes) vs engine refs: tools/drop_metrics.py:
  world dE 7.28 (p95 19.0), SSIM .673 (da0 oracle path without culls 12.8 / .609). The remaining gap = the k8/r5 look (sky, haze,
  grade, DOF) -> look agent. render_act3.sh <tag> [REUSE=<first-half tag>] [DROP_FRAMES=0:13]: first half + drop part joined
  -> out/<tag>/act3/f%04d.png + act3.mp4.
- 16:07 GEOMETRY DONE: builders/act3/rooma_w.gd (groups rooma = 57 objs, rooma_carve = 3 objs; MODULES += rooma_w) +
  rooma_carve.gd (carved_slab.js buildSlab port: mulberry chips, merged quads, Felzenszwalb EDT SD texture, outline alpha).
  Canonical textures data/rooma/: stele_text.png (= export tex29), hatch.png (tex30; == carved_slab hatchTexture, verified),
  carve_{fixtures,functions}_mask.png (engine InterVar letter raster, from the engine SD texture). Carve oracle: new
  bakeoff/drop_oracle/tools/dump_carve.mjs -> bakeoff/drop_oracle/world_carve/carve.json (the export never saw the carved faces).
  tools/rooma_geodiff.py out/geo/rooma: 54/54 export objects pos/nrm/uv/instances 0.0 (exact), materials match (key/type/colour/
  paint/tri/k8kind/textures pixel-identical); only diffs by design = socket ring opacity (per-frame breathing) and strut fin matrix
  (aim rotation YZX(0, 2.3, .45) per frame, verified 3e-16). Carved FIXTURES / FUNCTIONS (+ rainbow floor): positions/normals/uv
  0.0, identical triangle sets, SD texture + hatch byte-identical, all carve uniforms equal. Build 0.35 s + 2.0 s (carve).
- 16:08 CONVENTION CHANGE: the first-half export bakeoff/godot_look/world ALSO lists 1990 (unused) k08b_ground records at
  overlapping indices (path check alone mapped 1942 of them). Now: oracle_drop + oracle_uuid (k8ground_oracle.json = {id: [index,
  uuid]}); native_main uses oracle_drop only if man.objs[oracle_drop].uuid == oracle_uuid. Re-run tools/k8ground_map.py after any
  re-export of bakeoff/drop_oracle/world (uuids change). native_main.gd _build_native: two marked (k8ground) lines (map + hide
  unmapped objects with t_on at build). First half (bhv default, 30,120): with vs without k8ground pixel-identical (max 0).
  NOTE coordinator: out/bhv2/show vs a fresh no-k8 baseline k8b0 already differ (f0120 mean 4.98, 8% px > 8): other changes.
- 16:10 oracle k8 snapshot: three.js uuids differ between engine sessions, so world_k8 is NOT copied over world/; instead
  drop_oracle/tools/merge_k8_glob.py merges glob.k8 / glob.fin8 into world/tracks.json + frames.json (checks every old glob key is identical
  per frame first: 0 mismatches over 50 frames). drop_oracle/world_k8 = the fresh export (scratch; can go).
- 16:10 shaders written: sky_common.gdshaderinc k8 branch (g_k8_sky + TOD globals; old functions renamed *0, dispatch on the global),
  sea.gdshader K8SEA, world.gdshaderinc applyPaintK8 (u_k8kind) + hero k8 rim + MASK blue = hero only when k8 on, NEW post3d_k8.gdshader
  (r5 tilt DOF 64 taps + protectL, AO / atmos / rays as post3d, LookPass warm / pair grade (mask b) / split / fog 40 steps / streaks).
  project.godot: 16 g_k8_* shader globals (defaults = off). native_main.gd (# (k8)): post_k8 material + post_q in _build_viewports,
  _set_world -> new func _set_k8 (globals, quad swap, params in effect, fin8, per-material kinds once).
- 16:10 builders/act3/look_k8.gd: kind_of (paint.js k8KindOf), glob(t, cam, shot, ctx) (TOD, r5Frame + capDof, sun elevation,
  lights, K8U/K8M, LookPass + r5 DOF + final in effect, old keys as restored), shot_a1(). STATE PARITY (tools/look_k8_test.gd +
  tools/look_k8_diff.py, 13 A1 frames, k8 block at the last sub-frame): 212 keys, every key <= 1.8e-6 (K8M.uK8SunView), light matrices
  5e-5 (= export 1e-4 rounding). Skipped: per-pass camera matrices (uInvProj/uCamWorld), uShadowM (shafts not ported), the DOF
  material's uFocus/uAperture (previous sub-frame's values).
- 16:12 playthru: + look/shaders/post3d_diorama.gdshader (generic tilt-shift DOF + two-colour grade + height fog / streaks, post3d uniform names + new ones defaulting off) + README row; scan.py: 0 findings. Not GPU-compiled yet.
- 16:16 IDS / PIVOTS for the behaviour (native ids = "rooma_" + name; (n) = drop export index; RoomA = builders/act3/rooma_w.gd):
  Every object: "pivot" (scene-graph node) + "local" (matrix rel. to the pivot's REST world matrix) -> world(t) = pivot_world(t) * local.
  RoomA.pivots() -> {name: {w (rest world), parent, anim (what drop_r5 frame() does)}}; RoomA._graph() builds them.
    world: conduit(2255, inst: RoomA.conduit_xf(phase, scale) = Dashes.set for cp0->cp1, gap 4; A1 = (0, .6); colour #5a4a55 x1 /
           lit #ff9ae6 x2.2) plinth(2271) stub(2272) stub_lip(2273) stub_crumbs(2274, inst 110) pad(2300) pad2(2301) [pads visible
           t >= SLASH[0]+.04+RISE = 86.83]
    wall: wall_body(2256) wall_cren0-4(2257-61) wall_ledge0-1(2262-63)        stele: stele_body/break/cap/text(2275-78)
    amp: amp_base cab grille stripe(2267: emissive 1.4+2.5 pulse after LZ.plug) lens lensglass(2269: colour #ff5fd2 x lensK(t))
         knob (2264-70)
    plate: plate_base(2279) plate_slab(2280: y 1.5 / .6 held) plate_edge0-3(2281-84: shared edgeMat #5a5048 / held #ffe7a8 x3)
    socket: socket_ring(2285: opacity t<RISE_R ? .45+.4 sin(8t)^2 : .3) socket_box(2286) socket_hole(2287)
    recv (rest y = LY - RISE_H = -38; rises at RISE_R 89.68): recv_base/post/ring(2288-90); recv_crystal (y +40) -> recv_gem(2291,
         rot.y 1.6 t lit, emissive) recv_aim -> recv_fin(2292); recv_pulse (ring, hidden; Crystal.pulse)
    gate (rot.y PI): gate_postL/R lintel(2293-95) gate_lamp0-2(2296-98: emissiveIntensity 4 smooth(LAMPS[k]) flick) gate_field(2299:
         ShaderMaterial shader_src builders/act3/rooma_field.gdshader, uniforms uT/uOpen/uFlash; native_main now draws it)
    slab (BASE, rot.y -heading(BASE, LAND)) -> slab_pier [pierG: y = -(1-max(0,e1)) (LEN+240), vis e1 >= 0]: slab_pier(2302)
         slab_beam(2303: material -> pier's at RUN-.05)
       -> slab_leaf [leafPivot: rest (6.5, 1, 0); y = pivY - (1-max(0,e2)) (LEN+240); rot.z = -flat*fall; vis e2 >= 0]:
         slab_leaf (box, hidden in the engine) slab_hatchback(2304, opacity .2 after SHOT[3]) carve_fixtures (t < CUE.functions 89.95)
         carve_functions + carve_functions_floor (after; floor uniforms uGlow/uGain = setGlow)
       -> slab_strut [y = STRUT.anchorY - (1-max(0,e3)) (LEN+240); vis e3 >= 0]: strut_bar(2305)
       -> strut_crystal [rot.z = flat*fall]: strut_cup(2306) strut_pulse(hidden) -> strut_gem(2307) ; -> strut_aim [rot (0,yaw,pitch)
         order YZX = Ry*Rz; A1/A1F: (2.3, .45)] -> strut_fin(2308)
  t_on 86.385 + oracle_uuid on every object (k8ground convention): in the drop export the 54 mapped objects inherit the oracle tracks;
  the carve / hidden ones (no export record) start hidden until a behaviour shows them.
- 16:16 native_main._build_native (# (rooma) edits): ShaderMaterial records with "shader_src" (a builder .gdshader) get a
  [main, MASK] ShaderMaterial pair (uniforms: numbers / vec2 / vec3 / Tex names); empty pairs (ShaderMaterials with no port) are
  skipped instead of crashing. builders/act3/rooma_field.gdshader (Field), rooma_carve_floor.gdshader (FUNCTIONS rainbow floor),
  rooma_carve.gdshaderinc (CARVE_COMMON port, NOT wired: the carve faces render through the world shader as plain graphite paint
  until the look owner includes it; integration recipe in its header).
- First-half check: stills ra_fh1 (--native all incl. rooma) vs ra_fh0 (all minus rooma) k 30,120: pixel-identical (max 0).
- 16:20 PIXEL PARITY (drop export, frames 0,6,12,30, back-to-back, oracle replay for everything else):
  NATIVE= ./stills.sh k8d0 0,6,12,30 --world ../drop_oracle/world  vs  NATIVE= ./stills.sh k8d1 ... --native k8ground
  (2072 oracle chunk meshes replaced by native via oracle_drop/uuid): max |diff| 0 in all 4 frames (pixel-identical).
  State parity re-run with the uuid convention: 0 / 162350 mismatches (engine cams and --chain 1). No playthru changes needed
  (voxel_mesher/rng/m4 already exact). Cache cache/world/k8ground.* ~112 MB, build 8-10 s.
  LEFT: sunbeam cone (k08b beamAt; off in act3.drop: r5 beam 0) = needs a 'k8beam' shader kind; k8grow vertex scaling (GROW_VS)
  is the look agent's shader (mat keys '|k8grow' + 'k8stub'; oracle mats lack the stub: drop export mats 45 mesaA .12, 46 mesaB .2,
  47 meadow .2, 49 meadowFlower 0.0; 44 strip / 48 stripFlower = noPaint, no grow). Perf: 3247 objects -> 3247 material pairs;
  native_main could share pairs per mat["k8mat"] and ArrayMeshes per variant geometry.
- 16:26 + later-shot props in group rooma (hidden, oracle -1): cable0-13 (RoomA.cable_xf(a, b, sag)), string0-3
  (RoomA.string_xf(a, b)), fx45_ring0-8, fx45_hot0-13. rooma = 98 objects. NOT ported: R.glows (Sprites + glowTex canvas: no export
  record, no sprite path), R.beams (use props_w Beam), canopy / PB.cap (voxfig capGeo), r10 heroes.
- PIXEL PARITY (drop export, no --bhv): ra_r = --native rooma,rooma_carve (rest oracle) vs ra_o = oracle path, k 0,6,12,30:
  differences ONLY at the gate force field (native now draws it with rooma_field.gdshader; the oracle path drops ShaderMaterial sh3,
  the engine shows it: eng_a1/t86.800) + at k30 a faint frame-wide residue (outside the field: 3.1% px > 2, max 33/255; likely the
  field's bloom). Everything else pixel-identical. (ra_n = --native all: extra diffs at the pier / hero edges come from other groups:
  absent in ra_r.) Carved faces: not drawn by the oracle (never exported) nor without a behaviour (t_on rule): drop_bhv must show
  carve_fixtures for t in [86.91 rise, 89.95). Compare sheet: scratchpad ra_cmp.jpg / ra_cmp2.jpg.
- Addon candidates (NOT moved: an addon edit re-hashes every group's cache): rooma_w.ring_geo (RingGeometry), quat_unit
  (Quaternion.setFromUnitVectors), rooma_carve.edt (Felzenszwalb EDT).
- 16:30 PIXEL PARITY A1 (oracle world path: NATIVE= ./stills.sh <tag> 0,6,12 --world ../drop_oracle/world; vs drop_oracle/out/eng_a1,
  tools/k8_still_metrics.py, hero mask grown 24 px excluded). BEFORE (= live tree minus the k8 changes, scratch copy): world dE 6.07 / 6.03 / 7.15
  (mean 6.42, p95 16.2), SSIM 0.706. AFTER (out/k8a): world dE 3.34 / 3.25 / 3.58 (mean 3.39, p95 12.3), SSIM 0.763. (The pillars were not in
  these frames any more.) Residuals seen: plateau-top plaster tufts at full height (engine growWithColour stub 0.2 vertex scaling: ground agent),
  gate field unlit (props), Godot slightly sharper (~0.3 px), sun shafts not ported (A1 looks across the sun: in-scatter ~6% of ambient).
- 16:20 Room A behaviour in drop_bhv._room (A1 + A1F, t < 88.052): slab pier / leaf / strut rise (pivot chain from RoomA.pivots(),
  world = pivot_world(t) * local), strut crystal aim YZX(0, 2.3, 0.45), pads, socket ring opacity, gate field uniforms (closed),
  carved FIXTURES face visible with the leaf (until 89.95), hidden leaf box / pulses. bhv_dump now maps half-2 objects by
  oracle_drop + oracle_uuid; oracle_map.py strips '|k8' from material keys.
  STATE (50 frames): 465 of 524 dynamic oracle objects covered natively, v_bad 0, m_err max 7.4e-5 u, mat err 3.3e-7. Uncovered:
  53 r10 hero meshes (heroes = oracle replay, by design for now), sky sphere (Godot sky), 4 far drawn-strip quads + parapets (half-2
  objects without a native builder: oracle).
- 16:28 first-half regression check: stills fh2 k30/120 (current code, default args) vs bhv2 clip PNGs: k30 mean 0.85, k120 mean 4.98 /
  8% px > 8, the diff is ONLY on the heroes (stills pre-roll 2 frames vs the clip's continuous springs / feet), world ~ grain. OK.
- 16:30 stills dbh2 (all native + bhv + look agent's k8 work in progress): world dE 3.31 (p95 12.0), SSIM .763 vs engine
  (dbh1 7.28 without k8). Visible gaps: r5 DOF strength (engine blurs the wall / mesa much more), mesa-top grass (k8grow stubble).
- 16:34 OLD RANGE IDENTITY: ./stills.sh k8old2 30,120 (live tree, default native + bhv) vs the same stills from a scratch copy of the
  live tree with only the k8 changes taken out (scratchpad mkbase.sh): f0030 / f0120 AND masks m0030 / m0120 bit-identical (max diff 0).
- 16:34 + k8grow (k08b.js growWithColour) in world.gdshaderinc vertex(): u_k8grow / u_k8stub from the material key "|k8grow" +
  "k8stub" (k8ground's native mats; oracle mats default stub 0.2), scale y (and xz when stub 0) by mix(stub, 1, coverage at the instance origin).
  look_glob.glob dispatches to look_k8.glob for t >= 86.385 when cam carries "look" (+ focus, target): drop_bhv's S.cam (verified equal to
  look_k8.glob directly). post3d_k8 + playthru post3d_diorama GPU-compiled OK (scratch shtest.gd).
- 16:38 (finisher agent) baseline: grass k8grow already active in the current tree (dbh2 predates it): stills cur0 (0,6,12) world dE 3.283 (p95 11.8) SSIM .774
- 16:39 carve (rooma_carve.gdshaderinc) hooked into world.gdshaderinc under #define CARVE (vertex cv_vertex, albedo after paint,
  rough/metal/normal/key+emit) + once-block shader swap in _set_k8, BEHIND --carve 1: the include does not compile in Godot (mutable
  shader globals gNL/gKeyVis/gEmit/gRough/gMetal: "Expected initialization of constant"). Fix needed in the include (rooma owner): drop the
  globals, carveAlbedo(base, out vec3 gNL, out float gKeyVis, out vec3 gEmit, out float gRough, out float gMetal), cv_normal(vec3 gNL);
  world.gdshaderinc already calls it that way. Then default --carve on.
- 16:39 FINAL oracle-path A1 stills with k8grow: NATIVE= ./stills.sh k8b 0,6,12 --world ../drop_oracle/world -> world dE 3.35 / 3.22 /
  3.50 (mean 3.36, p95 12.1), SSIM 0.773 (before 6.42 / 0.706). DOF check: DOF on vs off at k6 differs (mean 2.8 levels); residual vs engine
  ~0.75 px gaussian on the wall (engine softer), tower / sea match. DONE (see report).
- 17:xx (finisher) DOF: radius x1.5 / x2 tests (dbg) -> world dE 3.284 / 3.320 vs 3.283: the DOF is matched (as look_k8 said), not changed.
  AO was the gap: post3d_k8 GTAO (a) now skips the engine's userData.noAO meshes (k8ground grass chunks: o["noAO"] -> MASK pass
  green = 0.5 via u_mask_noao, t >= 86.385 only; post3d_k8 skips AO on those pixels and ignores them as occluders, = GTAOPass
  overrideVisibility) -> 3.04; (b) k8 AO strength --ao_k8 (default 0.3; first half keeps ao_k .8) fitted: 0 / .25 / .4 / .8 ->
  2.87 / 2.85 / 2.88 / 3.03. Stills lk1 (0,6,12): world dE 2.858 (p95 9.79) SSIM .815 (was 3.283 / 11.8 / .774).
- carve: rooma_carve.gdshaderinc fixed (out params; cv_vertex inlined in world.gdshaderinc vertex(): Godot forbids varying writes in
  functions); native_main --carve default 1. Per-frame carve uniforms in A1F (< 88.05) are static in the engine (glow/backK/hatchK
  change only from 89.95 / SHOT[3]) -> nothing to drive yet.

## 2026-12-02 16:54 DECISION (Jade): heroes after 86.385 = smooth glTF cast (option 2)
- The master switches to r10 voxel figures at 86.385; Jade wants the smooth glTF cast for the rest of the video instead. Hero animation for the drop onward is a new project; --drop_heroes oracle stays as the interim until it lands.
- 17:4x A1F: engine refs t86.833/87.0/87.4/87.8/88.033 rendered into drop_oracle/out/eng_a1 (eng_survey, mblur 8, 26 s). NOTE the
  headless survey's 86.833 is STALE (still the A1 framing; the master full_v4.8b and Godot both cut at 86.819 -> ignore k13).
  Stills lkf1 (carve on) vs lkf0 (--carve 0), k18/30/42/49: world dE 2.05/2.01/1.98/1.97 both (the carved face is csTag = in the hero
  mask), FULL dE 7.99-8.93 -> 2.57-2.69, SSIM .75-.81 -> .87-.89. Carved FIXTURES matches the engine (letters, hatch, raking key).
  Sheet: scratchpad lkf.jpg. Sun shafts: skipped (A1 in-scatter ~6% of ambient; not cheap: needs a light-space depth pass).
- 17:02 CLIP act3a: REUSE=bhv2 DROP_FRAMES=0:50 ./render_act3.sh act3a (--drop_heroes oracle default) -> 200 frames 81.4-88.033,
  drop part 350 s wall (Godot + ffmpeg), 0 shader errors. drop_metrics act3a_drop (frames 0-12 + 18,30,42,49; k13 ref stale):
  world dE 2.61 mean (A1 k0-12 2.43-3.07, A1F 1.97-2.05), p95 8.86, full dE 4.68, SSIM .826. Sheet: scratchpad act3a_drop.jpg.
- REVIEW PAIR (540p, audio, 200 frames each, aligned: checked 81.4 / 84.4 / 86.9 / 88.033):
  bakeoff/godot_native/out/act3a/review/engine_master_v4.8b_81.400-88.033_540p.mp4 (cut from engine/out/master/full_v4.8b_1080p.mp4)
  bakeoff/godot_native/out/act3a/review/act3a_godot_81.400-88.033_540p.mp4 (= out/act3a/act3.mp4)
- playthru: post3d_diorama.gdshader + uniform ao_mask_skip (pair_mask g in (.3,.9) = no AO / not an occluder; default off); scan.py
  0 findings; still not GPU-compiled there.
- OPEN: gate lamps read lit (glossy #3a3540 spheres reflect Godot's sky radiance; engine: dark) ; sun shafts not ported; per-frame
  carve uniforms needed from 89.95 (FUNCTIONS glow) / SHOT[3] (backK, hatchK); heroes = oracle r10 replay (Jade decision pending).
