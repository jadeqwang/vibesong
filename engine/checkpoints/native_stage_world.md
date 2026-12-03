# native_stage_world: unit W (world/behaviour/cameras/look) of the native_stage port (s1-s2 + s75-s159). Parent: native_stage.md.
## 08:43 start. Export chain launched: bakeoff/drop_oracle/out/st_chain.sh (log out/st_chain.log): world_st FROM 109.6333 TO 112.4333
  (frames 3289-3373, idx i -> t = 109.6333 + i/30, s = i + 75), world_v2c FROM 107.1667 TO 107.2 (s1-s2), then culls. .gitignore += world_st, world_v2c.
## 08:49 export world_st done (1804 objs, mats 77; cs:stage_cone/pool_0-2 = manifest 138-143; lights: the 3 P.spots are SpotLight records,
  uuids = look_glob SPOT_IDS f1f6 (Jade) / 706d (Charlie) / bc11 (Max)). Maps/bursts/prep + world_v2c + culls queued behind the GPU lock.
  FOUND (look gap, all paths incl. oracle): native_main mapped EVERY non-hemi light onto the sun / fill DirectionalLight (a spot with i > 2 became
  "the sun"). FIX (# (st), native_main.gd _spot/_set_spot): SpotLight records -> Godot SpotLight3D (same pow(d,-decay) window falloff; energy i/PI
  x U^-decay; angular exp 1.97 fitted to three's smoothstep penumbra .45); per-frame angle/pen/dist/decay from the light record if present.
  Old exports: spots stay i = 0 -> hidden nodes, no change.
## 08:49 SPLIT PROPOSAL (FX please ack in your checkpoint): W = cameras (+shake), look/glob, sun/hemi/fill + the three SpotLights
  (light state), SYNTAX books (geometry + slam/topple + MISS colour), P.burst/P.sparks bursts (book dust / slams), mesa-B paint ledger, k8beam off.
  FX = bugs, spot cones + pools (cs:stage_cone/pool_*), glows, the checker floor (FX.checker is battle_fx.js, flat decal), caps/rings/axle.
  W will expose the spot pose as a static: st_bhv.gd spot_at(t, i, hero_pos) -> {k, lamp, aim, col (band/base hex), band, cone_op, pool_op}
  so FX's cones/pools use the same numbers. Engine dump hook added: battle.js globalThis.__ST_BTL (marked "st dump hook", no render effect).
## 08:57 SCHEMA (for FX + CAST). Engine dump hook battle.js globalThis.__ST_BTL (setup closure: W, P, cast, FX, heroesAt, bugsAt, hitStop,
  spotLamp, bookPose, SHOTS_R5, PARTY, STAGEB, BUGB, BOOK_A, FALL, BAND_T, BAND_CUT, T1_CUT; .last per frame = {t, tw, pos, sh, H, S, dark, look,
  spotsIn, checkerIn}). Dumper bakeoff/drop_oracle/tools/dump_st.mjs <out> [FROM TO HZ] -> bakeoff/drop_oracle/world_st/hero_tracks.json
  (109.55-112.5 @120 Hz, 346 samples from 109.625; no samples under card 05). Engine units; matrices = matrixWorld column-major 16.
  { hz, from, t[], tw[] (hit-stop time = t here), dark[] (0.25 in the window),
    cam[] {pos (incl. shake), tgt, fov, focus, look (the shot's LOOK overrides incl. r5; null on T1), ext},
    heroes{jade,charlie,max: [{x,y,z, anim, frame, t, facing, rotY, hat, pencil, visible}]} = heroesAt(tw) (Jade typing: anim 'drum' 111.24-111.705,
      frame floor(beat*4)%2; 'draw_rainbow' t-ENTER 111.705-112.005; band: Jade 'sing', Charlie/Max 'chord' frames on the 8ths),
    fig[] {n: {g {v, m} (hero group = H x,y,z exactly), hR, hL}},
    bugs[] {name: {s (bugsAt state: x,y,z, pose, rotY, facing, glitch, glitchSync, u, visible, ...), g {v, m}, anchor}},
    spots[] [x3: Jade gold, Charlie rose, Max teal] {cone {v, m, op, col}, pool {v, m, op, col}, light {i, col, pos, tgt, angle, pen, dist, decay}}
      (op / i = the IN-FRAME values: battle render() zeroes them after the frame, so the export tracks have opacity 0 / i 0 for the cones,
      pools and spot lights -> the oracle path draws NO spots; FX must drive cones/pools natively),
    books[] [x6 {v, m}], checker[] {v, m, op, p, sc} (in-frame), + PARTY, STAGEB, BUGB, BOOK_A, FALL, BAND_T, bookDims, shots }.
  Spot formula for FX: st_bhv.gd static spot_at(t, i, hero_pos, dark, beat_at(t)*4) -> {k, lamp, aim, dir, len, cone_op, cone_col, cone_scale,
  pool_op, pool_col, pool_pos, light_col, i, angle}; cone matrix = T(lamp) * R(fromUnitVectors((0,-1,0), dir)) * S(cone_scale); hero_pos(n, t)
  (instance) = heroesAt position (band: STAGEB; T1/face: PARTY + Charlie's beat bob + his T2 step-up 112.1-112.32).
## 09:02 code written (not yet run): builders/act3/st_bhv.gd (registered in act3_bhv MODULES after v2_bhv; v2_bhv now stops at V2_T1 107.22):
  cameras band / t1 / face / fire + FALL shake, battle LOOK (dark .25, g 1) + the shot look (BAND_LOOK / BAND_KEY / BAND_R5), glob via look_glob,
  the 3 spot lights into glob.lights, P.burst (book slams + falls), the paint ledger (mesaB_tops spheres under PARTY on the stops, edge 16; disc /
  seats / arch clear), the books (st_w.gd), k8beam off. builders/act3/st_w.gd (group st_books: 6 x cover / pages / lab0 / lab1, t_on, labels =
  data/st/book_label<i>.png). look_k8.gd: params.bloom = bloomAmt x bloom (# (st); no other module passes bloomAmt). data/st/r5cull.json
  (tools/st_r5cull.py: band n52, t1 n51, face n0). tools: st_bhv_smoke.gd + st_vsdump.py (parity vs dump), st_maps.sh, render_st.sh.
  NOTE oracle tracks: book pages/cover uLAll tracked (books 3, 4 in window); mesaB tops paint = mat0 (constant in window).
## 09:17 PARITY st_bhv vs engine dump (tools/st_bhv_smoke.gd + st_vsdump.py, 346 samples @120 Hz 109.625-112.5):
  cameras band 101 / t1 144 / face 96 / fire 5 samples: pos <= 7.4e-7 u, dir <= 1.2e-6 deg, fov / focus exact (incl. the FALL shake);
  spot lights (3 x 346): intensity <= 5e-7, colour <= 5e-7, lamp exact, aim <= 7e-7, angle exact; hero_pos (spot targets) <= 7e-7 u.
  Books: positions exact; rotations = Ry(yaw) Rx(phi) (bookPose YXZ). The dump AND the oracle tracks show Rx Ry instead (up to .64): an export
  artefact: battle render()'s finally sets book.rotation.order = 'XYZ' (re-derives the quaternion from the YXZ angles) and the recorder's
  updateWorldMatrix runs after it; the drawn frame used Ry Rx. Native follows the drawn frame.
  Maps: tools/st_maps.sh world_st (oracle_map + k8g map 1613/1613 ALL OK + books -> 144/147/.../159 + labels), tools/v2_maps.sh world_v2c.
  Stills w_st1 queued (world_st idx 3,15,24,30,45,55,62,72,84).
## 09:31 STILLS w_st1 (world_st idx 3,15,24,30,45,55,62,72,84 = s78..s159; 0 script/shader errors) world dE vs master (tools/st_metrics.py,
  hero mask + subtitle / 舞台 / typing-box masks): band s78 8.53 / s90 9.80 / s99 9.75 | t1 s105 4.03 / s120 4.35 / s130 4.63 | face s137 2.49 /
  s147 2.79 / s159 4.01 -> band 9.36, t1 4.34, face 3.10 (out/w_st1/sheet.jpg). Layout / books (SYNTAX on the floor, 语法书, MANUAL) / column /
  checker / arch all match by eye. Band gap: FX cones (strong pink additive haze over the left column) + saturated pools; my world regions
  (floor, sky, arch) within ~10/255. T1: the master's spot on Jade is much brighter (white floor pool + glow) than the Godot SpotLight ->
  testing energy x PI (--spot_k, debug arg # (st)) in w_st2.
## 09:52 spot energy A/B (w_st2 = x PI, idx 15 / 45): band floor under Max 143 (master 145) vs 87 with /PI; T1 world dE 4.35 -> 4.08, band
  s90 9.80 -> 10.11 (FX pools brighter under it); heroes take the master's coloured spot key. ADOPTED: SpotLight energy = i x U^-decay (no /PI).
  s1-s2 stills w_st1v (world_v2c, v2_bhv K shot): world dE 4.93 / 4.92 (layout, bridge, tripod match; cast lags = CAST).
## 09:52 NOTE FX: in w_st1 band stills the stage cones read as a strong pink/teal additive haze over the left column and Max (master: faint grey shafts) and the pools are saturated discs (master: soft warm floor light, mostly the SpotLight itself). Full render stw1 starting (render_st.sh).
## 10:20 FULL RENDER stw1 world_st part: ./render_st.sh stw1 (85 frames, 0 script/shader errors) -> bakeoff/godot_native/out/stw1/st/f0075-f0159
  (+ m masks). World dE vs master (out/stw1/metrics.txt, sheet out/stw1/sheet.jpg): band 9.94 | t1 3.87 | face 3.08 | all 5.43.
  s1-s2 part (world_v2c) re-run separately (the first script run died after the world_st part when its shell exited): ST_PARTS=world_v2c:0:2.
  Verse-2 regression still w_streg (world_v2b idx 150 vs v2f3 k354): world (hero-masked) mean abs diff 1.9/255 = unchanged (heroes differ: the
  cast was re-taken since v2f3).
  Known: the stronger spot (x PI) makes a hot white highlight on Charlie's acoustic guitar strings/top in the band shot (CAST material spec / bloom);
  band dE dominated by FX cones/pools + hero mask edges; T1 master Jade "glow" (bright white aura) not reproduced (hero look / FX).
## 10:55 stw1 COMPLETE (87 frames, s1-s2 + s75-s159, 0 errors). render_st.sh fix: the FX-map $( [ -f ] && echo ) failed under set -e when no fx map (world_v2c) -> '|| true'. World dE per shot: per shot: v2K 4.92 | band 9.94 | t1 3.87 | face 3.08 | all 5.42. DONE (unit W).
