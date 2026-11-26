# models_r7: 3D character redesign (started 2026-11-23, Jade first)

Jade (user) 2026-11-23: the 3D heroes "are not as expressive as they could be"; improve them the way the PixelLab sprites
improved the old 2D sprites. Start with JADE (she'll be pickier on her), then Max, Charlie. Much higher voxel count is OK;
a 32-voxel-wide face grid is fine for Jade.

## Baseline (done)
engine/out/review/3d_lineup_2026-11-23/ (run.sh re-renders): views/, turnaround_*.png, lineup_3d.png, compare_jade.png,
context/ctx_*.png, measure_3d.json. Findings: face authored on a 16-wide base grid and upsampled 2x (stern brows, red bar
mouth, no expression states beyond blink/look/viseme); no neck, pauldron shoulder caps, legs 44% of height, tube arms with
mitten fists, helmet hair (bun invisible from the front), closed jacket with a tie-like black strip, straight pants with
stripe-like folds. 3D is 4.9 heads, same as the 88px PixelLab sprites, so head ratio is not the problem.

## Design refs
- assets/sheets/v11/paper_expr_jade_v11.png: approved paper likeness, 6 expressions (target for face states).
- inputs/jade_anime.png: costume turnaround. Canon: memory jade-character-rules (read in full).
- assets/sprites/pixellab/jade_v3_hi/ (PixelLab id 4dac98b4-8cc0-4c22-b18a-67d6ba7c0303, 256px, 8 dir, A-pose; 9 gens):
  proportions / shading / fold language ONLY. Not canon: orange collar, stripe on the back and no dot, pencil ends wrong,
  patch on both arms. Previews: assets/sprites/pixellab/previews/jade_v3_hi_*.png.

## Plan
- Switch FIGDESIGN 'r6' (default, approved cuts unchanged) | 'r7' (?figdesign=, globalThis.FIGDESIGN, --figdesign).
- Unit A (face, no engine edits): 32x44 face grid, layered brows/eyes/mouth states, 2D voxel-look preview tool, candidates
  for Jade to pick. Out: engine/out/review/chars3d_r7/face/.
- Unit B (body, owns heroes.js): jade() r7 body / costume / hair / hands behind the switch. Out: engine/out/review/chars3d_r7/body/.
- Then: wire the picked face into faceRig (states + old blink/look/viseme API), review page for Jade, then Max and Charlie.

## Not done / needs Jade's OK
- Generative image-to-3D on the local RTX 3090 (Hunyuan3D / TRELLIS) as an alternative source of the body: the agent launch
  was blocked by the permission classifier; ask Jade before installing third-party model code.

## Log
- 14:45 baseline + hi-res PixelLab ref done; units A and B launching.
- 15:10 Jade: LIKES jade_v3_hi (256px PixelLab). Asked: make it conform to canon, then make it 3D. So jade_v3_hi is now the
  design target (proportions ~6.5 heads, stance, shading); canon from the memory rules where the sprite is wrong.
  Units now running: A face (told: one candidate = up-res of the sprite's face), B native body (retargeted to the sprite's
  proportions; may grow the body in design units with a smaller unit scale), C canon-fix of the sprite in PixelLab
  (-> assets/sprites/pixellab/jade_v3_hi_canon/, new character "Jade v3 hi canon", budget 80 gens), D hull8 spike
  (tools/sprites/hull8.py: carve + colour a voxel figure from the 8 directions; out engine/out/review/chars3d_r7/hull/).
- Image-to-3D API: not on Cloudflare (repo catalog snapshot 2026-10-17 has no 3D task; web search found none). fal.ai hosts
  Hunyuan3D (v3.1 Pro takes multi-view input, up to 8 angles) and TRELLIS; Jade offered to sign up and give a key.

## Unit B (body) -- checkpoint log (agent: body/costume/hair/hands for Jade r7)
State 15:25: reading + baseline done, NO engine edits yet.
- Backups (pre-edit): engine/out/bak_r7/{heroes.js,sdf.js,voxfig.js,render.js,models_shots.js}.
- Identity baseline (pre-edit renders): out/review/chars3d_r7/body/work/ident/pre/ (12 bench views via ident_specs.py + show stills
  101.5 / 150.5 from ONE render.js call). Bench is run-to-run identical; show stills are identical only for the SAME --stills list
  (a different list changes pixels), so the post-edit proof must re-run exactly:
    node render.js --show main --res 1920x1080 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --stills "101.5:<dir>/ctx_101.5.png,150.5:<dir>/ctx_150.5.png"
  compare with out/review/chars3d_r7/body/pixdiff.py <dirA> <dirB>.
- Design decision after the 15:10 direction (match jade_v3_hi, ~6+ heads, keep the face plane): r7 Jade is authored in a TALLER design
  space (crown ~139.8 units instead of 96.4) with a smaller model unit (s7 = UNIT * 96.4 / 139.8 = 0.69 UNIT) so her world height is
  unchanged; lattice flag stays --figres 2.5 (voxel = 0.4 design units; ~350 voxels tall instead of 248). The head is authored in the
  r6 "head space" (chin 76.2, hairline 93.8, face plane x 7.6, 14 wide) and lifted by +40.8 design units (= 51 base rows = 102 fine
  rows) so the face mask / face rig contract is unchanged in head space. Hip pivot at 65.7 r7 units = 45.3 r6-world units, so
  MotionFigure.rs (= hip / 45.5) and clip root motion stay within 0.5% of r6.
- Sprite measurements (south.png, crown y 24 -> soles 249 = 225 px): chin 58, hairline 33, shoulder at neck 66 / tip 71, chest band 88-93,
  top hem 106, belt 113-119, jacket hem band 119-126, cuffs 140-147, fingertips 161, cloth crotch 161, pocket flap 160-167 + body to 189,
  hem stack 215-232; widths: head+hair 35, shoulders 57, torso 48, leg 29 (thigh) -> 33 (hem), stance (shoe centres) +-24.
- Files planned: src/core/heromodels/r7kit.js (SDF helpers, lift, tone ramp pass), src/core/heromodels/jade_r7.js (the design),
  small hooks in heroes.js (FIGDESIGN switch, dispatch, rig overrides), sdf.js (tone channel in meshGrid, post hook), voxfig.js
  (relaxed-hand default, foot points), render.js + tools/models_shots.js (--figdesign).

## Unit A (face)
- 15:20 tool + data skeleton up. Data: engine/src/core/heromodels/faces/jade32.js (`export default` + plain JSON: palette, legend,
  designs.{A,B,C}.{static,brows,eyes,mouth}, emotes). Tool: tools/sprites/face32.py (sheets | tile | lint | set | fmt), out
  engine/out/review/chars3d_r7/face/. Eyes are ONE image-left block mirrored to the right; the iris is a separate block shown
  through the aperture cells (legend w/e) so look [x, y] just shifts it; catchlight is never mirrored.
- Candidates (after the coordinator's update that Jade likes the 256 px PixelLab sprite): A = paper likeness, B = faithful up-res
  of the PixelLab sprite face (assets/sprites/pixellab/jade_v3_hi), C = hybrid (paper layout, sprite eye language).
- Findings so far (by looking): 2-row flat lash or dark lower-lid marks read stern / tired; 1-row arched lash + 5-wide dark iris +
  whites both sides reads friendly at 60 px; soft "under-brow" row reads as a smudge (dropped); the contract jaw (w3.2 h2.0 k.68)
  reads long / pointy next to the paper and the sprite: proposing chin { w: 4.0, h: 2.6, k: 0.60 } (preview only, Unit B owns it).
- 15:35 Jade set up fal.ai ($100 credits; key in ~/.config/fal/env, never print). Unit E launched: Hunyuan3D v3.1 Pro
  (multi-view) + TRELLIS from the jade_v3_hi directions -> voxelize (tools/sprites/mesh2vox.py) -> engine/out/review/chars3d_r7/gen3d/.
  Spend cap for the test: $10.

## Unit E (gen3d, fal.ai)
Feasibility test: hosted image-to-3D from the jade_v3_hi 8-direction sprite, then voxelize. Cap 10 USD. Key only from
~/.config/fal/env (never in files). Out: engine/out/review/chars3d_r7/gen3d/ (gitignored); tools: tools/sprites/gen3d_fal.py
(prep inputs + call fal; --src <rotations folder>), tools/sprites/mesh2vox.py (GLB -> voxels + renders).
- Docs read 2026-11-23 (fal llms.txt): `fal-ai/hunyuan-3d/v3.1/pro/image-to-3d` $0.375/gen, +$0.15 multi-view, +$0.15 PBR,
  +$0.15 custom face_count; inputs input_image_url (front) + back/left/right/top/bottom/left_front/right_front (so 6 of our 8
  views are usable: no back-diagonals); generate_type Normal|Geometry; out model_glb + model_urls(obj, glb) + thumbnail.
  `fal-ai/hunyuan3d/v2/multi-view` $0.16 (x3 textured), front/back/left only. `fal-ai/trellis` and `fal-ai/trellis/multi`
  (up to 8 images, multiimage_algo stochastic|multidiffusion) $0.02. `fal-ai/trellis-2` single image only, $0.25/0.30/0.35 for
  512/1024/1536.
- Left/right convention: fal's page does not say. Tencent's public Hunyuan3D-2mv example images (assets/example_mv_images/*/left.png)
  all show the character FACING IMAGE-LEFT (its left side visible) -> left = our west.png, right = east.png, left_front =
  south-west, right_front = south-east. (Verified on the v2mv examples by looking; assumed to carry over to hosted v3.1.)
  Sprite check: east shows her right arm (round patch), west her left arm (rectangular patch), matching south.
- Spend tally: $0.00 so far.
- 16:40 Unit A done (pending Jade's pick). Recommended C (hybrid); B (PixelLab up-res) also has the full state set; A has
  neutral / smile / sing_soft only. Full set on B and C: brows neutral|raised|innerUp|furrowed|oneUp; eyes open|wide|smile|
  narrow|half|closed|soft|happy; mouth rest|smile|frown|laugh|sing|shout|M|F|U|O|E|A; emotes neutral, smile, sing_soft, shout,
  laugh, determined, surprised, blink. Sheets in engine/out/review/chars3d_r7/face/: candidates, emotes(+_B), states, lipsync(+_B),
  blink, look, before_after, shape (contract jaw vs proposed chin w4.0 h2.6 k0.60). Re-render: `.venv/bin/python
  tools/sprites/face32.py sheets` (`--design B --only emotes,lipsync` for B). Data carries a `doc` block with the conventions
  (mirrored eye block, aperture + iris, look sign = faceRig's, glint rule, blink thresholds, viseme map).
- Integration needs (next unit): face plate = rows 9..42 x all 32 cols (C: brows 9..15, eyes 16..25, mouth 32..41, static nose
  29..30 + blush 25..27; B's mouth box is 33..42); palette = shared + design override; new materials browSoft, sclera,
  scleraShade, lip, lipD, tongue (mouth / mouthD / lid retired).
- 16:20 Unit A (face) DONE: data engine/src/core/heromodels/faces/jade32.js, tool tools/sprites/face32.py, sheets
  engine/out/review/chars3d_r7/face/. Candidates A paper-literal / B sprite up-res / C hybrid (agent recommends C; full state
  set on B and C). Agent also proposes a wider chin { w: 4.0, h: 2.6, k: 0.60 } and a palette retune (skin #f4ceb0 etc.).
  Review page for Jade: https://claude.ai/artifact/BbSCKyCKyW4LJKwifGojLY (source docs/pages/r7_face_review/). WAITING on
  her "r7 face review: ..." paste (face A/B/C/mix, jaw current/wider, notes). Not wired into the engine yet.
- 16:45 Unit C (canon sprite) DONE: PixelLab "Jade v3 hi canon" 4df8e3bb-7b88-4fb2-9404-ae095cec52be, 16 gens, files
  assets/sprites/pixellab/jade_v3_hi_canon/, previews jade_v3_hi_canon_*.png, scripts tools/sprites/jade_hi_canon/. S and N are
  exact pixel edits of the original; the other six were re-rotated by PixelLab then pixel-fixed (faces close, not identical).
  Open: no snap throat-tab, patch text illegible, RARE EARTH oversized in N and only marks in NE/NW. Reject take b
  1409f9a2-... still on the account. Units B, D, E told to use the canon folder.
- [E] 15:14 run hy31_mv6 (Hunyuan v3.1 Pro, grey-bg 1280px inputs = 4x nearest; front/back/left/right/left_front/right_front,
  generate_type Normal, defaults): 286 s, $0.525. Out raw/v3hi/hy31_mv6/ (GLB 33 MB, 500k faces, 4096 texture, OBJ, thumbnail).
  Left/right mapping confirmed by looking: round patch is on her right arm, model faces +z, yaw 0. Mesh matches the sprite
  silhouette closely (IoU 0.93 front); face becomes a smooth small-eyed 3D face.
- [E] 15:20 run hy31_front (same, front only): 147 s, $0.375. Tally $0.90.
- [E] 15:25 launched trellis_multi8 ($0.02) + trellis2_front ($0.30). mesh2vox.py works (vox ~50 s, render several min).
- [E] Coordinator: after picking the best config, one run on assets/sprites/pixellab/jade_v3_hi_canon (headline result).
State 16:40 (Unit B): r7 Jade BUILT and rendering in the bench, both variants. Switch works: --figdesign r7 (render.js, tools/models_shots.js;
  ?figdesign=r7; globalThis.FIGDESIGN). Files: src/core/heromodels/jade_r7.js (design), r7kit.js (lathe / tube / ribbon / lift / tone pass);
  hooks in heroes.js (FIGDESIGN, jadeFace() extracted, M.rig / M.springs / M.handPose / M.unitScale / M.look / M.pencil / M.bunPencil / M.handC),
  sdf.js (G.tone ramp colours in meshGrid, M.post hook in voxelizeParts), voxfig.js (setHand: empty 'fist' -> 'relax' when the model has it;
  rig footX). Canon sprite (jade_v3_hi_canon) applied for headphones (bigger dark cups, orange rim), lettering size (FONT36).
  Quick look: out/review/chars3d_r7/body/quick.sh <name> [turn|close|both] -> work/<name>/{turn,head,torso,legs}_{up,down}.png
  TODO: in-show stills + animated frames with --figdesign r7 (rig / clipping), default-mode identity proof, r6-vs-r7 sheets, measurements,
  polish (cheek terraces in 3/4, hair lock texture, pencil fist), final run.sh.
- [E] 15:27 trellis_multi8 (fal-ai/trellis/multi, 8 RGBA views, stochastic, texture 2048): 55 s, $0.02 -> clearly worse (face smeared
  to a blank, thin proportions, mushy texture). trellis2_front (fal-ai/trellis-2, 1024, tex 2048): 58 s, $0.30. Tally $1.22.
- [E] By looking: hy31_mv6 >> hy31_front (front-only invents the back: no orange stripe, extra straps) >> trellis_multi8.
  hy31_mv6 mesh: silhouette/proportions match the sprite in all 8 directions, legs separate up to the crotch, clean cargo pockets,
  cuffs, shoes; face = generic smooth 3D face, hair = flat black. Voxel render got smooth-normal shading (terrace rings otherwise).
- [E] 15:36 launched canon runs: hy31_mv6 --tag canon, then hy31_mv4 --tag canon ($0.525 each; tally will be $2.27).
- 17:05 Unit D (hull8) DONE: tools/sprites/hull8.py, out engine/out/review/chars3d_r7/hull/{jade_v3_hi,jade_v3_hi_canon}/
  (best: refined_s2_*). Verdict: a "painted statue": good front/back, OK sides, ghost second face at 3/4 on the canon set,
  shoes and pencils mushy, arms fused into the torso so NOT riggable. Not the route for the hero; possibly a colour/fold
  reference for the hand-built body.
State 17:20 (Unit B): DESIGN PASS 1 DONE, verification running (out/review/chars3d_r7/body/run.sh; `run.sh fast` = bench + sheets only).
- Render r7: add `--figdesign r7` to `--fig native --figscale 1.3 --figres 2.5` (render.js and tools/models_shots.js). Default = r6.
- Verified so far: default mode pixel-identical to the pre-edit renders (12 bench views + show stills 101.5 / 150.5, max diff 0);
  Charlie / Max identical in r7 mode (bench, max diff 0); show stills 99 / 101.5 / 133 / 150.5 / 156 and 22 frames over 148-151 and
  99-101 render with no errors, joints hold, pencils in the fists, bun pencils in the bun (looked at crops).
- Numbers: r7 crown 139.8-140 design units (hair down), unit scale 0.6896 -> world crown 96.5 r6 units (r6 96.4); head chin 117.0 /
  hairline 134.6 model (= 76.2 / 93.8 head space + LIFT 40.8), face plane x 7.6, 14 wide (35 fine voxels), 44 rows; hip pivot 65.7
  (45.3 r6-world), knee 34.6, shoulder 106.4, elbow 83.6, wrist 62.2, neck 116.8. Voxels 477k -> 1.09M (up), 495k -> 1.12M (down);
  model build ~0.3 s -> ~1.6 s per variant in the browser.
- Outputs: r6_vs_r7_{up,down}.png, r7_turn_extra_*.png, r7_vs_refs.png, close_{head,torso,legs}_{up,down}.png, close_hands.png,
  context/ctx_*.png, anim/sheet_*.png, measure_r6.json / measure_r7.json.
- Open (candid): voxel terraces still show as contour lines on the puffy sleeves / pants in close-ups (inherent to the lattice; baked AO
  lowered to 0.2 for r7); hair-down side view has a notch between the side mass and the back mass; cheek side in 3/4 shows stepped
  shading; the face mask is still the r6 16-wide one (Unit A's face not wired); Charlie / Max are still r6 so Jade's head is smaller
  than theirs in trio shots; in-hand pencils are 0.69x their r6 world size (R 1.6, len 26 design units).
- [E] 15:45 canon hy31_mv6 done (~600 s this time, $0.525; tally $1.745), canon hy31_mv4 running (tally $2.27 when billed).
  trellis2_front by looking: plausible front, hue drift (purple pants, grey jacket), invented back; worse than Hunyuan mv.
- [E] mesh2vox.py `paint` = experimental repaint of the voxel surface with the sprite's own pixels (best-facing view per voxel):
  body/back get the sprite shading back; the FACE turns to patchwork (views disagree) -> face must come from Unit A's face rig.
- [E] outputs per model in engine/out/review/chars3d_r7/gen3d/<name>/ (dir_*.png, between_*.png, clay.png, raised.png,
  closeups_*.png, paint_390*.png, vox_{250,390}{,_clean,_paint}.npz, info.json incl. slice-blob separation).
State 17:45 (Unit B): full run.sh finished (6 min): identity max diff 0 (default mode: 12 bench + 2 show stills; Charlie / Max in r7
  mode), all sheets regenerated. Perf (models_shots --perf 150:150.5, 1080p): GPU render 14.8 -> 15.5 ms/frame, show init 22.3 -> 26.1 s
  (two Jade variants at ~1.1M voxels). Reported to the coordinator; next = Jade's review, wiring Unit A's face, then polish list above.
- 17:45 Unit B (body) DONE (coordinator looked at r6_vs_r7_up.png + ctx_101.5): big step up (neck, sloped shoulders, open
  jacket over crop top, headphones, round patch, wide-leg pants, fingers, 6.1 heads, ~350 voxels tall, r6 pixel-identical).
  Coordinator notes for a polish pass: hair-down in the 101.5 close-up reads as a big dome; pants go saturated blue under
  the show look; face still the r6 mask. Unit F launched: wire jade32.js into r7 (FACEDESIGN C|B|A, FACEJAW r6|wide, emote
  API, --faceemote dev override) -> engine/out/review/chars3d_r7/face3d/. Still running: Unit E (fal.ai gen3d).

## Unit F (face wiring)
- start: backups of heroes.js, jade_r7.js, r7kit.js, voxfig.js, render.js, models_shots.js, bench.js, figure.js in engine/out/bak_r7_face/
  (pre-edit state of this unit). Plan: new module src/core/heromodels/face32.js (switches FACEDESIGN / FACEJAW / FACEEMOTE, JS port
  of face32.py resolve + compose, the bake decal, faceRig32); hooks in jade_r7.js (bake + palette + jaw) and heroes.js (rig dispatch).
  Lattice note: grid row r = fine lattice row j = 233 - r in head space (voxel centres 93.4 .. 76.2), column c = lattice k = 15 - c.
- [E] 15:54 canon hy31_mv4 done (534 s). FINAL TALLY $2.27 of $10 (listed prices; 6 calls: hy31 x4 = 1.95, trellis-2 0.30, trellis multi 0.02).
- [E] Canon verdict (by looking): 6 views fight (headphones become chest discs + ear blobs, chest dot and cap colours lost);
  4 views (front/back/left/right) is better (headphones round the neck, chest dot, bun) = headline `canon_hy31_mv4`. Neither keeps
  the back dot / RARE EARTH / arm patch in the texture (stripe wraps the whole back; mv4 invents orange shoulder yokes); the
  `paint` variant restores the back print from the sprite. Face in both = generic 3D face (mv4 a bit stern), hair = flat black.
- [E] Rig split: legs are two blobs from the floor to ~35% height (crotch); arms never separate from the torso in horizontal
  slices (puffy sleeves touch the body, hands touch the thighs); collar is the narrowest slice (~44% of the head area).
- [E] Re-render everything offline: engine/out/review/chars3d_r7/gen3d/run.sh. DONE; report handed back.
- 18:30 Unit E (fal.ai gen3d) DONE, $2.27 spent (listed prices, 6 calls). Headline engine/out/review/chars3d_r7/gen3d/canon_hy31_mv4/
  (Hunyuan3D v3.1 Pro, canon sprite, 4 views). Good body geometry consistent at any angle; face generic, hair flat black, back
  print lost (sprite repaint brings body detail back but patchworks the face), arms fused to the torso (not riggable as is).
  Tools tools/sprites/gen3d_fal.py, mesh2vox.py. Coordinator view: hand-built r7 stays the hero model; gen3d = body-shape /
  fold reference, and worth one more try from a wide A-pose or T-pose input if Jade wants generated geometry.
- [F] WIRED. New src/core/heromodels/face32.js (switches FACEDESIGN C|B|A, FACEJAW r6|wide, FACEEMOTE; resolve / compose port;
  paintFace32 bake decal; paintProfile32 (M.post); faceRig32). Hooks: jade_r7.js (palette + faceChin + paintFace32 + M.post + M.faceRig),
  heroes.js makeRig (M.faceRig dispatch), voxfig.js (forced emote applied at build), render.js + tools/models_shots.js
  (--facedesign / --facejaw / --faceemote). Lattice check (face3d/check_grid.mjs + .py): 308 states x 2 variants x designs C / B / A,
  every rig cell == face32.py compose(), 0 mismatches. Face volume has rows 0..42 only (the chin row 43 is not on the lattice).
- [F] r6 identity after the edits: 12 bench views + show stills 101.5 / 150.5 vs body/work/ident/pre: max diff 0 (face3d/ident/post).
- [F] bench renders + sheets in out/review/chars3d_r7/face3d/ (emotes_/lipsync_/blink_/look_/views_ C and B, B_vs_C, jaw_r6_vs_wide,
  design_A); show stills in face3d/show/. Remaining: look at the show stills, run.sh, report.
- [F] DONE (Unit F). Re-run: bash engine/out/review/chars3d_r7/face3d/run.sh [fast]. Outputs in face3d/: emotes_{C,B}.png,
  lipsync_{C,B}.png, blink_{C,B}.png, look_{C,B}.png, views_{C,B}.png, B_vs_C.png, jaw_r6_vs_wide.png, design_A.png,
  profile_mark_C.png, show_faces.png (crops of show/*.png at 101.5 / 150.5 / 156), show_seq_101.png (show-driven look changes).
  Example: node render.js --show main --res 1920x1080 --look k08b+cs --fig native --figscale 1.3 --figres 2.5 --figdesign r7
  [--facedesign B] [--facejaw wide] [--faceemote smile] --stills 101.5:x.png
- [F] Verified by looking: all 8 emotes, 7 visemes, blink steps, look directions on C and B match the 2D sheets (front); 3/4 views
  wrap the outer eye columns 0..2 / 29..31 one to two voxels round the cheek corner with no cut-off, so the r7 head was NOT changed.
  r6 identity max diff 0 (12 bench + 2 show stills); Charlie / Max in r7 mode max diff 0. Show: forced emotes and show-driven look work.
- [F] Open / candid: body skin colour moved to the data's #f4ceb0 (was #f2c8a6) with the face palette; the face volume has no
  row 43; profile eye mark is mostly behind the temple hair and has a 1-voxel skin gap to the eye corner; in pure profile an open
  eye is only a white sliver; in-show viseme path checked through the API shape (bench + lattice), not on a sung show frame; A
  falls back per layer (blink 1 -> soft, vowels -> sing); FACEEMOTE drops the show's blink / viseme (keeps look); pre-existing:
  light speckle lines in the hair at 101.5, 99 shows Jade from behind.
- 19:00 Unit F (face wiring) DONE: engine/src/core/heromodels/face32.js; switches --facedesign C|B|A, --facejaw r6|wide,
  --faceemote <name>; lattice check 0 mismatches vs face32.py; r6 pixel-identical. Out engine/out/review/chars3d_r7/face3d/
  (show_faces.png, emotes_C/B.png, jaw_r6_vs_wide.png). r7 Jade skin moved to #f4ceb0 with the face palette.
  Coordinator notes: hair-down still a dome with light speckle lines at 101.5; r6 jaw shows a cheek/chin notch in 3D (wide
  reads better); mouth sits close to the chin. 3D renders added to the review page (same URL). WAITING on Jade: face B/C,
  jaw, hair-down direction; then polish pass, then Max and Charlie at the same proportions.

## r8 face (copy PixelLab)
Jade 2026-11-24 on r7 face review: "face: mix / jaw: wider / hair down: needs work; none of the 3d faces look right, though the
wider chin looks better... work on a version that simply copies the pixellab face". Later (via coordinator): r7 faces read too
skull-like / uncanny; wants a CUTE cartoon character (soft round cheeks + jaw, big readable eyes, small features, no sunken
sockets / hard cheek or brow shading); include >=1 generative-face candidate (Hunyuan hy31_mv6 etc.). Out:
engine/out/review/chars3d_r7/face_r8/, page source docs/pages/r8_face_review/ (coordinator publishes).
- Research (sonnet subagent, live 2026-11-24): Cloudflare Workers AI has NO 3D / multi-view / texture models. fal: retexture
  endpoints exist: meshy/n1/retexture ($0.30, mesh + 1-4 view images, keeps UVs), meshy/v6|v7/retexture ($0.30), fal-ai/trellis-2/
  retexture ($0.20-0.24), hitem3d/hi3d/texture ($0.02/credit, credits/run unknown); image-to-3D as before (hunyuan v3.1 pro $0.375
  +0.15 mv, hunyuan3d v2 turbo $0.14, meshy v6 image-to-3d). All re-synthesize; none projects pixels faithfully. Verdict: own
  nearest-neighbour projection of the sprite face for the copy; generative only as the "smooth face" alternative.
- Coordinator updates (2026-11-24): Jade says gen3d/hy31_front face (raw/clean 390 voxelizations) "actually pretty good" ->
  LEAD candidate = graft that head onto the r7 body; canon modelled bun pencils (hex yellow body, ferrule, rounded cap; blue +
  pink caps, X through the bun, caps up) replacing the mesh's baked ones; drop freckle specks; hair-down variant just as cute
  (own page row). Then same treatment for Max (max_v2) + Charlie (charlie_v3, keeps cap), page docs/pages/r8_cast_review/.
  fal cap ~$30 total for the three. Message coordinator when Jade's page source is ready.
- PixelLab face states made (edit_image_pro_flash on a 64px head crop, 5 gens each, palette-corrected): face_r8/work/pl/
  {blink,smile,sing,laugh,sing_soft,surprised}.png (+ up15.png = image_to_pixelart 96px). Laugh/sing/blink good, smile weak.
- fal launched (bg): canon hy31_front (full body, $0.375), canon_head hy31_front + hy31_mv6 (head-only crop 88,0,168,80 x14;
  $0.375 + $0.525). gen3d_fal.py: prep --crop/--scale added, CAP_USD 17.
- Graft plan: tools/sprites/graft_head.py resamples gen vox_390(+clean) into r7 head space (scale 0.419 u/vox from face
  height 42 vox -> 44 rows; chin y298 -> 76.2, face front z~71 -> x 7.6), strips pencils, de-speckles, quantizes ->
  engine/src/core/heromodels/faces/gen_<tag>.js; jade_r7.js uses it behind FACEDESIGN G*.
- Directions so far (Jade via coordinator, 2026-11-24): (1) cute cartoon, not skull/uncanny: soft round cheeks + jaw, big
  readable eyes, small features, no sunken sockets / hard shading; (2) hy31_front face at 390 = lead; (3) canon modelled bun
  pencils, never the mesh's; (4) cute hair-down variant with its own page row (front/3-4/side/back + mid-shot); (5) Max +
  Charlie next (docs/pages/r8_cast_review/); (6) fal cap lifted: $100 on account, log every cost, warn before ~$90.
  gen3d_fal.py CAP_USD now 90.
- fal requests (ledger engine/out/review/chars3d_r7/gen3d/raw/ledger.json; out = raw/<tag>/<name>/):
  canon/hy31_front DONE $0.375 (request id in raw/canon/hy31_front/request_id.txt); canon_head/hy31_front submitted $0.375;
  canon_head/hy31_mv6 queued $0.525. Tally at 15:06 = $3.02 (incl. r7's $2.27).
- PixelLab job ids (face states, head64 crop, 5 gens each): blink 16e13543, smile d83706a9, sing e6ac4299, laugh c3b652c4,
  sing_soft 5939dbcb, surprised 65d4cc06; up15 87aaf838 (1 gen). Files in face_r8/work/pl/.
- Tool written: tools/sprites/graft_head.py (not yet run). NEXT: run on hy31_front (raw + --clean, + --down), look at
  face_r8/work/graft_*.png, then wire FACEDESIGN G in jade_r7.js.
- 15:20 graft done for hy31_front: faces/gen_hyf_{raw,clean,raw_down,clean_down}.js (+ work/graft_*.{png,json,npz}); scale
  0.429 u/gen-voxel (face 42 gen vox -> 44 rows: in-engine face density ~= 408-equivalent, i.e. >= the 390 Jade liked, at the
  normal 0.4 lattice: NO extra cost). Front grids for state edits: tools/sprites/genface_front.py -> work/gs/<tag>_front.png.
  New engine module src/core/heromodels/facegen.js (FACEDESIGN G = raw, GC = clean; genHeadPrim, genFaceRig, genResolve).
- PixelLab state edits on hyf_raw front (5 gens each): blink 4cfd2b63, half a629567a, smile 1ca614c4, laugh 46edeedb,
  A 2a336a7d, O c6960827, E 9eac9034, surprised f299068d. (clean: same prompts, after.)
- 16:10 STATE: lead candidate G WORKS in-engine. FACEDESIGN G (raw 390, flat face plate), GC (clean 390, plate), GS (raw,
  sculpted generated face surface: shows voxel terraces / nose shadow in 3/4, less cute). Files: tools/sprites/graft_head.py
  (--flat --clean --down --ears --skin --blush), genface_front.py, genface_states.py; engine facegen.js (+ faces/gen_*.js,
  faces/genstates_*.js), hooks in jade_r7.js (GD branch, hairDown8 long-hair SDF, M.partLook), heroes.js pencilGeo8 (hex
  pencils, M.bunPencil.shape 'r8'), sdf.js voxelizeParts M.partLook. Backups of pre-r8 heroes/jade_r7/sdf in
  face_r8/work/bak_*.js. Bench: face_r8/bench8.sh <out> turn|states|mid --facedesign G ; sheets: face_r8/sheet8.py.
  Rebuild data: graft_head.py hy31_front --flat [--clean] [--down] --tag hyf_{raw,clean}[_down]; --tag hyf_sculpt[_down]
  (no --flat); genface_front.py <tag>; genface_states.py hyf_raw ; hyf_clean --src hyf_raw ; hyf_sculpt --src hyf_raw.
  (states edits in work/gs/hyf_raw_*.png were made on hyf_raw_front_pre.png = the pre-skin-pass front.)
- fal: canon_head/hy31_mv6 DONE $0.525; tally $3.545. mesh2vox vox running on canon/hy31_front + canon_head runs (bg).
- NEXT: mid/context renders (render.js stills 101.5/150.5 with --facedesign G), r6 identity check, review page.
- 16:30 r6 identity re-proven after r8 edits (face_r8/ident/ident.log): 12 bench + 2 show stills max diff 0; Charlie/Max in r7
  mode max 0. Bun pencil len 16.5. Candidate GK = canon re-run (gen3d/canon_hy31_front, mesh2vox vox 390) grafted --flat
  (faces/gen_hyk*.js); PixelLab edits on hyk front: blink f6a43b5b, half 2156cb27, smile 7dc7d9b2, laugh 9a25db02, A d85d785b,
  O 098e1a1f, E 5115ef7e, surprised b26ca32e (save as work/gs/hyk_<state>.png, then genface_states.py hyk).
  Show stills rendering (bg) -> face_r8/work/show/{G,GC,GS}_{099.0,101.5,150.5,156.0}.png + G_smile_*.
- 17:05 JADE r8 PAGE SOURCE READY (not published): docs/pages/r8_face_review/index.html + img/ (built by
  engine/out/review/chars3d_r7/face_r8/make_page.py; deliverable sheets face_r8/{turn,states,card}_*.png, show_*.png, pencils.png).
  Candidates: G (lead, raw 390 on flat plate), GC (clean), GK (canon re-run, PixelLab states of its own), GS (sculpted).
  Show stills face_r8/work/show/{G,GC,GK,GS}_{099.0,101.5,150.5,156.0}.png. Spend: fal $3.545 total ($1.275 this round);
  PixelLab ~111 gens this round. Known: grafted head ~15% bigger than r7's (head-size question on the page); GC ears reddish;
  3/4 shows the face plate's side streaks (front projection on the corner columns); GK bun hair plain black.
- NEXT: Max + Charlie (same treatment): Hunyuan front-only from max_v2 / charlie_v3 south sprites, graft onto their models
  (r6 heroes.js max()/charlie() are not r7 designs: they need an r7-style switch of their own), clean modelled guitar / cap,
  page docs/pages/r8_cast_review/.
- 17:15 cast: fal hy31_front submitted for max_v2 and charlie_v3 (88px south sprites x14; $0.375 each; out gen3d/raw/<tag>/hy31_front).
- 17:30 coordinator published the r8 page. Coordinator's own notes (fix on Jade, do NOT carry to Max/Charlie): (1) flat plate
  smears into vertical streaks at 3/4 / other side (texture stretched along depth on cheek + jaw); (2) in-cut 101.5 hair-down
  crown reads as a ribbed terraced beanie; (3) bun side view: sharp wedge spike at the back of the bun. Fixing: (1) only the
  front-most plate voxel takes the front colour, deeper ones skin/hair; (2) crown covered by tube locks from the part line;
  (3) graft cuts hair behind x < -12.2 above y 97.
- 17:50 max_v2 hy31_front DONE (/bin/bash.375, tally .92); mesh2vox -> gen3d/max_hy31_front/vox_390.npz. Jade run.sh (all candidates rebuilt with coordinator fixes) running in bg -> face_r8/work/run_all.log.
- 18:10 cast: 88px gen faces are unusable (Max's eyes = black blobs). Made 256px cute-face fronts in PixelLab: image_to_pixelart
  (faithful, jobs 8b5af592 max / 4a66028b charlie, 1 gen each) then edit_image_pro_flash "cute cartoon face" (593cdd60 max /
  7cfc3421 charlie, 9 gens each) -> cast_r8/work/pl/{max,charlie}_cute256.png. fal hy31_front on those (tags max_cute,
  charlie_cute, $0.375 each) running -> cast_r8/work/fal_cute.log. charlie_v3 88px run ($0.375) also billed (tally ~$4.30 + 0.75).
  graft_head.py got --scale --hair_lum --hair_rb --nobun for the cast.
- 18:30 Jade run.sh re-run with the coordinator fixes (plate streaks: deeper plate voxels plain fill; crown tube locks on hair
  down; bun wedge removed by opening, --bun_open 7 --bun_back -8) -> page images in docs/pages/r8_face_review/img updated.
  Cast engine hook: src/core/heromodels/cast8.js (castHead8: Max / Charlie head swap + modelled flat cap), switch FACEDESIGN
  G8 (= Jade G + cast heads; facegen.js CAST8), hook line in heroes.js nativeModel (r7 mode only). Placeholder data
  faces/gen_{max,charlie}_cute.js + genstates_* until graft. Waiting on fal max_cute / charlie_cute.

### r8 CHECKPOINT 18:45 (paused for Jade's notes on the r8 page; do NOT touch Jade's head files until they arrive)
- Jade r8: DONE and published by the coordinator (v2 = re-renders with the coordinator's 3 fixes). Candidates G / GC / GK / GS,
  FACEDESIGN switch (facegen.js). Rebuild everything: bash engine/out/review/chars3d_r7/face_r8/run.sh [fast].
  Jade head files (frozen until her notes): tools/sprites/graft_head.py, genface_front.py, genface_states.py,
  src/core/heromodels/{facegen.js, jade_r7.js (GD branch + hairDown8), faces/gen_hyf_*, gen_hyk*, genstates_*}, heroes.js pencilGeo8.
- fal ledger (gen3d/raw/ledger.json) total $4.67 listed incl. in-flight; runs this round: canon/hy31_front, canon_head/hy31_front,
  canon_head/hy31_mv6 (unused so far), max_v2/hy31_front + charlie_v3/hy31_front (88px: face unusable), max_cute/hy31_front
  (request 01a20f7b-f727-76a1-83af-568547285520, IN FLIGHT), charlie_cute/hy31_front (queued after max_cute, $0.375).
  Watcher: background bash waits for 2 'done' lines in engine/out/review/chars3d_r7/cast_r8/work/fal_cute.log.
- PixelLab: nothing in flight. Cast jobs: image_to_pixelart 8b5af592 (max) / 4a66028b (charlie); cute-face edits 593cdd60 (max)
  / 7cfc3421 (charlie) -> cast_r8/work/pl/{max,charlie}_cute256.png (+ *_cute_rot/ as the prep src).
- Cast engine state: cast8.js + heroes.js hook (r7 mode + FACEDESIGN G8 only); faces/gen_{max,charlie}_cute.js and
  genstates_{max,charlie}_cute.js are PLACEHOLDERS (empty head) -> G8 renders Max / Charlie headless until grafted. r6 and r7
  (non-G8) Max / Charlie untouched (cast8 returns early). Bench: cast_r8/bench_cast.sh <out> turn|mid|trio [--facedesign G8].
- EXACT NEXT STEP (cast): when fal_cute.log shows both done: mesh2vox vox for each (--yaw 0 --heights 390 --src
  cast_r8/work/pl/<n>_cute_rot), then graft_head.py <n>_cute_hy31_front --flat --nobun --tag <n>_cute --blush 0.18 (Charlie:
  --hair_rb 70 so brown curls stay; his gen cap is stripped as non-hair above the hairline, cast8 flatCap8 replaces it), then
  genface_front.py <tag>, PixelLab state edits on work/gs/<tag>_front.png (same 8 prompts as Jade), genface_states.py <tag>,
  bench_cast.sh turn/mid/trio --facedesign G8, page docs/pages/r8_cast_review/. Open: bodies are still r6 (4.9 heads, chunky)
  vs Jade r7 6.1 heads -> proportions only match after a Max/Charlie body pass (Unit-B-sized job); guitars kept as r6 items.
  Re-prove r6 identity after (face_r8/ident commands in face3d/run.sh style).
- 19:00 PAUSED (clean point). fal max_cute + charlie_cute DONE ($0.375 each; ledger tally $5.045). mesh2vox vox done ->
  gen3d/{max,charlie}_cute_hy31_front/vox_390*.npz. First grafts written (faces/gen_{max,charlie}_cute.js, G8 only):
  Max OK-ish but auto scale 0.463 (fringe hides the hairline) -> head too big and clipped by the graft box: re-run with
  --scale ~0.40 and a bigger box; Charlie FAILED: landmarks() took the beige cap as skin (chin 365 / hair 392) -> needs a
  landmark override (e.g. --chin/--hair/--front/--xc args) or a skin test that excludes the cap's beige. genstates_* for both
  are still placeholders. Next steps otherwise as in the 18:45 checkpoint.

## r8b mix
Jade r8 review (2026-11-24): "face: mix / head size: as is / hair down: fine / bun pencils: fine / notes: G's face looks most
'correct' and sometimes GC is better but only because the whites of the eyes are whiter than G's, which sometimes makes them
skin-toned. I would like the face to have some dimensionality, not completely flat, but not as weird / exaggerated as the GS which
has a too large (not Asian) nose, though the chin and cheek shape are acceptable." Task: FACEDESIGN GM (+ GM2 depth variant):
G colours + forced white sclera (all states) + gentle sculpt from GS's smoothed surface (nose removed, tiny parametric nose, no
sockets) + smooth normals on the face (no terraces); local page docs/pages/r8b_face_local/index.html (NOT published).
- 2026-11-24 (start) plan: graft_head.py --mix W (blend flat plate -> smoothed generated surface, nose inpainted, monotone rows,
  small nose bump) + --white (sclera -> fixed white palette entry); genface_states.py --white; facegen.js GEN.GM/GM2 with
  smooth:true -> genFaceRig smooths the face-region normals. Tags hyf_mix / hyf_mix2 (+ _down).
- 15:55 GM/GM2 working: graft_head.py --mix/--white (+ mix step-side fill = column skin), genface_states.py --white, facegen.js GEN.GM/GM2 smooth:true + smoothFaceNormals, jade_r7.js partLook smooth (ao .05 edge .01). Rebuild: bash face_r8/run_mix.sh [show]. NEXT: inspect renders, show stills, page.
- 15:57 smoothFaceNormals = per-vertex corner normals (R 4), face + ears; stripes gone in 3/4. Running run_mix.sh show (bg).
- 15:58 page builder written: face_r8/make_page_r8b.py -> docs/pages/r8b_face_local/ (local only, NOT to publish). NEXT: after run_mix.sh show finishes, look at states/show, run page builder, r6 identity (face_r8/ident style).
- 16:01 r8b DONE. GM (mix 0.55) + GM2 (mix 1.0): turn / states / mid bench + show stills 101.5 / 150.5 / 156.0
  (face_r8/work/{GM,GM2}/, work/show/GM*_*.png). Eye whites = fixed #fdfdfb palette entry (44 cells) + eye-layer state cells snapped
  to it (genface_states.py --white); read white in all states. Smooth per-vertex face normals (facegen.js smoothFaceNormals) remove
  the 3/4 terraces / streaks. LOCAL page: docs/pages/r8b_face_local/index.html (+ img/, 544 files, 24 MB; built by
  face_r8/make_page_r8b.py; NOT published). Rebuild all: bash face_r8/run_mix.sh show. r6 identity re-proven
  (face_r8/ident_r8b.sh -> ident_r8b.log: 14 r6 + 6 r7 Charlie/Max + 16 G-turn images, all max diff 0). Spend: fal $0, PixelLab 0.
  Known: GM2's k-means palette gives a browner iris than GM; GM's 'determined' half-lid is brownish (PixelLab edit as in G).
  NEXT: wait for Jade's r8b notes (paste-back "r8b face review: face / notes").

## r8c hair down
Jade picked GM (best across all). Note: 'for hair down, something about the hair shape is weird'. Coordinator: crown = flat-topped
block (fez), box/tombstone silhouette, ear pokes through in side view, thin slab curtains. Task: GMd1 / GMd2 hair-down redesign
(face / bun-up / pencils unchanged), page top section 'r8c: hair down', paste-back 'r8c hair review: pick / notes'.
- 16:22 jade_r7.js hairDown8c(style) (dome + centre part + part-to-side locks + crown-to-back locks + nape fill; tone
  strands strandC/clump for HC), facegen.js GEN.GMD1/GMD2 = GM + hair 'd1'/'d2'. Backups work/bak_{jade_r7,facegen}_r8b.js. First renders.
- 16:27 hairDown8c iterated: graft updo remnants behind x<-3 dropped for GMd* (genHeadPrim keep; removed the back seam / brown nape band), nape tuck, front locks drape over the jacket front, tone strands split at x -6.5 (no seam). Rendering states + show stills.
- 16:30 hair dome half-smoothed normals for GMd* hair-down only (genFaceRig opts.hairSmooth; w 0.5, y damped) -> in-cut crown no longer white terrace rings, no glossy helmet. Full rebuild: bash face_r8/run_r8c.sh ; identity: bash face_r8/ident_r8b.sh > ident_r8c.log
- 16:34 r8c DONE. GMd1 / GMd2 (FACEDESIGN GMd1/GMd2; GM face + bun + pencils unchanged): turn, states, mid, show 101.5/150.5/156.0 in face_r8/work/GMD{1,2}/ + work/show/. Page docs/pages/r8b_face_local/index.html: new top section 'r8c: hair down' (GM before vs GMd1 vs GMd2 per view), rest kept, paste-back 'r8c hair review: pick / notes'. Identity (ident_r8c.log): 52 images max diff 0 (14 r6 + 6 r7 Charlie/Max + 16 G turn + 16 GM turn). Spend: $0. Known: GMd1 vs GMd2 differ mostly at the ends; in-cut crown still shows faint step lines (k08b edge look); falls are straight-sided. NEXT: Jade's r8c pick.

## r8 cast: Max
Jade approved the GM face / GMd2 hair-down treatment; "go ahead and have agents start working on charlie and max". This agent = MAX
(Charlie agent runs in parallel; a third agent fixes Jade's headphones). Recipe: hy31_front graft at ~390 density, --white sclera,
--mix ~0.55 gentle sculpt, smooth face normals, low head AO / edge, PixelLab state edits, round real-hair shape. Then an r7-style body
(6.1 heads, Jade's proportions + style, Max's outfit) behind FIGDESIGN r7, guitar working. Page docs/pages/r8_cast_local/max.html (LOCAL).
- (start) plan: graft_head.py gets additive --box (bigger lattice box) ; re-graft max_cute with --scale ~0.40 --mix 0.55 --white;
  cast8.js/facegen.js: new FACEDESIGN for the cast GM recipe; max_r7.js = new r7 body for Max (own file).

## r8d headphones
Jade picked GMd2 for hair down. Note: 'the headphones appear to not be attached to anything (headband missing)'. Cause: the band was
pure black (hpBand) running at |z| ~6 just outside the white band collar, so it vanished against the black high neck and the black
hair (hair down hides the back ring entirely), and from the front only the cups showed.
- 16:52 jade_r7.js HP8 (GM family only, via genData(false).smooth): silver slider arms ('snap') from each cup's top rim up
  beside the neck, then a charcoal band (new material hpBand8 #232329, ramp) arcing outside the band collar round the back of the
  neck (under the hair-down hair); old r7 tube + ring skipped when HP8. Before renders saved in face_r8/work/r8d_before/.

## r8 cast: Charlie
Task (coordinator, 2026-11-24 ~16:50, Jade approved GM): Charlie gets the GM recipe (hy31_front face ~390, fixed white sclera, --mix 0.55,
smooth face normals, low AO, PixelLab states) + modelled flat cap with curls under it + an r7-style body (~6.1 heads, his own outfit),
behind FIGDESIGN r7 + FACEDESIGN GM8 (= Jade GMd2 + the r8 cast). Local page docs/pages/r8_cast_local/charlie.html (NOT published).
- 16:58 graft_head.py: added --lm xc,chin,hair,front (landmark override) and --freckle_max (default 6 = unchanged). Charlie graft:
  graft_head.py charlie_cute_hy31_front --lm 87.5,310.5,354.5,74.5 --scale 0.35 --nobun --mix 0.55 --white "#fdfdfb" --blush 0.18
  --hair_rb 70 --freckle_max 40 --tag charlie_gm ; then tools/sprites/charlie_fix8.py charlie_gm (jaw outline + mouth-corner dots ->
  skin). scale 0.35 = face width / chin-eye distance matched to Jade's graft (0.429 on her gen). PixelLab base edit (mouth + brows)
  job 20522762 in flight -> work/gs/charlie_gm_front_base.png. NEXT: apply base, 8 state edits, facegen GM8 + charlie_r7.js body.
- 17:00 facegen.js: GEN.GM8 = GMd2 (Jade) and export CASTGM8 (GENDESIGN === 'GM8'). NOTE FOR THE MAX AGENT: GM8 is the shared cast switch
  (Jade GM/GMd2 + both cast members); Charlie hooks in heroes.js nativeModel via CASTGM8 -> charlie_r7.js. Max can hook the same flag.
- 17:20 PixelLab (Charlie GM): base edit 20522762 (mouth + clean eyes; brows hand-painted) -> work/gs/charlie_gm_base.png, applied to the
  graft by charlie_fix8.py <tag> <png>; state edits on the new front (5 gens each): blink c53119cb, half d58cf379, smile 6ba98c13,
  laugh e6d401e7, A eb60a8e9, O 7c08e379, E f20dfa13, surprised a8bff636 -> work/gs/charlie_gm_<state>.png; genstates_charlie_gm.js.
  Rebuild whole head: bash engine/out/review/chars3d_r7/cast_r8/work/charlie/graft.sh. NEXT: charlie_r7.js body + head hook.
- 16:56 r8d DONE. Re-rendered GM / GMd1 / GMd2 (turn, states, mid, show 101.5/150.5/156.0) with the new headphones (face_r8/run_r8d.sh). Page: new top section 'r8d: headphones' (GMd2 + GM bun before/after: front, 3/4, side, back, 1:41.5, 2:30.5); paste-back 'r8d review: headphones / notes'. Identity ident_r8d.log: 36 images max diff 0 (r6 14, r7 Charlie/Max 6, G turn 16). GM2 page images are pre-r8d (stale headphones). Spend $0. Files touched: jade_r7.js only (HP8 block, RAMP hpBand8, chestMats), face_r8 scripts/page. NEXT: Jade's r8d check.
- 17:05 Max head: graft_head.py +--box (default unchanged). graft max_cute_hy31_front --nobun --scale 0.40 --mix 0.55 --white '#fdfdfb'
  --blush 0.18 --box=-28,16,124,18 --tag max_gm. Generated eyes were black blobs -> PixelLab neutral edit on work/gs/max_gm_front.png
  (job 45c557b9, 5 gens: white sclera, brown iris, soft smile) + hand nose fix -> work/gs/max_gm_neutral.png, baked back with NEW
  tools/sprites/genface_bake.py max_gm <png> --ears --hair_sigma 1.4 (ears/temples clean skin, nape collar junk removed, hair volume
  smoothed; prebake kept as work/graft_max_gm_prebake.*). Then genface_front.py max_gm.
  Body: NEW src/core/heromodels/max_r7.js (r7 proportions, striped untucked shirt, rolled sleeves, strap, straight jeans, sneakers,
  hair tone ramps on the graft hair mats, hand7 copy). heroes.js: maxR7 when FIGDESIGN r7 + CASTGM8 (Charlie agent's shared switch
  GM8); Strat via M.strat (gscale 0.93/K7) + voxfig.js mesh scale (N.strat.gscale only). Bench: cast_r8/max8/bench_max.sh <out>
  turn|full|mid|states|trio|duo --facedesign GM8. NEXT: PixelLab state edits (8) on max_gm_front.png -> genface_states.py max_gm --white.
- 17:55 ENGINE WORKS: src/core/heromodels/charlie_r7.js (charlieR7: r7 skeleton/K7, tee + strap + slim jeans + cuffs + boots, graft
  face/fringe in front + MODELLED curls/skull behind, modelled flat cap flatCapR7, nohat curl dome, springs cap/capBrim, M.acoustic8
  guitar at r6 world size). heroes.js: import + branch (charlie* && r7 && CASTGM8) + M.acoustic8 override of native.acoustic (gk).
  voxfig.js: holder.userData.gk + playGuitar47 / guitarPick47 u *= gk (gk undefined elsewhere = unchanged). facegen.js: genFaceRig
  opts.smooth8 {y0, hairW} (defaults = old values). Bench: cast_r8/charlie/bench_charlie.sh <out> turn|full|mid|states|nohat|trio|guitar
  (default --facedesign GM8; --facedesign GMD2 = r6 Charlie for compare); sheets: cast_r8/charlie/sheet.py.
  Head scale raised 0.35 -> 0.38 after trio check (face was narrower than Jade/Max). The 0.35 PixelLab edits are in work/gs/charlie_s035/
  (now stale). Redoing base edit (job 4b8977a8) + 8 states at 0.38. NEXT: graft.sh, states, then full/mid/states/trio/guitar renders, page.
- 17:40 Max: states DONE (PixelLab edits on max_gm_front.png, 5 gens each: blink c96fcd9b, half 9b7af0d7, smile 86f13fd2, laugh 8ad1cd1f,
  A 4e112822, O 709cbb72, E cc59733c, surprised 395ccf6a -> work/gs/max_gm_<state>.png; genface_states.py max_gm --white).
  Strat now uses Charlie's gk mechanism (heroes.js native.strat.gk, voxfig.js userData.gk; my earlier mesh-scale edit reverted).
  Renders in cast_r8/max8/w/{full,turn,mid,states,trio,duo}. Known: blink / closed states leave 1-2 light specks at the bottom of
  each eye (same rig artefact as Jade's GM blink: dark specks there). Show stills running -> max8/show/{GM8,GMD2}_{108.9,112.5,115.0,148.6}.png.
  NEXT: r6 compare renders (--facedesign GMD2), sheets, page docs/pages/r8_cast_local/max.html, r6 identity proof.
- 18:15 Charlie head at 0.38 done: base edit 4b8977a8 (incl. brows); states blink d4d26874, half 560ed9dc, smile eed1c630, laugh f7663390,
  A c8aa8140, O 1978be1e, E 61aa513f, surprised c6bee9ef (5 gens each; PixelLab total this unit ~95 gens). Smile layer weak (4 cells:
  genface_states rejects pink-on-skin as drift). All renders: bash cast_r8/charlie/run_all.sh show -> cast_r8/charlie/r/ (log r/run_all.log).
  In-cut times with Charlie: 101.5 (two-shot with Jade), 150.5, 156.0 (guitar). NEXT: inspect renders, iterate, page, r6 identity.
- 18:05 Max: r6 identity re-proven (cast_r8/max8/ident_max8.sh -> ident.log: 14 r6 + 6 r7-mode Charlie/Max + 16 G-turn, all max 0).
  In-cut stills (GM8 vs GMD2 = r6 Max) at 84 / 99 / 119 / 159 s in max8/show/ (94 and 108.9 are 2D cards). NEXT: final renders -> page.
- 18:45 renders + in-cut look good (101.5/150.5/156 show stills r/show/GM8_* vs GMD2_*). Tweaks: cap palette darker (was near-white in
  the haze), tee tone k 0.55 (chest terrace rings), sideburn slab on the cheek dropped. run_all.sh show re-running; then
  make_page.py (-> docs/pages/r8_cast_local/charlie.html), ident.sh (r6 identity), index.html if max.html exists.
- 18:20 Max r8 DONE. LOCAL page docs/pages/r8_cast_local/max.html (+ img/max_*, 74 jpgs; builder cast_r8/max8/make_page_max.py),
  paste-back "max review: face / body / notes". Final renders cast_r8/max8/final/{turn,full,mid,states,trio,duo}, r6 compare
  max8/r6/*, show stills max8/show/{GM8,GMD2}_{084,099,119,159}.png. Spend: fal $0 (re-used max_cute_hy31_front); PixelLab 9 jobs x 5 = 45 gens.
  index.html not written (charlie.html not there yet; the Charlie agent finishes second -> writes index linking both).
  Rebuild Max head: graft_head.py (cmd at 17:05) -> genface_front.py max_gm -> [the neutral edit max_gm_neutral.png applies to that front]
  -> genface_bake.py max_gm work/gs/max_gm_neutral.png --ears --hair_sigma 1.4 -> genface_front.py max_gm -> genface_states.py max_gm --white.
  Open: blink specks (shared rig artefact, facegen genFaceRig), smile state subtle, strap end loops below the hem at his right hip in side view.
- 19:20 r8 Charlie DONE. Page (LOCAL, not published): docs/pages/r8_cast_local/charlie.html (+ img/charlie_*, built by
  cast_r8/charlie/make_page.py; notes in cast_r8/charlie/notes.html); index.html written (links max.html + charlie.html).
  Renders cast_r8/charlie/r/ (rebuild: run_all.sh show). r6 identity re-proven (cast_r8/charlie/ident.log): 14 r6 + 6 r7 Charlie/Max
  (non-GM8) + 16 Jade G turn, all max diff 0. Spend: fal $0 this unit; PixelLab ~95 gens (2 base edits + 16 state edits).
  Known weak: smile state subtle; curls read as round bumps up close; 1:41.5 ladybug floats above the lower cap (scene offset);
  thrown cap prop still r6 design. NEXT: Jade's "charlie review: face / body / notes".

## r8e anime: Max
Coordinator (Jade): Max must evoke her anime turnaround inputs/max-anime.png (short straight slightly tousled black hair + light
fringe, calm gentle face, slim, lanky; stripe shirt loose/untucked, rolled sleeves, navy strap, natural-wood Strat + white guard,
light-wash loose jeans, white canvas sneakers). Trial: sheet crops -> fal Hunyuan (hy31_front head + full, hy31_mv*), vox 390, judge.
Then make Max evoke the sheet (hybrid OK), gentle smile, strap end fix; blink specks = Jade agent (don't touch facegen rig code).
Page: new top section "r8e: from the anime sheet" on docs/pages/r8_cast_local/max.html. fal budget ~$4 (warn > $2 single run).

## r8e anime: Charlie
Task (coordinator, Jade): Charlie must evoke her anime sheet inputs/charlie_anime.png (pencil + watercolour turnaround). Trial: sheet
crops -> fal Hunyuan (hy31_front head / full body, mv if possible; <= ~$4) -> vox 390 -> graft. Then restyle (near-black tousled curls,
soft worn puffy tan cap brim low, gentle half-smile, longer leaner face, lanky), fold in smile / forearms / far-cheek / ladybug / cap prop.
Page: new top section "r8e: from the anime sheet" on docs/pages/r8_cast_local/charlie.html. (Don't edit facegen blink code.)
- 17:40 TRIAL fal (ledger fixed by hand: 3 parallel runs raced the ledger): ch_anime_head/hy31_front, ch_anime_body/hy31_front,
  ch_anime_body/hy31_mv3s (new preset front+left_front+right) = $1.275. Inputs gen3d/inputs/ch_anime_{head,body} (sheet crops, paper keyed).
  Result: REALISTIC faces (semi-real young man, not cute) -> uncanny risk; the head run's cap shape is a great newsboy reference.
  mesh2vox 390 running -> gen3d/anime_{head_hy31,body_hy31,body_mv3s}/.
  HYBRID: PixelLab edit_image_pro_flash on the sheet's front head crop -> cute pixel portrait (job 8cd66b60 = cute_a, CHOSEN;
  dc37c3af = cute_b) in cast_r8/anime/pl/. fal hy31_front on cute_a (tag ch_animecute, $0.375) running -> fal_cute.log.
  Also done: capItem8 (prop = modelled cap; heroes native.cap override), native.capTop8 + prebattle_props rideCap uses it (ladybug).
- 19:20 r8e TRIAL done: sheet crops (cast_r8/max8/r8e/prep_anime.py -> gen3d/inputs/anime_{head,full,mv}), fal hy31_front on the head
  close-up ($0.375) + front full body ($0.375) + NEW preset hy31_mv3r front/3-4/profile ($0.525) (gen3d_fal.py additive preset).
  Ledger lost 2 of my entries to concurrent writes (Charlie agent) -> re-added by hand; total $7.595. mesh2vox vox 390 ->
  gen3d/anime_{head,full}_hy31_front, anime_mv_hy31_mv3r. Verdict: raw gives a REALISTIC young man (good hair / head shape /
  outfit, but a realistic face: uncanny risk); the head run's hair shape (short, straight, fringe) is what we want.
  HYBRID chosen: graft anime_head (--lm 112.5,196.5,316.5,176 --scale 0.155 --mix 0.55 --white --hair_lum 95, tag max_ae) +
  PixelLab calm cute neutral (job 184fd5fd + hand mouth/nose) baked with genface_bake.py (new opts --skin_flat --hair_erode
  --side_trim --back_env). Engine: max_r7.js MAXDESIGN r8e (default; 'r8' = old) slender body, wide stripes, light-wash loose
  straight jeans, navy strap down the left chest (ends on the shirt), natural-wood Strat (stratGeo palX), fringe/crown tufts, ears.
  render.js/models_shots.js pass --maxdesign. NEXT: 8 state edits on max_ae_front.png, renders, page section, identity.

## r8e fixes
Coordinator r8e: (1) blink specks in closed eyes (Max agent: shared rig in facegen.js); (2) GMd2 crown at 1:41 shows concentric
step rings; (3) headphones untouched.
- 17:42 (1) ROOT CAUSE: genFaceRig's per-vertex shading factor fac = col0 / palette colour. A character's tone pass can ramp a
  grafted material (Max / Charlie hair ramps also hit the dark lash / pupil materials), so the mesh colour != palette colour and fac
  came out 3-18 (an override skin painted cream-white = the light specks) or ~0.1 (painted near-black). Fix (GM family + GM8, via
  GEN.smooth): fac measured against the colour the voxel was really meshed with (G.tone + G.ramp), near-black base -> 0.95; plus
  state colours also cover exposed faces up to 4 voxels behind the front cell (DEEP: step sides at 3/4), and a small despeckle of
  <=3-cell light/dark islands in closed / happy eyes. Verified Max (--maxdesign r8: the Max agent's r8e path is mid-edit,
  genstates_max_ae.js still tagged max_gm -> its palette lookups fail; not mine), Charlie, Jade: Max/Charlie specks gone. Jade's
  closed eye: the 2-cell dark marks above the lash are in the PixelLab blink drawing itself (final grid == edit), not the rig.
  (2) crown: the rings are a normal-edge effect of the k08b look (vertex colour changes don't move them); fix = crown above y 95.5
  smoothed w 0.9 with the normal's y damped to 0.3 (no grey helmet sheen), sides keep w 0.5 (facegen o8.crownY / yDamp; jade_r7
  R8E_* consts, GMd* hair-down only). Also strand ridge locks over the crown (hairDown8c). Before renders: face_r8/work/r8e_before/.
- 18:25 HYBRID head works: fal hy31_front on cute_a ($0.375, tag ch_animecute) -> mesh2vox (new --up y: a bust is wider than tall;
  --yaw 0) gen3d/animecute_hy31 -> graft_head.py (new --feat_dy: shifts nose/white/blush bands for the long face) tag charlie_e,
  script cast_r8/anime/graft_e.sh; base edit 9341f6fc; states (8 edits, jobs 8329d6b8 ce0caf0d c27caa13 aa232d0c 8dcf7fc0 02fe9a32
  28f34ab9 441057d4) -> work/gs/charlie_e_<state>.png then graft_e.sh (genface_states --bands 14,22,21,34,37,53; new --bands option
  also FIXES the r8 smile: Charlie's mouth sat above the default band rows). charlie_r7.js now imports gen_charlie_e (GM8 = r8e Charlie);
  r8 renders preserved in cast_r8/charlie/r8/, r8e renders go to cast_r8/charlie/e/. Hair restyled (near-black hooked locks), cap bigger/puffier.
- 19:05 r8e Charlie built: hybrid head + restyle + leaner body + arm shading + wide strap + mid-blue jeans; scene cap props via
  heroes.capGeo8 (voxfig capGeo returns it under GM8) ; ladybug sits on the new crown (checked at 101.5). Final renders running:
  OUT=e NOR6=1 SHOWD=GM8 run_all.sh show (+ hat stills 95.0/95.2 GM8 vs GMD2) -> cast_r8/charlie/e/. Page builder: make_page.py
  (imports make_page_r8e.py = new top section; old r8 section reads r/ (r8 renders; r8/ is a copy)). NEXT: page, ident.sh, report.
- 20:05 r8e Max DONE. Rebuild head: graft_head.py anime_head_hy31_front --lm 112.5,196.5,316.5,176 --nobun --scale 0.155 --mix 0.55
  --white '#fdfdfb' --blush 0.18 --hair_lum 95 --box=-28,16,124,18 --tag max_ae ; genface_front.py max_ae ; [neutral = work/gs/
  max_ae_neutral.png (PixelLab 184fd5fd + hand mouth/nose)] ; genface_bake.py max_ae work/gs/max_ae_neutral.png --ears --hair_sigma 0.8
  --skin_flat 0.07 --hair_erode 2 --side_trim 7.4 --back_env=-2.5,92.0,10.6,14.0,10.6 --band 85.5,92.5 ; genface_front.py max_ae ;
  genface_states.py max_ae --white --bands 13,22,22,33,39,53 (states: PixelLab 6ca7afd6 blink, 052c69b5 half, fbfd5275 smile,
  0f4d31a8 laugh, 7becb688 A, 73ed9f5d O, 574961c5 E, 0686571c surprised). MAXDESIGN default r8e (max_r7.js), --maxdesign r8 = old.
  Renders cast_r8/max8/r8e/{final,r8old,show,w}. Page: docs/pages/r8_cast_local/max.html top section "r8e: from the anime sheet"
  (builder max8/make_page_max.py). r6 identity re-proven (max8/ident_r8e.log, 36 images max 0). Spend r8e: fal $1.275
  (ledger total $7.595 incl. other agents), PixelLab 13 jobs x 5 = 65 gens.
  Open: hair reads as a rounded cap from 3/4/back (tidier than the sheet's tousle); ears are simple shapes.
- 19:40 r8e Charlie DONE. Page: docs/pages/r8_cast_local/charlie.html new top section "r8e: from the anime sheet" (r8 section kept
  below). r6 identity re-proven after r8e (cast_r8/charlie/ident_e.log: 36 images max diff 0). Spend: fal $1.65 this round
  (3 sheet trials $1.275 + hybrid $0.375); PixelLab ~68 gens (2 redraws 18, base 5, states 40, + earlier base 5). Shared edits this
  round (additive): gen3d_fal.py preset hy31_mv3s; mesh2vox.py --up; graft_head.py --feat_dy; genface_states.py --bands;
  heroes.js capGeo8 + capItem8 prop + capTop8; voxfig.js capGeo -> capGeo8 under GM8; prebattle_props.js rideCap uses capTop8.
- 20:40 r8e skin follow-up (coordinator: Max darker/browner in-cut at 156). Measured: max_ae graft main skin was a greyer #efcbb0
  (+ 7k voxels of grey-brown #9b856f texture shading); now genface_bake.py --skin_to '#f4c7a6' (new opt) -> cast skin; max_r7.js
  PAL_E skin #f3c7a5 (= Jade's). Trio now matches. 156 s: the remaining darkness is SCENE light (act4 main3d): stage right of
  the column ~0.6x as bright (steps 160,115,72 vs 250,215,150 under Charlie); r6 / r8 Max equally dark on that mark -> scene-side
  fix (fill light / mark) needed, not touched. Bake cmd = 20:05 cmd + --skin_to '#f4c7a6'; states re-run. Page: r8e "Skin check"
  block (pre/post 156.0 + 150.5, renders max8/r8e/skin/), final + show re-rendered. Identity: ident_r8e_skin.log 36x max 0.
- 18:19 REAL Jade cause: pure-black base material -> 'mx || 1' made fac = 0 -> state overrides painted black (the 2 dark dashes). Fixed (raw max, near-black -> 0.95). Plus the requested state-data clean: face_r8/r8e_jade_eyes.py (genstates_hyf_mix[2] eyes.closed: j 214 lash-end flicks + dark cells j>=219 -> skin; rerun after genface_states.py). Eye zooms before/after in work/r8e_{before,after}/blink (Max with --maxdesign r8). Re-rendering states + show (run_r8e2.log).
- 18:24 r8e DONE. Crown: crownY 95.5 kept (91 tried: smoother sides but a grey rim sheen on the dome's shoulder). 150.5 / 156.0
  crowns read smooth; 101.5 top smooth, faint steps + a soft highlight at the upper left remain. Re-rendered GMD2 / GM / GMD1 states,
  turn, show (face_r8/run_r8e.sh). Page rebuilt (r8e section top: eyes before/after Jade hair-down, Max (--maxdesign r8), Charlie;
  crown in-cut + close-ups). Identity ident_r8e.log: 36 images max diff 0. Spend $0.
- 18:35 (coordinator: re-render on the Jade agent's 18:23 facegen.js). All r8e renders (e/) + hat stills re-run on current code; page
  rebuilt. New tools/sprites/charlie_states_clean.py charlie_e (in graft_e.sh after genface_states): drops lip-red specks from eye/brow
  layers (the 1-cell red speck in 'half') and snaps closed/half/happy lid skin to the face skin entry (no lid patches). Zoom check
  e/zoom_states.png: blink / half / laugh clean. Identity (ident_e2.log): 36 images max diff 0.
- 18:40 (real clock; my 19:20/20:05/20:40 labels above were mis-stamped, same session) r8e re-render on the Jade agent's facegen.js
  (18:23). Found + fixed a Max regression of mine: max_ae's graft had no white entry, so genface_bake snapped the neutral's eye
  whites to the lightest skin (eyes had no whites since the skin pass). genface_bake.py now appends the fixed white when missing.
  New tools/sprites/genstates_skinsnap.py max_ae: state skin cells -> the head's main skin (no pale patches on closed eyes).
  Rebuild = 20:05 cmds + bake --skin_to '#f4c7a6' + genface_states.py ... + genstates_skinsnap.py max_ae. Blink / half / laugh
  zoom: no light specks. Re-rendering final / show / skin sets, then page + identity.
- 18:45 r8e re-render DONE on current facegen.js: final/{turn,full,mid,states,trio,duo}, show E_*, skin post_*; page rebuilt
  (max.html, 140 imgs). Identity: max8/ident_r8e_fg.log 36x max 0. No facegen.js edits by me.

## r8f: Max
Jade on r8e: "generally an improvement ... good from the front but pretty weird from the side ... hunyuan meshes and 3d voxels are
pretty good and can be used to fix the weird jaws and head shapes". Task: head SHAPE (skull depth, back curve, jaw / chin, cheeks,
neck join, ears, brow profile) + hair from the Hunyuan anime runs; keep r8e front face; MAXDESIGN r8f (r8e kept). Page top section
"r8f: side and head shape". Plan: graft anime_head with --mix 1.0 (generated surface, nose inpainted + tiny nose, no plate), no
back/side trims, reuse r8e neutral + state edits (genface_states --src max_ae), tag max_af.

## r8f: Charlie
Jade on r8e: good from the front, weird from the side; use the Hunyuan anime-sheet meshes/voxels for the head SHAPE (skull depth,
back curve, jaw/chin, cheeks, neck join, ears, brow profile, cap fit, curl mass) and keep the r8e front face + states. r8f switch with
r8e kept. Page: top section "r8f: side and head shape". fal: reuse meshes (own ledger file if any new run).
- 18:45 facegen.js: GEN.GM8F (= GMD2), CASTGM8 now GM8 || GM8F, export CHARLIE8F. MAX AGENT: GM8F renders Max exactly as GM8.

## r8f: Jade anime
Coordinator (Jade on the cast r8e: good from the front, weird from the side; raw Hunyuan from anime sheets fix jaws / head shapes;
'curious what mine would look like'): run the anime-sheet process on Jade (inputs/jade_anime.png). Trial: fal Hunyuan 3.1 head crop
(front), full body (front), multi-view 4 (front + 3/4 + side + back; new preset hy31_mv4j) -> vox 390 raw + clean -> raw strips.
Hybrid FACEDESIGN GA: head shape / profile / jaw / hair mass from the best run + GM face look + PixelLab states; hair down (+ bun-up if
possible). Page: top section 'r8f: from your anime sheet', paste-back 'r8f jade review: GA vs GMd2 / notes'. Budget ~$3.
- 19:42 inputs: face_r8/r8f/prep_jade_anime.py -> gen3d/inputs/ja_{head,full,mv} (antenna painted out). gen3d_fal.py:
  preset hy31_mv4j (front, left_front, left, back) + ledger_update() (flock + atomic replace; additive). fal submitted:
  ja_head/hy31_front $0.375, ja_full/hy31_front $0.375, ja_mv/hy31_mv4j $0.525 (logs face_r8/r8f/fal_*.log).
- 19:46 fal DONE (ja_head, ja_full, ja_mv): $1.275 this round, ledger tally $9.245 (locked writes, no loss). mesh2vox 390 running (r8f/m2v_*.log).
- 19:30 r8f: route A (realistic Hunyuan anime-head shape + r8e face paint, tools/sprites/charlie_head8f.py, gen_charlie_f) tried:
  square realistic jaw, cap-shell remnants, specks -> worse than r8e from the front; kept as data only. Route C CHOSEN: the r8e source
  mesh (Hunyuan on the PixelLab redraw of the sheet) grafted RAW (no plate / mix 0): its real 3D profile (forehead, small nose, lips,
  soft chin, jaw to the ear, rounded skull, ears) + same front colours -> r8e base edit + state edits apply unchanged
  (cast_r8/anime/graft_fb.sh with TAG=charlie_fc MIX=0; genstates via --src charlie_e). charlie_r7.js under CHARLIE8F: the generated head
  whole up to the cap band, minus the generated cap's beige underside (capLike), hair trimmed by envF/napeF + rim locks.
  Renders: OUT=f NOR6=1 SHOWD=GM8F FDA="--facedesign GM8F" run_all.sh show -> cast_r8/charlie/f/. NEXT: page section, ident.
- 19:20 r8f DONE. Head = graft anime_head_hy31_front --lm 112.5,196.5,316.5,176 --nobun --scale 0.155 --mix 1.0 --mix_sigma 1.0
  --white '#fdfdfb' --blush 0.18 --hair_lum 95 --box=-28,16,124,18 --tag max_af ; genface_front.py max_af ; genface_bake.py max_af
  work/gs/max_ae_neutral.png --ears --hair_sigma 0.6 --skin_flat 0.07 --band 85.5,92.5 --skin_to '#f4c7a6' --hair_majority
  --jaw 4.5,75.4,-3.5,81.8 (new opts --hair_majority / --jaw / --nape[_z,_hair] (nape tried, not used: hard ledge)) ; genface_front.py
  max_af ; genface_states.py max_af --src max_ae --white --bands 13,22,22,33,39,53 ; genstates_skinsnap.py max_af.
  max_r7.js MAXDESIGN r8f = default (r8e / r8 kept; r8f = r8e body + max_af head, no modelled tufts/ears). Renders max8/r8f/{r8e,r8f}/
  {turn,full,mid,states,high}, r8f/{trio,duo,trio_side}, show F_*/E_156. Page: top section "r8f: side and head shape".
  Identity ident_r8f.log 36x max 0. Spend: fal $0, PixelLab 0. Open: back hair fuller/longer than the sheet's tapered nape;
  face profile flat/upright; faint voxel terraces on the cheek seen from above.
- 20:05 r8f DONE. Page top section "r8f: side and head shape" (make_page_r8f.py; r8e + r8 sections kept below). Identity
  (cast_r8/charlie/ident_f.log): 36 images max diff 0. Spend: fal $0 (reused meshes; re-voxelized the sheet head run with --yaw 0 ->
  gen3d/anime_head_y0), PixelLab 0. Rebuild r8f head: TAG=charlie_fc MIX=0 bash cast_r8/anime/graft_fb.sh ; renders:
  OUT=f NOR6=1 SHOWD=GM8F FDA="--facedesign GM8F" cast_r8/charlie/run_all.sh show.
- 20:40 r8f pass 2 (coordinator profile notes): graft_head.py --neck_floor (keep generated skin below the chin); graft_fb.sh EXTRA
  ("--hair_floor 73.0 --neck_floor 70.4" for charlie_fc); charlie_r7.js (CHARLIE8F only): thicker forward neck + trapezius blend,
  wider crew neck, below-jaw skin limited to the neck column, tee remnants dropped, jaw outline / nostril -> skin, hanging edge curls +
  nape curls. Renders f/ redone, page rebuilt, identity ident_f2.log.
- 20:17 mesh2vox 390 done: gen3d/ja_{head,full,mv}_hy31 (rot dirs face_r8/r8f/ja_rot_{head,full}, 256px, --yaw 0; head --up y). Verdict: mv4j full body = very faithful to the sheet (outfit, proportions, long hair, back); head run = best head (anime-cute face, flowing hair, small nose profile). GA graft from ja_head_hy31 (graft_head.py new --hair_floor keeps long hair below the chin).
- 20:19 GA wired: graft ja_head_hy31 --lm 188.5,104.5,320.5,340 --mix 0.55 --white --nobun --hair_floor 60 --hair_lum 95 (tag ga_down); r8f/ga_target.py (GM face inside GA outline) -> genface_bake.py ga_down; ga_up.py (GA face/skull + GM updo + bun); genface_states --src hyf_raw --white + r8e_jade_eyes for both. facegen GEN.GA (stDown), jade_r7 hair 'ga' skips engine hair-down. Backups r8f/{facegen,jade_r7}.js. First renders work/GA.
- 20:24 GA iterated: graft_head.py additive --hair_ext (curtain extended to mid-back, flare trimmed to an envelope, continuous back footprint) + temple/crown skin -> hair (pale dashes); run_ga.sh <floor 45> <ext 50> (deletes stale prebake: genface_bake reads graft_<tag>_prebake when present!). Renders work/GA/{turn,mid,states}.
- 20:27 GA final params: run_ga.sh 45 50 (auto scale 0.0815: anime proportions = slimmer head than GM; 1.12x tried, broke the face transplant alignment). GA-up = GA face + GM updo/bun (looks hair-heavy on the slimmer face). facegen GEN.GA8 (+ CASTGM8 includes GA8) for the trio / in-cut. Renders: face_r8/r8f/run_r8f.sh (bg). NEXT: page section + identity.
- 20:29 r8f DONE. Page docs/pages/r8b_face_local/index.html top section 'r8f: from your anime sheet' (sheet | Hunyuan raw | GMd2 |
  GA for head front/3-4/side/back + body + close-up; trio GA8 vs GM8 with r8e Max/Charlie; in-cut 101.5/150.5/156; bun-up; states).
  Paste-back 'r8f jade review: GA vs GMd2 / notes'. Identity ident_r8f.log: 36 x max diff 0. fal $1.275 (ledger $9.245).
  Files: tools/sprites/gen3d_fal.py (hy31_mv4j + locked ledger), graft_head.py (--hair_floor, --hair_ext, GA temple fix; additive),
  facegen.js (GA, GA8, CASTGM8 += GA8, genData stDown), jade_r7.js (hair 'ga'), faces/gen_ga_{up,down}.js + genstates_ga_*,
  face_r8/r8f/{prep_jade_anime,rot_dirs,ga_target,ga_up}.py, run_ga.sh, run_r8f.sh. Our 'side' view faces image-right, the sheet's
  SIDE faces image-left (mirror when comparing).

## r9: Max + Charlie raw Hunyuan voxel
Jade: "All the heads attach to the bodies in weird ways" (r8f grafts glitchy); raw Hunyuan for Max + Charlie looks good. Task: voxelize the
WHOLE raw Hunyuan body (no graft, no authored body) at 2 densities + cleaned palette; turnarounds 720x960 (front, q34, side, back,
head_front, head_side) for candidates + r8f graft + raw mesh -> engine/out/review/chars3d_r7/r9/{max,charlie}/ + manifest.json;
tools survey r9/tools_survey.md. (Jade agent runs in parallel on Jade.)
- (start) plan: tool survey (fal / @cf / PixelLab) -> pick raw GLBs -> mesh2vox-style voxelize + clean -> standalone renderer.

## r9: Jade paper-art Hunyuan
Jade: heads grafted onto bodies join badly; GA (anime sheet) looks uncanny; the paper cutscene look should do better; raw Hunyuan
full bodies (Max/Charlie) look better than grafts. Source (Jade via coordinator): assets/sheets/party_paper_sheet.png middle row
(front / 3/4 / left profile / back on cream) + lineup front (top-left). Deliverable: raw full body voxelized, NO graft.
Dir: engine/out/review/chars3d_r7/r9/jade/ (work/ = scripts + intermediates). fal budget lifted by Jade (log every run).
- inputs: r9/jade/work/prep_paper.py -> gen3d/inputs/jp_{mv,full,lu}/{grey,rgba} + r9/jade/input_jp_*.png. Cream cut by
  flood-fill from the border through paper-coloured px (outlines sealed by a 9px closing), hand seeds for enclosed leg gaps
  (list_holes.py), pencil-V gaps above the bun dropped, 11px opening kills construction lines; grey 128 bg, shared scale + floor.
  Back view: bun+pencils block mirrored so pink is on her RIGHT from behind (the sheet had the caps swapped in the back view).
- gen3d_fal.py: new preset hy31_mv3j (front, left, back); additive.
- r9 survey: fal (no voxel/mesh->voxel model; only image/text->3D, lowpoly/quad remesh, retexture, rigging), Cloudflare @cf/ (no 3D at
  all), PixelLab (2D only, confirmed by search_help). -> local voxelization. r9/tools_survey.md.
- r9 meshes: Max = gen3d/anime_full_hy31_front (front run, calmest face) + anime_mv_hy31_mv3r (spikier hair, harder face); Charlie =
  anime_body_hy31 (front run, soft half-smile) + anime_body_mv3s. points.npz reused (no new fal run, $0).
- r9 tool: tools/sprites/rawvox_r9.py (vox / render / mesh; imports mesh2vox): whole-body voxelize at H, clean = own OKLab k-means
  palette (k 44) + occupancy de-noise + speck removal (eye band protected, near-whites there -> #f8f7f3), soft cube edge (0.95) render.
  Turnarounds 720x960 bg #cececa, body 85% height, head = top 20.5% of figure; side = LEFT profile (yaw 270), q34 = front-left.
  r9/run_vox.sh max|charlie (HS="390 300"; 520 for the best mesh). r8f grafts: r9/specs_r9.py + models_shots bench (engine bench.js
  additive noGround option, review only); head window 0.30F for the engine figures (bigger heads).
- r9 wiring: NOT done. The engine figures are rigged SDF prim bodies with a separate guitar item; a raw Hunyuan voxel body is a
  fused static statue (guitar + arms baked) -> standalone renders only. Identity (bench.js edit): r9/work/ident_r9.log 14 x max 0.
- r9 eye-white snap fix: only voxels clearly lighter than the local skin (L - local mean > 0.07) -> white (the mv runs' pale cheeks
  were going white). Full re-run of all candidates (390/300 both meshes, 520 for the front runs). Manifests: r9/make_manifest.py.
- r9 extra look (not in manifests, work/cute/): max_cute / charlie_cute Hunyuan meshes = chibi proportions + pixel-texture artefacts,
  off the slender anime brief -> not voxelized.
- fal (all hy31 pro, logged in the locked ledger): jp_mv/hy31_mv4j $0.525, jp_mv/hy31_mv3j $0.525, jp_full/hy31_front $0.375,
  jp_lu/hy31_front $0.375, jp_mv/hy31_mv4j_s7 (seed 7) $0.525, jp_mv/hy31_mv4j_s1234 $0.525, jp_mv/hy31_mv3j_s7 $0.525 = $3.375;
  ledger total $12.62. Logs r9/jade/work/fal_*.log. No TRELLIS (earlier rounds: hy31 clearly better).
- vox: mesh2vox.py vox <glb> --name jp_<run> --src r9/jade/work/jp_rot --yaw 0 --heights 390 (jp_rot = 8-dir 256px from the
  paper cutouts, rot_dirs.py) -> gen3d/jp_{mv4j,mv3j,full,lu,mv4j_s7,mv4j_s1234,mv3j_s7}/vox_390.npz; + jp_mv4j_s7_520 (--heights 520).
- canon repaint (colours only): r9/jade/work/canon_paint.py <in.npz> <out.npz>: back orange stripe -> nearby surface jacket
  colour, extra right-chest dot + right-sleeve patch removed, cap tips pink (her right, -x) / blue (her left, +x).
  -> work/vox_jp_mv4j_s7_canon.npz (P1 = primary), work/vox_jp_mv4j_s7_520_canon.npz.
- renders: work/render_r9.py <npz> <prefix> (standalone mesh2vox.render_vox, 720x960, #d9cbb8); GA/GMd2 via the engine bench:
  work/spec_r9.py <out> <prefix> <up|down> 660 40.5 234 63.5 + models_shots.js --figdesign r7 --facedesign GA|GMD2 --res 720x960.
- Engine wiring NOT done: the hero pipeline (heroes.js nativeModel/buildRig/faceRig) needs rigged parts (torso/head/arms/legs
  split, face material cells for the face rig); a raw lattice would need a skin/part segmentation first. Standalone renders used.
  No engine source touched this round (only tools/sprites/gen3d_fal.py: preset hy31_mv3j, additive).
- Deliverables r9/jade/: P1_canon (primary), P1_raw, P1_520canon, P2..P7 raw, GA_up/GA_down/GMd2_up/GMd2_down, input_jp_*.png,
  manifest.json. Rebuild: prep_paper.py -> gen3d_fal.py run ... --tag jp_mv [--seed 7 --name ...] -> mesh2vox vox -> canon_paint.py
  -> render_r9.py.
- Identity (default mode, r6): r9/jade/work/ident/ident.log: 12 bench + 2 show stills, max diff 0. fal ledger $12.62.
  Read: paper P1 beats GA on body/profile/seams and canon outfit; face is gentle but doll-realistic (dark eyes, no crisp whites).
- r9 palette fix: Max mv clean had pale cheeks snapped to shirt grey + navy under one eye. Clean now weights OKLab (L 1.25, a/b 2.2)
  and keeps a voxel's own (rounded) colour when its nearest palette entry is > 0.045 away. Final re-run of all candidates.
- r9 far-colour fallback now = 12 extra k-means colours over the far voxels (rounded own colours made yellow/green/pink blotches).
- r9 DONE. Folders r9/max, r9/charlie: 13 candidate sets each (raw + clean at 390 / 300, 520 for the front runs, raw mesh renders,
  r8f graft) x 6 views, manifest.json each, vox/*.npz. Read: raw voxel = one continuous body, no seam, proportions and outfits
  match the sheets, head/neck join natural in profile; but the faces are realistic and small (eyes 2-3 voxels at 390) so they read
  as a realistic young man, not the cute readable r8f face. 520 reads the face best, 300 is the most voxel-art but loses the face.
  Front runs beat the mv runs for both (calmer Max, softer Charlie). Spend: fal $0 (ledger total now $12.62 incl. Jade agent's jp_*
  runs), PixelLab 0. Wiring: not done (static fused statue vs rigged engine figures). Identity: 14 x max 0 (work/ident_r9.log).
  Idea not tried: Tripo H3.1 / Meshy 7.1 on the same sheet crops may keep a more stylised (less realistic) face than Hunyuan.

## r9b: face repaint
Jade: r9 raw voxel faces "a bit too lifeless and pale". Repaint faces only (colour; tiny local geometry only if needed) on
Jade P1_canon / P1_520canon, Max full_390_clean / full_520_clean, Charlie front_390_clean / front_520_clean.
Added asks (coordinator): Jade pencils rebuilt as real procedural voxel pencils (X through the bun, both erasers UP, pink her
right -x / blue her left +x, tips hidden); jacket back "RARE EARTH" pixel lettering under the dot; legible 1420 MHz patch on
her LEFT upper arm (+x) over the orange band; extra close-ups <id>_patch.png, <id>_back_text.png.
Out: engine/out/review/chars3d_r7/r9b/{jade,max,charlie}/ (+ work/). Page: docs/pages/r9_cast_local/index.html (local only).
- plan: tools/sprites/facepaint_r9b.py: landmarks per character in world units (shared by 390/520) -> skin warm shift + blush,
  pixel-art eye template (white sclera, dark iris, catchlight, lash line), brows, lips; projected along +z onto the front
  surface layer within a feathered skin mask. Renders reuse the r9 renderers with the r9 model's frame (before/after line up).
- analysis tools: r9b/work/frontmap.py, axismap.py (voxel-grid maps). Jade 390: eyes y~349-352 x 56-63 / 72-79, mouth y~337;
  bun centre ~ z 20, y ~370 (behind the skull); old pencils at y 378-393 + lower tips z 15-25 y 357-365.
- facepaint: tools/sprites/facepaint_r9b.py (paint <char> <in> <out> [--preview]; preview <npz> <png>). Hand-authored
  procedural pixel paint from landmarks (no image model needed: at 390 an eye is 7x5 voxels, so pixel-art authoring beats a
  re-projected repaint). Landmarks (390 index coords) -> world -> any density. Old features cleared by a blurred clean-skin
  field (dark smudges excluded); warm OKLab skin target (Jade L.865 C.052 h48; Max .815/.058/56; Charlie .765/.068/58) on all
  head+neck skin; features front layer only (depth <= 1 voxel), base skin 3 deep, skin-like voxels only (hair/cap untouched).
  Iterations: eyes too low on Jade (moved to y348 under the hair curtains), male brow+lash formed a "box" (brows raised, outer
  corner pixel dropped), pout mouths -> smile line + lifted corners (Charlie: half-smile), 520 iris was 2 px (now 4-5).
- Max/Charlie final: r9b/{max,charlie}/vox/*_fp.npz + renders <id>_fp_*.png via rawvox_r9.py render (same spec; framing
  verified identical to r9, pixel diffs only in the head).
- jadefix: tools/sprites/jadefix_r9b.py <in> <out> [--debug dir] (pencils/sleeve bands/back RARE EARTH/1420 patch; 390-grid
  landmarks -> world, works at 390+520). Outputs r9b/jade/work/vox_P1_canon_body.npz, vox_P1_520canon_body.npz; close-ups
  r9b/jade/work/closeups_r9b.py (<prefix>_patch.png yaw 280, <prefix>_back_text.png); tests in r9b/jade/work/test/.
- jadefix done: pencils = 4U hex shafts, 50 deg, X crossing in the bun (bun ~(69,371,22) 390-idx), tips buried (exposed tip
  voxels hair-coloured), old pencils removed + embedded voxels refilled as hair, spikes opened away; extents identical to
  input (top row 393/523). Orange: all jacket orange + warm tints cleared, both arm badges cleared, one axis-perpendicular
  ring per upper arm (axis fit, tilt ~14-15 deg) + flat chest band y 279.5-289.5. RARE EARTH 4x6 (390) / 5x8 (520) font
  under the dot. Patch 21 vox (390, 3x5 1420/MHz) / 27 vox (520, 4x6), projected along +x: crisp in side view, legible
  at both densities; 3/4 view is foreshortened/stepped. Back panel's ghost "letters" are geometry terraces (not paint).
- Jade final: r9b/jade/work/vox_P1_*_body.npz (jadefix) -> facepaint_r9b.py jade -> r9b/jade/vox/P1_canon_fp.npz,
  P1_520canon_fp.npz; renders via r9 render_r9.py (framing identical to r9, verified) + work/closeups_r9b.py (_patch, _back_text).
- Manifests: r9b/make_manifest_r9b.py (Jade entries from r9b/jade/r9b_cands.json). Page: r9/make_page_r9.py now has the r9b
  section on top (each r9b row directly above the r9 base model) + r9b paste-back lines -> docs/pages/r9_cast_local/index.html.
- Spend: fal $0, gpt-image 0 (pure procedural paint). No engine code touched (identity check not needed).
- r9b DONE.

## r9c exp2
Natural eyes for Max + Charlie from the PAPER drawings (Jade: r9b painted eyes uncanny; jade P1_520canon's Hunyuan-baked paper
eyes look natural). Out: engine/out/review/chars3d_r7/r9c/exp2/{max,charlie,expr}/ (+ work/). Parallel exp1 agent in r9c/exp1.
- inputs: work/prep_exp2.py -> gen3d/inputs/pp_{max,charlie}_lu/{grey,rgba}/front.png (sheet top-row lineup figures, cream cut,
  floor shadow + enclosed leg/arm paper gaps dropped; Max shirt stripes kept by a y>0.31 rule).
- route a: hy31_front on pp_*_lu ($0.375 each); route c: trellis2_front ($0.30 each). mesh2vox vox -> gen3d/pp_<c>_lu_<run>.
- route b: fal retexture of the r9 anime geometry with the paper front: fal-ai/trellis-2/retexture (first try 422 on
  resolution 1536 -> ledger marked rejected $0; rerun 1024), meshy/v7/retexture (image_style_url, original UV, 4k).
  Runner work/fal_any.py (any endpoint, locked ledger).
- multi-view: Codex (tmux exp2codex, codex exec workspace-write, gpt-image) making left profile + back paper views per
  work/mv/job_mv.md -> work/mv/{max,charlie}_{left,back}.png.

## r9c exp1
Jade on r9b: pencils fixed (keep); back: RARE EARTH too high + dot too small; ALL painted-on eyes uncanny (cartoon eyes on
realistic heads). Exp1 = stylise the whole face GEOMETRY (cute soft chibi-lite) + paint simple eyes in the same style.
(Exp2, natural eyes, runs in parallel in r9c/exp2/ -- not touched.) Out: r9c/exp1/{jade,max,charlie}/ (+ work/).
- jacket: tools/sprites/jacketback_r9c.py <in> <out> (on the r9b jadefix body npz): old dot + text cleared to local cream,
  dot d 31 (was 22) centred (69, 283.5) 390-idx, RARE EARTH top row y 262 (hem seam ~253, jacket bottom ~243). -> P1_canon_jk /
  P1_520canon_jk = r9 unpainted face + r9b pencils/sleeves/patch + new back. back_text close-up window lowered/widened
  (work/closeups_r9c.py) to show dot + text + hem.
- toonface: tools/sprites/toonface_r9c.py paint <char> <in> <out> [--preview png] [--set k=v]. In a 3D weight (face ellipse x
  front shell 13U x >1.5U from hair): SDF lower-face lift (chin up: Jade 1.5U, Max 5, Charlie 4.5), morphological opening
  r 4-4.5U (kills nose, lips, brow ridge) + closing 2.5-3U (fills sockets / folds), SDF gaussian 1.3U, push face 0.6-0.8U,
  tiny nose bump 1.4U, cheek fullness, jaw-corner pull-in (men 2.5U, Jade 1U), chin pull-back (men); small cut-loose islands
  dropped; added voxels get the nearest SKIN colour. Paint: skin flattened (keep 12% of old shading; only voxels near the
  face skin colour -> headphones untouched), blush, eyes = 4-wide dark iris (6 tall Jade, 5 men) w/ warm bottom row,
  catchlight, 1-col white each side, upper lash (+ flick Jade), straight short brows, tiny 3px smile (Charlie half-smile).
  Bugs fixed on the way: lift sampled with absolute coords; colour fill recoloured the whole crop.
- run: r9c/exp1/work/run_exp1.sh (all outputs). Renders: Jade work/render_r9.py (r9 spec) + closeups; men rawvox_r9 render.
- mesh checks (work/meshchk/): hy31 paper front = natural paper-like eyes (Charlie good; Max realistic, a bit sleepy);
  TRELLIS-2 front = hollow/black eye sockets, blank faces (rejected); TRELLIS-2 retexture = blind eyes (rejected);
  **Meshy 7 retexture on the r9 anime geometry = crisp paper-style eyes (white + dark iris + lid line) -> best**; at 390 the eyes
  read as eyes (r9 smudges gone). Meshy rescales to height 2.0 (faces 495870, geometry kept).
- route b local: tools/sprites/projface_r9c.py (3-landmark affine ortho projection of the paper face onto points.npz) ->
  gen3d/pf_{max,charlie}_anime: weak (paper face too small/turned for Max, clean palette muddies it) -> kept as a comparison.
- multi-view: Codex views OK (work/mv/sheet.png) -> prep_exp2.py mv -> pp_<c>_mv -> hy31_mv3j ($0.525 each).
- seeds: hy31_front s7 / s1234 on pp_<c>_lu.
- expr probe (Charlie): Codex gpt-image edits of the lineup head (smile, sing loud; work/expr/), face ellipse swapped into
  the lineup figure (work/expr/prep_expr.py) -> meshy/v7/retexture on the same anime mesh ($0.30 each) -> same geometry ->
  tools/sprites/exprpatch_r9c.py cuts the front-face ellipse (world, feathered, tone-matched) and pastes onto the base raw vox,
  then re-cleans. Meshy paints the open mouth (geometry stays closed).
- results (renders exp2/{max,charlie}/, manifests via exp2/make_manifest_exp2.py from exp2/descriptions.json):
  **PICK both = meshyrt_520_cleanface** (r9 anime geometry + Meshy 7 retexture from the paper lineup crop; clean body +
  RAW face band 0.86-0.95 H, work/cleanface.py, because the k-means clean blots the eyes). 390 works for Max; Charlie's eyes
  at 390 are small/dim under the brim (520 better). Hunyuan from paper (front, seeds, mv3j with Codex side/back views) =
  natural but pale, realistic sleepy eyes; TRELLIS front + retexture = hollow/blind eyes; local projection = smeary (Max's paper
  head is 3/4) -> all rejected. Seeds s7/s1234 mesh-checked only (s7 Max head turned), not voxelized.
- expr probe (exp2/expr/): Meshy retexture of the SAME mesh from the expression drawing -> identical geometry (occupancy
  mismatch 0) -> exprpatch_r9c.py ellipse (-0.004, 1.787, 0.072, 0.068 world, feather 0.012, tone gain ~1.03-1.09) ->
  no visible seam (border step 520: singloud 0.016 / smile 0.009 vs base 0.009 OKLab; 390: 0.005 / 0.003 vs 0.004).
  Verdict: swap works seamlessly at $0.30/expression (+ a free Codex gpt-image edit of the face); but expressions are PAINT
  only (no jaw/mouth geometry): sing loud reads as mid-word, smile is ~indistinguishable from neutral. Hunyuan head-only
  runs from the 3/4 expression heads not tried (new geometry each run -> would need ICP + geometry patch; the paint route is
  simpler). Patch files: expr/vox/<e>_patch_<H>_patch.npz (idx, rgb, weight), _seam.json.
- spend exp2: fal $5.50 listed (hy31 x6 incl. mv $2.25+$1.05, TRELLIS-2 x2 $0.60, TRELLIS-2 retexture x2 ~$0.40 est,
  Meshy retexture x4 $1.20; 2 rejected 422s at $0); Codex gpt-image 6 images (plan, $0). Ledger total $18.12.
- r9c exp2 DONE. No engine code touched; new tools: tools/sprites/projface_r9c.py, tools/sprites/exprpatch_r9c.py;
  exp2/work/{prep_exp2.py,fal_any.py,m2v.sh,run_vox.sh,cleanface.py,cmp.py}, work/expr/prep_expr.py.

## r9d Max + Charlie
Overnight improvement on r9c/exp2 meshyrt_520_cleanface (Max, Charlie). Standing verdicts: no painted eyes (natural Meshy eyes
stay; at most brighten grey sclera), whole-body voxel (no graft), no toon; faces cute/gentle, small low nose, soft cheeks/jaw.
Fixes: terrace rings + specks, smaller/lower noses (+ Charlie fuller cheeks/softer jaw), hair (Max fringe spikes; Charlie
curls under cap, no floating tufts), guitars/hands, Charlie skin -> Max median skin. Out: r9d/{max,charlie}/ (+ r9d/work_mc/).
(Jade agent works in r9d/jade -- not touched.)
- (start) plan: diagnose rings (colour vs shading) -> tools/sprites/fix_r9d.py (per-char edits on the 520 raw/clean npz, world
  landmarks so 390 reuses them) -> rawvox_r9 render.
- rings diagnosed: COLOURS are smooth (unlit render work_mc/diag_max_hs_flat.png); the rings are SHADING: r9 renderer's 35% axis
  normal + 5x5 planar per-face AO alternate along the voxel staircase. New tools/sprites/render_r9d.py (same spec/framing):
  normal = grad of gaussian(2.4) clipped SDF (8% axis normal), AO volumetric then averaged along the surface (sigma 2.2).
  Rings gone on cheek/jaw/neck/forearms. (Applies to any npz; the Jade agent could use it for her jacket back rings.)
- tools/sprites/fix_r9d.py <char> <H> <out> --stages skin,sculpt,hair,guitar,warm,sclera (520-grid landmarks -> world -> any H).
  skin: head+neck skin (box + tight chroma + face component) = raw colour smoothed along the surface, face band 75% raw
  (feathered, kills the raw/clean seam under the chin), feature keep-outs raw, specks + enclosed dark dots -> skin.
  sculpt: nose = per-column protrusion over a grey-opened (15) baseline x0.5 within a feathered ellipse, floor at the nose
  base (alpha 0.3 erased the nose; lips were cut before the floor). Charlie ops: cheeks +2, lower cheeks +1.5, jaw corners +
  jaw line SDF closing/smoothing, chin -1.8 (shorter). work_mc/hv/s4_*.png = current heads (front / q34 / side).
- hair: tools/sprites/hair_r9d.py (placements sampled once on the 520 grid, seeded, carried by world coords). Max: puff shaved
  (top 3 / sides 2), 84 flow-aligned clump cones (normal-pointing spikes read as a sea urchin), 7 fringe clumps over the
  forehead, strand sheen streaks. Charlie: lower back slab trimmed to hug the nape (it was the 'floating sideburn tufts'),
  hair near-black brown, ~420 comma curls (3 noisy spheres on a hooked arc) over the exposed hair + curly fringe stopping
  above the brows (nothing over the eyes), lit rim on each curl. Local route kept (reads as curls); no new generation.
- guitar: tools/sprites/guitar_r9d.py: board = 2D strip (end->nut) front 2 voxels minus hands (large skin components;
  colour-only skin test ate pale specks) -> rosewood + 12-TET frets (nickel, 1 voxel, only where spacing >= 2.1) + dots;
  neck back wood; headstock whites -> wood (Max), tuner specks -> silver (Charlie). Charlie top: plane fit on the orange,
  filled outline -> honey spruce + edge burst, muted thin binding, soundhole + rosette, tortoise teardrop pickguard (replaces
  the smear), bridge + saddle (mostly under the strumming hand). Max: pickguard 2D-median despeck, 3 finger-gap lines.
- skin target: use the Jade agent's number (Max meshyrt_520_cleanface front face #fadac0) for Charlie's warm stage.
- bugs fixed on the way: the hair stage first darkened Charlie's eyes/brows (the hair mask is "dark", which includes irises): both hair stages now
  skip the feature keep-outs. Guitar paint was leaking onto sleeves behind the neck/headstock (2D boxes spanned all z):
  the neck back is now limited to wood-coloured voxels within 5 of the board, and the headstock boxes are z-bounded.
- warm (Charlie): whole-body skin = loose colour test + large components, minus cap box and guitar-painted voxels; OKLab shift
  x0.85 toward #fadac0: L +0.019, a/b -0.005 (less ruddy). sclera: eye keep-outs only, L>0.72 and low chroma -> L+0.05, chroma
  x0.6 (Max 24 voxels, Charlie 12 at 520). No eye shapes painted.
- DELIVERABLES r9d/{max,charlie}/ (work_mc/make_r9d.sh, manifests work_mc/make_manifest_r9d.py): r9d_520 (LEAD), r9d_390,
  r9d_520_hairorig (hair A/B), ref_r9c_smooth (r9c voxels + new renderer = renderer-only A/B), ref_r9c (r9c renders copied).
  vox/*.npz + logs. Spend: fal $0 (no generation; ledger untouched), Codex 0.
- Read: Max = biggest step (rings gone, small low nose, fringe clumps, real fretboard); the hair is busier/curlier at the crown
  than the sheet's straight spikes; the mitten hand and short neck are only partly addressed (paint only). Charlie = younger and
  softer, with curls and no tufts, but still not 19, the half-smile is missing, and the curls are uniform fuzz rather than ringlets;
  the guitar top is now clean.
- Not done / next: Max neck length + real finger geometry; Charlie ringlets (a Meshy retexture with a curl-texture style image, or a
  Hunyuan hair transplant, if Jade wants more than the procedural curls); half-smile (a mouth-corner lift, sculpt + paint).
- Charlie expressions (plan only, no work tonight): keep the exp2 paint-swap (Meshy retexture of the same mesh, ellipse patch) for
  the eyes and mouth colour, and add GEOMETRY per expression with fix_r9d-style SDF ops in the face mask: sing-loud = jaw/chin
  drop 3-4 voxels (rotate the lower-face SDF about the jaw hinge, x 90/124 y 452 z 55 at 520) + open mouth cavity (carve an
  ellipsoid, paint dark inside + teeth row); smile = cheek lift (+1.5 offsets under the eyes), mouth-corner pull up/back, lower
  lid squint (paint 1-row lid over the iris bottom + 1-voxel raise). Make each a delta (added/removed voxels + colours) on
  r9d_520 so it can blend with the neutral.

## r9d Jade
Overnight, Jade only (Max/Charlie: parallel agent in r9d/{max,charlie}). Goal: younger, open-eyed natural face via the exp2 route
(meshy/v7/retexture of the P1 mesh gen3d/raw/jp_mv/hy31_mv4j_s7 with a paper style image), then canon passes again; plus critique
fixes (skin bleed, back dot wrinkles, patch edge, stray strand over image-left eye, back terraces), skin warmth toward Max.
Out: engine/out/review/chars3d_r7/r9d/jade/ (+ work/, vox/). Renders: work/render_r9d.py + work/closeups_r9d.py = r9c Jade
framing, bg #cececa, soft cube edge 0.95 (rawvox_r9.render_vox_soft, the men's spec). ref_r9c_jk = r9c P1_520canon_jk re-rendered.
- style images: work/prep_r9d.py -> gen3d/inputs/jd_sheethead (turnaround front head, 2.5x), jd_v11head (v11 neutral panel);
  + jp_mv/rgba/front.png (full turnaround front, as r9). fal runs (work/fal_any.py, 'by: r9d jade'): rt_jade/meshy7_{turn,
  sheethead,v11head} $0.30 each.
- skin target (work/skinstat.py, front-visible face voxels): Max meshyrt_520_cleanface #fadac0 (250,218,192); Charlie #f6d0b2;
  Jade r9c jk #e8ccbc (cool/grey).
- regrid: work/regrid.py puts the retextured points on the exact P1 grid (same occupancy; Meshy rescales to h 2.0).
- meshy results ($0.90): turn = full outfit kept, face crisper than r9 (brows, lids) but still a bit heavy; sheethead = youngest,
  open eyes w/ whites, brows, small smile, BUT pants/shoes repainted white (head-only style); v11head = similar, smaller eyes,
  grey pants. -> composite: turn body + sheethead face (same geometry, regrid nn 0.003 vox).
- tools: tools/sprites/jadepost_r9d.py (face = feathered face-ellipse paste, OKLab tone shift on front-visible skin; post =
  strand / bleed / skin warmth / back grey band / flat dot / deterrace), tools/sprites/jadefix_r9d.py (jadefix_r9b + guarded
  fix_back + patch projected into the yaw-280 close-up plane over all outer-arm surface voxels, continuous-radius outline).
  Pipeline: work/run_r9d.sh <id> <base> <face|-> <H> [post args].
- findings: terrace rings are RENDER shading (flat-colour test shows them): smooth-normal mix + 5x5 AO oscillate on voxel steps.
  deterrace() recomputes that shading for the main view direction and divides it out (back: whole jacket back, headroom scale
  ~ -7% so cream does not clip -> back reads a touch shaded; face: +z). Meshy tinted jacket back / shoe soles skin-pink ->
  'bleed' = skin-like voxels outside head/neck/hands regions get the cream chroma. canon_paint left a grey band where Meshy's
  back stripe was -> refilled from cream.
- skin: shared measure work/skinstat.py (L<252 cut): Max 250,218,192; Jade post target 255,229,207 -> measured 248,222,199 (sheetface_520), a touch fairer/less red than Max. Variants run: sheetface_520 (turn body + sheethead face), sheetface_390, v11face_520, turnface_520 (Meshy turn face only).
- post fixes: face de-terrace without headroom but per-voxel cap (fac <= 254/max channel): clipping had turned the step voxels
  yellow-green; skin pass = L shift + 60% a/b pull to the target (--chroma_pull), weight fades with OKLab distance from the skin
  ref; midriff added to the skin region (bleed pass had greyed it). Final post args: --skin 254,226,203 --deterrace 1.0.
- skin (work/skinstat.py, L<252): sheetface_520 #f7dcc5 (247,220,197), 390 #f6dac3; Max #fadac0, Charlie #f6d0b2.
- deliverables r9d/jade/: sheetface_520 (LEAD), sheetface_390, v11face_520, turnface_520, ref_r9c_jk; manifest.json via
  work/make_manifest.py. Intermediates work/tmp/*_jk.npz (pre-post), raw regrids vox/{turn,sheethead,v11head}_{520,390}_raw.npz.
- read: lead is younger, open-eyed (white sclera + iris), brows visible, small smile, warmer skin; strand no longer crosses the
  eye; still a realistic sculpt (not the drawing), small soft nose/mouth, back slightly greyer than front (de-terrace headroom),
  faint forehead ring, Meshy tab mark under the patch. Pencils in profile: only blue shows = geometry occlusion (X lies in the
  x-y plane; both present in front/back) -> left as is. 390 eyes smaller/sleepier.
- spend r9d Jade: fal $0.90 (3 x meshy/v7/retexture). No engine code touched; no commits.
- r9d Jade DONE.
- r9d Jade shared-renderer re-render: sheetface_520_sm / sheetface_390_sm (r9d/jade/, 6 views + back_text + patch) via tools/sprites/render_r9d.py
  (smooth normals, no terrace rings; forehead ring gone). Adapter work/adapt_sm.py (height 2.0, feet 0, head centre), runner work/render_sm.py, closeups work/closeups_sm.py.
- Manifest: both added at top of r9d/jade/manifest.json. Shared renderer untouched; no commits, no fal.

## r10
Jade r9d verdict: Max + Charlie = r9c exp2 meshyrt_520_cleanface unchanged; Jade = r9c P1_520canon_jk (r9 unpainted native face +
r9b pencils/sleeves/patch + r9c back), "needs pencils fixed". RULE: face/head geometry locked; paint/prop voxels only.
Out: engine/out/review/chars3d_r7/r10/{jade,max,charlie}/ (+ work/), shared renderer tools/sprites/render_r9d.py (r9d lead framing, bg #cececa).
- (start) base Jade = r9c/exp1/jade/vox/P1_520canon_jk.npz; compare pencils vs r9b P1_520canon_fp; audit canon.
- audit of P1_520canon_jk: pencils = r9b approved pencils voxel-for-voxel (rgb diff vs r9b P1_520canon_fp above y470 only on the
  face paint; occupancy identical to the r9b jadefix body). Canon check: pink cap x56-63 (her right, -x) / blue x119-126 (her left),
  caps at the top (y517-523), yellow shafts slope +-1 meeting at x~90 y~486 inside the bun (crossing hidden, tips buried) -> OK.
  Profile shows only the blue cap (X lies in the x-y plane; same as r9b). Sleeve bands + 1420 patch on her LEFT band: OK.
  Off: ghost pale-blue print on her RIGHT chest; white squiggle inside her left chest dot; jacket back ghost halo/beige half-disc
  above the big dot + ghost letters behind it (left from the r9b/r9c moves).
- fix: r10/jade/work/canon_r10.py (paint only; asserts occupancy same, changes only y 335-425 = torso): right-chest ghost -> cream,
  left chest dot -> clean flat disc r 6.5 #b0d5ef, back between the bands -> flat cream (dot, RARE EARTH, seams/folds kept). 19982 voxels.
- r10 outputs: r10/{jade,max,charlie}/r10_520_<view>.png via tools/sprites/render_r9d.py (r9d lead framing, #cececa). Jade also
  _patch, _back_text (r9d/jade/work/closeups_sm.py), _pencils (r10/jade/work/pencil_closeup.py, 2x2 bun close-up) + before_r9c_jk_pencils.png
  (pixel-identical: pencils unchanged). Max/Charlie renders = r9d ref_r9c_smooth pixel for pixel (max diff 0).
- FINAL NPZ (engine wiring loads these; shared-renderer format occ/rgb/voxel_size/origin/height/head, height 2.0, feet y=0,
  +x = character left, +z = facing):
  - Jade:    engine/out/review/chars3d_r7/r10/jade/vox/r10_520.npz  (raw P1 grid/world: r10/jade/vox/r10_520_rawgrid.npz)
  - Max:     engine/out/review/chars3d_r7/r10/max/vox/r10_520.npz      (= copy of r9c/exp2/max/vox/meshyrt_520_cleanface.npz)
  - Charlie: engine/out/review/chars3d_r7/r10/charlie/vox/r10_520.npz  (= copy of r9c/exp2/charlie/vox/meshyrt_520_cleanface.npz)
- manifests: r10/make_manifest_r10.py -> r10/{jade,max,charlie}/manifest.json + r10/manifest.json (final_npz map). Jade rows: r10_520
  (lead) + ref_r9c_jk (before, same renderer; adds back_text, patch, pencils). Page: r9/make_page_r9.py has an r10 section at the TOP
  (lineup, rows, r10 paste-back) -> docs/pages/r9_cast_local/index.html (local only, not published). Title now "r10 cast review".
- Verified: Jade head_front/head_side renders differ from the base only in the bottom chest rows (805-959) -> face untouched.
- Spend r10: fal $0, Codex 0. No engine source touched; no commits.
- Still off (not fixed, would need geometry or Jade's call): pencils in the left profile show only the blue cap (both lie in the
  x-y plane); the pencils emerge from the top of the bun rather than showing the X with tips under the bun as the paper back view
  does (canon allows tips hidden); face is the realistic r9 sculpt (by request). Max/Charlie open items from r9c remain (no r9d fixes).
- r10 Unit A DONE.
- Note for wiring: all three r10 npz are each normalised to height 2.0 (the renders frame each figure the same), so relative cast heights must be set in the engine.

## r10b
Jade on r10: face looks doubled (two sets of brows); pencils should sit at the BASE of the bun (bun/head junction). Paint-only face fix; pencils = prop voxels may move; bun/head shape fixed. Out r10/jade/r10b_520_*.
- brows: r10/jade/work/r10b/brows_r10b.py (paint only, asserts changes only y 469-476): the native bake has brow (y 473-476) + a brown
  upper-lid crease band (y 469-471) between brow and lash line = the "second brow". Crease voxels (front shell 2 deep, eye x 74-87 /
  91-105, mean rgb 75-200, warm) blended 75% to cheek skin #ecd1c2; lash/iris/hair (<75) untouched; brow (45-150) 30% toward soft
  black #262120. 113 crease + 40 brow voxels.
- pencils: r10/jade/work/r10b/pencils_r10b.py: re-runs jadefix_r9b.fix_pencils (patched via source: crossing param, removal-only
  mode, extents override, tip half only inside existing voxels). Check: full r9b pass on r9/jade/work/vox_jp_mv4j_s7_520_canon.npz
  reproduces the r10 pencil box exactly (occ diff 0, rgb diff 0). Pencil box pasted from the removal-only state (old pencils out,
  r9 hair back), new pencils with the crossing at 390-grid (69, 369.5, 32.5) = 520 idx (91, 492, 42.5) = the bun/skull junction
  notch (was (69, 371, 22) = bun centre): 10.5 U forward, 1.5 U down. Same size/angle/lean/colours, pink -x / blue +x, caps up
  (top row 521-523). Occupancy changes only at y>=482, z<=43 (pencils, behind the face); face/head untouched.
- outputs: r10/jade/r10b_520_<6 views>, _back_text, _patch, _pencils, _eyes (eye close-up x3 of head_front); before =
  r10_520_eyes.png / r10_520_pencils.png / r10_520_head_*.png. Manifest: make_manifest_r10.py (Jade rows r10b lead, r10, ref_r9c_jk);
  page r10 section shows r10b at top (local only).
- FINAL NPZ (supersedes r10 for Jade): engine/out/review/chars3d_r7/r10/jade/vox/r10b_520.npz  (raw grid: r10b_520_rawgrid.npz).
  Max/Charlie unchanged: r10/{max,charlie}/vox/r10_520.npz. r10/manifest.json final_npz updated.
- Spend r10b: $0. No engine source touched. Open: from straight back the pencils still show above the bun top (the bun hides the
  junction from behind); profile still shows mostly the blue cap.
- r10b DONE.

## r10c
Jade likes r10b. Note: a hair strand partly skin-toned (fringe strand over the forehead). Paint only: skin-coloured hair-strand voxels -> hair colour.
- found: the fringe strand over the image-right forehead (520 idx x 94-110, y 464-484) hangs in front of the forehead (front z ~103
  vs forehead ~96, air gap behind) and was baked skin/brown partway down (also across the outer corner of that eye). Image-left light
  patches (x 78-85, y 476-484) are at forehead depth = real skin between strands -> left as is. Side view: ear skin only, no strand.
- tool: r10/jade/work/r10c/strands_r10c.py (paint only, asserts nothing; occupancy checked equal): face baseline = normalised-gaussian
  fill of solid skin columns' front depth; voxels > baseline + 2.5 that are warm/non-hair -> nearest NEUTRAL hair colour (r-b < 8;
  brown-cast sources gave a brown patch). Keep-outs: nose/lip strip x 84-98 y < 470, everything y < 448 (chin/neck/headphones
  were caught in the first try). 118 voxels changed, x 94-110, y 464-484, z 87-103.
- outputs: r10/jade/r10c_520_<6 views>, _back_text, _patch, _pencils, _eyes, _strand_front (head_front crop x3), _strand_q34 (q34 head
  crop x4); before = r10b_520_strand_front.png / r10b_520_strand_q34.png. Manifest Jade rows: r10c (lead), r10b, r10, ref_r9c_jk.
  Page: r10c note + row on top (local only).
- FINAL NPZ (supersedes r10b for Jade): engine/out/review/chars3d_r7/r10/jade/vox/r10c_520.npz (raw grid: r10c_520_rawgrid.npz).
  Max/Charlie unchanged: r10/{max,charlie}/vox/r10_520.npz. r10/manifest.json final_npz updated. Spend $0; no engine source touched.
- r10c DONE.

## r10d eyes
Jade on the r10c half-1 cut: her eyes read too dark (whites not as white as Max's/Charlie's). Paint only on r10c_520 (face geometry locked).
Work: r10/jade/work/r10d/ (facemap.py = front-voxel map tool, map_*_eyes.png).
- measured (front voxels, eye boxes): Max sclera (lum>=170, r-b<=35) 11 vox mean rgb (225,212,202) lum 213 r-b +24, brightest (248,241,234);
  Charlie (r-b<=42) 12 vox mean (230,212,197) lum 213 r-b +33. Their skin ~ (250,215,189)/(249,211,182). Jade skin (221,194,178).
  Jade r10c "whites": light spots in the eye recess rows y465-466 = (130..192, 103..172, 94..159), lum 101-174 (mean ~125), r-b +24..+36,
  i.e. grey-brown, darker than her skin. No voxel in her eyes is lighter than skin.
- geometry: Jade's eye opening is a recess (front z 88-90 vs lids 92-95; Max/Charlie eyes are flat), 2 rows tall (465-466), upper lash
  2 rows (467-468, lum <60), lower lid y464 brown (lum ~110-130). Iris dark core 5 wide (x75-79 / x97-100) in a ~10-11 wide opening
  vs Max 3-4 of ~9: iris somewhat large + recess AO + thick lash contribute; paint-only fix targets the sclera colour.
- tool: r10/jade/work/r10d/eyes_r10d.py (paint only; asserts occupancy equal and exactly 11 voxels changed). Sclera = front voxel of
  11 listed columns in the eye openings (y 465-466): image-left eye x73-74 (outer, 2x2) + x80-81 y465 (inner); image-right eye
  x101-102 (2x2) + x96 y465 (inner). Each asserted: in the recess (front z <= 90), lum >= 95 (not iris/lash), r-b <= 36 (not lid skin).
  Left out: lower-lid row 464 (brown, also recessed), outer-corner x105-106 (lid beyond the lash corner), iris-rim greys (lum 75-95).
  Colour = Max+Charlie mean (228,212,199) x per-voxel 0.93-1.06 (follows old lightness) x gain.
- gain 1.0 (d1): voxel mean (223,208,195) but render_r9d head_front sclera pixels mean lum 150 (Max 165 / Charlie 165; p90 156 vs
  189/178) -> the recess shading dims them. gain 1.12 (d2): voxel mean (248,232,218), lum 233, r-b +29; render sclera px mean
  (175,166,156) p90 190 = Max (174,165,157) p90 189. d2 chosen.
- FINAL NPZ: r10/jade/vox/r10d_520.npz (+ r10d_520_rawgrid.npz); r10c untouched. Close-ups: r10/jade/work/r10d/eyes_heroes_d2.png
  (Max | Charlie / Jade r10c | r10d), eyes_q34_d2.png, eyes_front_d1z.png, q34_full.png, rend/.
- next: engine re-seg/export for jade (views.py src() r10d first), in-cut frames 82-85 s.
- engine: assets/cast_r10/jade.{json,bin} backed up as *.r10c.bak; re-running seg+export on r10c reproduced them bit for bit; views.py
  src() now r10d > r10c > r10b (old copy views.r10c.py.bak); r10d export: json identical, bin differs in exactly 33 bytes (= 11 voxel
  colours). r10/manifest.json final_npz jade -> r10d (round r10d; old copy manifest.r10c.bak.json). Page/manifest rows not rebuilt.
- in-cut (--cast r10, stills only): out/dev/cast_r10/r10d/{r10c,r10d}/t{82.5,83.5,84.5,85.5}.png; zoom cut84.5_r10c_top_r10d_bottom.png,
  cut_faces_r10c_vs_r10d.png. Faces are ~15 px in these shots; at 84.5 r10d shows a small white beside each iris like Max's, r10c none.
  Pixel diff r10c vs r10d: 0/1/13/6 px at 82.5/83.5/84.5/85.5 (only the eyes).
- r10d DONE (uncommitted, nothing published, $0).
