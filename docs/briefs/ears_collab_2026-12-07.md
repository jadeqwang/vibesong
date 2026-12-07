# Brief: Max and Charlie EARS (for a collaborator's Claude, 2026-12-07)

You are joining a running multi-agent project. A coordinator Claude, Opus leads and Astra (GPT-6.2-Astra via Codex) are working on the same characters in this repo. This page tells you what to read and which rules keep you from overwriting each other's work.

## Read first
- `docs/handoff_2026-12-06_evening.md`: current pins, what is running, open decisions.
- The `character-face-match` skill (master copy `docs/character_face_match_skill.md`): the technical method. It covers metric bars, cameras, how to judge, and lessons, including several on ears.
- The `character-pipeline` skill (`docs/character_pipeline_skill.md`): how the team works, with brief templates.
- The checkpoints `engine/checkpoints/max_char_r1.md` and `charlie_char_r1.md`. Search them for "ear".
- `docs/astra_queue.md`.

## Current state of the ears
**Charlie** (`work/charlie_r1`, pin `p19e3`):
- The left ear is remodelled and judged good. It is a MakeHuman ear fitted to the drawn 3/4 ear masks, with concha shading added later. See tmp/p11, tmp/p12, tmp/p13.
- The right ear's flap is still a flat sheet: no tragus, plus a faint seam at the back of the ear.
- Astra made two right-ear candidates, `aR12` (tmp/astra_ear) and `aR210` (tmp/astra_ear2). Both won close-ups 30-0 and 36-0, but **lost the whole head**: 0-29-1 and 1-15-14. At 640 px the judges saw:
  - a muddy concha that fades into the cheek;
  - an ear wider and more orange than the cheek;
  - a pale lobe seam or bright dot;
  - steps at the tragus and lobe base;
  - a jagged top rim.
- The item is parked as `docs/astra_queue.md` item 11. Reports: `work/charlie_r1/ASTRA_EAR_REPORT.md`, `ASTRA_EAR2_REPORT.md`.
- The whole-head pack layout is `tmp/p20/pk_wh`: 30 full 640 views, R020-R100 x 3 pitches, L000, smile R045, sing R075.

**Max** (`work/max_r1`, pin `aw4w`):
- Ruling: **the ear stays at its current position** (Jade; never re-litigate).
- The r10 round delivered the ear rounding, card push and hair edge around the ears (`r10/`; see the r10 HANDOFF in the checkpoint).
- Open:
  - a ghost drawn concha in front of both ear roots at 40-70 deg;
  - a skin band between ear and hair, where the drawings hug the hair to the back of the ear;
  - "pale ears" (the r17 judges' tell #9);
  - r17's ear-shading try split 0-2-21.

## Rules so you don't overwrite anyone
1. **Claim the region.** Add a line under "Running" in `docs/astra_queue.md`, e.g. `- <date time>: COLLAB <name>: Max ears + Charlie right ear`. Pull before you edit it, then commit and push the line at once.
2. **Use your own tag prefix and folders.** Suggested tags: `xm*` for Max, `xc*` for Charlie. Suggested folders: `work/max_r1/tmp/collab_ear/`, `work/charlie_r1/tmp/collab_ear/`. Check your tags are unused in `build/` and `metric/out/` before you start. Never `rm -f` with a glob, and only delete your own tags.
3. **Don't touch these files without telling the coordinator:**
   - delivered glbs (`build/max_r1*.glb`, `build/charlie_r1.glb`, page glbs under docs/pages);
   - `docs/pages/faces_local/pin_*.txt`;
   - the shared Godot projects (`work/*/godot`);
   - shared scripts.
   If you need a shader change, work in an isolated copy of the Godot project and hand back a patch.
4. **GPU.** `godot/render.sh` takes `/tmp/vibesong-gpu.lock` itself (never wrap it). Godot runs `no_focus`, `--position 7680,2160`. Other agents share the GPU.
5. **Judge whole head first.** Use fresh, position-balanced vision judges, and get both A/B orders to agree. Ears win close-ups and lose at head size: that happened twice on Charlie. Keep 39/39 primary cells, and keep LPIPS no more than +.002.
6. **Hand back a candidate, don't deliver it yourself**, unless the coordinator agrees. Hand back the tag, a recipe, the scores, the judge tallies, and a HANDOFF line in the character's checkpoint (prefix it `COLLAB`).
7. **Git.** Commit text only, never binaries. Pull and rebase before you push. Others push to `main` often, so keep commits small and limited to your paths.
8. **Leave these alone.** Not the areas others are working on now:
   - Charlie's fringe and sideburn curl tips (Astra, running now: `work/charlie_r1/tmp/astra_fringe`). The sideburn is next to the ear, so ask the coordinator before you change hair near the ear.
   - Charlie's mouth and eyes.
   - Max's eyes (Astra items).
   - Jade's bun work (`assets/concepts/jade_turn_r2_bun`).
9. Rulings: hair is hair and skin is skin. Charlie's freckles stay. No real photos to any model.
