# Brief: Jade 3D character, round 12 (Fable, fresh start) — 2026-12-03

## The assignment (Jade's words, verbatim)
"Build a video game character model that looks like the anime character reference, judging from not just this still image, but also
the pencil drawings of the same Jade character in this music video. Try to capture her essence. When we look at the 3D face, we should
see Jade. Don't feel like you need to reuse any voxels we've already imported. She's an anime character with curtain bangs, long hair,
and larger-than-typical forehead. She wears baggy pants and a RARE EARTH jacket, and black mock neck crop top under that. Use whatever
tools are best for the job, e.g., you can use VRoid Studio or any available tool in Cloudflare or fal, or if there are tools I don't know
about, tell me so I can purchase or install them. Delegate tool research to subagents if you need to. Fable, I believe in you. I trust
that you have seen what good video game characters look like and can revise accordingly."

Context: she was not impressed by ANY of the face-r4 routes (MakeHuman head + Faceit + image-model paint; page
docs/pages/face_quality_local, version face-r4-paint). Earlier rounds (voxel carve, Hunyuan image-to-3D, Meshy retexture, hand-built
voxel faces) are history, not constraints. Think like an art director at a studio shipping a stylised anime game (Genshin / Honkai /
Blue Protocol / VRoid-style toon characters): what makes those faces read as a specific character, and how do we get Jade there?

## References (look at all before deciding anything)
- inputs/jade_anime.png — THE anime still / turnaround (outfit, hair, proportions).
- Pencil/paper drawings of Jade in this video: assets/sheets/v11/ (paper_jade_turnaround_v11.png, paper_expr_jade_v11.png,
  jade_sing_*, jade_laugh_v11.jpg, lineup), assets/sheets/v6/*_v9.png, assets/sheets/party_paper_sheet.png.
- Approved traces (drawings, OK to send to models): ~/Documents/1-music-shipped/orbital-sunrise-video/media/chars/jade_src/jade_trace_*.jpg.
  NEVER send anything from that folder's photos/, Sheet_*.jpg, or any real photo of anyone to any external model or service.
- Jacket: inputs/jacket-base.png, inputs/sleeve_patch_1420MHz.png; costume art ~/Documents/1-music-shipped/rare-earth-techno-remix/costume/artwork.
- PixelLab sprite she liked: assets/sprites/pixellab/jade_v3_hi_canon/ (~6.1 heads).
- Past face feedback (what she liked/hated): ~/.claude/projects/-home-jade-Documents-vibesong/memory/3d-face-direction.md and
  jade-character-rules.md (CANON: read fully; jacket stripes, 1420 MHz patch placement, cargo pants + orange straps + white chunky
  sneakers, headphones round the neck, hair = loose long OR bun with two crossed pencils, never both). Likeness notes there: large eyes,
  taller forehead with full hair volume (not balding), slightly asymmetric brows, large head, heart-shaped face, chin NOT too pointy.
- Prior attempt log (for what failed, not to reuse): engine/checkpoints/face_mh_wrap.md, docs/handoff_2026-12-03_round11.md §5.

## Deliverable
1. A riggable, game-ready Jade (clean topology, humanoid skeleton that our retarget/Godot pipeline can drive — glTF/VRM; check
   bakeoff/godot_native + ~/Documents/playthru for what the cast rig expects), with face expressions/visemes (blink, smile, mouth
   shapes for singing) and toon/anime shading that works in Godot.
   Default state: hair long and loose. A bun-with-pencils variant is a later add unless cheap.
2. Turnaround + face close-up renders (front, 3/4, side, a singing mouth, a smile, a blink) at 540p+, in Godot if feasible.
3. A review page: new version on docs/pages/face_quality_local (or a new docs/pages/jade_char_local) using docs/pages/_lib/abswitch.js,
   OPEN decisions only, newest on top, version label + cache-bust (memory: review-page-toggle.md, decision-page-open-only.md). Include
   your own honest side-by-side vs jade_anime.png and the pencil drawings.
4. Tool recommendations Jade should buy/install, with prices, up front (memory surface-paid-tools-early.md). Faceit is already
   approved/bought for faces. VRoid Studio has no official Linux build: research Wine/Proton, a Windows VM, or equivalent (e.g. VRM
   tooling in Blender, Character Creator, etc.) — delegate this research to a subagent. Ask before any spend over ~$20 of API credit;
   fal key in ~/.config/fal/env (never print it); prefer gpt-image via Codex in tmux for 2D image generation (free against plan).

## How to work
- Iterate with your own eyes: render, look at the face next to the references, critique like an art director, revise. Several rounds
  before showing Jade. The bar: she looks at it and sees Jade, and it reads as a good-looking shipped-game character, not uncanny.
- Delegate generously (tool research, mechanical builds, conversions) to subagents; keep your own context for art direction.
- Machine rules from docs/handoff_2026-12-03_round10.md apply (GPU lock/flock, venv, Blender path, render window position, never
  pkill -f your own pattern). Another agent (mocap) is using the GPU too: batch renders inside one lock hold.
- Checkpoint as you go: engine/checkpoints/jade_char_r12.md, timestamped lines. Don't commit; the coordinator commits.
- Credit and licence-check any downloaded asset (docs/credits_models.md).
- Return to the coordinator: short summary, page path + version, what you'd recommend Jade pick, tools to buy, and open problems.

## Addendum (Jade, 2026-12-03, after launch)
The new art-director Fable's half-2 concept art is "pretty good" for Jade: use it as a primary likeness/style reference.
Files: docs/pages/concepts_half2_local/media/*.jpg (Jade appears in e.g. bugs_d2_3d_with_jade, battle_stationery_*, world_*,
size_chart, stationery_lineup_friends — check them all). Only correction: Jade's forehead should be a little bigger (with full hair
volume, not balding).
