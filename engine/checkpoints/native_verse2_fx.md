# native verse 2 — unit FX log

Scope: v2 FX (beam, bugs, free caps, crosshair) in Godot native for act3 verse2_r5 (94.2333-107.15).

## 21:21 start
- created log; reading parent log, drop FX log/code, verse2_r5.js.

## 21:28 PLAN (FX)
- Engine oracle: NEW bakeoff/drop_oracle/tools/dump_fx_v2.mjs -> bakeoff/drop_oracle/fx_v2/fx.json (gitignored; 94.2-107.15 @120 Hz):
  R.beams[0] segs, R.glows[0-7], tripod + receiver-2 Crystal (gem emissive/matrix, glow sprite, pulse ring), PB.cap (Room 2 thrown cap),
  X.cap2 (Room B spare cap), bugs (Q.ladybug, PB.bugs beetle/firefly/moth: group + part matrices), PB.glitch (uC, uR), R.cross (g, ring,
  dot), camera, ANCHORS (hero hands/head/root/cap joint, lens, tripod matrix, housing). Static: bug rigs, capGeo, glitch tree geo, crystal mats.
  Queued behind the GPU lock (busy queue).
- Godot: builders/act3/v2fx_w.gd (group "v2fx": beam segs x2, glows 0-7, recv crystal glow + ring, caps (fallback capGeo, tan), cap2,
  bug parts (ladybug/beetle/moth/firefly), glitch overlay (tree geo + checker shader)) + builders/act3/v2_fx_bhv.gd (after W's v2 bhv).
  Crosshair: 2D overlay layer (crosshair_ui.gd) composited like plates_ui (final u_ui) — native_main (v2fx) edit.
- SPLIT WITH W (proposal, same as the drop): W owns the props (tripod transform, receiver, curtain, plate, socket, lens colour, sparks/bursts,
  housing incl. its checker skin + glitch rings, yiBridge). FX owns beam, glow sprites, Crystal.glow + pulse ring (receiver 2), crystal
  gem emissive + spin (I post-multiply W's gem matrix by the spin and set emissive on W's gem ids if W exposes them: W please name the
  gem ids, e.g. roomb_tripod_gem / roomb_recv_gem), bugs, glitch overlay, free caps, crosshair.
- CAST (Charlie worn_prop windows I need): Room 2 off [94.82, 95.8] (CH.throw-0.15 .. CH.caught), held R hand [94.82, 94.97],
  external [94.97, 95.8] (FX places prop_node(): flight -> trampoline 95.06-95.335 squash -> flung back -> caught 95.8). Room B: the tip
  lift at 105.68 (worn_prop lift, yours); the spare cap2 is a separate FX object (copy of the cast's cap mesh) from 105.18.

## 21:44 built + STATE PARITY (engine anchors)
- Engine dump done: bakeoff/drop_oracle/fx_v2/fx.json (1555 samples 94.2-107.15 @120 Hz, 7 s run; tools/dump_fx_v2.mjs). Engine
  windows: ladybug all; beetle 94.3-97.2; firefly 96.7-98.25 (glitch 97.45-97.55); cap 94.825-95.8; cap2 105.242-; beam 101.4-;
  glow1 (stack/curtain end) 101.4-104.7 (the curtain is open at the plant: no stop-at-curtain frames); glows 2/5 from 104.7; glow4
  (recv lit) 104.733-104.9, 105.108-105.3, 105.5- (moth stalls); glows 6/7 (FP) 103.583-104.7; recv ring 104.733-105.433; cross
  ring/dot changes 104.358-104.8. Engine log: tLit 104.733, pickup 103.44, plant 104.7 (the brief's 103.5-103.62 snap / 103.988 plant
  are stale: code has snap 104.35-104.45, plant 104.7).
- tools/v2fx_data.py -> data/v2fx/{rigs.json (ladybug Q s .27, beetle .225, moth .36, firefly .225), glitch_tree.json (cypress
  avenue[1] geo + box), anchors_engine.json (FALLBACK table: hero hands/head/root/capUp, camera, tripod crystal, recvC, lit, open5;
  lens0, stackHit, tLit)}.
- builders/act3/v2fx_w.gd (group v2fx, 53 objects: v2fx_cglow_recv, v2fx_cap2, v2fx_lb_* / v2fx_bt_* / v2fx_mo_* bug parts, v2fx_glitch
  + v2fx_glitch.gdshader). REUSED dropfx ids (same engine objects): dropfx_beam_seg*, dropfx_glow0-7, dropfx_cap (PB.cap), dropfx_ff_*.
  W's roomb_tp_gem / roomb_recv_gem (emissive + spin on W's posed matrix) and roomb_recv_pulse (ring) are written by me.
- builders/act3/v2_fx_bhv.gd registered after v2_bhv + drop_fx_bhv (act3_bhv.gd); v2fx_w in act3_world.gd.
- playthru (generic): behaviour/reticle_layer.gd + reticle.gdshader (PlaythruReticleLayer: crosshair rim/dot/ring layer + project()).
- native_main (v2fx), 4 spots: reticle layer (child of svfinal) posed from v2_fx_bhv.cross_state() in _set_ui; uR / uC passthrough.
- PARITY tools/v2fx_test.gd + v2fx_diff.py (1554 samples 94.204-107.15, fx_src engine): v_bad 0 everywhere; max err: beam 3.0e-5 u,
  glows <= 7e-6, recv glow 5e-7, recv ring 1e-6, cap 9e-6, cap2 9e-7, ladybug 9.5e-5, beetle 5e-6, moth 7.3e-5, firefly 5e-6,
  glitch uC 4.8e-6, crosshair NDC 1.7e-6 (opacities exact). out/v2fx/parity.txt.
- NOTE for W: (1) firefly C2 source of truth: v2_fx_bhv.firefly_v2_at(t, box) (box in data/v2fx/glitch_tree.json); ladybug C4:
  the module's ladybug_p after update (or same rule: Charlie's cap crown + (-3, -1.5, 0)). (2) drop_fx_bhv keeps showing its firefly
  to 94.3 and the rooma cable to 93.8: from 94.204 my module hides the dropfx ids it reuses; rooma_cable*/string*/fx45* are not mine.
- NOTE for CAST: Charlie worn_prop windows needed in Room 2: off [94.82, 95.8], held (R hand) [94.82, 94.97], external [94.97, 95.8].
  Also: the mask twin of the worn_prop prop_node (native_main _hero_look dupe) was never top_level / never followed the prop; from
  94.204 v2_fx_bhv syncs it to the prop each frame.

## 21:47 maps + render wiring + coordination
- W owns the crystal GEOMETRY (W log 21:37: gems emissive/spin + receiver pulse ring): v2_fx_bhv no longer writes roomb_* (ctx
  "v2fx_gems" true only in tools/v2fx_test.gd for the parity of the formulas). drop_fx_bhv.update returns from 94.204 (# (v2fx)).
- tools/v2fx_map.py (from dropfx_map.py; bug parts also matched by path name) -> out/native_map_world_v2a_fx.json: 50 of 74 mapped
  (firefly 2194-2209, beetle 2179-2193, ladybug 2283-2299, PB.cap 2173, glitch 2210; moth / cap2 / beam / recv glow: not in v2a).
  render_act3.sh (v2fx): default case appends out/native_map_<export>_fx.json when present.
- CAST windows (CAST log l.34-38) agree: cast holds Charlie's cap 94.82-94.97, FX flies it 94.97-95.8 (external), cast holds 95.8-96.02,
  on the head from 96.02; cap2 FX from 105.24. v2_fx_bhv with a live cast: no free cap before CH.throw (the cast's held cap), the
  ladybug rides the worn_prop's prop_xf (held / on head / lifted).
- playthru README row for reticle_layer; tools/scan.py: 0 findings.
- Stills v2fxa1 (FX, engine anchors) / v2fxa0 (--fx_src off) on world_v2a k 21,29,41,50,68,83,98,110,158,198 (oracle voxel heroes =
  master) queued on the GPU lock (out/v2fx/stills_a.sh).

## 22:17 stills v2fxa1 / v2fxa0 (world_v2a, engine anchors; 0 script errors; v2_fx_bhv loaded after v2_bhv)
- tools/v2fx_metrics.py (from dropfx_metrics; master out/v2/master resized to the 960x540 stills). Sheet out/v2fx/fxa_sheet.jpg
  (master | Godot | FX region). FX-region dE2000 with FX vs without (same region):
  C1 k21 94.93 cap in hand 18.8 (20.2) | k29 95.20 trampoline 19.4 (19.0) | k41 95.60 cap flung back 19.6 (19.7) | k50 95.90 beetle in
  housing 13.8 (14.9) | k68 96.50 beetle out 13.4 (14.7) | C2 k83 97.0 firefly 5.8 (26.8) | k98 97.5 glitch 7.6 (19.0) | k110 97.9 9.6
  (21.8) | C3 k158 99.5 ladybug on cap 19.2 (19.3) | C4 k198 100.83 ladybug close-up 21.7 (28.0).
  CAVEAT: C1/C3 regions are dominated by HERO differences between the two runs (the smooth cast differs between a1 and a0, rendered
  10 min apart while CAST rebuilds: Charlie shifted ~20 px) and by the smooth heroes vs the master's voxel figures; C2 (no heroes) is
  the clean read: firefly + glitch match placement and colour.
- BUG found + fixed: ladybug spots glowed cream (spots material emissive #fff08c with emissiveIntensity 0 in the engine: the native
  material kept the colour) -> v2fx_w bakes emissive x intensity (DATA_VERSION 2). Re-render pending.

## 22:29 stills v2fxb1 / v2fxb0 (world_v2b, Room B; sheet out/v2fx/fxb_sheet.jpg)
- tools/v2fx_map.py world_v2b -> out/native_map_world_v2b_fx.json (40/74: beam segs 1753-1756, moth 1682-1699, cap2 1814, ladybug by
  path 1759.. (its export track is static), cglow sprite not exported).
- FX-region dE with FX vs without: k18 101.6 stack splash 17.2 (24.0) | k45 102.5 B1 22.9 (25.2) | FP k90 104.0 20.1 (20.1) | k102 104.4
  20.2 (20.3) | k112 104.733 plant/relay 22.2 (13.8: motion-blurred FP plant frame, beam sits where the master's blurred one is
  slightly off) | K k118 104.93 moth bonk 10.0 (13.0) | k130 105.33 11.4 (13.9) | k132 105.4 cap2 in hand 12.1 (13.5) | k138 105.6
  cap2 on plate 9.9 (13.0) | k165 106.5 crossing 11.8 (13.8). Full-frame dE improves in 9/10.
- BUG: crosshair missing in FP (3x SCRIPT ERROR: PlaythruReticleLayer read unset Vector4 params as null) -> fixed (colours kept in
  the layer). Re-check stills v2fxc1 (FP k90,98,102,106,112) + v2fxc2 (C4 ladybug spots) queued.

## 22:36 re-check v2fxc1/c2 (sheet out/v2fx/fxc_sheet.jpg, master | Godot)
- Crosshair now drawn (dot at centre in the carry, ring + dot snap toward the socket 104.35-104.45, dot fades after the plant).
  Ring position at 104.4: Godot lower than the master: the engine draws the ui2d every sub-frame (blurred mean) while I drew the LAST
  sub-frame's state (snap rising) -> cross_state() now averages this frame's sub-frame states. Remaining offset vs the master is in the
  FP camera itself: the headless dump's cross g at 104.4 = (-0.10, -0.54) NDC, the master shows the ring at ~(-0.08, -0.14) -> the
  master's FP eye differs from the headless engine head (W's FP camera = dump head, parity 1.9e-4 u vs the dump). FLAG for W/parent.
- Ladybug spots: still cream in v2fxc2 (rendered from the native-world CACHE built before DATA_VERSION 2? check) -> re-check in v2fxs1.
- CAST charlie.json worn_prop windows = mine (off 94.82-96.02, external 94.97-95.8, held 94.82-94.97 + 95.8-96.02, lift 105.68).
- Stills v2fxs1/s2 (live smooth cast anchors, default args) queued: out/v2fx/stills_s.sh.

## 23:25 live smooth cast stills v2fxs1/s2 (default args; "[v2_fx_bhv] free caps = Charlie's own glTF cap, width 0.268 m")
- Sheets out/v2fx/fxs_sheet.jpg, out/v2fx/fxs_caps.jpg, out/v2fx/cap2_crop.png. Room 2: cast holds the cap 94.82-94.97 (ladybug on
  it), FX flies his glTF cap to the trampoline spot and back; Room B: ladybug on his live cap, spare cap2 (copy of his cap) in hand
  105.24 then on the plate 105.52. Beam / glows / crosshair unchanged (engine room points).
- FIX: ladybug spots glowed cream because native objects without a behaviour mat value fall back to the export's material track
  (a flashing frame) -> v2_fx_bhv writes spots emissive 0 each frame. Spots black in s1 (C4).
- FIX: C4 close-up (100.735-101.0) with the live cast: W's camera frames the ENGINE rider (dump) -> out of frame; v2_fx_bhv now shifts
  S.cam p / target / focus rigidly by (live rider - engine rider). Re-check still v2fxs3 (k195,198,201) queued.
- DECISION (stated, open to Jade): free caps use his real glTF cap at real size; the engine draws the thrown cap 1.3x and the spare
  cap ~2x his worn cap (CAP_FREE_K in v2_fx_bhv for the thrown cap; cap2 k=1). The engine ladybug hovers ~half a head above his cap
  (bbox capUp); the native one sits on the cap crown.

## 23:28 C4 re-check v2fxs3 (out/v2fx/fxs3_c4.jpg): the close-up now frames the ladybug on Charlie's real cap (rigid camera
  shift), framing matches the master. Parity re-run: all effects unchanged (v_bad 0); cross now shows 0.30 NDC at the 104.4 pop
  because cross_state() averages the sub-frame history (instantaneous state parity was 1.7e-6). 0 script errors in all stills.
## DONE (unit FX). Enable: default args (render_act3.sh appends out/native_map_<export>_fx.json; v2fx_w / v2_fx_bhv registered).
  Open: master FP eye vs headless dump (crosshair height, W/parent); free-cap size decision (real vs engine 1.3x / 2x); FX-region
  dE for C1/C3/K heroes-dominated; mask twin of the worn cap fixed only from 94.204.

## (follow-up) crosshair vs master f0284-f0318
- Projection checked against verse2_r5.js: sp = V(990, top + 50, 468).project(camera0), where camera0 is the frame camera
  (aim() calls updateProjectionMatrix + updateMatrixWorld, so it is not stale). C.g is in an ortho [-1, 1] UI space; the ring/dot
  x-scale is 1/asp. Mine: the same pinhole maths on S.cam, y up, NDC, aspect 16:9. The engine's own dumped cross g matches my
  instantaneous state to 1.7e-6. The reticle shader uses the same [-1, 1] space with x * aspect. No y flip, no pixel scaling, no Godot
  camera use.
- Master ring/dot centre (white-blob detection) vs the engine dump g (NDC):
  104.43 master (-0.10, -0.39) vs dump (-0.15, -1.26); 104.5 (-0.02, -0.53) vs (-0.16, -1.67); 104.57 (-0.10, +0.36) vs (-0.16, -0.43);
  104.63 (-0.10, +0.30) vs (-0.10, -0.14); 104.7 (-0.22, +0.39) vs (-0.19, +0.06). Before the snap (103.63-104.30) both are at (0, 0).
  So the HEADLESS ENGINE itself puts the ring 0.3-1.1 NDC lower than the master; Godot reproduces the headless engine.
- Cause: the target (990, 60, 468) is 12.4 u (~28 cm) from the eye, almost straight below it (eye ~(991, 72, 469)). Sensitivity
  d(NDC)/d(eye): 1 u eye z -> 0.24-0.30 NDC on the ring, vs 0.006 NDC for receiver 2. A 0.06 NDC scenery match therefore allows a
  ring gap of ~1 NDC. The master's eye is ~1-4 u (2-9 cm) back from the headless dump's head (two headless runs differ by 0.2 u
  already). The tripod crystal in the plant frame (104.733) is also ~12 u from the eye: the beam offset there has the same
  parallax cause (plus motion blur).
- No code change: the ring lands where the engine formula puts it for the eye Godot renders. To match the master instead, the FP
  eye would need the master's head (not available from the headless runs).

## (follow-up 2) crosshair soft-clamp (coordinator request; DELIBERATE DEVIATION from verse2_r5.js)
- v2_fx_bhv: cross_clamp param (ctx "v2fx_cross_clamp"; default {x: [-.25, .25], y: [-.55, .45]} = the master's envelope f0284-f0318;
  {} = the engine formula, used by tools/v2fx_test.gd) + soft_clamp() = c + h tanh((v - c) / h) (near-identity in the middle, never
  reaches the bounds). Values: (-0.15, -1.26) -> (-0.134, -0.542); (-0.16, -1.67) -> (-0.141, -0.548); (-0.19, 0.06) -> (-0.16, 0.058).
- Stills v2fxcl (world_v2b i 103 / 105 / 111 = 104.433 / 104.5 / 104.7; 0 script errors; sheet out/v2fx/fxcl_sheet.jpg). Ring in Godot
  at (-0.14, -0.54), (-0.14, -0.55), (-0.15, +0.06) vs master ~(-0.10, -0.39), (-0.02, -0.53), (-0.22, +0.39): the ring stays on screen.
  Parity with the clamp off is unchanged (v_bad 0).
