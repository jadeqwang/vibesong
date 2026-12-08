## FIXED BODY FOR CHARLIE
- Body glb: work/max_r1/tmp/collab_clothes/neck_fable/build/xmn20.glb (meshes MaxBody + MaxNeckTop; npz build/xmn20_maxbody.npz: V, F, UV, base_idx, J, W;
  build/xmn20_rigbody.json: joints + "tilt"). Dressed: build/xmn20c.glb (= xmn20 + Opus's build/xmc84T.glb garments).
- Exact build command (from neck_fable/): ./xmn_build.sh xmn20 zm=1.335 thsig=0.02 pitch=5 pvy=0.0129 pvz=1.36
  dressed: XMC_HIDE_BELOW=0.105 ./xmn_redress.sh xmn20 $PWD/../build/xmc84T.glb xmn20c ; renders + proofs: ./round2.sh xmn20 xmn20c
- WHAT CHANGED vs xmn10: the body SHAPE is the same MPFB body. It is now pitched 5 deg nod-down (rotation about +x, Blender frame x right / y back / z up)
  about the pivot (0, 0.0129, 1.36) = centre of Max's head neck ring, so that the body's up-axis is the head's up-axis. To get the UPRIGHT body back:
  rotate V and the joints by -5 deg about that pivot (xmn10's build/xmn10_maxbody.npz is that upright body, except the neck strip and 88 stray tris).
- For Charlie do NOT copy 5 deg: measure Charlie's own head nod first = mean of his solved neutral head cameras (front + q34 pitch, profile |roll|; Max:
  -6.55, -4.16/-5.06, +5.13/-4.22 -> 5.0) and check it with xmn_stack.py (face IoU at the body cameras must rise). Charlie's drawn neck leans more (27 deg).
- Also fixed here, needed for any MPFB transplant: xmn_neck.py now drops MPFB HEAD triangles further than 13 cm from the neck axis (nose/brow/chin);
  xmn10 hid 88 of them inside Max's nose, a pitched body pushes 855 through the face (skin patches over eyes and mouth).
- Body shots of a pitched build: xmn_tiltshots.py IN.json OUT.json BUILD_rigbody.json cam (camera tilted with the body). Never un-tilt by posing Hips for
  Godot (hid the eye cards before the junk-tri fix; untested since). Head-proof shots: mode head. CPU class maps (xmn_stack.py): mode pose.

# neck_fable (Fable): Max neck dock, tags xmn*

## Approach (2026-12-07)
Findings (sections, xmn_sections.py): Max's head neck at the seam (z 1.36) is a VERTICAL tube (r 40-52 mm). The placed MPFB body (xmc55 placement) already
sits under it: throat 3 mm behind the tube front, nape 5-13 mm inside the tube back, trapezius meets the tube sides at z ~1.343. xmc55's notch/shelf came
from squeezing Max's OWN band verts (Max's old throat recedes 45 deg below the ring) and from MPFB's under-jaw flare at z 1.34-1.36.
Design (xmn_neck.py, called by xmn_rigbody.py bridge=1; xmn_rigbody.py = copy of male/xmc_rigbody.py):
- Body primitive: identical to xmc55 (untouched head tris only, same bbox).
- MaxNeckTop (new mesh, head texture 0, material JadeSkinPaintNeckTop): Max's own neck tris straddling z=zc, clipped at the plane -> clean planar loop C.
  cpush: C pushed out (front half, <=5 mm) to continue the Body ring straight down.
- MaxBody = placed MPFB mesh itself (own topology), radial smooth-union with the vertical extrusion of C (fillet k 8 mm, faded out 3.5-8.5 cm below),
  cut at z=zm, + new grid strip (Hermite per angle, 96 cols) from C to the cut loop. Own (theta, distance) ramp texture: row 0 = head atlas colours on C.
- Build: ./xmn_build.sh TAG [k=v...]  (params: zc zm fil f0 f1 cols rowh toptan nblend Df Ds Db fadepow grad gradlen cpush cpwin)
- Render: ./render.sh TAG build/TAG.glb audit/neck4.json  (gpu_yield + Opus's godot_xmc copy, read-only)

## Log
- xmn1: first build (zm 1.34): back/sides clean in section; front dent at the ring (Max recedes) + MPFB under-jaw bump.
- xmn2: cpush + zm 1.335: sections clean all round. Rendering neck4.
- xmn3: head normals carried across the seam (skin shader = texture x SH(normal)); fixed texture angle offset (u = (theta+pi)/2pi). Seam line gone.
- xmn4: thsig .15 (streaks down) -> faint hairline at the cut. xmn5: exact atlas colours on row 0 easing to angle-smoothed in 12 mm + hidden skirt
  behind the seam (Godot per-surface quantisation). xmn5 = clean by my eye at 2x (front, q34, profile, back). NEXT: head proof, shoulders, folds, judges, Jade sheet.
- cpush now backs off where it would fold a NeckTop sliver (max push 4.1 mm). xmn6 = xmn5 + that = CANDIDATE: ./xmn_build.sh xmn6 zm=1.335 thsig=0.02
  Body primitive byte-identical to xmc55 (indices, all attributes on used verts, bbox, IBMs). audit/xmn_folds.py (whole neck box, 3 meshes): new geometry 0 folds
  (6 flagged are in the fixed head under the chin, also in r24x1/xmc55). align3d: ear +4, neck_mid +4 (xmc55 -1; drawing +5/+5), shoulders unchanged (1.95 hh).
- Running: audit/proof_xmn6.log (scored -> maxdiff -> score -> cells), neck4 + rom renders. Then judges (xmc55 vs xmn6, neck4 views), Jade sheet.
- Judges j1 (4 fresh sonnet, packs judge/j1 pack_AB_* / pack_BA_*, xmc55 vs xmn6, 4 views): 4/4 overall xmn6, 16/16 views xmn6 (both orders agree).
  Absolute on xmn6: no ring/crease/step/shelf; 2 of 4 note a faint feathered tone arc in profile (near shoulder outline against the neck) and faint vertical streaks at the front.
- SHTOP xmn6 = xmc50/55 values (front -0.2/-0.4, q34 -1.0/+1.5, back +1.1/+0.9 cm): body below the neck is unchanged.
- Sheets: audit/xmn6_neck_jade.jpg (drawing + xmn6 only, for Jade), audit/xmn6_vs_xmc55_own.jpg (own).
## RESUME
Candidate = build/xmn6.glb. Pending: audit/proof_xmn6.log (CELLS, maxdiff), rom renders audit/out/xmn6/rom_x55. Then final report + commit text (git add -f, paths under neck_fable only).
- xmn6 head proof: CELLS 39/39. Coordinator spotted a flat kink in the shoulder outline (front/q34): REAL, mine: the planar cut at z 1.335 sliced the
  near-horizontal trapezius crest (flat plateau ~2 cm). Fix (xmn7): cut height by angle (front 1.335, sides/back 1.35: dzs/dzw), strip follows the real docked
  MPFB surface on sides/back (real=1), warp range up to zc+3 cm. Plateau gone (audit/xmn7_vs_xmc55_own.jpg).
- xmn7 = CANDIDATE: ./xmn_build.sh xmn7 zm=1.335 thsig=0.02 (all other params default). Body byte-identical to xmc55. Folds: new geometry 0 in rest + 21 ROM
  shots (6 flagged = fixed head under the chin, same in r24x1/xmc55). align3d ear +4 / neck_mid +4 (drawing +5/+5). SHTOP = xmc55 values. bideltoid 1.95 hh.
- Sheet for Jade: audit/xmn7_neck_jade.jpg (drawing + xmn7 only). Judges j2 (xmc55 vs xmn7) dispatched; proof log audit/proof_xmn7.log.
## RESUME
Pending: j2 tallies, audit/proof_xmn7.log CELLS, final report. Commit: git add -f text under neck_fable only.
- j2 (xmc55 vs xmn7): 4/4, 16/16 for xmn7; all four noted a faint thin horizontal line at the nape (profile/back) on xmn7. Cause: 1-2 mm strip rows amplify
  sub-0.1 mm radius noise into normal wobble (SH lighting). Fix nstrip=1 (strip normals interpolated between row 0 and the cut loop) -> xmn10.
  Not the cause (tested): hidden skirt depth (xmn8), fade onset (xmn9), mip bleed / texture padding (xmn11, pad kept in code, harmless).
- xmn10 = FINAL CANDIDATE: ./xmn_build.sh xmn10 zm=1.335 thsig=0.02
  CELLS 39/39; head lpips = xmc55 (front .0406 vs .0405, q34 .0539/.0565 vs .0538/.0565); pixel diff vs xmc55 only on the neck below the Body ring + upper chest
  (audit/xmn10_headdiff_overlay.jpg; first changed row >= 513 of 1024 in every scored shot). Body primitive byte-identical to xmc55.
  Folds (audit/xmn_folds.py, whole neck box, 3 meshes): new geometry 0, rest + 21 ROM shots (6 flagged tris are the fixed head under the chin, also in r24x1/xmc55).
  align3d ear +4 / neck_mid +4 mm (drawing +5/+5; xmc55 +4/-1). SHTOP = xmc55 (front -0.2/-0.4, q34 -1.0/+1.5, back +1.1/+0.9 cm). bideltoid 1.95 hh.
  Judges j3 (xmc55 vs xmn10, 4 fresh sonnet, both orders): 4/4 overall, 16/16 views for xmn10. Absolute on xmn10: front/q34 no; profile/back "barely/borderline":
  a very faint line at the seam on the nape (needs ~8x contrast boost to see: grain change from the painted head atlas to the smooth ramp).
- Sheet for Jade: audit/xmn10_neck_jade.jpg (drawing + xmn10 only). Own: audit/xmn10_vs_xmc55_own.jpg, judge/j3.
- Pre-existing, not mine: a tiny floating skin speck left of the neck in scored head_front (also in xmc55).
- For garment refit: MaxBody is now MPFB base topology (build/xmn10_maxbody.npz: V, F, base_idx (-1 = new strip/cut verts), J, W); new mesh MaxNeckTop (head material).
  male/xmc_tbody.py / xmc_redress.py read the OLD maxbody.npz fields (idx, V0, moved...) -> need a small adapter before redressing on xmn10.
## RESUME
DONE. Candidate build/xmn10.glb awaiting coordinator/Jade review. Nothing pending.

# ROUND 2 (2026-12-07 late): head/body STACK (Jade: "Max's head and body could be better aligned where the head meets the body")
## Measure (tools: xmn_stack.py = head-anchored 4-view stack at the solved body cameras; xmn_axis.py = 3D sagittal midline)
- xmn_stack.py GLB OUT_PREFIX label POSE.json: anchors the model's FACE skin on the drawn face (translation, IoU), then measures neck / shoulder row /
  chest row / waist centres + front/back edges, cm, model minus drawing (+ = image right; side view + = BACK). Use audit/body_x63.json (xmn skeleton pose).
- BEFORE (xmc70 dressed, side view): face anchor needs the model head moved 17 px (3.1 cm) BACK and 11 px up to sit on the drawn face at the body
  camera; then torso vs head: shoulder row +2.7 cm back, chest +1.7, ribs +1.4, waist +0.1; collar top 2.9 cm higher than drawn. Bare xmn10: sho +1.7,
  chest +1.5, neck (narrowest row) +3.9 back. Side rows (bare, head-anchored): drawn neck 880..930 px, model 893..945 = 2.3 cm back; drawn face line
  brow->chin 21.5 deg, model 27.8 deg (model head nodded ~6 deg). Front/back views: centred within 0.6 cm (no left-right problem).
- 3D (xmn_axis.py xmn10): neck z 1.28-1.36 centre -19..-10 mm, chest centre -6 mm, neck itself leans only 6 deg -> the BODY is upright and stacked;
  it is the HEAD that is nodded.
- CAUSE: the fixed head's rest orientation is nodded ~5 deg chin-down relative to the level head of the drawings. Evidence: every solved neutral HEAD camera
  compensates for it (audit/scored.json: head_front pitch -6.55, q34 pitch -4.16/-5.06, profiles ROLL +5.13/-4.22 = mean 5.0 deg); posing Head -6 deg
  (chin up) at the body cameras raises the face IoU in all 3 face views (front .722->.750, q34 .826->.854, side .707->.755) and brings shoulder/chest to
  +0.6/+0.4 cm. The body was stood world-upright under that nodded head (r24x1 and every xmc/xmn body), so at a level body camera the face tips down
  and forward, the head's own rigid neck tube swings back at its base and the torso docks ~2 cm behind where the drawing has it.
- FIX (plan): pitch the body + skeleton 5 deg under the fixed head about the head's neck-ring centre (xmn_rigbody.py pitch=), re-dock with xmn_neck.
  The head bytes/cameras stay as they are (head proof unchanged); the glb's rest then leans 5 deg in world: body shots/game add the inverse on Hips
  (xmn_tiltshots.py converts shot pose dicts), delivery = one root rotation (or bake + rotate the head cameras).
## RESUME
In progress: add pitch= to xmn_rigbody.py -> build xmn20 -> xmn_stack (converted pose) -> proof.sh -> redress with build/xmc70T.glb (garments reused,
skin matrices x tilt^-1) -> sheets. Nothing built yet.
- xmn20 BUILT: ./xmn_build.sh xmn20 zm=1.335 thsig=0.02 pitch=5 pvy=0.0129 pvz=1.36   (pitch 5 deg nod-down about the seam-loop centre C; pivot at the
  under-jaw attach ring (default) lifted the body 6 mm, so the pivot is given). Body primitive: POSITION/UV/J/W/indices/morph targets/bbox byte-identical
  to xmn10, normals identical on used verts; MaxNeckTop identical; IBM bits kept for Neck/Head/eyes. Folds 6 = the fixed-head ones (same as xmn10).
  Dock strip gap max 10 mm (xmn10 6.9), warp max 21 mm (22.6).
- xmn_tiltshots.py IN OUT RIGBODY.json mode: cam (Godot body shots: camera tilted with the body; posing Hips hid the eye cards), pose (CPU xmn_stack),
  head (head-proof shots: limb poses conjugated only). xmn_redress.sh XMN_TAG DRESSED_T.glb OUT_TAG: reuses a dressed T proxy (garments unchanged, the
  body in its own frame is the xmn10 body), un-posing matrices x tilt^-1. Dressed candidate build/xmn20c.glb = xmn20 + build/xmc84T.glb (Opus's newest:
  collar fix, sneakers; XMC_HIDE_BELOW=0.105).
- round2.sh BARE DRESSED [steps body base proof dressed] -> audit/r2_BARE.log. Don't pkill -f with a pattern that is in your own command line (killed my shell).
- Stack after (CPU, xmn_stack, pose mode): side face IoU .707 -> .758; dressed xmc70 -> xmn20c: neck +1.3 -> +0.4, shoulder row +2.7 -> +1.2..1.6, chest +1.7 -> +0.6,
  ribs +1.4 -> +0.4 cm (+ = body behind the drawing's, relative to the face).
## RESUME
Running: ./round2.sh xmn20 xmn20c (log audit/r2_xmn20.log; GPU gate is slow, 3 collab agents queue). Then: ./round2.sh xmn20 xmn20c body (cam-mode body
shots), audit/stack_sheet.py -> audit/xmn20_stack_jade.jpg, FIXED BODY FOR CHARLIE block at the top, commit text.
- BUG found + fixed (cost 40 min): first xmn20 renders had skin patches over the eyes/nose/mouth = 855 MPFB head triangles (never cut: > 13 cm from the
  neck axis) pushed through the face by the pitch. xmn_neck.py drops them now (info head_junk_tris_dropped). xmn21 = unpitched control with the same code.
- xmn20 = CANDIDATE (bare). Head proof (audit/r2_xmn20.log; shots audit/scored_xmn20.json = scored_x63 with conjugated limb poses):
  CELLS 39/39; lpips front .0406, q34 .0539/.0564 (= xmn10). Head pixels (rows < 450, all 13 shots): IDENTICAL to the pin r24x1 (0 px). NB xmn10/xmc55 were
  NOT identical to the pin there (384-793 px per shot, mostly 1 level, hair edges up to 66): float32 rounding of the bone chain puts their head 1 ulp
  (1.2e-7 m) off; xmn20's chain happens to round like r24x1's (float32 emulation agrees). Not shadows/SSAO (tested, same counts). A param change re-rolls
  this: re-check `r24x1 vs TAG rows<450` after every rebuild (or nudge the Neck local translation by an ulp until the float32 chain matches).
- xmn20c = xmn20 + xmc84 garments (drawn collar, sneakers, jeans; reused through xmn_redress.sh, no chain rerun). Garment head proof: pixel diff vs bare
  xmn20 = 0 above the collar line in all 13 shots (<= 7 px > 8 below it outside the cloth mask; audit/xmn20c_headproof_pixels.json);
  UNMASKED 39/39, MASKED 39/39 (front .0403, q34 .0539/.0564).
- STACK numbers (xmn_stack.py, dressed, head-anchored, cm, + = body behind the drawing's in the side view), xmc84 (same clothes, old body) -> xmn20c:
  side: shoulder row +2.3 -> +1.0, chest +1.7 -> +0.5, ribs +1.4 -> +0.05, neck (narrowest skin row) +3.9 -> +2.8; face-anchor IoU .707 -> .748;
  face shift needed at the body camera 3.1 cm -> (camera now follows the body); front: face 15 px low -> 3 px; front/back centring unchanged (<= 0.5 cm).
  q34 shoulder/chest numbers are dominated by the arm pose (model arms more abducted than drawn) -> not usable; q34 face IoU .826 -> .852.
  Left over: collar top still ~2.5 cm higher than drawn (neck short by ~2 cm, body_refs REPORT s6; not stretched, Jade's rule), back of the torso ~1 cm deep.
- Sheet for Jade: audit/xmn20_stack_jade.jpg (drawing + xmn20 only, 4 views; bottom row = model outline on the drawing, faces aligned).
- Judges j4 (xmc84 vs xmn20c body shots, 4 fresh sonnet, both orders, judge/j4 + judge/j4_key.json): NOT a valid result. All four picked RIGHT overall
  in both orders (position bias); AB judges 6 views xmn20c / 2 tie, BA judges 3 xmc84 / 4 tie / 1 xmn20c. Record: no judged win; by eye the profile is clear.
- FOR THE HEAD COORDINATOR (delivery): the rest pose of xmn20 leans 5 deg in world (head kept where the head cameras expect it). Deliver either with one
  root rotation of -5 deg about x (node above Armature; then rotate the head cameras with it), or keep as is and tilt the body cameras (xmn_tiltshots cam).
  Old world-level body shots of this head always showed it nodded 5 deg: that was the misalignment.
## RESUME
DONE (round 2). Candidate bare build/xmn20.glb, dressed build/xmn20c.glb, sheet audit/xmn20_stack_jade.jpg. Open: valid judges (use zoomed head-and-shoulder
profile crops, opus), collar height, optional ulp-exact Neck chain. Nothing running.
