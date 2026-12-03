# native_verse2_world: unit W (world/behaviour) of the verse-2 native port (94.2333-107.15). Parent: native_verse2.md.
## 21:21 start: reading templates (round8 handoff, native_drop_a1/a2/a2_world).
## 21:22 export chain launched: bakeoff/drop_oracle/out/v2_chain.sh (log out/v2_chain.log): world_v2a FROM 94.2333 TO 100.9667 (frames 2827-3029, idx i -> t = 94.2333 + i/30), world_v2b FROM 101.0 TO 107.15 (3030-3214), then culls.json each. run_chain.sh: + LP log prefix.
## 21:45 SCHEMA (for FX + CAST). Engine dump hooks added to engine/src/scenes/act3/verse2_r5.js (no render effect, marked "v2 dump hook"):
  globalThis.__V2_R52 (room 2 closure: TR, X, R, PB, P, F, Q, stompT, tTake, hopOff, vaultSeg, hatOff, treeC/R/Box, capRest, GX, GZ, ..., last)
  globalThis.__V2_R5B (room B closure: TR, X, R, PB, P, F, Q, tPick, tPlant, tLit, openAt, litAt, stall, bridgeAt, lens0, stackHit, recvC, ..., last)
  Dumper: bakeoff/drop_oracle/tools/dump_v2.mjs <out.json> [FROM TO HZ] -> bakeoff/drop_oracle/world_v2a/hero_tracks.json (94.2333-107.15, 120 Hz,
  ONE file for both rooms; world_v2b/hero_tracks.json = hard link). Matrices = three.js matrixWorld (column-major 16), engine units.
  { hz, from, t[], room[] ('2' | 'B'),
    heroes{jade,charlie,max: [[x,y,z,h,air]]}  (room2TracksR5 / roomBTracksR5 .state(t))
    cam[] {pos,tgt,fov,focus,dof, fp (B), r5 (B: the shot's r5 block incl. focus)}   = the frame's actual camera (C1-C4, F, B1, B2, FP eyeRig, K)
    fig[] {jade|charlie|max: {head [x,y,z], hR, hL (fig.hand), cap (16, Charlie's J.cap)}, charlieNH (room 2: 1 = the hatless figure)}  (engine voxel figs)
    s[]  room 2: {liftY (lift group y), plateY (lift plate local y .3 pressed/.8), edge (rgb x k), cogRy, skin 0/1, rings [[v, scale, opacity] x2],
                 jx (terrace paint capsule end x), cap {v, m} (PB.cap), lb {v, m} (ladybug), beetle {v, m}, beetleU {ringR}, ff {v, m, glow}, hatOff}
         room B: {open, lit, held, ampOn, stall, bridge (yiBridge progress), bridgeCol (setColour), yi {v, m}, yiS, lens (amp lensMat rgb),
                 curtain {v, uT, uOpen, uFlash}, slabY, plateEdge, ringOp (socket ring), tp {v, m} (tripod group), tpLegs [16 x3], tpFeet [[x,y,z] x3],
                 crys (tripod crystal centre), crysE (emissiveIntensity), crysGem (16), recvC, rcE, rcGlow [v, scale, op], rcGem (16), rcRing {v, m, op},
                 cap2 {v, m}, moth {v, m}, lb {v, m}, glows [[v, x, y, z, size, op] x8] (R.glows), beam {v, segs [[x,y,z, r, len, qx,qy,qz,qw]]} (R.beams[0] core
                 cylinders), cross {g [x,y] (NDC), ringOp, ringS [x,y], dotOp}, jadeHidden (FP: head/body/chest hidden)} }
  + scalars: room2 {segs (plan segs per hero), stompT, tTake, hopOffTouch, vaultTouch, treeC, treeR, treeBox, capRest, GX, GZ, EH, EW, ED, GAP, FFw, GLITCH,
    letters {B, E, cause, crumbs: matrices}, housing, terrace, block}, roomB {segs, tPick, tPlant, tLit, lens0, stackHit, PLATE_PT, tReach, tPull, amp, stack, plate, socket, recv, curtainG}.
  Times (talos_plan.js): R2.CH {throw 94.97, hatDown 95.06, on 95.16, boing 95.255, land 95.6, caught 95.8}, RK {stomp 95.831, off 96.613}, R2_5.LIFT5 {t0 95.9,
  stall 96.18, free 96.26, top 96.36}, POKE {reach 96.02, hit 96.2, done 96.34}, BEETLE {out 96.26, gone 97.2}, DUCK {100.72, 101.0}, SHOT4 100.735, BC {test [100.2, 100.62],
  step 100.66}; RB5.T {amp 101.36, plate 103.45, plant 104.7, pull 105.2, hatDrop 105.52, off 105.618, tip 105.68, fp [103.581, 104.803], point [102.78, 103.06],
  nod 102.8, snap [104.35, 104.45]}, MOTH [104.9, 105.3]. Cameras: C1 < 96.659, C2 < 98.292, C3 < 100.735, C4 < 101.0; F < snap(101.955), B1 < 102.768, B2 < 103.581, FP < 104.803, K.
## 21:35 (clock fix: the 21:45 stamp above was ~21:30) builders written: builders/act3/room2_w.gd (groups room2, room2_letters, room2_flowers), roomb_w.gd (roomb, v2yi = the 一 bridge InkStroke), room2_checker.gdshader; data/room2/letters.json (tools/v2_letters.py: fp12 masks read back from world_v2a). act3_world MODULES += room2_w, roomb_w. world.gdshaderinc + native_main: u_ink (InkStroke grow/colour, INSTANCE_CUSTOM = aP, aE, aS), behaviour inst colours, drop cull only < 94.204 (all # (v2)). drop_bhv returns from 94.204 (# (v2)). v2_bhv.gd registered after drop_bhv. tools/v2_map.py (native map + geodiff). Room 2 geodiff vs world_v2a: 45/45 matched, pos/nrm/uv 0 (max 1.5e-5), only per-frame state differs (edge colours, rings, terrace capsule, flower growth).
## 21:37 v2_bhv.gd written + registered (act3_bhv MODULES: ... drop_bhv, v2_bhv, ...): cameras C1-C4 / F / B1 / B2 / FP eye rig (engine head from the dump) / K, Room 2 state (lift, plate, edges, cog, skin, rings, terrace capsule, flowers grow + ledger colour path, letters, P.burst), Room B state (amp lens, curtain Field, plate, socket ring, tripod pose + Tripod.set legs, tripod / receiver crystals: emissive + spin + receiver pulse ring, yiBridge placement + u_ink_prog bridgeAt + u_ink_col, P.sparks incl. moth bonks at the moth's position), sunbeam (r5 beam; hidden in FP), S.glob (FP bloom .12 / no streak), Room A hidden (R.begin). Smoke test tools/v2_bhv_smoke.gd: 11 times OK, 143 ms.
  FOR FX: W drives the crystal GEOMETRY state too (roomb_tp_gem / roomb_recv_gem matrix + emissive, roomb_recv_pulse ring); FX owns beams, R.glows sprites, bugs (moth / beetle / firefly / ladybug), caps (PB.cap, cap2), crosshair. Moth position formula: v2_bhv.moth_pos(t, crys). Tripod pose: v2_bhv.tripod_at(t) -> {w, splay, crys}.
  NOTE FX: v2_fx_bhv.gd currently fails to parse (line 185/187 'subscript on null') -> skipped by act3_bhv. drop_fx_bhv still runs for t >= 94.204 (check it returns there).
## 21:38 TRACKS READY: bakeoff/drop_oracle/world_v2a/hero_tracks.json (1551 samples 94.2333-107.15 @120 Hz, schema above; tPick 103.43666666666465, tPlant 104.7, tLit 104.7333). world_v2b/hero_tracks.json = hard link once world_v2b exists.
## 21:39 CAMERA PARITY vs the engine frame cameras (dump, 1551 samples @120 Hz; tools/v2_bhv_smoke.gd --vsdump + tools/v2_cam_vsdump.py): C1 5e-7 u / 1e-6 deg | C2 7e-6 u (firefly stale y -> treeC.y like the JS ||) | C3 5e-7 | C4 0.0086 u / 0.003 deg (ladybug from the dump, linear) | F 4e-6 | B1 5e-7 | B2 5e-7 | FP 1.9e-4 u / 8e-5 deg (engine head, linear) | K 5e-7; fov exact.
## 21:40 NOTE FX: drop_fx_bhv.update runs its full logic for t >= 94.204 (FF.gone 94.3: the drop firefly / canopy may still write dropfx_* in 94.2333-94.3); suggest an early return from 94.204 like drop_bhv (# (v2)), v2_fx_bhv owns the verse. Added .gitignore lines for world_v2a/world_v2b (culls.json kept), out/w_v2*.
## 21:41 EXPORT READY (world_v2a): bakeoff/drop_oracle/world_v2a = FROM 94.2333 TO 100.9667 (203 frames, idx i -> t = 94.2333 + i/30; v2 index k = i + 1); 2338 objs, mats 75; tracks/bursts/frames (maps: none). Room 2 records: terrace 2300, block 2301, lift 2302-2307, housing 2308-2337, letters 2174-2177 + crumbs 2178, PB.cap 2173, flowers 41/42, beetle 2179-2193, firefly 2194-2209, pb-glitch 2210, ladybug 2283-2299. world_v2b (101.0-107.15) exporting now.
## 21:43 EXPORT world_v2b done (1815 objs, mats 79); maps/bursts/prep running. Room 2 state parity (bhv_dump v2a_t0, 203 frames): every room2_* object v_bad 0, m_err 5e-5 u (lift, plate, edges, cog, rings), mats 4e-7 (edge colours, ring opacity), terrace capsule exact except 1 frame (94.733: engine reset keeps stale capsule xyz with w=-1 = same render), flower paint exact.
## 22:02 Room 2 parity numbers (world_v2a, bhv_dump --sub 1): cameras C1 584 sub-frames 5e-7 u / 9e-5 deg, C3 586: 5e-7 / 1e-4, C2 392: 5e-7 except the
  96.7 sub-frame (fixed after: firefly placed before the camera from FFw[0]), C4 56: 0.72 u / 0.009 deg (the ladybug = engine figure cap crown, 120 Hz linear
  between samples while he ducks; the smooth cast differs anyway); bursts burst_burst 1618 sub-frames: count 0 mismatches, pos err 0 (vault/stomp/hop/land/poke);
  glob 203 frames 183 keys: all <= 1e-5 except C4 camera-derived (0.72) and R5cull n (oracle 51 vs native 54: the r5 column-cull list differs per range
  (R5_RANGES keep A4/C101/M2) -> TODO pass the verse's list).
  First stills w_v2s1a (k 9..195) vs master: world dE 11.5 (!): Godot frame much darker (mean rgb .36 vs .48 at 96.2). Checking: oracle-path still w_v2o + engine headless refs eng_v2.
## 22:18 EXPORT READY (world_v2b): bakeoff/drop_oracle/world_v2b = FROM 101.0 TO 107.15 (185 frames 101.0-107.1333, idx i -> t = 101.0 + i/30; v2 index k = i + 204);
  1815 objs; Room B records 1774-1813 (amp 1774-1780, stack 1781-85, plate 1786-91, tripod 1792-1801, socket 1802-03, recv 1804-09, curtain 1810-13), v2yi = 39
  (NOTE its export matrix is the BUILD pose: verse2_r5 render() restores the yiBridge placement after the frame), sparks 85, PB.cap / cap2 at 'prebattle/talos_r4/Mesh' 8208 v.
  hero_tracks.json hard-linked into world_v2b. Maps: tools/v2_maps.sh <W> -> out/oracle_map_<W>.json + out/native_map_<W>.json (P.burst / P.sparks duplicate fixed).
  Room B geodiff (tools/v2_map.py): 41/41 matched, pos/nrm/uv/instances 0, materials equal (diffs = per-frame state only); v2yi key += |csTag (csTagObject).
  ROOM B STATE PARITY (185 frames + 1476 sub-frames): cameras F 233 sub 4e-6 u / 1e-4 deg, B1 192 5e-7, B2 192 5e-7, K 568 5e-7, FP 291: 2.6 u / 0.8 deg worst at the plant
  sub-frame 104.733 (engine head linear at 120 Hz through the plant dip); objects v_bad 0; tripod (all parts) 0.14 u (the carry = the engine tripodAt pose from the dump:
  tripodAt reads the voxel head BEFORE the hand IK re-pose, not reconstructible from the dumped head), recv gem / pulse 5e-5, plate / edges / lens / socket ring / curtain
  uniforms <= 4e-7; sparks 1476 sub-frames count 0 mismatches, pos <= 0.001 u (moth bonks incl.); glob 185 frames: <= 1e-5 except camera-derived (FP plant 1.2 u focus).
  Engine quirk kept: FP 'uStreak = 0' is overwritten inside the chain (engine draws the streak), only bloom .12 applies. r5 column-cull lists per keep set:
  data/v2/r5cull.json (tools/v2_r5cull.py: A4,C101,M2 51 | M1 53 | M1,M2,C101 51); native_main re-sets the r5 cull uniforms when the list changes (# (v2)).
## 22:34 render_v2.sh (new): V2_PARTS default "world_v2a:0:203 world_v2b:0:185" -> out/<tag>/v2/f%04d.png (k = round((t - 94.2) * 30), k1-388; k0 = dance insert, not rendered),
  + v2.mp4 with the song. Full run started: ./render_v2.sh v2w1 (log out/v2w1_render.log).
  LOOK GAP found: Godot verse-2 frames are darker than master / engine headless refs (mean rgb .36 vs .48 at 96.2) even on the PURE ORACLE path (NATIVE= stills w_v2o) ->
  not the behaviour. Drop regression still (world_a2 k70) = identical to drop3b (0.38 mean diff) -> no regression from the v2 edits. Region check: sky matches (C3 sky
  182 vs 185), near floor matches, DISTANT world much darker (colonnade 88 vs 120): the engine's aerial haze / fog in-scatter is much stronger in these sun-facing /
  side-lit verse-2 shots. Glob keys identical in kind to the drop (only camera / dof / r5 list / PCSS ext differ). Candidate: post3d_k8 fog (volumetric shafts not ported).
  Engine probe (tools/eng_shadow_probe.mjs): engine sun casts (box +-450, normalBias .8, map 4096) and the letters DO shadow in the engine (softer). Added a native shadow-box
  caster cull (native_main _shadow_box_cull, t >= 94.204, --shadow_cull 0 = off): no visible change here (casters are inside the box).
## 22:45 Room B stills w_v2s1b (world_v2b k 15..180, v2 k = +204) world dE vs master (Godot hero mask + subtitle / 绽 masks, tools/v2_metrics.py):
  F 101.5 2.17 | B1 102.2 7.19 | B2 103.0 7.37 | FP 104.0 16.4 / 104.733 14.8 (master's first-person voxel hands + pencil viewmodel + tripod are unmasked: CAST/FX) |
  K 106.0 5.64 / 107.0 7.31; mean 8.7. By eye (out/w_v2s1b/sheet.jpg): layout, stack, socket, curtain, receiver, tripod, the 一 bridge drawing + rainbow colour all match.
  Room 2 (w_v2s1a): C1 12.6, C2 8.4, C3 12.9 = the darkness gap above (look), geometry/state match by eye (out/w_v2s1a/sheet.jpg).
## 23:21 FULL RENDER v2w1 done: ./render_v2.sh v2w1 (2774 s, 0 script/shader errors) -> bakeoff/godot_native/out/v2w1/v2/f0001-f0388.png + out/v2w1/v2.mp4 (94.2333-107.1333 + song). World dE vs master every 3rd frame: per shot: C1 12.97 | C2 8.48 | C3 12.80 | C4 13.23 | F 2.22 | B1 7.23 | B2 7.31 | FP 16.43 | K 6.02 | all 9.90 (out/v2w1/metrics.txt)
## 23:25 look-gap diagnosis (Room 2, k59 96.2; region means Godot vs engine headless = master):
  --ao_k8 0: no change (AO not it); --mode noatmos (LookPass + atmos off): no change on the world -> not the post. --sun_shadow 0 (new native_main arg, # (v2)):
  terrace TOP 154 -> 182 (engine 182: EXACT) -> Godot draws long low-sun shadows across the terrace top that the engine does not have; the shadow-side faces
  stay darker (terrace front 74 vs 101, wall 57-64 vs 73, colonnade 116-123 vs 148) -> a second, ambient (hemi / env / fill) gap on unlit faces in these shots.
  Room B (key az 34 / elev 18 per shot) is fine (F 2.2, K 6.0). Testing which caster shadows the terrace top: --nocast room2_letter (new debug arg, # (v2)).
## 23:31 look-gap result: engine probe (tools/eng_letter_probe.mjs, 96.2): the letters DO shadow the terrace top in the engine (182 with, 198 without their cast),
  Godot 154 with / 182 without -> Godot's Room-2 lighting is ~0.85-0.9x the engine's on lit AND unlit faces, and its long low-sun shadows are denser/wider than the
  engine's PCSS ones. A look-unit job (k8 sun / ambient balance at sun elev 11 without a key az; Room B with KEY_B az 34 / elev 18 matches: F 2.2, K 6.0). Not a state
  issue: the pure oracle path renders the same. Left as the main known gap.
## 23:31 FP eye check (coordinator: master flags): every engine run here (export, dump_v2, culls, refs) uses eng_page.mjs = fig native, figscale 1.3, figres 2.5,
  look k08b+cs (+ cast=r10, gltf v7, walk mix, phys r15, art2d pl, the drop's set) -> same figure scale as the master. Measured vs the master (v2w1 f0285-f0318, best
  image shift over the world region): a steady ~16 px of 540 vertical offset (~0.06 NDC, ~2.4 deg at fov 80) in FP, dx ~0; nothing like the 0.4 NDC crosshair difference
  FX sees (that one is on FX's crosshair projection, not the camera). Not compensated (an empirical pitch offset would be a hack; source most likely the
  cast flags of the master's voxel Jade vs the r10 dump: head height ~2 u).
## 23:31 DONE (unit W). Report in the handback; scratch: bakeoff/godot_native/out/w_v2* (stills), out/v2w1_* (part renders, linked into out/v2w1/v2), bakeoff/drop_oracle/out/eng_v2*, world_v2a 1.9 GB + world_v2b (gitignored, regenerable).
## 23:35 Room-2 look gap, second pass (coordinator asked for the differing term): region means at 96.2 (k59), Godot vs engine (= master):
  | region | engine | Godot | Godot sun-shadow off | Godot letters no-cast | --mode nodof | --ao_k8 0 | --mode noatmos (look+atmos off) |
  | terrace top (sunlit) | 182 | 154 | 182 | 182 | 154 | 155 | 154 |
  | terrace front (south face, unlit) | 101 | 74 | 74 | - | 74 | - | 74 |
  | colonnade (far) | 148 | 116 | 123 | - | 112 | - | 108 |
  Engine probe: the letters' shadow costs the engine terrace top 198 -> 182; Godot 182 -> 154 => Godot's sunlit + its shadowed terms are both lower (0.92 lit, shadow 2x deeper).
  --mode fill0 (also drops the post): terrace front 15 -> the south faces are lit almost only by the camera fill light in Godot (hemi + IBL ~15/255), engine 101.
  Not DOF, not AO, not LookPass/atmos (each A/B'd), not the behaviour (oracle path identical), glob + light values identical to the engine's (export). The drop matched
  because its shots look south / across (A1-A4) while room 2 looks NORTH with the low sun from +x: the faces the camera sees are lit by the fill + IBL from the south sky,
  where Godot's ambient (sky radiance / hemi) is much weaker than three's PMREM IBL + HemisphereLight. => a renderer-level ambient/IBL difference (look unit: single-light
  A/B scene, Godot ambient from the k8 sky vs three PMREM fromScene(sky) at envInt .55 x envGain .42, hemi .2835). Logged as the known gap; no parameter in my scope
  changes it, so no Room-2 re-render (v2w1 numbers stand: C1 12.97, C2 8.48, C3 12.80, C4 13.23).
