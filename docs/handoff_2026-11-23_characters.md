# Handoff 2026-11-23 — Ricky→Max rename + PixelLab 2D characters → NEXT: 3D character design

**State: idle and safe.** No agents, renders or PixelLab jobs running. All of this is COMMITTED on branch
`max-rename-pixellab` (off main at adc9d90, not merged, not pushed). Still untracked on purpose: engine_v48dance/
(shadow tree) and the video *.bak files in media/cutscenes/_work/v48.

## 1. Ricky → Max rename (DONE, uncommitted)
- The guitarist was always **Max** (Jade 2026-11-23: Ricky took the photos; her memory conflated them). No name
  permission is pending for anyone; the "names held until Jade asks Charlie and Ricky" sentences were deleted from
  docs/decisions.md, docs/pages/decisions.html, review/page/index.html, review/page_template.html.
- Repo-wide: 177 paths renamed (76 tracked via `git mv`), ~13.5k case-preserving replacements in 899 files (incl.
  gitignored backups under engine/out/). `grep -rIi ricky` (excluding .git/.venv/node_modules) now hits only
  assets/sprites/pixellab/CHECKPOINT.md (history notes).
- Collision fixed: tools/sprites/v45_lvl_jam.py `def ricky()` → `max_hero()` (would have shadowed Python `max`).
- Smoke test PASSED (from engine/):
  `node render.js --show main --from 148 --to 151 --fps 30 --res 960x540 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --mp4 out/dev/rn_smoke_jam.mp4 --workers 1`
  plus stills at 23.8/41.5/104.6/150.5. Only 404s = favicon + talos_dump.json (pre-existing).
- To check with Jade: battle_ui.js caption 'CATERPILLAR ♥ MAX' predates the rename and may now read as the character.

## 2. PixelLab 2D characters (base set DONE; NOT yet wired into the engine)
PixelLab plan: Tier 1, 2000 gens/cycle, resets 2026-12-23, 8 concurrent jobs. ~60 gens used.
All files in `assets/sprites/pixellab/`; running log in `CHECKPOINT.md` there; previews in `previews/`
(cast_lineup.png, *_rotations.png, *_idle_east.gif, *_run_east.gif, jade_v2a_*_north*).

| Character | PixelLab id | Folder | Status |
|---|---|---|---|
| Max v2 | c8ea80d2-a412-4a4e-9878-fee1d1404ac6 | max_v2/ | Jade LIKES. idle E/W/S/N, run E/W/N (template). Natural-wood strat. |
| Charlie v3 | 53f6328f-fce8-43e2-91aa-6869b2e160f4 | charlie_v3/ | Built FROM Max v2's south sprite (edit_image_pro_flash, charlie_v3_src/seed1.png) → v3 ref character, so proportions match Max (Jade asked). idle E/W/S/N; run = `run_v3` group bf510b8b-d653-4546-9c20-b1aa4d64b591 (E/W/N, 6f, 120px canvas). Template `run` + `run_pmm` are rejects (guitar vanishes / changes size). Curls softer + brown outline vs Max's black: awaiting Jade's OK. |
| Jade v2a | 28b9b22e-98d0-47b5-b4a9-6f02812b5649 | jade_v2a/ | Jade LIKES. idle E/W/S/N, run E/W/N. Jacket back fixed (below). |

Rejects kept for reference: max/ (sunburst guitar), charlie/ (grey cap), charlie_v2/ (beige cap, proportions off), jade/ (headphones on ears), jade_v2b/ (chibi).

Recipe that worked: v3 `create_character`, 88px (2 gens, the largest size at that price), view "side", high detail;
template animations cost 1 gen/direction at 88px. Custom v3 animation (`mode: v3`, action_description) = 2 gens/dir and
handles held props better than templates.

**Jade's jacket back (her note 2026-11-23):** NO orange stripe on the back, just a pale-blue dot (RARE EARTH illegible
at 88px, omitted). PixelLab redraws the stripe on every generation, so run
`.venv/bin/python tools/sprites/jade_back_fix.py --inplace --proof <north/north-east/north-west frames>` on EVERY new
Jade animation's back-facing frames and look at the `_proof.png` red diff. Originals in jade_v2a/_orig_back/.

Known Jade 2D gaps (canon in memory jade-character-rules): headphones-around-neck barely visible; pencils merge into
one yellow stick in the run; armband patch not a clear round b/w 1420 MHz disc. Fix with pixelart_workbench (free) or
local pixel scripts when wiring in.

2D next steps (when Jade wants them): jump, hang, read, victory for all three; Max strum/power_chord/sustain/dangle;
Charlie jam/hat_throw set; Jade sing/draw/erase/drum/bun_pull + hair-down variant (canon: bun with pencils OR hair
down with pencils in hand, never both); then swap into assets/sprites + sprites.json (old sprites ~40px; new are 88px,
check the engine's pixel_scale/anchor notes in sprites.json) and render a before/after.

## 3. NEXT SESSION: improve character design in the 3D portion (video / game)
Jade wants to work on the 3D heroes next. Where things live:
- Models: `engine/src/core/heromodels/heroes.js` (SDF part primitives in sdf.js, voxelized per rig part; Jade hair
  up/down, Charlie cap/hatless, Max). Approved lattice BASE_RES 1.25; master renders use `--figres 2.5`
  (`--fig native --figscale 1.3`). FIGURE_SRC / rig in `engine/src/core/voxfig.js`; look = `LOOK` in heroes.js (k08b voxel read).
- History + gates: engine/checkpoints/models.md, models_r6.md (bun pencils caps-up X, headphones on collar, softer chin),
  models_density.md, density.md. Shot tools: engine/tools/models_shots.js, tools/models_gate.py.
- Where 3D heroes appear in the cut: Act III/IV game sections (e.g. the jam ~148-151, act4/main3d.js boss, drop_r5.js);
  check docs/RESUME.md v4.7/v4.8 blocks for live switches (HANDS_V47 'grip' in voxfig.js etc.).
- Design refs: inputs/{jade,charlie,max}_anime.png (turnarounds), inputs/jacket-base.png, the new PixelLab sprites
  (previews/cast_lineup.png) as a shared-proportions target, memory jade-character-rules (READ, every frame gets audited
  against it: pencils, hair rule, jacket incl. back = pale-blue dot + RARE EARTH, headphones around neck, baggy cargo
  pants + orange straps, no glasses).
- Suggested start: render a lineup sheet of the three native heroes (front/side/back, --figres 2.5) next to the anime
  turnarounds and the PixelLab lineup; ask Jade what bothers her most before changing anything. Proportions should
  match across the cast (her note on Charlie today). Back up heroes.js/sdf.js/voxfig.js to engine/out/bak_<round>/ before editing;
  keep approved cuts reproducible behind a switch. Review on a browser page (memory: jade-review-by-video).
- Possible PixelLab tie-in: none of its tools make 3D, but its 8-direction sprites are clean orthographic-ish
  turnarounds usable as modelling refs.
