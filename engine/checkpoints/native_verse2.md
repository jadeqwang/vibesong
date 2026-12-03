# native_verse2: act-3 verse 2 (94.204-107.15) native in Godot + smooth band. Agent started 2026-12-02 21:18.
Brief (coordinator): Jade approved drop 81.4-94.2 (native Godot, smooth glTF band) -> "carry on into verse 2". Port 94.204-107.15 like the
drop: oracle export -> native world/FX/behaviour -> state parity + world dE vs master per shot -> smooth band segment (interim
dump->retarget, swappable per segment; note where canonical locomotion replaces it). Canon: Jade hair down + pencils (pink-orange/graphite
RIGHT, blue LEFT, 1.3x), Max right hand on guitar body walking, Charlie guitar on back, gate lamps lit, FIXTURES stone blank.
Don't touch cast-fix / natural-motion units' files, character assets, docs/pages/motion_canon_local. $0, no commits.
Deliverable: 540p clip + master-vs-Godot sbs + QA + page docs/pages/godot_drop_local verse2-2026-12-0x (open decisions only).

## 21:18 start: /tmp 97% (480 MB free) -> scratch in bakeoff/*/out. / 178 GB free.

## 21:35 SURVEY (verse2_r5.js dispatched by verse2.js when R5(); master full_v4.8b)
- Master reference: bakeoff/godot_native/out/v2/master/f0001..f0389.png (1080p, f(k+1) = 94.2 + k/30, f0001 == drop3 master f0385 exactly);
  sheet out/v2/master_sheet.jpg. f0001 (94.2) is still the dance.s1 insert (ends 94.233).
- Master cuts (frame diff): C1 94.233-96.633 (Room 2 climb: vault flip, cap trampoline, Max's stuttering lift + hop, Jade pokes the
  gear housing 96.2) | C2 96.667-98.267 cypress cutaway (firefly glitch 97.45) | C3 98.300-100.733 terrace -> because gate (Max tests
  the e) | C4 100.767-100.967 ladybug close-up on Charlie's cap (ducks through the gate) | Room B: F 101.0-101.933 front-on Jade
  medium ("my imagination") | B1 101.967-102.767 reveal hold | B2 102.8-103.567 acting (Charlie points, walks to the plate; Jade nods,
  picks up the tripod; Max plugs in 101.28 + plays) | FP 103.6-104.8 first person: tripod carry, crosshair snap, plant (beat 248
  103.988), beam relays to receiver 2, bridge draws | K 104.833-107.133 k08b frame: moth bonks x2, spare cap onto the plate, hat tip,
  crossing from 105.75. Card05 starts 107.23 (outside).
- OVERLAYS burned into the master here (none in the drop): the lyric subtitle bar (EN + ZH, show/subtitles.js) the whole window, and
  type.zhan (绽, stroke per beat, 94.204 -> line24.end+0.4 ~100.5). Godot clips so far never needed them -> overlay unit.
- No full-frame video inserts inside 94.233-107.15 (dance.s1 ends 94.233 = k0 only; card05 107.23 after).

## 21:40 PLAN: units (background agents, own checkpoint files engine/checkpoints/native_verse2_<unit>.md; native_main.gd edits small + marked # (v2))
  W   world/behaviour: oracle exports world_v2a (94.2333-101.0) + world_v2b (101.0-107.15) + hero/room tracks dump; Room 2 + Room B
      native builders + v2_bhv (cameras incl. FP eye rig, room state, look per room/shot, bursts/sparks, culls, yiBridge); parity; world dE.
  FX  beams (amp->stack, amp->tripod crystal->receiver 2, curtain stop), glows, crystals, receiver pulse, bugs (beetle in housing, firefly
      glitch, moth bonks, ladybug on cap), free caps (thrown cap / trampoline / catch, spare cap2 -> plate) handed off from CAST anchors,
      FP crosshair UI.
  CAST smooth band segments v2_room2 + v2_roomB (interim dump->retarget, swappable via motion_sources), contacts (poke, plug, tripod
      carry/plant, point, cap pull/place/tip, cap catch), hatless window, FP (head/torso hidden), canon (pencils, Max hand on body,
      Charlie guitar on back), QA; note canonical-locomotion swap points.
  OVL engine subtitle bar + 绽 type overlay as an RGBA layer for 94.2-107.15 -> composite in assembly.
  me: integration render, assembly (k0 = master insert frame), side by side, QA table, page verse2.
- 21:21 launched 4 background units: W (native_verse2_world.md), FX (_fx.md), CAST (_cast.md), OVL (_ovl.md).
- 21:22 master review clip out/v2/review/engine_master_v4.8b_94.200-107.133_540p.mp4 (389 frames + song). Godot frames are 960x540 (as the drop). Waiting on units.
- 21:34 coordinator: natural-motion unit says the dump route runs in place (legs jog, hips barely travel). Relayed to CAST: per-segment cadence vs root-speed treadmill table + take_gaze layer if cheap; no new locomotion. Report must list the mismatched windows.
- 21:36 CAST treadmill table (in native_verse2_cast.md): Max jog to lift 94.82-95.83 (238 spm/0.24 m), Max terrace walk 96.69-100.68 (181/0.29), Charlie jog to cap 94.49-95.61 (269/0.45), Jade FP carry 104.48-104.97 (244/0.12), Max at amp 101.44-102.41 (186/0.20), Charlie to plate 103.39-103.98 (309/0.13); short: Charlie gate walk 97.22-100.82 (150/0.55); ok: Jade terrace walk, bridge runs. Gaze: engine looks already baked (8-16 deg), take_gaze not applied.
- 21:45 OVL DONE: layer bakeoff/godot_native/out/v2/ovl/o0001-o0389.png (RGBA 1080p, o(k+1)=94.2+k/30; o0001 blank), composite: .venv/bin/python bakeoff/godot_native/tools/v2_overlay_comp.py IN OUT [--fmt f%04d.png --first 0 --t0 94.2 --link] (540p ok). Accuracy: comp vs engine full <=0.03/255 in overlay px; vs master 1.9-2.8 (= engine itself). 81.4-94.2 has no overlays by design (ui.js clear frame); line-26 bar runs to ~107.38 (extend when Godot covers stage). FP crosshair excluded (FX).
- 22:17 progress: W Room 2 parity done (cams 5e-7 u), Room B in progress; FX stills v2fxa1 on world_v2a; CAST QA c1-c3, picked up cast-fix's new Jade hands (21:41).
- 23:22 W full render v2w1 (./render_v2.sh, 2774 s, 0 errors) out/v2w1/v2/f0001-f0388; world dE C1 13.0 C2 8.5 C3 12.8 F 2.2 B1 7.2 B2 7.4 FP 15-16 K 5.6-7.3 -> Room 2 darkness (look) gap, W testing. FX: worn_prop windows agreed with CAST; FP eye vs master head flag. CAST: QA iterations, Max knee flip 106.0 known.
- 23:28 FX DONE (native_verse2_fx.md): beam/glows/bugs/caps/crosshair native, parity <=1e-4 u, 0 vis mismatches; FX-region dE C2 5.8-9.6 (w/o 19-27), K 10-12; auto-enabled via render_act3.sh native_map_*_fx. Open: crosshair/FP eye vs master (-0.14 vs -0.54 NDC) -> sent to W with figscale 1.3 hypothesis (OVL: master flags fig native, figscale 1.3, figres 2.5). Jade q: cap sizes (engine thrown 1.3x, spare ~2x; native = real size); ladybug sits on crown vs hovering.
- 23:31 W: FP camera vs master ~16 px/540 (0.06 NDC) steady -> crosshair gap is FX's projection: sent back to FX. Room 2 darkness = look gap on the oracle path too (Godot lights ~0.85-0.9x, denser low-sun shadows; Room B with KEY_B matches) -> asked W to find the term + re-render Room 2. W logged DONE 23:31 before my message; it will resume.
- 23:31 W DONE report: ./render_v2.sh <tag> (46 min; out/<tag>/v2/f0001-f0388 + v2.mp4); parity cams 5e-7 u (C4 0.72 u / FP plant 2.6 u interp), room objs 0 vis mismatch, geo 45/45 + 41/41 exact, bursts exact; world dE C1 13.0 C2 8.5 C3 12.8 C4 13.2 F 2.2 B1 7.2 B2 7.3 FP 16.4 K 6.0 all 9.9. Room 2 darkness = k8 sun/ambient at elev 11 w/o key az (W resumed with my look request). Hook lines in engine verse2_r5.js ('v2 dump hook').
- 23:32 FX crosshair: projection correct; gap = eye parallax (target 12 u below eye; master eye differs 1-4 u from headless head; headless itself off by 0.3-1.1 NDC). Asked FX for a soft clamp to the master's on-screen envelope (deliberate deviation).
- 23:35 W: Room 2 gap = deep renderer difference (Godot sun shadows ~2x deeper, lit 0.92x, sky/hemi ambient far weaker than three PMREM IBL + hemi; north-looking shots expose it). Launched LOOK unit (native_verse2_look.md, 75 min box, drop must not change).
- 23:40 FX crosshair soft clamp in (v2fx_cross_clamp, default on): 104.433/104.5 ring at y -0.54/-0.55 (was -1.26/-1.67 off screen); master -0.39/-0.53. Sheet out/v2fx/fxcl_sheet.jpg.
- 23:41 coordinator: cast-fix finished (new jade/jade_down glb, drummer grip in jade.json, charlie.glb retarget calibration -> re-run retarget, Max elbow_hinge + strap_taut.gd). Relayed to CAST with 'copy cast-fix JSON settings, re-run Charlie retarget, re-QA'.
- 23:44 tools/v2_assemble.sh <tag> written + tested on v2w1 (93 s): k0 from master, overlay comp, 540p mp4 + sbs (389 frames each). CAST: cast-fix picked up (glbs, drummer grip merged, Charlie retarget all 4 segs, Max strap_taut + elbow_hinge), final QA running.
- 23:45 CAST DONE (native_verse2_cast.md): segs v2_room2/v2_roomB; feet slide J/M/C 1.1/1.0/1.7 cm (tools/v2_feet.py per-foot ground), pops 97.908 (C2 cutaway, offscreen), 103.583 (FP cut), 105.275 Charlie hand 12 cm, 106.008 Max knee flip (open); contacts plug 2.4 cm, Max rest palm 2.5 cm in outline, poke tip 5.3 cm short, tripod grip 7-9 cm carry / 1-5 planted, Charlie cap 0-0.4 cm; drop QA ~unchanged (Max feet 0.93->1.07, +1 pop WARN). FP: Jade offset to camera eye, upper body hidden, hidden 104.58-104.803. Flags: FP hands lower than master; no amp beam in Godot FP stills 103.9-104.5 (check).
- 23:46 integration render v2f1 started (render_v2.sh, Room B part first, then Room 2; log bakeoff/godot_native/out/v2f1_render.log). If LOOK lands a Room 2 fix, re-render only world_v2a.
- 00:32 v2f1 render done (2643 s, 0 errors) + assembled (out/v2f1/review/*). world dE vs master: C1 3.90 C2 3.07 C3 8.91 C4 11.22 F 2.22 B1 7.23 B2 7.30 FP 16.48 K 6.00 all 6.71 (Room 2 part carries LOOK's sky NaN guard fix; Room B part rendered BEFORE it). Sheet out/v2f1/cmp_sheet.jpg: blocking matches master throughout.
- 00:32 FOUND: black speckle/crack shadow-acne on the smooth heroes in Room B (F close shot k205-233 worst; also K/B shots; slight in drop Max) -> sent to LOOK with the Room B re-render question. Page draft next.
- 00:33 LOOK: fix brightens Room B a lot (B1 k250 dE 7.28->2.45, K k340 6.17->3.32) -> Room B must be re-rendered; will do it after the acne fix lands. Drop regression so far within noise (0.59 / 0.96 mean).
- 00:38 LOOK DONE: sky.gdshader NaN guard (the ambient gap) + world.gdshaderinc hero nv clamp (the crack lines; not shadows). Full re-render v2f2 (both rooms carry both fixes).
- 00:38 LOOK report: sky NaN = engine's PMREM guard missing in Godot sky.gdshader (IBL+hemi black); hero crack lines = NaN in hero rim pow(1-nv) (nv>1) -> clamp; drop world unchanged (0.23-1.09 mean), drop hero dots gone. sea.gdshader has same pattern (harmless). v2f2 rendering.
- 01:15 v2f2 FINAL render (render_v2.sh, 2465 s, 0 errors; both look fixes + all unit work) + assembled (tools/v2_assemble.sh v2f2):
  bakeoff/godot_native/out/v2f2/review/v2f2_godot_94.200-107.133_540p.mp4 + v2f2_master_vs_godot_94.200-107.133.mp4 (389 frames + song).
  World dE vs master (every 3rd frame, heroes + overlays masked; out/v2f2/metrics.txt): C1 3.90 | C2 3.07 | C3 8.91 | C4 11.22 | F 2.24 |
  B1 2.41 | B2 3.08 | FP 11.92 | K 2.44 | all 5.07 (v2w1 9.90). C3/C4/FP residual = master's voxel band/viewmodel (unmasked). Sheets out/v2f2/cmp_sheet.jpg, caps_v2.jpg.
- 01:22 PAGE docs/pages/godot_drop_local = verse2-2026-12-03 (abswitch, ?v= busters, version label): open cards v2_look (master / Godot v2f2 /
  side by side, 9 shot jumps, speed) and cap_size (sheet caps_v2.jpg); drop3 + drop2 answers + this version's defaults folded in Decided.
  Media hard links (gitignored): engine_v2.mp4, godot_v2f2.mp4, sbs_v2f2.mp4 (+ caps_v2.jpg copy). drop3 page backup: bakeoff/godot_native/out/v2/index_drop3_backup.html.
  JS syntax checked (node --check). Not opened in a browser (brief).
- NOTE: the two look fixes (sky NaN guard, hero nv clamp) also apply to the approved drop: world unchanged (0.2-1.1 mean), hero NaN dots gone;
  drop clip not re-rendered.
