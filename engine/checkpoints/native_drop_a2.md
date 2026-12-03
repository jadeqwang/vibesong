# native_drop_a2: act-3 drop A2-A5 (88.05-94.204) native in Godot + smooth band fixes. Agent started 2026-12-02 18:06.
Brief (coordinator): Jade's drop2 answers (docs/decisions.md): keep going natively A2-A5 (oracle export -> native port, state parity +
world dE vs master full_v4.8b); gate lamps LIT; smooth glTF band all of act 3 (default for t>=86.385 once fixes + QA pass); Jade hair DOWN
+ both canonical pencils in hands (no bun); Max right hand on guitar body while walking; FIXTURES stone blank. Round-8 issues: carve
uniforms from drop_bhv (89.95 / SHOT[3]), drop_bhv sets S.cam target + S.glob for t>=86.385, native visibility rule. Hero motion =
interim dump->retarget, swappable per segment (motion-design agent owns new walks; don't touch motion_canon*). $0, no commits.
Deliverable: 540p 81.4-94.204 clip + master-vs-Godot side by side, QA, page docs/pages/godot_drop_local drop3.

## 18:06 start: GPU 1.5/24 GB used; disk / 194 GB free, /tmp 96% full (731 MB free!) -> keep scratch off /tmp.

## 18:08 SURVEY + PLAN (coordinator of this unit)
- Visible picture 81.4-94.204 (frame k: t = 81.4 + k/30, 385 frames): first half k0-149 (bhv2, reuse) | A1+A1F 86.4-88.033 k150-199 (done,
  act3a) | A2 glide 88.05-89.284 | LZ insert on Max 89.284-90.105 (camera beat: plug-in, strum, sound-wave rings, spark down the cable) |
  A3 FUNCTIONS 90.105-91.335 (beam amp->crystal->receiver, lamps light, freeze-drift) | A4 firefly close-up + pull-back 91.335-92.975 (slab
  slam 92.86, Jade's paint run from 92.02, Charlie on the plate) | k348+ = 93.0-94.204 the dance.s1 paper VIDEO insert (full frame,
  main.js dance.s1 93.0-94.233) -> A5 (92.975-94.204) is covered except <1 frame: low priority; the insert frames come from the master.
- Units (background agents, own checkpoint files engine/checkpoints/native_drop_a2_<unit>.md, own files; native_main.gd edits small + marked):
  W  world/behaviour: oracle export 88.033-94.204 (drop_oracle, new world dir), drop_bhv A2-A5 camera + Room A state + particles + carve
     uniforms + S.cam target / S.glob + native cull rule + stele blank, state parity, world dE; render_act3.sh multi-range.
  FX hero-coupled effects: beam (amp->crystal->receiver, heroBlock), glow sprites, cable, fx45 wave rings / spark, firefly (PB.bugs),
     Charlie's canopy + strings + cap prop: new module builders/act3/drop_fx_bhv.gd; origins from the live Godot cast (hand/guitar
     nodes; Jade decision: beams start at the Godot cast) with the engine's dumped points as fallback.
  CAST smooth-cast motion 88.05-94.204 (interim dump->retarget; per-segment swappable motion source), Max right hand on guitar body
     while walking, plug-in + strum windows, Charlie throw/canopy/hatless/plate/hat tip, Jade run; QA; smooth default for t>=86.385.
  JADE Jade hair-DOWN variant (no bun, no bun pencils; canon rules) + two canonical hand-held pencils (blue cap/rainbow core, pink-orange
     cap/graphite core) with a natural grip (hard-shots), as a generic playthru hand-held prop layer; integrates with CAST.
  me: integration render 81.4-94.204, insert frames, side by side, QA table, page drop3.
- Shared facts: /tmp is 96% full (731 MB): keep scratch OUT of /tmp (use bakeoff/*/out or the agent scratchpad). Engine heroes in headless
  refs are broken after 86.385 (use the master mp4 for heroes). Hero state for world logic (plate held, Jade's paint sphere, tGate,
  heroBlock) = the ENGINE tracks (roomATracksR5 .state(t): x,y,z,h), dumped by W to bakeoff/drop_oracle/world_a2/hero_tracks.json.
- 18:09 launched 4 background units: W (native_drop_a2_world.md), CAST (_cast.md), JADE (_jade.md), FX (_fx.md).
- 18:10 master reference: bakeoff/godot_native/out/drop3/master/f0001..f0385.png (1080p, f(k+1) = 81.4 + k/30; aligned with the act3a
  review cut, diff 1.4-1.8 at k0/100/199) + out/drop3/review/engine_master_v4.8b_81.400-94.204_540p.mp4 (385 frames + song).
  Master cuts: 86.833, 88.067, 89.300 (LZ insert), 90.100 (A3 wide), 91.367 (A4), 93.000 (dance.s1 video, full frame) = consistent with
  current drop_r5.js. Master A3 has strong sun shafts (not ported in Godot) -> told W.
- 18:11 tools/drop3_assemble.sh <tag>: out/<tag>/act3 k0-347 + insert frames k348-384 from the master -> out/<tag>/final,
  out/<tag>/review/<tag>_godot_81.400-94.204_540p.mp4 + <tag>_master_vs_godot_81.400-94.204.mp4 (1920x540); tested (385 frames each).
- 18:47 CAST done (report in native_drop_a2_cast.md): segments drop_a1 + drop_a2 (to 93.0), swappable via act3_cast/cast/motion_sources.json;
  QA c15 feet 0.09/0.56/0.93 cm (Jade fixed from 3.02), pops: Charlie FAIL = engine glide launch 88.29 (left), Jade/Max WARN; Max hand on strat,
  plug 0.9 cm, plays from 89.40; smooth = default (native_main # (smooth)). Stills c_a2/c_a1/c_fh_s/c_fh_o queued (first-half identity TODO: me).
- 18:54 CAST stills c_a2 (stale configs?): blocking matches master; Jade VISIBLE in LZ insert k49/k55 (should hide 89.284-90.105) -> verify in final render. Sheet bakeoff/act3_cast/out/cmp_a2/sheet.png
- 19:13 W done (native_drop_a2_world.md): export world_a2 88.0667-94.2; native cams A2/LZ/A3/A4/A5 (parity <=0.017 u), Room A all shots
  (<=1e-4 u), bursts exact, globals native, cull rule native (0 misses), stele blank, carve uniforms driven, sunbeam cone ported (k8beam).
  World dE vs master: A2 4.21/2.72, LZ 2.24/2.34, A3 1.73/1.70, A4 close 6.13, A4 pull 2.91/2.33 (mean 2.92); vs engine refs mean 2.57.
  Render: REUSE=bhv2 ./render_act3.sh <tag> (DROP_PARTS default world:0:50 world_a2:0:148 = 81.4-92.967, 348 frames).
- 19:16 FX done (native_drop_a2_fx.md): beam/glows/cable/wave/canopy+strings/firefly native (drop_fx_bhv.gd, dropfx_w.gd), state parity
  <=1.2e-3 u vs engine dump fx_a2; FX-region dE vs master improved in 11/12 frames (A3 beam 8.5 -> 4.9). Needs --native_map ...a2.json,...a2_fx.json.
- 19:21 JADE done (native_drop_a2_jade.md): jade_down.glb (hair down from the earlier hair-down scan, 3 spring chains, bones identical),
  pencil.glb (blue/rainbow, pink-orange/graphite), playthru prop/hand_prop.gd grip layer; pink right / blue left for the whole drop;
  QA skin-into-pencil 4.9/4.5 mm (fused fingers), wrap >=328 deg, wrist flex -13..19 deg. Open for Jade: hand assignment, pencil size (x2 rec).
- 19:22 integration render REUSE=bhv2 ./render_act3.sh drop3 started (waits on GPU lock behind the motion agent); identity stills d3fhS/d3fhO queued; page draft out/drop3/index_drop3_draft.html (4 open cards: drop_rest, pencil_hand, pencil_size, hair_down; 6 drop2 cards in Decided).
- 19:45 render drop3 done (1346 s, 0 script/shader errors) + assembled (out/drop3/review/*). First-half identity: stills k30/100/140
  smooth vs --drop_heroes oracle: max diff 0 (frames AND masks). BUG found: Jade visible in the LZ insert. Cause: native_main set
  S.visible = t>=DROP_T0 AFTER pose_at (overwrote the config "hidden" windows). Fixed (# (drop3) in native_main.gd); re-render of the
  world_a2 part as drop3b running (k150-199 reused from drop3).
- 20:06 drop3b (world_a2 part re-rendered with the visibility fix; 0 errors): Jade hidden in the LZ insert (k237-260), all other frames
  identical to drop3 except +-1 grain level. Final: out/drop3b/review/drop3b_godot_81.400-94.204_540p.mp4 + drop3b_master_vs_godot_81.400-94.204.mp4.
  World dE vs master (every 3rd frame, band masked; out/drop3/metrics_per_shot.txt): A1 3.12 | A1F 2.05 | A2 3.31 | LZ 2.47 | A3 1.74 |
  A4 close 6.30 | A4 pull 3.05 | all 2.84 (full-frame 4.85).
- 20:06 PAGE docs/pages/godot_drop_local = drop3-2026-12-02 (abswitch, ?v= cache-busters, version label): open cards drop_rest (whole drop,
  3 versions master / Godot / side by side), pencil_hand, pencil_size, hair_down; the six drop2 answers in the folded Decided section.
  Media hard links (gitignored): engine_drop3.mp4, godot_drop3.mp4, sbs_drop3.mp4 + 3 jpg sheets. drop2 page backed up at out/drop3/index_drop2_backup.html.
