# native_battle_world: unit W (world/behaviour/cameras/lights/look) of the native_battle port (s160-s356, 112.4667-119.0). Parent: native_battle.md.
## 14:09 start. Read COMMON_BRIEF, native_stage_world/look/stage. Template = stage W tools.
## 14:15 export world_bt launched + done (bakeoff/drop_oracle/out/bt_chain.sh, log out/bt_chain.log): FROM 112.4667 TO 119.0 (frames 3374-3570,
  idx i -> t = 112.4667 + i/30, s = i + 160); 1845 objs, mats 84. maps/bursts/prep + culls running (GPU lock). .gitignore += world_bt.
  Export objects of note: cs:stage_cone/pool_0-2 = manifest 155-160 (FX), bursts 179 burst / 180 petals / 181 sparks, the giant PENCIL = 182 body /
  183 wood cone / 184 pink tip / 185 ferrule / 186 blue cap (props.js P.pencil). NOT in the export (hidden roots): battle_fx (FX group), battle_cast
  bugs, the k09 root (rainbow tip + Jade MotionFigure). 3 SpotLights = look_glob SPOT_IDS (f1f6 Jade / 706d Charlie / bc11 Max).
## 14:30 SPLIT (W): cameras (+ FALL/GUARD shake; flood punch is after the window), look/glob (+ per-shot r5 culls), sun/hemi/fill, the three
  SpotLights, books (book 5 still falls 112.32-112.56 + wobble; MISS paint), P.burst (book dust) + P.sparks (CONVERT sparks at the bug, the lamp
  knock-out sparks 113.76, the 草/稿 draft dust) + P.petals (flowers on 开 115.118-115.318, native bt_petals), the mesa-B paint ledger (lamp pool
  113.28, flowers 115.448, the WHEEL track capsule from 116.51, BRIDGE / BUTTON spheres), the giant PENCIL (k9Pencil from 118.40: falls
  118.40-118.74, lifted to 118.99) + the k09 rainbow tip on it (native bt_w.gd), the GUARD screen flash (see below), hit-stop time tw.
  FXB/FXP own: bugs, spot cones + pools, the FX group (caps, boomerang, axle, rings, loop rings, updraft, wave + bits, shield, checker).
  CAST owns: heroes incl. Jade's k09 MotionFigure from 117.65 (engine hides her voxel figure then).
## 14:30 SCHEMA (for FXB / FXP / CAST). Engine dump hook battle.js globalThis.__ST_BTL (now also SHOTS = the k09 shot list, BT = {BOSS, FORWARD,
  SIDE, LOOP, FIREFLY_LAND, CFRONT, JADE_PENCIL, PENCIL, RSTANCE, RCAM, R5_C_T2, R5_C_T4, CHARLIE_PRESS}; .last.bt = in-frame captures, marked
  "(bt dump hook)", no render effect). Dumper bakeoff/drop_oracle/tools/dump_bt.mjs <out> [FROM TO HZ] -> bakeoff/drop_oracle/world_bt/hero_tracks.json
  (default 112.40-119.05 @120 Hz). Engine units; matrices = matrixWorld column-major 16; all per-sample arrays aligned with t[]:
  { hz, from, t[], tw[] (hit-stop time: R5_HOLD 2 frames before each CONVERT frame hold (fc-2)/30), dark[] (.25),
    cam[] {pos (incl. shake), tgt, fov, focus, look (shot LOOK overrides incl. r5), ext},
    heroes{jade,charlie,max: [heroesAt(tw): x,y,z, anim, frame, t, facing, rotY, hat, pencil, visible]} (Jade visible false from 117.65 = k09 figure),
    fig[] {n: {g {v (in-frame), m}, hR, hL}},
    bugs[] {name: {s (bugsAt(tw) state: x,y,z, pose, rotY, facing, u (morph), glitch, silhouette, draft, draftP, overflow, wingTint, blink, glow,
      roll, bank, scale, ...), g {v (in-frame), m}, anchor}},
    spots[] [x3 Jade / Charlie / Max] {cone {v, m, op, col}, pool {v, m, op, col}, light {i, col, pos, tgt, angle, pen, dist, decay}} (in-frame op / i),
    books[] [x6 {v, m (in-frame: the drawn Ry*Rx)}], checker[] {v, op, p, sc} (in-frame),
    fx[] {checker, loopRing0-2, bang0-2, cap0-2, boomer, axle, ring0-3, updraft, wave, waveBits, shield: {v, op (in-frame), m, inst (16 x count,
      instanced pieces while visible)}},
    pencil[] {v, m} (P.pencil group, in-frame), k9[] {root, tip {v, m}, fig {v, m}} (k09 root / rainbow tip / Jade MotionFigure group),
    parts[] [P.burst.count, P.sparks.count, P.petals.count], flash[] [fxs.flash, fxs.flashColor],
    + PARTY, STAGEB, BUGB, BOOK_A, FALL, bookDims, shots (shot start times), BT {...} }.
  W statics in builders/act3/bt_bhv.gd (preload + call): hit_stop(t) -> tw; hero_pos(n, tw) (= W.heroes[n].position, Jade frozen at 117.6333
  from 117.65); bug_pos(b, tw) (bugsAt x/y/z, position part only); shot_at(t); pencil_at(t) -> {v, m}; flash_at(t) -> [a, "#hex"];
  spot formula = st_bhv.gd spot_at(t, i, hero_pos(ORDER[i], tw), dark, beat_at(t) * 4).
  GUARD FLASH (show.js global overlay, on top of the UI too): exactFrame 117.23 -> s303 only: out = mix(out, #bfe4ff (sRGB), 0.3). Proposed
  owner: OVL / the comp (it is a final-image overlay); bt_bhv puts it in S.cam["flash"] for reference.
## 14:16 STOPPED by coordinator (battle direction undecided). State:
  DONE: world_bt export + maps/bursts/prep + culls (bakeoff/drop_oracle/out/bt_chain.sh, log out/bt_chain.log); .gitignore += world_bt.
  WRITTEN, NOT RUN: bakeoff/drop_oracle/tools/dump_bt.mjs (needs the battle.js hook extension .last.bt + SHOTS/BT: NOT added, battle.js untouched).
  HALF-DONE: bakeoff/godot_native/builders/act3/bt_bhv.gd (cameras for all 8 shots, hit_stop, hero_pos, bug_pos, pencil_at, flash, spots,
  books, paint ledger + wheel capsule, bursts/sparks/petals). NOT registered in act3_bhv MODULES (inert); never parsed/tested; known gap:
  _run() uses S_last which is never assigned (pass S through); uses ST.spot_lamp which st_bhv does not define yet. bt_w.gd (pencil, rainbow tip,
  bt_petals), maps, render_bt.sh, parity, renders: not started.
  Shared files: none edited (st_bhv, act3_bhv/act3_world, native_main, render scripts, battle.js unchanged) -> nothing <= 112.4333 changed.

# DANCE (Jade 2026-12-03: dance battle replaces the menu battle; brief bakeoff/godot_native/out/db/DANCE_BRIEF.md). Menu-battle bt_bhv.gd PARKED (unregistered).
## 14:53 CAMERAS PUBLISHED (for OVL / CAST / FXB). builders/act3/db_bhv.gd static shot_at(t) (engine units, x right / y up / z toward the
  m1 master camera; MESA_B top y = 10; party PARTY jade 1468,10,496 / charlie 1494,10,490 / max 1520,10,500, they face -x turned .42 toward +z;
  bug row BUGB x 1284-1372 z ~494). Cuts on the bar lines, snapped: per frame in bakeoff/godot_native/out/db/cams.json (tools/db_cams.gd: s, t, shot,
  pos, quat, basis [right, up, back], fov vertical deg, near, far, target, focus; aspect 960/540; projection recipe in the tool header).
  A  s100-s147 110.4667-112.0333  st_bhv's approved T1 wide: pos (1550-8k, 70, 666-8k) -> tgt (1414, 32, 490), fov 46, k = smooth(110.41, 112.07)
  B  s148-s195 112.0667-113.6333  reverse from the party side onto the bug row (seats behind): pos (1536-10k, 54-2k, 548-4k) -> tgt (1330, 30, 494),
                                   fov 36 (Jade's shoulder at the right edge as foreground)
  C1 s196-s244 113.6667-115.2667  band front-on medium three-shot from their front-left: pos (1432-4k, 48, 600-8k) -> tgt (1494, 40, 496), fov 40
                                   (CAST: face roughly toward (1430, -, 600) for a frontal read)
  C2 s245-s292 115.3-116.8667     wider from the party's front-right, band near, bug row behind-left: pos (1504-10k, 50, 652-6k) -> tgt (1420, 32, 496), fov 46
  D  s293-s356 116.9-119.0        the wide on the whole line: pos (1404, 96-6k, 770-24k) -> tgt (1404, 30, 496), fov 44 (k to 119.02)
  Look: battle LOOK (dark .25 stage) + a dusk ramp u = smooth(110.45, 119.02): exposure .73 -> .64, sunGain 1.15 -> .6, sunWarm 1.5 -> 1.9, hemi 1.15
  -> .95, r5 skyGain 1 -> .6, r5 warm .45 -> .22. Spots: steady battle-line spots (k .8) on PARTY, + .35 beat pulse eased in over bar 69 (db_bhv.spot_at(t, i),
  FXB/FXP: drive the cones / pools from it, NOT st_bhv.spot_at after 110.45: that has the menu battle's firefly flicker + Charlie knock-out).
  Hidden: SYNTAX books, P.burst / P.sparks / P.petals, the giant pencil (db_w.gd stand-ins mapped onto world_bt 180 + 182-186), mesa-B lamp pool /
  flowers / wheel / bridge / button paint (only the three stop pools), k08b beam. No camera shake, no hit-stops, no GUARD flash.
  Shared edits (# (db)): st_bhv ST_T1 113.885 -> 110.4666 (nothing <= 110.4333 changes); act3_bhv MODULES += db_bhv after st_bhv; act3_world
  MODULES += db_w; native_main make_ctx extra "db_notrip" (--db_notrip 1 -> ctx["db_notrip"] = true for FXB / CAST modules).
  Maps: tools/db_maps.sh (world_bt oracle + native maps incl. books + db_hide; world_st reuses st maps). Render: render_db.sh (header).
## 15:36 stills dbw1 (cast_ms2; world_st idx 25,45 + world_bt idx 10,30,60,110,150,190; 0 script/shader errors; sheets out/db_w/sheet_st.jpg,
  sheet_bt.jpg): A ok (books gone), C2 / D ok (band + bug row on one floor, pools under the party), pencil / petals / sparks gone. B was blocked by
  Charlie (the camera stood behind the line) and C1 stacked the heroes (too close to the line axis); dusk too weak (still daytime).
  REVISED (cams.json regenerated): B pos (1460-8k, 56-2k, 600-6k) -> tgt (1328, 28, 494), fov 32 (party out of frame right);
  C1 pos (1492, 48, 640-10k) -> tgt (1494, 40, 496), fov 36 (square to the line, +z side: CAST please turn the dancers toward +z);
  dusk stronger: exposure .73 -> .6, sunGain 1.15 -> .35, sunWarm 1.5 -> 2.0, hemi 1.15 -> .85, r5 skyGain 1 -> .45, warm .45 -> .12, pair
  gold/violet (#f0cf9a / #7d6cb0, the r5 range's own) -> (#f0b060 / #3e3f8f), pairAmt .7 -> .85. Stills dbw2 queued (idx 20, 60, 110, 190).
## 15:40 stills dbw2 (out/db_w/sheet_dbw2.jpg, 0 errors): B now on the bug row (seats behind, party out right), C1 square to the line, C2 / D ok.
  Dusk read only ~5% darker -> pushed: exposure .73 -> .5, sunGain -> .25, hemi -> .75, r5 skyGain -> .35, warm -> .05, pair lo -> #2c3482, pairAmt -> .9.
  Full world render dbw3 (render_db.sh, cast_ms2) started.
## 15:59 coordinator: CAST done (cast_db1 band on bakeoff/act3_cast/db/spots.json). db_bhv now reads spots.json (m x 44.375 -> engine u):
  the three SpotLights aim at the spots, S.glob["db_hero_pos"] = {jade|charlie|max: [x, 10, z]} for FXB's pools (the mesa-B stop pools stay on
  PARTY: stage continuity). C1 re-aimed on CAST's dance heading (heading_c -32 deg): pos (1421+3k, 48, 610-6k) -> tgt (1495, 40, 490), fov 36
  (Jade / Charlie / Max at about -12 / -3 / +12 deg: no stacking). C2 / D unchanged (D matches heading_d -25). cams.json regenerated.
  dbw3 full render (old cams, cast_ms2) STOPPED by PID after its world_st part (s100-s159 in out/dbw3/db, 0 errors): the coordinator does the
  integration render. Shot A world dE vs master (tools/db_metrics.py, every 3rd frame) 6.44 (dusk ramp + no books / menu FX: expected).
