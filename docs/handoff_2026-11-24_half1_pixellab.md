# Handoff 2026-11-24 — first half rebuilt with PixelLab art → NEXT: Jade's notes on half1_pl_v2

**State: idle and safe.** No agents, renders or PixelLab jobs running. **Nothing from this session is committed**
(Jade has not asked for a commit). PixelLab balance: 1531.75 gens left (~390 used this session; resets 2026-12-23).

## 1. What to look at first
- **The cut awaiting Jade's notes:** `engine/out/review/half1_pl_v2.mp4` (1280x720, 0–86.4 s, with audio).
  Fallback list `half1_pl_v2_fallbacks.json` is empty (every hero strip has a PixelLab replacement).
  QA contact sheets: `engine/out/review/half1_pl_v2_qa/` (sheet_01..06.jpg, dense_*.jpg).
- Engine state, flag semantics, manifest schema: `engine/checkpoints/art2d_pl.md` (its "IN PROGRESS" header may be
  stale; the work is finished).
- Animation log: `assets/sprites/pixellab/CHECKPOINT_anims.md`, inventory `anim_inventory.md`.

## 2. What was built
Scope: the 2D half, start to the 3D emergence (2D runs 0–86.4 s; 3D emerges at 80.815 s in act3/turn.js).

- **Flag `--art2d pl`** (default off = old art, stills bit-identical to before). With it, the 2D half runs at double
  pixel density (640x360 grid, same world layout) and the three heroes are drawn from PixelLab frames at 0.5 world
  units per texel. Sub-option `pl+tiles2` = Act II tile shader (off; see §4). Dev hooks: `--art2d-manifest`,
  `--art2d-void`, `--art2d-log`.
  Code: `engine/src/core/art2d.js` (new) + gated edits in render.js, core/{sprites,stage2d,show,fx}.js,
  act1/{kaizo,kaizo_poses,paint_run_ship,common,char_select}.js, act2/chorus.js, act3/{turn,turn_props}.js,
  assets/v4_stills/tools/passB_oc/build_save02.py (`--pl-jade`), media/act5/tex/save02_pl/.
- **Heroes** (all in `assets/sprites/pixellab/`, wired via `anim_manifest.json`, 38 entries):
  Jade v4 `a389a7b6-…` (jade_v4/, plus HairDown state `270ffe66-…`), Max v2 (max_v2/), Charlie v3 (charlie_v3/, plus
  NoCap state `caa1caca-…`). Scripts: tools/sprites/pl_anims/.
- **Eraser:** v2 is the pick: `eraser_trial/v2/` (*_hi.png + sprites_hi.json; 264x248 frame, anchor [132,247], rub
  edge x=236; crumbs_hi, sparkle_hi; PixelLab object `ceca242e-…`). v1 (eraser_trial/*_hi.png) rejected by me as a
  tidy mascot with no menace. Scripts: tools/sprites/eraser_trial/.
- **Tiles:** Act I floor = `tiles_trial/candM_mix` (Jade: "pretty good"); `props_paper` in use. Act II keeps the
  ORIGINAL tiles. Scripts: tools/sprites/tiles_trial/.
- **Props:** `props_hi/` + `props_manifest.json` (15 strips); tools/sprites/pl_props/.
- **Void objects (Act II):** `void_objects/` (manifest.json, placement.md, previews); placements live in art2d.js.

Render command (from `engine/`, after `export TMPDIR=$PWD/out/dev/tmp`):
```
node render.js --show main --from 0 --to 86.4 --fps 30 --res 1280x720 --fig native --figscale 1.3 --figres 2.5 \
  --look k08b+cs --art2d pl --mp4 out/review/<name>.mp4 --audio --workers 1
```

## 3. Jade's decisions this session (keep)
- Rebuild the first half with ALL three PixelLab characters.
- Tiles: "take whatever's better". Act I new tiles are good; Act II = keep the original (or shaders).
- **Void story rule:** in Act II they have jumped off the edge of the map and are vibe-coding things to land on,
  improvising. So NO ordinary furniture/props in the void. Allowed: terrain tiles reused from earlier, and
  "programming objects". Nothing after 67.78 s; the 77.757 s seam stays clean. She liked the resulting mock
  ("i like it, go ahead").
- Jade canon is in memory `jade-character-rules`; audit every new Jade frame against it.

## 4. Known soft spots in half1_pl_v2 (tell Jade if she asks; not yet fixed)
- Reviewed from contact sheets, not live playback. **36–41 s was not re-checked in v2.**
- Max strum: guitar angle changes at the windmill. Dangle poses: faces partly behind the arm.
- West-facing = mirrored east frames for Max, Charlie and hair-down Jade, so guitar handedness flips.
- Still old (blocky 2x2) art: pencil cursor, HUD portraits, turn hat props, paper cards.
- Eraser v2 has bigger clenched fists than the old design (a design change, not a port).
- Charlie's cap reads paler beige; thrown cap is drawn at 0.75 scale.
- `props_void` (tiles_trial) and the Act II tile shader exist but are unused.
- Same bug exists flag-OFF in master v4.8b: the Eraser smear is greyed by the colour script before 119 s. Fixed
  only under the flag (cs tag); the master was left alone.

## 5. Lessons worth keeping
- Review pl renders at ≥720p; 540p gives uneven 1.5 px blocks.
- Colour script (`--look k08b+cs`) greys untagged art before 119 s; new quads need cs tags to keep colour.
- three.js UUIDs draw from the seeded Math.random: create flag-only objects under the private RNG (`quietRandom`)
  or the 3D half stops being bit-identical.
- PixelLab: v3 custom animation beats templates (templates off-model, ~7% smaller); skeleton animation fixed Max's
  run guitar; pixminimax = 1 gen per 8-frame 256 px clip (used for the Eraser); `create_image_pro_from_style` /
  `create_tiles_pro` with the graphite palette hold the pencil look; `create_sidescroller_tileset` rejected;
  west-facing generations are poor (mirror east instead).
- Eraser on the 2x grid is 264x248, not 132x124.

## 6. Open, offered to Jade, not requested yet
1. Her notes on half1_pl_v2 → fix pass.
2. Side-by-side review page (old vs pl). Note her rule: full cuts get reviewed on a browser page.
3. 1080p master + full-length stitch with `--art2d pl` (held until notes).
4. Fix the smear greying in the flag-off master.
5. Make `pl` the default.
6. Commit. The working tree also carries uncommitted 3D-character work from the earlier thread
   (core/heromodels/{heroes,sdf}.js, core/voxfig.js, tools/models_shots.js); check before committing as one lump.

## 7. Unrelated loose end
The r7 face review page ("Jade Face Picks", 3D Jade redesign, https://claude.ai/artifact/BbSCKyCKyW4LJKwifGojLY) is
dead. Source is in `docs/pages/r7_face_review/`; republish when that thread resumes. Previous handoff for that
thread: `docs/handoff_2026-11-23_characters.md`.
