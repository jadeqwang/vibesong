# walk_mocapB: automatic mocap from walkref_r12 video refs -> r10 heroes' walk-dance 81.4-86.4 (`--walk mocapB`), 2026-11-25

Brief (coordinator, task b): video-to-SMPL (GVHMR first) on refs F (Jade side), E (trio, 0-3.3 s), C (trio spin) -> SMPL -> mocap_extract
SMPL-H map -> our rig. Clean-up: foot lock, de-jitter, retime to beat, feet under hips. Flag `--walk mocapB` on top of `--pants v1`.
Don't touch agent (a) `--walk keyA` files. Defaults / `--cast r10` / `--cast r10 --pants v1` bit-identical. fal fallback cap $3. No commits/artifacts.
Work dir: engine/out/dev/mocap_r12/ (venv + dl/ downloads + work/). Page docs/pages/walk_mocapB_local/index.html (LOCAL).

## Log
- 18:05 GPU RTX 3090 24 GB (1.1 GB used), disk 99 GB free, uv present, no nvcc, no SMPL body models on disk.
- 18:12 GVHMR chosen. Clone dl/GVHMR (github zju3dv), venv mocap_r12/venv (uv, py3.10, torch 2.3.0+cu121, pytorch3d 0.7.6 wheel; chumpy /
  cython_bbox / jupyter dropped). Checkpoints from HF camenduru/GVHMR mirror -> dl/ckpt/{gvhmr,yolo,vitpose,hmr2} (no dpvo: static cam).
  NO SMPL/SMPL-X body-model files (licence-gated): work/run_gvhmr.py stubs the SMPL-X skeleton (EnDecoder only needs parents +
  get_skeleton) with a fixed neutral rest skeleton from our HY-Motion SMPL-H glb (work/rest22.json, dump_rest.mjs). Betas ignored.
  Run dir mocap_r12/run (inputs/checkpoints symlink). Driver tracks ALL people (YOLO ids) -> smpl_<id>.pt per track.
  work/post_smpl.py: quat-smoothed FK -> take_<id>.json (P/Q 22 joints, contacts = GVHMR static logits | low+slow) + overlay.mp4.
- 18:20 code (all new unless noted): tools/motion/mocapB_extract.mjs (config -> assets/mocap/mocapB/mocapB_rig.json: one-shot body
  clips + per-frame traj [x,z,h] + strikes; facing yaw + pelvis ground track taken out of the pose), src/core/motion/mocapB.js
  (WALK_MB ?walk=mocapB; track VIEW over the v44/v48 MotionTrack from go-0.25 s: beat-warped take time (strikes snapped to beats,
  monotone cubic, rate 0.6-1.7), traj rotated onto the v44 path travel, take contacts -> foot locks; layers: groove/twirl dropped,
  Max chord hold on arms). turn.js: 4 gated lines (import, mocapBSetup after MO, mocapBLayers after WL, `!MO.mocapB &&` on air).
  Pre-edit copy out/dev/mocap_r12/turn.pre.js (taken AFTER agent (a)'s keyA hooks). render.js already passes --walk.
- 18:35 GVHMR ran on F (1 track), E (3), C (3); ~10 s per clip on the 3090. STATIC=1 (static-cam post-process) killed F's travel
  (the Seedance camera tracks her): rerun with STATIC=0 (zero cam rotation, travel from the network + planted-foot post-process):
  F travel 2.4 m / 5 s. Static runs kept in mocap_r12/takes_static/. Overlays (skeleton on the clip) takes/{F,E,C}/overlay.mp4 +
  overlay_grid.jpg: fits well on all 7 tracks, including C's group spin (no ID swaps). Tracks: F 1 = Jade; E 1 Jade, 3 Charlie,
  2 Max; C 1 girl, 2 cap guy (Charlie), 3 striped (Max).
- post_smpl: local floor (rolling 1 s min of the lowest foot point, smoothed) because the global height drifts ~8 cm after F's jump.
- Mapping v1 (work/mb_config.json): Jade = F t1 0-5 s, Charlie = C t2 0-5, Max = C t3 0-5 (both do C's group spin). E unused so far
  (in-place stepping, ~0.1-0.35 m travel; C has the spin). Extract: node tools/motion/mocapB_extract.mjs out/dev/mocap_r12/work/mb_config.json
- First stills OK (st/a_grid.jpg): beat warp snaps Jade's steps to beats (~1.3x faster), jump ~84.8. Problem: trio bunched (no lanes),
  Jade travels 92 u vs Max 29 / Charlie 22 -> mocapB.js adds the v44 lane drift (base z) + an along-path drift for the slower ones
  (MB.keep 0.92 of the fastest take's travel).
- 18:30 formation: v1 (pure take travel) bunched / Jade ran away; v2 (drift) worse; FINAL: group = Jade's v44 path on a slowed clock
  (pace 0.40 = F travel 92 u / path 228 u), each hero keeps its real-clock x offset from Jade + its lane z, + the take's surge/sway
  around its smoothed track (st/e_grid.jpg). Max/Charlie glide a little (their C takes travel 22-29 u).
- IDENTITY (out/dev/mocap_r12/ident.sh, two mirrors from one src snapshot: mirror/post vs mirror/pre = hooks stripped): flag off,
  --cast r10, --cast r10 --pants v1, 11 stills each: 33/33 max diff 0 (ident.log).
- DONE. Page docs/pages/walk_mocapB_local/index.html (abswitch: current r10 | pants v1 | mocapB(+pants) | skeleton overlay F,C,E),
  files mocapB_{cur,p1,mb,skel}_v1.mp4 + grids. Final clip = out/dev/mocap_r12/clips/mb_e.mp4. Render: half1 flags + --cast r10
  --pants v1 --walk mocapB. Spend $0 (local GVHMR; fal not used). Nothing committed.
  Verdict: bodies have real weight/groove, Jade's knee-lift walk + tuck jump (~84.6-85.0) read; weak: trio bunches (Max often hidden),
  Jade's airplane T-arms in the jump, C takes are a slow strut, some arm/body clipping; judged from grids only.
  Re-run chain: run/ (GVHMR venv) run_gvhmr.py -> post_smpl.py -> node tools/motion/mocapB_extract.mjs work/mb_config.json.
  Tunables: mocapB.js MB (lead/fade/grid/rate), mb_config.json windows/mirror.
