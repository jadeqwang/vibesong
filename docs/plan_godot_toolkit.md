# Plan: reusable Godot music-video toolkit + look test

Written 2026-11-27 for a future session. Jade's decision: **Godot** (open source, lean) becomes the long-term platform
for video-game-style music videos. DECIDED 2026-11-27: the FIRST HALF is rebuilt in Godot
BEFORE the second half is started (continuity: one engine, one cast, one look for the whole video), then the second half
moves to Godot act by act. Goal beyond this video: **scalable, reusable tooling and processes, so no one
re-invents game-engine logic per project and Jade stops spotting glitches by eye** (memory: reusable-game-engine-tooling).

Read first: docs/handoff_2026-11-27_engine_v6.md (current state), engine/checkpoints/bakeoff_godot.md (how the Godot
test was built), bakeoff/qa/README.md.

## Principles
1. **Use, don't write.** Before building any system, look for a Godot built-in, an addon, or a maintained library
   (Jolt physics is built in; SkeletonModifier3D / TwoBoneIK3D / SpringBoneSimulator3D; AnimationTree; GPUParticles;
   Movie Maker). Write custom code only for what's truly ours (music timing, instrument playing, the look).
2. **Data, not code, per project.** A new video = a project folder of data (song, beat map, cast configs, shot list,
   motion picks) on top of the toolkit. No toolkit edits for project-specific tweaks.
3. **Every glitch Jade spots becomes a QA check once.** A render isn't sent for review until QA passes or the
   failures are listed on the page.
4. **Engine-neutral where cheap.** Assets are glTF; motion is glTF/BVH; QA reads the bakeoff-pose-v1 dump format, so it
   judges Godot and the old engine alike.
5. **Checkpoint everything** (engine/checkpoints-style md per unit), local review pages only, never publish.

## Repo layout (new, separate from vibesong)
`~/Documents/playthru/` — NAME DECIDED 2026-11-27: **playthru**, repo https://github.com/jadeqwang/playthru (mvkit below = playthru). **PUBLIC GitHub repo** (Jade OK'd 2026-11-27). vibesong stays separate and is its first consumer.
Public-repo rules:
- NO project assets in the toolkit repo: no cast meshes/textures of real people (Jade, Max, Charlie), no reference
  photos, no song audio, no renders. Example/test content must be our own synthetic or CC0 material.
- NO secrets: fal/Cloudflare keys stay in ~/.config (never in code, configs or logs); add a secret scan to CI/pre-commit.
- Third-party data: ship DOWNLOADER scripts + catalog (source URL, licence, credit line), not the data itself,
  unless the licence clearly allows redistribution (CC0 / CC BY with attribution file).
- Pick a licence for the toolkit (suggest MIT, same as Godot) and add NOTICE/attribution files.
```
mvkit/
  cast/        image/scan -> rigged glTF character pipeline (Blender headless)
  motion/      mocap library + retarget + beat-fit tools
  godot/       Godot addon (addons/mvkit/): character kit, music timeline, cameras, render, look
  qa/          pose-dump format + all checks + report/compare
  review/      local A/B page generator (abswitch.js), stills/sheets, close-up tools
  templates/   new-project skeleton (song, beats, cast cfg, shots, motion picks)
  docs/        how-to per module, licence/credit ledger
```
Disk: ~55 GB free on / (94% full). Keep raw downloads outside git; mocap library < 5 GB. Jade's new drive (not yet
installed) would help.

## Phase 0: Look test (do FIRST, ~1-2 agent-days, $0) — go/no-go for porting
Question: can Godot reproduce our voxel world's look closely enough that Jade can't pick the engine?
- Source of truth: engine/src/{look.js, post.js, materials.js, voxel.js, env.js} (~1.3k lines) + scene colour script;
  the 81.4-86.38 shot (show + trio cams) rendered by engine --gltf v6 (or v5 --strap v2).
- Build in Godot: export the same voxel world geometry for that shot (glTF from the engine's scene, or regenerate from
  the same voxel data), match camera (same json), lights, materials (voxel jitter / edge darkening), fog, tonemapping,
  colour script, bloom, motion blur (Godot has none built in for Movie Maker: accumulate sub-frames, which our engine
  already does), pixel/post passes.
- Measure: side-by-side stills at 6 times + per-frame image metrics (SSIM / colour histogram / ΔE on matched frames),
  and a blind A/B on a local page (abswitch, randomised labels) for Jade.
- Outcomes: (a) close match -> proceed; (b) close except X -> list the gap and its cost; (c) can't match -> options:
  new art direction for half 2, or composite Godot characters over engine-rendered world (keep both pipelines).
- Checkpoint: engine/checkpoints/godot_look_test.md; page docs/pages/godot_look_local/.

## Phase 1: Toolkit extraction (mostly moving + generalising what exists)
Existing pieces to lift (vibesong paths):
| Module | From | Generalise |
|---|---|---|
| cast/ | bakeoff/common/tools: prep.py (weld+decimate), rig.py (+ fill_cuts, wings, hatless/hair variants), hair_hatless.py, texfix_jade.py, verify_glb.py, contact.py, cfg/*.json | per-character cfg only; no hero names in code; hair/garment variants as data |
| motion/ | bakeoff/common/tools: retarget.py, bake_anims.sh, timemap.py; engine/out/dev/walk_weight/scripts (bvh2npz, amc2npz, retarget_ww, gait.py, make_take.py) | a mocap LIBRARY: catalog.json with clip, source, licence, credit line, tags (walk/slow/strum…), pace (steps/min) |
| godot/ | bakeoff/godot/scripts: hero.gd, guitar_natural.gd, dumper.gd, main.gd; render.sh, qa.sh, shots.sh | split into addon nodes (below) |
| qa/ | bakeoff/qa: check.py, posefmt.py, guitar_qa.py, arm_posture.py, mesh_qa.py, strap rows; walk_weight gait/footslide | plugin checks with thresholds in one calibrated config; recalibrate feet-slide (heel-toe roll) |
| review/ | docs/pages/_lib/abswitch.js, make_page.py variants, closeup tools | one generator with "add version" (no more ad-hoc page_patch.py scripts) |

## Phase 2: Godot addon (`addons/mvkit/`) — replace homebrew with built-ins
- **MVCharacter**: loads cast glTF; AnimationTree with motion-library clips; foot IK + ground contact (TwoBoneIK3D /
  SkeletonModifier3D); SpringBoneSimulator3D for hair/hems; Jolt soft bodies or cloth for straps, jacket hems, loose pants
  (evaluate quality vs spring chains); root motion follows a path WITHOUT skating (stride/time scaling, as v4 did).
- **Instrument / prop holding** (one generic component): strap hang solved vs the torso, palm-aimed arm IK plus hand
  rotation, elbow poles plus clearance, finger poses (chord library), strum driver; configured per instrument
  (guitar/acoustic/mic/bass) as data. Port from guitar_natural.gd + cast_gltf_guitar3.js + cast_gltf_strap.js.
- **Props physics**: Jolt rigid bodies for thrown/dropped things (Charlie's hat: physical throw + catch with IK
  hand-off) instead of scripted paths.
- **MusicTimeline**: song audio + beat/bar map (from our timemap) drives AnimationPlayer tracks, cues, camera cuts;
  everything addressed in song seconds/bars.
- **Shots/cameras**: camera rigs (dolly/orbit/handheld noise) keyed from a shot-list json.
- **Render**: headless Movie Maker at fixed fps, sub-frame motion blur, 540p review / 1080p master presets; deterministic.
- **Dumper**: post-IK pose + skinned surface samples to bakeoff-pose-v1 for QA (lesson: v1/v2 dumps were pre-IK).
- **Look**: the shader/post stack from Phase 0 as a reusable "voxel look" preset; other looks pluggable.

## Phase 3: QA as a gate
- One command: `mvkit qa <render>` -> report md + json + failures embedded on the review page.
- Catalogue: pops, joint angles, self/pair penetration, ground contact/skating, gait (cadence, knee at heel strike,
  pelvis bob phase), landing/gravity, guitar grips/penetration, arm ergonomics, mechanical-motion, mesh
  holes/strands, strap gap/jitter, prop support (nothing floats: physics-at-rest check), hair/cap clipping.
- Each new Jade note -> new check + threshold calibrated on real reference (as done with 8 real guitarists / CMU walks).


**SCOPE CHANGE (Jade 2026-11-28): everything BEFORE THE TURN (drop 1, 1:20.81 = 80.81 s: the 2D pixel-platformer acts) is
NOT ported. It stays the current engine render. Only the 3D world from the turn onwards moves to Godot.** So Phase 4 below
shrinks to the 3D part of half 1 (the turn itself + 81.4–86.38, already in Godot). The pixel/2D look is not needed in Godot
for vibesong. OPEN: how the turn (80.81–81.4 camera whip, ortho -> perspective, 6 px -> 1 px melt) bridges the two
pipelines: render it in Godot from the turn's first frame, or cut/crossfade engine -> Godot at a matched frame.

## Phase 4: Rebuild vibesong FIRST half in Godot (SEE SCOPE CHANGE ABOVE: 3D part only) (after Phase 0 go, before any second-half work)
- Acts I-II (+ act III up to the half seam) from engine/src/scenes/act1, act2, act3; the approved first-half render
  (latest half1 review cut, docs/pages/half1_r11_local/) is the reference to match shot by shot: staging, timing,
  camera, look, sprites/pixel passes, PixelLab art.
- The 2D/pixel-art parts may be best as Godot 2D/texture layers or kept as rendered video plates composited in Godot;
  decide per scene in Phase 0/early Phase 4 and record it.
- Same gate per act: QA green + Jade A/B (old engine vs Godot) on a local page.
- This is also the toolkit's first real stress test: every first-half need that the toolkit can't meet = toolkit work.

## Phase 5: Port vibesong second half
- Order: the 81.4-86.38 shot (already in Godot) -> rest of act3 -> act4 -> act5. Per act: the engine render is the
  reference; match staging/timing; QA green; Jade A/B on a local page; then next act.
- Estimate: earlier 30-55 agent-days for the second half alone; the first-half rebuild adds to that; Phases 1-3 are
  reusable and partly overlap both.

## Phase 6: Second-project dry run
Prove reuse: start a tiny dummy project from templates/ (new song snippet, 1 character, 1 shot) without editing toolkit
code. Anything that needed a toolkit edit = a generalisation bug; fix it.

## Credits (Jade 2026-11-27)
Godot gets credited on the final credits screen, the same way the models that worked on the video are credited
(see docs/credits.md, docs/credits_models.md; credits are handwritten in the last-screen sketchbook spread). Also credit
data that requires it (100STYLE: "100STYLE dataset – Ian Mason (CC BY 4.0)"; CMU mocap if used) and keep the toolkit's
catalog the single source for licences + credit lines, so credits are generated at picture lock, not remembered.

## Decisions / open questions
- DECIDED: Godot; public GitHub repo; rebuild half 1 in Godot before half 2; credit Godot on the final screen.
- DECIDED: name `playthru` (github.com/jadeqwang/playthru).
- OPEN: toolkit licence (suggest MIT); exact credits wording (Jade's).
- Unreal/Unity: shelved.

## Suggested first session
1. Run Phase 0 (look test) as one agent. Pick the look-test shot from the FIRST half too (one 3D voxel shot + one
   pixel/2D-heavy shot), since half 1 is ported first. In parallel, one agent scaffolds the toolkit repo (public-repo
   rules above) and moves qa/ + review/ (lowest risk, immediately useful to both engines).
2. Jade reviews the blind A/B; go/no-go.
3. Then cast/ + motion/ extraction, then the Godot addon, then Phase 4 (half 1 rebuild).
