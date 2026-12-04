# Jade character r13 (MakeHuman base, Fable) — checkpoint log
Brief: docs/briefs/jade_character_r13_mh_fable.md. Work dir: work/jade_r13_mh/. No commits. $0.

- 12-04 start: read briefs r13 + r12, checkpoints (jade_char_r12, face_mh_wrap), canon memory; looked at half-2 concept art (size_chart,
  bugs_d2_3d_with_jade, ref_h2_faces), r12 final_b sheet, r4 rejected sheet.
- Art-direction read: the half-2 concept art is a soft-shaded "Pixar-anime illustration" look (real small nose with soft form, full
  cheeks, soft gradient shading, big round dark eyes with lash line, smile with lips), not flat cel anime. r12 (VRoid topology, flat toon)
  lost exactly that: cheek modelling, smile fullness. Hypothesis for r13: MakeHuman's anatomical head (real nose/lips/lids/cheeks) +
  stylised proportions (bigger eyes, smaller nose/jaw, tall forehead) + clean flat-painted skin + SOFT ramp shading reads closer to the
  concept art than an anime shell head. r4's failure was realistic proportions + voxel-bake texture, not the base itself.
- Plan: tools/build_base.py (MPFB human asian female + shaping targets, Mixamo rig, eyes/teeth/tongue/lashes, MH expression-unit
  targets as shape keys) -> fit onto r12's skeleton + outfit (agent) -> stylise warp + painted face (front-projected UV) + soft toon
  shader in Godot (copy of r12 viewer) -> hair (agent) -> page.
- build_base.py works: base/mh0.blend (Body 13380 v quads, 34 MH expression unit keys, proxies carry keys via surface binding).
- Tools so far (work/jade_r13_mh/tools): build_base.py (MPFB -> base/mh0.blend), assemble.py TAG [dev] (stylize.py warp on all shape keys
  -> facemat.py cylindrical face UV + materials + dump -> paint.py procedural face/eye textures in tex/ -> build/TAG.glb),
  godot/ (copy of r12 viewer; render.sh GLB SHOTS OUT). MH modelling targets alone are too mild (godot/out/dbg sheets): the
  stylisation is my own spatial warp (features down, lateral profile, eye similarity + ball push-out, nose shrink).
- Hair research (agent): MPFB long01 CC0 = 2 shell sheets with photo texture; community packs have CC-BY alpha-card long hair
  (dl/punkduck_alpha7_long, dl/elvs_hazel_hair, dl/culturalibre_hair_01 CC0; READMEs with licences). Recommended technique: hybrid
  = smooth opaque cap/back mass + 20-40 round-profile swept locks with normals from a smooth proxy + thin alpha wisp cards
  (alpha scissor + alpha-to-coverage + MSAA 4x in Godot; no plain alpha blend). Paid options: Stylized Hair PRO $22, Hair Tool 4 $52,
  Anime Hair Maker $27 (Linux/headless unverified). CC5/Headshot Windows only.
- Face pipeline standing (godot/out/s7/sheet.jpg): MH head + warp + painted cylindrical face texture (lash line from the real lid
  opening, lips from the 'lips' group, brows as strokes, blush, freckles, scalp/hairline) + skin_soft shader. Head similarity FROZEN:
  stylize.SIM = J_FIN(0,0.017,1.404) + 1.14*(p - J_MH(0,-0.023,1.235)); cranium params frozen for hair (crown z 1.6006).
  base/cfg1.json -> base/mh1.blend is the current base. q.sh TAG BASE = assemble dev + quick sheet.
- Agents launched: body-fit+outfit (-> base/fitted.blend on r12's skeleton), hair (-> hair/hair.blend + spring_bones.json).
- Face rounds s8-s19 (godot/out/sNN/sheet.jpg): eye enlargement rewritten as two monotone 1-D remaps (no folds, depth-independent);
  interior verts (mouth bag) classified by ray test + pushed behind skin per key (fixes bag poking through cheeks in MH expressions);
  upper lash line = real ribbon mesh on the lid margin, rebuilt per shape key (tools/lashes.py) -> clean blink; lips painted from the
  fitted mouth seam; lower teeth/gum removed, tongue flattened; MH lashes mesh dropped; eye bag gets its own off-white material.
  Expressions = combos of MH unit keys (godot/expr.json: rest/smile/A/I/U/E/O/sing). Current base cfg: base/cfg1.json -> base/mh1b.blend
  (agents were started on base/mh1.blend = same macro, slightly different mouth/cheek targets; rerun fit on the final base).
- Body-fit agent DONE: tools/fit_body.py (MH body LBS-reposed in numpy on every key onto r12's armature; head-locked verts == SIM to
  6e-8 m; hands x1.08; trimmed like r12; r12 outfit objects unchanged) -> base/fitted.blend; fit/LOG.md, fit/v5_*.jpg sheets.
  NOTE fit_body.py reads base/mh1.blend (hardcoded) so the current base is now built INTO base/mh1.blend (orig kept as mh1_orig.blend).
  Rebuild chain: build_base.py base/cfg1.json base/mh1.blend -> blender -b ../jade_r12/build/jade_r12.blend -P tools/fit_body.py -- base/fitted.blend
  -> cmp.sh TAG base/fitted.blend (3-way sheet concept | r12 | r13 in godot/out/TAG/cmp.jpg). tex/ is now per tag (tex/TAG/).
- Face rounds c1-c8 (critique vs concept): c2 overshoot (eye width 1.8x = frog face; lesson: concept eyes are TALLER, not wider than a
  real eye: width x1.3, height ~x2.6); mouth: MH corner-puller baked 0.5 into rest + mouth-angles-up, painted seam = simple arc;
  muzzle depth flattened (interiors handled by the poke fix); darker bigger iris; thicker lash ribbon; brows 5.4 mm.
- c12-c15: jaw: narrowing chin/jaw made an alien wedge; fix = WIDER soft jaw (sx_chin .92, sx_jaw .94, cheek .92, tuck=-0.09 bulge, chin_up 6 mm).
  BIGGEST WIN c15: sphere-blended custom normals on the head (assemble.py SPH_K=0.6, flag `nosph` disables) + morph normals NOT exported
  -> soft ramp shows one clean form, smile/sing no longer crease. godot/out/c15/row.jpg.
- final.sh [nobase] = whole chain to docs media + viewer glb. tools/publish_media.sh (r13 copy; also copies r12 renders as r12_*.jpg).
- Page agent launched for docs/pages/jade_char_mh_local/index.html (version jade-char-mh-2026-12-04a) with TODO_* placeholders
  (verdict, crit_face, crit_mouth, crit_hair, crit_moves, tools, how) for me to fill. Hair agent still iterating (hair/LOG.md, v6+).
- FINAL a: hair agent delivered (hair/hair.blend, 16.2k tris, hair_soft shader; I darkened base_color to soft black). ./final.sh nobase ran:
  build/jade_r13mh.glb, godot/out/final/*, media published (44 files), viewer glb + button in docs/pages/jade_char_local/viewer.html,
  page docs/pages/jade_char_mh_local/index.html V=jade-char-mh-2026-12-04a with critique text filled (only TODO_CRIT_MOVES left, waiting
  on the animtest agent: work/jade_r13_mh/animtest/). Credits line added to docs/credits_models.md. Nothing committed.
- animtest agent done (work/jade_r13_mh/animtest, 4 clips linked into page media); page complete. Ready for handback.

## r13b (2026-12-04, Jade: match the half-2 front concept portrait; face + neck; forehead slightly taller)
- r13a kept intact (tools/, base/mh1.blend, base/fitted.blend, build/jade_r13mh.glb, godot/out/final). r13b = tools_b/ (fork), base/cfg_b.json ->
  base/mh_b.blend -> base/fitted_b.blend, godot/expr_b.json, shots_*_b.json, hair_b/ (if present, else hair/).
- Round script: ./b.sh TAG [nohair] [nooutfit] -> build/TAG.glb, godot/out/TAG/{face_front..,x_sbs.jpg,x_edge.jpg,x_ov.jpg} (tools_b/overlay.py aligns the
  ortho front render to b/ref_crop.png on eye line + inter-eye distance). Landmarks: build/TAG_lm.json.
- Measured on the concept (units of inter-eye distance IOD): eye-chin 1.38, eye-mouth 0.79, cheek width 1.86, jaw outline = superellipse
  (a .93, b .966 below level .41, n 1.7), neck width 1.0, ears outer 2.2. r13a had eye-chin ~1.2 and a thin neck: lower face too SHORT and narrow for its eye spacing.
- stylize_b additions: z remap below the eyes (d_chin 20 mm, d_mouth 11), SIL = automatic per-height x scale so the front silhouette equals the concept jaw curve,
  PROF = midline profile fit to assets/concepts/jade_turn_r1/head_profile_r.png (rest-based weights), throat plane + neck front set back 50 mm, neck_x 1.5,
  ears (ear_flat .65, ear_dn 14 mm), top_up 6 mm (taller forehead), chin_w, MH targets chin-width-incr .9 / head-round .6 / cheek-volume .45.
- paint_b: neck/under-chin shadow from the same jaw curve (tex/TAG/jaw.json), bigger nose paint, fuller lips with bow + corner dimples, warmer skin
  (0.975,0.815,0.715), shorter darker brows raised to 17.5 mm, hairline +10 mm. Face texture now reaches down to z 1.318 (Z0 1.31).
- State: b19 (bald) matches the concept outline well in godot/out/b19/x_sbs.jpg. NEXT: hair_b with ears showing (agent), surprised/brows-up forehead check,
  final_b build -> docs glb jade_r13b.glb + viewer button + page version b.
- r13b published (interim hair from hair_b agent, still iterating): ./final_b.sh -> build/jade_r13b.glb, godot/out/final_b/, media b_* + turn_* on
  docs/pages/jade_char_mh_local (V=jade-char-mh-2026-12-04b, new first card c_r13b), viewer glb jade_r13b.glb + button. Added: earlobe (lobe_dn/lobe_w),
  surprised expr (godot/expr_b.json), cornea-anchored profile fit. When hair_b finishes: rerun ./final_b.sh. Pending: jade_turn_r2 forehead check.

## r13c (started 12-04 13:30) - coordinator review: r13b moved away from concept
- Fork: tools_c/, c.sh TAG [nohair], final_c.sh, godot/expr_c.json; base still base/fitted_b.blend (cfg_b). r13a/r13b untouched.
- Re-measured concept skin silhouette (b/ref_skin.png, skin-colour mask of b/ref_crop.png): half-widths px at rows 540:268 620:258 700:236 740:220 780:190 820:145 860:88 880:49; r13b was too wide at cheek (328 vs 268) and far too wide at 860-880 (chin bottom too low/broad V).
- c1-c4 so far: eye_s 1.34, eye_ball 1.74, jaw_a .915 jaw_b 1.105 jaw_lv .28 jaw_n 1.72, chin_w .20, mouth_wx .16, ear_flat .80 ear_sc 1.0, nose_s 1.12; paint: iris_lo lighter brown, hl_r .24, brows thinner/lower/shorter, freckles 46 @ .20, softer nose paint, lighter neck shadow.
- Hair: agent aadf25cc755944c47 resumed for hair_c/ (rounded forehead frame, curtain strands, hair hugging cheeks); assemble prefers hair_c > hair_b > hair.
- r2 turnaround landed (assets/concepts/jade_turn_r2/, has head_front_surprised).
- TODO: more rounds, final_c.sh, page 04c (concept | r13a | r13c; r13b one line superseded), viewer button r13c, handback.
- 13:40 coordinator: Jade approved r2 turnaround as 'face is right' -> main reference set with the portrait. NO freckles (freckles=0 in tools_c/paint.py). Jacket collar should be worn open/loose, throat tab unsnapped: outfit (r12) issue, note only.
- r13c PUBLISHED (page jade-char-mh-2026-12-04c, card c_r13c replaces c_r13b; viewer button r13c; glb docs/pages/jade_char_local/media/3d/jade_r13c.glb). Not committed. $0.
  - Rounds c1-c10 + final (godot/out/cN, final_c). Refs: portrait (b/ref_crop.png) and approved r2 turnaround (b/ref2_crop.png, b/ref2_surp.png, eye-aligned); c.sh writes x_ (portrait), x2_ (r2), xs_ (surprised) overlays.
  - Final tools_c values: eye_s 1.34 eye_ball 1.74 eye_dn .009 eye_up .0155; jaw_a .915 jaw_b 1.105 jaw_lv .28 jaw_n 1.63; chin_w .12 mouth_wx .04; d_mouth .015 d_nose .001 d_chin .018; ear_flat .95 ear_sc 1.08 lobe_dn .004; nose_s 1.12; smile .14; wrap .015 (new: face curves back toward temples); nose prof clip +30 mm.
    paint: freckles 0; iris_f .58 iris_lo [.33,.185,.105] pupil .60 hl_r .24; brow_t 6.6 brow_up 10.5 brow_in .52 brow_out .54; lips 6.0/11.5; hairline [1.581,1.579,1.570,1.546,1.510,1.470,1.445,1.40]; lashes thicker.
  - BUG FOUND AND FIXED in tools_c only: r13b's z-remap/SIL x-scale also hit the T-pose hands (stretched spikes in body shots; r13b glb still has it). tools_c F() fades head warps beyond |x| .11-.15.
  - Hair: hair_c/ (hc6, agent aadf25cc755944c47): BangF forehead-corner locks, PartPlug, NeckFill; 17,146 tris.
  - Still off: 3/4 jaw heavy, nose small in profile, white ring round iris, mouth higher/smilier than r2 neutral, open-mouth shapes rough, forehead a bit taller than r2, collar should be open (outfit).

## r13d (started 12-04 ~13:45) - Jade: "use the better tool for the job. the goal is to make it indistinguishable from the approved turnaround" (assets/concepts/jade_turn_r2/)
- Plan (coordinator, Jade-approved): (1) multi-view image-to-3D on fal from r2 head views (freckles removed) -> pick by overlay; (2) wrap MakeHuman head onto it (keep rig/shapes/eyes/teeth); (3) soft-lit PBR film look in Godot + multi-view colour projection; (4) dense straight hair. Proof card: turnaround vs render at identical cameras with abswitch flips. Budget fal $5-10, stop+report before $15; ledger work/jade_r13_mh/d/ledger.json. Version jade-char-mh-2026-12-04d, glb jade_r13d.glb, viewer button r13d.
- r13d step 1 done (13:50): fal runs in d/gen/ (runner d/gen3d.py, ledger d/ledger.json, est. $1.325): hy31_mv6 (Hunyuan3D v3.1 pro, 6 views), tripo_mv4, rodin2_mv5. Eval: d/eval_views.py (Blender workbench 6 ortho views; tripo needs yaw0=90) + d/ov.py (skin-mask IoU alignment to r2 views) -> d/eval/*/ov_sheet_tex.jpg.
  skin IoU front/q34/profile: hy31 .869/.75/.60, tripo .861/.68/.40, rodin .842/.68/.47 -> PICK hy31_mv6 (d/gen/hy31_mv6/model_glb.glb, Z-up metres-ish bbox .79x.60x.87, base at z=0).
- Look-dev agent a91515821cd431429 running in godot_d/ (film look, perspective shots).
- NEXT: tools_d/wrap.py: align G to r13c head, landmark RBF pre-warp + smoothed projection of MH head onto G skin, eyeball sphere fit, texture transfer from G; hair from G's hair shell.
- r13d step 2 working (14:10): tools_d/prep_g.py (G -> character frame, d/g_h.npz, d/g_tex.png), tools_d/wrap.py (landmark RBF + smoothed projection onto G skin, eyeball sphere fit r~.017, all shape keys kept), tools_d/bake_face.py (G texture -> MH_Face UV), tools_d/post.py (stage for hair swap), ./d2.sh TAG [nohair] = wrap+post+bake+Godot film render at r2 framing + overlay (godot_d/out/TAG/ov_sheet_tex.jpg). First result d5: face reads as r2 (skin IoU front .70 bald).
- Look-dev agent delivered godot_d/ (film_skin/eye/hair/soft shaders, look json overrides, perspective shot keys; LOG.md). Hair agent aadf25cc755944c47 resumed for hair_d/ (hair shell cut from G).
- TODO: texture fallback (hair smear at face sides, neck), skin tone match, iris size/lashes, expressions vs r2 smile/sing/surprised, proof card with abswitch flips, page 04d, viewer button r13d. Outfit differs from r2 (r12 jacket + headphones): note honestly.
- 14:40 r13d d15: wrap now has two-scale landmark RBF (sparse sigma 28 mm + lid contours/lip line sigma 9 mm), eyeballs r=.024 placed from r2 iris + G depth, iris texture godot_d/tex/eye_film_d.png (IRIS_R .143), mouth bag/teeth/tongue carried by skin displacement, lips closed onto r2 lip line, export without morph normals (morph normals made faces dark in Godot). Look file godot_d/look_d.json (skin tint 1/.915/.87). Shots godot_d/shots_d.json (6 views + smile/sing/surprised at r2 framing, ortho .4509, target y 1.434).
  Known: mouth-open shapes narrow, smile corner tears, neck texture patches, blocky fill at temples (under hair), outfit differs from r2.
- 15:05 r13d d18: hair agent delivered hair_d/hair.blend (54k tris, Flow vertex colour, look in hair_d/look_hd.json merged into godot_d/look_d.json); tools_d/post.py now swaps it in (args nohair / nophones). Ears mapped box-to-box from MH 'ears' group to G ear. bake_face: de-lighting, brow darkening, blurred alpha. `./d2.sh d18 nophones` = full build with hair. Remaining: expressions, page card, viewer button, handback.
- 16:10 r13d FINAL = d29: build/jade_r13d.glb/.blend, copied to docs/pages/jade_char_local/media/3d/jade_r13d.glb, viewer button r13d. Mouth fix history: midline landmarks were pinching the mouth (targets x=0), wrong lip-line vertex; now lip line found via mouth-open key deltas, lip zone (2 rings) not projected, teeth/tongue follow lips rigidly, bake paints scalp dark above hairline. Hair refit: HEAD=build/d26.blend hair_d/go.sh hd16 final. Expression weights godot_d/expr_d.json. Page V=jade-char-mh-2026-12-04d, card c_r13d (flip stage uses one-frame mp4s d_*_ref/ren.mp4 through abswitch; pairs d_*_pair.jpg). fal spend est. $1.325 (d/ledger.json). Rebuild: ./d2.sh dN nophones.
