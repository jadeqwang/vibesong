# native_battle — unit FXB log (the five bugs / features 112.4667-119.0, s160-s356). Parent: native_battle.md. Template: native_stage_fx.md.

## 14:10 start
- read COMMON_BRIEF, native_stage_fx.md (+ its tools), battle.js bugsAt / frame, battle_cast.js, creatures index/morph/feature_anims.
- Master render path: look 'k08b+cs' => floodK9On() TRUE (k9 path: K9_SHOTS, k9 firefly hop to the foreground 118.6-118.85, k9 pencil = W/FXP).
- PLAN: dump_fx_bt.mjs (extends dump_fx_st: + feature rigs, morph per-voxel constants + instance state in flights, drafts' line segs +
  reveal count, s state incl. u / draft / wingTint / paint / roll / bank / glow, hitStop tw) -> fx_bt/fx.json; tools/btfx_data.py ->
  data/btfx/; builders/act3/btfx_w.gd (group btfx: bug parts + glitch twins + silhouette, feature parts, morph voxel multimesh, draft
  lines + occluder) + bt_fx_bugs_bhv.gd (bugsAt 112.4667-119.0 incl. hitStop, FANIMS, morph, draft, wing tint); btfx_test.gd/btfx_diff.py.
- Ownership: FXB = everything under battle_cast (cast.C[n]: bug, feature, morph voxels, draft, rider). FXP = battle_fx group + P.* props.
## 14:15 dump tool
- NEW bakeoff/drop_oracle/tools/dump_fx_bt.mjs (static: bug + feature rigs, morph per-voxel constants replicated verbatim from buildMorph,
  draft lines per part + replicated stroke fronts, tyre radius; per sample: s, joints of bug / feature / draft, mesh classes, wing colour,
  emissives, morph instance positions (all) + every 7th full matrix/colour/glow, draft reveal counts / occluder). Test OK (113.25-113.4).
  Voxel counts N: ladybug 13938, beetle 14558, moth 9698, caterpillar 4682, firefly 4486. Full 120 Hz dump running -> fx_bt/fx.json
  (.gitignore'd).
## 14:15 OWNERSHIP NOTE (W / FXP / coordinator)
- FXB takes the stage SPOT CONES + POOLS through the battle (as stage FX did): native ids stfx_cone0-2 / stfx_pool0-2 are REUSED (stage_fx_bhv hides
  them from 112.4667; my bt_fx_bugs_bhv runs after it and drives them), mapped onto world_bt manifest 155-160 via out/native_map_world_bt_fx.json.
  Pool/cone positions follow the heroes: I call W's bt_bhv.gd hero_pos(n, tw) when present (fallback: stage formula). W keeps the SpotLights.
- FXB = everything under battle_cast (bugs, features, morph voxels, drafts incl. their graphite lines + paper fill, glows). FXP = battle_fx + petals.
## 14:15 STOPPED (coordinator: battle direction undecided, port on hold)
- Killed my full dump (PIDs 1077401/1077402/1077972/1077981); no fx_bt/fx.json written. Removed the 70 MB test dump.
- EXISTS: bakeoff/drop_oracle/tools/dump_fx_bt.mjs (tested on 113.25-113.4 @30: works), .gitignore += bakeoff/drop_oracle/fx_bt/.
- NOT STARTED: btfx_data.py, btfx_w.gd, bt_fx_bugs_bhv.gd (plan: extend stage_fx_bhv.gd by inheritance), parity, map, stills.
- Shared files: NONE edited (no MODULES / native_main / battle.js / stage FX changes): nothing <= 112.4333 changed.
- Design notes for a resume: morph voxels = kind "inst" (world shader u_inst colour) + an additive unlit overlay inst for glow voxels
  (firefly/lamp); draft lines = screen-space quads (dir in NORMAL, side/segment index + length in UV; reveal count via uAmt), occluder
  depth-only with rest-x clip (uFront); window t >= 112.4667 (stage module owns t < 112.4667 incl. s160).

# DANCE (first pass; brief bakeoff/godot_native/out/db/DANCE_BRIEF.md). Menu-battle work above stays PARKED (dump_fx_bt.mjs unregistered/inert).
## 14:56 built
- NEW builders/act3/db_bugs_bhv.gd (extends stage_fx_bhv.gd: reuses its creature port + the stfx_* objects; no new world objects). Owns
  t in [110.45, 119.02): hides + re-poses all stfx ids (stage_fx_bhv untouched; it writes nothing new; t < 110.45 = no writes from me).
  A idle row + off-beat jitter hops (glitch .3); B each bug its 'bug' loop half a beat off + one SOLO accent (hop/pop/glitch .85):
  firefly 112.268 OFF BEAT, beetle 112.673 LOOP, moth 113.13 MISS, ladybug 113.482 GLITCH, caterpillar 113.6 LAG; C 'dance' with the
  beat offset pulled to 0 per bug (LOCK curves staggered 113.683-116.3), glitch .4 -> .03; D on the beat, solid, the row hops +30 x
  toward the party on 116.915-117.2 and turns toward the camera; caterpillar TRIP 117.72 (upright stance blended to crawl, accelerating
  fall .13 s, bounce, glitch .7 burst, eyes half shut), lies to 118.5, up by 118.85. --db_notrip 1 (cmdline or ctx db_notrip) = no trip.
  Checker floor flickers A-B, fades over C. Spot cones/pools = W's db_bhv.spot_at formula (st_bhv.spot_at(110.5..) x beat pulse).
  Anchors: S.glob db_bug_anchors {bug: [x, y, z]} + db_bug_solo {t, rating}.
- act3_bhv MODULES += "db_bugs_bhv" after stage_fx_bhv (# (db)). out/native_map_world_bt_fx.json (stfx_cone/pool -> world_bt 155-160;
  render_db.sh appends it automatically).
- tools/db_bugs_test.gd -> out/db/bug_anchors.json + bug_anchors_notrip.json (per s100-s356: anchor a, feet p, pose, glitch, trip). OK, 0 errors.
- Stills queued: out/db_fxb/stills.sh (cast_ms2 placeholder cast).
## 14:56 handback: stills (out/db_fxb/stills.sh) still queued on the GPU lock when I handed back; check out/db_fxb/stills.log.
## 14:59 rigged-bug fallback flag + shared timing table (coordinator request; art_direction_half2_world 3 + 4.3)
- db_bugs_bhv: --db_rig_bugs 1 (cmdline) or ctx db_rig_bugs (true/"1") hides the voxel bugs + their glitch twins; anchors, trip,
  solos, ratings, cones/pools, checker still run. S.glob db_bug_timing = timing_table(); tools/db_bugs_test.gd also writes
  out/db/bug_timing.json (bars, phases, solo times/dur, ratings, off-beat offsets, lock curves, D hop/dx, trip times, notrip flag).
  The checker-cell glitch stays only on the voxel fallback; rigged dancers: grey/graphite = unsynced (not ported).
- Stills (out/db_fxb/stills.sh) still waiting on the GPU lock at handback.
## 15:14 stills world_st s110/s140 OK (bugs row + partial glitch + checker + pools; out/db_fxb/fxb1_world_st/show). 0 errors from db_bugs_bhv; the 20161 SCRIPT ERRORs in the log are FXP's db_fx_bhv.gd:111 (phase(): index -2) + :94 (PackedFloat64Array ctor). world_bt stills still rendering.
