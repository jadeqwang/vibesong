# strap_fix: Max/Charlie guitar straps floating above shoulders (engine --gltf v4, page eg6), 2026-11-27
Brief: measure strap-to-skin gap, fix strap to lie on the skinned surface (3-5 mm), QA check in bakeoff/qa/guitar_qa.py, render new
version on docs/pages/bakeoff_engine_local/ (keep old). Jacket agent works concurrently on jade.glb + same page (re-read before edit).
No publish/commit, $0. Work dir engine/out/dev/strap_fix/.
## Log
- start: strap = cast_gltf_guitar.js strap(H,T) (shared v2/v3/v4): Catmull-Rom through guide points built from JOINTS:
  shoulder point = lerp(LeftShoulder, LeftArm, .55) + 7 cm torso-up (fixed offset!), front/back points from torsoDims (97th pct
  chest depth at Spine2 height over the clip) + c=2 cm offset; ribbon 5 cm wide oriented radially from the spine axis. No surface contact.
- impl: cast_gltf_strap.js (new) + hook in cast_gltf_guitar.js strap() (backup out/dev/strap_fix/*.pre_strap.bak), render.js --strap passthrough, dump_gltf.mjs strap capture (props.guitar_<id>.strap {t,rows,pos,gap}). First still t1 OK on shoulder.
- QA added: bakeoff/qa/guitar_qa.py _strap_rows (strap_shoulder_gap_m, strap_rest_gap_m, strap_pen_m; backup out/dev/strap_fix/guitar_qa.py.pre_strap.bak).
  Run: GV=v4 tools/gltf_cast/qa3.sh <tag> "&strap=v2" -> out/dev/guitar_nat/qa/<tag>.md
- MEASURED before (sf0 = v4 old strap): shoulder gap median 3.9 cm Max / 3.7 Charlie (100% frames FAIL), upper-back 4.0/3.4 cm,
  and the back guide points run INSIDE the body: penetration 11.7 / 6.7 cm (invisible strap on the back from behind).
  after sf1 (strap=v2 first pass): shoulder 4 mm, back 4 mm, pen Max worst 5 mm (2 frames), Charlie edges into left upper arm (front
  span) up to 3.2 cm @84.97 -> fixing. Strap colour -> tan 0x9a7a52 (reference photos; dark brown was invisible on Charlie's T-shirt).
- iterations: taut-string relaxation alone tunnelled / followed odd guides; ROOT of hidden-back strap = bodies are unevenly decimated
  (Max's back: few vertices, cm-size triangles) -> vertex-only surface had holes. NOW: surface = triangle samples (area-uniform, 6 mm) +
  vertices, CPU-skinned via their triangle; path BY CONSTRUCTION: shoulder arc (rays in the sagittal plane x = 40% clavicle->shoulder joint,
  phi -40..165 deg, ray range 0-22 cm), back helix round the torso axis to the right flank (geodesic of a cylinder), tangent exits to the
  buttons, light smoothing + push-out (OFF 4 mm); ribbon rows lifted rigidly (no zigzag). Arms excluded from the surface (fretting arm twisted
  the front span). Debug: &strapdbg=1 (strap drawn through everything). Quick look: out/dev/strap_fix/scripts/quick.sh <dir> <times>.
- 15:47 coordinator: page now eg7 (v5 = v4 + Jade jacket wings, button via out/dev/jade_wings/page_patch.py). Final = --gltf v5 --strap v2. Killed 7 orphan render.js --serve (15:35, closeup ports; likely from my quick.sh t5).
- sf6 (v5+strap v2, final code): shoulder gap Max 6 mm / Charlie 4 mm, rest gap 9 / 4 mm, pen Max WARN (isolated samples at the untucked shirt hem, right flank) / Charlie 0. Before (sf5 = v5 old strap, NEAR-capped): shoulder 41/38 mm, rest 44/35 mm. Rendering sv1 + shoulder vids.
- page assets in out/dev/strap_fix/page/ (strap_ba_*.jpg, qa_table.html), sv/*_{before,after}.mp4; page patch script out/dev/strap_fix/page_patch.py (waiting for render sv1).
## DONE (2026-11-27 ~16:10)
- Renders: engine/out/dev/engine_gltf/clips/{show,trio}_sv1.mp4 (GV=v5 render.sh sv1 "--strap v2" "&strap=v2"); shoulder close-ups
  out/dev/strap_fix/sv/{max,charlie}_{before,after}.mp4 (scripts/shouldervid.sh); stills st_fin_{before,after}/, sheets page/strap_ba_*.jpg.
- QA final: out/dev/guitar_nat/qa/sf6.md (after) vs sf5.md (before, v5). Page docs/pages/bakeoff_engine_local/ VER 2026-11-27eg9 via
  out/dev/strap_fix/page_patch.py (new default button egltf6 "engine + glTF v5 + strap fix"; section with QA table, B-switch shoulder videos,
  stills). pagecheck: 34 videos ready, images OK, no errors. Old strap = default without --strap (all older versions reproducible).
- Godot port: skipped (optional). Nothing committed/published, $0.
