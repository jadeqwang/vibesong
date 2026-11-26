# half1_pl_v4 brief (2026-11-24): fix pass on v3

Jade on half1_pl_v3: "big improvements this past round! go ahead and fix the things you noted to be weak." Plus two new notes:
- **0:24** the purple chain ("linked", the beaded chain strung from the ruin pillar to the eraser smear over the
  "life" card) is less nicely rendered than everything else. Ask PixelLab for a chain-link graphic upgrade.
- **0:28** the rainbow coming out of Jade's pencil (每一天 都是色彩) is a flat-band arc, lower-fi than the scene.
  Upgrade via PixelLab (vfx_workbench / pixelart_workbench / create_image_pro_from_style).
Reference frames: v3 file `engine/out/review/half1_pl_v3.mp4` at 24.0 s and 28.0 s.

ALL RULES of `docs/half1_v3_brief.md` still hold (flag gating under `--art2d pl`, flag-off bit-identical, 3D half
identical, colour script, void story rule, pixel discipline, PixelLab first, commit nothing, renders to
`engine/out/dev/half1_v4/<unit>/`, `--workers 1`, never kill processes you didn't start). Read it, then
`docs/handoff_2026-11-24_half1_v3.md` §5 (the weak list) and your unit's v3 checkpoint.

## Units
| unit | owns | items |
|---|---|---|
| act1 | `engine/src/scenes/act1/*`, `paper_inserts.js` only if PAINT IT lives there | 0:24 chain, 0:28 rainbow, PAINT IT card + hero name cards 1x (pass `dens` to raster), press_start Jade two-pose pop, save screen 6.7-11 (candles / brick to the new standard), lyric tile letters thin, hit-stop on 25.62 lunge, crouch/landing frames only if cheap |
| act2 | `engine/src/scenes/act2/*`, `engine/src/scenes/act3/turn*.js` (2D phase) | 1:16 rainbow 出发 push-in blocky (author/redraw at the density the zoom needs), FIXTURES/FUNCTIONS letters + `b_art.js` 1x (dens), 一切从这里出发 chant row (render type at needed density), busy hatch 55.7-61 behind heroes (calm it), flat grey void ground (give it texture/tonal structure within void rules), Jade reaching the start line ~1.3 s early (~67-68 s: restore timing), turn 2D-phase shared props (ground, lamp, hat trampoline, voxel 出发) flag-gated 2D upgrade if feasible, landing dust lingering into 77.757 seam (check, fix) |

Small additive `core/` edits allowed (e.g. a `dens` param in `core/text.js raster()`); re-read before editing, keep
it additive, the other unit may touch the same file. Checkpoint in `engine/checkpoints/half1_v4_<unit>.md`.
Before handing back: dense frame strips of every range you touched (motion), before/after pairs, identity checks.
