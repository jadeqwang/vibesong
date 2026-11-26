# half1_v3 core unit checkpoint

Everything below is behind `--art2d pl` and, except motion2d (opt-in API), only switches on for show entries that start before 86.385 s
(`hiDens(e)` in core/show.js = stage density, minus `act1.cold_open`, which stays exactly as approved). The switch scenes and core code read
is `textDens()` from core/text.js (2 while a first-half entry is being set up / updated / rendered, else 1).

## Done
- [motion kit] `src/core/motion2d.js`: API documented at the top of the file (easing, snap, jumpArc / jumpFrame, runFrame / STRIDE,
  stagger, makeFollow / makeFollow2, traumaShake, hitStop, parallax, ContactFX + emitFx: dust / land / ring / skid / star / streak /
  sparkle / poof; setContactStrip(kind, img, n) swaps in drawn strips). Sprites are authored in code at 2x (graphite outline, paper-white
  body). Bench: `node render.js --show dev --from 3700 --to 3704 --art2d pl ...` (scenes/dev/motion2d_test.js, entry dev.motion2d).
- [type] baked 1-bit fonts for the 640x360 grid: `assets/fonts/hi/<key>@<D>.png + .json`, built by
  `tools/sprites/font_hi/bake_fonts.py` (re-run after adding text with new CJK characters: the charset is scanned from engine/src and analysis/).
  fp12 -> Noto Sans SC Medium, fp10 -> Noto Sans SC Bold, fp8 -> Medium (hinted monochrome FreeType render at size x D: a real pixel font at that
  size); px / sk / skb -> the same fonts refined with Scale2x (exact metrics kept). Densities: fp12 @2 @4 @6 @8, fp10 / fp8 / px @2 @4, sk / skb @2.
  `raster({ ..., dens: D })` returns the same record with w / h / chars in WORLD units and a D-times-finer canvas; `TextSprite` picks the
  density automatically (or `spec.dens`). Outline / shadow / pad / lineGap keep their world size. Missing glyph -> old font for that character + a
  console warning (only "❚" in sk today).
- [panels] `panelCanvasHi` (dialog / gold / well / paper; others = 2x upscale with rounded corners), used by `panel()`; lyric box = rounded
  2x box (`subBoxCanvasHi`); `Bubble` -> `bubbleCanvasHi`; `bangCanvas()` returns the 2x "!" for first-half stages.
- [bar] `show/build_bar.js` BuildBar: label / % from the 2x type, tray + tiled LED segment fill, half-unit ticks. BuildBar2 (second half) untouched.
- [captions] scenes/type/lib.js `pixelRaster` / `pixelText` follow `textDens()`: the `// ...` code comments at 35.6-38.6 and 73.6-75.4 are 2x.
- [pencil] `Pencil` prop gets `pencilCanvasHi` (22 x 2 len texels on the same 11 x len footprint; canon caps / leads kept).
- [Hanzi2D] strokes are drawn from a voxelisation K = 2 cells per unit (uK uniform); platform logic keeps the 1-cell build, so choreography
  is unchanged. Works with the act2 `uPix` rainbow.
- [paper] `PaperBG` uK: grain / dither / specks on the fine grid, a half-tone step, a stippled 2-unit fringe on the rubbed edge.
- [motion defaults] PixelCamera snaps to the stage grid (half units under pl); PixelLab Actors are placed on half units (`snap: 1` in the
  state restores whole units); `batch.dens = 2` opt-in for Batch.draw snapping.
- PixelLab: one `create_font` (15 gens, job d2d7ef46-ab44-44ad-b893-b099a23866d1) REJECTED (clogged counters; kept in
  assets/sprites/pixellab/ui_hi/_gen/ for reference, not used).

## For scene units (not done by core: scene-owned code)
- direct `raster()` callers stay 1x until they pass `dens`: act1 `kaizo_art.js` extrudedChar (fp12 x3 -> use `dens: 6`, draw at 0.5 / texel),
  lifeSign / letterTile (px -> `dens: 2`), paint_run_ship name cards; act2 `b_art.js` text(), blockText() users (FIXTURES / FUNCTIONS).
- `cam.dens` is set by Stage2D; scenes that round camera x themselves still move in whole units.

## Identity checks (see the hand-back)
Base = a copy of the tree with every core / show / type edit of this unit removed (scratchpad), same scene files.

## Proof (engine/out/dev/half1_v3/core/)
- `pairs/pair_<t>.png` = v2 | v3 at 1280x720 for t = 5.5 12.5 14.2 17.2 22 26 29.5 33 37 46.5 56 62 70.5 74.2 78.5 (v3 side includes whatever the
  scene units had on disk at render time). Raw halves in `pairs/_v2`, `pairs/_v3`.
- `clips/core_{11-15.2,27-31,35.5-38.7,54.5-57.6,67.6-75.6,15.4-16.2}.mp4` (720p, audio), `clips/motion2d_bench.mp4` (every contact effect on
  paper and on black, runFrame run, jumpArc jump, follow camera + trauma shake; heroes are old art there because the dev show loads no PixelLab lib).
- Scripts (they use scratchpad paths, kept for reference): `engine/tools/half1_v3_core/{pairs,idcheck,mkbase}.sh`.

## Identity checks: PASS (run after the last core edit that touches flag-off code paths)
29 stills at 1280x720, t = 3 8 12.5 14.2 17 22 26 30 33 37 44 49.5 56 60 65 70.5 74.2 79.2 83 86 86.5 90 100 110 120 130 150 165 180.
- flag OFF, tree with this unit's core / show / type edits removed (HEAD text / ui / props / build_bar / type lib; stage2d, sprites, show, fx reversed
  by hand; hanzi2d with K = 1) vs the working tree: all 29 byte-identical. (An earlier run used the untouched HEAD hanzi2d.js: also 29 / 29.)
- working tree flag ON vs flag OFF: 83 86 86.5 90 100 110 120 130 150 165 180 byte-identical (22 and 49.5, the paper cards, too).
- cold open 3.0 s flag ON: byte-identical to the base tree flag ON (it is excluded from the 2x core art).
Not covered: frames between those stills; flag-off equality against the true session start for SCENE files (scene units' own check).

## PixelLab
Balance 1531.75 at start, 1426.75 at the end of this unit's run (all three units draw on it). This unit: 15 gens (one rejected font).

## Judged not worth doing / still weak
- PixelLab `create_font` / `create_ui_asset` for the type and boxes: the one font trial was worse than the OFL fonts (clogged counters); hinted
  Noto Sans SC + Scale2x display fonts and hand-authored 2x panels were used instead. Latin lyric type is now a clean bitmap sans, not a "designed" pixel face.
- Contact-effect sprites are code-authored (3 tones + outline), not PixelLab VFX; `setContactStrip` takes drawn strips later.
- HUD portraits / DialogueBox portraits: none are on screen before 86.4 s (clear frames from 80.81), so untouched.
- BlueprintBG (core) untouched: act2 patches it in void_bg.js.
- Text scaled by a scene (`setScale(2..4)`) is 2x-density type scaled up, i.e. still 2-4 fine pixels per texel (chant row 一切从这里出发); a scene can pass
  `dens: 4 / 8` and scale down for true fine-grid glyphs.
- 540p stays uneven (1.5 px blocks); 2x type shows it more than block type did. Review at 720p+.
- Quads in general (and Batch unless `batch.dens = 2`) still snap to whole units; only the camera and PixelLab Actors moved to half units.
- "❚" (pause glyph) is not in Silkscreen: drawn from the browser fallback as before.
