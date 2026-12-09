# guitar_fable (Fable) - Max guitar arm pose, tags xmgf*
Brief: coordinator 2026-12-08. Base build/xmc90.glb. Targets: strum forearm ACROSS top of lower bout, hand over strings near bridge
pickups with small pick; fretting hand curled chord, thumb as drawn, elbow low/in; guitar centre 5.3% fig-h above hem, bottom 6% below,
check scale; strap flat navy webbing on shoulder + Rapier settle (neck held), nothing inside cloth. Head proof audit/scored.json 39/39
masked+unmasked. Judges absolute vs body_guitar.png both orders. Report via SendMessage with drawing | newest sheet.
Rules: own folder, copies of Opus scripts (guitar/xmg_*.py copied here 12-08), renders via tools/collab/gpu_yield.sh + godot_xmc, commit text only.

## Log
- 12-08 setup: copied guitar/*.py, phys/xmg_phys.mjs; dl_tex + node_modules symlinked (read-only use).
## RESUME
- next: pick drawing features (front + q34), fit placement with free scale, re-solve arms.
- 12-08 fit: xmgf_fit.py (front abs + q34 relative, free scale) -> drawing guitar = 0.903 x ours, yaw 17.8, elev 26.0, C x +22 mm (toward his left);
  scale carried in place json ('scale', xmg_place.T_of scaled, R_of pure). pf1.json = fit, y -25 mm (compromise absolute vs hem-relative), setz 2.5 mm.
- xmgf_solve.py (new residuals on copied xmg_solve pieces): strum elbow target from drawing (-0.255,1.058,-0.04), pick at middle pickup (u -0.005,
  string 4), hand dir (0.6,-0.78,-0.15) w40, forearm rests on body edge; fretting: Am shape +1 fret, knuckle row || neck, fingers square-on,
  knuckles (b -0.035, f 0.048), wrist below neck (b -0.09, f -0.01), thumb u 0.48 ang 88, left twist cap 65.
  pf1_h.json = current best by CPU view (xmgf_view.py POSE OUT [hands=1]: drawing | CPU at drawing scale).
## RESUME
- next: finalize + strap + append pf1_h -> build/xmgf1.glb, Godot render (audit shots copied from audit/xmg_body_guitar.json with new pose), iterate.
- 12-08 xmgf1 (pf1_h on xmc90): first Godot render - strum arm/hand and guitar placement read like the drawing; left cuff tore + elbow skin poked out.
- xmgf_sleeve.py -> build/xmc90s.glb = xmc90 + sleeve-slab shirt weights (xmc91 rule) + arm skin hidden under the sleeve to 3.5 cm before the
  cuff end (arm-axis coordinate). Rest pose identical. Elbow skin poke gone (audit/xmgf2_elb.jpg). ALL later builds use XMG_BUILD=build/xmc90s.glb.
- xmgf2 = pf1_h on xmc90s (design strap, S-curve on chest -> needs Rapier settled chain).
- tools: xmgf_build.sh TAG POSE [strap=npy]; xmgf_shots.py TAG (hand/arm close-ups); render.sh TAG GLB SHOTS; audit/sheet.py DIR OUT cols names.
## RESUME
- next: Rapier strap (physin CHAIN_STEP=2 SEGM=.002, phys PIN=1 CELL_ROUND=.006, K scan), settled chain -> strap, then full renders, head proof, judges.
- xmgf3: Rapier (phys/in_xmgf2.json, PIN=1 CELL_ROUND=.006 SEGM=.002, 81-pt chain): K 1.0/.98/.96/.94/.93/.925/.92 -> origin 76/57/36/16/7.2/4.4/3.0 mm;
  chosen K=0.925 (rest 1.043 m): origin 4.4 mm, headstock 2.5 mm, roll 4.9 deg, 0 mm/s; chain centre >= 2.7 mm off real cloth, 0 inside.
  Rendered strap = settled chain (xmgf_chain.py -> build/xmgf3_chain.npy), ribbon min 3.5 mm off clothes, 0 inside. Strap now straight/taut.
- xmc90s also hides always-covered armpit/shoulder skin (108 tris; skin poked through the shirt fold at the left armpit, also in xmg5).
- xmgf4 = xmgf3 + strap end tabs (34 mm, last 7.5 cm) + slide buckle (GuitarBuckle, 120 verts) as drawn. CURRENT CANDIDATE (pose pf1_h.json).
## RESUME
- next: head proof (audit/scored.json masked+unmasked) on xmgf4, A-pose diff xmc90 vs xmc90s, judges (absolute vs body_guitar.png, both orders), sheet, commit text, SendMessage.

## Checkpoint (after xmgf7/8/9 builds)
- Strum hand regression in xmgf6 fixed: solver `pinch_w` (default 2.0) and `tip_top` default 0.041; variants run with tip_top=0.043 (pose pf3_g = xmgf7; pinch gap 6.3 mm).
- xmgf7 = pf3 (hem-relative height, fit y -54 mm, tilt 8), pose pf3_g, settled strap K=0.94 (chain build/xmgf6_chain.npy). Head proof xmgf7: CELLS 39/39 unmasked + masked, max_above_collar 0.
- xmgf_variant.sh TAG PLACE DY TILT: full CPU pipeline (place, setz, solve, design build, physin, Rapier K sweep).
  - xmgf8 = pf4 (fit y -25 mm, tilt 8), pose pf4_s, settled K=0.93: origin 5.5 mm, headstock 3.1 mm, rot 0.8 deg, 0 mm/s, chain 0 inside.
  - xmgf9 = pf5 (fit y, tilt 8), pose pf5_s, settled K=0.93: origin 5.7 mm, headstock 3.2 mm, rot 1.1 deg, 0 mm/s, chain 0 inside.
- xmgf_shots.py now also writes audit/TAG_match.json (drawing-framed torso shots mt_front, mt_q24 + body shots); audit/jade_sheet.py TAG OUT builds drawing | newest sheet.
- Sheets: audit/xmgf7_jade_sheet.jpg, xmgf8_jade_sheet.jpg, xmgf9_jade_sheet.jpg.
RESUME: pick between xmgf7/8/9 (view sheets), run ./proof.sh on the pick, fresh absolute judges both orders (packs in guitar_fable/judge/), commit text, SendMessage main.
- 12-08 02:07 judges jf1 (absolute, both orders): xmgf7 4,5 / xmgf8 5,5 / xmgf9 5,5. Common top items: (1) strum arm reads long/straight, elbow flared out,
  bare forearm below a high sleeve roll, hand too low on body (near bridge/knobs/jack), no pick visible; (2) fretting hand a flat mitten, thumb unclear, elbow out;
  (3) guitar smaller + placement; (4) strap lighter/grey in 3/4, floats, pasted-on, no visible button. proof_xmgf9.log was empty (proof not finished).
- 12-08 02:2x xmgf10 = xmgf9 pose/strap on build/xmc90L.glb (TRIAL: xmgf_sleevelen.py ext=0.06 = roll band slid 6 cm down the arm; drawing roll ends ~74% shoulder->wrist vs xmc90 ~60%). proof xmgf9: 39/39 both, above collar 0.
- judges xmgf10 (fresh, both orders): 6.5, 6 (vs xmgf9 5,5). New top item: ragged/torn white cuff edge at strum elbow; fretting cuff a loose bell. Next: fix cuff edge (xmgf11).
- xmgf11 = xmgf9 pose/strap on build/xmc90L2.glb (ext=0.06 inflate=0.05, hide_margin=0.008) to remove the ragged cuff edge; render queued behind proofs xmgf8/xmgf10 (bg job). Next: view scratch cuff11.jpg, judge packs xmgf11 both orders, proof xmgf11, sheet, commit text, report.

## Resumed 12-08 (after disk-full crash; RAM 30 GB: jobs < 8 GB)
- xmgf11 rendered: cuff edge STILL ragged (hide_margin/inflate were not the cause). proof xmgf11: CELLS 39/39 unmasked + masked, max_above_collar 0. Sheet audit/xmgf11_jade_sheet.jpg.
- hide_margin=0.06 trial: strum cuff unchanged, fretting-arm skin pokes through sleeve -> skin cut is NOT the cause; keep margin small (0.02).
- xmgf_sleevelen2.py (re-centre on skin + per-vertex clearance push): push makes the cuff bumpy, edge still ragged -> not used.
- CAUSE found (weights): xmgf_sleeve.py x-slice slab lookup fails for some roll verts (m.sum()<3) -> they keep old 0.4/0.6 arm/forearm weights -> tear at the bent elbow.
  xmgf_sleeve2.py = arm-axis slices, widened until >= 6 skin verts (every sleeve vertex gets slab weights). build/xmc90L4.glb = sleevelen v1 (ext .06 inflate .05) + sleeve2 hide_margin .02.
- tools: xmgf_cuffshots.py TAG (12 cuff close-ups -> audit/TAG_cuff.json), audit/grid.py DIR OUT cols h, xmgf_cuffdiag.py BASE POSE (coarse clearance table).
- xmgf12 = pf5_s on xmc90L4 (strap chain = xmgf9's). Render of cuff shots in progress.
- sleeve2 weights alone did NOT clear the ragged edge. REAL CAUSE: the sleeve TUBE's open end (22-vert loop, 10..36 mm out of plane) sits at the cuff end inside a roll band
  ~1.8x the forearm (bell), 9 mm off the skin centre after the slide -> camera sees the ragged tube end through the gap. (Sleeve tube rings are sparse: slicing them by t is unreliable.)
- xmgf_loops.py (open boundary loops of MaxShirt sleeves) + xmgf_cuff.py (band re-centred on skin slices + scaled to skin r + gap, tube end loop flattened + pulled 20 mm in).
  build/xmc90L4.glb = xmc90 -> sleevelen ext=.06 -> cuff gap=.010 -> sleeve2 hide_margin=.02. End ring r 53-55 -> 40 mm (skin 30).
- xmgf12 = pf5_s on xmc90L4, strap chain xmgf9. Cuffs clean and snug in front/3/4 (small leftover nicks at the band's back/upper edge in side views).
  Sheet audit/xmgf12_jade_sheet.jpg. Judges jf2 (fresh, absolute, both orders): 6.5, 6.5. Proof: see audit/proof_xmgf12.log.
  Judges' list now: (1) fretting cuff reads as a pale stiff ring near the wrist / detached in 3/4 (drawing: bulky roll mid-forearm); strum roll should sit at the elbow, elbow out;
  (2) strap grey + wider + more diagonal in 3/4, stands off chest, drawing has leather end tab, no mid-chest buckle; (3) fretting hand: wrist under neck, 4 distinct curled fingers;
  (4) strum hand slightly low/outboard, pick not readable, fingers merge with pickguard; (5) guitar ~10% small / a bit left; (6) tremolo arm sliver, no bridge cover/cable.
- Committed 26fb376 (folder is gitignored: use git add -f on text files). proof xmgf12: CELLS 39/39 both, above collar 0. Milestone sent to main.
- Coordinator feedback on xmgf12 (do these): (1) guitar LOWER (bottom well below hem, longer strap); (2) less head/neck down-tilt, eyes do the looking;
  (3) sleeves end MID-forearm with visible roll band; (4) shoulders relaxed/square, not hunched.
- xmgf13 (ext .045, gap .006, strap albedo x0.82) built but render cancelled: superseded.
- CPU hand previews (xmgf_view.py hands=1; 10 s per solve): fretting chord=A (new shape: 3 fingers on one fret, fret_off=1) is compact like the drawing (Am was splayed);
  strum pick_u=0.045 pick_s=3 puts the hand right of the bridge as drawn (was over the bridge).
- xmgf14 = xmgf_variant.sh xmgf14 pf7 -0.04 8 chord=A pick_u=0.045 pick_s=3 clav=8 (guitar 4 cm lower, clavicles 8 deg down), XMGF_HEAD="neck_p=5 neck_y=12 head_p=7 head_y=16"
  (xmgf_build.sh reads XMGF_HEAD), strap K=0.93 (origin 5.4 mm, headstock 3.0, rot 0.7, 0 inside) -> build/xmgf14_chain.npy, base build/xmc90L6.glb
  (sleevelen ext=.085 -> cuff gap=.006 -> sleeve2 hide_margin=.02), strap albedo x0.82. Render + sheet + packs judge/jf3 running (bg).
RESUME: view audit/xmgf14_jade_sheet.jpg + cuff grid, judges both orders on judge/jf3 packs, ./proof.sh xmgf14, commit text (git add -f), SendMessage main.
- 12-08 gpu_yield.sh livelock fixed by coordinator (matches process name ^Godot_v4). NEVER put the text "Godot_v4" in a monitor/wait loop; never pkill -f with a pattern that is in your own command.
- xmgf14 first render: cuffs torn again at ext .085 (skin left under the band pokes through; the band rings are square to the Arm->Hand line, ~18 deg off the forearm).
  Fix used: xmgf_sleeve2 hide_margin=0.004 (no skin under the band) -> build/xmc90L6.glb. Close-ups clean; at figure scale the forearm still leaves the cuff
  obliquely (small skin wedge above the band's front edge in mt_front) = next cuff item: make the band rings square to the FOREARM axis (rotate band about its centre in xmgf_cuff.py).
- xmgf14 FINAL of this session: sheet audit/xmgf14_jade_sheet.jpg; judges jf3 (fresh, absolute, both orders) 6.5, 6.5; proof CELLS 39/39 unmasked + masked, max_above_collar 0.
  Done vs coordinator list: guitar 4 cm lower (bottom now below hem as drawn), head less tilted (neck 5 / head 7, gaze on LeftHandMiddle2), sleeves to mid-forearm, clav 8.
  Judges (plateau 6.5) now say: (1) strum hand = closed fist sunk in pickguard/strings, no readable pick; drawing = relaxed thumb-index pinch (raise pick_f / tip_top, bigger pick);
  (2) strap: grey in 3/4 (albedo x0.82 not enough: try KHR_materials_specular 0 or darker), plank-straight, stands off chest/shoulder, drawing has leather end tab at the horn + rear strap visible at hip;
  (3) fretting hand reads as a mitten (fingers merge; wrist should drop under the neck: try wr_f=-0.03 with chord=A); (4) cuffs thin/flat vs chunky rolls (cuff gap .006 -> ~.010 + thicker band);
  (5) shoulders narrow/sloped (clav 8 went the wrong way for 'square': try clav=2 and elbows out elb_r x -0.29); (6) one judge wants head tipped a bit more (coordinator wanted less: keep);
  (7) guitar size: judges disagree (measured: body width matches drawing within 2 %).
RESUME: next = xmgf15 with items (1)(2)(5) + forearm-square band; pipeline = xmgf_variant.sh TAG pfN DY TILT [solver args] -> xmgf_chain.py -> XMG_BUILD=build/xmc90L6.glb XMGF_HEAD=... xmgf_build.sh
  -> xmgf_shots.py / xmgf_cuffshots.py -> render.sh -> audit/jade_sheet.py + judge/judge_pack.py -> proof.sh.
CLOSED 12-09 (coordinator: Max moved to Astra's am90, guitar hold carried over in Max r9, Opus Max r10 owns the region): xmgf14 is best (judges 6.5/6.5, proof 39/39 both); xmgf15 not started. Open items for whoever owns am90's guitar pose: (1) strum hand open and relaxed, fingers loosely curled, pick between thumb and index (ours reads as a closed fist); (2) coordinator's eye wants the guitar further toward his left - NOTE the fit's +22 mm shift is ALREADY in every xmgf build (ref/fit_free.json vs ref/place10.json), and pf7 front-view x residuals vs the drawing are within 1 % of figure height (horn -0.95, tail +0.82), so any further shift is by eye, not by fit.
