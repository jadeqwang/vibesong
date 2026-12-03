# native_stage: act-3 STAGE (107.15-110.41) + T1 syntax turn native in Godot (smooth band). Coordinator agent started 2026-12-03 08:35.
Brief: Jade approved verse 2 native ("carry on into the stage"); hats like the master (thrown 1.3x, spare 2x) also in verse 2.
Scope: stage 107.15-110.41 (card05 = master frames), then onward toward the battle to a clean section boundary. $0, no commits.
Deliverable: 540p clip + master-vs-Godot sbs + QA + page docs/pages/godot_drop_local stage-2026-12-03 (open cards only).

## 08:38 SURVEY (master full_v4.8b, frame-diff cuts; master frames bakeoff/godot_native/out/st/master/s0000-s0160.png 1080p,
  s = f - 3214, t = 107.1333 + s/30; s0000 == v2 master f0389 bit-exact; sheet out/st/master_sheet.jpg)
- s1-s2 (107.167, 107.2): VERSE 2 scene continues (Room B K shot, crossing), NO subtitle bar (bar ends at the 107.15 seam in the
  master; the "bar to 107.38" note does not show in v4.8b). No swirl (r5: v2.render, no bui).
- s3-s74 (107.233-109.600): CARD 05 full-frame paper video (v48 take) -> reuse master frames (incl. its burned subtitle).
- s75-s99 (109.633-110.433): THE BAND shot (battle.js BAND_CUT camera, front-on three-shot, coloured spots, dark stage), 舞台 type
  strokes from s79, subtitle 世界 是我的舞台. Stage section ends at the T1 cut.
- s100-s135 (110.467-111.633): T1 over-the-shoulder wide (T1_CUT 110.45): bug row left, party right, SYNTAX textbooks slam/topple,
  typing box `> let's dance` ENTER (2D UI top-left); subtitle 不用背语法 from s105 (110.667).
- s136-s159 (111.667-112.433): RAP_FACE front-on Jade (books around her, MANUAL/语法书), firefly flies in ~112.1 (s149-150 motion).
- s160 (112.467): RAP_FIRE cut (reverse from the bug side). => window END = s159 (clean camera cut; the firefly turn continues).
## 08:40 hats: v2_fx_bhv.gd CAP_FREE_K 1.3 (eased 0.1 s at throw/catch) + CAP2_K 2.0 (# (st)). Partial re-render v2f3 started
  (V2_PARTS world_v2a:22:48 world_v2b:126:185 over hard links of v2f2).
## 08:50 PLAN: window END = s159 (112.4333, the RAP_FIRE cut); fallback = stage only (s1-s99, to the T1 cut 110.45) if T1 isn't good.
  Common unit brief bakeoff/godot_native/out/st/COMMON_BRIEF.md. Units launched (background): W (native_stage_world.md: exports
  world_st 109.6333-112.4333 + s1-s2 tail, battle dump hooks, st_bhv cameras/look/spots/books, render_st.sh, parity, world dE),
  FX (native_stage_fx.md: bugs + glitch dance + firefly, spot cones/pools, glows), CAST (native_stage_cast.md: st_band / st_t1
  segments, playing poses, Jade typing/rap layers, QA, treadmill + dance-walk swap list), OVL (native_stage_ovl.md: subtitles, 舞台,
  battle UI typing box -> out/st/ovl). Me: v2f3 hats, st assembly (card s3-s74 from master), sbs, QA table, page stage-2026-12-03.
## 09:2x coordinator: Jade answered the motion page (decisions.md 2026-12-03): Jade Elated, Max Proud, Charlie hands-in-pockets walk + plain run;
  one locked heel strike per bar; dance-walks only stage + victory. motion-swap unit (motion_swap_act3.md) swaps drop + verse 2. Relayed to
  CAST: only st_* entries in motion_sources.json; interim route kept for our windows; use the swap recipe if it lands in time.
  NOTE: v2f3 (hats) is rendered with the PRE-swap verse-2 cast; when the swap unit re-renders verse 2, the hat change (v2_fx_bhv # (st)) rides along.
- v2f3 part world_v2a k23-48 done (0 errors; thrown cap 1.3x visible k41); Room B part running.
## 08:54 v2f3 DONE (hats, 655 s, 0 errors; k23-48 + k330-388 re-rendered, rest = v2f2 hard links) + assembled:
  bakeoff/godot_native/out/v2f3/review/v2f3_godot_94.200-107.133_540p.mp4 + v2f3_master_vs_godot_94.200-107.133.mp4 (389 fr).
  Spare cap 2x now matches the master's size (out/st/caps_b.jpg master | v2f2 | v2f3); thrown cap 1.3x (out/st/caps_a.jpg).
## 09:31 OVL DONE (native_stage_ovl.md): layer out/st/ovl o0001-2 (empty, = master: battle update blanks the v2 bar from 107.15) + o0075-o0159;
  舞台 strokes s75-s98, bars 世界/不用背语法 (switch s106), typing box s123-s141; no flash/fade, no 3D-anchored UI in window. Accuracy 0.18-0.26/255.
  Decision (mine): s80/s105 use the CLEAN mattes (the master's one-frame darker subtitle box under mblur is an engine glitch, not copied);
  master-matched versions kept in out/st/ovl/master_flicker. Comp: tools/v2_overlay_comp.py --stage (wired into tools/st_assemble.sh).
## 10:17 FX DONE (native_stage_fx.md): bugs (5 voxel rigs, idle/dance from ENTER 111.705, buggy checker flicker), firefly hop 111.87-112.22,
  checker floor (slope-scaled depth offset), spot cones/pools (replace export objs 138-143), Max eh rings 112.33. Parity: 0 vis mismatches,
  bugs <= 5e-5 u. FX-region dE band 11.5-12.0 (w/o 13-14.6), T1 4.5-5.0 (7.8-21.6), face 13.9-16.2 (15.7-48.7). Auto-enabled (# (st)).
  v2_fx_bhv V2_END 107.22. Open (W/look): band pools read stronger at feet (Charlie rose); T1 checker front-left patch hidden by Godot floor.
  .gitignore += fx_st.
## 10:56 W DONE (native_stage_world.md): exports world_st (109.6333-112.4333) + world_v2c (s1-s2), st_bhv.gd/st_w.gd, render_st.sh,
  parity cams 7.4e-7 u, spots 7e-7, books pos exact; fixes: native SpotLight3D (spots were mapped to sun/fill), look_k8 bloomAmt, render_st set -e.
  Full world render stw1 (87 fr, 0 err): world dE s1-2 4.92 | band 9.94 | T1 3.87 | face 3.08 | all 5.42.
- my look at out/st/cmp_stw1.jpg (master | stw1, s80/s120/s150): BAND: pink + teal cones read as a heavy haze over the left column / Max, pools
  saturated discs (master: faint shafts); hot white highlight on Charlie's acoustic. T1: heroes look washed-out grey vs master's coloured figures
  (and master's Jade glow missing). FACE fine. -> LOOK unit launched (native_stage_look.md).
## 11:08 CAST DONE (native_stage_cast.md): segs st_band (109.6, dump 109.625-110.442) + st_t1 (110.45-112.5), v2_roomB to 107.2.
  Charlie acoustic front + held A5 + 8th strokes in band, on his back from 110.45; Max strums 8ths (static chord), rests hand from 110.45;
  Jade pink-pencil mic at lips (band + face from 112.005). QA st3: feet slide <=0.1 cm, sink -0.3, hover 2.2; pops Charlie toe 7.8 cm 112.29
  (glide to firefly, VISIBLE), Max forearm 5.5 cm 110.25 (strum); strums 5-9.5 cm, frets 8.1/11.1 cm; pencil grip rigid 3.0/3.2 cm;
  Charlie acoustic-vs-torso capsule FAIL 8.4 cm (no clipping in stills). Regression: drop/verse-2 unchanged after playthru feet_ik.ref_range
  + instrument place_solve_times fix (relayed to coordinator for the swap unit). Treadmill: no walking in window; Charlie hop-in-place
  110.48-112.04 (291 spm, both feet) + 1.04 m airborne GLIDE 112.04-112.33. No groove layer yet (swap list in tools/st_cast.py).
## 11:20 HANDBACK FORCED before the integration render. LOOK unit (native_stage_look.md) still running (band cones/pools haze, Charlie
  guitar highlight, T1 grey heroes). NEXT: after LOOK -> ./render_st.sh st1 (full, all units) -> tools/st_assemble.sh st1 v2f3 -> QA
  (tools/st_metrics.py world dE per shot, CAST qa st3 numbers) -> page godot_drop_local stage-2026-12-03 (cards: stage_look, + v2 hats folded).
## 11:21 RESUMED (coordinator: finish Next list; race-free cast). make_cast.py (st): MOTION_SOURCES env. Built frozen stage cast
  bakeoff/act3_cast/cast_st1 (MOTION_SOURCES=cast_cur/motion_sources.json = pre-swap; segments drop_a1..v2_roomB + st_band + st_t1).
  Render plan: world_st part --smooth_cast ../act3_cast/cast_st1; world_v2c (s1-s2) --smooth_cast ../act3_cast/cast_cur (= v2f3's cast). Waiting on LOOK.
## 12:12 coordinator: swap unit done (cast_ms2 = live sources). Keep frozen cast_st1 for this review; report on a stage-only ref range.
  Jade rule: "if the godot version is better, go with the better one": parity = guide; better-than-master kept + flagged on the page. Relayed to LOOK.
## 12:17 LOOK DONE (native_stage_look.md): blended objects (cones/pools) were drawn after the LookPass in Godot -> now graded (u_fxlook),
  FX mask layer fix (heroes kept their colour under cones); band world dE vs master 4.05 -> 3.16, T1 2.33, face 2.27 (same mask). Acoustic hot stripe
  = cast pose, not look. Regression: drop world 0.02 / verse-2 0.03 mean; drop heroes 0.82 (additive FX over heroes no longer cut the mask = engine).
  Sheet out/st_look/before_after.jpg. Starting integration render st1 (world_st with cast_st1, world_v2c with cast_cur).
## 12:35 st1 RENDER (546 s world_st with cast_st1 + 318 s world_v2c with cast_cur; 0 errors) + ASSEMBLED (tools/st_assemble.sh st1 v2f3):
  out/st1/review/st1_godot_107.167-112.433_540p.mp4, st1_master_vs_godot_107.167-112.433.mp4, engine_107.167-112.433_540p.mp4 (159 fr each),
  st1_godot_94.200-112.433_540p.mp4 (548 fr, verse 2 v2f3 + stage). World dE (tools/st_metrics.py, every frame, out/st1/metrics.txt):
  v2K 4.00 | band 3.22 | t1 2.37 | face 2.02 | all 2.56. Sheet out/st1/cmp_sheet.jpg, out/st/cmp_st1.jpg.
- STAGE-ONLY REF RANGE test (st_cast.py ST_REF=stage -> feet_ik.ref_range [109.6, 1e9]; headless dumps 109.633-112.433):
  pre-swap vs swap sources: p99 0.07-0.09 cm (max single frames Charlie 4.7 / Jade 1.9 / Max 0.02 cm; guitar_charlie 1.2 cm = instrument
  solve_range still spans the earlier clips); stage-ref vs cast_st1 (both pre): <= 0.22 cm -> adopting it doesn't change this review.
  => yes: ref_range [109.6, end] makes stage feet independent of earlier swaps (bulk); also pin the instrument solve to stage times for full independence.
## 12:36 PAGE docs/pages/godot_drop_local = stage-2026-12-03 (abswitch, ?v= busters, version label; JS node --check OK; not opened in a browser).
  Open cards: stage_look (master / Godot st1 / sbs + 6 jumps + speed; verse2->stage run-on clip; note verse 2 changes with the swap) and
  stage_groove (rec: subtle on-beat hip dip + nod). Folded: verse2 answers (hats applied), motion-page answers, drop2/3, defaults (no subtitle
  s1-s2 = master; faint graded cones; acoustic front on stage). Differs-from-master-better: clean subtitle box at s80/s105.
  Media hard links (gitignored): engine_st.mp4, godot_st1.mp4, sbs_st1.mp4, godot_v2st1.mp4. Backup of verse2 page: bakeoff/godot_native/out/st/index_verse2_backup.html.
