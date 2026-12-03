# Face quality r1: why the glTF faces look "made from a drawing", and routes to a clean game-character face

2026-12-03, face-quality research unit. Spent $0. Nothing is committed and no character .glb was changed: all work is on copies
in `bakeoff/face_r1/`. Review page: `docs/pages/face_quality_local/index.html`. Log: `engine/checkpoints/face_quality_r1.md`.

Jade's note: "eyes are good enough for now, but maybe have an agent think about how it could be made better (more like a video
game character that was made in a 3d modeler with fewer artifacts from being made from a drawing)." She also noted that the glTF
faces have no facial acting, which the singing shots need.

## 1. How the current models were made

`bakeoff/common/characters/README.txt`, `docs/handoff_2026-11-26_bakeoff.md`, `engine/checkpoints/models_r7.md`, memory notes.

- **Source:** Hunyuan3D v3.1 Pro image-to-3D on fal.ai, from the paper drawings (Jade: `gen3d/raw/jp_mv/hy31_mv4j_s7`) or from
  nano-banana A-pose edits of the r10 renders (Max and Charlie). The output is one fused mesh (body, clothes, hair and face in a
  single surface) with one 4096 px texture. The model paints the texture from the input images, so their lighting is painted in too.
- **Then:** `prep.py` decimates to 120k triangles. `rig.py` builds a Mixamo skeleton with heat weights. `texfix_jade.py`
  repaints the canon details (eye whites, brows, a hair strand). `fill_cuts.py` patches the holes. `hand_graft.py` (cast-fix
  mc2) grafts CC0 MakeHuman hands. The same pass fixed the eyes: the hair-lock springs had been dragging the eye corners, so it
  re-weighted them to the head, Taubin-smoothed the jagged lash shards, and padded the texture.
- **Face:** the face has no parts of its own. Eyes, lids, lashes, brows and lips are all paint on the one skin surface. Both
  `jade.glb` and `jade_down.glb` have **0 shape keys and no face bones**: only Head plus the hair springs. The approved face
  shape is the raw Hunyuan one. Jade's r9d rule: lock the face geometry and change only paint and props.

## 2. Diagnosis

Measured on copies of `jade.glb` and `jade_down.glb` with `bakeoff/face_r1/tools/diag.py`, `uvdump.py` and `uvsheet.py`. The
renders use CPU Cycles, so no GPU was used.

| what | measured | what it causes on screen |
|---|---|---|
| Geometry | The head is 9.3k vertices and 10.5k triangles of uneven "triangle soup" (decimated scan). Edge length: 5th percentile 1.2 mm, median 3.8 mm, 95th percentile 10.3 mm, max 30 mm. There are no edge loops round the eyes or mouth. | Shading on the cheeks and nose is lumpy. Nothing can deform cleanly, so a mouth or blink shape on this mesh tears or bends the wrong triangles. |
| Eyes | Paint on the cheek surface. There is no eyeball, no socket and no lid. | No gaze and no blink. In 3/4 view the far eye is smeared round the curve of the face (crop 5). Jade called painted-on cartoon eyes uncanny in r9b; these are the drawing's eyes, baked in. |
| Baked lighting in the albedo | The albedo-only render (crop 1) shows white highlights in the irises painted into the texture. A hair-lock shadow is painted on the left cheek (crop 3). There are dark "tear" drips under the inner corners. | The highlights stay put while the head turns, and the shadow stays when the lock swings away. This is the "made from a drawing" look. |
| Texture layout | The face front gets **0.75 % of the 4096 atlas, about 355 px square**, split over many small islands across the atlas (atlas image). Both eye regions together get about 227 px square. The head has 480 UV islands, and 357 of them are under 20 triangles. | Detail is soft at close range: about 1 px per mm on the mouth (crop 6). Island edges bleed into each other when the texture is shrunk for distance (the specks cast-fix padded over). The face cannot be repainted by hand in this layout. |
| Repaint patches | There are blotches and stray brush strokes round the brows and the forehead patch (crop 2). These come from the texfix pass and the generator. | They read as dirty skin up close. |
| Face rig | 0 shape keys and no jaw, eye or lid bones. | No facial acting. Singing shots can only use head and body motion. |

Max and Charlie come from the same Hunyuan, prep and rig pipeline, so they have the same six problems. Their faces are new
generations from the r10 renders.

Media: `docs/pages/face_quality_local/media/diag_crops_r1.jpg`, `diag_{lit,albedo,wire}_r1.jpg` (front, 3/4 and side) and
`diag_atlas_r1.jpg` (face triangles outlined in red on the atlas).

## 3. Prototypes ($0, CPU, copies only)

**P1: wrap a CC0 MakeHuman head onto hers (MPFB 2.0.18, offline).** Scripts: `tools/proto_build.py`, `cfg_b.json`. The
MakeHuman base head was first made cuter with its own morph targets: bigger eyes, younger rounder head, smaller nose and
mouth. It then got the CC0 eyeballs and brows and 12 CC0 expression shape keys from the installed `expression/units/asian`
set: blink, mouth open, purse, smile and brows. Finally it was fitted to Jade's landmarks and pulled onto her cheeks and jaw.

- **The mechanics work.** The blink closes the lids, the lashes follow through a Surface Deform, and the mouth opens
  (`proto_mpfb_expr_r1.jpg`).
- **The look fails.** MakeHuman is a realistic base: realistic eye spacing, sockets, nose and lips. Her anime proportions
  (wide-set big eyes, small lower face) are far outside its range. A per-axis fit blew the face up (P1a). A global fit plus a
  local eye warp collapsed the nose and left the eyes out of their sockets (P1b). Making it cute would mean sculpting nearly
  every feature, and the result would be her face in name only.
- **Lesson:** MakeHuman/MPFB is worth using as a **parts library**: CC0 eyeballs, teeth and tongue meshes, plus expression and
  viseme shape-key deltas as a reference. It should not be the face shape.

**P2: in-place game-eye upgrade (recommended route, first step).** Scripts: `tools/proto_eyes.py`, `cfg_c.json` (approved shape
locked). The approved head mesh, brows, painted lash line and mouth stay. Changes:

- Each painted eye gets an exact elliptical opening inside the lash line.
- A separate eyeball sits behind each opening, with a code-drawn anime iris: tall dark oval iris and two catch-lights that move
  with the eye.
- A skin-coloured upper-lid shell rolls down over the ball, the usual game-eye setup.

Result (`proto_eyes_row_r1.jpg`, `proto_eyes_expr_r1.jpg`): it still reads as the approved Jade face, but the eyes now have
depth, sit in the head, look around and blink (neutral, half-lid, blink, look left, look up). A turntable shows the eyes
following the camera with one blink (`turn_*_r1.mp4` on the page).

Known prototype defects, all fixed in the real build:
- The shut lid bulges a little.
- In 3/4 view the near eye shows a dark gap between the opening and the ball. The opening is only a shader mask here; the real
  build cuts actual lid geometry.
- The baked tear drips and cheek shadow are still in the texture (route A step 1 cleans them).
- The iris is code-drawn. The real one would be painted to match the approved paper face (`assets/sheets/v11`).

## 4. Routes, ranked

Agent-days are for one agent. "Carries" means it works for Max and Charlie with the same tool, and reusable code can live in
`~/Documents/playthru` (public: generic code only, no cast assets or names).

| # | route | look | likeness risk | effort | cost | carries / reusable |
|---|---|---|---|---|---|---|
| **A** | **Game-eye + clean-face upgrade in place** (P2 grown up). Keep the approved mesh. Step 1: give the face its own 2048 px UV island and re-project the texture onto it; take out the baked shine, shadow, tear drips and blotches (code, or gpt-image inpainting through Codex of the model's own face render, which is a drawing, not a photo); smooth the face topology locally. Step 2: real eyes. Cut the lids into the mesh, add eyeballs with an iris painted to the approved drawing, upper and lower lid shape keys, and gaze bones. Step 3: mouth. Cut the lip line, add a mouth bag and teeth (MakeHuman CC0 parts), a jaw bone and about 8 shape keys: visemes A, I, U, E, O, plus closed M, smile and frown. Then Godot wiring: named blend shapes and a viseme track from the vocal stem. | The same Jade, cleaner. Eyes have depth and catch-lights; the face can blink, look and sing. Still painterly skin. | **Low.** The face shape is locked (r9d rule); only the eyes and mouth become 3D. | 4-5 days (eyes 1.5, texture 1, mouth 1.5, Godot 0.5-1) | $0 | Yes: tool + per-character config (`playthru/cast/face_rig.py`); Max and Charlie +1.5 days each |
| B | **Retopologised game head.** A clean quad head over the approved shape: loops round the eyes and mouth, its own UVs, a hand-painted or toon texture, separate eyes, and the full set of 52 ARKit-style shape keys. Uses an **anime-proportioned template** (built once, then shrink-wrapped to each head); the realistic MakeHuman template does not fit (P1). | Closest to "made in a 3D modeler" (VRoid or Genshin-like): very clean, best acting. | Medium. Replacing the geometry risks face-shape drift (Jade's r9d warning), so it has to be locked to the approved shape and drawings. | 8-12 days for template + wrap tool + Jade; +2-3 per character | $0 (paid Faceit about $78 could speed up the shape keys; ask first) | Best long-term reuse: one template and its shape keys serve every future character |
| C | **Toon shading + flipbook face.** Keep the geometry; a cel/rim toon material hides the scan bumps. Eyes and mouth become decal frames on a clean face UV, painted from the approved paper expression sheet (`assets/sheets/v11/paper_expr_jade_v11.png`), and swapped by a Godot shader for blinks, visemes and emotions. | 2D anime, matches the paper cutscenes. Profile and 3/4 views stay flat. | Medium. r9b showed painted-on eyes on a 3D face can read uncanny; decals from the approved drawings lower that risk. | 3 days | $0 | Yes (generic shader + atlas tool); paper sheets exist for all three |
| D | **MakeHuman/MPFB base head sculpted to her likeness** | Realistic → uncanny (P1) | High | 8+ days | $0 | Parts only (see P1) |
| E | **VRoid Studio** (anime-native, built-in blink and viseme shapes, VRM → godot-vrm) | Generic VRoid anime look; may clash with Max and Charlie's painterly style | High, and a person has to sculpt it with sliders | about 1 day of Jade's time per character | free | Windows/Mac GUI only (Linux via CrossOver/Proton), so agents cannot drive it; no reusable tooling |
| F | **Paid image-to-3D with quad remesh or rigging** (Tripo, Meshy, Rodin) | Cleaner mesh, but eyes are still paint, with no face rig | High (new generation, likeness drift) | 2 days | about $20 a month subscription | No |

**Recommendation: A now. Decide on B after a singing shot.** A fixes the two things Jade noticed, painted-on eyes and no
facial acting, without touching the approved face shape, and it uses the same tool for Max and Charlie. Its blend-shape and bone
names (`eyeBlink_L/R`, `eyeLook*`, `jawOpen`, `viseme_*`; ARKit-style names) should match what B would produce. B can then
replace the head later without changing the Godot wiring.

## 5. Notes for whoever builds it

- **Godot:** named glTF morph targets import as blend shapes, which can be driven by `set_blend_shape_value` or AnimationPlayer
  tracks. Gotchas: an AnimationPlayer track overrides values set from code, OmniLight shadows don't update on blend-shape
  changes, and there are reports of odd normals and VRAM cost with many shapes. Test early with the real head.
- **Free CC0 assets on this machine:** MPFB 2.0.18 with the MakeHuman system assets (eyeballs, teeth, tongue, brows, lashes) and
  the expression-unit targets. The ARKit `faceunits01` and visemes packs are free CC0 downloads from
  static.makehumancommunity.org, but are not installed.
- Only drawings or the model's own renders may go to image models. Never photos.
- Jade's taste (memory): a cute cartoon face (soft cheeks, big crisp eyes, small features, no sunken sockets), not a skull.
  Judge every candidate on that, at 2-4x crops.
