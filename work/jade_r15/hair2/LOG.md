# hair2 LOG (r17 hair rework: face edge, ear, profile)

## Setup / findings (start)
- Fast loop: `./go.sh TAG [hair.blend]` = swap.py (JadeHair swapped into build/h4.blend in memory, glb exported like apply_fit) + godot/render.sh at shots.json (5 views + 4x zooms: pear, ptemple, pneck, ear, ear2, hairline, hairline2) + sheet.py (out/TAG_over.jpg, out/TAG_<region>.jpg, out/TAG_sil.json). 6 s per render.
- IMPORTANT: the metric's `iou` (0.914/0.912 in profile) is NOT a whole-head silhouette. score.py: skin silhouette of the model WITHOUT hair vs the reference face region, in the front half of the head. Hair cannot move it. (iou_x, which drops reference hair pixels, is 0.981/0.977.)
- So sheet.py measures the real silhouette: non-background mask of render vs drawing, rows y<700 (above the collar; outfit differs below). Baseline h4: front 0.912, q34_l 0.892, q34_r 0.888, profile_l 0.923, profile_r 0.931.
  h4: crown too high/wide in front + 3/4 (model sticks out ~8-12 mm), hair beside the cheeks/ears too narrow in front + 3/4, forelock in front of the forehead missing in profile.
- h4.blend JadeHair has NO armature modifier (apply_fit only re-targets existing ones; hair/hair.blend has none) -> current hair is exported unskinned. hair2/hair.blend carries an Armature modifier so apply_fit binds it.
- viewer.gd `_flow_tangents` only works on single-surface meshes -> cards cannot be a 2nd material on JadeHair (shell would lose its flow tangents), and apply_fit only loads the object JadeHair. Plan: ONE surface, one material `JadeHairAlpha`, new shader film_hair_alpha = film_hair + alpha (alpha-to-coverage, opaque pass) read from the albedo texture through UV2; shell UV2 sits on an opaque texel.

## Cap (c1..c7)
- Approach: "scalp cap" = Body head quads (ears removed by a thin-flap test), offset 1.5 mm, carrying an alpha chart (cylindrical unwrap, 2048^2 texture, lower 26 %) BAKED FROM THE DRAWINGS: matte.py makes a hair matte per turnaround view; build.py projects each cap texel into the views and takes the most face-on view (weight (n.d)^24), priors back/top = hair. Brow and eye zones are zeroed by feathered 3D boxes on the model (they live in the skin texture). This gives the drawn hairline, temple strands with skin slivers, hair behind/above/below the ear from every angle, as geometry on the head.
- Shell: faces at the face-side rim that hang over drawn skin are deleted (shell.trim_to_hairline), so the drawn cap edge is the visible hairline, not the polygon rim.
- UV2 arrives garbled in this viewer (regional constants, looks like skin data) even though the glb's TEXCOORD_1 is right -> alpha is read through the primary UV: cap UV = its alpha chart; shell strand UVs are shifted (+0.318 in v) into an opaque band of the texture.
- Plain alpha_to_coverage without ALPHA_ANTIALIASING_EDGE rendered alpha-0 cap quads opaque; with ALPHA_ANTIALIASING_EDGE it works (crisp AA edge, not a soft ramp).
- Skinning: Armature modifier in hair.blend renders identically to the unskinned version at the rest cameras (checked c1).
- FINDING (Body, not hair): in profile the mesh ear is small and ~15 mm further forward than the drawn ear; the big "ear" seen in the profile render is the drawing's ear PAINTED on the skull behind the mesh ear (viewpaint), and the mesh ear carries the drawn sideburn/cheek as a ghost texture. Cap alpha follows the drawings, so the painted ear stays visible.

## Shell (s1..s4, f1)
- shell.sculpt: silhouette-driven reshape. Per view, shell vertices on the model outline get an in-plane target (nearest point of the drawn outline, rows above the collar y<700), offsets spread over the shell by a Laplace solve, 7 damped passes, 4 mm skin clearance. Max vertex move 30 mm. Profile views weighted x5 (sc_wp).
- The turnaround disagrees with itself on crown height: through the fitted cameras the front drawing's crown top is ~16 mm lower than the profile drawings'. The sculpt lands between (front still ~3 px high, profiles ~10 px low on top).
- No forelock: in the profile drawings the curtains hang in front of the forehead (hair outline ahead of the forehead down to brow level); the model has no geometry there (shell hugs the skull, cap lies on the skin). Not built (would hide forehead that the front drawing shows as skin).
- shell cleanup: 9 tris in front of the neck removed. The black shards at the collar in profile are NOT hair (still there with them removed; JadeTop/collar).
- film_hair_alpha flips the normal on back faces: the pale shards at the hair edge were back faces of the single-layer shell getting the full rim term.
- f1 = final candidate: hair2/hair.blend (copy of out/f1_hair.blend), texture copy hair2/hair_alpha.png.

## Final (f5 -> hair2/hair.blend, build tag hr3)
- Cap cells subdivided once (2.5 mm) and kept by texel alpha, so little transparent cap lies over skin (the metric and viewpaint treat hair geometry as opaque). Below ear-top level a cross-view consensus stops free-hanging hair of the 3/4 drawings being baked onto the neck/jaw.
- hair.blend: ONE object JadeHair, one material JadeHairAlpha, one UV map, Flow colours, 29 groups, custom normals, Armature modifier; 25 835 verts, 48 563 tris (shell 45 767 + cap 2 796). One extra texture: hair_alpha (2048^2 RGBA, packed).
- build17 hr3 (h4 -> hr3): iou unchanged (hair-independent); lpips front .064->.065, q34 .086->.078 / .092->.083, profile .075->.029 / .063->.047; cover .971->.948, .970->.931, .975->.940, .922->.807, .939->.860 (hair now lies where the drawings have it, plus front-view strand blobs at the brow in profile; cover counts hair geometry as opaque).
- my silhouette IoU (y<700): front .912->.983, q34 .892->.961 / .888->.960, profile .923->.946 / .931->.941.
- hr1, hr2 are earlier pipeline runs (superseded by hr3).
- Left: forelock in profile; crown-height conflict between drawings; sideburn wisp (the mesh ear sits where it is drawn); hard cut-out cap edges (no soft ramp); crumpled side masses beside the cheeks; strands end at the brow zone; cap is Head-bone only (no shape keys: brows/jaw moving under it; neck part below the Head joint).
