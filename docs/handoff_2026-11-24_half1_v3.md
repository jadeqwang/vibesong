# Handoff 2026-11-24 (late) — half1_pl_v3 sent → NEXT: Jade's notes on v3

**State: idle and safe.** No agents, renders or PixelLab jobs running. **Nothing is committed** (Jade has not asked).
PixelLab balance about 1427 gens (105 used this session: act1 90, core 15, act2 0; resets 2026-12-23).

You are probably reading this because Jade has pasted notes on v3. Read this file, then `docs/half1_v3_brief.md` (the
rules every change must keep), then the unit checkpoint for whichever range her note lands in.

## 1. What she is reviewing
- Page: https://claude.ai/artifact/7LKJ9q5Dh3UUuaFSH5KixG (v3 | v2 switch that keeps the playhead, V key, jump buttons).
  Source `docs/pages/half1_v3_review/` (index.html + two ~14 MB web encodes at 1150 kb/s). If the link is dead
  (they die when auth drops), republish from the source. To update the page with a new cut: re-encode to
  `half1_pl_v3_web.mp4` under 15 MB (two-pass x264, 1150k video + 128k AAC) and publish the same index.html.
- The web encode softens fine dither. For pixel-level questions use the full file
  `engine/out/review/half1_pl_v3.mp4` (1280x720, 0-86.4 s, 61 MB, audio), log `half1_pl_v3.log`,
  `half1_pl_v3_fallbacks.json` (zero fallbacks).
- Previous cut for comparison: `engine/out/review/half1_pl_v2.mp4`.

## 2. Her ask and how it was read
"[v2 is] very much improved! ... it makes elements outside of the improved characters look like they need an upgrade
as well. From animation effects (character movement), the background behind the characters, etc., all look like they
came from a lower bit universe ... upgrade the rest of the first half and then build it."

Read as: a fidelity and motion-quality pass on everything except the heroes / Eraser / Act I floor; no change to
beats, timing, lyrics or story. Paper intro (0-4.19) and the paper singing cards were treated as out of scope.

## 3. What was built (all behind `--art2d pl`)
Three units, each with a checkpoint that lists every change, asset folder and script:

| unit | checkpoint | range | proof (`engine/out/dev/half1_v3/<unit>/`) |
|---|---|---|---|
| core | `engine/checkpoints/half1_v3_core.md` | UI / type / shared props / motion kit | `pairs/`, `clips/` (incl. `motion2d_bench.mp4`) |
| act1 | `engine/checkpoints/half1_v3_act1.md` | 4.19-41 s | `pairs/` (40), `clips/v3_{04-14,14-27,27-41}.mp4`, `strips/` |
| act2 | `engine/checkpoints/half1_v3_act2.md` | 41-86.4 s | `pairs/final_t*`, `clips/act2_v3_*.mp4`, `ident/` |

- **core:** `engine/src/core/motion2d.js` (easings, `jumpArc`, `runFrame`, `stagger`, damped follow camera, trauma
  shake, `hitStop`, `parallax`, `ContactFX`; API documented at the top of the file). Baked 2x fonts in
  `engine/assets/fonts/hi/` (`tools/sprites/font_hi/bake_fonts.py`; Noto Sans SC for Chinese and mixed case);
  `TextSprite` switches automatically. 2x lyric box, bubbles, segmented REALITY bar, pencil cursor, Hanzi2D strokes,
  paper grain. Also touched outside its listed ownership: `scenes/type/lib.js` (2x path), `show/dev.js` (bench scene).
- **act1:** three parallax layers in kaizo (pencil clouds 0.08, hatched hills 0.2, PixelLab ruins 0.5), all erased
  with a ragged dithered edge; 2x paper shader; shaded under-floor brick; most props redrawn at 2x
  (`assets/sprites/pixellab/act1_hi/`); paint_run_ship cards (4.19-6.75) got PixelLab play button / console /
  cartridge. Motion: look-ahead camera, shake, apex hang, landing dips, contact effects, Eraser brake + hit-stop.
  The void at 34-41 s imports `act2/void_bg.js` so it matches across the 41.03 seam.
- **act2:** `scenes/act2/void_bg.js` (dithered falloff, two parallax grids, crosses, coordinate glyphs, guides);
  `scenes/act2/art_hi.js` (every Act II procedural piece redrawn at 2x in the same design); `uPix` uniform in
  `core/hanzi2d.js` for the rainbow strokes; `Atlas.add` per-entry scale `k` in `core/fx.js`. Motion in chorus.js:
  distance-driven run frames, jump hang / crouch / give, staggered jumps, spawn settles, contact effects, follow camera.

Build command (from `engine/`, after `export TMPDIR=$PWD/out/dev/tmp`; about 4 minutes):
```
node render.js --show main --from 0 --to 86.4 --fps 30 --res 1280x720 --fig native --figscale 1.3 --figres 2.5 \
  --look k08b+cs --art2d pl --art2d-log out/review/<name>_fallbacks.json --mp4 out/review/<name>.mp4 --audio --workers 1
```

## 4. What was NOT verified (be straight with her about this)
- The coordinator reviewed v3 from 16 stills and the units' pair sheets, **not live playback**. Motion was judged
  only by each unit from its own dense frame strips; act1's clips were rendered while the other two units were still
  editing. Nobody has watched the merged cut for motion glitches, shimmer, or sync. If a note is about motion,
  pull a dense strip of that range from the v3 file before touching code.
- Identity checks were run per unit on stills (flag-off unchanged; 3D half 83-180 s identical flag on vs off), not
  re-run on the final merged tree as one pass, and not between the sampled stills. Flag-off 4.19-6.75 has no
  pre-edit baseline (diff read only). Re-run the still lists in `engine/checkpoints/art2d_pl.md` after any fix pass.

## 5. Known weak spots already told to Jade (likely to come back as notes)
- ~1:16 camera push-in on the rainbow 出发 is blocky (2x art scaled up by the zoom).
- PAINT IT title card, FIXTURES / FUNCTIONS block letters, hero name cards, act2 `b_art.js`: scene code calls
  `raster()` directly and stays 1x until it passes `dens`. The 一切从这里出发 chant row is 2x type scaled up.
- Hatch field at 55.7-61 s is busy behind the heroes.
- The big grey void ground is still a flat mass.
- press_start: Jade pops between two poses.
- Save screen 6.7-11 untouched.
- Turn 2D phase: ground, lamp, hat trampoline and voxel 出发 are shared 3D props, still old art; look still changes
  at the 77.757 seam as in v2. Landing dust from the slam may linger into the seam frame (unconfirmed).
- No crouch / landing art frames (1-unit dips only); no hit-stop on the 25.62 lunge; lyric tile letters read thin;
  far hills are scripted, not PixelLab; contact effects are code-authored, not PixelLab VFX.
- Hero soft spots carried over from v2 (see §4 of `docs/handoff_2026-11-24_half1_pixellab.md`): Max windmill frame,
  dangle faces, mirrored west-facing guitars, Charlie's paler cap.

## 6. Decisions and deviations she should be able to veto
- **Act II tiles were redrawn.** Earlier the same day she said Act II keeps the ORIGINAL tiles ("or shaders"). The
  coordinator overrode that on the strength of the new ask: same designs, redrawn at 2x. She was told twice and has
  not answered. If she objects: `art_hi.js` is gated, so the old tiles come back by skipping its swap.
- **Behaviour changes from the motion pass:** Jade reaches the start line (~67-68 s build run) about 1.3 s earlier
  and waits; Charlie lands 4 units further along the tower. Told to her; unanswered.
- Still in force: void story rule (nothing ordinary in the void, nothing new after 67.78 s, clean 77.757 seam),
  colour rationing under `--look k08b+cs`, Jade canon (memory `jade-character-rules`).

## 7. Working rules that held up
- Everything flag-gated; flag-only THREE objects under `quietRandom()`; untagged colour gets greyed before 119 s.
- Review pl renders at 720p or above, and put full cuts on a browser page for her (never a local file for sync).
- Scene-file ownership per agent worked with three parallel agents; `core/` edits were additive. If you fan out a
  fix pass, keep the same split and point agents at `docs/half1_v3_brief.md`.
- PixelLab `create_font` gave clogged counters (rejected); `create_image_pro_from_style` with the graphite palette
  produced the ruins layer.

## 8. Next steps
1. Her notes → fix pass (plus whichever §5 items she agrees matter). Watch the cut, or dense strips, before and after.
2. Rebuild as `half1_pl_v4.mp4`, re-run both identity checks on the merged tree, update the review page.
3. Still held, in order, once she is happy: make `pl` the default, 1080p master + full-length stitch with
   `--art2d pl`, fix the smear greying in the flag-off master, commit. The tree also carries uncommitted 3D-character
   work (`core/heromodels/{heroes,sdf}.js`, `core/voxfig.js`, `tools/models_shots.js`) from the earlier thread; do
   not commit it as one lump without checking with her.
