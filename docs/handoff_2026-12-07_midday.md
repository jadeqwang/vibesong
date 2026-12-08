# Handoff: 2026-12-07 midday (coordinator Opus)

Read this first, then the top of docs/COORDINATOR_HANDOFF.md, docs/astra_queue.md and the `character-pipeline` skill. The previous handoff (docs/handoff_2026-12-06_evening.md) still holds the standing rules and the older open decisions.

## Pins (12:20)

| Character | Pin | Added since the evening handoff |
|---|---|---|
| Jade | **r38x1** (shipped on Jade's call 12-07; was r37x1) | Astra aH212: single-frame left-eye hand-over at 79.2 deg (motion 6-0). Godot runtime only; the page glb is unchanged. |
| Max | **r27x1** | r20x1 collab ear junctions (xm10); r21-r27 Astra eye rounds (far-eye flap, 45-deg blink, late-blink lash, near-profile closed lid, far brow trim, partial blink, 6/8 aperture, closed-lid skin, raised-pitch far iris, 6/8 sliver). Open eyes are done at whole-head size; blinks are close. |
| Charlie | **p29x1** | p25x1 collab ear textures (xc09); p26x1 Astra right fringe and sideburn curl tips (aF5R); p27x1 left upper-lid crease (aE53); p29x1 75-deg smile corner notch (aM7K). |

Each delivery has a rollback line in its checkpoint (engine/checkpoints/*.md) and a dated line at the top of docs/COORDINATOR_HANDOFF.md.

## Running now
- Nothing. Astra is idle and no Opus lead is running. The queue in docs/astra_queue.md is empty within the approved scope.
- **The collaborator's Claude** (another user's session) has made progress on Max and Charlie and is now working on the BODIES. Before touching Max or Charlie bodies, clothes, neck or collar, read the COLLAB lines in docs/astra_queue.md "Running" and the COLLAB HANDOFF lines in the checkpoints, and coordinate. Their folders: work/*/tmp/collab_*. Pull before every commit. **Update 2026-12-07 afternoon:** they made a lot of progress on Charlie and Max, then hit their 5-hour usage limit while working on the GUITARS; check their latest COLLAB lines before touching guitars or hands.

## Waiting on Jade
1. **Jade r38x1 (Astra aB15, glossy-bead eye fix)**: safe (LPIPS +0; only eyes at 35-70 change) but only 90-460 px at 640, so judges could not see it (14 of 15 runs position-biased; the one valid run tied, surprised 7-5 for it). Review page: http://127.0.0.1:8765/docs/pages/jade_bead_r38_local/index.html (flip mode + space; 2x crops toggle). Ship only on Jade's say-so; delivery steps in the r38 HANDOFF line of engine/checkpoints/jade_char_r15.md.
2. **Charlie left fringe**: parked. Every left redo lost because it covered the brow tail (pin keeps a straight sideburn block on the left).
3. Older open decisions (handoff 12-06 evening): Jade profile jawline, crown "helmet", collar height, R temple hair over the ear, profile lips; Max chin-edge mesh detail and neck remodel.

## NEXT: Jade's bun, v4 (Jade 2026-12-07)
Jade's notes on bun v3 (assets/concepts/jade_turn_r2_bun, review page docs/pages/jade_bun_local):
- **Keep** the pencil placement at the BASE of the bun (where the bun meets the head); she likes it.
- **Make the bun itself a bit messier** (still within the range of her other bun-with-two-pencils depictions, rewind-take-two first; see BUN_RANGE.md).
- **The pencils must be straight, rigid objects all the way through.** Today the two visible ends of a pencil don't line up through the bun (incoherent). Each pencil is ONE straight line: where it enters and where it exits must lie on the same 3D line in every view. Model each pencil as a single straight cylinder in the 3D proxy (work/jade_bun, proxy/), render the entry and exit points from the solved cameras, and paint to those; check every view by drawing the line through both ends.
- **Pencil POSITIONS: use bun v2 front and back** (`assets/concepts/jade_turn_r2_bun/v2a/head_front.png`, `head_back.png`). Jade 2026-12-07: those two look reasonable and their pencils are positioned correctly. Rely on them as the source of truth for where each pencil enters and exits; derive the 3D pencil lines from them, not from v3.
- **Let Hunyuan3D take a stab at it** (Jade 2026-12-07): feed it the bun views (v2a front + back for the pencils, plus the v3 base placement) for a 3D bun + pencils first pass, then check each pencil is one straight line through the bun before painting/refining. Method and fal.ai setup: `character-pipeline` skill, Stage 2 (key in ~/.config/fal/env; never print it).
- Pencil canon still applies (memory jade-character-rules): crossed X, never parallel, both eraser caps UP (one blue, one pink/orange), crossing point hidden in the bun, yellow bodies.
- Image routing: gpt-image via Codex is the default; Cloudflare tools/gen/cf.py when many refs or a newer model. Never send real photos.

## Lessons from today (in the face-match skill)
- Keep judge prompts fixed across covers and always include the drawing (the same pixels flipped from win to 2-20 when criteria changed).
- Godot renders depend on the shot list in a batch (up to 77 levels); compare only identical shot lists.
- Drop near-identical pairs before judging (<40 px changed at 640). Judges cannot see a few hundred pixels at 640 and then pick by position; a fix must be visible at whole-head size to win.
- Motion strips catch what stills miss (Jade hand-over cross-fade ghost; Max far-iris pop).
- Ask Astra to measure visibility first and to make separable tags; leads then ship only the winning parts.
