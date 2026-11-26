# half1_pl_v3 brief (2026-11-24, later session): bring the REST of the first half up to the new heroes

Jade on half1_pl_v2: "very much improved! ... it makes elements outside of the improved characters look like they
need an upgrade as well. From animation effects (character movement), the background behind the characters, etc.,
all look like they came from a lower bit universe (which is true, they did). Upgrade the rest of the first half and
then build it."

Read first: `docs/handoff_2026-11-24_half1_pixellab.md`, `engine/checkpoints/art2d_pl.md` (flag, manifests, RNG rule,
colour-script rule), `assets/sprites/pixellab/CHECKPOINT_anims.md` (PixelLab lessons). Reference cut:
`engine/out/review/half1_pl_v2.mp4` (pull frames with ffmpeg; look at 720p or larger, never 540p).

## The target
Heroes + Eraser v2 + Act I floor tiles are now 2x-density, shaded, multi-tone PixelLab pixel art (88 px figures on a
640x360 grid). Everything else must look like it was drawn for that same game: same texel size (0.5 world units per
texel), same level of shading / tonal range / outline treatment, and motion with the same care. Nothing in frame
should read as 2x2-block 320x180 art or as flat single-tone programmer geometry.

## Coordinator's critique of v2 (what looks "lower bit"), by range
Paper intro 0-6.7 and the paper singing cards are illustrations: out of scope, do not touch.
- 6.7-11 save screen: fine, low priority. Check only the candle sprites / brick wall against the PixelLab Jade.
- 11-15 press start: giant Hanzi strokes are soft blocky blobs; START button and brush platform are 1x art; flat
  background with a coarse dot dither.
- 15-41 Act I kaizo / paint-run-ship: the skyline behind the heroes (arches, pillars, hill line, cypress) is a thin
  1x grey line drawing with flat hatch: the single biggest offender. Flowers, "!" / "?" bubbles, the pencil
  cursor, the brush-stroke platforms, the checker pit / crate, the block-letter words ("life", "bl...") are 1x. The
  under-floor brick fill is flat. The Eraser's erased-paper edge is a hard step.
- 41-77.8 Act II void: flat black + 1 px grid; the grey ground slabs, platforms, play-button tiles, dashed ghost
  outlines, skull markers, spring, speaker, wireframe cubes, the diagonal hatch fill, the big white Hanzi
  ("它就存在", "一切从这里出发"), the rainbow 出发 and the brace statue are 1x blocks or flat fills. Paper pages
  (SPEC / TAB / 字帖) are better but check them.
- UI everywhere: pixel-font lyric boxes (EN + ZH), `// comment` captions, the REALITY LV1 -> LV2 bar, EXIT OPEN: all
  on the 320x180 UI layer, chunky next to the heroes.
- 77.76-86.4 the turn's 2D phase: same props as above until the 3D emergence at 80.815.
- Motion (whole half): judge from dense frame strips (every 2nd-3rd frame). Expect to find: constant-velocity
  slides and linear lerps, run cycles whose feet slide against ground speed, jumps with no anticipation / apex hang /
  landing, three heroes moving in identical phase, pops with no settle, no contact effects (dust, landing puff,
  impact flash, hit-stop), stiff camera (no ease / look-ahead / shake on Eraser hits), static backgrounds with no
  parallax or ambient life.

## Rules that still hold
- EVERYTHING new stays behind `--art2d pl` (use the ART2D / `stage.dens` gates already in the code). Flag off must
  stay bit-identical, and the 3D half (>= 86.385 s) must stay bit-identical flag on vs off: create flag-only THREE
  objects under `quietRandom()`, and keep building whatever the flag-off path builds. Verify with the still lists in
  art2d_pl.md before you hand back.
- Colour script: `--look k08b+cs` greys untagged art before 119 s. Colour is rationed on purpose (Jade's pencils,
  the rainbow, the flowers, orange notes). New art is graphite / paper-toned in Act I and grey-on-black in Act II
  unless it replaces something already coloured; coloured quads need the `cs` tag.
- Void story rule (Jade): in Act II (41-77.8 s) the heroes jumped off the edge of the map and are vibe-coding things
  to land on. Nothing ordinary may exist there (no furniture, scenery, buildings). Allowed: the editor canvas itself
  (grid, guides, cursors, selection boxes, code glyphs, wireframes), terrain tiles re-used from earlier, programming
  objects. Nothing new after 67.78 s; the 77.757 s seam stays clean.
- Do not change song timing, choreography beats, what happens, lyrics, or the approved hero / Eraser / Act I floor
  art. This is a fidelity and motion-quality pass, not a redesign. Jade canon (memory `jade-character-rules`) applies
  if you touch any Jade frame.
- Pixel discipline: new sprites are authored at 2x and drawn at 0.5 units per texel on the 640x360 grid; no
  non-integer scaling or rotation of pixel art except where the scene already does it; no smooth (non-pixel)
  gradients inside the 2D game layer.
- Art sources, in order of preference: PixelLab (`create_image_pro_from_style` / `create_tiles_pro` with the
  graphite palette, `create_map_object`, `create_ui_asset`, `create_font`, `vfx_workbench`, `pixelart_workbench`),
  then hand-authored via scripts in `tools/sprites/`. Style-reference from the approved art (heroes, candM_mix tiles,
  props_paper, void_objects). Look at every generated image before wiring it; reject what is off-style.
- Git: commit nothing. Do not touch files outside your unit's ownership except as stated. Other agents are editing
  the tree at the same time: re-read a shared file right before editing it and keep shared-file edits small and
  additive.
- Renders: from `engine/`, `export TMPDIR=$PWD/out/dev/tmp`. Stills and short clips only, at 1280x720, into
  `out/dev/half1_v3/<unit>/`. Use `--workers 1`. Do NOT render the full half and do not write to `out/review/`
  (the coordinator does the final build). Never kill a process you did not start.
  Base command: `node render.js --show main --from A --to B --fps 30 --res 1280x720 --fig native --figscale 1.3
  --figres 2.5 --look k08b+cs --art2d pl --mp4 out/dev/half1_v3/<unit>/<name>.mp4 --audio --workers 1`
- Checkpoint as you go in `engine/checkpoints/half1_v3_<unit>.md` (what is done, what is in flight incl. PixelLab job
  ids, what is next) so an interrupted run can be resumed. Assets go under `assets/sprites/pixellab/<new folder>/`.

## Units and ownership
| unit | owns (edit freely) | range |
|---|---|---|
| `core` | `engine/src/core/*` (except art2d.js hero/eraser logic: additive only), `engine/src/show/*`, new `engine/src/core/motion2d.js` | UI/type layer, pencil cursor, bubbles, shared motion kit |
| `act1` | `engine/src/scenes/act1/*` | 6.7-41 s |
| `act2` | `engine/src/scenes/act2/*`, `engine/src/scenes/act3/turn*.js` (2D phase only) | 41-86.4 s |

Scene units may make small additive edits in `core/` when they need a hook; `core` does not edit scene files except
to swap a call to a new core API when that is a one-line change (say so in your checkpoint).

### Motion kit (`core` builds it FIRST, within its first ~15 minutes; scene units adopt it after their art pass)
`engine/src/core/motion2d.js`, pure functions + small helpers, no flag-off side effects, deterministic (no
Math.random; hash or the private RNG). Minimum API (extend additively, document at the top of the file):
- easing set (`easeOutCubic`, `easeInOutCubic`, `easeOutBack`, `spring(t, damping, freq)`), `snap(v, dens)`.
- `jumpArc(t, {h, anticip, hang})`: y offset + phase (`crouch` / `rise` / `apex` / `fall` / `land`) so scenes can pick frames.
- `runFrame(distance, strideUnits, frames)`: run-cycle frame from distance travelled, so feet do not slide.
- `stagger(i, n, spread)`: per-hero phase offsets.
- contact effects drawn as 2x pixel sprites: dust puff, landing ring, skid dust, impact star, speed streaks,
  sparkle (PixelLab `vfx_workbench` or hand-authored strips under `assets/sprites/pixellab/fx_hi/`), with a tiny
  emitter API a scene can call with (stage, x, y, t0, kind).
- camera helpers: critically damped follow with look-ahead, trauma-based shake snapped to the pixel grid, hit-stop.
- parallax helper for layered backgrounds snapped to the grid.

## Hand-back (each unit)
Checkpoint file complete; before/after still pairs for every change (`v2 | v3`, 720p) and 720p clips covering your
range in `out/dev/half1_v3/<unit>/`; the flag-off and 3D-half identity checks run and reported honestly; a short list
of what you judged not worth doing and what is still weak. Report back in under 300 words: what changed, where the
proof is, what failed or was skipped, PixelLab gens used.
