# Opus cover 15 PAUSE 11:55 (Charlie r1 PROFILE round; lead tmp/p15, tags p15*) -- NOTHING DELIVERED YET; delivered/pinned build is still p14x02

Start build p14x02. All work glb-level (no Blender): tmp/p15/glbtex.py, glbmesh.py, shots.py (eye/head orbits 60-100 x pitch -15/0/15), rend.sh, grid.py, nv.sh, abpack.py (A|DRAWING|B balanced), judge_prompt.txt; score with tmp/o8/abscore.py.
Measured gaps (p14x02): profile LPIPS .0879/.0947, iou_head .878/.894, skin dE 2.27/.81; eye = pale edge-on Body lid 'lump' + doubled eye 65-80 deg; cap crown (profile drawings put cap ~25 mm higher than front/q34 -> not fixable without q34 loss); profile nose tip ~5 mm higher in the profile drawings than front/q34 (drawing disagreement, real warp p15s03 cost front/q34 LPIPS -> rejected).

READY-TO-DELIVER CANDIDATE: **p15x05** (judged as p15x04, pixel-identical in Godot, max diff 1/255) = p14x02 + hair h07 + eye patch e16 + profile skin tone s07, 39/39, every non-profile view's LPIPS identical to p14x02;
 profile LPIPS .0879/.0947 -> .0731/.0813, iou_head .878/.894 -> .889/.908, profile skin dE -> ~.3/.1. Whole-head judge p15x04 vs p14x02 (tmp/p15/jx04, seed 1594, A 10/22) **8-0-3** (splits = front/q34, where only outer hair changed).
 Recipe (from work/charlie_r1):
  .venv/bin/python tmp/p15s/glbcol.py p14x02 _m1 tmp/p15s/vg4.npy lin
  .venv/bin/python tmp/p15h/glbedit.py build/_m1.glb build/_m2.glb hair=tmp/p15h/hopt1.json hairkw='{"fgate":[100,120,1.45,1.48]}'
  .venv/bin/python tmp/p15e/patch.py _m2 _m3 tmp/p15/cfgQ.json      (cfgQ = eye fork's cfgP with tone ref metric/out/p15s07/head_profile_%s.png)
  .venv/bin/python tmp/p15e/qsnap.py build/_m3.glb build/p15x04.glb ; rm build/_m1* build/_m2* build/_m3*
  .venv/bin/python tmp/p15/col2uv.py build/p15x04.glb build/p15x05.glb   (moves Body COLOR_0 tone into TEXCOORD_1/2 so model-viewer doesn't darken the face)
  look build/p15x05_look.json = p15e16 look (paintlash side_mode 1, side_ang [26.5,26.6]; JadeLashPaint_Patch render_priority -1) + p15s07 paint prof_* keys (prof_vtx 1) + paint.prof_vtx_uv 1.
 Shared Godot code changed (all defaults = old behaviour): paint_lash.gdshader side_mode/side_ang (eye fork, backups tmp/p15e/*.orig), viewer.gd render_priority look key, paint_skin.gdshader prof_gain/prof_vtx/prof_dv/prof_lod (skin fork) + prof_vtx_uv/CUSTOM0 (lead; backup tmp/p15/paint_skin.gdshader.pre_vtxuv).
 metric/out/p15x05 scored: 39/39, profile LPIPS .0731/.0814, other views identical to p14x02.
 DELIVERY (not done): rollback copies (build/charlie_r1.glb -> tmp/p15/charlie_r1_pre_p15.glb, build/charlie_r1_look.json, page/notes.json); cp build/p15x05.glb to build/charlie_r1.glb + docs/pages/jade_char_local/media/3d/charlie_r1.glb; build/charlie_r1_look.json = p15x05_look.json (look CHANGES this time); page/publish.py p15x05 charlie-char-r1-2026-12-06h --base p14x02; pin docs/pages/faces_local/pin_charlie.txt = p15x05; tools/update_faces.sh.

SECTIONS + JUDGES (all fresh Opus, balanced; biased runs discarded):
 EYE (fork tmp/p15e, recipe tmp/p15e/RECIPE.txt): drawn-skin shell EyePatch (profile drawing projected via solved camera, heightfield 2 mm over rest/blink/smile/sing) + exclusive horizontal-yaw side-card hand-over + qsnap (side card snaps shut at first blink in-between) + EyeLid mesh (closed-lid line, zero-area at rest, expanded by blink morphs).
  e06 vs p14x02 10-0 (pack_e06 s1515); e08 vs e06 5-5 (s1518); e13 vs e06 6-4-1 (s1520); e14 vs e06 2-4-4 (tmp/p15/je14 s1531; blink stub lost); **e16 vs e06 6-0-4** (pack_e16 s1532). Best p15e16: patch.py p14x02 _r tmp/p15e/cfgP.json ; qsnap.py build/_r.glb build/p15e16.glb.
 HAIR (fork tmp/p15h, recipe tmp/p15h/RECIPE.txt): glb-level radial push of outer Ringlets/Scalp fitted to 8 drawings' silhouettes (tmp/p15h/hopt.py).
  h01 vs p14x02 9-1 (tmp/p15/jh1b s1561; j1 discarded all-A); h03 temple lift lost 0-6-1 / 0-8-1 (pale skin patch under the sideburn); h07 (front-temple fade) vs h01 10 splits (biased) -> take h07 (front LPIPS identical). h04 brow lift parked (revealed skin dirty; probe tmp/p15h/reveal/).
 SKIN (fork tmp/p15s, recipe tmp/p15s/RECIPE.txt): per-vertex profile tone gated 60/85/120/150 deg. s01 6-0 (judge measured colour), s06 vs p14x02 10 splits, s07 vs s06 10 splits -> below visibility, adopted as metric-only (profile dE/LPIPS). Optional unjudged: s08 left-pinna gated mip blur (pack pk_s02), s09 gated nose offset (pk_s09).
 MERGES: x01 (h01+e06), x03 (h07+e16+s07) whole-head 3-1-5 (cheek band from patch tone vs untoned render) -> x04 fixed it (cfgQ) -> 8-0-3.
 BROW fork final (paused, tmp/p15b/RECIPE.txt): no candidate ready, no pack (seed 1570 unused). The profile drawings put the brow ~15 mm higher than the painted brow, while the q34 drawings agree with the paint, so keep the height and only extend the tail (paint ends at theta 34/31 deg; drawings run it to ~45). The temple 'imprint' acts as hair shadow: broad cleaning (b06) cost front +.0007, q34_l +.0066, profile_l +.0094 -> never clean broadly or in front of the ear. lift2 15 mm alone: profile_r .0947->.0901, q34_smile +.0019. Next: score b07 (brow-zone clean) / b08 (+tail), else tail-only + lift2 15 mm, judge vs p15x05.
 BROW (fork tmp/p15b, recipe tmp/p15b/RECIPE.txt; paused): p15b02 = glbedit p15h07 lift2=.015,.015,45,18,1.49,1.505,1.535,1.575,.02,.04 + glbtex JadeSkinPaint=tmp/p15b/a02.png (temple clean + brow tail) -- UNJUDGED; must be rebased onto p15x05 (lift2 + head-atlas swap) and judged vs p15x05 incl. q34 temple/sideburn crops before use.
NEXT: (1) finish p15x05 scoring, deliver as above (judge result in hand), lessons into the skill; (2) brow p15b on top of p15x05, judge; (3) too hard: cap crown height (drawings disagree), profile nose/chin (drawings disagree), profile_r contour nan (hair over brow), eye jump ~1 cm at the 65-66 deg hand-over (drawing vs 3D eye position).
Disk: own new ~420 MB (build p15e06/e14 json/e16, p15h07, p15s07, p15x04, p15x05, p15b02 + metric/out); deletable after delivery: p15e06, p15e14 leftovers, p15x04, metric/out of rejected tags.

# Opus cover 14 (Charlie r1, 2026-12-06 09:10 -> ~10:05)

Lead tmp/p14 (tags p14a* ear-front seam / p14x* merges), forks: sideburn tmp/p14s (p14s*), ear interior tmp/p14k (p14k*),
FRECKLES tmp/p14f (p14f*; Jade decided charlie_freckles = MATCH THE DRAWING, light speckle). Start build p13x04.
Tools: tmp/p14/earshots.py (ear orbit shots, both ears, yaw 30-110, pitch +-15), rend.sh TAG SHOTS OUT (own flock), mont.py, cmp.py,
tex.sh SRC TAG TEX (texture swap; SETTER=tmp/p13s/sethead.py for the head atlas), lp.py (LPIPS table), headband.py, sideskin2.py (= p13s sideskin, side from c, keeplo option).
FINAL DELIVERED: **p14x02** = p14x01 + pinna atlas tex_p14/pin_x02.png (right ear: fork r1 smooth convexity/AO/bowl shading + flap.py luminance recolour of the
 flap in front of the ear; left ear: fork k05 clean atlas + sideburn-fork s07 boundary gains) + head atlas tex_p14/h02.png (adds s07 left contact shadow t07).
 Texture-only on p13x04 (geometry, look unchanged). Both glbs; page charlie-char-r1-2026-12-06g; pin p14x02. Chain: tmp/p14/RECIPE.txt. 39/39.
 Judges (all balanced, fresh Opus): right flap a12 8-2 (j1418), right interior 9-0-1 (j1419), merged right 10-0 (j1420), left combo 11-1 (j1421),
 x02 vs x01 8-0-1 (j1422), whole head vs p13x04 8-0 (j1423).
 ID judge (id2 seed 1424): 46/46, 23/23 pairs, confidence 60; decided by 'render slightly smoother' (measured) + the twin leak; ears 2 sheets (p14x01: 38/46, ears 10).
| LPIPS | p13x04 | p14x02 |
|---|---|---|
| front / q34_l / q34_r | .0409/.0596/.0487 | .0412/.0573/.0490 |
| profile l / r | .0900/.0936 | .0879/.0947 |
| q34_high / q34_low / high_front | .0540/.0452/.0493 | .0530/.0443/.0498 |
| blink / smile / sing | .0407/.0521/.0764 | .0419/.0528/.0760 |
| q34 smile / sing | .0858/.1074 | .0846/.1057 |
Too hard / left: right ear's flap is still a flat sheet in geometry (tragus missing; needs local remesh); pinna/head seam faint at the ear back; LPIPS rises
 on right-ear views with the clean shading (judges prefer); sideburn retone alone never won; ID judge tells after the ear: nose/lip projection marks
 (nostril ghost outline, upper-lip speck), brow-top smear, iris disc, stair-stepped lip line.

DELIVERED so far: **p14x01** = p13x04 + head atlas tex_p14/h01.png (tmp/p14/mergehead.py tex_p14/h01.png tmp/p14/sr05.png --freck tmp/p14f/p14f08.png):
 (1) right-ear front refill sr05 (tmp/p14/sideskin2.py p13x04 tmp/p14/tpR.npz tex_p13s/s03.png tmp/p14/sr05.png c=-0.070,1.465,0.025 rin=.036 hpclip=3 pin0=0 pin1=.0001 keeplo=.004 keepk=1;
     tpR = texpos.py p13x04 0 -0.070,1.465,0.025 .045): judges 6-0 (j1 seed 1401), LPIPS neutral;
 (2) freckles p14f08 (fork tmp/p14f/RECIPE.txt; positions from the drawings, procedural soft dots): 6-0 (j1406), merge confirm 8-0 (j1415).
 Both glbs, look unchanged, 39/39 (q34_l .05997 vs bar .06 -- any q34_l rise fails a cell). ID judge 38/46 sheets, 19/23 pairs (was 45/46, 22/23);
 top tell now the ear (10 sheets: 'flat orange, streaky, skin strip in front of the ear, dark flat conch'), then nose/lip projection marks, brow smear.
 Page charlie-char-r1-2026-12-06f (--base p13x04). Rollback tmp/p14/charlie_r1_pre_p14.glb (= p13x04), charlie_r1_look_pre_p14.json, notes_pre_opus14.json.
Rejected: sideburn shadow retone (fork tmp/p14s, tone.py/tone2.py; q34_l .0596->.0537) 0-4-6 and 0-2-8 (darker skin makes the ear edge pop) -> no win;
 freckles f11 (darker bridge dots) 1-5 'dirt'; full right refill a04 (q34_r +.009); pinna-side ratio feather seam2.py (triangle patches); left flap (q34_l .0605 fails);
 right flap recolour a10 (full head colour + keep .5) 0-10 'saturated orange stripe'. Testing a12 = flap.py lum-only.

Diagnosis: the pale 'flap' with a hard edge in front of the RIGHT ear (q34_r, profile_r, every orbit view) = the old drawn-ear imprint baked into the
HEAD atlas just outside the pinna material (dark crescent + pale strip), next to the smooth procedural pinna flap. Grey render: no geometric line.

# Opus cover 13 (Charlie r1, overnight, 2026-12-06 01:25 -> 05:35; usage-limit stop 01:45-05:20)

Lead tmp/p13 (judging, merges p13x*), forks: sing mouth tmp/p13m (p13m*), left ear tmp/p13k (p13k*), sideburn/collar tmp/p13s (p13s*).
The lead ran every judge (fresh Opus, balanced: tmp/p13/abdiff.py = pixel-diff-centred zoom sheets, or tmp/o8/abbal.py; tmp/o8/abscore.py; own seed per
pack; keys in tmp/p13/keys). Every judge below was unbiased (A 4-8 of 8-16).

FINAL DELIVERED: **p13x04** = p12y33 + left-ear subdivision/bowl carve/procedural retex (k07) + sideburn skin refill (s05) + collar stripe flatten (s04)
+ collar zonecut + sing-only lip ring (m05 recipe regenerated on p13x03). Both glbs (build/charlie_r1.glb + docs/pages/jade_char_local/media/3d/charlie_r1.glb);
look unchanged. Body 15077 -> 16061 (earsub) -> +zonecut verts -> + lip ring verts; zonecut and the lip ring select by geometry/regenerate indices.
Rollbacks: tmp/p13/charlie_r1_pre_p13.glb (= p12y33), tmp/p13/charlie_r1_look_pre_p13.json, tmp/p13/notes_pre_opus13.json.
Page: publish.py p13x04 charlie-char-r1-2026-12-06e --base p9f9 (39/39; notes.json "changed" has a Cover 13 entry). Chain: tmp/p13/RECIPE.txt.
Kept in build/: p13k07 (retex source), p13x03 (pre-mouth), p13x04. All other p13 tags deleted.

## Scores (same-session NVIDIA Godot renders, CPU scoring) — IoU unchanged to 4 dp everywhere, 39/39
| LPIPS | p12y33 | p13x04 |
|---|---|---|
| front / q34_l / q34_r | .0424/.0554/.0487 | .0409/.0596/.0487 |
| profile l / r | .0871/.0936 | .0900/.0936 |
| q34_high / q34_low / high_front | .0570/.0449/.0497 | .0540/.0452/.0493 |
| blink / smile / sing | .0409/.0532/.0801 | .0407/.0521/.0764 |
| q34 smile / sing | .0865/.1132 | .0858/.1074 |
q34_l/profile_l rise = sideburn refill (the drawing has a hair edge there; judges prefer the clean skin 4-0-1).
## Judges
- MOUTH p13m05 vs p12y33 6-0 (j5 seed 1305: p12y33 'torn lip flaps, skin wedges'); merged p13x04 vs p13x03 4-2 (j9 seed 1309: loses both FRONT corner zooms,
  'dark speck hole + wedge flap'). m06 (14 mm push: teeth show), m07 (selective pull: pale wedges back) rejected by eye.
- EAR p13k07 vs p12y33 5-1 TWICE (j3 seed 1303, j8 seed 1308): wins q34_l/high/low, front, high_front ('warm dark bowl'); loses profile_l both times
  ('streaky smear in the bowl' = bowl shadow on the carved front flange). k12 (shadow moved off the flange) 3-3 (j6) -> not used.
- SIDEBURN p13s05 vs p12y33 4-0-1 (j1 seed 1301; tell 'pale ragged patch with smudged ear-like blob under the hair tip').
- COLLAR p13s04 vs p12y33 2-0-2 (j2) + 4-0 (j4); zonecut p13s07 vs p13x01 5-0 (j7 seed 1307: 'dark band with hard jagged edge under the rib').
- WHOLE HEAD p13x04 vs p12y33 8-0 (j10 seed 1310; decided on the collar band and the sideburn patch).
- ID judge (Opus, both orders, seed 1313): 45/46 sheets, 22/23 pairs (fail, same as p12y33). Tells: smooth skin / no freckles ~40 (canon pending,
  charlie_freckles), ear 'smeared/stretched, streaked behind the ear, blurred bowl' 10, neck/lower face flat orange 7, eye outer-corner notch 4,
  faceted jaw 3, nostril notch 2; lip-corner line weak (seen on both sides).
## Lessons (also in the character-face-match skill)
1. Open-mouth corners need geometry that carries the lip colour into the mouth: a sing-only lip ring hidden behind the skin in other keys beat
   the torn flaps 6-0, where dark cards lost three times. Regenerate its indices per build and run it last.
2. Carve a foreshortened bowl inside a hand-traced drawn polygon and re-run procedural shading (5-1 x2); watch the profile view (the carved
   flange faces it head-on).
3. 'Ragged patch' by a sideburn = old imprint baked into the albedo beyond the earlier blur radius: map the UV area first; LPIPS rises, judges win.
4. Collar bands: flatten baked stripes, then cut the zone faces along the rib edge (material boundary = geometry, not paint).
5. Fork rounds that return candidates and get resumed by message (SendMessage) work well: the lead judged 10 packs in ~1 h of active time.
## Too hard / left
1. Sing mouth FRONT corners: a small dark speck hole (a pulled opening vertex drags a skin triangle off its pixels) + dark bag-wall corner planes +
   faint streak above the upper lip (render-derived margin texture). Next: pin the triangles next to the ring instead of pulling; bag-wall tone.
2. Left ear profile_l smear (k07's bowl shadow on the carved flange) and the pale front-rim band/tragus: the tragus needs denser local geometry
   on the flange's front edge (carve bump reached 12 verts/0.5 mm). Ear behind-ear streaks (ID judge).
3. Collar corner ticks + ragged neckline outline: the neckline is a straight texture row over large triangles -> remesh the collar line.
4. Light vertical seam on the nape (back view, both builds).
5. Sharp chin-to-neck corner in profile (drawings disagree ~18 px); eye outer-corner notch and nostril notch (ID judge); freckles pending Jade.

# Opus cover 12 (Charlie r1, overnight, 2026-12-06 00:08 -> 01:25; usage-limit stop ~00:15-00:27)

Lead tmp/p12 (p12k*: left-ear concha; p12x*/p12y*: merges + shirt rebase), forks: jaw/neck tmp/p12j (p12j*), sing mouth tmp/p12m (p12m*),
shirt tmp/p12s (p12s*, fresh Opus). Forks can't spawn judges: the lead ran every judge (fresh Opus, tmp/o8/abbal.py + abscore.py or
tmp/p12s/abclose.py for close shots, own seed per pack, pixel-diff first). All judges below unbiased (A 5-9 of 10-16) unless noted.

FINAL DELIVERED: **p12y33** = p11k26 + left-ear concha shading + neck-tube normals + jaw/neck outline subdivision + shirt fixes
(both glbs: build/charlie_r1.glb + docs/pages/jade_char_local/media/3d/charlie_r1.glb; look unchanged = build/charlie_r1_look.json).
Body is now 15077 verts (jawsub): any future per-vertex-index step must be applied on a pre-jawsub build and jawsub re-run (RECIPE).
Rollbacks: tmp/p12/charlie_r1_pre_p12.glb (= p11k26), tmp/p12/charlie_r1_look_pre_p12.json, tmp/p12/notes_pre_opus12.json.
Page: publish.py p12y33 charlie-char-r1-2026-12-06d --base p9f9 (notes.json "changed" has a Cover 12 entry).
Full chain: tmp/p12/RECIPE.txt ("DELIVERED CHAIN"); region recipes tmp/p12j/RECIPE.txt, tmp/p12s/RECIPE.txt, tmp/p12m/RECIPE.txt.

## Scores (same-session NVIDIA Godot renders, CPU scoring)
| | p11k26 | p12y33 |
|---|---|---|
| cells | 39/39 | 39/39 |
| IoU front / q34_l / q34_r | .9787/.9725/.9718 | .9765/.9741/.9730 |
| LPIPS front / q34_l / q34_r | .0439/.0575/.0490 | .0424/.0554/.0487 |
| profile l / r | .0878/.0921 | .0871/.0936 |
| q34_high / q34_low / high_front | .0604/.0477/.0583 | .0570/.0449/.0497 |
| blink / smile / sing | .0405/.0551/.0811 | .0409/.0532/.0801 |
| q34 smile / sing | .0887/.1135 | .0865/.1132 |
| whole-head judge vs p11k26 (8 views, seed 1218) | | **8-0** (decided on neck/collar: p11k26 'neck notch at collar, broken collar patches, shoulder dent'; faces/ears 'almost the same' at full-head scale) |
| ID judge (Opus, both orders, seed 1212) | 46/46 | 45/46 sheets, 22/23 pairs (fail; tells: freckles ~30, ear 'smeared/flat orange, seam at jaw' ~10, neck ~7, lips 4) |
profile_r +.0015 = shirt back-collar/shoulder shading (judged better: backR 2x win).

## 1. Ear (lead) — answer to "should the remodel ship": YES
q34_l ear pixels in p11k26 were brighter and much flatter than the drawing (L p10/p50/p90 104/142/150 vs drawn 78/126/163; p10x16 80/125/155):
the new concha is small/high and the lower-front of the pinna is a flat stretched sheet facing the q34 camera. tmp/p12/conch.py paints a
soft warm bowl shadow from the geometry (depth below the pinna's lateral convex envelope + 3D gaussians at the pinna points under the drawn
bowl centre / intertragic notch), LEFT ear only, gated off texels the FRONT camera faces more than q34_l.
- ungated p12k03 vs p11k26 3-2-1 (wins all 3 q34; loses front/high_front: 'dark front-edge streak').
- **gated p12k09 vs p11k26: 5-0-1 TWICE** (j3 seed 1203, j5 seed 1205: wins q34_l/high/low, front L, high_front L; profile_l split).
- p12k09 vs p11c19 (old painted ear + neck): 4-1-4 (wins profile l/r, q34_r, front R; loses left high_front 'darker/too orange';
  left q34s now splits, were losses). So remodel + k09 shading beats both.
- right ear same treatment p12k13 LOST 1-3 ('dark tragus blotch'); softer AO (k12) ~identical; geometric concha deepening (k20: the
  flange has only ~17 verts, 1.6 mm) no visible change -> deleted.
## 2. Neck/jaw (fork p12j) — tmp/p12j/RECIPE.txt
The faceted neck = lighting of wrap folds (custom normals), not texture. p12j11 (normals copied from a Laplacian-smoothed copy) 3-3-2
('bright streak', 'hard facet down the neck front' = crease at region edge). Round 2: harmonic normal diffusion in the neck tube (>= 4 mm
below the jaw underside; under-chin shadow kept) + dent fill on the +x neck side: p12j16 7-0-1; + jaw/neck outline subdivision
(jawsub_s.py) p12j17 **8-0**. Merged with the ear: p12x02 (pixel diff = union).
## 3. Sing mouth corners (fork p12m) — NOT fixed, too hard
Pale corner slivers = lip-decal bridge polys that ARE the closed lip line in neutral (no texel change possible). Dark sing-only corner cards
(zero area except x_sing; neutral pixel-identical): p12m19 1-5, p12m23 1-5, p12m27 (flap-only, feathered) 0-6: 'dark wedge/rectangle
outside the lip line', stripes. Needs real corner topology (inner-lip rim rolling in as the jaw opens) + refit x_sing.
## 4. Shirt (fork p12s, rebased by the lead) — tmp/p12s/RECIPE.txt
Fork p12s15 (on p11k26): 5-0 metric collar crops, 10-1 close-ups. Deltoid dent = Godot skins the REST normal with the blended bone matrix
(15 deg off at the shoulder in A-pose): posenorm.py pre-compensates rest normals over A 68 / arms 30 / T poses. Hem: 9 faces reassigned
to one edge loop. Tag: 3 shirt faces -> zone material. Pale back band: zone charcoal faces -> shirt material (z2p .30) + 14-view gains.
Rebased on p12x02: with foldfix (p12y15) only 3-2 (front/q34_l collar 'tick + dent'); z2p=0 (y25) 2-3; **without foldfix p12y33:
5-0 metric (j9) + 11-0-1 close-ups (j10, t_side split)**. Changes only rows >= 690 in every metric view.

## Lessons (also in the character-face-match skill)
1. Foreshortened remodelled concha: paint the bowl shadow from geometry (envelope depth + blob at the drawn bowl), and gate it off
   front-facing texels; per ear (the ear that already won lost with it).
2. Faceted neck = normals; diffuse normals harmonically with the original normals as boundary (no crease), keep the under-chin band.
3. Godot skins rest normals: pose-average them for shoulders (shirt dent).
4. Re-judge a fork's chain after rebasing on a different base: foldfix that won on p11k26 lost on the subdivided build.
5. Pixel-identical-elsewhere merges composed exactly (k09 + j17, x02 + shirt): judge the components, verify the union by pixel diff,
   then one whole-head regression judge (8-0).
6. Forks must not delete pack dirs while the lead judges them (lost j3's key once).

## Too hard / left
1. Sing mouth corners (see 3).
2. Left ear 3/4 shape: the new pinna is narrower/pointier than the drawn round helix; the face-side flange is a flat stretched sheet with
   ~17 verts (needs subdivision + a real tragus/concha extension; rotating out failed IoU in cover 11).
3. Ghost bump + ragged pale skin below the left sideburn in q34_l/profile_l (geometry shading + hair alpha edge; head texture there is
   already smooth: a 3D blur of it changed 0 rendered px).
4. Front collar rib: faint lighter wedges at the zone/shirt boundary; collar-zone corner ticks remain (foldfix lost on this base).
5. Sharp chin-to-neck corner in profile: the two drawn profiles disagree by ~18 px on the jaw underside.
6. ID judge: freckles (canon pending Jade, charlie_freckles), ear 'flat orange', lips 'doubled line'.

# Opus cover 11 (Charlie r1, overnight, 2026-12-05 22:12 -> 2026-12-06 01:45; usage-limit pause 22:40-23:10)

Lead tmp/p11 (p11k*: ear remodel), forks: hair over the ear top tmp/p11h (p11h*), chin/neck tmp/p11c (p11c*). Forks couldn't spawn judges:
the lead ran every judge (fresh Opus, tmp/o8/abbal.py + abscore.py, own seed per pack, pixel-diff first).

FINAL DELIVERED: **p11k26** = p11c19 (neck) + ear remodel (both glbs; look unchanged = p10e07's = build/charlie_r1_look.json).
Rollbacks: tmp/p11/charlie_r1_pre_p11.glb (= p10x16), tmp/p11/charlie_r1_look_pre_p11.json, tmp/p11/notes_pre_opus11.json.
Page republished: publish.py p11k26 charlie-char-r1-2026-12-06a --base p9f9 (notes.json "changed" has a Cover 11 entry).

## Scores (same-session NVIDIA Godot renders, CPU scoring)
| | p10x16 | p11c19 (neck) | p11k22 (ear) | p11k26 (both) |
|---|---|---|---|---|
| cells | 39/39 | 39/39 | 39/39 | 39/39 |
| IoU front / q34_l / q34_r | .9766/.9717/.9716 | .9782/.9731/.9714 | .9771/.9711/.9719 | .9787/.9725/.9718 |
| LPIPS front / q34_l / q34_r | .0382/.0488/.0410 | .0390/.0491/.0428 | .0431/.0572/.0472 | .0439/.0575/.0490 |
| profile l / r | .0863/.0887 | .0874/.0887 | .0867/.0921 | .0878/.0921 |
| q34_high / q34_low / high_front | .0609/.0434/.0604 | .0544/.0426/.0578 | .0668/.0486/.0608 | .0604/.0477/.0583 |
| blink / smile / sing | .0381/.0507/.0777 | .0386/.0515/.0785 | .0400/.0543/.0803 | .0405/.0551/.0811 |
| q34 smile / sing | .0829/.1071 | .0830/.1075 | .0886/.1130 | .0887/.1135 |
| ID judge (Opus, both orders, seed 1111) | 45/46 (p10m4, cover 10) | — | — | 46/46 sheets, 23/23 pairs (fail; judge spread) |
LPIPS rises with the ear (the old pinna atlas was a reprojection of the drawings: LPIPS likes it, judges don't). p11k26 renders = p11c19 pixels
outside the ear and p11k22 pixels outside the neck (pixel-diff = union, <=2 px elsewhere).

## Judge results (balanced; win = same pick in both orders)
- NECK p11c19 vs p10x16: 8/8 (pale band / patch outline gone). Geometry step alone (p11c19 vs p11c17): 2 wins, 6 splits, 0 losses.
- EAR (all vs p10x16, 8 crops: q34_l/r, q34_high/low, profile_l/r, front L/R):
  reprojected drawing on the new geometry p11k06 1-7 ("dull brown, mottled"); lighter p11k07 2-6; AO-synth + 30% reprojection p11k11 2-5-1;
  smoothed mirrored geometry p11k15 0-7; flat-tone synth p11k18 2-6 / p11k19 2-6 ("grey specky concha"); warm cavity p11k20 3-5;
  **p11k22 (brighter, flat per-ear tone x AO, warm cavity) 5-3 and again 5-3 with a second judge/seed** (wins profile_l/r, q34_r, front L/R;
  loses q34_l/high/low: left ear "pale lumpy bowl, AO specks" vs p10x16's painted dark concha). Adding the drawing's low-pass shading back
  (p11k23 0-8 "sooty smears"; p11k25 left only 3-5) lost. p11k27 (wider AO lowpass, left) = pixel-identical to k22 -> its judge answered
  B 14/16 (biased, discarded).
- HAIR over the right ear top (free locks, tmp/p11h/bl_overear.py): p11h07 4-4, p11h10 1-1, p11h15 2-1, p11h16 0-3 -> no consistent win,
  not adopted (judges flip between "covers the ear top like the drawing" and "knot / notch on the ear").

## Recipe (work/charlie_r1, TMPDIR=$PWD/tmp) — full detail tmp/p11/RECIPE.txt, tmp/p11c/RECIPE.txt, tmp/p11h/RECIPE.txt
 neck: p10x16 -> p11c09 (tmp/p11c/bl_necknorm.py) -> p11c17 (necksmooth.py textures + settex2.py) -> p11c19 (necktaubin.py d_t5.npy cap=2 + bl_delta)
 ear geometry: tmp/p11/drawmask.py ; tmp/p11/earfit.py tmp/p11/fit2.json draw=1 fev=500 delta=tmp/p11/d_fit2.npy ;
   tmp/p11/fixflip.py p10x16 tmp/p11/d_fit2.npy tmp/p11/d_fit2s.npy it=0 taubin=10 ; NOEVAL=1 tmp/p11/step.sh p11c19 p11k26g tmp/p9h/bl_delta.py tmp/p11/d_fit2s.npy
 ear texture (tone source = reprojection on the same geometry, only its per-ear median is used):
   tmp/p10k/reproj2.py p11k19g tex_opus9/cv_p9t2.png tex_opus11/r19.png k=2 thr=.12 fill=.003 ps=.0012 pm=0 pr=.3 despeck=.003 dthr=10
   tmp/p11/synth.py p11k19g tex_opus11/r19.png tex_opus11/t22.png aolo=.35 aog=1.2 aoglobal=1 aosig=.005 tint=1.2 tv=-.42,-.30,-.06 sig=.0015 flatall=1 smooth=1 gain=1.22,1.19,1.13 desat=.06
   tmp/p11/tex.sh p11k26g p11k26 tex_opus11/t22.png
 (p11k19g = p10x16 + d_fit2s; same ear geometry/UVs as p11k26g, so the atlas transfers.)
 Body indices unchanged (MH ear has the same vertex indices as Body[:13380]); all neck steps select by position/material.

## Lessons
1. The wrapped pinna was a crushed MakeHuman ear: Body[:13380] keeps MH vertex order, so mpfb's base.obj ear (+ its ear targets) drops in
   index-for-index (similarity fit, targets + translation fitted to the DRAWN q34 ear masks). Real forms in one step, no topology change.
2. On remodelled geometry, NEVER reproject the drawing (5 variants lost: misregistered dark marks read as mottling/soot). A clean
   procedural atlas (flat tone x AO x warm cavity tint) beat the old ear; judges reward clean over drawing-like.
3. Judges pick ears on concha tone first: "warm smooth dark bowl" wins, "grey/specky/pale bowl" loses. Desaturated cavity tint reads grey.
4. Wing-out (ear rotated off the head) shows the q34 concha like the drawing but fails front/q34 IoU (.9487): the drawn 3/4 concha is
   texture, not geometry.
5. Pixel-identical pairs exposed a biased judge again (B 14/16): always pixel-diff first.
6. Stronger left-ear concha AO (p11k28) lost 0-4 to p11k22 ('muddy dark smudges'): the concha must be a soft warm gradient, not contrast.

## Too hard / left
1. Left ear in 3/4 (q34_l/high/low): the new concha bowl is foreshortened; needs a painted soft concha shadow that doesn't smear, or the
   ear's concha opened toward the q34 camera without growing the outline.
2. Hair locks over the ear top: judges inconsistent; maybe needs real curl cards matching the drawn lock shapes per view.
3. Submental fold (chin underside line): outline already within 1-2 px; the remaining crease is faceted jaw-edge geometry (not done).
4. ID tells on p11k26 (46/46): freckle speckle in the drawing (~36 sheets; canon pending Jade), ear still 'flat orange / smeared' in the
   primary crops (10), flat faceted neck (6), nostril/lip smudges (4).

# Opus cover 10 (Charlie r1, overnight wave 1, 2026-12-05 20:56 -> 21:55)

Lead tmp/p10 (p10*), region forks: eye-card cross-fade tmp/p10e (p10e*), half-blink tmp/p10b (p10b*), ear remodel tmp/p10k (p10k*),
chin/neck tmp/p10c (p10c*), sideburn hair tmp/p10h (p10h*). Forks can't spawn agents: the lead ran every judge (fresh Opus, abbal/abscore
balanced, own seed per pack). NB abscore keys are sheet names WITHOUT ".jpg" (a judge writing filenames scores all TIE).
Lead handed back early (21:55, harness); blink round 2 (p10b22+) and sideburn round 2 (p10h08+) forks were still building, UNJUDGED.

FINAL DELIVERED: **p10e07** (build/charlie_r1.glb + docs/pages/jade_char_local/media/3d/charlie_r1.glb, clips HatOff/Blink/BlinkBare
made by tmp/p10b/hat_clip_b.py; look build/p10e07_look.json = p9f9's + "paintlash" {fade_mode 1, norm_mode 2, pitch_w .5, card_push -.003,
push_fade [6,12], card_push_hi .001}). Page NOT republished. Pre-cover copies tmp/p10/charlie_r1_pre_p10.glb (= p9f9), tmp/p10/notes_pre_opus10.json.
The look needs Charlie's edited godot/shaders/paint_lash.gdshader (new uniforms default to the old tent; backup tmp/p10e/paint_lash.gdshader.bak).
viewer.gd NOT edited (its uncommitted Twill/Ringlets/Crown/Scalp line untouched). three.js page viewer has no card fade (Godot-only fix).

## Scores (same-session NVIDIA Godot renders, CPU scoring)
| | p9f9 | p10e07 |
|---|---|---|
| cells | 39/39 | 39/39 |
| IoU front / q34_l / q34_r | .9766/.9717/.9716 | same |
| LPIPS front / q34_l / q34_r | .0380/.0489/.0410 | .0382/.0488/.0410 |
| profile l / r | .0876/.0901 | .0863/.0887 |
| q34_high / q34_low / high_front | .0638/.0498/.0620 | .0609/.0434/.0604 |
| blink / smile / sing | .0406/.0522/.0766 | .0381/.0528/.0827 |
| q34 smile / sing | .0865/.1169 | .0829/.1071 |
| ID judge (Opus, both orders) | 42/46 (cover 9 judge) | 45/46 sheets, 22/23 pairs (fail; neutral primary views ~unchanged -> judge spread) |
front_sing/smile LPIPS cost = smile/sing eyes no longer widened by the cards (judges prefer the clean lids, see below).

## Judge results (Opus, balanced; win = same pick both orders)
- Eye cross-fade p10e04 vs p9f9: 5 wins (q34_high/low/smile/sing, front_smile), 1 loss (high_front grey half-disc), 1 tie (identical).
  Round 2 p10e05 (card_push_hi at high pitch) vs p10e04: high_front 2/2, control tie, q34_high split -> adopted.
- Sideburn p10h07 vs p9f9: 6/6 side crops (q34_l/r, q34_high/low, profiles; skin pocket by the ear closed), 2 front-temple splits.
- Half-blink p10b21 vs p9f9: 15/17 mid-blink frames (front, q34_l/r clean); lost profile_l x2 (eyeball/lashes float outside face).
- Smile/sing lids: p10e07 (cards held, Body eye region held) vs p10m4 3 wins + 1 split; p10e09 (half card motion) 3 wins/1 loss;
  p10e07 vs p10e09 2/2 front wins, q34 splits -> p10e07.
- Ear p10k20 (lighting-divided pinna reprojection) vs p9f9: LOST 0/8 (seams, streaks, mottled concha) despite LPIPS q34 -.007.
- Chin p10c14 (submental texel darken) 2/3 vs p9f9 (weak, contaminated second pass) -> no; neck edge-heal p10c16: judge position-
  biased (all B) -> discarded, read as invisible -> no.
- ID judge p10m4: 45/46. Tells: airbrushed/no pores (31), no freckles (25, canon pending Jade), ear smear (7), soft brows (5), orange neck (6).

## Recipe (from work/charlie_r1, TMPDIR=$PWD/tmp)
 p9f9 -> p10h07: NOEVAL=1 tmp/p10h/step.sh p9f9 p10h07 tmp/p10h/bl_sideburn.py off=.005 rad=.11 sub=4 erode=1 both=0 extra=1
 -> p10m3: NOEVAL=1 tmp/p10/step.sh p10h07 p10m3 tmp/p10b/halfblink.py s1=.6 s2=.3 filler=0 lidcard=1 q0=1 collall=1 s0=.95  (step.sh uses tmp/p10b/hat_clip_b.py)
 -> p10e07: tmp/p10e/step.sh p10m3 p10e07 tmp/p10e/cardexpr.py x_smile=0 x_sing=0 bodyhold=1 ; look = p10e05's (tmp/p10e/RECIPE.txt ROUNDS 1-3)
 Order matters: sideburn (no indices) -> halfblink (needs p9f9 Lash layout / x_blink) -> cardexpr. Suggest promoting tmp/p10b/hat_clip_b.py
 to tools/hat_clip.py (same clips when the in-between keys are absent). Fork recipes: tmp/p10{e,b,k,c,h}/RECIPE.txt.

## Too hard / left
1. ID bar: freckles/pores remain the top tell (Jade's charlie_freckles decision open). Grain stays .015.
2. Ear: two reprojections now lost (p9p01 0/6, p10k20 0/8) even lighting-divided; height-field pinna sculpts barely show under the paint
   shader and cost q34 IoU. Real fix = new ear mesh with more verts (current ~2.5 mm spacing) + texture rebaked to it. Profile drawings put
   the ear ~29 mm further back than the model while the 3/4 outline matches (drawings inconsistent).
3. Blink: profile mid-blink (side card squints then vanishes at .75; eyeball/lashes outside the face), q34_l skin block past the outer corner,
   faint pale smear under the eye; open->.05 stripes. Round-2 fork (p10b22+) was working on this, unjudged.
4. Sideburn: curls over the ear top and the hard straight front edge of the sideburn shell (q34_r): round-2 fork (p10h08+) unjudged.
5. Chin underside line / neck pale band: the band sits where the drawing shows the crew collar (render collar ~30-50 px lower) -> shirt
   geometry; submental line is the unfitted strip seen edge-on (texture darken helps q34_r only).
6. Smile/sing eyes now read narrower than the drawing's widened eyes (LPIPS front_sing +.006); widening needs Body lid + card moved together.

## Part 2 (Opus lead, 2026-12-05 21:54 -> 22:12, tags p10x*/p10y*)

FINAL DELIVERED: **p10x16** (build/charlie_r1.glb + docs/pages/jade_char_local/media/3d/charlie_r1.glb; build/charlie_r1_look.json now =
p10e07's look (it had never received the paintlash block; old copy tmp/p10/charlie_r1_look_pre_p10x.json). Rollback tmp/p10/charlie_r1_pre_p10x.glb
(= p10e07). Page republished: publish.py p10x16 charlie-char-r1-2026-12-05u --base p9f9 (notes.json "changed" gets a Cover 10 entry).
Recipe (work/charlie_r1, TMPDIR=$PWD/tmp):
 p10h07 -> p10x02: NOEVAL=1 tmp/p10b/step.sh p10h07 p10x02 tmp/p10b/halfblink.py s1=.6 s2=.3 filler=0 lidcard=1 q0=1 collall=1 s0=.95 side=hide sidew=.05
 -> p10x16: NOEVAL=1 tmp/p10e/step.sh p10x02 p10x16 tmp/p10x_cardfollow.py x_smile=.5 x_sing=.5 k2f=.4 k3f=1 follow=2,3 ; look = build/p10e07_look.json
| | p10e07 | p10x16 |
|---|---|---|
| cells | 39/39 | 39/39 |
| all 8 neutral views + front_blink | — | pixel-identical renders |
| front_smile / front_sing | .0528/.0827 | .0507/.0777 |
| q34_smile / q34_sing | .0829/.1071 | .0829/.1071 |
Judges (fresh Opus, balanced, own seed per pack):
- Blink r2 p10b32 vs p10m4 (tmp/p10b/judge2): profiles 8/8 WINS but q34 10/10 + front 2 LOSSES (hc/sx harder lid-card ends, corner tabs).
  -> hybrid p10x02 = only side=hide sidew=.05 (profile card tucks in): ez renders pixel-identical to p10m4 in front/q34 and to p10b32 in
  profiles, i.e. the winner of every judged crop (no extra judge needed).
- Sideburn r2 p10h15 (and p10y03 = sideburn2 chain on p10x03) NOT adopted: 3 judges, all position-biased (A 13/18; A 13/18+5 TIE; zoomed
  own pack tmp/p10x_jsb A 10/12) -> no consistent pick; LPIPS q34_r .0410->.0421. Judges describe the curl-tip edge as "fuller but jagged".
- Smile/sing: tmp/p10x_cardfollow.py = eye cards keep f x their x_smile/x_sing deltas and the Body eye region FOLLOWS the card motion (IDW of
  nearest front-card verts, x/z plane) -> lid skin + drawn lash line move together. p10x12 (f .5, both kinds) vs p10x03 (cards held):
  4 wins (all front crops: lid over the iris top like the drawing), 1 loss (q34_sing heavy-lidded), 1 split. p10x16 (q34 card kind 2 at .4 of
  that) vs p10x12: 1 win (q34_sing), 2 front ties, 2 splits, 0 losses -> adopted. Kind 3 = front card, kind 2 = 3/4 card.
  Rejected: f=1 (ragged lashes, q34_sing .1108), f=-.3 widening (LPIPS .0860: the drawing's lids are LOWER, not higher), kind 2 held + body
  following kind 3 only (torn q34 lids).
Lessons: (1) a mixed judge result (wins in one view family, losses in another) can often be split by parameter: rebuild with only the
  sub-change aimed at the winning views and prove pixel identity to each winner instead of re-judging. (2) When three fresh judges are all
  position-biased on a pair, the difference is below judge resolution: record "no win", don't keep re-judging. (3) "Widen the eyes" was the
  wrong reading of the LPIPS loss: the drawing's smile/sing lids sit over the iris top; moving the 3D lid WITH the card fixed the tears.
Too hard / left: sideburn curl clumps over the ear top (free curl geometry); jagged sideburn edge; q34_sing still slightly hooded vs the
  drawing; neck pale band (texture patch outline; collar height already matches the drawing in front within ~5-13 px); ID tells (pores/freckles).

# Opus cover 9 (Charlie r1, 2026-12-05 18:26 -> 21:45)

Ninth Opus 5.5 cover (Jade: "let Opus work on Charlie for a bit"; coordinator 18:42: stop 21:45, Astra no longer auto-resumes Charlie).
Lead tmp/p9 (tags p9*), region forks: eye tmp/p9e (p9e*), mouth tmp/p9m (p9m*), hair/shirt tmp/p9h (p9h*), ear reprojection tmp/p9p.
No Astra script or shared shader edited. All judges: fresh Opus, position-balanced (tmp/o8/abbal.py + abscore.py; identification
packs every pair in both orders: tmp/p9/idbal.py + idscore.py).

FINAL DELIVERED: **p9f9** (build/charlie_r1.glb + docs/pages/jade_char_local/media/3d/charlie_r1.glb, clips HatOff/Blink/BlinkBare;
look build/p9f9_look.json = v810's; page charlie-char-r1-2026-12-05r, publish.py p9f9 --base v810). Pre-cover copies:
tmp/p9/charlie_r1_pre_p9.glb (= v810), tmp/p9/notes_pre_opus9.json.

## Scores (same-session NVIDIA Godot renders, CPU scoring)
| | v810 | p9f9 |
|---|---|---|
| cells | 39/39 | 39/39 |
| IoU front / q34_l / q34_r | .9769/.9708/.9719 | .9766/.9717/.9716 |
| LPIPS front / q34_l / q34_r | .0363/.0500/.0404 | .0380/.0489/.0410 |
| profile l / r | .0875/.0844 | .0876/.0901 |
| q34_high / q34_low / high_front | .0621/.0498/.0586 | .0638/.0498/.0620 |
| blink / smile / sing | .0411/.0507/.0743 | .0406/.0522/.0766 |
| q34 smile / sing | .0874/.1173 | .0865/.1169 |
| identification judge (Opus, both orders) | 45/46 sheets, 22/23 pairs | 42/46, 20/23 (bar <= 65%: fail) |
LPIPS costs in front/profile_r/high_front come from the brow-top smudge lift (painted hair texels where the drawing has fringe tips:
LPIPS liked them; judge 5/5 for the lift; Jade's rule hair is hair, skin is skin).

## Judge results (all Opus, balanced; a win = same pick in both orders)
- ID on v810: 45/46 found. Tells: ear smear, skin grain/freckles, soft brows, eye-white speck at q34_r iris rim, jaw seam, flat neck.
- Ear: w805 6/6 and w807 6/6 vs u802 (= v810 ear); w801 no visible change. p9t2c (round full lobe, see recipe) vs w807 6/6 + 1 tie.
- Grain: finer extra grain (grain9 amp .025 s1 1 s2 2.5) LOST 1/4 vs v810 (reads noisy) -> v810's .015 grain stays.
- Cheek/temple de-seam p9s4 vs p9t2c: 2 wins (q34_r cheek, q34_r face), 2 ties.
- Brow sharpen p9b1 vs p9s4: 6/6. amt=2 rejected by eye/LPIPS (noisy halo).
- Eye fork p9e08 vs v810: 7/7; brow-top lift p9e06 vs p9e08: 5/5.
- Mouth fork p9m05 vs v810: p9m05 wins front/q34 sing mouth (clean teeth), v810 wins both front corners (new subdiv corners: sliver,
  blotch) and q34 lower lip (judge prefers the raised tongue tip) -> only the teeth UV clamp taken.
- Neck zone grain p9n1 vs p9s4: 4/4.  Shirt p9h05 vs v810: 7/7.
- ID on p9f7 (= p9f9 face): 42/46. Tells: drawing freckle speckle (canon: no freckles; Jade 09:30), front skin ~2 chroma more
  orange than the drawing (q34 match), 3/4 ear texture smear, faint jaw/neck seam.

## Recipe (from work/charlie_r1, TMPDIR=$PWD/tmp): tmp/p9/RECIPE.txt "MERGED CHAIN" + two steps:
 v810 -> f1 eye card push (tmp/p9e/cardfwd.py) -> f2-f5 ear (gutter/setuv, pinna Taubin, tmp/p9/tip2.py, cavity/setpinna)
 -> f6 teeth UV clamp (tmp/p9m/mouth9.py tilt=0 d=0,0,0 lo=.03) -> f7 skin texture tex_opus9/f1.png (ghostfix -> cheekseam -> browsharp of
 tex_opus8v/n4.png) -> f8 tmp/p9/setmattex.py JadeSkinPaint_Neck=tex_opus9/neck_g.png (CharlieNeckLow x8 cubic + grain9 amp .015 s1 1.5
 s2 5 seed 11) -> f9 tmp/p9h/bl_delta.py tmp/p9h/d_sh5_0.npy (shirt; recompute via tmp/p9h/RECIPE.txt if the Body moves).
 Fork recipes: tmp/p9e/RECIPE.txt, tmp/p9m/RECIPE.txt (+replay.sh), tmp/p9h/RECIPE.txt.
 Tools: tmp/p9/ioudbg.py TAG [VIEW] (q34 IoU masks from geometry, CPU, no render), tmp/p9/cells.py, tmp/p9/cmp.py,
 tmp/p9/cheekseam.py / browsharp.py (render box -> texel mask via the review-shot perspective camera; CPU raster).
 NB hair/score.project is ORTHOGRAPHIC; the review shots are perspective in places: use r15lib.project + shot_to_cam for pixel->texel picks.

## Too hard / for Astra (tried, not cracked)
1. ID judge bar (<= 65% found): 42/46 on p9f9. The dominant remaining tell is the drawing's fine freckle/pore speckle; canon (Jade 09:30)
   says no freckles, and finer non-freckle grain LOST (grain9 amp .025 s1 1 s2 2.5 on face: v810 4/1, "noisy"; neck main-texture grain
   p9g4: invisible, 3 splits). Unless Jade allows faint freckles, this bar may be unreachable by texture; needs Jade's call.
2. Ear structure. Texture-side fixes are exhausted: gutters, Taubin, cavity tint, round lobe (adopted); smoother atlas (gutter sig 3 mm +
   cavity .25: no visible change); full reprojection of the pinna atlas from the front/q34 drawings (tmp/p9p/reproj.py, p9p01): LPIPS
   q34 -.003 but judge 0/6 (drawn antihelix/rim land on the wrong model forms -> pale wedge in the concha, seam through the bowl, lobe
   rim line). Normal-only Taubin around the vertical fold (tmp/p9/regdelta.py mats=5 + bl_delta, p9k1) LOST 1/5 (narrower ear,
   harder lower edge). The ear GEOMETRY doesn't match the drawn ear (flat paddle, vertical fold, profile ear ~30 mm forward of the profile
   drawings). Real fix = remodel the pinna (helix rim, antihelix Y, concha bowl, fleshy lobe) to the 3/4 drawings, then reproject.
3. Double iris / grey ghost rim in q34_high, q34_low, q34_smile (secondary views): paint_lash cross-fades per-view cards by a linear tent
   on HORIZONTAL angle only (tent_deg 26); at yaw 18-22 the front and q34 cards both sit at ~.3/.7 so the eyeball iris (gazing elsewhere)
   shows through. Fix needs a viewer/shader change (normalised weights or a plateau, e.g. 1-smoothstep(8,18,ang)): shared paint_lash /
   viewer.gd, not edited. The three.js page viewer has no tent at all (Godot-only issue).
4. Hair beside the neck / sideburn: the hair fork (tmp/p9h) showed the hair already ends at the drawn height (silhouette test, 9 cams);
   the difference is curl STYLE (dense small curls vs a few big crescent clumps with background between) and a bare-skin sideburn patch in
   front of the q34_l ear where the drawing has hair. Inner curl layer / under-hair shell filled only 100-450 px; nape push-back lost
   LPIPS. Needs new lower side hair geometry (smaller clumps) + a sideburn card. Biggest visible piece (tmp/p9/sideburn.jpg): in both
   3/4 views bare scalp skin shows above and in front of the ear (the drawing has curls down over the ear top and in front of it), so
   the ear reads as pasted into a skin pocket. Hair cards there, never painted hair (Jade's rule).
5. Sing mouth corners: the mouth fork's corner subdivision (tmp/p9m/subdiv9.py, closed shots unchanged) + q34 openwarp + tongue tip tilt
   LOST the front corners (sliver/blotch at the new corners) and the q34 lower lip (judge wants the raised tongue tip). Only the teeth UV
   clamp was taken. Left: pale slivers at the opened corners, lit inner-mouth wall where the drawing has lip on the q34 far side, brown
   shards on the q34 lower-lip inner edge. The half q34 openwarp alone (mouth9 delta=owq5, p9w1) barely changes the q34 sing mouth;
   the torn upper corner / lip edges need real lip geometry in x_sing.
6. Under-chin midline line (q34_r jaw, "seam under jaw"): it sits on the submental midline (Godot x ~ -.015, y 1.377, z .03-.10).
   Normal-only Taubin + recomputed normals (p9c1) made it WORSE (the custom normals are a multi-view fit; vertex normals facet the chin).
   Smoothing the CUSTOM normals in place (tmp/p9/normsmooth.py, p9c2, verts unmoved) didn't remove it either and darkened the chin
   underside; a texture-space low-pass along it (cheekseam s1=1 s2=10, p9c3) left it unchanged -> it is a geometric grazing fold at the
   submental edge (probably from the 50% contour fit), so it needs a local reshaping of the submental surface, not texture/normals. Faceted chin silhouette
   in q34_l needs chin silhouette subdivision (topology; run after all index-dependent steps).
7. Neck zone boundary: CharlieNeckLow zone top edge is polygon-jagged (visible notches at both sides in front and pale flat patches on
   the q34_r side); calibrated gains (o8n) match tone but not the jagged outline. Needs the zone boundary re-cut along a smooth curve or a
   texture-space blend into the main skin.

## Next steps
1. Jade: decide whether faint freckles are allowed on Charlie (the ID judge keeps finding the drawing by its freckles).
2. Ear remodel (item 2 above) is the biggest remaining identification tell that canon allows.
3. Eye-card tent plateau in the viewer (item 3) if Jade is OK with a viewer change (Godot only).
4. Shirt leftovers (tmp/p9h): front-deltoid shading dent in A-pose (judge noticed it even while preferring p9h05), sleeve-hem zigzag,
   back-collar tag rectangle + pale band, collar-zone corner ticks.

# Opus cover 8 (Charlie r1, 2026-12-05 13:24 -> 18:00)

Eighth Opus 5.5 cover for Astra (usage limit 13:20, resumes 18:15). Lead (tmp/o8, tags o8*) scored Astra's ast801-805 and did
outline + shoulders; region forks: mouth (m8xx tmp/o8m), philtrum/brows (p8xx tmp/o8p), ear (e8xx tmp/o8e), round 2: neck base
(n8xx tmp/o8n), brow tops (q8xx tmp/o8q). No Astra script edited (finish/refine.py was run as Astra left it, output copied to tmp/o8/curve.npy).

FINAL DELIVERED: **v810** (build/charlie_r1.glb + docs/pages/jade_char_local/media/3d/charlie_r1.glb, clips HatOff/Blink/BlinkBare;
look build/v810_look.json; page charlie-char-r1-2026-12-05q, publish.py v810 --base o8b). Lineage: o8Y (05m) -> q813 brow tops (05n)
-> s805 shirt (05o) -> u802 identification tells (05p) -> v810 neck de-blotch + blink cards (05q). Pre-cover copies: tmp/o8/charlie_r1_pre_o8.glb, tmp/o8/notes_pre_opus8.json.

## Scores (same-minute NVIDIA Godot renders, CPU scoring; o8b = o797 re-rendered 13:28)
| | o8b (o797) | o8Y |
|---|---|---|
| cells | 38/39 (q34_l IoU .9686) | **39/39** (q34_l IoU .971) |  u802: 39/39
| front / q34_l / q34_r LPIPS | .0333/.0440/.0378 | .0338/.0478/.0392 |
| profile l / r | .0915/.0799 | .0904/.0846 |
| q34_high / q34_low / high_front | .0623/.0472/.0588 | .0603/.0484/.0584 |
| blink / smile / sing | .0408/.0499/.0795 | .0406/.0490/.0730 |
| q34 smile / q34 sing | .0869/.1213 | .0864/.1172 |
u802: front .0350, q34 .0485/.0401, profiles .0904/.0837, q34_high/low .0608/.0487, high_front .0583, blink .0404, smile .0500,
sing .0738/.1175, q34 smile/sing .0859/.1175 (the tells clean-up costs ~.001: clean skin replaces texture LPIPS liked; contour cells
q34_high/low .887/1.001 still pass).
The q34_l +.0038 is mostly the ear texture clean-up (LPIPS rewards the baked ear highlight that reads as a line); judge 6/6 for it.

## JUDGES: use OPUS, position-balanced
Sonnet judges today answered by position (all-B on 12/12, 10/10, 10/10) and even on single-render absolute sheets gave identical scores.
Opus judges on the same balanced packs (tmp/o8/abbal.py: every crop in BOTH A/B orders; tmp/o8/abscore.py counts a win only when
both orders agree) answered A on ~50% and were consistent: ear e817 vs o81 6/6; brows/lids/philtrum p822 vs o8b 6/7 (front philtrum
tone to o8b, conf 55); jaw o88 vs o8b 4/6 (o8b: front, q34_high); shoulders o8B vs o88 5/5, o8U vs o88 5/5; mouth m838 vs o8b 3/3 +
3 identical-closed-mouth ties; neck base n802 vs o8W 4/4. Always pixel-diff before judging (o8J looked different by eye in resized crops
but changed <1k px).

## Chain (from work/charlie_r1)
1. tmp/o8/chain.sh o8U o8U "lf=0.008 ls=0.030 lt=0 th0=15 th1=75 ynb=1.29 ytop=1.38 amp=1.0 xf0=0.09 xf1=0.19" "h0=1.313 dh=0.042"
   = o615 -> neck normals -> neck750 tex -> **trapezius lift (tmp/o8/lift2.py)** -> crew (raised neckline h0/dh) -> lip r2 -> cover-7 mouth
   -> slivers -> **50% of Astra's contour fit (finish/build.sh .. ../tmp/o8/c50.npy)**. Without the lift args it reproduces o88 bit-exact.
2. p-fork steps (tmp/o8p/RECIPE.txt): applynorm sf3.npz -> nosefill nf1.npz -> settex tex_opus8p/c4.png (o8p step.sh)
3. ear: tmp/o8e/step.sh SRC TAG tmp/o8e/setpinna.py tex_opus8e/pinna_bB.png
4. mouth: TEETH=0,-2.5,-4 tmp/o8m/build_m8.sh SRC TAG tmp/o8m/t5w.npy   (x_sing corrective + sing-only polys -> bag + tongue/teeth)
5. neck zone: tmp/o8n/step.sh SRC TAG tmp/o8n/zonegain.py tmp/o8n/g2.npz  (g2 calibrated on this geometry: redo calib.py if lift/collar change)
6. brow tops (q-fork, tmp/o8q/RECIPE.txt): tmp/o8q/step.sh SRC TAG tmp/o7n/settex_o7.py tex_opus8q/k5.png   -> q813
7. shirt (s-fork, tmp/o8s8/RECIPE.txt): look Charlie_Charcoal_Proxy matte (wrap .5 spec 0 env_spec .05 rough 1 fuzz .05); zonegain
   gAb.npz then gBb.npz (shirt-side crew rows re-toned; calibrated on q813 geometry); tmp/o8s8/shirtsmooth.py (Taubin, shirt-only) -> s805
8. tells (t-fork, tmp/o8t/RECIPE.txt): tmp/o8t/step.sh SRC X tmp/o8t/lipcorner.py tmp/o8t/cornerpolys.txt; then settex tex_opus8t/c10r.png
   (c10r derives from q813's skin texture k5: if the skin texture changes, rerun its 4 texture steps) -> u802
9. neck/eye (v-fork, tmp/o8v/RECIPE.txt): tmp/o8v/step.sh SRC X tmp/o8v/blinkback.py 0.006 (closed-eye blink cards 6 mm back where at
   basis; they poked through the q34_r iris); texpos.py + neckclean.py on the skin texture -> tex_opus8v/n4.png; settex -> v810
   (n4 derives from c10r: rerun texpos/neckclean if the skin texture changes).
Look json = build/v810_look.json (= o797 look + shirt matte).
v810 scores: front .0363, q34 .0500/.0404, profiles .0875/.0844, q34_high/low .0621/.0498, high_front .0586, blink .0411, smile .0507,
sing .0743/.1173, q34 smile .0874; 39/39. Neck judge (Opus balanced) v810 vs u802 4/4, eye crops tie.

## What each piece is
- Outline (prize): Astra's bounded 4 mm submental/neck-side/lobule fit (ast801) passes q34_l IoU but its full strength adds a harder
  under-chin crease and costs ~.002 LPIPS in front/3-4; 50% (o88) keeps IoU .972/.971 at ~flat LPIPS; Opus jaw judge 4/6 for o88.
  ast802 ear_wall, ast803 sing/bag: no visible change (the ear line was texture, see below); ast804 round chin mixed; ast805 dense curve worse.
- Shoulders: both concepts (head turnaround + body_turn) put the shirt beside the neck just under the jaw angle; the model's was ~40 mm
  low (long-neck look). lift2.py lifts in POSED space (A-pose of the review shots) converted to rest space per vertex; trapezius only
  (|x| fade .09->.19) because arm-weighted shoulder tips got horn corners in T-pose (o8B). Checked T-pose and arms-30deg renders.
  crew rw=1 (arm->Spine2 reweight, already in crew_o7c) squares the shoulders (o8E), wider rw spikes (o8F).
- Brows/lids (p-fork): the dark glabella/lid band was shading: multi-view SH-ratio normal fit; nose decal holes (53 back-facing polys)
  filled; painted hair texels above the brows refilled with skin.
- Ear (e-fork): the 3/4 diagonal line is a pale highlight band baked in the pinna atlas (profile/pinna.png), not self-occlusion; texture
  median + band refill (flat texture e810 removes it; normals/UV/geometry tests don't).
- Mouth (m-fork): corner shreds = lip-corner decal polys stretched 5-10x in sing; fixed in x_sing only (commissures to drawn tips,
  push out of the traced opening, collapse corner web) + 59-60 sing-only polys to bag; closed/smile renders bit-identical.
- Neck base (n-fork): the pale band = crew Neck zone albedo (CharlieNeckLow) under the shader; per-angle gains from decode renders.
- Brow tops (q-fork): painted-hair smudges above the brows lightened as whole patches (brighten-only, profile-brow protect mask),
  q34_l tail smear removed. Opus 6/6 vs o8Y.
- Shirt (s-fork): plastic look = default sheen on a dark faceted proxy; matte look + shirt-only smoothing. Opus 4/4 vs q813. Normal
  smoothing (s803/s804) rejected: dark cracks at the sleeve-seam fold.
- Tells (t-fork): FIRST OPUS identification judge (metric/judge_pairs.py seed 97, via profile/cpu_score.py) on q813 found the render 18/23
  (unbiased: A 11/23). Tells: orange streak patch baked in the skin texture between the brows (sat on a projection tone step), off-colour
  pale/pink wing + dark tick in skin at the outer eye corners, dark JadeSkinPaint_Bag faces showing as dots at neutral lip corners.
  All fixed (t815); balanced tells judge 9 win / 1 loss (front left eye corner) / 2 ties. A second identification run on t815 found it
  21/23 (same picks string; ~64 conf, so ~noise): remaining tells = neck/jaw seam + blotchy neck, smeared ear texture, a dark scratch in
  the eye white (pairs 10/16), the render softer than the drawing's freckle grain.
- Mouth round 2 (m858/m859, tmp/o8m Round 2): NOT adopted. LPIPS liked it (sing .0698/.1162) but the Opus balanced judge preferred q813
  on front sing mouth and corners (raised domed tongue reads like the drawing), m858 only on q34 sing (no extra lobe under tongue).

- Ear round 3 (w-fork, tmp/o8w): w801 (ear tile gutters: mip bleed made front 'chunks'), w805 (+ear smoothing + lobe tip), w807 (+cavity
  tint) kept, NOT delivered: Opus judge position-biased (A 1/10) -> 1 win + 4 splits; w807 costs q34_l .0015 and halves the IoU margin
  (.97044). Re-judge with a fresh Opus before adopting; w801 is geometry-neutral. NB gutter step replaces ear UVs (old pinna texture no
  longer fits).
- Neck (v-fork): seam/streaks/blotches were painted in the skin texture (flat-green render shows no line); neckclean keeps sigma-30
  shading + <6-texel grain in a 3D-defined neck region. Grey sliver at the q34_r upper iris rim remains (eyeball rim through the angled
  card; needs a depth bias in paint_lash.gdshader, not ours).

## Next steps
1. Identification tells left (neck streaks fixed in v810; rerun the Opus identification judge on v810: metric/out/v810/judge pairs exist): the ear's
   smeared/stretched texture in 3/4 (and faceted ear in front); dark scratch in the eye white; tone seams on the q34_r cheek/temple
   (tmp/o8t/deseam.py could extend); blurry dark blobs between hair tips and inner brows. Freckle grain softness needs Jade (grain stays).
2. Sing: keep q813's raised tongue for front; a q34-only fix for the extra lobe/shard under the tongue; grey incisor dots (shading in
   tip gaps, not texture); front corner skin wedge needs corner subdivision (m859 shows it, changes closed shots by <=8/255 at 29 px).
3. Shirt: real remodel of the proxy (lumpy shoulder silhouette remains); pale tick marks at the lower corners of the collar zone; shirt
   ~3 L* darker than drawing (tint 1.05 then recalibrate zone gains).
4. Hair beside the neck not addressed this cover. Faint neck band step remains.
5. Judges: Opus only, balanced packs (abbal/abscore). Sonnet answered by position all day.

# Opus cover 7 (Charlie r1, 2026-12-05 10:15 -> 14:00)

Seventh Opus 5.5 cover for Astra (resumes 14:15). Per coordinator/Jade: parallel region forks (collar o72x tmp/o7c, neck o73x/o74x tmp/o7n,
ear o74x/o75x tmp/o7e, lip line o76x tmp/o7l), lead = sing mouth (o70x/o71x tmp/o7). Forks cannot spawn judges: the lead ran all blind
Sonnet judges. No Astra script edited; all new scripts under tmp/o7*/, textures tex_opus7n/. DISK WAS FULL at 11:02 (0 bytes free; ~5 GB
after deleting my rejected builds): clean build/*_raw.glb and rejected tags.

FINAL DELIVERED (11:49): **o797** (both glbs, page charlie-char-r1-2026-12-05j). Full chain from o615:
  neck normals + texture (o7n) -> crew collar (o7c) -> lip r2 (tmp/o7l/RECIPE2.txt: neckbil z0=1.418 z1=1.452 sig=.006 nsig=.6 it=4,
  then decal_bl dC.npz/dC.png made with decal_prep cull=1) -> mouth (tmp/o7/build_o7.sh, sw1.npy, dark7.npz, o716 args) ->
  slivers (tmp/o7s/RECIPE.txt: settex neck7s_b.png, sliver_o7s.py bdelta=es1.npy er=.03 esig=.008 ensig=1.0). Look = build/o797_look.json.
  Lip r2 root cause: decal_prep rasterised without back-face culling, so back-facing inner-lip tris punched holes along the parting and
  the old ragged texture showed as specks. Lip judge 2 (o783 vs o770, tmp/o7l/judge_lip2): 5/5 decisive, mixed sides, 2 ties (sing, smile).
  o797 vs o7b LPIPS: front .0333 (.0379), q34 .0440/.0378 (.0438/.0381), profiles .0915/.0799 (.0958/.1058), q34_high/low .0623/.0472
  (.0675/.0522), high_front .0588 (.0831), blink .0408 (.0435), smile .0499 (.0541), sing .0795 (.0814), q34 smile/sing .0869/.1213
  (.0904/.1280); cells 38/39 (q34_l IoU .9686 only, unchanged since o615).
Before that (11:40): **o793** = o770 + the sliver fork's edge fixes (tmp/o7s/RECIPE.txt, Blender steps AFTER the mouth step, Body
indices kept): (1) the white sliver between neck and hair in 3/4 is the Godot paint_eye shader culling the back faces of the nape curls,
so hair faces below Godot y 1.47 are duplicated with flipped facing; (2) the orange seam under each ear lobe is a skin fold, fixed by
smoothing 43 vertices (es1.npy, max 5.6 mm, added to mesh and all shape keys) plus a normals recalculation; (3) the painted jaw/neck
seam lines are filtered by tmp/o7s/texfix.py into tex_opus7s/neck7s_b.png. Blind edge judge (o793 vs o770, tmp/o7s/judge_slivers) 6/6
decisive with mixed sides, plus 2 ties. o793 LPIPS: front .0339, q34 .0446/.0378, profiles .0913/.0801, q34_high/low .0621/.0475,
high_front .0587, blink .0414, smile .0504, sing .0793, q34 smile/sing .0872/.1211; 38/39. Page charlie-char-r1-2026-12-05i.
Still open from that fork: a vertical line across the ear in both 3/4 views (ear geometry), the shirt starting too low in front
(wide skin band), and the hair ending too high beside the neck.
Before that (11:24): **o770** = o750 chain + the lip fork's two steps (o766) before the mouth step. build/charlie_r1.glb,
docs/pages/jade_char_local/media/3d/charlie_r1.glb, page charlie-char-r1-2026-12-05h (publish.py o770 --base o7b). o770 vs o7b LPIPS:
front .0330, q34 .0440/.0373, profiles .0929/.0837, q34_high/low .0636/.0493, high_front .0598, blink .0422, smile .0506, sing .0786,
q34 smile/sing .0889/.1213; 38/39. Lip judge (o766 vs o7b) 6/6 conf ~82. Full-face judge seed 97 on o770: 11/23 twice (two fresh Sonnet
judges both answered B for all 23 and took the drawing's freckle speckle for render grain; page says 'fail' only because the bar needs >= 24
trials). Their concrete tells: jagged lip line in 3/4 (pairs 12-14), dark brow/eyelid gradients, white sliver at the neck edge, orange seam
under the ear.
Lip step (fork, tmp/o7l/RECIPE.txt), inserted after the crew step:
  NOEVAL=1 tmp/o7l/step.sh SRC SRCp tmp/o7n/neckbil_o7.py z0=1.418 z1=1.452 sig=0.004 nsig=0.35 it=2 fade=0.004
  NOEVAL=1 tmp/o7l/step.sh SRCp TAG tmp/o7l/decal_bl.py tmp/o7l/d6.npz tmp/o7l/d6.png   (585 polys -> JadeSkinPaint_Decal, front planar
  UVs, texture = old flat albedo x high-passed (5 px) drawing/render ratio, 10 px fade; rejected: o760 no sill, o761 multi-view splat,
  o762 no normals, o763 facing feather, o765 no high-pass)
Final look json = build/o770_look.json (o750 look + MH_Tongue spec .03, MH_Teeth shadow .7 spec .1: less glossy tongue).
Interim before that (10:59): **o750** = o615 -> neck normals+texture -> crew collar -> sing mouth. build/charlie_r1.glb,
docs/pages/jade_char_local/media/3d/charlie_r1.glb (HatOff/Blink/BlinkBare), page charlie-char-r1-2026-12-05g (publish.py o750 --base o7b;
notes.json changed line added; pre-cover copies tmp/o7/charlie_r1_pre_o7.glb, tmp/o7/notes_pre_opus7.json).

## Scores (same-minute NVIDIA Godot renders, CPU scoring; o7b = o615 re-rendered 10:25)
| | o7b (o615) | o750 |
|---|---|---|
| front / q34_l / q34_r LPIPS | .0379/.0438/.0381 | .0338/.0426/.0356 |
| profile l / r | .0958/.1058 | .0935/.0845 |
| q34_high / q34_low / high_front | .0675/.0522/.0831 | .0623/.0496/.0598 |
| blink / smile / sing | .0435/.0541/.0814 | .0429/.0498/.0807 |
| q34 smile / q34 sing | .0904/.1280 | .0885/.1210 |
| primary cells | 38/39 | 38/39 (q34_l IoU .9686 still the one) |
| full-face blind judge (Sonnet, seed 97 = same pairs as o615/o510) | 17/23 conf 61 | 19/23 conf 63 (noise level) |
Region judges (blind Sonnet, A/B randomised; NOTE these judges show a strong A/B position bias: check the key, count only consistent wins):
mouth o716 vs o7b 4/4 open-mouth crops (conf ~88), closed mouths TIE (identical); collar o726 vs o7b 8/8 (conf ~88); neck o742 vs o7b
5/8 then 6/8 on a rerun (both runs picked B on 7-8 of 8 = position bias; LPIPS better in every view); ear o752 vs o7b 2/6 + 2 ties (picked A on all 6 -> REJECTED).

## Sing mouth (lead; tmp/o7/)
Diagnosis: the opening was right-sized at the outer lip contour, but the fitted x_sing kept the lower lip 12 mm too high and too thick
(it covered the drawn tongue, colours alike), teeth sat 25-30 mm behind the lips (tiny 'V'), the tongue was in front, the bag was the flat
skin swatch lit with closed-mouth normals (glassy). Lip topology: the wrap left LOWER-lip MakeHuman verts in front of the UPPER lip at the
centre (u_mouth-open moves them down: lips interleave) and ~185 'bridge' tris span upper/lower lips at the parting = the stripes.
Fixes (one Blender step, tmp/o7/mouth_o7.py, run LAST on a finished build blend):
1. tmp/o7/singwarp.py: x_sing delta (Godot coords) from a hand trace of the drawn sing inner contour (head_front_sing): lower group (u_mouth-open
   dy < -2 mm, minus 45 'misgrouped' lower verts sitting in the upper lip, which get the upper lip's delta) moved down with a smoothstep band
   to the drawn outer lower-lip edge; upper band lifted. One iteration (sw1.npy); a 2nd iteration is unstable.
2. Mouth interior: bag swatch tris + inner tris visible inside the drawn opening, minus anything visible in any closed/neutral shot ->
   material JadeSkinPaint_Bag (64x8 ramp by depth, red-brown -> dark; sRGB values, NOT linearised) + ONE custom normal (forward) per corner.
3. Parting bridges (41 polys: span upper/lower, y-extent < 1.5 mm, edge < 12 mm, z > .09) are DUPLICATED off as a ribbon (bmesh duplicate +
   delete originals; bmesh split left vertex-only connections) and in x_sing every ribbon vert = x_sing position of its nearest upper-lip vert
   (zero-area ribbon when open). Closed/neutral renders identical to o615 on every digit. (Deleting them instead = black ticks in the lip line.)
4. Teeth/Tongue mesh data -> Blender Studio 'Jaw - Stylized' (CC0; same asset as Jade r22), incisor 8.5 mm (scale .726), arch narrowed
   behind the incisors (archw .55, archy .8) to fit Charlie's narrow bag, placed per key from lip anchors iU=538 / iL=574 (open weight
   x_sing 1, u_mouth-open .6); textures = small ramps on MH_Teeth / MH_Tongue (a TEX_IMAGE node is added: the MH materials had none).
   tmp/o7/vischeck.py TAG = teeth/tongue pixels visible in closed shots (must be 0; lower teeth needed lback .015).
Recipe (o716 = mouth on o615; o750 = same on the neck+collar chain):
  .venv/bin/python tmp/o7/singwarp.py o615 tmp/o7/sw1.npy
  DEL=1 DELE=0.012 DELY=0.0015 .venv/bin/python tmp/o7/darkset.py o615 tmp/o7/sw1.npy tmp/o7/dark7.npz
  NOEVAL=1 tmp/o7/build_o7.sh SRC TAG tmp/o7/sw1.npy tmp/o7/dark7.npz lback=0.015 low=0.004 ty0=0.017 tw=0.75 show=0.003 bagr0=110 bagg0=38
     bagb0=28 bagr1=45 bagg1=12 bagb1=6 tz1=-0.004 ts=0.7 ty1=0.007
  (vertex indices of o615; appends 78 ribbon verts at the END of Body, so run per-vertex deltas BEFORE this step)
Merge chain for o750 (from work/charlie_r1):
  NOEVAL=1 tmp/o7n/step.sh o615 o750n tmp/o7n/neckbil_o7.py sig=0.014 nsig=0.5 it=3
  .venv/bin/python tmp/o7n/applycorr_o7.py profile/jaw_skin.png tex_opus7n/neck750.png tex_opus7n/neck3.png.npy tex_opus7n/neck4.png.npy
  NOEVAL=1 tmp/o7n/step.sh o750n o750t tmp/o7n/settex_o7.py tex_opus7n/neck750.png
  NOEVAL=1 tmp/o7c/build_crew.sh o750t o750c mode=tex band=0 ch=0.235 dip=0.007
  NOEVAL=1 tmp/o7/build_o7.sh o750c o750 tmp/o7/sw1.npy tmp/o7/dark7.npz <mouth args above>; tmp/o6/nv.sh o750 o750
Rejected (mouth): o701 (all bag-swatch tris dark: some sit outside the mouth under the jaw -> black shards), o702-o704 (library arch 56 mm
pokes through cheeks/lower lip), o706/o707 (forcing parting slivers dark: black zigzag lip line), o708-o711 (deleting the bridges: holes/black
ticks in the neutral lip line), o712-o714 (ribbon via bmesh split / follow-upper delta: flaps and stripes), o717 (8 more visible tris into
the ribbon: slab), o718 (uniform lip-line colour on the ribbon: neutral .0381, no better by eye).
Remaining sing tells (judge): ragged pale shreds at the mouth corners (inner-lip skin seen in closed shots, so not darkened), thick
orange lower-lip inner band, cavity a bit hard-edged, tongue glossy; thin vertical sliver in q34 sing.

## Collar (fork, tmp/o7c/): README canon = charcoal crew-neck T-shirt. The 'collar' was Body neck faces with the charcoal material per
triangle (hence jagged). crew_o7c.py: neckline curve h(theta) around the neck (low front, 7 mm U dip, higher back); straddling polys get
material JadeSkinPaint_Neck (skin above the curve from the neck albedo, charcoal rib below); no vertex moves. Open: drawn shoulder/trapezius
line ~35 mm higher than the render; faint band lower edge; profile back of neck.
## Neck (fork, tmp/o7n/): banding = long thin jaw-to-collar triangles; geometry smoothing dents the chin/outline (rejected o735-o738),
subdivision wrinkles (o731). Fix = distance-based normal smoothing (neckbil_o7.py, Blender z 1.285-1.395, jaw crease kept) + neck texture
ratio repaint from front/3-4/profiles (neckpaint_o7.py; applycorr_o7.py reapplies the two passes to any base texture). No vertex moved.
## Ear (fork, tmp/o7e/, REJECTED): o752 = library ear detail (CC0 Blender Studio realistic head ear) + rounded lobe + outline refit
(tmp/o7e/ear_total.npy, RECIPE.txt): scores flat, judge 2/6 vs o7b. The 3/4 'fin' line is not shadow, texture, or a sharp edge (<40 deg).
Open after merge: the 'pale neck band' I suspected measures fine (tmp/o7/bandratio.py: drawing/render ratio over the
JadeSkinPaint_Neck skin pixels is .99-1.02 per channel in 5 views), so it is not a colour fault; lumpy shoulders remain.

## Next steps (for Astra / Jade), most valuable first
1. Sing mouth: pale skin shreds at the corners and a thick orange inner lower-lip band in front_sing/q34_sing (the lip-parting
   polys stretch). Needs real corner retopo, or a sing-only corner patch; a 2nd singwarp iteration was unstable.
2. A vertical line across the ear in both 3/4 views (ear geometry; the ear fork could not explain it; it is not shadow, texture or
   a sharp edge).
3. q34_l IoU .9686, the only failing cell since o615.
4. Faint philtrum streaks in 3/4 (philtrum slivers; proper fix = under-nose retopo; decal + normals only soften them).
5. Front: the shirt starts below the drawn collar (wide skin band); hair ends higher beside the neck than drawn.
6. Full-face Sonnet judges (seed 97) said B for all 23 twice on o770 (11/23): they treat the drawing's freckle speckle as render
   grain. Use describe-first region packs with mixed sides; read every pick against the key. publish.py needs >= 24 trials to 'pass'.
Housekeeping: disk ~3 GB free (hit 100% once at 11:02); tag clashes happened between forks (o750 ear/lead, o790-o791 lip/sliver),
so give each fork a disjoint tag range. Intermediate blends kept: build/o770c.blend, o770d.blend (pre-mouth), o783.blend, o793.blend.

# Opus cover 6 (Charlie r1, 2026-12-05 09:37 -> 10:15)

Sixth Opus 5.5 cover for Astra (usage limit at 09:37, resumes 14:15). FINAL BEST = **o615**, DELIVERED: build/charlie_r1.glb,
docs/pages/jade_char_local/media/3d/charlie_r1.glb (clips HatOff/Blink/BlinkBare), page charlie-char-r1-2026-12-05f
(page/publish.py o615; notes.json updated, pre-cover copy tmp/o6/notes_pre_opus6.json). Previous glb (o510) kept: tmp/o6/charlie_r1_pre_o6.glb.
No Astra script edited: everything new is under tmp/o6/ (scripts) and tex_opus6/; builds are tags o6NN; Astra's profile/*.npy/png inputs reused read-only.

## Scores (same-minute NVIDIA Godot renders, CPU scoring via profile/cpu_score.py; all with hair)
Baseline o6b = o510 glb + Astra's actual-mesh base (= a60sw; the old o510 sidecar predates the hair/last sculpt, which is why
o510's archived profile LPIPS read .25/.28).
| | o6b (o510) | o615 (delivered) |
|---|---|---|
| front / q34_l / q34_r LPIPS | .0370/.0472/.0395 | .0379/.0438/.0381 |
| profile l / r LPIPS | .0928/.1033 | .0958/.1058 |
| profile skin IoU | .900/.897 | .917/.911 |
| profile chin/jaw/throat outline distance (Astra's probe metric) | 9.23/8.41 px | 3.76/3.63 px |
| 3/4 skin IoU (bar .97) | .957/.964 | .969/.971 |
| primary cells | 37/39 | **38/39** (only q34_l IoU .9686 fails) |
| blink/smile/sing, q34 smile/sing | .047/.055/.081, .092/.130 | .044/.054/.081, .090/.128 |
| q34_high / q34_low skin IoU (secondary, no bar) | .961/.970 | .951/.962 (trade-off, see below) |
| full-face blind judge (Sonnet, seed 97 = same crops as o510) | 23/23 conf 79 | **17/23, mean conf 61** (bar <= 15/23) |

## What was done, in order (each A/B'd, region judges = fresh Sonnet subagents on blind A/B crops, tmp/o6/abpairs.py)
1. Scored Astra's a64/a67/a68/a69 against o6b (tmp/o6/nv.sh = hardlinked tag + one blocking flock Godot render + CPU scoring).
   a64+ chin/jaw is a clear eye win in both profiles. a68's lip/philtrum fairing (profile/lateral_lip.py) zone reaches y 1.456 =
   nose underside and GREYS THE NOSE TIP (front + 3/4); a69 'planes' normals were solved on a68 so they carry the same grey nose
   into any build. Astra's upper/lower lip-rim ribbons ('seam') double the smile lip line and add a skin 'V' over the teeth in sing.
2. o605 = o510 + jaw_protected.npy + ear_lobule.npy + tone + pinna + tmp/o6/lip_o6.npy (Astra's lip_profile.npy x smoothstep fade
   to 0 between y 1.425-1.432, i.e. lips/philtrum only, nose untouched). No seam, no planes. Nose colour back; lip judge vs o604
   (same without lip fairing): 3 wins, 2 ties, 1 loss (conf 55).
3. o606 = o605 + tmp/o6/earfit_o6.py: ear rim silhouette fit to the front + both 3/4 drawings (48-centre Gaussian RBF on ear verts,
   zero at the ear root, robust two-way contour distance, min-norm along the view axis; <=4 mm). Rim distance 4.6/4.8 -> 3.0/3.4 px.
   Blind jaw judge o606 vs o6b: 7/9 for o606 (losses at conf 55) -> Astra's profile chin/jaw ADOPTED.
4. o614 = o606 + ear-top rounding: tools/unfold_o5.py box=.066,.0965,-.005,.025,1.478,1.497 ang=50 it=5 (max 5 mm). Ear judge
   vs o606: 5 wins + 1 tie (rounder helix top, less elf-like).
5. o615 = o614 + tmp/o6/cheekfit_o6.py (far-cheek face edge per metric-band row fitted to both 3/4 drawings, front face edge held
   with weight 2; side-of-face RBF, no ears/midline; max 14 mm at the jaw angle behind the cheek). 3/4 IoU .957/.967 -> .969/.971.
   Face-shape judge o615 vs o614: 5/7 for o615 (q34 l/r, front, both profiles), o614 preferred in q34_high/low.
   Where the 3/4 gap was: tmp/o6/ioumap.py (red = drawing skin only, blue = model skin only): far-cheek strip + skin under the
   drawn sideburn and nape hair (~1500 px per 3/4 view; the hairless model has skin there). The remaining q34_l cell (.9686) is
   mostly that hair-covered skin, which geometry cannot remove without cutting skin.
Rejected (all evaluated): o601/o602/o603 (planes: grey nose, front +.002), o604 (no lip fairing), o607 pinna drawing/render ratio
repaint through a pinna UV probe (tmp/o6/atlasproj_o6.py; speckled), o608 whole-ear crease smoothing (ear shrinks, IoU .953/.961;
the 3/4 vertical ear 'fin' line is NOT a dihedral crease), o609/o610 chin unfold (blink +.003, no visible gain), o611/o612 neck
pleat unfold, o613 = o510 skin texture on the new jaw (everything worse: Astra's 'tone' texture is required with the new jaw),
o616 (cheek fit, jaw kept, 37/39), o617 (cheek fit incl. q34_high/low: 38/39 but front LPIPS .0405 + pale temple patch),
o618 nose/lip atlas re-projection on the new geometry (noise level), o619 flatten sill/philtrum atlas tiles (tmp/o6/flattiles.py:
tiles hold nostril interiors, disaster), o620 neck normsmooth (front +.001, no visible gain), o621/o622 neck unfold (o621 18 mm
moves, IoU/LPIPS worse; o622 invisible).

## Recipe (CPU Blender + one Godot render per eval; ~1.5 min per build)
  bash tmp/o6/build_o6.sh o510 o605 jaw_protected.npy ear_lobule.npy tone pinna tmp/o6/lip_o6.npy   (tmp/o6/apply_o6.py = Astra's
     profile/apply.py + skips the rim offset when there is no seam + accepts paths relative to work/charlie_r1)
  .venv/bin/python tmp/o6/earfit_o6.py o605 tmp/o6/earfit2.npy views=head_front,head_q34_l,head_q34_r it=8   (o606 used earfit1 = 3/4 only;
     delivered chain:) bash tmp/o6/build_o6.sh o510 o606 jaw_protected.npy ear_lobule.npy tone pinna tmp/o6/lip_o6.npy tmp/o6/earfit1.npy
  tmp/o6/geovar.sh o606 o614 box=.066,.0965,-.005,.025,1.478,1.497 ang=50 it=5
  .venv/bin/python profile/cpu_score.py $PWD/tmp/o6/ioumap.py o614      (writes tmp/o6/dface_/dband_ masks the cheek fit needs)
  .venv/bin/python tmp/o6/cheekfit_o6.py o614 tmp/o6/cheek1.npy ; bash tmp/o6/build_o6.sh o614 o615 tmp/o6/cheek1.npy
  Eval any tag: tmp/o6/nv.sh TAG TAG (o510 neutral shots + build/matched_{expr,extra}_shots.json). Compare: tmp/o6/cmp.py, cells:
  tmp/o6/cells.py, profile outline: tmp/o6/outline.py, crops: tmp/o6/sheet.py, blind A/B: tmp/o6/abpairs.py, full-face judge:
  profile/cpu_score.py judge_pairs.py TAG 97 + tools/judge_sheet.py (result metric/out/o615/judge/result.json).

## Remaining tells and next steps (for Astra / Jade)
1. Full-face judge tells (confident picks): smeared philtrum streak + frayed nostril-sill wisps + ragged lip line (sub-pixel sliver
   quads with their own atlas tiles; texture-only fixes all failed: needs a retopo of the sill/philtrum/parting or one parting card);
   faceted/banded NECK (flat-texture probe tmp/o6/nk3.jpg: the vertical neck bands are geometry facets, not texture; smoothing
   moves the throat outline Astra fitted, so this wants a denser neck re-fit with the profile outline as a constraint).
2. Ears: still a low-poly MakeHuman pinna: pointed lobe tip and a vertical 'fin' line down the front of the ear in 3/4. A real
   ear mesh (library CC0/CC-BY ear, registered at the current position) is the fix. Profile drawings put the ear ~30 mm further back
   than the 3/4 drawings; the current position follows the 3/4 drawings (primary).
3. Throat into collar: the shirt is a tall dark stand-up collar with a jagged top; the drawings show a low crew-neck T-shirt.
   Biggest remaining profile mismatch after the chin/jaw (outline now 3.7/3.6 px).
4. q34_l skin IoU .9686: the rest is hairless-model skin under the drawn sideburn/nape hair. Secondary q34_high/low want a fuller
   far cheek than the primary 3/4 drawings (drawings disagree slightly).
5. Sing mouth interior (all builds): glassy interior, small teeth 'V', pink tongue blob - the largest expression tell (sing .081).
# Opus cover 5 (Charlie r1, 2026-12-05 07:28 -> 09:00)

Fifth Opus 5.5 cover for Astra. FINAL BEST = o510 (supersedes o428), DELIVERED: build/charlie_r1.glb,
docs/pages/jade_char_local/media/3d/charlie_r1.glb, page charlie-char-r1-2026-12-05e (page/publish.py o510).
Metric and bar unchanged. No earlier script edited: new tools are tools/atlasproj_o5.py, skinproj_o5.py, unfold_o5.py, earflare_o5.py;
textures in tex_opus5/; scratch + probe renders in tmp/o5/. Tags o5NN.

| with hair | o428 (cover 4) | o501 | o505 | o510 (final) |
|---|---|---|---|---|
| front / q34_l / q34_r LPIPS | .044/.054/.047 | .042/.051/.044 | .042/.049/.043 | .042/.049/.043 |
| blink / smile / sing | .056/.060/.086 | .056/.057/.083 | .056/.057/.082 | .056/.057/.082 |
| primary cells | 37/39 | | | 37/39 |
| full-face blind judge (Sonnet, seed 97, same pairs as o425) | 23/23 conf 82 | | | 23/23, mean conf 79 (neck lines no longer named) |
Failing cells unchanged: 3/4 skin-outline IoU .957/.964 (iou_x .976/.983) - Jade's metric question.

## Fixes, in order (each A/B'd against the previous build, same session)
1. Nose/lip patch atlases repainted from the drawings (tools/atlasproj_o5.py). New ATLAS UV-coded probe: the two 1024 atlases are
   swapped for probe images (coarse R=u,G=row; fine = coordinates inside each 32 px tile; B=255 nose atlas, 128 lip atlas; main skin
   black), rendered with tmp/o4/flat_look.json; tile = round((coarse-fine)/32), so every pixel gives its exact atlas texel. Each texel
   is then multiplied by drawing/render (linear light, log-averaged over front 1, q34 .7 each, per-tile blur 1.5, clip +-.35) and the
   4 px gutters re-replicated. o501: front/q34 .044/.054/.047 -> .042/.051/.044, smile .060 -> .057, sing .086 -> .083; under-nose
   pale smear mostly gone. A 2nd iteration (o502) scored .042/.050/.043 but sharpened nostril wisps and an orange speck: kept o501.
2. Neck 'scratch lines' (both sides, all primary views + sing) = PLEATS: neck skin faces folded back 170 deg at x +-.035, y -.02,
   z 1.38-1.41 (dihedral scan of the Body mesh; the main-skin UV probe showed the line pixels sample a different surface).
   tools/unfold_o5.py: seed = verts of edges with dihedral > ang in a box (|x|), + 1 ring, Laplacian smooth, the SAME delta added to
   every shape key. o505: lines gone, q34_l .050 -> .049, sing .082. (Pleat verts move up to 30 mm: they had been folded far back.)
3. Chin-underside crease: same tool, box 0,.04,-.11,-.075,1.40,1.425 ang=40 it=12 (o510): crease visibly softer in front + q34, scores equal.
   (Narrow box o506: barely visible change.)
Rejected: o503 ear ratio-paint from the 3/4 drawings (tools/skinproj_o5.py; .001 only, kept in o510's skin texture as harmless),
o504 median-target paint of the neck lines (texture cannot fix a pleat), o507 left-ear flare 12 deg (tools/earflare_o5.py, marginal),
o508 nostril pleat unfold (opened a dark crack), o509 lip-parting pleat unfold (no clear gain; the parting folds are partly anatomical),
o511 nostril wisp erase by median target on the nose atlas (pale speck on the nose tip from the tile-mean fallback; front .043).
o512 median-target erase of the lip-parting dashes on the lip atlas (fb=0): front .043, specks under the lip.
## Recipe (from o428; ~3 min CPU + probe renders)
  B=~/opt/blender-4.5.17-linux-x64/blender; TMPDIR=$PWD/tmp
  .venv/bin/python tmp/o5/mkprobe.py   (tex_opus5/probe_{nose,lip}_{c,f}.png + build/o5black_tex_final.png)
  for k in c f: $B -b build/o428.blend -P tools/swaptex_o4.py -- o5probe_$k skintex=o5black nosetex=tex_opus5/probe_nose_$k.png liptex=tex_opus5/probe_lip_$k.png
               godot/render.sh build/o5probe_$k.glb tmp/o5/shots3.json tmp/o5/probe_$k tmp/o4/flat_look.json
  .venv/bin/python tmp/o5/refcache.py head_front head_q34_l head_q34_r   (defreckled drawings -> tmp/o5/ref_*.png, CPU)
  .venv/bin/python tools/atlasproj_o5.py probe metric/out/o428 tex_opus5/ap1
  $B -b build/o428.blend -P tools/swaptex_o4.py -- o501 nosetex=tex_opus5/ap1_nose.png liptex=tex_opus5/ap1_lip.png
  (main-skin probe: build/o5sp_{c,f}_tex_final.png, 64-texel fine period, renders tmp/o5/sp_{c,f}; o503 = o501 + skinproj ear boxes)
  .venv/bin/python tools/skinproj_o5.py metric/out/o501 build/o428_tex_final.png build/o503_tex_final.png "boxes=head_q34_l:660,365,765,525;head_q34_r:285,360,410,520" sig=3
  $B -b build/o501.blend -P tools/swaptex_o4.py -- o503 skintex=o503
  $B -b build/o503.blend -P tools/unfold_o5.py -- o505                 (neck pleats, default box)
  $B -b build/o505.blend -P tools/unfold_o5.py -- o510 box=0,.04,-.11,-.075,1.40,1.425 ang=40 it=12   (chin)
  Eval: tmp/o4/ev.sh TAG o428 (copy o503_tex_final.png to TAG first: ev.sh only copies sidecars that are missing).

## Process notes
- ATLAS UV probe + 'texel *= drawing/render' is a general projection for any UV-tile atlas; the main-skin variant (skinproj_o5.py)
  needs the 64-period fine probe because 8-bit coarse u is only 16 texels precise on a 4096 map.
- Thin dark/pale LINES that stay after repainting: scan dihedral angles first. Here both neck lines were 170-deg pleats.
- Lip-line residual dashes: the parting is many sub-pixel sliver quads with their own tiles (probe_f render shows it); per-texel
  colour cannot fully fix sampling across slivers. A clean parting needs a retopo of the seam (or one long parting card).
- GPU lock: only short holds; never wrapped region2.py / render.sh / eval.sh in gpu.sh.

## Remaining tells and next steps (for Astra / Jade)
1. 3/4 ears: the 'fin' is the ear's flat front wall (concha front / tragus region) standing out as a plane from helix root to lobe,
   plus no antihelix/scapha relief. Needs an ear remodel (base-mesh ear or sculpt); paint and a flare (earflare_o5.py) did not fix it.
2. Lip parting: ragged line from sliver quads (see above). Nostril sill: faint wisps remain (o508 shows unfolding those pleats cracks).
3. Chin underside: softer but a pale crease remains; next: a larger chin unfold or a drawing-ratio repaint of the chin underside
   with a probe re-rendered on the unfolded geometry.
4. Cover 4's hair items (curl wisps, sideburn dagger in q34_r, far-side temple hair), lash fragment, profile vs front cap, iou_x question.

# Opus cover 4 (Charlie r1, 2026-12-05 05:57 -> 07:27)

Fourth Opus 5.5 cover for Astra. FINAL BEST = o428 (supersedes c96), DELIVERED: build/charlie_r1.glb,
docs/pages/jade_char_local/media/3d/charlie_r1.glb, page charlie-char-r1-2026-12-05d (publish.py o428).
No Astra / Opus-3 script edited: every new tool is tools/*_o4.py; builds are tags o4NN; textures in tex_opus4/; scratch in tmp/o4/.

| with hair (same-minute baseline o400 = c96 re-scored, identical) | c96 | o402 | o416 | o420 | o428 |
|---|---|---|---|---|---|
| front / q34_l / q34_r LPIPS | .048/.068/.061 | .047/.059/.053 | .047/.059/.052 | .044/.054/.049 | .044/.054/.047 (o425 .0437/.0539/.0467) |
| primary cells | 35/39 | 37/39 | 37/39 | 37/39 | 37/39 |
| blink / smile / sing | .066/.063/.088 | | .065/.064/.088 | .064/.060/.086 | .056/.060/.086 |
| full-face blind judge (Sonnet) | 23/23 (seed 83) | | 23/23, seed 91, mean conf 87 | 23/23, seed 91 (same pairs), mean conf 77 | 23/23, seed 97 (fresh pairs, on o425), mean conf 82 |
The two failing primary cells are skin-outline IoU in 3/4 (.957/.964 vs .97). That IoU compares the HAIRLESS model with the drawing's
skin; in the drawing hair covers the face edge in front of the ears. iou_x (drawing hair pixels excluded) is .976/.983. Question for Jade.

## Fixes, in order (each A/B'd against the previous build, same minute)
1. Sideburn (tools/sideburn_o4.py d=8 dx=1.5): tools/lpmap_o4.py (Max's lpmap, Charlie paths) showed the hot spot of BOTH 3/4 views was
   the sideburn's front edge sitting ~5 mm inside the drawn face edge. Curls verts in front of the ear moved 8 mm back, 1.5 mm out:
   q34_l .068 -> .059, q34_r .061 -> .053. (d=11: marginal, kept 8.)
2. Near-eye flat blotch at the outer corner in q34_r = the EYEBALL's skin band (204,132,91) poking through the skin. Found with a
   UV-CODED PROBE: skin texture replaced by R=u, G=v, rendered with a flat look (tmp/o4/flat_look.json: sh = [1,1,1] + zeros), every
   pixel then tells which texel (or that it is not Body). tools/eyeshrink_o4.py: sphere fit per eye (r 21.5 mm, centre +-.0326,-.0689,
   1.4845); vertices beyond 55 deg from the forward axis (sclera ends ~50, band starts ~60) pulled 3 mm in: blotch gone, front iris
   unchanged. Pushing the whole eyeball 1 mm back did nothing (o406). The far-corner patch (Opus 3) is no longer eyeball (probe).
3. Hair over the ear (tools/earclear_o4.py yb=.012 yf=.01): curls beside the ear tucked to |x| <= .076 in the ear's y/z window, so the
   ear shows in profile (was a hair slab) and the 3/4 ear tops are clear; hair BEHIND the ear (front-view silhouette) untouched
   (the wider window yb=.03 cost front head IoU .925 -> .920).
4. Inner-canthus pale ticks / dark notch = stretched sliver texels at UV (.467,.68) and (.533,.68) (UV probe):
   tools/canthfix_o4.py (41 px median background in two texel boxes). Gone in all three views.
5. Pore grain (tools/grain_o4.py amp=.015 s1=1.5 s2=5): band-passed luminance noise, same factor on B,G,R, clipped at 2 std: reads as
   fine skin texture, no freckles (Charlie canon follows Jade's: metric/run15.py de-freckles the drawings). Sweep: amp .010 .045/.056/.051,
   .015 .044/.054/.049, .022 .044/.055/.050, .035 .046/.063/.058. All expressions improve too. Texture PNG grows (glb 31 -> 42 MB).
6. Dark vertical line beyond the far eye's outer corner (both 3/4) = a sliver of the drawing's HAIR cut into two 3/4 far-eye cards of
   the eye-card atlas (build/c49_lash.png, 6672x428; nolash probe, then the atlas composited over grey). tools/lashstub_o4.py clears
   alpha of the dark texels in two hand-picked boxes (o424; scores identical, line gone).
7. Far-side temple hair (tools/sideburn_o4.py d=0 dx=5 z0=1.465 z1=1.535 ya=-.03 yb=.01, o425): temple curls 5 mm wider, so hair shows
   beside the far eye in q34_r as in the drawing: q34_r .049 -> .047, front =, blink .064 -> .056. dx=9 from z 1.45 (o426): front .050.
8. Dark shard under each outer eye corner (judge 'blotch under the eye', o425 judge): texels at UV (.424,.676) and mirror; tools/canthfix_o4.py
   extra=1 adds two boxes (o428 = o425 + skin o4c4; scores equal, shard gone).
Rejected: o405 c59-based skin (Opus 3's c61 q34_r box paint did NOT cause the blotch; removing it re-exposed a pale temple streak),
o406 eyeballs 1 mm back, o407 sideburn d=11, o410 tools/seamheal_o4.py + chinseam_o4.py (chin-underside line is shading, not the
necksmooth boundary) + tools/nosecrease_o4.py (nose tile darks: no visible change, q34_l +.0006), o412 grain .035, o415 earclear wide,
o422 tools/eartone_o4.py (probe-based low-frequency ear tone gain: no change; the ear problem is geometry), o423 normsmooth z 1.33-1.40
(neck lines worse), o426 temple dx=9, o427 tools/sbtip_o4.py sideburn tip lift (35 verts, front .045), tools/lipspeck_o4.py (no isolated specks in the lip tiles: the pale dashes are whole pale texel areas).

## Recipe (from c96; ~3 min CPU, then eval)
  B=~/opt/blender-4.5.17-linux-x64/blender
  $B -b build/c96.blend -P tools/sideburn_o4.py -- o402 d=8 dx=1.5
  $B -b build/o402.blend -P tools/eyeshrink_o4.py -- o413 k=3
  $B -b build/o413.blend -P tools/earclear_o4.py -- o416 yb=.012 yf=.01
  .venv/bin/python tools/canthfix_o4.py c93 o4c0 && .venv/bin/python tools/grain_o4.py o4c0 o4c2 amp=.015 s1=1.5 s2=5
  $B -b build/o416.blend -P tools/swaptex_o4.py -- o420 skintex=o4c2
  .venv/bin/python tools/lashstub_o4.py tmp/o4/lash_o420.png tex_opus4/lash_ls1.png 75   (atlas saved out of o420.blend: tmp/o4/lashinfo.py)
  $B -b build/o420.blend -P tmp/o4/swaplash.py -- o424 $PWD/tex_opus4/lash_ls1.png
  $B -b build/o424.blend -P tools/sideburn_o4.py -- o425 d=0 dx=5 z0=1.465 z1=1.535 ya=-.03 yb=.01
  .venv/bin/python tools/canthfix_o4.py c93 o4c3 extra=1 && .venv/bin/python tools/grain_o4.py o4c3 o4c4 amp=.015 s1=1.5 s2=5
  $B -b build/o425.blend -P tools/swaptex_o4.py -- o428 skintex=o4c4
  Eval: tmp/o4/ev.sh TAG (copies c96 sidecar json/npz, eval.sh neutral + expressions); judge: metric/judge_pairs.py TAG 91.

## Process notes
- UV-CODED PROBE (new, reusable): swap the skin texture for R=u, G=v (build/o4uvprobe_tex_final.png) via tools/swaptex_o4.py, render with
  tmp/o4/flat_look.json; any pixel then gives its texel (B=0) or shows it is another object. It found the eyeball band, the canthus slivers,
  the under-eye shards and proved the lip dashes / neck lines are not main-texture texels, each in one render.
- MY MISTAKE: I wrapped tools/region2.py in ./gpu.sh; region2 calls godot/render.sh, which locks itself -> deadlock that held the shared
  GPU lock 07:00-07:21 and blocked Jade r22. Killed it. Never wrap region2.py (like run15.py / render.sh) in gpu.sh. No mouth-region
  zoom on the page this round because of it.
- glb is 42 MB (was 31): the grain texture compresses worse as PNG.

## Remaining tells and next steps (for Astra / Jade)
1. Nostril/philtrum smear and ragged lip line with pale dashes: in the nose/lip UV-tile atlases (pale texel areas inside the dark
   parting tiles). Needs a repaint of those tiles (Astra's nose_tiles.py layout), not a filter.
2. 3/4 ears: a flat pale fin from the helix top to the lobe (geometry fold). Needs an ear remodel or a base-mesh ear.
3. Chin-underside pale crease (q34) and thin dark lines on both neck sides (shading of the custom normals or thin geometry; a
   normal smooth made them worse). Probe with the UV-coded render first.
4. Hair: hard curl tips (wisp cards per work/jade_r15/hair3/NOTES.md), sideburn is a long dagger in q34_r (the drawing's ends higher),
   far-side temple hair missing beside the far eye in both 3/4 (grey background where the drawing has hair).
4b. Stray dark lash fragment at the outer end of the image-left eye in front (o425 judge pair 05): another eye-card edge (lashstub method).
5. Profile vs front: profile drawings show a taller cap with the brim lower over the brow, and the hair hanging behind the ear;
   I followed the front and 3/4 (primary) views. For Jade.
6. Ask Jade: should the 3/4 IoU cell use iou_x (drawing hair excluded)? Is fine pore grain OK for Charlie (no freckles kept)?

# Opus cover 3 (Charlie r1, 2026-12-05 04:16 -> 09:00)

Third Opus 5.5 cover for Astra (usage limit 04:15, Astra resumes 09:15). FINAL BEST = c96 (supersedes c64 below), DELIVERED:
build/charlie_r1.glb, docs/pages/jade_char_local/media/3d/charlie_r1.glb, page charlie-char-r1-2026-12-05c (publish.py c96; 35/39 cells).

## Late update: c96 (05:15-05:56)
| with hair | c64 | c96 |
|---|---|---|
| front / q34_l / q34_r LPIPS | .048 / .069 / .072 | .048 / .068 / .061 |
| q34_high / q34_low / high_front | | .083 / .073 / .088 |
| blink / smile / sing (expr shots) | .067 / .064 / .089 | .066 / .063 / .088 |
| mouth zoom (region2, 6x) | .076 / .100 / .094 | .080 / .108 / .097 (smoother lip line than the drawing's; visibly cleaner) |
| whole-head IoU / hair LPIPS | = | = (.921/.927/.935; .314/.330/.339) |
| full-face blind judge (Sonnet) | 18/23 (seed 71) | 23/23 (seed 83, c79/c90/c93 same pairs: all 23/23) |
Fixes, in order (each region A/B'd against the previous build, same minute):
1. ROOT CAUSE of the 'hair-like streaks under the nose' + 'ragged/dashed lip line': Astra's nose/lip UV-tile atlases have NO GUTTER,
   so filtering at every quad edge samples the neighbouring, unrelated tile. Probes: flat main texture keeps them, flat everything
   = clean geometry, per-tile blur/plane fit keep them, flat-per-tile kills them. tools/atlasgutter.py: tile content shrunk to
   24 px + 4 px replicated gutter (img mode) and the quads' UVs scaled .75 about the tile centre (blender mode). ANY future
   UV-tile atlas (Max/Jade too) needs a gutter.
2. tools/philnormals.py: custom normals under the nose replaced by a smoothed field (verts unmoved): 3/4 philtrum crease fainter.
3. tools/normsmooth.py z0=1.28 z1=1.355: neck custom normals smoothed (tendon/seam lines gone). Band up to 1.41 reaches the mouth:
   rejected (c78 front .054).
4. tools/necksmooth.py (dump faces under the jaw z 1.27-1.40, |x|<.11, y -.085..+.06; sigma 24 normalised-conv blur of the main
   texture over their UV footprint): hard-edged projection pieces under the jaw gone; q34_r .071 -> .061. y0 -.105 (c92) also
   blurred the chin's shadow (front mouth zoom .080 -> .095): use y0 -.085.
5. tools/scleraedge.py tcut=.55 on the eyeball texture: the pale sclera rim that showed beyond the far eye's outer corner in q34_r
   is cut back. That patch is the EYEBALL showing through beyond the outer lid corner (magenta-eyeball probe); pushing the skin
   out over it (tools/eyepoke.py) did not cover it (rejected).
Rejected late: c68 per-tile median, c70 skin-tile blur, c69 philtrum box paint (all no effect: the gutter was the cause), c80
jawband paint (paler under-jaw + specks), c97 inner-corner box paint (no effect: pale ticks at the inner canthus stay).
Recipe c96: blender -b build/c52.blend -P tools/philnormals.py -- c75p; normsmooth.py c75p -> c79p z0=1.28 z1=1.355;
  atlasgutter.py -- c90q (from c79p); atlasgutter.py img build/c51_nose.png tex_opus3/nose_g4.png (+ build/c52_lip.png ->
  lip_g4.png); skin: necksmooth dump (x=.11 z1=1.40 y1=.06 z0=1.27 y0=-.085) on c52.blend, then necksmooth.py c61 c93 sigma=24;
  scleraedge.py tex_opus3/etex_c64.png tex_opus3/etex_se55.png; then
  blender -b build/c90q.blend -P tools/add_hair.py -- c96 skintex=c93 eyetex=tex_opus3/etex_se55.png nosetex=tex_opus3/nose_g4.png
    liptex=tex_opus3/lip_g4.png $(cat tex_opus3/HAIROPTS.txt)
Remaining full-face tells (judge on c93): no freckle/pore grain (biggest, every crop), pale ticks at the inner eye corners (skin
geometry/texels at the inner canthus, not the cards), flat skin patch where the eyeball shows beyond the far outer corner in q34_r
(real fix: close the outer canthus geometry or pull the eyeball in), faint chin-underside line, dark nostril creases.
Next: a subtle grain/freckle detail layer in the skin shader or texture (Jade canon says no freckles for Jade; check Charlie's
canon first), outer-canthus geometry, then hair (below).

(Earlier in this cover:) BEST was c64, DELIVERED: build/charlie_r1.glb,
docs/pages/jade_char_local/media/3d/charlie_r1.glb, page charlie-char-r1-2026-12-05c (publish.py c64). No Astra/interim script
edited: new tools are tools/add_hair.py, hairsheet.py, hairjudge.py, forefill.py, foreheadpaint.py (mvpaint2 copy + regions
nocapfore/ear/box), captone.py; textures in tex_opus3/. Checkpoint lines: engine/checkpoints/charlie_char_r1.md ("Opus cover 3").

## Best build c64 (face + cap + curls)
| | c44 (same minute, no hair) | c52 face (no hair) | c59 face (no hair) | c64 delivered (WITH hair) |
|---|---|---|---|---|
| front LPIPS | .039 | .042 | .046 | .048 |
| 3/4 L / R LPIPS | .056 / .062 | .057 / .063 | .057 / .063 | .069 / .072 |
| whole-head IoU f / L / R | .647 / .629 / .639 (no hair) | | | .925 / .932 / .936 |
| mouth zoom (region2 mouth, 6x) | .082 / .097 / .129 | .076 / .100 / .094 | | .076 / .100 / .094 |
| blink / smile / sing | .044 / .059 / .083 | .046 / .061 / .084 | | .054 / .064 / .089 (hair) |
Hair (tools/hairsheet.py metric/out/c64_hair: head IoU / cap IoU / hair-crop LPIPS): front .921/.42/.314, hat-off .910/-/.284,
q34 .927/.49/.330 and .935/.48/.339, profiles .882/.60/.492 and .898/.60/.475.
LPIPS with hair is higher because the curls cover the face edge differently from the drawing (secondary profiles .26/.30: the
profile drawings' cap is taller and lower over the brow and the hair sits behind the ear; known profile/front disagreement).

## Recipe (from Astra's c52.blend; ~1 min CPU + renders)
  blender -b build/c52.blend --python-exit-code 2 -P tools/add_hair.py -- TAG skintex=c61 eyetex=tex_opus3/etex_c64.png \
     clipcap=1.54 cap=0.6 capdrop=14 dropy0=-0.12 captex=tex_opus3/cap_t1.png fringetex=tex_opus3/fringe_t2.png crowntex=tex_opus3/crown_t2.png
  (hair options also in tex_opus3/HAIROPTS.txt). Skin c61 = build/c49_tex_final.png -> tools/forefill.py c49 c57 (forehead strip)
  -> tools/foreheadpaint.py c59 ear views=front,q34_l,q34_r,profile_l,profile_r protect=0.95 -> foreheadpaint.py c61 box
  views=head_q34_r box=450,345,530,415 protect=0.8 (each step copies the previous TAG_tex_final.png + c52 fit/shots/look).
  Eval: copy c52 fit/look/shots/expr_shots/xkeys/base (+ build/c64_hat_shots.json = nocap + back) to TAG; ./eval.sh TAG;
  ./eval.sh TAG build/TAG_expr_shots.json; godot/render.sh build/TAG.glb build/TAG_hat_shots.json metric/out/TAG build/TAG_look.json;
  tmp/hrender.sh TAG LOOK (hair/qc_shots.json -> metric/out/TAG_hair) + tools/hairsheet.py; then page/publish.py TAG VERSION.

## What I did
1. Astra's in-flight work: c52's eval had died with Astra's exit; re-ran it. c51/c52 full face = c44 within noise, expressions =,
   mouth zoom much better and by eye the torn nostril outline, doubled lip line and philtrum strokes are gone: c52 ADOPTED
   (c49's 9 mm nose moves included; no regressions seen in Godot).
2. Hair/cap integrated with tools/add_hair.py (runs hair/install.py inside a finished build blend, exports glb):
   - clipcap: 232 under-cap curl verts poked out past the brim (the thin threads past the brim tip in profile): pulled back in xy
     (pull, not delete: deleting left holes).
   - capdrop 14 mm on the cap rim, per-azimuth rim height, back and sides (dropy0=-.12): closes the background gap between cap and
     back curls in both profiles and the brim-side gaps in front/3/4 (hair LPIPS front .336 -> .320).
   - cap decimated 10k -> 6k (no visible change). Curls kept at 56k: decimating them to .5 visibly thins the hat-off crown.
     62k accessory triangles; at any one time ~30k are visible (fringe in hat-on, crown in hat-off; the other is collapsed).
   - Textures (tools/captone.py): cap local contrast 1.6, sat 1.15, dark seam gashes lifted .8, warm .03; curls contrast 1.4,
     sat 1.35, warm .08 (render hair was grey and flat: 10-90 % tone 21..52 vs drawing 11..71).
   - Rejected: lit cap (Charlie_TwillLit: blown out), curls as film_hair (glossy black plastic) or lit soft (grey plastic), cap tilt
     6/10 deg (curls poke through), scalp shell (hard black polygons at the temples), stronger cap tone (orange).
3. Face tells: forehead-centre scab (fit ghosts between the flat fill and the brows) smoothed with forefill.py (normalised-conv
   blur, real brows protected; profiles never see the strip). Ears: ear-class texels painted from all five drawings (skin pixels
   only): speckled checker gone. Pale blotch beside the far eye in q34_r = the EYEBALL's unlit skin band showing through the outer
   corner (not skin texels: box paint and eyebag swatch changed nothing); band recoloured 115,158,226 -> 91,132,204.
4. Hair blind judge (Sonnet, 15 zoomed hair/cap/ear crops, metric/out/c59h_hair/judge_hair/result.json): 12/15 by letter, and
   pair 00's own tell names the render, so effectively all. Tells: flat near-black ribbon curls with hard cut tips (no wisps), cap
   paler/smoother with seam gashes (since toned), card-like ears with blotchy skin, helmet-like hair slab over the ears in profile.

## Next steps
1. Hair is now the main tell: hard-edged curl tips need alpha wisp cards (Jade hair3 film_hair3 shader: alpha-to-coverage) or a
   hair specialist pass; the profile 'helmet' (hair hangs as a slab over the ear; drawing has it behind the ear).
2. Viewer: model-viewer has no morph UI, so Jade can't toggle HatOff in viewer.html (Godot viewer can via shapes {HatOff:1}).
3. Remaining face tells: dark crease lines inside the ears (projected from mis-registered drawings), the grey streak above the far
   eye's outer corner in q34_r (not eyeball band, not eye card: unidentified), forehead ghost brow fragments above both brows
   (profile-visible: forefill box deliberately excludes them), under-jaw crease lines in 3/4, white sliver between ear and hair (q34_l).
4. Profiles: cap/hair silhouette disagrees with the profile drawings (taller cap, brim at brow); decide which view rules.

# Opus interim 2 (Charlie r1, 2026-12-05 02:39 -> 03:55)

Second Opus 5.5 cover for Astra. BEST = c44 (delivered: build/charlie_r1.glb, viewer media, page charlie-char-r1-2026-12-05b).
Checkpoint lines: engine/checkpoints/charlie_char_r1.md ("Opus interim 2"). No Astra or interim-1 script edited.

## Best build c44 vs c22 (same deterministic recipe; c24 == c22 proved it reproduces)
| view | c22 LPIPS | c44 LPIPS | c44 notes |
|---|---|---|---|
| front | .044 | .039 | IoU .976, lm .6 %, lips dE 1.7 -> 1.0, brows dE 1.4 -> .8 |
| 3/4 L | .061 | .056 (passes .06) | IoU .957 (fail), lips dE .7 |
| 3/4 R | .064 | .062 | IoU .964 (fail), lips dE 1.0, brows 2.6 |
| profiles | .126/.167 | .128/.167 | brows 11.9/2.5 (unchanged) |
| blink | .048 | .044 | |
| smile / sing | .062/.084 | .059/.083 | |
Mouth region (tools/region2.py TAG mouth, REGZOOM=6) core LPIPS front/q34_l/q34_r: c22 .112/.128/.148 -> c44 .082/.097/.129.
Primary cells 36/39 (page). Full-face blind judge on c44 (Sonnet, seed 61, metric/out/c44/judge): 23/23 (conf 88-95). Tells: ragged
texture-projection edges (nostrils, eye corners, ear, hairline), neck/jaw seams, doubled dark lip line, no freckle grain, blotchy
patches near the left brow/eye. Mouth-region blind judge (Sonnet, 18 pairs, c41 = c44 without brow2): 18/18. Tells: torn nostril
outline edges (#1), lip line still reads as doubled/seamed, stray strokes by the philtrum/lip corner, light specks on cheek/chin.
White teeth glint no longer named.

## Recipe (one command)
SEAL2="poke=0 fold=15" LIPCOL=50,80,158 POST2='./gpu.sh .venv/bin/python tools/mvpaint2.py $T brow2 views=head_front,head_q34_l,head_q34_r bext=10 > log/${T}_mv_brow2.log 2>&1' ./build_d.sh TAG c6
(POST2 single-quoted: $T expands inside build_b's bash -c.)

## What I did
1. Lip seam (tools/lipseal2.py, PREFIT via build_d.sh SEAL2): the Jade r20 mouth recipe, adapted. tools/mouthlib.py is copied unchanged.
   It picks the mouth-interior skin triangles by flooding from the mouth bag through a box (75 triangles; this flood is the
   build/TAG_mouthzone.npz written as a side output). lip_gap (y 1.402-1.426) measured the c6 slit: 130 columns, max .62 mm,
   median .34 mm. Both lip rims move together by half the slit + .15 mm, with a 3 mm smoothstep falloff. The slit is 0 after
   1 iteration and the max vertex move is .46 mm (lipseal.py moved up to 2.3 mm and made the seam wavy).
   c33: white glint gone, front .041, lips dE 1.4. poke=1 (hidden bag verts pushed behind the skin, c32) scored the same or
   slightly worse, so it is off.
2. c37: lipring col 50,80,158 (BGR; this is the drawn parting colour sampled at mp 13/14/78/308). Lips dE 1.0/.7/1.0.
3. Dark slivers beside the nose and dark mouth-corner shards in 3/4: these are FOLDED triangles, not texture. Their world normal
   points backwards (nz -.5 to -.65) while the texels are plain skin, and Godot shades them dark (probe: tmp/probe2.py).
   lipseal2 fold=N runs a uniform Laplacian over outer-skin triangles with 16 < |x| < 45 mm, y 1.398-1.44, nz < -.2, ny > -.5.
   It takes 17 triangles down to 9 and then stalls there (30/60 iterations change nothing; fz=-.1 makes it worse). c41: corner
   shards gone, slivers now faint and pale. Max move 6 mm, but expressions did not regress.
4. Doubled right brow (tools/mvpaint2.py = mvpaint.py copy + regions brow/browup/ghost/brow2):
   - The mp brow polygon and the reference 'dark' mask only cover the inner ~60 % of the drawn brows.
   - brow2 uses a brow-shaped band instead: a quadratic centre line plus linear thickness fitted to the mp brow landmarks, tangent
     past the ends, bext=10, bpad=4, ANDed with gray < 95. That band is painted from the drawings.
   - It MUST run without protect_views=profiles. The broken brow block is exactly the texels profile_r sees (c40, protected:
     no visual change).
   - c42/c44: one continuous brow in front + 3/4, brows dE front .8, profiles unchanged.
5. Rejected:
   - c34 browup (flat band above the brow): front .046 and only partial.
   - c36 ghost (fills hair-covered skin above the lids with skin colour): cleans most of the forehead ghosts, but profile brows dE
     12 -> 27.
   - c38 ghost with profile protect: leaves most ghosts in place, and the glabella fill colour is too pale.
   - c35 mp-polygon brow paint: no-op.
   - After c44: c45 (ghost fill, skin=mid, no protect) profile brows dE 39/44. c46 (extra lipring w=28) front .041, q34_r lips 1.7.
     c47/c48 (ghost on forward-facing texels only, mvpaint2 nzmin=.8/.6) little visual gain, profile_r brows 4.9/15.7.
     c50 (seal over=.6 mm, more lip overlap against the doubled line) front lips dE 1.0 -> 1.5.
   - CANDIDATE c49 = c44 + fold zone over the nose base (SEAL2="poke=0 fold=15 fy1=1.455 fx0=0.008"; 48 -> 29 backward triangles,
     max move 9 mm). Full face and expressions = c44; mouth region q34_r .129 -> .118 (the 3/4 sliver beside the nose is gone).
     Not delivered because of the larger vertex moves near the nose: look at it in Godot and adopt it if the nose reads clean.
6. New tools: tools/region2.py (region.py + 'mouth' region + REGZOOM env), tools/browcrop.py (drawing|render brow strip,
   log/TAG_browcrop.jpg), build_d.sh (= build_c.sh + SEAL2 + POST2).

## Next steps
1. Torn nostril outline (judge #1 in the mouth crops). Not started. Jade r20 p13 recipe: muzzle Tutte uv island (mouthzone.py
   + fitlib.new_uvs MOUTH20 branch + nosepaint seam match). That needs a fitlib/export change (Astra's scripts); copy them first.
2. Lip line reads doubled: the sealed rims show a thin band of inner-lip surface. Try darkening only the inner-lip rim triangles
   at the parting, or pushing the inner-lip roll (the parting's backward triangles, |x| < 16 mm) behind the rims.
3. Forehead hair ghosts: a ghost fill that protects only profile-visible BROW pixels (mvpaint2 browmask in the profile drawings),
   not all profile-visible texels; use a skin colour from the lit forehead/temple, not the glabella.
4. The remaining 9 folded triangles (pale slivers by the nose in 3/4), the tick under the lower lip in q34_l (Jade r20 'camo'),
   and 3/4 IoU .957/.964 (untouched).

# Opus interim handoff (Charlie r1, 2026-12-04 23:51 -> 2026-12-05 03:55)

Opus 5.5 covered for Astra while Astra's usage limit reset. FINAL (opus_handoff.done written).
Checkpoint lines (dated, per milestone): engine/checkpoints/charlie_char_r1.md.

## What I did (in order)
1. c3 (Astra's texture-only stage) was already built + scored by Astra (log/c3_score.log).
2. c4: Astra had run lidfit + export; eyepaint died with Astra's exit. Re-ran `./build_fit.sh c4 eye` unchanged (front now passes every cell).
3. Blink (Jade's note): `tools/fit_xkeys.py c4` then `./build_b.sh c5 c4` (closed-eye cards, Jade r18 recipe incl. the transparent
   bounding-box triangle). Blink lm 4.0 -> .8, lpips .119 -> .061 (closure keys), x_blink .065. Blink works in Godot.
4. Eyes: the photo-fitted eyeball texture carried a second iris arc + skin/lash bits (double iris in 3/4, q34_r sclera dE 33).
   c6 = clean eyeball texture (tools/clean_eye.py) + per-view gaze re-solve (tools/gaze_solve.py). The drawn 3/4 irises face the camera,
   the eyeball can't reach that, so c7 makes the 3/4 eye cards opaque over the opening (EYEREACH_Q34=999: the drawn eye, view-gated by
   the lash shader's tent fade, same idea as Jade's profile-eye card). 3/4 iris/sclera cells pass since c7.
5. Region work on the judges' tells (each A/B'd as its own tag, full-face regression every time):
   nose/mouth-corner/jaw/bridge multi-view repaint from the drawings (tools/mvpaint.py), median de-speckle of the full-res fit checker
   (tools/skin_smooth.py), eyepaint speck inpaint (tools/tex_fix.py), eyeball skin band (hides poke-through grey at the 3/4 outer
   corner), 3/4 face repaint minus eye/brow/hair masks (mvpaint face2), eyebag/inner swatches (tools/swatch.py), inner-lip rim colour
   (tools/lipring.py), teeth further back (apply_fit_b TEETHBACK).
   Rejected by A/B: global bilateral smoothing (LPIPS worse), mvpaint 'face' incl. eyes (under-eye lash smears; judges saw them),
   profile-drawing paint (profiles .094/.137 but 3/4 regress even with protect_views), neck paint (no-op: neck triangles sample the flat
   body swatch), c12 re-clean of an already-clean eyeball texture (mis-detects the iris).

6. Lip seam A/Bs: c25 teeth 15 mm back + dark inner swatch (3/4 glint gone, scores ~= c22), c26 + dark lip ring (q34_r lips dE 3.3:
   rejected), c27 tools/lipseal.py (pulls the inner lip rim to the mouth mid-line; slit narrower but the seam went wavy, front lips dE
   1.7 -> 2.9: not adopted as-is; now fits a smooth quartic mid-line). c28 tools/jawsub.py (copied from Jade r19, only W changed;
   build_b.sh env JAWSUB="yaw2=30"): neutral (q34_l LPIPS .061 -> .063): not adopted.
7. Eye-region blind judge on c22 (36 crops, eye + eye2): 36/36. Tells: "blocky brow patch" (the character's right brow is doubled: a
   hair-ghost brow above the real one with a skin rectangle between), torn forehead (photo-fit hair ghosts: the face build is judged
   bald), torn corner fragments, gold sparkle (hair-ghost noise). New tools/browfix.py: the MakeHuman face atlas is mirror-symmetric
   about u=0.5, so the atlas-left brow band is replaced by the mirrored clean right brow, and the forehead above the brows is inpainted
   to smooth skin. build_c.sh env BROW="mirror=1".
   c29 (browfix mirror + forehead inpaint) REJECTED: profile brows dE 2 -> 37 (the inpaint box also wiped the outer brow tails that
   the profiles see), front LPIPS .044 -> .049, q34_r .064 -> .072. c30 (+ smoothed lipseal f=1, teeth 15 mm, dark inner): front lips
   dE 3.2 (fails the bar 3): lipseal rejected. c31 = c22 + brow mirror only (BROW="fore=0") also REJECTED: brows dE front 1.4 -> 3.9, q34_r 2.9 -> 5.0, profile_r 2.3 -> 26.8
   (the atlas is not symmetric enough at the brows / the upper "ghost" is partly real brow seen from the side). browfix.py kept as a
   starting point only.

## New files (none of Astra's scripts were edited)
- build_b.sh T FROM : eye stage with closed-eye blink cards + add_xkeys + full + expression eval. Hooks PREFIT (before export_fit),
  PREPAINT (after export_fit, before eyepaint), POSTPAINT (after sidecard). Env EYEREACH_Q34, TEETHBACK pass through.
- build_c.sh T [FROM=c6] : the best recipe in one command (validated: c24 == c22). Env overrides NECK, INNER, LIPCOL, TEETHBACK.
- tools/eyepaint_b.py : copy of tools/eyepaint.py + Jade r18 closed-card size/offset + transparent bbox triangle (cards[99]) +
  EYEREACH_Q34 + drops matte islands not connected to the eye.
- tools/apply_fit_b.py : copy of tools/apply_fit.py + closed cards ride the MakeHuman closure keys (Jade r18) + TEETHBACK env.
- tools/clean_eye.py, gaze_solve.py, skin_smooth.py, mvpaint.py, tex_fix.py, swatch.py, lipring.py, neck_feather.py (unused).
- Judge records: log/judge/c5_full_judge.md, metric/out/{c5,c11,c16,c22}/judge/result.json.

## Judge method
metric/judge_pairs.py TAG [SEED] (23 pairs front/3qL/3qR); pairs copied to a scratch folder without the key; a fresh Claude Sonnet
subagent (no other context) opens only those files and picks the render side + tell; I scored against _secret/key.json.
c5 23/23, c11 23/23, c16 22/23, c22 23/23 (bar <= 65 %).

## Best build: c22 (= c24, rebuilt by ./build_c.sh c24 c6)
glb: build/c22.glb, copied to build/charlie_r1.glb and docs/pages/jade_char_local/media/3d/charlie_r1.glb (viewer button "Charlie r1"
added to docs/pages/jade_char_local/viewer.html). Review page: docs/pages/charlie_char_r1_local/ (page/publish.py c22
charlie-char-r1-2026-12-05a; page/notes.json written by me). Start-of-round c3 for comparison: front .058, 3/4 .083/.114.
| view | skin IoU | lm | LPIPS | notes |
|---|---|---|---|---|
| front | .976 | .7 % | .044 | every cell passes (iris dE 4.8, sclera 2.8, lips 1.7) |
| 3/4 L | .957 (fail) | 1.3 % | .061 (bar .06) | iris .3, sclera .1 |
| 3/4 R | .964 (fail) | 1.1 % | .064 | iris .4, sclera .3 |
| profiles | .90 | - | .126 / .167 | secondary, not worked |
| blink | .985 | .8 % | .048 | closed-eye cards working |
Expressions: smile ~.063-.07, sing ~.085-.088 (iris dE 12-15 in expressions: gaze not re-solved for them).
Primary cells 35/39. Blind judges: full face 23/23 (c22), eye regions 36/36 (c22). Bar <= 65 %: NOT passed.

## Blink status
WORKING since c5: closed-eye cards cut from the blink drawing ride the MakeHuman eye-closure keys (u_eye-left/right-closure) and the
x_blink key; one transparent triangle (cards[99]) widens the Lash mesh bounding box so Godot doesn't clamp the quantised shape keys.
Blink LPIPS .119 -> .048, lm .8 %. Shape keys in the glb: Body/Lash carry u_eye-*-closure, x_blink, x_smile, x_sing.

## Build recipe (from Astra's c4)
1. `.venv/bin/python tools/fit_xkeys.py c4` (fits x_blink/x_smile/x_sing on c4)
2. `./build_b.sh c5 c4` (closed-eye cards + xkeys)
3. c6: `PREFIT="cp build/c5_tex_final.png build/c6_tex_final.png && .venv/bin/python tools/clean_eye.py c6 > log/c6_clean.log 2>&1 && ./gpu.sh .venv/bin/python -u tools/gaze_solve.py c6 > log/c6_gaze.log 2>&1" ./build_b.sh c6 c5`
   (clean_eye backs up the fitted eyeball texture as build/c6_etex_prefit.png)
   (what matters: build/c6_fit.npz carries the solved per-view gaze and build/c6_etex_prefit.png is the photo-fit eyeball texture)
4. `./build_c.sh TAG c6` -> the best build (c22 == c24). Env options: INNER, LIPCOL, TEETHBACK, NECK, LIPSEAL, BROW (all A/B'd, none
   beat the defaults on the metric); build_b.sh env JAWSUB.
Note: clean_eye must always start from c6_etex_prefit.png (re-cleaning a clean texture mis-detects the iris, c12).

## Changes to Astra's scripts
None edited. Copies with changes: tools/eyepaint_b.py (from eyepaint.py), tools/apply_fit_b.py (from apply_fit.py), tools/jawsub.py
(from work/jade_r15, W only). New: build_b.sh, build_c.sh, tools/{clean_eye,gaze_solve,mvpaint,skin_smooth,tex_fix,swatch,lipring,
lipseal,browfix,neck_feather}.py, page/notes.json. Scratch: work/charlie_r1/tmp/ (TMPDIR, /tmp tmpfs was 98 % full).
Pitfall: never wait with `pgrep -f "<pattern>"` from a shell whose own command line contains the pattern (it matches itself).

## Next steps (biggest tells first)
1. Lip seam: the fitted neutral mouth is open a slit; teeth/inner lip glint through it in front, dark line in 3/4. Teeth further back
   (TEETHBACK=0.015, c25) kills the 3/4 glint at no metric cost; closing the mouth geometrically (lipseal) costs front lips dE. Try
   closing via the lip contour fit (lip contour loss in the diff-render fit) or a dark inner-mouth occluder card behind the lips.
2. Brows/forehead (eye judge 36/36): the character's right brow is doubled (hair-ghost brow above the real one). Fix the brow only
   (mirroring across the atlas looked clean in the atlas but cost brow dE in every view, c29/c31: the brows need a per-view
   brow paint from the drawings, protected like mvpaint, not a mirror) and leave the forehead to the
   hair/cap, or clean the forehead with a mask that stops at the brow tails.
3. Torn corner fragments at the lids/temples and ragged ears: Jade r19 Tutte UV islands (work/jade_r15/tools/fitlib.py tutte_uv,
   quad_expand) and the magenta-UV trick to find stretched triangles; nostril membrane + painted pit (Jade r19).
4. 3/4 skin IoU .957/.964 (bar .97): outline geometry at the cheek/jaw in 3/4; jawsub alone was neutral.
5. Neck: body triangles sample one flat swatch -> seam at the face-island edge (neck_feather made a darker rim; needs a proper neck
   UV island or Jade r18 neck field). Profiles (.126/.167) via front-protected profile paint (Max r2 recipe).
6. Expressions: re-solve gaze for smile/sing (iris dE 12-15). Hair/cap: not touched (Astra's thread).
