# godot_native_behaviour: native Godot scene BEHAVIOUR for act 3, 81.367-86.385 (option B). Agent started 2026-12-02 10:51.
Brief: after gw2 (all 256 world objects native, static), make what is still replayed from oracle data (tracks/maps/bursts/ui/camera)
run natively, behind a flag (gw2 path stays default). QA: bakeoff/qa + world dE vs oracle. Page: docs/pages/godot_world_port_local/.
Rules: $0, no commits, GPU via flock, don't touch charlie.glb, don't push playthru.

## Log
- 10:51 started; read handoffs r4-r6, godot_world_port.md, plan_godot_toolkit.md.

## PLAN (10:55)
What is NOT native yet in the gw2 path (look/native_main.gd): every object's per-frame state and the frame globals are REPLAYED
from the oracle export (bakeoff/godot_look/world): tracks.json objs (73 dynamic objects: m = matrices, v = visibility, mat = uniforms),
maps.json (switch face swaps), bursts.json (2 particle InstancedMeshes at every sub-frame), tracks.json glob + lights (look /
colour script / paint globals / post params / sun), frames.json (camera per sub-frame), ui/u%04d.png (HUD shatter plates, frames 0-15).
Dynamic objects by owner (oracle index): 2164-2223 causeway segments / switches / pings (turn.js roadState), 2224-2236 chute canopy
+ sprite figures + strings (turn.js chuteAt), 2243-2246 2D gizmo cubes tumbling away, 27 void wall (uT shatter, visible ut < 2.4),
99/100 sparks + burst particles (props.js Burst), 33-35 boomerang hat actor frames, 36-39 beams (Max chord, Jade flick),
9-13 avenue cypresses (paint ledger: Jade's flicks colour them tip-down), 0/1 sky/sea uniforms (sky = Godot's own; sea uTime).
How: generic part in the playthru addon (new godot/addons/playthru/behaviour/: PlaythruCue = song-time helpers (smooth, frame snap,
Catmull-Rom path_at, variable-tempo Beats), PlaythruSceneState = renderer-neutral per-frame state {objs{v,m,mat,map,inst}, glob, cam},
PlaythruBehaviour = pure-function-of-t module base). Vibesong part: builders/act3/act3_bhv.gd registry + modules
turn_bhv.gd (me: roadState, chute, cubes2D, void wall), fx_bhv.gd (sub-agent: bursts, beams, boomerang, cypress paint; hero
positions from the Godot cast at render time), look_bhv.gd (sub-agent: look/colour-script globals, lights, camera rig + walk cam).
native_main.gd --bhv native (default OFF = gw2): native state wins, anything a module doesn't write falls back to the oracle tracks.
Parity metric: (1) STATE parity headless, no GPU: tools/bhv_dump.gd -> tools/bhv_diff.py vs tracks/maps (per object: vis frames
wrong, max matrix err in u, max uniform err, texture-swap frames wrong) + glob/cam diff; (2) PIXEL parity: full clip with --native all
--bhv native vs gw2 nat2 (world dE PNG-level, as gw2) and vs engine v7 (clip_metrics.py). bakeoff/qa checks on the hero dumps
(unchanged heroes -> expect identical verdicts). Render cost: per-object visibility ranges if cheap (later).
- 10:56 framework written: addon behaviour/{cue,scene_state,behaviour}.gd; act3_bhv.gd registry; tools/bhv_dump.gd + bhv_diff.py (smoke OK: 73 dynamic oracle objects, 0 covered). Spawned sub-agents look_bhv (camera+globals) and fx_bhv (bursts, beams, boomerang, cypress paint, hero provider). Me: turn_bhv.gd + native_main --bhv wiring.

## look_bhv (sub-agent)
- 2026-12-02 (start) read PLAN, act3_bhv.gd, playthru behaviour API, native_main _set_world/_set_camera. Engine walk=mix&phys=r15: the
  cam44 anchor = MO.tr[n].state(t) of the walkMix mocap VIEWS (core/motion/walkMix.js mocapTrack + root15), not the closed-form
  walkPaths44 alone: base MotionTrack (land 240 Hz samples + follow(walkPaths44)) blended into root15 (take traj from
  assets/mocap/mocapMix/mix_rig.json, beat warp + physWarp15 for Jade, stride S / heading th2 solve to PH15.end). Plan: port that root
  x/z natively (data = the mocap clip json, read at setup). Glob/lights derivation delegated to a helper agent -> builders/act3/look_glob.gd.
- 11:00 turn_bhv.gd DONE (125 objects: causeway chunks, lips, switches + face swaps, pings, chute canopy/figures/strings, gizmo cubes, void wall uT, + parked bricks / 一 stroke / chant / trampoline that the build leaves at the origin). bhv_diff t1: 0 visibility frames wrong, 0 texture swaps wrong, max matrix err 5e-5 u (= export rounding), uT 3e-7. (fix: props_hi canopy fps 4 not default 8.)

## look_glob (sub-sub-agent)
- 11:00 started: read turn.js frame/rig, turn.js turnParams, common.js LOOK/CRISP, build.js applyLook, k08b pre/post (k8 off < 86.385), look.js begin (off), post.js (_chain sets bloom.strength + atmos.uDistOffset only in mblur SUB passes -> those two keys = values at the LAST sub-frame t+7/8*0.33/30; nearFar from the projection matrix under r5), colorscript csAt. Writing builders/act3/look_glob.gd + tools/look_glob_test.gd.
- 11:20 look_glob DONE: builders/act3/look_glob.gd glob(t, cam, focus, ctx) + tools/look_glob_test.gd + tools/look_glob_diff.py. Max err vs oracle over 150 frames (target passed): every glob key <= 5e-7 (= the dump's r6 rounding), lights c/i/tg exact, light m 5e-5 (= the dump's 1e-4 matrix rounding). bloom.s / atmos.uDistOffset = values at the last mblur sub-frame t+7/8*0.33/30 (exact). Target derived when not passed: exact < 82.31 (rig T2->T3), <= 4e-4 after (pos + fwd*near/0.02 from the r6 quaternion). Only r5{n,a,h} (column-cull world data, constant here) is loaded from the oracle tracks.json (or ctx.r5).

## fx_bhv (sub-agent)
- 11:03 started fx_bhv (bursts/sparks, boomerang hat, beams, avenue paint). Findings: the oracle export ran the engine with
  &walk=mix&phys=r15 (MO.mix, HATLIFT [210,190] active, hand = charlie root + (2, 40, 14)). The qa engine pose dump
  (bakeoff/qa/dumps/raw_r15_v2.json.gz, same query) reproduces the oracle beam origins EXACTLY: Max beam from = guitar frame *
  (pick*u, (face+over)*u) (d = 0.000 u on all 18 frames), Jade flick from = J.handR world (r10 has no pencilR item; d = 0.00 on 26 frames).
  Charlie's state root (boomerang hand) = legs + R_legs*(0.66, 0, -0.14) after 82.7 (+-0.02 u); 81.93-82.1 (landing) root = (205,-7) exactly.
  Boomer frame pick floor(24 t + 1e-6) % 3 matches all 75 visible frames. -> tools/heroes_engine_table.py -> data/heroes_engine_82_86.json
  (120 Hz engine hips/hand/head/strum + timemap beats_used footfalls) = headless hero source.
- 11:03 native_main.gd wired: --bhv native (modules run after the heroes pose, per sub-frame; S.cam replaces frames.json camera, S.glob/lights replace tracks glob, S objs v/m/mat/map per object with per-channel oracle fallback, S inst replaces bursts.json; [bhv] log counts native vs oracle-driven objects). Default path untouched (gw2). Headless run can't test (strap_v2 needs skins): stills bhv1s queued behind the v8 agent's nat3 clip on the GPU lock.
- 2026-12-02 (look_bhv done) builders/act3/look_bhv.gd (camera rig/cam44 + glob via look_glob.gd + sea uTime) and
  builders/act3/walk_root.gd (native hero root x/z = engine MO.tr[n].state(t) under walk=mix&phys=r15: base land+follow(walkPaths44)
  240 Hz samples, walkMix beat warp + physWarp15 + root15 S/th2 solve + Jade's flights; data = engine/assets/mocap/mocapMix/mix_rig.json;
  constants read off the engine with tools/eng_anchor.mjs (figure units, designPerMetre)). Roots vs engine (tools/walk_root_test.gd):
  max 6e-14 u. Camera vs frames.json sub-frames 81.40-86.38 (1207): pos 5e-7 u, dir 1e-4 deg, fov 5e-14 (= the export's 6-decimal
  rounding); the 151st call (t 86.4) is act3.drop, not ported. Glob/lights end to end with the native camera + focus: every key <= 5e-7
  (light matrices 5e-5 = 1e-4 export rounding). Tool: tools/bhv_glob_diff.py <tag> (needs <tag>.json and <tag>_sub.json).
  playthru: + behaviour/three_cam.gd (PlaythruThreeCam: three.js lookAt/quaternion/rotateZ/aim on doubles); scene_state.gd to_dict
  now deep-copies glob/cam (clear() emptied earlier frames' dicts in place: every dumped frame but the last lost glob/cam).
- 11:05 look_bhv sub-agent DONE: camera native (rig whip + cam44 on a ported walkMix root chain, walk_root.gd; vs frames.json 1207 sub-frames: 5e-7 u, 1e-4 deg = export rounding), glob+lights native (look_glob.gd; all keys <= 5e-7, light m 5e-5); r5 cull data still read from tracks glob[0] (world data, constant). native_main passes ctx mblur=1 (true per-sub-frame look values instead of the oracle's frame snapshot).
- 11:40 fx_bhv DONE (builders/act3/fx_bhv.gd + heroes_src.gd; playthru behaviour/burst.gd PlaythruBurst + beam.gd PlaythruBeam;
  scene_state.to_dict now also dumps inst m/c (rounded 1e-3) + e/tags; tools/bhv_burst_diff.py, tools/heroes_engine_table.py).
  Root x/z + heading from walk_root.gd (look_bhv's port; heroes_src instantiates its own if ctx.walk_root is absent; heading =
  traj[2] + th2 blended from the landing heading over FADE). Footfalls = timemap contact STARTS (not beats_used: Jade re-plants at 84.793).
  State parity (bhv_diff fx1, 150 frames): avenue_0..4 uLY <= 5e-7; boomer_f0..2 v_bad 0, m_err 5e-5; beam/beam2 core+glow v_bad 0,
  m_err 1e-4, color 5e-7, opacity 0. Burst parity (bhv_burst_diff fx1, 1200 sub-frames): sparks EXACT (counts 0 mismatches, pos err 0:
  hat trail, tree + switch sparks); burst counts 0 mismatches, landing + segment dust exact, puffs max 0.014 u (charlie) / 0.008 (jade) /
  0.12 u (Max's first puff 82.294, base-track heading during the 0.3 s fade approximated by the landing heading).
  Headless hero source (beam origins) = engine qa dump: exact. Runtime Godot-cast gap (godot/out/v8 pose vs engine): Max strum
  mean 17 u / max 24 u, Jade right hand mean 14 / max 25 u at the beam frames.
- 11:07 fx_bhv sub-agent DONE (bursts/sparks closed form incl. footfall puffs, boomerang, beams, cypress paint uLY; addon burst.gd + beam.gd). All modules: bhv_diff all1: 72/73 dynamic oracle objects covered (only the sky sphere 0 = Godot sky), 0 vis frames wrong, 0 texture swaps wrong, max matrix err 1e-4 u, max uniform err 5e-7. Queued full clip bhv1 (--native all --bhv native, preset v8).
- 11:44 clip bhv1 rendered (--native all --bhv native, v8; 140 objects native, 0 oracle-driven; 2028 s vs nat3 991 s: modules cost only ~2.5 s/clip (bhv_dump --sub), cause TBD). clip_metrics bhv1 vs engine: world dE 2.561 (p95 4.42) vs nat3 2.220 (3.13); bhv1 vs nat3 PNG: ~1.3 mean abs diff everywhere (suspect: final-pass uTime = last sub-frame t instead of the frame t -> grain/dither seed; FIXED in native_main) + spikes on beam frames 54/84/114/126 (beams now aim from the Godot cast's guitar / hand, 0.3-0.55 m from the engine cast's). Parity stills nat3s / bhv1e (hero_src engine, bhv_mblur 8) queued.
