# face_quality_r1: face-quality research unit ($0, no commits). Started 2026-12-03.
Scratch: bakeoff/face_r1/ (big outputs gitignored). Deliverable docs/face_quality_r1.md + docs/pages/face_quality_local/.
## Log
- read README, memory (character rules, 3d-face-direction), cast_fix_mc2, models_r7 face notes.
- tools bakeoff/face_r1/tools/{diag.py (lit/albedo/wire close-ups + stats), uvdump.py, uvsheet.py}. Copies jade_src.glb / jade_down_src.glb.
- FINDINGS (CPU stats): head = 9.3k verts / 10.5k tris triangle soup (edge p5 1.2 mm, p50 3.8, p95 10.3, max 30 mm), 0 shape keys,
  one body mesh (eyes/brows/lashes are texture only; no eyeball meshes), head split into 480 UV charts (357 under 20 tris);
  face-front texels = 0.75 % of the 4096 atlas = ~355 px square scattered over the atlas; both eye regions ~227 px square.
  out/jade_atlas_faceuv.png shows it.
- MPFB 2.0.18 local: CC0 expression unit targets (asian set: eye closure/slit, brows up/down/inner, mouth open/pursing/corner-puller...)
  installed; ARKit faceunits01 + visemes packs NOT installed (free CC0 download from static.makehumancommunity.org asset packs);
  system assets (eyes high/low-poly, eyebrows, eyelashes) installed.
- web research (sonnet sub-agent): VRoid Win/Mac only (CrossOver/Proton), godot-vrm fork maintained; no CC0 anime head with keys;
  Faceit $78 etc paid; Godot glTF morph targets work (gotchas: AnimationPlayer overrides code, omni shadow no update).
- diag GPU renders queued behind flock (Godot renders running).
- GPU lock queue had 11 waiters (Godot renders) -> diag switched to CPU Cycles (device CPU, 24 spp; no GPU use). Old EEVEE job killed.
- proto_build.py (route-1 prototype: MPFB CC0 head cute-ified + eyes/brows/lashes + CC0 expression units, fitted to Jade's head,
  her face skin cut from a copy) written; first run failed at landmark detection (hair locks in front of the face counted as
  "dark eye texels") -> fixing with a frontmost-face z-buffer. splat_front.png: chin z~1.385, hairline ~1.50, face half-width ~0.045.
- diag renders done (CPU Cycles): out/row_{lit,albedo,wire}.png. Landmarks (albedo front, by hand): eyes x -0.0301/+0.0436 z 1.4278
  (nose midline x 0.0067), eye w 3.2 cm h 1.7 cm; chin z ~1.348. Albedo shows baked speculars in the eyes, lock shadow smudge on the cheek,
  repaint blotches under brows, "tear" drips at inner lower lids, blurred lips; side view: eyes are paint on a flat plane.
- proto A (proto_a.blend, out/pa_*): mechanics work (blink closes lids + lashes follow via Surface Deform; mouth opens) but LOOK = uncanny:
  per-axis fit to anime eye spacing blew the realistic MH face up (sx 1.36), skin washed white (sRGB texel used as linear), fluffy
  realistic lashes/red-brown eyes/fat lips; live shrinkwrap targeted the face-deleted copy -> grabbed hair. -> proto B fixes all.
- proto B (proto_b.blend, cfg_b.json): global fit by FACE WIDTH (half 0.056, sx 0.83) + eye-chin (sz 0.99), then local cosine-falloff
  warp moving/enlarging (k 1.25) MH eye regions + rigid eyeballs onto Jade's eye centres; lashes removed; anime iris texture
  (anime_eye.png drawn over the CC0 MH eye UV layout); sRGB->linear skin; intact hidden wrap target; mouth bag. Liner found 0 boundary
  verts (MH eye holes not open after helper delete) -> next: liner = lid faces within ~1.5 mm of the eyeball.
- docs/pages/face_quality_local/media/diag_*_r1.jpg written (crop sheet, lit/albedo/wire rows, atlas).
- proto B render (out/row_pb*.png): WORSE: anime eye spacing on a realistic template needs a real landmark solve (holes moved,
  eyeballs/eye texture not), nose collapsed, lips still realistic. Lesson for the doc: a realistic CC0 template fights anime
  proportions; MPFB is useful for its CC0 expression/viseme deltas + eye/teeth parts, not as the face shape. Stop iterating it.
- NEXT (cheap proto C = in-place upgrade): keep Jade's approved head mesh + painted lash line/brows, cut the painted eye opening,
  put procedural anime eyeballs behind it (gaze), skin-colour lid shells for blink. tools/proto_eyes.py.
- proto C/D (tools/proto_eyes.py, cfg_c.json -> out/pd_*): KEEP her mesh/brows/painted lash line; exact elliptic opening as an alpha
  mask in the face material; procedural anime eyeball (oval dark iris, 2 catch-lights, coat) 1.3*R behind the surface, x-stretch 1.28;
  upper-lid skin shell rotated about the ball centre for blink (-75 open, -25 half, +20 shut), lash rim. Reads as Jade with real eyes;
  defects: lid dome bulges when shut, a dark gap at the near eye in 3/4 (mask vs ball depth), tear drips/lock shadow still in texture.
- turntables running: tools/turn.py (+-55 deg swing, eyes follow camera, one blink) -> out/turn_cur, out/turn_pd.
- writing docs/face_quality_r1.md + page.
- doc docs/face_quality_r1.md written (diagnosis, P1/P2 prototypes, ranked routes A-F, rec A).
- page docs/pages/face_quality_local (2 open cards: route, scope) via tools/make_page.py; turntables v1 wide; re-rendering closer (DIST 0.34) -> turn_*2.
- .gitignore: added /bakeoff/face_r1/{*.glb,out/,_dl/,*.blend,*.blend1}. Untracked deliverables: docs/face_quality_r1.md,
  docs/pages/face_quality_local/ (jpg media; mp4s gitignored hard links to bakeoff/face_r1/out/turn_*.mp4), bakeoff/face_r1/tools,
  cfg_*.json, anime_eye.png (from the CC0 MakeHuman eye texture).
- closer turntables (DIST 0.34) encoded -> page media turn_{cur,pd}_face-r1-2026-12-03.mp4 (hard links to out/turn_*2.mp4). DONE.
