# native_battle — unit FXP log

Scope: every non-bug effect prop 112.4667-119.0 (s160-s356): caps/hats/shield, boomerang, updraft, glitch rings, checker, axle, flowers, error spots, glitch wave, drafts, run ring, eh rings, sparks not W's.

## 14:09 start
- read COMMON_BRIEF, native_stage_fx.md, native_verse2_fx.md.

## 14:11 PLAN (FXP)
- Engine (battle.js fxAt + frame() particles, k9 path TRUE under look k08b+cs): in s160-s356 the battle_fx group gives: checker floor
  (to the ladybug conv fade 118.659-118.959), F.rings[0-2] eh rings (tails of 112.33 + 112.56 / 112.78), caps[0] arc hand -> firefly
  112.95-113.28, updraft (60 inst, 114.5-115.6), loopRings x3 (T4 115.3-116.76), axle (115.55-116.56), boomer (116.11-116.78), wave
  (116.93-117.23) + waveBits (80 inst from 117.23), shield (117.18-117.68), run ring F.rings[3] (118.175-118.575), caps[1-2] hats on
  the drafts (118.26-118.83). P.petals (flowers on 开 115.118+, 3 emitters x 34) = FXP. k9.tip (rainbowTip on the giant pencil) = FXP
  if W does not export it. NOT FXP: P.pencil (world prop: W), P.sparks / P.burst (W), drafts / error spots / overflow (cast.C: FXB).
- Names (no clash with FXB's dump_fx_bt.mjs / btfx_*): bakeoff/drop_oracle/tools/dump_fxp_bt.mjs -> drop_oracle/fxp_bt/fx.json;
  tools/btfxp_data.py -> data/btfxp/; builders/act3/btfxp_w.gd (group btfxp, ids btfxp_*) + bt_fxp_bhv.gd; tools/btfxp_test.gd +
  btfxp_diff.py; btfxp_map.py -> out/native_map_world_bt_fxp.json.
- Hand-held: caps thrown from Charlie's live hand_r anchor (cast), free caps = his glTF cap (v2_fx_bhv _cast_cap) at engine size.

## 14:16 STOPPED (coordinator: battle port on hold, dance-battle direction undecided)
- DONE: engine dump bakeoff/drop_oracle/tools/dump_fxp_bt.mjs -> drop_oracle/fxp_bt/fx.json (400 samples 112.4-119.05 @60 Hz; gitignored;
  fxp_bt/test.json = 4-sample test). Windows confirmed: checker to 118.917, eh rings to 113.233, cap0 112.95-113.267, updraft 114.517-114.967,
  loopRings 115.38-116.75, axle 115.55-116.55, boomer 116.117-116.767, wave 116.933-117.217, waveBits 117.233-117.817, shield 117.183-117.667,
  run ring 118.183-118.567, caps1/2 118.267-118.817, petals 115.133-117.083, k9 tip from 118.4. k9 pencil push dir (0.535, -0.845) (RINGM path).
- tools/btfxp_data.py -> data/btfxp/{static.json (capGeo, tip geo, push, cap_w 15.72), anchors.json (engine hero roots/hands + bug anchors)}.
- WRITTEN, NOT RUN / NOT REGISTERED: builders/act3/btfxp_w.gd (+ btfxp_checker.gdshader), builders/act3/bt_fxp_bhv.gd (full port of fxAt
  for the window + petals + tip; hit-stop tw; caps from Charlie's live hand_r anchor, glTF cap copies, Euler XYZ). Not in act3_world /
  act3_bhv MODULES, so no effect on any render (<= 112.4333 unchanged). Shared edit: one appended .gitignore block (fxp_bt/).
- TODO if resumed: register modules (# (bt)), parse-check in Godot headless, btfxp_test.gd + btfxp_diff.py parity vs fx.json, map
  (battle_fx is native-only; P.petals may need mapping onto world_bt's export object), stills on world_bt, cap size (k_eng vs 1.3x).

# DANCE (Jade 12-03: dance battle scored as SYNC; brief bakeoff/godot_native/out/db/DANCE_BRIEF.md). Menu-battle files above PARKED (unregistered).
## 14:55 FIREFLY CROWD written
- builders/act3/dbfx_w.gd (group dbfx: dbfx_crowd_halo / dbfx_crowd_core, instanced camera-facing glow quads, additive gold, texture
  dbfx_glow = data/dropfx/glow.png) + builders/act3/db_fx_bhv.gd: 420 fireflies on the 7 seat steps (arc .74-1.26 pi, clear of the
  bug row), Kuramoto oscillators with 6-nearest-neighbour coupling + beat pull, integrated once in setup (dt 1/240 from 110.0, fixed
  seeds; pure in t). A-B random (uncoupled, wide spread); C neighbour coupling -> patches lock and spread, mild beat pull from 115.3;
  D strong beat pull -> whole crowd flashes on the beat, bar-downbeat accent; trip 117.72 = random kick + pull drop, re-locks by 118.25;
  ctx db_notrip (flag --db_notrip 1) = no kick. sync(t) = order parameter (for OVL's meter / tests). Billboards use S.cam q (W's db cams).
- tools/dbfx_test.gd (headless: sync(t) table, out/db_fxp/sync_notrip{0,1}.json) running.
## 15:31 fixes + registration (# (db))
- Coordinator relay: ~20k SCRIPT ERRORs in other renders (l.94 PackedFloat32Array(PackedFloat64Array) -> empty table -> phase() index -2).
  FIXED: phases stored as PackedFloat64Array copies, phase() guards an empty table, crowd + integration LAZY (_ensure on the first frame
  inside [110.45, 119.0333)): outside the window the module only hides its two ids (no work, no errors).
- Registered: act3_world MODULES += dbfx_w (after db_w), act3_bhv MODULES += db_fx_bhv (after db_bugs_bhv, before k8ground_bhv).
- tools/dbfx_test.gd (headless, 0 errors): setup lazy (8 ms), integration on first in-window frame. Order parameter sync(t):
  A-B 0.01-0.10 (random) | C 114.75 .10 -> 115.5 .32 (patches lock locally; global r stays low by design) -> .15-.30 | D 117.25 .67,
  117.5 .97 | trip 117.75 .59 -> 118.0 .97 | 118.25-119.0 1.00. No-trip variant: 1.00 from 117.75. Tables out/db_fxp/sync_notrip{0,1}.json (per s).
- Queued: drop still out/dbfx_drop (world_a2 idx 20: 0-error proof), crowd stills out/db_fxp/stills.sh (dbfx1_st s110, dbfx1_bt s180..s354).
- 15:36 drop still out/dbfx_drop (world_a2 idx 20, all modules incl. db_fx_bhv): 0 SCRIPT/SHADER errors.
## 15:55 stills dbfx1 (W's db cameras; 0 SCRIPT/SHADER errors; sheet bakeoff/godot_native/out/db_fxp/sheet1.jpg: st s110 | bt s180, s220, s270,
  s306, s330, s354): crowd reads in the D wide (left seats glow on the beats); barely in frame in A/B (a few gold points, top right of B); not
  in frame in C1/C2 (cameras face away from the seats). In D the 9 u halos merged into one haze cloud -> halo 5.5 u, core 1.8 u, halo gain .75.
  Re-check dbfx2_bt (s306 on-beat, s310 off-beat, s400? no: idx 240 out of range -> ignored) queued.
## 16:01 re-check dbfx2_bt (s306 on the beat 117.317 / s310 between beats; crop sheet bakeoff/godot_native/out/db_fxp/sheet2.jpg):
  with the smaller halos the crowd reads as separate gold points over the seat steps, all lit on the beat, almost dark between beats.
  The 1 SCRIPT ERROR in that log is native_main _build_plan from my bad frame index 240 (world_bt has 0-196), not a module error.
  Raised the idle glow .07 -> .14 (unrendered) so the crowd still shows between flashes in daylight.
## DONE (FXP DANCE first pass). Modules: dbfx_w (act3_world, after db_w) + db_fx_bhv (act3_bhv, after db_bugs_bhv, before k8ground_bhv),
  registered # (db). No new flags: --db_notrip 1 (ctx db_notrip) already wired by W; ctx db_crowd_n optional. render_db.sh picks it up as is.
  Open: crowd is out of frame in C1/C2 (patches in C are only seen if a camera sees the seats: W could tilt C2 / add the seats behind);
  barely in A/B; flowers under landed steps NOT done (needs CAST's foot-contact times); sync(t) exposed for OVL's meter if wanted
  (out/db_fxp/sync_notrip{0,1}.json per frame: the crowd's real order parameter, vs OVL's scripted 12 -> 99 %).
