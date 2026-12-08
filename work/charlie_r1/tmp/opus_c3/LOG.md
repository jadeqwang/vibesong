# opus_c3 LOG (Charlie, Opus lead after Astra ac18)
- 2026-12-08 start. Read ASTRA_BODY_REPORT.md, viewed ac_jade_sheet.jpg.
  First look gaps: profile cap high + back curls bushy/dark (head tag); 3/4 hem low; front soles square; high shoulders flat; reach_fwd sleeve proxy.
  Next: trace ac18 build chain (ac18_finish.py etc.) for reuse.
- Own look (crops in tmp/look_*): candidate tags
  * oc_hem: tee hem ragged with side flares/slits (front, 3/4) vs drawing's clean knit band; 3/4 hem 6px low
  * oc_chest: horizontal darker band across tee chest (texture seam) in front/3/4 — not in drawing
  * oc_shoulder: square "pad" shoulder corners vs drawing's sloped trapezius (careful: collar/head gate)
  * oc_boots: back heel block stepped/blocky with lighter patch; front sole reads as flat slab
  * oc_head (separate): profile/back cap back edge sits high -> big bushy dark hair mass; tilt cap so back drops; lighten/trim back curls
- Tooling copied from astra_body (scripts, male/ dock/ patch/ ac_jolt/, build/ac18*). rend_oc.sh = my render wrapper; verified pixel-exact reproduction of r_ac18 (+ id). build/oc_views_template.json = ac18 views + hid_ pass (cap tinted blue).
- Tee chest band: in albedo, BUT drawing has a similar under-chest dip (row 340 L 24.6 vs model 26.5 at 350). Not a gap -> dropped oc_chest.
- Hem lobes (scripts/oc_hem.py, h1-h6): tiny gains, front centre drops 501->499; parked.
- NEW gap: profile tee back edge +11px (rows 440-480) vs drawing; 3/4 right edge +9. Tee lower back hangs 3.5-4cm off body above seat (bind). Jeans seat tight to body (can't move w/o body).
  scripts/oc_lumbar.py variants l1 (2cm) l2 (3cm) rendering.
- oc_lumbar l2 (3cm max, clamp 1cm): profile tee back edge r440 188->179 (draw 176), r460 191->183 (180), r480 195->192 (181, butt-clamped); 3q right edge r460 251->246 (242). Front/back identical. Candidate tag A = l2.
- Seen: dark blotches on denim side (profile/3q thigh) not in drawing -> investigate oc_denim.
- denim blotches: metrics (oc_denimmeas.py) match drawing -> dropped.
- oc_shoulder: tee floats 1.5-2.5cm over shoulder tops (x .10-.18). scripts/oc_shoulder.py s1(10mm) s2(16mm) rendering. Cap c1/c2 (3/5 deg) rendering.
- cap rigid tilt c1/c2: rear edge good (prof 132->144, draw 146) but crown drops 5-9px and back curls poke through rim. -> scripts/oc_cap2.py rear-band droop (z<-.03 only) + hair tuck (|az|>110deg) d1 2cm d2 3cm rendering.
- shoulders s2: right direction but lumpy (bin clamp). s3/s4 = Laplacian-smoothed displacement. Boots: heel 0.68x forefoot width -> scripts/oc_heel.py b1 (x1.18) b2 (x1.30) rendering.
- HEAD candidate d2 (oc_cap2.py 0.03 -0.03 -0.14): prof rear-low 132->144 (146), back 128->146 (144), back hair area 7524->6130 (5535), crown top unchanged, front ~identical. Needs portrait face-pixel proof.
- BODY candidate s4 (oc_shoulder.py 0.022 .15 .04 .005 120): smooth; front +-75 239->243 (draw 249/247), back span 199->197 (192).
- heel widen b1/b2: boot IoU/area worse in front/back -> dropped. NEW: sole too dark all views (dark_sole back .35 vs .07). Try sole-band texture retune.
- BODY candidate k1 (oc_sole.py 1.43 1.31 1.23): dark_sole F .219->.190 (.178) 3q .166->.131 (.135) P .142->.089 (.108) B .350->.083 (.072); IoU/area unchanged.
- built oc01 (l2+s4+k3) / oc02 (+d2) via oc_build.sh; gates rendering (oc_gates.sh).
- 16:12 blind packets blind/reader{1,2} (seed 77123, key.json) out to 2 readers; Jolt ROM oc01 running (tmp/oc01_jolt.log); gates rendering.
- BLIND R1 (blind/results.json): reader2 FAILED identical control (chose B; 12/13 B votes). sole 8/8 cand; shoulder 4/6 (r1 3/3); lumbar 2/4 tie; cap 3/6 (profile 2/2 win, back 0/2 loss, 3q split).
  -> keep sole+shoulder. Round 2: cap d1 (2cm) + lumbar l1 (2cm) vs ac18, fresh readers (blind2/).
- 16:16 R2 (blind2/results.json, both controls PASS): cap d1 back 2/2 profile 2/2 3q same x2 -> KEEP; lumbar l1 1 win 1 loss 2 same -> DROP. Final oc01=s4+k3, oc02=oc01+d1 (oc_build.sh). oc_final.sh running.
- 16:26 FINAL gates: oc01/oc02 CELLS 39/39 + _m 39/39; oc01 vs ac18 0px above collar, 177 vs official bare; oc02 faceproof 0 face px (154972 cap/hair px). Jolt oc01 tee = ac18 except arms_down 243(244) up45 174(172) reach 200(202); ROM visible reach 43 (=ac18), up45 1px (ac18 0). Sheet oc_jade_sheet.jpg.
- 16:26 report written work/charlie_r1/OPUS_C3_REPORT.md; committing text.
