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

## bhv2 re-render + open-decisions page (agent started 2026-12-02 14:09)
- 14:09 launched `./render_clip.sh bhv2 --native all --bhv native > out/bhv2.log 2>&1` (bakeoff/godot_native, preset v8; render_clip takes the GPU lock itself). Page generator written: bakeoff/godot_native/tools/make_page_v4.py (decisions-style page, open card = --bhv native default, variants engine | gw3 v8 (nat3) | bhv2).
- 14:23 bhv2 rendered (render_clip.sh bhv2 --native all --bhv native, preset v8, grain fix in): Godot 958 s (14:07:25-14:23:24 incl. ffmpeg; bhv1 2028 s, nat3 991 s -> bhv1's slowness was GPU sharing, not the modules). 140 objects native, 0 oracle-driven. native_main.gd was edited by the plates agent at 14:24:39, after Godot exited: bhv2 is unaffected.

## RESULTS bhv2 (2026-12-02 14:30)
clip_metrics (150 frames 81.40-86.37, mp4 decodes; world = hero mask grown 24 px left out):
| comparison      | world dE | p95  | world SSIM | min   | full dE | full SSIM |
| nat3 vs engine  | 2.220    | 3.13 | 0.922      | 0.860 | 2.801   | 0.891     |
| bhv1 vs engine  | 2.561    | 4.42 | 0.915      | 0.838 | 3.116   | 0.884     |
| bhv2 vs engine  | 2.563    | 4.43 | 0.915      | 0.838 | 3.119   | 0.884     |
| bhv1 vs nat3    | 1.575    | 3.74 | 0.962      | 0.864 | 1.736   | 0.959     |
| bhv2 vs nat3    | 1.554    | 3.73 | 0.963      | 0.866 | 1.712   | 0.961     |
| bhv2 vs bhv1    | 1.192    | 1.43 | 0.970      | 0.950 | 1.357   | 0.967     |
Per-frame world dE bhv2 vs nat3: median 1.15, the same level as any two separate renders (nat3 vs nat2 median 1.08, a world-identical pair),
so the remaining "everywhere" difference is render-to-render grain/noise, not behaviour. Spikes only on beam frames: 85.57-85.70 (5.8-5.9),
85.2 (4.3), 84.2, 83.2, 82.3 -> beams leaving the Godot cast's guitar / hand (APPROVED behaviour). bhv2 vs bhv1: no spikes (max 1.57 at 81.67).
Stills (docs/pages/godot_world_port_local/media/crops_bhv2.jpg): 82.3 Max's beam leaves his guitar (nat3: starts in the air beside him);
84.35 and 86.0 identical apart from grain; 85.63 (largest) Max's beam from his guitar runs higher across the frame, Charlie's boomerang hat
in a different place near the top of the frame (follows the Godot cast).
PAGE rebuilt as an OPEN-DECISIONS page (design of ~/Documents/proof/media/decisions.html): tools/make_page_v4.py bhv2 nat3 gw3 nat3tj ->
media/native_bhv2.mp4 (gitignored; composite engine -> join 81.367 -> Godot, frame 2441 from nat3tj), crops_bhv2.jpg, metrics_bhv2.json,
index.html; abswitch version 'bhv2-2026-12-02'. One open card "Make native Godot behaviour (--bhv native) the default for 81.367-86.385?"
(engine | gw3 v8 (nat3) | bhv2, bhv2 selected; jump 82.3/84.35/86.0; speed 1/0.5/0.25x; radio answer + "v8 feet look right" tick = the
folded gw3-v8 question; Copy my answers). Decided section (folded): beams from Godot cast, HUD plates to be ported (in progress), Charlie
hair r3 approved, v8 feet default; links to all older gw1-gw3 files (kept).
FOCUS fix (coordinator, after bhv2 finished): project.godot [display] window/size/no_focus=true; render_clip.sh, stills.sh,
tools/pose_dump.sh launch Godot with --position 7680,2160 (bottom-right corner, mostly off-screen). Not yet exercised by a render here.

## HUD-shatter plates native (plates agent, 2026-12-02 14:08-14:30)
Brief: port the 81.40-81.90 HUD/bar shatter plates (until now the engine overlay world/ui/u%04d.png, composited by final.gdshader u_ui)
to Godot under --bhv native, so nothing in 81.367-86.385 comes from engine pixels.
- Source: engine/src/scenes/act3/turn_ui.js. HUD is retired (v4); only the build bar shatters. After the impact (snap(80.815) = 80.8) the bar
  is frozen (tb = min(t, snap(IMP) - 0.5/fps)), so the plate is ONE texture. 224 tiles of 10x9 (design 320x180, y up) over the HUD band
  (y 0..36, flies from (160,-6)) and the top band (153..180, from (160,184)); closed-form motion (hash delay, speed, lift, g 620, spin, shrink),
  opacity 1 - smooth(0.6,1.4,s), crack flash < 0.1 s, hidden at s >= 1.6.
- Canonical texture: the engine's own UI render target read back raw (bakeoff/godot_look/tools/dump_turn_plates.mjs, 1 engine run under the
  GPU lock) -> bakeoff/godot_native/data/turn_plates/plate_rt.rgba (960x540 sRGB bytes, GL row order = "100% . LOADING.." gold bar) +
  engine_shards.json (tile UVs, per-frame instance matrices / opacity / crack / visible 81.40-82.40). Nothing redrawn.
- playthru (generic, scan.py 0 findings): behaviour/shatter.gd PlaythruShatter (tile grid over bands + closed-form state(s), params default to the
  JS values), behaviour/shatter_layer.gd PlaythruShatterLayer (transparent SubViewport + one MultiMeshInstance2D, INSTANCE_CUSTOM = tile UV)
  + behaviour/shatter_plate.gdshader; README rows. vibesong: builders/act3/plates_ui.gd (constants, impact, data load).
- Wiring (look/native_main.gd, after bhv2 finished): under --bhv native the plate layer is built as a child of svfinal (renders first);
  _set_ui poses it at the output frame's t and feeds its texture to u_ui. --plates engine = old png path. Default (no --bhv) unchanged.
- Tools: tools/plates_still.gd (overlay stills p%04d.png / --state dump), tools/plates_diff.py (state | px).
- PARITY. State (31 frames 81.40-82.40): tile matrices max err 3.0e-5 design px (float32), opacity / crack / visible exact.
  Overlay pixels vs oracle ui/u%04d.png, frames 0-16: coverage px identical every frame; 15 of 16 frames bit-exact; k1 (81.433) 2 px differ
  (raster edge tie); mean dE over plate coverage 0.0007, SSIM bbox 0.999999. Frame 16+ empty in both.
  Full pipeline stills pl1 (stills.sh pl1 1,2,6,12 --native all --bhv native) vs clip bhv2 (engine plate pngs): plate-coverage dE
  0.012 / 0.002 / 0.096 / 0.207 at 81.433 / 81.467 / 81.6 / 81.8 (residual = still-vs-clip world noise, full-frame dE 0.12-0.21);
  vs the engine clip 6.1-7.1 on plate coverage, identical to bhv2-vs-engine (h264 4:2:0 on the sharp pixel art + world gap), so 0 added by the port.
  Side-by-side: scratchpad plates_side_by_side.jpg (not kept).
- Re-render: optional. Pixels equal to bhv2's engine plates, so bhv2 already shows what a re-render would; re-render only to have a clip
  that literally runs the native plate path (next routine render picks it up automatically under --bhv native).

## 2026-12-02 14:30 DEFAULT: native world + native behaviour (Jade: Yes)
- Jade on page bhv2-2026-12-02: "Yes: make --bhv native the default — ... hard for me to spot the difference. let's default to whatever godot does."
- render_clip.sh and stills.sh now pass `--native all --bhv native` by default (before "$@", so explicit args still override; old oracle path: `NATIVE= ./render_clip.sh <tag>`). native_main.gd defaults unchanged (other callers, e.g. turn_join, rely on them). Native HUD plates come with --bhv native.
- Page bumped to bhv2-2026-12-02b by hand: "No open decisions", card folded into Decided (make_page_v4.py not updated for this).
