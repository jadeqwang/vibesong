# mc_wings_p13: (A) Charlie P13 default hatless hair + cleanup, (B) Max+Charlie jacket/shirt wings fix, engine v6, 2026-11-27
Brief: A then B (both touch charlie.glb). P13 default both runtimes (curls/T1-T3 selectable); fix ear edge/ear tops, quiff spikes,
forehead fleck, Godot tone (photo dark brown), cheek speckle repaint. $0 pref, fal cap $2. B: cfg "wings" for max/charlie, re-export,
bake_anims.sh max charlie, backups *.pre_wings_mc.bak, copy only max/charlie to engine assets. QA strands ~0, qa3.sh strap rows, guitar QA.
Engine --gltf v6 (v5 kept), show+trio, page default + before/after, P13 note in trim section. Godot P13 default + glbs. No publish/commit.
## Log
- start
- coordinator added C (after A/B, before final v6 render): strap "flapping loosely behind them" (--strap v2) -> check back/free spans
  per-frame for jitter/swing in cast_gltf_strap.js; fix (body-space temporal smoothing, taut free span, no independent swing),
  QA row strap jitter/velocity rel. torso, before/after back-view clips on page.
- A work dir: scratchpad m/ (zm.sh blend tag scale views; CEN env; ear.py/ear2.py/cheek.py analysis). Ear: skin to z~1.445 (r .095),
  above 1.45-1.475 dark junk r .11 (hidden).
- A code (hair_hatless.py, backup .pre_p13c.bak; cfg .pre_p13c.bak): P13 VAR += edge_clean (erode peninsulas + smooth open edge on
  sides/back), island_min 600, ear_tuck [1.425,1.452,.75] (ear-top verts copied into shell, protrusion fades -> rounded, no elf tip),
  side_hl (smooth painted hairline sides/back instead of ragged cover edge) + shell_cuts 3, cut raised round the ear, front_notuck
  (fringe tips not tucked -> forehead fleck gone), cheekfix box (repaint speckled cheek; relax option off: made a ridge),
  spike + tip_blunt (quiff tips), gain [.55,.42,.40] + hair_rgb [36,27,22] (darker, photo dark brown). Previews m/a1..b3.
- B: rig.py wings += med_x (no arm verts medial of shoulder-med_x), upleg_zmax (no leg weights high on back). Tests m/w/run.sh
  (clip-based strands on walkreal_song): base max 99 (82 jacket) / charlie 34; mx3 (med_x .04) 19 (2 jacket, 17 crotch pre-existing);
  charlie needs plane_in .035 (arm_r_up .065 too wide) ch3 37 -> testing ch4/ch5 (upleg_zmax, apex .07).
- B tuned (clip strands): max mx5 {"apex_dz":0.07,"smooth_extra":40,"med_x":0.04,"upleg_zmax":1.0} jacket 99->0 (17 crotch
  LeftUpLeg/RightUpLeg edges remain, pre-existing, not jacket); charlie ch6 {"apex_dz":0.09,"smooth_extra":50,"plane_in":0.035,
  "med_x":0.045,"upleg_zmax":1.0} 34->1. A: b3 accepted (tip_blunt [1.525,.0008,60]); A export running (charlie.glb.pre_p13c.bak).
- 18:35 A EXPORTED standalone (hair_hatless.py -> charlie.glb; only hair_hatless_P13 node differs, glbhash). Godot check (out/trim/P13c/x):
  ear ok, but repainted skin = PALE patch (hair material default specular 0.5/rough .85 vs body spec 0/rough 1) and tone barely darker.
  -> shell_matte: shell faces get 2nd material <node>_skin (spec 0, rough 1), hair spec .25 rough .8; gain [.45,.33,.30].
- Godot hero.gd: default --hair P13, `--hair curls` = old node (backup hero.gd.pre_p13def.bak). Engine: cast_gltf.js V6 (max_w/charlie_w,
  else = v5), cast_gltf_guitar.js default hairlen P13 for gltf=v6, hairlen=curls (backups out/dev/mc_wings/*.pre_mc.bak).
- B EXPORT running: cfg max/charlie "wings" set (backups cfg/*.pre_wings_mc.bak, rig.py.pre_wings_mc.bak, characters/*.pre_wings_mc.bak,
  _work/*/rig.pre_wings_mc.blend); rig.py full (charlie incl. hair with the shell_matte change). logs _work/<h>/rig_wings_mc.log
- C: guitar_qa.py += strap_jitter_ms2 / strap_vel_ms (torso-local, normal to strap; backup out/dev/mc_wings/guitar_qa.py.pre_jitter.bak).
  sf6 (v5 strap v2): Max jitter med 60 m/s2 p95 174 FAIL, vel p95 1.8 m/s; Charlie 4/10 PASS. Max cause: helix exit sample count
  jumps (strap length 1.16-1.44 m, 16 cm frame-to-frame) at the right-flank/back corner + castOuter returned the winning sample (lateral jumps).
  Fix in cast_gltf_strap.js (backup out/dev/mc_wings/cast_gltf_strap.js.pre_jitter.bak): continuous envelope castOuter on the ray,
  continuous front/exit tangent points. QA sj1 running (GV=v5 qa3.sh sj1 "&strap=v2"); scratch analyser m/qa/jit.py.
- 18:50 B EXPORTED: max.glb / charlie.glb (rig.py full; charlie incl. P13c+shell_matte). clip strands max 17 (0 jacket; 17 = crotch
  pre-existing) / charlie 1; skeleton+IBMs identical (walkreal clips reused for v6). bake_anims.sh max charlie done (old in
  anim/_bak_pre_wings_mc/). Engine assets max_w.glb, charlie_w.glb + MANIFEST lines.
- C sj2 (fixed-azimuth helix exit): Max still FAIL at right-flank corner (samples 44-48); cause guess: helix rays hit the strumming arm's
  shoulder-weighted skin -> castOuter coreOnly (Hips/Spine*) for the helix. QA sj3 running.
- Godot pale patch cause #2: diffused skin seeds only the brightest seam texels -> skin_seed_min 80 + skin_gain .94 (gtest c1 OK,
  scratch m/gtest.sh swaps a body+P13 test glb into characters/charlie.glb and RESTORES; real copy also = engine charlie_w.glb md5 446caf..).
  hair gain -> [.40,.29,.26] (Godot hair median 56,47,40 -> 47,39,35 at .45). 19:10 final hair re-export running (standalone
  hair_hatless.py on the wings rig.blend; log _work/charlie/hair_p13c_export.log). THEN: copy to engine charlie_w.glb + MANIFEST, bake_anims charlie.
- C: sj3 (coreOnly helix) WORSE (penetration) -> reverted. Debug (tools/gltf_cast/_strapdbg.mjs, scratch): construction path R0 is
  smooth; the jumps come from push-out of the FREE span (loose shirt hem flips sdf sign). Fix: push-out + ribbon lift only on the
  body-contact part (front tangent .. back exit +-2 cm). QA sj4 running.
- 19:20 FINAL charlie.glb (P13c gain .40/.29/.26, skin seeds) exported; engine charlie_w.glb updated + MANIFEST; charlie anims rebaked.
- C sj5 (1 lift pass, LIFT_MAX 1.2 cm): Max jitter med 60->9.6 p95 174->25 m/s2, vel p95 1.8->0.26, length steady 1.10-1.16 (was
  1.16-1.44) BUT strap_pen 1.2-2 cm FAIL at the right-back flank edges (samples 46-48) -> sj6 LIFT_MAX 2.2 cm running.
- stills script out/dev/mc_wings/cu.sh OUT GV HERO [q]; v5 before stills running -> out/dev/mc_wings/stills/v5_{max,charlie}.

## STATE @ ~19:45 (restart checkpoint) -- read this first when resuming
DONE (on disk):
- A: hair_hatless.py P13c (see above) -> bakeoff/common/characters/charlie.glb FINAL (19:06, md5 1380044e73f7..; = engine
  assets/cast_gltf/charlie_w.glb). Godot default --hair P13 (hero.gd), engine v6 default hairlen P13 (cast_gltf_guitar.js).
  Godot check gtest c1 (scratch m/g_c1.png): pale patch gone, ear tips rounded, edge smooth, darker hair. Not yet: Godot stills of the
  FINAL glb (bakeoff/godot/out/trim/P13c/ has only intermediate x/ y/).
- B: cfg/max.json + cfg/charlie.json "wings" set; rig.py += med_x, upleg_zmax; max.glb (18:39) + charlie.glb exported; anims rebaked;
  engine assets max_w.glb / charlie_w.glb + MANIFEST; cast_gltf.js ?gltf=v6 = v5 + max_w/charlie_w. Clip strands max 17 (0 jacket,
  17 crotch pre-existing) / charlie 1.
  !! PROBLEM found in engine close-ups (out/dev/mc_wings/stills/v6_max/sheet_B.png vs v5_max): Max's back-left armpit now shows a
  flat BLUE fill_cuts patch flap sticking out (+ spike at the slit apex) when the arm is forward (guitar). Strand metric does not see it.
  Testing lower apex: scratch m/w/run.sh max mx6 (apex .03) / mx7 (apex 0.0) running. NEXT: copy a test glb over engine
  assets/cast_gltf/max_w.glb (backup of current = scratch m/w/max_w_B1.glb), render T=84.75,83.9 cu.sh B view, compare; if no apex
  value avoids the flap, consider fill per side without bridging / weights of patch verts, or ship v6 Max = old max.glb (v5) and
  wings only for Charlie (check Charlie close-ups v6_charlie vs v5_charlie too -- not yet read). Then re-export max (rig.py) +
  bake_anims.sh max + copy max_w.glb + MANIFEST.
- C (strap, cast_gltf_strap.js; backup out/dev/mc_wings/cast_gltf_strap.js.pre_jitter.bak): continuous castOuter envelope,
  continuous front tangent, fixed-azimuth helix exit (EXIT_DPSI .35), push-out only on body-contact part (onBody), ribbon EDGE
  conforming (EDGE_MAX 3 cm, blurred) instead of whole-row lift. strapDbg extras (psiB.., R0, R1, lift) still in code (debug only;
  H.strapDbg.lift no longer written). QA history (engine/out/dev/guitar_nat/qa/sjN.json, Max): sf6 jitter med 60/p95 174 m/s2 FAIL;
  sj5 (1 lift pass cap 1.2cm) 9.6/25 WARN but pen 2 cm FAIL; sj6 (cap 2.2) worse; sj7 (edge conform) RUNNING
  (GV=v5 tools/gltf_cast/qa3.sh sj7 "&strap=v2"). Charlie always PASS (jitter ~1). guitar_qa.py has the new rows
  strap_jitter_ms2 / strap_vel_ms (backup out/dev/mc_wings/guitar_qa.py.pre_jitter.bak).
  Debug tool (temp): engine/tools/gltf_cast/_strapdbg.mjs (delete when done); analyser scratch m/qa/jit.py.
TODO after B/C settle: full engine QA (GV=v6 tools/gltf_cast/qa.sh mw1 "&strap=v2" and qa3.sh mw1 "&strap=v2"; compare vs v5 sf6/wg1),
  final stills v5 vs v6 (cu.sh, L/R/B, both heroes; strap back-view clips before/after via out/dev/strap_fix/scripts/shouldervid.sh
  style), render GV=v6 tools/gltf_cast/render.sh mw1 "--strap v2" "&strap=v2", Godot stills of final charlie (shots.sh head cams,
  out/trim/P13c/), page: docs/pages/bakeoff_engine_local new VER eg10 additively (copy pattern of out/dev/strap_fix/page_patch.py):
  default button egltf7 "engine + glTF v6", sections wings before/after + strap flutter before/after + P13 default note in "Charlie hair
  trims" (trim_section.html). Also bakeoff_local trim section note. README.txt note in characters/. Delete _strapdbg.mjs.
- 19:50 C DONE (code): sj7 (edge conform) Max jitter med 2.1 / p95 12.7 m/s2 (WARN, was 60/174 FAIL), vel p95 0.20 m/s PASS (was 1.8),
  shoulder gap 4 mm, rest gap 4-5 mm, pen p95 9 mm WARN (= before); Charlie all PASS. Keep this strap code.
- 20:05 B Max flap FIXED by apex_dz .03 (cfg/max.json; tested apex 0/.03/.07 at 84.75 back view: .03 = no flap, scratch m/mb2.png).
  characters/max.glb = scratch mx6.glb (same rig.py, cfg now identical), _work/max/rig.blend + rig_log.json from it; engine max_w.glb
  + MANIFEST updated; bake_anims.sh max done. Clip strands max 19 (2 jacket, 17 crotch pre-existing) / charlie 1.
  Charlie v5 vs v6 close-ups (stills/v{5,6}_charlie sheet_R): no flap, similar (black tee hides the armpit).
  !! out/dev/mc_wings/stills/v6_max was rendered with the apex .07 glb -> RE-RENDER: out/dev/mc_wings/cu.sh <abs>/stills/v6_max v6 max "&strap=v2"
  (and v5_* for a same-strap-code before set if wanted: v5 stills were made with an intermediate strap version).
## NEXT (clean resume point; all assets final): 1) re-render v6_max stills; 2) full QA: cd engine; GV=v6 tools/gltf_cast/qa.sh mw1 "&strap=v2";
  GV=v6 tools/gltf_cast/qa3.sh mw1 "&strap=v2" (strap rows incl. jitter; compare with sf6 = old strap, sj7 = new strap on v5);
  3) render GV=v6 tools/gltf_cast/render.sh mw1 "--strap v2" "&strap=v2" (show+trio) + strap back-view clips before/after
  (out/dev/strap_fix/scripts/shouldervid.sh pattern, back camera); 4) Godot head stills of final charlie (bakeoff/godot/shots.sh
  out/trim/P13c/final 85.1 head:charlie:{q34,side,back,front}:0.7) + a body back still for wings; 5) page eg10 (additive patch like
  out/dev/strap_fix/page_patch.py; new default button egltf7, sections: wings before/after, strap flutter before/after + QA rows,
  P13 now default in "Charlie hair trims" (trim_section.html of both pages)); 6) characters/README.txt note; delete
  engine/tools/gltf_cast/_strapdbg.mjs and the strapDbg extras (psiB/R0/R1) if wanted. Nothing committed/published; fal $0.
## Resume run (fresh agent, renders/QA/page only)
- 21:02 1) DONE v6_max stills re-rendered (apex .03 glb): out/dev/mc_wings/stills/v6_max (old apex .07 set moved to v6_max_apex07). Back view: no flap/spike any more (apex .07 had a blue fin + spike); armpit still shows a plain light-blue unstriped crumpled fill patch (visible at 84.3-85.15 in sheet_B) -- better than v5 (tan skin strands) but not invisible. Not a regression; left as is.
- 21:05 2) DONE full QA v6 (+strap v2): out/dev/engine_gltf/qa/mw1.md (vs wg1 = v5 old strap) and out/dev/guitar_nat/qa/mw1.md (vs sf6 old strap, sj7 new strap on v5).
  Status changes v5->v6: Max strap_rest_gap WARN(sf6)->PASS 4 mm; Max strap_jitter p95 12.7 (sj7 WARN)->2.75 m/s2 PASS (med 1.35); strap_vel p95 .20->.10 PASS;
  Max strap_pen still WARN (p95 9 mm, 27% frames); Charlie guitar-vs-torso WARN 4.3 cm->PASS 2.7 cm; NEW WARN Max torso_gap_m (max 5.1 cm, 1 frame @86.033 = 0.7%).
  mesh (h) strands: max 117->35, charlie 104->70 (wg1->mw1; both still WARN). Charlie detached pts 22->30 (summary 'a geometry' FAIL in both; shoulders/upleg).
  Unchanged: feet Charlie FAIL 6.93 cm slide (known recal issue), Charlie RightWrist 95.7 WARN, strum_gap WARN both. Max mech_hand_period_cv .03->.32 (PASS <.5).
- 21:11 3a) DONE render GV=v6 mw1 --strap v2: out/dev/engine_gltf/clips/{show,trio}_mw1.mp4 (151 frames). Looked at frames: OK overall; NOTE Charlie's P13c hair in the trio cam at 85.15 reads as a smooth black cap/helmet with a brim-like quiff (v5 curls read as hair) -- visual impression only, asset unchanged.
- 21:18 3b) back-view clips: out/dev/mc_wings/backvid.sh -> bv/{max,charlie}_after.mp4 (v6, strap v2). Rendering 'before' (v5 + pre-jitter strap): TEMPORARILY swapping src/core/heromodels/cast_gltf_strap.js with cast_gltf_strap.js.pre_jitter.bak; final code saved at out/dev/mc_wings/cast_gltf_strap.js.final -- IF INTERRUPTED, RESTORE: cp out/dev/mc_wings/cast_gltf_strap.js.final src/core/heromodels/cast_gltf_strap.js
- 21:23 3b) before clips done; strap code RESTORED (md5 8499e6b46374)
- 21:23 3) DONE. Looked at clips: Max back view before = strap end kinks/twists frame to frame near the guitar (82.7-83.0 s), after = steady; Charlie both fine. Page images: out/dev/mc_wings/page/{wings_ba_max,wings_ba_charlie,strap_flutter_max}.jpg (Charlie wings change not visible: black tee).
- 21:24 4) DONE Godot stills bakeoff/godot/out/trim/P13c/final (head front/q34/side/back 0.7 + body back 2.4 for charlie and max at 85.1; sheets sheet_head.png, sheet_back.png). P13c reads as hair in Godot close-ups; small pale skin patch at the temple/ear edge in q34/side; tee collar edge at the nape looks jagged in back view; Godot strap is the old dark strap (no port, expected).
- 21:26 5) DONE page VER 2026-11-27eg10 (docs/pages/bakeoff_engine_local/index.html, backup index.html.pre_2026-11-27eg10.bak; patch script out/dev/mc_wings/page_patch.py): default button egltf7 'engine + glTF v6', v6 section (wings stills, strap flutter strip + back-view abswitch stage + QA rows, Godot back still), P13-default note + Godot P13c head sheet in 'Charlie hair trims' on both pages (index.html + trim_section.html; bakeoff_local backups *.pre_2026-11-27eg10.bak). Headless check: no JS errors, all videos/images load.
- 21:27 6) DONE README note (bakeoff/common/characters/README.txt, v6 entry). Deleted engine/tools/gltf_cast/_strapdbg.mjs; removed the 3 write-only H.strapDbg lines from cast_gltf_strap.js (backup out/dev/mc_wings/cast_gltf_strap.js.pre_dbgclean.bak); re-ran qa3 as mw1x: strap/torso rows IDENTICAL to mw1. (out/dev/strap_fix/scripts/dbg.mjs is an old dev script that read strapDbg; left in place.) ALL v6 ITEMS DONE; nothing committed.
