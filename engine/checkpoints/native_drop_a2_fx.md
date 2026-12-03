# native_drop_a2_fx: unit FX (hero-coupled effects act3.drop 88.05-93.0 native in Godot). Started 2026-12-02 18:09.
Own files: builders/act3/drop_fx_bhv.gd (+ new builders), small `# (dropfx)` edits in native_main.gd. $0, no commits.

## 18:09 start: reading plan/handoff/a1 checkpoint + engine sources.

## 18:11 PLAN (FX)
- Engine oracle for FX state: NEW bakeoff/drop_oracle/tools/dump_fx.mjs (headless, post.render stubbed, getWorld() -> W._r4 / W._pb / R.r5 /
  R.roomA5): per sample (120 Hz, 88.0-93.05) R.beams[0] segs, R.glows[0-7] (+ the two Crystal.glow sprites), cable, strings, canopy, PB.cap,
  firefly (matrix, U.glow, part matrices), fx45 rings/hot, camera q, + ANCHORS (Max hand R/L + guitar strum point, Charlie (visible variant)
  hands + head, Jade hands, amp lens/jack, crystal centres). Once: capGeo + firefly rig geometry + glowTex as canonical data (data/dropfx/).
  -> bakeoff/drop_oracle/fx_a2/fx.json. Doubles as the anchor FALLBACK table when the smooth cast is not there.
- Godot: builders/act3/dropfx_w.gd (world group "dropfx": beam0 seg core/glow x2, glow sprites x10 (one canonical glow texture),
  canopy + cap, firefly rig parts) + builders/act3/drop_fx_bhv.gd (registered after drop_bhv) writing rooma_cable*/string*/fx45_* and dropfx_*.
- SPLIT WITH W (proposal): FX owns R.beams[0], R.glows, Crystal.glow sprites (strut + recv), cable, strings, canopy/cap, fx45, firefly;
  W owns Room A props state (receiver rise, crystal gem emissive/spin/aim, pulse rings, lamps, conduit, plate, lens colour/stripe).
  Firefly source of truth: drop_fx_bhv.gd static func firefly_at(t, recv_c) -> {p:[x,y,z], yaw, glow, vis} (pure fn of t + receiver centre);
  W's A4 camera can call it (ffp = firefly position if visible else recvC).

## 18:23 built (not yet verified)
- bakeoff/drop_oracle/tools/dump_fx.mjs -> bakeoff/drop_oracle/fx_a2/fx.json (607 samples 88.0-93.05 @120 Hz, 2 s run; gitignored).
  Engine windows: beam 89.95-92.75; glow0 90.058- / glow1 90.15- / glow5 89.95- (to 92.75), glow4 recv 90.158-; glow6 (hero hit) NEVER
  (no hero blocks the engine beam); glow7 89.933-90.142; cable 89.067-93.8 (plug in hand 89.06-89.69); strings 88.325-88.983; canopy
  88.3-89.017; cap 88.067-88.292; firefly 91.117- (FF.on 90.9 falls in the FUNCTIONS stop -> appears on the re-hit); rings 89.933-90.408 +
  91.117-91.408; hot cable 89.933-91.6. Charlie hatless variant 88.067-89.017 (CAST: same window).
- tools/dropfx_data.py -> data/dropfx/{glow.png (THE glow texture, byte-exact glowTex canvas), cap_geo.json (capGeo), firefly_rig.json,
  anchors_engine.json (engine anchors 120 Hz: hands/head/strum/root per hero, crysC, recvC, camera q = the FALLBACK table)}.
- builders/act3/dropfx_w.gd (group dropfx, 30 objects: beam segs, 8 + 2 glow sprites, cap, canopy, 16 firefly parts) registered in
  act3_world.gd MODULES; builders/act3/drop_fx_bhv.gd registered in act3_bhv.gd after drop_bhv. tools/dropfx_test.gd + dropfx_diff.py.
- ANCHOR API I read from the smooth cast (CAST, please expose one of these): node.anchor(what) -> Vector3 (Godot world m) or null, with
  what in {hand_r, hand_l, head, strum, root}; else child Node3D "anchor_<what>"; else instrument.strum_point(); else bones
  RightHand / LeftHand / Head / Hips. ctx.smooth_nodes = {jade|charlie|max: PlaythruCharacter} (native_main (dropfx) edit, below).
- FIREFLY source of truth (W): preload("res://builders/act3/drop_fx_bhv.gd").firefly_at(tc, recv_c, ctx.beats) -> {v, p, yaw, anim, glow};
  tc = drop_r5's mapped clock (funStop[0] 90.375 inside [90.375, 91.11)), recv_c = receiver crystal centre. A4 camera: ffp = p if v else recv_c.

## 18:26 STATE PARITY (engine anchors, tools/dropfx_test.gd + dropfx_diff.py, 595 samples 88.05-93.0 @120 Hz)
  v_bad 0 for every effect; max matrix / position error: beam core+glow 1.2e-3 u, glows 0-7 <= 4.9e-4 u (opacity <= 7e-6), crystal glows
  3.5e-4, cable 1.5e-4, strings 1.1e-3, cap 2.0e-4, canopy 6.5e-4, fx45 rings 3.1e-4 / hot 4.9e-4, firefly parts <= 5e-6 before 93.0
  (the engine runs no 3D frame() from 93.0 = dance insert: its 93.0+ samples are stale). glow2/3/6 never on (engine too).

## 18:28 export mapping + native_main (dropfx) edits
- tools/dropfx_map.py -> out/native_map_a2_fx.json: dropfx beam segs -> world_a2 2574-2577, cap 2485, canopy 2593, firefly parts 2486-2501
  (state-matched vs my engine-anchor dump). fx45 rings / hot are NOT in the world_a2 export (their root is hidden at snapshot) and
  R.glows are Sprites (never exported): nothing to replace. W maps cable/strings (native_map_a2.json).
- native_main.gd (# (dropfx), 4 spots): --native_map accepts a comma list (merged in order): use
  --native_map out/native_map_a2.json,out/native_map_a2_fx.json ; ctx.smooth_nodes + ctx.fx_src (--fx_src engine|off|auto);
  with --bhv native the smooth cast is posed BEFORE the behaviour modules (anchors current), not again after.
- Stills fx1 queued (GPU lock): 12 frames k 4,13,22 (A2) 43,56,58 (LZ) 67,82,94 (A3) 103,118,139 (A4) on world_a2; master refs
  out/dropfx/master/f%04d.png (frame-exact: master frame 2642 + k). FX-region metric: tools/dropfx_metrics.py <tag> <tag_off>.
- 18:29 playthru (generic, scan.py 0 findings): behaviour/beam.gd + PlaythruBeam.block (beam stopped by character capsules),
  sag_segments (hanging cable / rope), billboard (Sprite-style camera-facing quad); README row. drop_fx_bhv uses them (parity unchanged).
- 18:30 CAST: anchors read via PlaythruCharacter.anchor(name) -> Node3D. Names tried, in order: hand_r|hand_R|palm_r|palm_R,
  hand_l|..., head|cap, strum|guitar_strum|strum_point, root|hips; then child "anchor_<what>", instrument.strum_point() / strum_node,
  bones RightHand / LeftHand / Head / Hips. Please name your anchors one of these (strum = Max's guitar strum point, the cable start).

## 18:38 stills fx1 (12 frames, world_a2, default args = native all + bhv + smooth cast): 0 script errors.
  Sheets master | Godot: bakeoff/godot_native/out/dropfx/fx1_a.jpg (A2 k4/13/22, LZ k43/56/58), fx1_b.jpg (A3 k67/82/94, A4 k103/118/139).
  Visual read: cap in Charlie's hand (k4), canopy + strings over the glide (k13, k22), LZ rings out of the Godot guitar + lens flash (k56,
  k58), beam lens -> crystal -> receiver with meet glows (A3), firefly on the lit receiver + recv glow (A4 close-up), pull-back beam (k139):
  all match the master's placement / timing. Anchors came from the live smooth cast (drop_heroes smooth in this tree).

## 18:42 FX-region still parity (tools/dropfx_metrics.py fx1 fx0: fx0 = same render with --fx_src off; region = where the FX change
  the picture; dE2000 vs master full_v4.8b), fx1 = ENGINE anchors (no smooth cast in that run):
  k4 88.20 cap-in-hand 12.4 (without FX 17.0) | k13 88.50 canopy 6.9 (22.2) | k22 88.80 canopy 12.0 (17.5) | k43 89.50 cable 21.6 (22.8)
  | k56 89.933 rings 15.3 (14.8) | k58 90.00 rings+flash 10.7 (15.2) | k67/82/94 A3 beam 5.0/4.9/4.8 (8.4/8.7/8.8) | k103/118 A4 firefly +
  receiver glow 9.6/9.4 (19.2/14.9) | k139 pull-back beam 9.1 (14.0). Full-frame dE improves everywhere (A4 k103 14.5 -> 8.9).
  Residual = hero differences (export heroes vs master voxel figures) under the FX, LZ ring/cable sit where the ENGINE guitar is.
  Sheet: out/dropfx/fx1_metrics.jpg; LZ crops out/dropfx/lz_crops.jpg (master | FX | no FX).
- Charlie's cap with the smooth cast: CAST's worn_prop layer holds his REAL glTF cap in the hand (88.06-88.3) and leaves it "external"
  88.3-89.025 -> drop_fx_bhv places that same prop_node() as the canopy (grows from real size to the engine canopy width at full bloom,
  brim along his heading, engine tilt; strings to the rim), dropfx_cap / dropfx_canopy (engine capGeo) only without a live cast.
  -> one canonical cap look. (Direct node placement: not in the S-state dump.)
- 19:03 stills fxs1 (--drop_heroes smooth, k 4,13,22,43,56,82,103): LZ rings now leave the GODOT guitar (live 'strum' anchor);
  beam/firefly unchanged. Canopy still engine capGeo there (glTF cap path not engaged in-render; fixed the cap width (prop mesh carries
  the whole body's vertex array: extent from indexed verts = 0.268 m) + debug prints; re-render fxs2 k4,13,22 queued).
  Sheet: out/dropfx/fxs1.jpg (master | Godot smooth).

## 19:15 smooth cast live (fxs3, --drop_heroes smooth, k 4,13,22,43,56,58,82,103): 0 script errors
- FIX native_main (dropfx): ctx.smooth_nodes keyed by PlaythruCharacter.id (node names get de-duplicated to max2/charlie2/jade2 ->
  fxs1 had silently used the engine fallback). Now: "[drop_fx_bhv] live anchors from the smooth cast: [max, charlie, jade]" and
  "canopy = Charlie's own glTF cap (worn_prop), width 0.268 m".
- Read: LZ rings + hot cable + spark leave the Godot guitar (CAST 'strum' anchor), plug cable to Max's 'plug_r'; canopy = his real cap
  blooming to engine width with strings to his hands (k13/k22); beam / glows / firefly as before. Sheets out/dropfx/fxs3.jpg,
  out/dropfx/fxs3_hat.jpg (master | smooth+glTF canopy | engine capGeo canopy).
- For CAST: at k4 (88.20) the held real cap is not visible from the A2 camera (his right hand is in front of his body; master holds it up
  beside his head) -> pose / reach for the held window if it should read.
- Known gaps: receiver close-up (A4 k103) Godot glow haze weaker than master (bloom / sprite stacking difference, positions exact);
  glTF canopy orientation is derived (brim along heading via skeleton rest basis), no engine reference for that mesh; no
  FX-region metric for the smooth-cast run (would need an --fx_src off twin); after 93.0 (dance insert) nothing checked.
