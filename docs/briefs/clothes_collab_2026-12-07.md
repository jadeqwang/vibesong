# Brief: Max and Charlie CLOTHES (for a collaborator's Claude, 2026-12-07)

You are joining a running multi-agent project. A coordinator Claude, Opus leads and Astra (GPT-6.2-Astra via Codex) are working on the same characters' heads in this repo. Your job is the clothes. This page says what exists, what to read, and how to avoid overwriting anyone.

## Read first
- `docs/handoff_2026-12-06_evening.md`: the current pins, what is running and the open decisions.
- The `character-pipeline` skill (`docs/character_pipeline_skill.md`) for the team process, and the `character-face-match` skill (`docs/character_face_match_skill.md`) for the technical method (camera solving, metric bars, how judging works).
- Concept art (approved modelling refs; drawings only):
  - `assets/concepts/max_turn_r1/` (README.md, body_turn.png, body_guitar.png, head views)
  - `assets/concepts/charlie_turn_r1/` (the same, plus head_front_nocap.png)
- The user's global rules for 3D and video work (the user's CLAUDE.md):
  - common objects come from model libraries with checked licences, not hand-modelled;
  - logos and prints get one canonical decal;
  - objects obey physics, checked with Rapier or Jolt;
  - for hard shots, use the `hard-shots` skill.
- `docs/jade_3d_production_plan.md`, sections 1 and 10, the outfit plan for Jade:
  - make a callout sheet first (cheap gpt-image edit);
  - build the garments from the turnaround plus the callout;
  - transfer weights from the body and test them through a range-of-motion pass;
  - use cloth sim only where needed.

## The outfits (canon from the concept art)
- **Max:**
  - blue-and-white striped shirt;
  - jeans;
  - white sneakers;
  - natural-wood electric guitar.
  - Short spiky black hair; the hair is h6f1, one fixed shape (ruling).
- **Charlie:**
  - charcoal T-shirt;
  - jeans;
  - brown boots;
  - beige newsboy cap;
  - acoustic guitar.
  - Dark curls. Freckles stay. The cap and hair are part of the head work: don't touch them.
- Check the body turnarounds for details: stripe width and direction, collar type, cuffs, hems, seams, shoe design.
- No brand names or logos unless the art shows them. If it does, make one canonical decal per logo.
- Never send real photos to any model, including inputs/rna_band*.png and inputs/charlie_youtube_interview.png. Those are look-only references for the real people.

## Current state in the builds
- **Max** (`work/max_r1/build/max_r1.glb`, pin `aw4w`):
  - head and neck only: Body, eyes, hair, sideburn and eye cards;
  - no clothing meshes at all;
  - the Body is a MakeHuman base, so it is rig-ready.
- **Charlie** (`work/charlie_r1/build/charlie_r1.glb`, pin `p19e3`):
  - the head has a cap and fringe;
  - the shirt is only a PROXY: materials `Charlie_Charcoal_Proxy` and `Charlie_Denim_Proxy` on the Body;
  - cover 12 fixed its collar, hem loop, collar tag, back band and shoulder normals (`work/charlie_r1/OPUS_HANDOFF.md` section "4. Shirt", `tmp/p12s/RECIPE.txt`).
- **Jade's jacket** (`work/jade_r15`, mesh JadeJacket) is the only full garment so far, and her collar height is an open decision. Use it as a pipeline example, not as a target.
- The head metric renders only the head and collar region (39 primary cells per character). Clothing changes must not move any head cell or raise head LPIPS. Below the collar there is no metric yet. You'll need your own measure: silhouette IoU against `body_turn.png` at solved body cameras, plus fresh vision judges.

## Suggested plan
1. **Body cameras.** Solve cameras for each `body_turn.png` view (the head method: landmarks plus silhouette) so body renders overlay the drawings. Measure the drawings' own consistency floor first.
2. **Callout sheet.** One per character, drawings only, made through gpt-image via Codex (the default). Use Cloudflare `tools/gen/cf.py` if it needs many references. It shows:
   - shirt front, back and side;
   - collar and cuffs;
   - jeans: pockets, hems and how they break on the shoe;
   - shoes and boots;
   - the stripe pattern for Max.
   Get the user's approval before modelling.
3. **Garments.** Use a library base where one exists (CC0/CC-BY clothing bases, MakeHuman/MPFB clothes; check and record licences in `docs/credits_models.md`). Fit them to the solved silhouettes, transfer weights from Body, then run a range-of-motion test (including the guitar-playing pose from body_guitar.png).
4. **Guitars.** Use real models from a library at real size, with licences checked. The hand-guitar contact follows the `hard-shots` skill. Memory: the fretting hand can hold one static chord shape.
5. **Judging.** Fresh, position-balanced vision judges, with the drawing in the middle. Judge the whole body and a turntable as well as close-ups: close-up wins that lose at full size have happened repeatedly here.

## Rules so you don't clobber anyone
1. **Claim your work.** Add a line under "Running" in `docs/astra_queue.md`, e.g. `- <date time>: COLLAB <name>: Max + Charlie clothes`. Pull first, then commit and push it at once.
2. **Your own space.** Use your own tag prefixes and folders:
   - tags `xmc*` (Max clothes) and `xcc*` (Charlie clothes);
   - folders `work/max_r1/tmp/collab_clothes/` and `work/charlie_r1/tmp/collab_clothes/`, or a new `work/clothes_r1/`.
   Check that your tags are unused in `build/` and `metric/out/`. Never `rm -f` with a glob; delete only your own tags.
3. **Build garments as separate meshes or files** that attach to the pinned head build at the end of the chain. Don't edit the Body mesh, head textures, hair, cap or eye cards. If a garment needs the neck or collar line changed, ask the coordinator first: the head leads keep moving that area.
4. **Don't touch the following without telling the coordinator:**
   - the delivered glbs (`build/max_r1*.glb`, `build/charlie_r1.glb`, and the page glbs under `docs/pages`);
   - `docs/pages/faces_local/pin_*.txt`;
   - the shared Godot projects in `work/*/godot`. Several now carry Astra shaders. Render garments with an isolated copy of the project, and hand back any shader or viewer change as a patch.
5. **GPU.** `godot/render.sh` takes `/tmp/vibesong-gpu.lock` itself; never wrap it. Godot runs `no_focus` with `--position 7680,2160`. Blender and torch jobs should also take the lock for GPU work.
6. **Hand back, don't ship.** Return a candidate, a recipe, renders next to the drawings, and judge tallies. Add a `COLLAB` HANDOFF line to the character's checkpoint (`engine/checkpoints/max_char_r1.md` or `charlie_char_r1.md`).
7. **Git.** Commit text only, never binaries (glb, blend and npz stay out). Pull and rebase before pushing. Others push to `main` often, so keep commits small and limited to your paths.
8. **Rulings.** Hair is hair and skin is skin. Max's ear stays where it is. Charlie's freckles stay. Spending: surface any paid tool with its price before using it.
