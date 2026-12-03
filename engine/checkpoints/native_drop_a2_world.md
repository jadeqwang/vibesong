# native_drop_a2_world (unit W): act-3 drop A2-A5 world/behaviour. Started 2026-12-02 18:09.
## 18:09 start: reading plan + A1 log + drop_r5.js + drop_bhv.gd
## 18:12 export world_a2 running (FROM=88.0667 TO=94.2, 185 frames; run_chain.sh TMIN now derived from FROM). drop_r5.js: + one dump-hook line globalThis.__DROP_R5 (no render effect). New tools/dump_heroes.mjs -> world_a2/hero_tracks.json (120 Hz 86.385-94.3: heroes x,y,z,h,air + segs; recvC/crysC/tip/lens/jack/firefly{v,p,glow}/held/fall/beamOff/lensK/recvY; cameraA5 pos/tgt/fov/focus; Max voxel guitar strum pt; tGate tLip tR tJolt plugT0).
## 18:18 EXPORT READY (FX unit): bakeoff/drop_oracle/world_a2 = FROM 88.0667 TO 94.2 (185 frames 2642-2826, frame idx i -> t = 88.0667 + i/30;
  2655 objs, mats 97; tracks/maps/bursts/frames). NOTE the engine draws NO 3D pass from 93.0 (dance.s1 video insert): frames idx >= 148
  (t >= 93.0) have empty calls/glob; bursts there repeat the last state. Chain fixes: dump_maps / dump_bursts / dump_culls skip frames
  without a 3D pass; run_chain TMIN from FROM.
  HERO TRACKS: bakeoff/drop_oracle/world_a2/hero_tracks.json (tools/dump_heroes.mjs, 120 Hz, 86.385-94.3, 950 samples):
  {hz, from, t[], heroes{jade,charlie,max: [[x,y,z,h,air]]}, room[{recvC, crysC, tip, lens, jack, ff{v,p,yaw,glow}, held, fall, off(beamOff),
  lensK, recvY}], cam[{pos,tgt,fov,focus}] (cameraA5 at t), gtr[] (Max voxel guitar strum pt), tGate 93.912, tLip 93.553, tR, tJolt, plugT0, segs}.
  Culls: world_a2/culls.json (every frame, re-running), world/culls_all.json (all 50 A1/A1F frames, for the native rule check).
## 18:20 drop_bhv A2-A5 written (camera_late + springCam, pose(), _room_late, sparks, glob); maps: out/oracle_map_a2.json (first half -> world_a2), out/native_map_a2.json (tools/native_map_drop.py: rooma + k8ground -> world_a2; native_main/bhv_dump --native_map); k8ground_map.py --map; native_main: --native_map, inst for bhv objects, field/carve uniform keys, drop_glob ctx. World_a2 indices for FX: beams 2574-2577, cap 2485 / canopy 2593, firefly 2486-2501 (prebattle/firefly), cable 2579-2592 + strings 2594-2597 (mapped to rooma_cable*/string*), pulses 2635/2652, carve faces 2653/2654 (mapped), k08b sunbeam cone 2484 (k08b_ground/Mesh).
## 18:30 state parity (first pass) + A1 regression
- bhv_dump --tag a2_t0 (world_a2, 148 3D frames 88.067-92.967) vs tracks: 1531 dynamic oracle objects, 1398 fully covered; matrices: every
  Room A object exact (m_err <= 1e-4) incl. receiver rise, slab fall, strut crystal aim, gems; only diffs = by design: stele text hidden (Jade),
  emissive intensities (export has no emissiveIntensity: stripe / lamps), carve FIXTURES 'v' (EXPORT ARTEFACT: the export says both carve
  faces hidden < 89.95 and both visible after; master frames show FIXTURES < 89.95, FUNCTIONS after = drop_r5 logic, kept), strut pulse
  end frame (float order, fixed).
- A1/A1F regression (stills w_a1r k6/30/49 vs act3a clip frames): identical except the stele text (now blank): mean 0.12-0.27, px>8 0.15%
  = only the stele decal. Master check: the stele reads blank in A1F (DOF-blurred faint ghost of the text, no legible letters).
## 18:38 parity numbers (bhv_dump --sub 1, a2_t1; tools/drop_cam_diff.py new; bhv_burst_diff.py)
- cameras vs export sub-frames: A2 296 sub-frames pos 0.017 u / dir 0.0014 deg (springCam on the 120 Hz charlie track, linear interp),
  LZ 192: 5e-7 u / 1e-4 deg, A3 298: 5e-7 u / 8e-5 deg, A4 391: 5e-7 u / 1e-4 deg; fov / near exact. A5 (no export 3D frames) vs the engine
  cameraA5 dumped at 120 Hz: 0.001 u.
- bursts: burst_burst 1177 sub-frames count mismatch 0, pos err 0 (slash spray, slam, jolt, recv_rise, plate_land); sparks pos 0.001 u
  (jack, run, hey; gate sparks at tGate-0.1 = 93.81: past the 3D frames).
- + k8beam_w.gd / k8beam.gdshader: k08b's sunbeam cone (the big upper-left shaft in master LZ + A3; r5 beam 1), driven by drop_bhv._sunbeam.
- + native cull rule (native_main _drop_cull_rule, default; --drop_cull oracle = dumped list): world (A1): 16 objects, 0 missing, 6 extra (checking).
- render_act3.sh: DROP_PARTS="world:0:50 world_a2:0:148" default (multi-export; maps per export; --drop_heroes passthrough).
## 18:42 glob + stills
- S.glob native (drop_bhv -> look_glob -> look_k8) vs the world_a2 oracle glob (tools/drop_glob_diff.py a2_t3 --sub: each frame's k8 block
  compared at its own snapshot sub-frame): 148 frames, 183 keys: k8 block (look / dof / K8U / K8M / r5 / fin8 in effect) <= 1.5e-3
  (A2 spring cam on the interpolated charlie track), all else <= 1e-5 except the old 'restored' keys (params.focus / fin.uNear / uTime:
  these are frame-time values, exact vs the frame dump). S.cam carries target now.
- springCam moved to playthru: PlaythruThreeCam.spring_follow (behaviour/three_cam.gd + README row; scan.py 0 findings); drop_bhv uses it
  (camera parity unchanged).
- cull rule fix: W.ruins also = monument_A/B (world_a2 lists them). Extras vs the dumped lists = turn switch 2/3/4 parts in the box that
  the engine also culls but never shows (hidden anyway).
- stills w_a2s1 (k 0,13,37,49,61,85,106,133,147) vs master (sheet out/w_a2/s1a.jpg, s1b.jpg): framing, Room A, slab fall, carve swap,
  sunbeam, firefly close-up, pull-back all match by eye. Gaps seen: receiver/crystal glow sprites + glows (FX unit), heroes (cast units).
## 18:52 world dE (stills w_a2s1, heroes masked +24 px; tools/drop_metrics.py --ref/--t0 new)
- vs engine headless refs bakeoff/drop_oracle/out/eng_a2 (eng_survey mblur 8): A2 88.067 4.82 / 88.5 6.23 | LZ 89.3 5.82 / 89.7 5.68 |
  A3 90.1 2.40 / 90.9 2.47 | A4 close 91.6 5.25, pull 92.5 3.39 / 92.967 3.11 | mean 4.35 (p95 13.8), SSIM .866.
  NOTE the headless refs miss the k08b sunbeam in the LZ insert (master has it) -> LZ numbers vs refs are inflated.
- vs the MASTER (out/drop3/master resized, out/w_a2_master; Godot hero mask only, master voxel heroes are bigger): A2 5.62 / 6.77 |
  LZ 5.89 / 5.47 | A3 2.49 / 2.63 | A4 5.56 / 3.45 / 3.20 | mean 4.56.
- Gaps by eye (out/w_a2/cmp3.jpg, dE_s1.jpg): A2 near wall darker with stronger mortar/AO than master; A4 close-up: master's pink crystal
  glow halo (Crystal glow sprite + R.glowAt = FX unit) and a lighter slab back; master sky/haze slightly brighter in LZ. A3 = matched
  (the sun shaft = the ported k08b sunbeam cone; post-shafts still not ported but A3 is 2.5).
## 18:58 final stills w_a2s2 (all fixes; other units' look/cast changes landed between s1 and s2: lighter world, smooth cast)
- world dE vs engine refs eng_a2: A2 2.64 / 2.36 | LZ 2.06 / 2.24 | A3 1.64 / 1.60 | A4 close 5.71, pull 2.76 / 2.16 | mean 2.57 (p95 6.7)
- world dE vs MASTER frames: A2 4.21 / 2.72 | LZ 2.24 / 2.34 | A3 1.73 / 1.70 | A4 6.13 / 2.91 / 2.33 | mean 2.92 (p95 8.6)
- cull rule (world_a2): 18 objects, 0 missing vs the dumped list, 8 extra (switch 2/3/4 parts: hidden anyway).
- A4 close-up (5.7-6.1) = the receiver glow halo / pink gem glow (FX glows) + Charlie's hat (cast); A2 k0 4.2 vs master = heroes edge/hat.
- FOUND for CAST: in the LZ insert (89.3-90.1) the engine HIDES Jade (drop_r5 inIns: F.jade.group.visible = false); Godot s2 shows her
  behind Max. Hero visibility is the cast layer's (native_main smooth heroes), not drop_bhv.
- A5 frames (>= 93.0, no export 3D pass) crashed _build_plan (empty calls): native_main _subs now synthesises sub-frame times; testing (w_a2s3).
## 19:10 A5 + render path
- A5 stills w_a2s3 k166 / 175 (93.6 / 93.9) render natively (synthetic sub-frames, native camera + Room A, gate field opening at tGate 93.91);
  the final picture there is the dance.s1 video insert (master), so no parity target.
- render_act3.sh smoke test running: REUSE=act3a DROP_PARTS="world_a2:0:1" ./render_act3.sh w_rtest
## 19:13 DONE (unit W). render_act3.sh smoke test OK (REUSE=bhv2 DROP_PARTS="world_a2:0:1": part linked to act3 f0200, mp4 built).
Full clip: REUSE=bhv2 ./render_act3.sh <tag> [--drop_heroes smooth]  (default parts world:0:50 + world_a2:0:148 = 81.4 -> 92.967, 348 frames;
DROP_PARTS="world:0:50 world_a2:0:185" runs on to 94.2). Scratch: out/w_a2* , out/w_rtest* (deletable).
