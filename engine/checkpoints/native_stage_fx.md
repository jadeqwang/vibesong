# native_stage — unit FX log

Scope: stage bugs, spot cones/pools, glows, free props s75-s159 (109.633-112.433) + v2 tail s1-s2.

## 08:43 start
- read COMMON_BRIEF, native_verse2_fx.md, coordinator log.

## 08:49 PLAN (FX)
- Engine (battle.js r5 + RAP_V48 'face') in s75-s159: bugs HIDDEN in the band shot (t >= snap(107.615) .. 110.45); T1 (110.45-111.662):
  the row (BUGB, upright stance, CAST_S 0.9) 'idle' to ENTER 111.705 then 'dance'; firefly 'bug' + hop BUGB -> FIREFLY_LAND 111.87-112.22
  (RAP_FACE shot); r5 glitch duty (checker body material per mesh, per-frame hash) 0.3 / 0.5 while 'bug'. FX.checker floor (1358, top, 496)
  flickers from 109.14 (visible at the band shot's bottom-right edge in the master too). Spots: band shot = BAND_COL cones (additive)
  + pools, dark .25; from 110.45 the r5 non-band lamps (spotLamp), cone .05 x .8 x .55; Jade's spot flickers from T2 112.07.
  No sparks / caps / rings / petals in the window (STOPS sparks end 109.44, cap from 112.95). Books + book dust (burst) = W.
- Pipeline: NEW bakeoff/drop_oracle/tools/dump_fx_st.mjs (grab inside the post.render stub: battle render() resets fx/cast in its
  finally) -> fx_st/fx.json; tools/stfx_data.py -> data/stfx/; builders/act3/stfx_w.gd (group stfx: bug parts x5 + glitch twins,
  checker floor, cone/pool x3) + stage_fx_bhv.gd (native port of creatures ANIMS idle/dance/bug + upright stance + glitch hash);
  tools/stfx_test.gd + stfx_diff.py parity; stfx_map.py -> out/native_map_world_st_fx.json; stills on W's world_st.
- Split with W as proposed: W = cameras, lights (incl. the SpotLights themselves), look, books, bursts; FX = bugs, cones, pools,
  checker floor, glows, free props.

## 08:51 NOTE for W (split): FX owns the spot CONES + POOLS (native ids stfx_cone0-2 / stfx_pool0-2, mapped onto world_st
  objs 138-143 cs:stage_cone_i / cs:stage_pool_i via out/native_map_world_st_fx.json) + the FX.checker glitch floor (stfx_checker) +
  the five bugs (stfx_<bug>_<part>, + glitch twins _g). W owns the SpotLights (P.spots[i].light: colour / intensity / pos / target /
  angle), books, bursts, cameras, look. If W's st_bhv already writes the cone/pool export objects, please drop that (or tell me).
  world_st has NO battle_cast / battle_fx objects (hidden roots at export): the bugs + checker are native-only additions.
- Dump queued on the GPU lock (16 waiters): tools/dump_fx_st.mjs test run (109.6-109.7 @30) then the full 120 Hz run.

## 09:04 built (parity pending)
- Dump done: bakeoff/drop_oracle/fx_st/fx.json (343 samples 109.6-112.45 @120 Hz; tools/dump_fx_st.mjs). Confirms: bugs hidden in the band
  shot; T1 'idle' glitch .3, 'dance' from 111.705 (glitch .26 after each bug's heart), firefly 'bug' .5/.47; no sparks / petals / caps /
  rings in the window (P.burst = W's book dust). Engine spot cones .022 / pools .4 after the T1 cut; Jade's .0033 / .06 on the T2 flicker.
- tools/stfx_data.py -> data/stfx/rigs.json (5 rigs, s .9, seeds 1-5, chains identity) + static.json.
- builders/act3/stfx_w.gd (group stfx: 83 bug part meshes + 83 glitch twins, checker, cone0-2, pool0-2) + stfx_glitch.gdshader +
  stfx_checker.gdshader; builders/act3/stage_fx_bhv.gd (bugsAt r5, creatures ANIMS idle/dance/bug x5 + upright stance, glitch hash,
  checker, spots). Registered (# (st)) in act3_world.gd / act3_bhv.gd. v2_fx_bhv: V2_END 107.22 (# (st)): nothing after s2.
- tools/stfx_test.gd + stfx_diff.py (parity), tools/stfx_map.py -> out/native_map_world_st_fx.json (cones/pools -> 138-143).
- OPEN: engine dump shows F.checker hidden from ~110.41 (fx children empty) although the master T1 shows a checker floor under the row:
  probing per post.render call (out/stfx_probe.mjs).

## 09:21 checker resolved + NOTE for W
- The engine runs setupBattle TWICE (stage.js [107.15, 110.41) and rap.js [110.41, ...)): two 'battle_fx' groups (cast + P.spots shared).
  getObjectByName finds the stage one, hidden from 110.41 -> the dump showed no checker in T1. dump_fx_st.mjs now takes the visible
  group; re-dumping. (W: any battle-local state you read via getObjectByName / closures has the same trap.)
- GDScript type-inference fixes in stage_fx_bhv.gd; parity run pending on the lock.

## 09:49 STATE PARITY (tools/stfx_test.gd + stfx_diff.py vs fx_st/fx.json re-dump, 340 samples 109.625-112.45 @120 Hz): v_bad 0 everywhere.
  Max err: bug part matrices ladybug/beetle/moth/caterpillar/firefly <= 5.0e-5 u (dump rounding, 8 digits); glitch material class per mesh
  exact (19.8k mesh-states); firefly tail emissive 5e-6, ladybug spots exact; checker 2e-16 (opacity exact); cones <= 1.2e-7 u, pools <= 5e-5
  (Charlie's step-up), colours / opacities <= 5e-9; Max's eh rings (added: stfx_ring0-2, from 112.33) 4e-15. Only P.burst (W's) outside.
- Stills queued: out/st_fx/stills.sh (stfx1 FX / stfx0 --fx_src off, world_st i 3,15,24,30,45,55,62,72,80,84).

## 10:10 STILLS stfx1 (FX) / stfx0 (--fx_src off) on world_st (0 script/shader errors; sheet bakeoff/godot_native/out/st_fx/fx_dE_sheet.jpg,
  master | Godot | FX region; tools/stfx_metrics.py --hero_excl). FX-region dE2000 with FX vs without (full-frame dE with / without):
  BAND k3 11.9 (14.6) [9.61/10.28] | k15 12.0 (14.6) [10.28/10.95] | k24 11.5 (13.0) [9.64/9.81]
  T1   k30 4.5 (11.0) [4.90/5.65] | k45 4.5 (7.8) [6.33/7.47] | k55 5.0 (21.6) [7.51/9.10]
  FACE k62 11.6 (23.8) [7.70/8.19] | k72 16.2 (15.7) [6.56/6.65] | k80 16.2 (48.7) [7.37/9.90] | k84 15.1 (43.1) [7.33/9.61]
  Full-frame dE improves in 10/10. Band: rose + teal shafts, gold tint, pools (Godot pools read stronger at the feet than the master's:
  same object / opacity .68 - grading or floor occlusion; open). FACE k72: the checker strip at the bottom-left edge missing in Godot (grazing
  view: depth) -> slope-scaled DEPTH offset (polygonOffset -4 analogue) in stfx_checker.gdshader; re-check stfx2 (k45, k72) queued.

## 10:17 re-check stfx2 (k45, k72; 0 errors; out/st_fx/fx2.jpg): with the slope-scaled checker depth the RAP_FACE bottom-left checker
  strip now shows like the master (k72 FX dE 16.2 -> 13.9, full 6.59). k45 FX dE 6.1 (4.5 in stfx1): the master's checker also covers the
  front-left floor patch where Godot's floor (W's world) hides it (the plane is at top + .25; looks like a raised floor / seat-step difference).
## DONE (unit FX). Enable: default args (stfx_w + stage_fx_bhv registered # (st); render_st.sh / render_act3.sh pick up
  out/native_map_world_st_fx.json). Scratch: out/stfx0, out/stfx1, out/stfx2 (stills), bakeoff/drop_oracle/out/stfx_probe.mjs + stfx_dump*.log.
