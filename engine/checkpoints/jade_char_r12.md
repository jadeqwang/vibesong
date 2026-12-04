# Jade character r12 (Fable, fresh start) — checkpoint log
Brief: docs/briefs/jade_character_r12_fable.md. Work dir: work/jade_r12/ (scratch + sources). No commits (coordinator commits).

- 2026-12-03 start: read brief, canon memory (jade-character-rules, 3d-face-direction), refs (jade_anime.png, v11 paper turnaround +
  expressions, party_paper_sheet, jade_trace_base), prior r4 page (r4_close_r4paint.jpg: MakeHuman realistic skull + painted eyes =
  uncanny, sunken lids, teeth line, shredded hair).
- Art-direction read of "what is Jade" across refs: heart/oval face with soft rounded chin; TALL forehead with clean centre part and
  curtain bangs sweeping off the forehead to cheekbone level (forehead mostly visible, hairline high, hair volume above); large dark
  brown eyes, slightly wide-set, thick upper lash line with small outer flick, visible thin double-lid crease; straight-ish soft-black
  brows, image-left straighter / image-right slight arch, moderately thick; tiny nose (just a shadow dab), small soft mouth with gentle
  closed smile, light cheek blush; long straight black hair to waist with layered tips; calm, kind, slightly amused expression.
- Diagnosis of r4 failure: realistic head topology (brow ridge, eye sockets, nose bridge, lips, teeth) under anime paint. Shipped anime
  games use purpose-built anime head geometry (flat face plane, no sockets, eyes as textured inset shells, drawn lashes/brows as
  separate meshes, normals smoothed so shading never shows anatomy, inverted-hull outline). Plan: VRoid-style head topology + drawn
  feature textures + toon shader; NOT a realistic head.
- Subagents launched: (a) tool research (VRoid on Linux, CC0 anime bases, VRM add-on, godot-vrm, paid tools/prices);
  (b) repo exploration (cast rig expectations, Godot render tools, Codex/tmux gpt-image pattern, jacket decals).
- codex concept job launched (tmux jader12codex): work/jade_r12/codex/job_concept.md -> concept_head_sheet/front_big/expr/body.png
- 23:05 research back. DECISION: base = hinzka VRoid_V110_Female_v1.1.3.vrm (VRoid anime topology, ARKit 52 + VRoid shapes; README
  grants free commercial use, modification, redistribution, no credit; underlying VRoid Studio terms unverified -> flag to Jade).
  Downloaded to work/jade_r12/dl/hinzka/ (README kept). Import as plain glb in Blender (VRM 0.x = glb; no add-on needed), re-rig names
  to Mixamo for playthru retarget, own Godot toon shader (pipeline replaces materials anyway). VRoid AvatarSample A/B/C are NOT CC0.
  Rig target (explore report): Mixamo bone names no prefix, Armature/Skeleton3D, +Y up, faces +Z, feet y=0, ~1.56-1.60 m,
  Spring_* chains auto become SpringBoneSimulator3D; no face driving exists in Godot yet.
- 23:10 Coordinator addendum: half-2 concept art (docs/pages/concepts_half2_local/media: size_chart, bugs_d2_3d_with_jade,
  battle_stationery_sync, world_one_night) = PRIMARY likeness/style ref; forehead a little bigger with full hair volume. Face crops:
  work/jade_r12/ref/h2_faces.png. Face is top priority tonight; mocap agent yields GPU.
- 23:15 Pipeline standing (all in work/jade_r12/): base/base_prep.blend (hinzka VRoid base, faces -Y, 125 face shape keys incl. ARKit 52
  + A/I/U/E/O + blink/joy); tools/warp.py (spatial warp applied to EVERY shape key: rounder jaw, longer lower face, bigger eyes, wider
  mouth, ears in); tools/paint_face.py (PIL paints iris/highlight/brows/eyeline/skin+lips+blush in VRoid UV layouts -> face/tex/);
  tools/build_face.py (Blender look sheet), tools/assemble.py (-> build/<tag>.blend + .glb, Mixamo bone names, secondary bones merged),
  godot/ (standalone Godot 4.7 viewer project: viewer.gd + shaders/jade_toon + outline; render.sh GLB SHOTS OUT [LOOK]).
  Verified: glb loads in Godot, toon shader + inverted-hull outline + blend shapes (sing/smile/blink) render: godot/out/wip1/sheet.jpg.
- Subagents running: hair (work/jade_r12/hair/, LOG.md), outfit (work/jade_r12/outfit/, LOG.md). Codex concept sheets done:
  work/jade_r12/codex/concept_{head_sheet,front_big,expr,body}.png.
- 00:05 FIRST FULL ASSEMBLY in Godot (interim hair + outfit from the subagents, both still iterating): work/jade_r12/godot/out/wip3/sheet.jpg.
  Reads as a real anime game character end to end (toon + outline + expressions). Face critique r1: eyes too huge/low (chibi), lower
  face short, brows thin/grey, lash line thin, painted scalp band visible. Fixes applied (warp eye_sy 1.27, low_len 1.23, darker thicker
  brows, dilated eyeline, HairBack scalp faces deleted in assemble) -> wip4 rendering.
  assemble.py handles both spring_bones.json formats, strips .001 group/material duplicates, removes boneless groups.
- 00:20 outfit agent DONE (work/jade_r12/outfit/: outfit.blend, build_outfit.py, final_contact_sheet.jpg; 27.5k tris; hip strap on HER LEFT per drawings; sneakers hand-built = mid quality; straps need spring sim + thigh collider; body skin = JadeBodySkin_patched.png).
- 00:35 hair agent DONE (work/jade_r12/hair/: hair.blend JadeHair 16k tris, 44 lock islands + shell, 18 Spring_Hair* groups,
  spring_bones.json, hair_tex.png; weak: thin spiky bang tips, stacked highlight arcs, heavy chest sections).
- 00:40 wip6 (final hair + outfit, neck +1.8 cm via warp.G on meshes + bones): godot/out/wip6/sheet.jpg. Critique r2: chin too
  V/pointy -> chin fill (jaw_ang 21, fill 4.5 mm), low_len 1.18; hair highlight halved (face/tex/JadeHair.png); headphones read as flat
  target rings -> outfit agent resumed (headphones rebuild, chunkier sneakers, hem spikes check). Shots now A-pose (arms 68 deg down)
  + a head-turn test. wip7 rendering.
- 01:20 outfit follow-up DONE (headphones rebuilt as real cups 7.8 cm, collar lowered, sneakers 27.8 cm chunkier; hem spikes = hair
  chest lock tips). Hair agent resumed (softer multi-strand curtain bangs, lighter/shorter chest locks outside jacket, crown flow).
- 01:25 Face shape lesson: a z-table silhouette warp crumpled the under-jaw (wip8/9, discarded). Back to smooth radial jaw fill +
  gaussian chin flatten (warp.py: jaw_fill 5 mm @38 deg, chin_up 8 mm + chin_tip 6 mm, face_narrow 0.95 long ramp, low_len 1.154).
  New CPU preview tools/quick_face.py (no GPU lock, seconds) -> out/quick_face.png: smooth oval, soft round chin. wip11 rendering.
- 01:30 animtest subagent launched (work/jade_r12/animtest/: playthru retarget onto the new glb + Godot spring-bone clip, anim_viewer.*).

## 01:17 — wip13 critique, animtest result, round 3 started
- wip13 (first full combo: feat_up face, edge shade + cast shadows, hair r2, new headphones/sneakers): face is cute and close to half-2 roundness; HAIR is the weakest part (thin outlined ropes, slicked-back look, no curtain bangs from the front, pigtail bundles).
- Hair round 3 briefed to hair agent a4aea4c094ee62668: broad clumps, curtains may overlap face edge/brow tails, <25 lock islands, judge in Godot via tag `jade_r12_hairtest`.
- Animtest agent done (work/jade_r12/animtest/LOG.md, out/*.mp4): retarget.py runs unmodified on the glb, springs OK in Godot. Bug found: warp ear_in squashed hands/midriff -> FIXED in tools/warp.py (masked to z>1.37). Other defects: paddle hands (no finger curl), sleeve cap + thigh balloons on extreme poses, front hair bones (told hair agent), hand through cheek on Elated walk.
- Face tweaks for wip14: darker iris, mouth-line corners lifted, faint freckles, brows 2 mm lower, default smile 0.6.

## 01:35 — face round (wip14-16)
- Compared against half-2 chart crop: her face there is round/wide with near-black eyes, thin smile-line mouth, thin soft brows. Changed paint_face.py: iris near-black brown, lips reduced to a faint tint + curved smile line, brows thinner, faint freckles (alpha 0.22). assemble.py: brows 12.5 mm down, relaxed upper lid baked into rest face (LID=0.12 of Fcl_EYE_Close added to all keys except blink/joy) — fixes the staring look. Default smile in shots 0.6.
- wip16 sheet: hands restored (ear_in mask fix), face reads friendlier and closer to the chart. Still open: hair (round 3 running), expression picks (Fcl_MTH_Joy looks like a blob; testing variants in godot/out/expr), singing mouth shows a tooth corner.
- Outfit agent a811a3f0386683576 resumed for sleeve-cap/thigh weight fixes. Page agent ab2c4dcab3c06bae2 building docs/pages/jade_char_local + tools/publish_media.sh. godot/shots_final.json written (stills + visemes + 72-frame turntables).

## 01:50 — mouth interior + outfit weights r2
- paint_face.py now writes FaceMouth texture with a dark cavity (base was pink-on-pink, open mouths were a blob). godot/out/expr2/sheet.jpg: A/O/Joy read as mouths. Page picks: expr_smile = mouthSmile 1.0 + Fcl_EYE_Joy 0.25; expr_laugh = Fcl_MTH_Joy 0.75 (shots_final.json).
- Outfit weights r2 in outfit.blend (outfit/weights_before_after_sheet.jpg): sleeve cap no longer balloons; seat blended to Hips. NOT fixed: hump on top of a 90-degree lifted thigh (needs slimmer thigh or helper bone). Arm band/patch ride 1-2 cm higher with arms down. Not yet re-tested in the Godot dance clip.
- Waiting: hair round 3 (a4aea4c094ee62668), page (ab2c4dcab3c06bae2). Then: assemble final tag, render shots_final.json, re-run animtest retarget.sh + batch.sh on the final glb, publish_media.sh.

## Final state of this round (clock on this box read ~01:26; earlier headings in this file are approximate)
- Hair round 3 accepted (hair/out/t4/gsheet.jpg): smooth cap, centre part, 3 broad curtain clumps/side, 12.4k tris, 19 islands. Still board-like edges, ears hidden, zigzag highlight.
- `work/jade_r12/tools/final.sh` = paint_face -> assemble tag `jade_r12` -> Godot shots_final.json -> sheet -> animtest retarget + clips. Outputs: build/jade_r12.glb (+.blend), godot/out/final/ (sheet.jpg, stills, visemes, 72-frame turntables), animtest/out/*.mp4 (rendered from the final glb; fix_hands workaround removed).
- Page: docs/pages/jade_char_local/index.html, version jade-char-2026-12-04a; media via tools/publish_media.sh godot/out/final. Placeholders filled with my own critique. Checked by headless screenshot.
- Open: likeness is "cute anime girl close to half-2 art", not certain it is Jade; face more childlike than the anime still; hair curtains stiff; dance clip seat/thigh balloon; flat hands; hand through cheek on Elated; sleeve bands vs chest band misalign with arms down; fang tooth corner in 3/4 sing; bun variant not built; hip strap side question; sneakers mid quality; base licence chain (hinzka/VRoid) unverified first-hand; not yet ported into playthru/godot_native scenes. Leftovers safe to delete: build/jade_r12_hairtest.*, outfit/outfit_before_w.blend, hair/hair_r2.blend.
- Spend: $0.

## Revision round 04b (coordinator review: face not yet Jade)
- Asked for: heart-shaped face (narrow jaw/lower cheeks, slightly longer chin, young woman not child), more forehead/raised hairline, bigger anime eyes with lash line + catchlights, fuller/darker brows with visible L/R difference, smile corners + upper tooth row (no fang), soft wavy layered hair with wispy bangs and soft ring highlight, light freckles. Publish as jade-char-2026-12-04b with a before/after face card first.
- 04a state saved: tools/warp_04a.py, tools/paint_face_04a.py, build/jade_r12.glb, godot/out/final/.
- warp.py: jaw_fill 0, new `heart`=0.10 (gaussian taper at z 1.392), low_len 1.18, chin_up .007/chin_tip .005, eyes sy 1.38 sx 1.13 dz +4 mm. Checked with quick_face.py.
- assemble.py: fix_teeth (upper row -3.5 mm, lower -2.5 mm, x*0.84), LID 0.05, brow shift -7.5 mm. paint_face.py: iris r 284 layered brown, bigger double catchlights, thicker eyeline, darker fuller brows (left straight / right arched), stronger lips + corner dimples, freckles alpha .14.
- Hair round 4 briefed to hair agent (raise hairline, wispy layered curtains, wave, soft ring highlight). Iterating with tools/sheetb.sh TAG -> godot/out/TAG/sheet.jpg (front, 3/4, smile, sing vs refs).
- 04b face rounds b1-b3 (godot/out/b1..b3/sheet.jpg): heart shape reads; eyes bigger/layered; brows th 136 (left straight, right arched); smile line widened/flattened, corner dimples removed (read as cat mouth); default smile key 0.35, smile expr 0.75; mouth_w 1.55 with wide soft falloff (1.95 with gaussian made cheek bumps, tight falloff made creases); teeth x*0.76. Waiting for hair round 4 before the 04b final render.
- Hair round 4 (raised hairline; overshot: bare forehead, swept-back) then round 5 (curtains back across forehead corners/brow tails, temple wisps, +1 cm side volume; 16.7k tris; hair/out/v1/gsheet.jpg). paint_face no longer halves hair highlight. Hair agent verdict: Hair Tool $52 would not help (alpha-card hand tool; ours is scripted opaque toon clumps); shader edge softening or hand styling in free VRoid Studio would.
- b4/b5 sheets: face reads heart-shaped and closer to the anime still. Teeth: lower row at -10 mm poked through chin (b5) -> now -3 mm, x*0.55, pushed 14 mm back; upper row -5 mm. ear_in 0.42.
- final.sh now renders to godot/out/final_b; 04a glb kept as build/jade_r12_04a.glb. Page bumped to jade-char-2026-12-04b with before/after card (media *_04a.jpg) on top.
- 04b final rendered (godot/out/final_b/sheet.jpg), media published, anim clips re-rendered from 04b glb. Sing mouth shows upper teeth, no fang, no chin poke.
