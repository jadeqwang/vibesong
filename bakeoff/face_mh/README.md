# face_mh: MakeHuman base head shaped to a character (face route B)

Builds a clean, animatable game head for a cast character by starting from the CC0 MakeHuman base mesh (artist quad topology,
edge loops round the eyes and mouth) and fitting it to the character's own face, instead of auto-remeshing the generated head.
One config per character (`jade.json`); everything else is generic. $0, CPU only, headless.

Run (from this folder): `tools/run.sh jade.json [from_step] [to_step]` (the whole run takes /tmp/vibesong-gpu.lock once).
`REVIEW=ctx,alone,old,wire,turnctx,turnold` adds turntable videos. Page: `tools/make_page.py jade.json <version>`.
Fast lock-free preview of a fit: `tools/quickview.py out.png out/jade/fit/Head_V.npy out/jade/Head_F.json --wire`.

| step | script | what |
|--|--|--|
| 1 | s01_mh_head.py (Blender + MPFB2) | MakeHuman head from cfg `macro` + optional `pre` shape targets; eyes, teeth, tongue; crop below the eyes (`neck_cut`) |
| 2 | s02_front.py, mp_detect.py, eye_refine.py, bl_dump.py | front ortho renders of the MH head and of the character glb (`char_front` = cx, cz, ortho); MediaPipe 478 points on both; painted-eye outline from the texture (MP's eye contour sits inside an anime eye); `eye_tex.png` (painted eye inside, sclera outside) |
| 3 | s03_fit.py (numpy/scipy) | correspondences (MP points + MH lid-margin loop -> painted eye outline) -> Umeyama similarity + thin-plate warp with skull/neck anchors -> snap front-visible skin onto the target surface (`target_obj`, Taubin-smoothed) with the displacement diffused over the mesh -> tangential relax; eye sockets + eyeballs mapped per eye by rim-plane frames; teeth/tongue by mouth similarity. Optional `soften` (art direction: smooth features round MP points, e.g. nostrils). Writes out/<name>/fit/ |
| 4 | s04_assemble.py + texclean.py | fitted mesh, neck crop (`neck_keep` below the chin), eyeball UVs (front projection of eye_tex), head UVs = MakeHuman's head unwrap, skin baked from the glb; texclean keeps paint only in feature zones (eyes, brows, lips, nose) and fills the rest with smooth skin (drops fused hair, tear drips) |
| 5 | s05_review.py | stills: new head in context (glb hair/body with the old face skin cut away), alone, current glb, wireframe, eye/mouth loop close-ups; turntables |
| 6 | s06_faceit.py | Faceit 2.3 headless (from bakeoff/faceit_spike): register, groups, landmarks from the character's MP points (mirrored about the face midline), rig, smart bind, ARKit 52 + phonemes 21 + tongue 12, bake shape keys -> s06_baked.blend |
| 7 | s07_sheet.py, tile.py | expression / viseme sheet |

New character: copy jade.json, set `name`, `src_glb`, `target_obj` (a clean face surface: e.g. remesh_spike's mask.py/jade_clean
approach on the character's head), `char_front` framing (front ortho centre x, z and size covering the face), `macro` (gender, age).
Check out/<name>/mp_char_dbg.png and mp_char_eyes.png first (landmarks on the painted face), then the quickview, then run 4-7.

Licences: MakeHuman base mesh, targets, eyes, teeth, tongue = CC0 1.0 (file headers + makehuman repo LICENSE.md); MPFB2 code
GPL-3 and MakeHuman code AGPL are tools only. Faceit, MediaPipe (Apache-2.0) are tools. Outputs carry no third-party licence
beyond CC0 (credit MakeHuman anyway, docs/credits_models.md).

## QA helpers (no GPU lock)
- `tools/quickview.py OUT.png fit/Head_V.npy Head_F.json [--box cx cz half]` (env `QV_YAWS=0,35,90`): z-buffer smooth-shaded
  preview of the fitted head straight after `s03_fit.py`. Use it before spending a lock run: folds, surfaced mouth bag and
  teeth poke-through all show here.
- `tools/distmap.py WD CFG OUT.png`: front view coloured by distance to the target (red) and snap weight (green).

## Fit safeguards (s03) learned on Jade
- Only verts visible on the MakeHuman rest mesh may snap (`REST_VIS`); hidden ones (mouth bag, inner lips, nostrils) follow
  the skin by inverse-distance displacement and are pushed `interior_clear` behind it. Without this the mouth bag surfaced
  as a crescent patch on the cheek.
- Teeth/tongue: scale + translate only (no rotation), then shrunk/pushed until nothing is in front of the skin.
- `symmetry_fill`: where the target is missing on one side (cheek under a hair lock), mirror the snapped side.
