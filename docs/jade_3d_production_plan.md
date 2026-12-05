# Jade 3D character: production plan (2026-12-04)

Goal (Jade): the in-game Jade is indistinguishable from the approved turnaround
(assets/concepts/jade_turn_r2; rules: no freckles, jacket collar open and loose, textbook earlobes,
"surprised forehead remainder = default forehead").

Starting point: r13d (work/jade_r13_mh, build/jade_r13d.glb, page jade-char-mh-2026-12-04d) =
Hunyuan3D v3.1 multi-view head shape + MakeHuman base wrapped onto it (rig, shape keys, eyes, teeth kept).

Industry pipeline, with where we stand on each step. [done] / [partial] / [skipped] / [todo].

## 1. Concept turnaround  [done]
- jade_turn_r2 approved (head views + body turn + expressions). Max/Charlie turnarounds also approved.
- Skipped: a **hair/outfit callout sheet** (hair clump map front/back/side; jacket open-collar detail;
  pants/straps/sneakers close-ups; 1420 MHz patch flat art). Pros always have these; we rely on the turnaround
  alone. Cheap to make (gpt-image edit, ~$1-2). Do before steps 6 and 10.

## 2. Blockout  [done, via AI]
- Hunyuan3D multi-view head = blockout. Matches front well, weaker in 3/4 and profile.

## 3. Sculpt pass  [skipped]
- Pros refine the blockout by hand against the turnaround views as image planes.
- We went straight from generated shape to wrap. Todo: a corrective sculpt pass in Blender (shape keys or
  direct sculpt on the wrapped head) driven by turnaround overlays at matching cameras: 3/4 jaw, profile
  nose/chin, ears, forehead/hairline.

## 4. Retopology  [partial: wrap of MakeHuman base]
- Projecting a known-good base mesh onto a sculpt/scan IS a professional method (R3DS Wrap / ZWrap are used
  for this in film and games). MakeHuman's topology is designed for deformation. Our risk is the quality of
  our home-made wrap, not the approach. See "Wrap risks" below.
- Todo: range-of-motion (ROM) test before more look work: blink, smile, sing visemes, jaw open,
  head turn, neck bend. Fix loops/density where it folds or tears. Optional tool: R3DS Wrap (trial free,
  paid licence a few hundred $) for a proper correspondence-driven wrap.

## 5. UVs and textures  [partial: baked from generated model]
- Current skin is baked/projected from the Hunyuan texture: orange, patchy neck, nose mark, dark profile.
- Todo: drop the baked texture. Paint stylised flat skin (base + soft blush + subtle lip tint) on the
  MakeHuman UVs; eyes, brows, lash line, eye highlights as painted/decal layers matched to the turnaround.
  Check UV stretch after the wrap (forehead/jaw) and relax UVs where needed.

## 6. Hair  [partial]
- Current: dense straight strip mesh, reads as a dull block; temple gaps.
- Todo: rebuild as sculpted anime hair clumps following the turnaround: curtain bangs with centre part,
  side locks framing the face, back mass to the length shown, a few flyaway strands; anisotropic highlight
  band (texture or shader); hairline/scalp cover so no skin wedges show. Bun-with-pencils variant later.

## 7. Rigging and face shapes  [partial]
- Body rig from MakeHuman; face shapes carried through the wrap by adding the same displacement.
- Skipped: re-fitting face rig to the new proportions. Todo: re-place jaw pivot and eye bones on the
  wrapped head; regenerate expression shapes on the wrapped mesh with Faceit (ARKit 52 + anime extras:
  wide "O"/"A" singing mouths, cat-smile, surprised brows that reveal the right forehead amount);
  skin-weight review on neck/shoulders after the wrap.
- Skipped: **corrective shapes** (shoulder/elbow/neck) and per-angle face cheats (see step 8).

## 8. Look development in Godot  [skipped: biggest gap]
- r13d uses a soft-lit realistic ("film look") shader, so it reads as a lit doll, not a drawing.
- Todo, the anime-game toolkit:
  - edited face normals (transferred from a smooth proxy) so shading falls in clean anime shapes;
  - face shadow map (SDF-style painted map controlling the shadow edge by light angle);
  - toon ramp shading for skin/cloth/hair, rim light, hair highlight;
  - inverted-hull outlines with per-vertex thickness (thin on face, none on lips/nose);
  - camera-angle-driven corrective shapes for the nose/mouth/chin in 3/4 and profile.
- Note: earlier Jade feedback liked soft-gradient cheek modelling over flat cel. Lookdev must A/B
  "soft anime" vs "cel" against the turnaround, not assume cel.

## 9. Paint-over / match loop  [partial: flip pairs exist]
- Pros: art director paints corrections over in-engine screenshots; modeller fixes; repeat.
- We have flip pairs at identical cameras (d_*_pair.jpg). Todo: make this a standing loop with
  per-view correction notes (and overlays/diff metrics) after every change in steps 3-8, and only show
  Jade a round once flips are hard to tell apart in all views.

## 10. Outfit  [skipped for the turnaround match]
- Current outfit is the r12 jacket (bulky, collar closed).
- Todo: model the jacket from the turnaround + callout sheet: collar open and loose with throat tab
  unsnapped, stripes, 1420 MHz patch as one canonical decal centred on the orange stripe; black mock-neck
  crop top; baggy cargo pants with orange straps; white chunky sneakers; headphones round the neck.
  Clothing weight transfer from body + ROM test; cloth sim only if needed for the pants.

## 11. Engine integration and QA  [partial]
- Todo: export validation (glTF, morph normals off as now), retarget test with existing mocap clips
  (foot QA tool, playthru qa/tools/foot_orient.py), lip-sync test on a sung line, performance budget
  (tri count, texture sizes), LODs if Jade appears small in wide shots.

## 12. Same pipeline for Max and Charlie  [todo]
- Once Jade's pipeline works, run 1-11 from max_turn_r1 / charlie_turn_r1.

## Order of work (proposed)
1. ROM / deformation test on r13d (finds wrap problems early, cheap).
2. Callout sheets (hair, outfit).
3. Sculpt corrections vs turnaround (3/4, profile, ears).
4. Face rig refit + Faceit expressions.
5. Lookdev (normals, shadow map, ramp, outlines, painted skin/eyes/brows) with A/B soft vs cel.
6. Hair rebuild.
7. Outfit.
8. Paint-over loop until flips are hard to tell; then show Jade.
Alternative/parallel: commission a freelance character artist from the turnaround ($300-1,000, 1-2 weeks)
for steps 3-8; keep our pipeline for steps 9-11.

## Wrap risks (will the MakeHuman wrap cause artifacts later?)
Not fundamentally: the method is standard and the base topology is good. Specific risks from our
home-made wrap, all fixable, most found by a ROM test:
1. **Edge loops off-centre on the new features.** If the eye/mouth loops do not sit on the new lid and
   lip lines, blinks and mouth shapes fold, pinch or tear. Already seen: smile-corner tears, narrow
   mouth-open shapes.
2. **Expressions authored for the old face.** Shape keys were carried by adding the same displacement,
   so their amplitude/direction suit MakeHuman proportions, not Jade's: weak smile, small "O". Fix:
   regenerate with Faceit on the wrapped mesh.
3. **Bones in old places.** Jaw pivot / eye bones not refit means the jaw slides instead of hinging
   and eyes drift off the lids when looking around.
4. **Stretched or crowded quads** where Jade's proportions differ most (taller forehead, wider jaw, neck):
   shading bumps (worse under toon shading), texture stretch, uneven deformation. Fix: relax/redistribute
   in Blender, edited normals, UV relax.
5. **Ears mapped box-to-box:** shape is approximate (needs sculpt), low animation risk.
6. **Geometry hidden under hair** (blocky temple fill) can poke through or catch outlines when hair moves.
7. **Neck/body seam:** head warp fades into the body; check for a ridge when the head turns.
Mitigation: ROM test first; if 1-3 are bad, redo the wrap with R3DS Wrap or rebuild the face loops
by hand in the eye/mouth area only.
