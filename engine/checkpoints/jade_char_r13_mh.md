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
