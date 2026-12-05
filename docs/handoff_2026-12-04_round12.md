# Handoff 2026-12-04 round 12 (Jade 3D character)

## State in one line
Turnarounds approved (Jade r2, Max r1, Charlie r1 = canonical modelling refs). Best 3D Jade = r13d (Hunyuan3D multi-view
shape + MakeHuman wrap). Not yet indistinguishable from the turnaround. Production plan written: docs/jade_3d_production_plan.md.
Nothing running except the local page server. Astra (Codex) PAUSED by Jade.

## Waiting on Jade (ask first after restart)
1. Next step for Jade 3D: (a) continue our pipeline per docs/jade_3d_production_plan.md (order: movement/ROM test on r13d ->
   hair/outfit callout sheets -> sculpt fixes -> face rig refit + Faceit -> anime lookdev (face normals, shadow map, toon, outlines,
   painted skin/eyes/brows, A/B soft vs cel) -> hair rebuild -> outfit with open collar -> paint-over loop), (b) commission a
   freelance character artist from the turnaround ($300-1,000, 1-2 weeks), or (c) both in parallel.
   Paid tools named so far: R3DS Wrap (trial free, licence a few hundred $), Quad Remesher (~$100), Substance Painter (~$20/mo).
2. Whether to resume Astra (r14). Resume: tmux session astra-jade (idle at a shell), in ~/Documents/vibesong run
   `codex exec resume 01a24261-99ff-7612-9795-54cece54c0bb -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=workspace-write -c sandbox_workspace_write.network_access=true 'Continue from engine/checkpoints/jade_char_r14_astra.md ...'`.
   Its sandbox has no NVIDIA GPU (llvmpipe renders); coordinator offered to re-render its final model on the GPU.
   Work: work/jade_r14_astra (pass01.glb), partial page docs/pages/jade_char_astra_local (untracked, media only).
3. Older pages still awaiting answers: concepts_half2_local concepts-r3-build-2026-12-04, godot_drop_local dance-2026-12-04,
   jade_char_local 04b (r12; probably superseded by r13d), strap side question (r12 hip strap left vs front-right).

## Where things are
- Plan: docs/jade_3d_production_plan.md (12 steps, status of each, skipped steps, wrap-risk analysis).
- r13d: work/jade_r13_mh (rebuild `./d2.sh dN nophones`; wrap tools_d/wrap.py; hair hair_d; Godot godot_d), build/jade_r13d.glb,
  checkpoint engine/checkpoints/jade_char_r13_mh.md (known issues: smile-corner tears, narrow mouth-open shapes, neck texture
  patches, blocky temple fill, r12 outfit with closed collar). Page docs/pages/jade_char_mh_local V=jade-char-mh-2026-12-04d
  (flip pairs d_*_pair.jpg). fal spend r13d ~$1.33.
- Turnarounds: assets/concepts/jade_turn_r2, max_turn_r1, charlie_turn_r1 (sheet.jpg, README, ledger). Rules: no freckles,
  collar open/loose (throat tab unsnapped), textbook earlobes, forehead rule (memory jade-character-rules.md).
- 3D viewer: http://127.0.0.1:8765/jade_char_local/viewer.html (buttons r12 04a/04b, r13 variants, r13d). glbs in
  docs/pages/jade_char_local/media/3d (gitignored).
- Page server: `python3 -m http.server 8765 --bind 127.0.0.1` from docs/pages (restart after reboot).

## Standing rules (unchanged)
- Never send real photos to external services (inputs/rna_band*, charlie_youtube_interview, jade_src/photos, Sheet_*; jacket-base.png
  is a photo: describe in words). fal key ~/.config/fal/env, never print; ask before spend beyond agreed budgets.
- Godot: every project.godot has window/size/no_focus=true; render with --position 7680,2160; GPU lock flock /tmp/vibesong-gpu.lock.
- Review pages: open decisions only, newest on top, abswitch.js, cache-bust, version label.
- playthru repo public: run tools/scan.py before commits.

## Repos
vibesong: committed through this handoff (push pending, see below). playthru: clean, in sync with origin.
