# xmg guitar notes (checkpoint)
- Base build now build/xmc70.glb (coordinator, after limit reset). Same skeleton as xmc68.
- Fold cause (task 5): rom_guitar 110 folded tris = ALL already folded at rest (head-mesh chin/lip concavities, 100% Head-weighted, rest y 1.385-1.419).
  Head pitch 15 deg moves them below y=1.40 into xmn_folds' fixed box. New folds created by the pose = 0. Not Fable's strip weights; not a deformation.
  Fix = audit: count only tris not folded at rest (or box in head-rest space). guitar/xmg_foldcause.py.
- Asset: xmg_guitar.py (S=0.990/67.06 m/unit, strings thinned to 10-46 gauges, box UVs, tex/ tinted Poly Haven CC0: ash_veneer, white_maple_veneer, rosewood_veneer_02, brown_leather).
- Pose: xmg_solve.py PLACE OUT (two-stage + collision continuation), xmg_diag.py POSE [sheet]. place2.json / pose3.json = current best (pad err < 3 mm).
- DONE 2026-12-07: build/xmg1.glb (xmc70 + guitar/strap on Spine2), audit/xmg_body_guitar.json + audit/xmg_contact.json rendered (audit/out/xmg1/), sheets xmg1_body_sheet.jpg / xmg1_contact_sheet.jpg,
  physics phys/xmg1_phys_summary.json, credits added to docs/credits_models.md.

## Round 2 (xmg4) - work log (checkpoint)
- Placement vs drawing (body_guitar.png front figure, % of figure height, model - drawing) on xmg3: horn button y +0.1, nut y +0.8,
  head tip y -1.6, body bottom y +2.3 (ours already lower). Neck screen angle drawing 31.4 vs 30.5. "Chest height" came from our long
  shirt (hem 55.4% vs drawing 50.3%), not the guitar. Coordinator approved: keep absolute height, apply lsq fit -> place5b (tilt 8->3,
  x -23 mm) with y kept (place6), z re-seated 2.5 mm off the shirt on xmc90 -> place7.json (xmg_drawfit.py, xmg_setz.py bisection;
  sign test trusted only within 10 mm, the waistband rim gave false insides).
- Hand scale: L/R hand bone positions mirror within 0.83 mm (a constant x offset); skin hand extents identical; no hand scale in
  the pose. The "small flat" look was the pose (flat fingers near the pick), not scale.
- Solver env for round 2: XMG_TWIST=45 (forearm twist cap, was 70 -> cuff roll 'bracelet'), XMG_WTWIST=30, XMG_CURL=1 (curled
  relaxed strum fingers 6-22 mm above strings), XMG_PICK_U (pick position along the strings).
- Colours: body tint BGR (90,140,186) keep 0.6, neck (98,150,198) keep 0.6; guard aged cream [0.82,0.75,0.64] rough 0.55.
- Strap: flat webbing 50 x 1.5 mm, 2.5 mm centre offset, flat-shaded 4-face ribbon, procedural navy webbing texture, roughness 0.9;
  soft snap onto the shoulder/back within 4 cm.
- FINAL xmg4 = build/xmg4.glb on build/xmc90.glb (env XMG_METAL_TRIS=6000 XMG_TEX=512), pose xmg_body_guitar_pose.json (from pose8.json:
  XMG_BUILD=xmc90 XMG_TWIST=45 XMG_WTWIST=30 XMG_CURL=1 XMG_PICK_U=-0.065 XMG_FA_R=0.048, place7.json), strap strap_xmg4.npz (design path).
  Colours re-matched in render: body wood median BGR 92/152/213 (drawing 90/149/210); guard 202/224/245 (drawing 205/222/239).
- Placement vs drawing on xmg4 (% figure h, model - drawing): horn x -1.6 y +0.7; body bottom y +2.3; body left x -2.6; nut x +1.4 y +2.0;
  head tip x +2.5 y -0.1. Hem-relative: guitar mid above front hem 6.6% (drawing 5.3%); body bottom below hem 5.5% (drawing 6.0%).
  xmc90 front hem at 53.1% of h (drawing 50.3%).
- Hands: fret pads within 2.1 mm, thumb 3.8 mm; L wrist 25/-4/-30, L forearm twist -46 (was -70); R pick err 5.8 mm (over strings, toward the
  bridge pickup at u=-0.065), R wrist 5/-3/30; strum fingers curled 3-8 mm over the strings; real-mesh check (xmg_handpen.py): R forearm 6.3 mm off
  the body edge, R thumb 0.4 mm into the pickup cover, L index tip 4.4 mm into the board (pad press). The 7a pose (forearm resting at the 40 mm
  rule) put the forearm 7 mm into the body edge; XMG_FA_R=0.048 fixes it but swings the elbow out a little wider than drawn.
- Rapier (phys/xmg_phys.mjs, new XMG_PIN=1 = fretting hand as a ball-joint pin at the neck, u=0.48): strap-only hands-off is a bad worst case now
  (K 0.96: 39 mm / 12 deg, the neck swings out); with the grip pinned, K scan 1.0/0.98/0.96/0.94/0.92/0.90 -> origin 49/36/20/6.7/17/24 mm;
  best K=0.94 (strap rest 1.082 m vs 1.151 m design path): origin 6.7 mm, headstock 3.8 mm, roll 5.2 deg (neck direction 0.9 deg), settled 0.003 mm/s.
  Strap capsules sink up to 10.9 mm into the convex torso cells (convex hulls fill concavities), which is why the sim wants a shorter strap than
  the 3 mm-off render path. Spring-grip variant (XMG_GRIP) was unstable and is not used.
- Strap ribbon (xmg_strap.py): CLR 3 mm inner-face clearance, offsets smoothed along the strap (a per-section side-shift gave zig-zag edges that
  read as shirt poking through); min 2.4 mm off the clothes, 0 inside; inner face 2-5 mm over the shoulder (lies on it).
- Guitar back to shirt on xmc90: 2.5 mm (xmg_setz.py, near-field sign).
- Known: left sleeve still shows a skin gap at the elbow roll in the front torso view (clothes skinning with the forearm twist, now -46 deg).

## Round 3 (xmg5) - on build/xmc97.glb
- Judges jg4 5/10: strum elbow wide + hand pinching a "grey blob" (= the chrome bridge plate next to the pinch), shoulders hunched.
- Solver (xmg_solve.py; r2 copy kept as xmg_solve_r2.py), new env: XMG_ELB_W=0.3 soft elbow targets XMG_ELB_L (0.205,1.005,0.05) /
  XMG_ELB_R (-0.20,1.00,0.02); XMG_ELB_MINX=0.185; XMG_CLAV=4 (clavicles depressed 4 deg, written as LeftShoulder/RightShoulder);
  XMG_THUMB_ANG=85 (fretting thumb at the top edge of the neck so it peeks over, as drawn); XMG_FA_REST=1 (forearm rests on the body top
  edge instead of the old EDGE point rule); XMG_FA_GAP; XMG_PICK_F. Final run: XMG_BUILD=xmc95 XMG_TWIST=45 XMG_WTWIST=30 XMG_CURL=1
  XMG_ELB_W=0.3 XMG_CLAV=4 XMG_THUMB_ANG=85 XMG_FA_REST=1 XMG_ELB_MINX=0.185 XMG_ELB_R=-0.20,1.00,0.02 XMG_PICK_U=-0.065 XMG_FA_GAP=0.011
  on place10.json (guitar moved +8 mm toward the bass side / +4 mm out of the face vs place7 so the hanging-arm hand reaches; re-seated
  2.5 mm on xmc95; 1.9 mm on xmc97) -> p13b.json -> xmg_body_guitar_pose.json (head/neck 9/12/12/16).
  RightArm euler [53,91,20] (xmg4) -> [3.8,20.7,17.5]; right elbow (-0.324,1.131,0.069) -> (-0.228,1.036,0.001); left elbow (0.214,1.044)
  -> (0.192,1.032).
- Pick: xmg_pick.py, a dark 22 x 26 x 0.9 mm teardrop pinched between thumb pad and index side, 12 mm exposed, tip 5 mm over the strings,
  skinned to RightHandIndex3 (xmg_append.py pick=1, material GuitarPick).
- Strap torso mesh (xmg_strap.torso) drops ForeArm/Hand-weighted sleeve faces (the hanging arm made the path detour over the sleeve).
- Rapier: settled chain was cutting into the cells (pinned grip + short strap -> unbounded tension, plus coarse 40-capsule chain).
  Fixes: 80-capsule chain (physin XMG_CHAIN_STEP=2, XMG_SEGM=0.002), rounded torso cells (xmg_phys.mjs XMG_CELL_ROUND=0.006 = 6 mm margin),
  and the shrink factor chosen where the chain stays outside: xmc97 K=0.96 -> rest 1.110 m (design 1.157), origin 8.0 mm, headstock 4.5 mm,
  roll 4.7 deg, 0.005 mm/s; settled chain centre >= 3.7 mm off the real cloth, capsule surface >= 0.2 mm, 0 inside. K<=0.94 cuts in again.
  Hands-off K=0.96: 28 mm / 17 deg (neck swings forward without the fretting hand). Rendered strap = settled chain (1.124 m path vs
  1.124 m settled chain), ribbon min 2.0 mm off the clothes.
