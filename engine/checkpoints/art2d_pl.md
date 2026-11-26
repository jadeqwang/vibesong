# art2d_pl: first half (0-86.4 s) with PixelLab heroes at double pixel density

Status: IN PROGRESS (engine agent, 2026-11-24). Nothing committed.

## Flag

`node render.js ... --art2d pl` (page query `?art2d=pl`, read in `src/core/art2d.js`). Default (no flag) = old art,
unchanged. With the flag:

- every `Stage2D` whose show entry starts before 86.385 s runs at DOUBLE pixel density: same world units / layout
  (320x180 units visible at zoom 1), pixel grid 640x360 (block = outH / (360 / zoom); 3 px at 1080p, 1.5 px at 540p).
- the three heroes are drawn from PixelLab frames at 0.5 world units per texel (same world footprint as the old
  ~41 px strips, 4x the detail). Old 1x art (terrain, props, bugs, Eraser 1x) shows as 2x2 blocks.
- a hero strip with no PixelLab equivalent falls back to the old strip (blocky) and is listed at the end of the
  render: `[art2d] fallbacks: ...`.
- the 3D half (>= 86.385) is untouched: voxel figures still read the OLD strips for timing.

## Manifest schema: assets/sprites/pixellab/anim_manifest.json  (owned by the animation agent)

The engine has built-in entries for what already exists (idle / run / back, see "Built-in map" below); manifest entries
OVERRIDE a built-in with the same `old_strip` + `dir`, and add new ones. Missing file / missing entries / unreadable
frames are tolerated (warning + fallback to the old strip).

```json
{
  "version": 1,
  "entries": [
    {
      "hero": "jade",
      "old_strip": "jade_run",
      "dir": "east",
      "pixellab_anim": "run",
      "src": "jade_v2a/Idle/animations/run/east",
      "frames": 6,
      "fps": 12,
      "loop": true,
      "canvas": [88, 88],
      "anchor": null,
      "frame_map": null
    }
  ]
}
```

| field | required | meaning |
|---|---|---|
| `hero` | yes | `jade` / `max` / `charlie` |
| `old_strip` | yes | the sprites.json strip this replaces (`jade_run`, `max_power_chord`, `jade_sing`, ...). This is the key scenes ask for. |
| `dir` | yes | `east` = facing right = the PRIMARY frames (old strips all face right). `west` = facing left: used when a scene sets facing -1; if there is no `west` entry the east frames are mirrored (guitar handedness flips, so deliver west for Max / Charlie). For back / front strips (`*_back*`) give ONE entry with `dir: "north"` (or `south`): it is the primary. |
| `src` | yes (or `files`) | folder, relative to `assets/sprites/pixellab/`, holding `frame_000.png`, `frame_001.png`, ... |
| `files` | alt. to `src` | explicit list of PNG paths (relative to `assets/sprites/pixellab/`), e.g. one rotation: `["jade_v2a/Idle/rotations/north.png"]` |
| `frames` | yes with `src` | frame count |
| `fps`, `loop` | no | default: the old strip's fps / loop from sprites.json |
| `canvas` | no | informational ([w, h]); the real size is read from the PNGs. All frames of one entry must share one size. East and west may differ. |
| `anchor` | no | `[x, y]` texel (top-left origin) of the FEET CONTACT point, like sprites.json. `null` / omitted = auto: x = canvas centre, y = lowest opaque row over all frames (alpha >= 128). MUST be given for strips whose old anchor is not the feet (`*_dangle` = the gripping fist, `max_dangle_play` = strap top, `*_hang` = hands). |
| `frame_map` | no | array: old frame index -> new frame index, for scenes that pick frames explicitly (e.g. old `*_jump` 0 = rising, 1 = falling; old idle 0/1). Omitted = `frame % frames`. Keep the old strip's frame MEANING where a scene picks frames (jump, twin_draw 0-3, strum 0-4, hat_pull 0-2, bun_pull 0-2). |
| `scale` | no | world units per texel, default 0.5 (keep it) |
| `pixellab_anim` | no | informational |

Rules for the art: same character scale as the existing 88 px canvases (~84 px tall standing), side view, feet on one
ground line across frames. Jade hair canon: strips in the hair-DOWN set (`jade_sing`, `jade_drum`, `jade_run_hairdown`,
`jade_draw_graphite`, `jade_draw_rainbow`, `jade_back_hairdown`, `jade_back_hairdown_run`, `jade_erase`, `jade_read`,
`jade_dangle`) need a hair-down, pencil-in-hand PixelLab Jade; run `tools/sprites/jade_back_fix.py` on north frames.

(progress notes below are appended as the work goes)

## Progress log

- [done] `src/core/art2d.js` (flag, DENS, built-in map, manifest loader, fallback log), `core/sprites.js` (Actor.set -> `_setPL`;
  `voxel({ pl: true })` for the turn's extruded 2D heroes), `core/stage2d.js` (`stage.dens`, `pix()`), `core/show.js` (loads `lib.pl`),
  `scenes/act3/turn.js` (pix2D), `turn_props.js` (pl: true), `kaizo_poses.js` (fallback log), `render.js` (`--art2d`, `--art2d-log file.json`).
- [done] first stills 15.0 / 16.5 s: `out/dev/art2d_pl/stills/` (PL run for all three, feet on the ground, colours kept).
- [done] RNG isolation: three.js object uuids advance the seeded Math.random, so flag-only objects are created under
  `quietRandom()` (art2d.js). Verified: stills 83.0 / 86.0 / 86.5 / 90.0 are bit-identical flag on vs off (rendered after the 2D phase).
- [done] proof clips `out/dev/art2d_pl/clip_{14-18,40.5-48,77-82}_{old,pl}.mp4`, stills + sheets in `out/dev/art2d_pl/stills/`,
  fallback logs `out/dev/art2d_pl/fallbacks_*.json` (full first half: `fallbacks_full_0-86.4.json`).
- [note] save screen 6.755-11.02 (`build_save02.py`): Jade layer = `jade_draw_graphite_hi` x5 with the pencil's pink cap on the
  button edge. Needs a hair-down PixelLab Jade in that pressing pose (does not exist); then swap lines 67-70 (same x5 scale: 84 px
  -> 420 px, re-measure the cap offset 91,33) and have char_select.js pick `save02_pl/` under the flag. NOT done.
- [todo, coordinator follow-on] Act I floor = tiles_trial/candM_mix (hashed variants), paper props dressing (kaizo), void props
  behind `--art2d pl+void` (chorus). Act II ground stays procedural.

## State at hand-back (2026-11-24) — all done except the items under "Next steps"

### Flag values
- `--art2d pl`: PixelLab heroes + double-density grid for entries starting before 86.385 s + Act I candM_mix floor + Act I paper dressing.
- `--art2d pl+void`: the above + graphite furniture in the Act II chorus (design variant for Jade to see; off by default).
- `--art2d-log file.json`: write the PixelLab / fallback usage report; it is also printed as `[art2d] ...` lines.
- no flag: unchanged (19 stills across 3-83 s re-rendered after all edits are bit-identical to before the follow-on edits).
- 3D half with the flag on: stills 83.0 / 86.0 / 86.5 / 90.0 / 120.0 bit-identical to flag off (needs `quietRandom`, see above).

### Built-in map (core/art2d.js BUILTIN; manifest entries with the same old_strip + dir override)
jade_idle, max_idle, charlie_idle (idle E/W, 4 f @ 6 fps, frame_map [0,2]); jade_run, max_run (run E/W); charlie_run (run_v3 E/W, 120 px);
jade_back, max_back, charlie_back (idle north); max_back_run (run north), charlie_back_run (run_v3 north).

### Fallbacks hit over the whole first half (out/dev/art2d_pl/fallbacks_full_0-86.4.json) = the animation to-do list
Jade (all hair-DOWN except jump / victory): jade_run_hairdown, jade_sing, jade_drum, jade_draw_graphite, jade_draw_rainbow, jade_read,
jade_dangle, jade_erase, jade_twin_draw, jade_jump, jade_victory.
Max: max_jump, max_power_chord, max_sustain, max_strum, max_read, max_dangle, max_dangle_play.
Charlie: charlie_jump, charlie_hat_throw, charlie_hat_shield, charlie_hat_pull, charlie_hat_trampoline, charlie_jam, charlie_read, charlie_parachute_carry.
Not in the log but also old art: kaizo.js:284 flip frames (jade_jump rotated), the save screen's baked Jade, portraits (HUD / intro cards).

### Set art (coordinator decisions, tiles_trial)
- Act I floor: `tiles_trial/candM_mix/floor{120,168,180}_{0,1,2}.png` via `loadFloorHi` -> kaizo.js (own Atlas + Batch `flHi`, drawn at
  0.5 units / texel, variant = `colVariant(column)` hash, Eraser clipX applied) and paint_run_ship.js (top 30 units of floor120).
  The creeping checker tiles and the crate stay procedural.
- Act I dressing: kaizo.js `DRESS` = signpost 262, fence 392, cypress 566 (floor 60); column 905, bush 1010 (ledge 84); tree 1785, well 1868
  (floor 60). Z.BACK, clipX = the Eraser's rub line. Edit the list to move / add props (props_paper/*.png, 64 px = 32 units).
- Act II ground: procedural, untouched.
- Act II void props (`pl+void` only): chorus.js `VOID_DRESS` = bookshelf -848, plant -474 (fixtures core, from the end of the fixtures sweep);
  desk_monitor -384, bench -262, ladder -168 (each from its hat-seeded chunk's landing). Nothing right of x -150, so the 77.757 seam
  into the turn (which has no props) shows none.

### Proof (engine/out/dev/art2d_pl/)
clip_{14-18,40.5-48,77-82}_{old,pl}.mp4; clip_5-14_pl.mp4, clip_18-34_pl.mp4 (floor + dressing); clip_52-70_pl.mp4 vs clip_52-70_pl+void.mp4;
stills/sheet_0..4.png (old | pl pairs), stills/set_sheet_*.png (floor + dressing), stills/void_sheet_*.png, stills/*_1080*.png.

### Known limits / next steps
1. Pose-table strips (kaizo_poses.js: twin_draw, erase, dangle x3, dangle_play, parachute_carry) and the turn's chute heroes are logged
   but NOT adapter-enabled in the pose table: PoseQuad / rotCache / the hand, boot and free-hand offsets are in old-strip pixels. When
   PixelLab versions exist: give `anchor` (+ attach points) in the manifest and add a `k` scale to the pose record, PoseQuad.show and rotCache.
   (The turn's voxel path already takes manifest entries for them, but the boot offsets there are old-pixel values too.)
2. Mixed casts: until the fallbacks above are delivered, slim PixelLab heroes stand next to old chibi ones in the same shot, and Jade
   switches style whenever she takes a pencil out.
3. 540p: 360 rows on 540 lines = 1.5 px blocks (uneven 2/1 px columns). 1080p (3 px) and 720p (2 px) are clean. Review PL at 720p or 1080p.
4. Everything drawn as geometry rather than texels (rotated / scaled quads, Hanzi2D strokes, circles, the post dither) is now sampled on
   the 640x360 grid, so it looks finer than the 2x2-block old sprites next to it. The UI layer is unchanged.
5. The turn 80.815 -> ~81.6: the pixel block now eases from height/360 (not height/180) to 1, so the whip starts less blocky. The
   old-strip fallbacks in the turn's 2D phase show their `_hi` (2x) art at full density, as the voxel path always built them at 2x.
6. Save screen: see the note above (needs a hair-down pressing-pose PixelLab Jade).
7. `Actor.w / h / anchor` are in world units under pl (half the texel counts); nothing in the first half reads them today.

## Phase 2 (2026-11-24, later): pose table, Eraser, save screen — code in place, tested with stand-ins
- void props REMOVED (Jade: nothing may exist in the Act II void that the heroes didn't just create). chorus.js is back to unmodified.
- manifest layers: BUILTIN < `eraser_trial/sprites_hi.json` < `anim_manifest.json` (< DEV `--art2d-manifest <url>`). A later layer that names a
  strip replaces ALL earlier entries of that strip. Real anim_manifest.json (15 entries, jade_v4 etc.) loads fine.
- entries may also be ONE strip PNG: `"strip": "path.png", "frames": N` (instead of src / files).
- `attach` (per entry; one object, or an array with one object per frame; texels of the new frame, top-left origin):
  `hand` = the FREE hand of a dangle (the next hero hangs from it); `boot_l` / `boot_r` = Charlie's boots in charlie_parachute_carry
  (Max hangs from boot_l, Jade from boot_r); missing = the old strip's point carried over relative to the anchor.
- pose table (kaizo_poses.js): records carry `k`; PoseQuad, rotCache, DROP, bootOff, free hand honour it. Covered: jade_twin_draw, jade_erase,
  {jade,max,charlie}_dangle, max_dangle_play, charlie_parachute_carry, the jade_jump flip (kaizo.js), all eraser strips.
- synthetic test: `--art2d pl --art2d-manifest /out/dev/art2d_pl/synthetic_manifest.json` (existing PixelLab frames standing in), stills `stills/syn_sheet_*.png`.
- Eraser: read from `eraser_trial/sprites_hi.json` keys eraser_{chase,blink,skid,peer,smear,redeemed,loom,leap,crumbs,sparkle}_hi (sprites.json
  format: file, frame_w, frames, anchor, fps, loop; smear may carry `skid_offset` [[x,y] per skid frame] in new-frame texels). No leap strip =
  the hi chase rotated -12 deg. Crumbs at 2x need `eraser_crumbs_hi` (28x28 frames). World offsets (eOff 52 etc.) unchanged.
- save screen: `build_save02.py --pl-jade <png> --cap X,Y [--frame N --frames M --k 5]` writes media/act5/tex/save02_pl/; char_select.js overlays
  those layers under the flag when the folder exists. Tested with a stand-in, folder removed again.

## Phase 3 (2026-11-24, later still)

### Review renders: 720p for pl
`--res 1280x720` (2 px blocks). 540p gives uneven 1.5 px blocks. Old | pl pairs: `out/dev/art2d_pl/stills/sheet720_*.png` (replace the stale 540p `sheet_*`).

### Eraser at 2x: wired, pure asset swap
- Source: `assets/sprites/pixellab/eraser_trial/sprites_hi.json` + the strips beside it. Same filenames / frame geometry = drop-in.
- chase: plays at the json's fps (10). It lunges inside its frame, so kaizo.js clamps the sprite per frame (opaque bbox right edge <= the rub
  line): it never draws ahead of the erase clip. Backward travel is over erased paper, harmless.
- leap: the real `eraser_leap_hi` frame is used (rotated chase only if that key is missing).
- peer: no "?" baked in, so the engine's "?" pop is shown with the 2x peer.
- smear: `eraser_smear_hi` is used; it has NO `skid_offset`, so the old three offsets (world units) are applied to the three new skid frames.
  NOT re-measured: on the new skid the smudge lands low on the front face (stills `eraser_t28.6/29.0`). The author should add
  `"skid_offset": [[x,y],[x,y],[x,y]]` (new-frame texels, y down) to eraser_smear_hi.
- redeemed / loom / loom_pink load too but nothing in 0-86.4 s draws them (second half = 3D, untouched). `eraser_loom_pink_hi` has no engine name.
- crumbs: still the old 14 px `eraser_crumbs` (add `eraser_crumbs_hi`, 28x28 frames, to sprites_hi.json for 2x crumbs).
- Stills `stills/eraser_sheet_*.png` (18.0, 26.0, 28.6, 29.0 / 30.2, 34.0, 34.8, 32.2), clip `clip720_16.5-35.5_pl.mp4`.

### Act II void dressing: plumbing on by default under pl, contents from `assets/sprites/pixellab/void_objects/manifest.json`
No manifest yet (folder has only CHECKPOINT.md), so nothing is drawn. Schema the engine reads (core/art2d.js `loadVoidObjects`):
```json
{ "objects":    { "cursor": { "file": "cursor.png", "frames": 2, "fps": 2, "anchor": null, "scale": 0.5 } },
  "placements": [ { "object": "cursor", "x": -300, "y": 120, "from": null, "to": null, "drift": [0, 3, 5], "parallax": 0.8 } ] }
```
- file: one PNG, or a horizontal strip of `frames` equal frames (looped at `fps`). anchor: texel, default bottom-centre of frame 0's pixels.
- x: world x. Core ground = [-864, -448], hat-seeded ground = [-432, 416]. Anything with x > -150 is DROPPED (77.757 seam).
- y null = stands on the ground top (60) and appears when that ground exists (fixtures sweep / its chunk landing); y number = floats
  there from the start (use from / to in song seconds to limit it). Camera views differ a lot per shot; check stills.
- drift [ax, ay, period s] = slow bob in world units; parallax < 1 = scrolls slower (further back). Layer: behind everything (Z.BACK).
- Dev test: `--art2d pl --art2d-void /out/dev/art2d_pl/void_test/` (fixture built from existing art), still `stills/voidfix_sheet.png`.
- Sparse rule (2-3 on screen) is the placement author's job; the engine does not thin them.

### Act II tile detail shader: TRIAL, off by default, `--art2d pl+tiles2`
chorus.js: fixture / grass / dirt / brick tiles go to their own batch whose shader keeps the 16 px design and adds 640x360-grid detail:
ragged half-texel edges between tile rows (grass blades), paper tooth (+-4 %), broken 45 deg hatch strokes (-10 %). Tile-local with a
per-column seed (moves with bobbing tiles, no shimmer); amplitude fades to 0 over 76.9-77.6 so the 77.757 seam is unchanged.
The scene already has a spawn pop when tiles are created, so no extra materialise effect.
Stills `stills/tiles_t{45.0,60.0,66.5,76.0,77.7}_{pl,pl+tiles2}.png`, zoomed pairs `stills/tiles_cmp_*.png`, clips `clip720_61-70_{pl,pl+tiles2}.mp4`.

### Save screen
One command when the art exists: `.venv/bin/python assets/v4_stills/tools/passB_oc/build_save02.py --pl-jade <frame or strip> --cap X,Y`
(see the script header). No `media/act5/tex/save02_pl/` = the approved layers.

## Phase 4: full manifest wired (38 entries), first full-half build
- Built-in map: Jade removed (Jade v4 comes only from anim_manifest.json; jade_v2a retired). Max / Charlie built-ins remain as a floor
  under the manifest (idle, run, back strips), all overridden by the manifest where it names the strip.
- West: only where the manifest has a west entry (jade_idle, jade_run); everything else mirrors east.
- attach shapes accepted: `{key: [x,y]}`, `{key: [[x,y] per frame]}`, `[{key: [x,y]} per frame]`; pair keys `boots` / `hands` =
  `[[lx,ly],[rx,ry]]` (optionally per frame). Used: dangle `free` (else `hand`, `feet`), carry `boots` + `hands`, `pencil_tip`, `muzzle`.
- Jade hair-down: with the pencil out, anim 'run' -> `jade_run_hairdown_cycle` (8 f) and anim 'jump' -> `jade_jump_hairdown` (Actor, 2D quads).
  chorus.js asks for 'run' / 'jump' instead of the old 2-frame 'run_pencil' when both strips exist (PLC). The turn's voxel 2D heroes keep
  the 2-frame strip (they alternate frames 0 / 1).
- Baked effects, now engine-drawn (core/art2d.js FX + PixelLabLib.fxShow; cut from the OLD strips, Scale2x, registered to the new frame):
  max_power_chord muzzle flash (attach `muzzle`), max_sustain sound arcs and jade_sing notes (feet-registered), jade_draw_rainbow rainbow and
  jade_draw_graphite line (attach `pencil_tip`), charlie_parachute_carry canopy = charlie_prop_parachute at the midpoint of `hands`.
  Works for Actors and the kaizo pose table. The turn (voxel) gets a canopy voxel prop above the fists; its sustain arcs are NOT drawn there.
- Save screen rebuilt: `build_save02.py --pl-jade .../jade_v4/strips/jade_draw_graphite/east/frame_000.png --cap 106,46` (cap = pencil_tip)
  -> media/act5/tex/save02_pl/ (untracked, new). Delete the folder to get the approved layers back under the flag.
- Full build: `out/review/half1_pl_v1.mp4` (1280x720, 0-86.4, audio), log `out/review/half1_pl_v1_fallbacks.json`, QA sheets `out/review/half1_pl_v1_qa/`.

## Phase 5: fix-pass frames, Eraser v2, approved void placements, half1_pl_v1
- Eraser = `eraser_trial/v2/` (falls back to `eraser_trial/` only if v2/sprites_hi.json is missing). Pure asset swap.
  - chase: frame registered with the body front (x 236) on the rub line; the engine's per-frame clamp is removed; in chase mode the body sits
    8 units further back so the punching fist (reaches 13 units past the front) rubs the edge instead of landing on the trailing hero.
  - leap: the 3-frame strip, played over the existing arc. peer: "?" pop drawn by the engine. smear: native, `skid_offset` from the json (x k).
  - not done: nothing hides the flat-cut back fist of chase frames 4-6 (see report); crumbs are still the old 14 px strip.
- Charlie's caps: hat_pull gets the ground cap (cut from the old strip, feet-registered); parachute_carry gets the canopy at `hands`;
  hat_trampoline is only drawn in the turn, where the big hat prop already exists. hat_throw frame 0 has the cap drawn in his hand.
- Void dressing: `VOID_DEFAULT` in core/art2d.js = the approved placement.md table (#1-#8 + todo_sign), used because the folder ships no
  machine-readable placements (add `placements` to manifest.json or a placement.json to override). Deviations from the table:
  #4 slab_missing + spinner and #5 terrain_ghost end at 45.9 (the prompt box frame arrives over those corners at ~46.0); terrain_ghost is lifted
  30 % toward white (invisible otherwise); bug_side's lane is x -655 -> -600 (at -590..-535 it ran behind Max's TAB page); rubber_duck leaves when
  the fixtures sweep reaches its column. Extra placement fields: screen, vel, bob, fade, lift.
- RNG rule (again): a flag-only branch must still build whatever the flag-off path builds with THREE objects (kaizo_poses `dangle` stand-in),
  or the 3D half's noise shifts. Verified after the fix: 83.0 / 86.0 / 86.5 / 90.0 / 120.0 bit-identical flag on vs off; 19 flag-off stills unchanged.
- Build: `out/review/half1_pl_v1.mp4` (1280x720, 0-86.4 s, audio), `out/review/half1_pl_v1_fallbacks.json` (zero fallbacks),
  contact sheets `out/review/half1_pl_v1_qa/sheet_01..06.jpg` (1 frame / s).
- Manifest attach numbers changed by the engine agent: none.

## Phase 6: polish toward half1_pl_v2
- Smear on the v2 skid: registration was fine, it was GREY. The overlay quad had no colour-script tag, so the rainbow scratches were graded
  away; under the flag `smearQ.userData.cs = 1` (flag-off keeps the old behaviour, where the old overlay is grey too: a baseline bug to raise).
- Turn 2D phase (voxel heroes): effects are extruded as a second mesh at the frame's attach point (Actor.voxel + PixelLabLib.fxPixels), so Max's
  sustain arcs and the small cap at Charlie's hands in the ~78.0 kneel are drawn. The canopy there stays the scene's own voxel prop.
- Hat throw: the thrown hat starts at the release frame's `cap` / `hand` attach of charlie_hat_throw (mirrored with the throw), not at fixed offsets.
- Anchors: measured every non-hanging strip (feet row vs anchor y, feet centre vs anchor x). Standing strips agree to within 1 texel per hero
  (jade +1.0, max +0.5, charlie +2.0 texels everywhere); no manifest anchor was changed.
- Eraser v2 particles: `eraser_crumbs_hi` drawn at 0.5 in all three crumb sites; `eraser_sparkle_hi` loads but NO scene in 0-86.4 s draws the sparkle
  (old or new), so there is no colour to compare in context.
- props_hi (assets/sprites/pixellab/props_hi/props_manifest.json): loaded as a manifest layer. Prop strips are exactly 2x, so consumers keep their
  world size / anchors / uv rects and only swap the texture (`propTex`), or add the 2x frames to their atlas and draw at 0.5 (`propRec`).
  fx_* strips replace the engine's cut-from-old-art effects (FX_HI map). Props / effects still drawn from old art are listed in the fallback
  report as `charlie_prop_*(...)` / `fx:<hero strip>(fx)`. The trampoline-kneel cap uses `fx_charlie_hat_pull_cap`.
  Thrown caps are drawn at 0.75 (kaizo `HATK`, chorus `HS`) so they sit closer to the cap on PixelLab Charlie's head; canopy / trampoline / dome stay oversized.
- Not swapped (still old art at 2x2 blocks): the turn's big hat-trampoline and thrown hats there (shared 3D-world voxel props), the pencil cursor
  (procedural `Pencil` prop; props_hi has no pencil strip), portraits on the intro cards / HUD.
- Build: `out/review/half1_pl_v2.mp4`, `out/review/half1_pl_v2_fallbacks.json`, sheets `out/review/half1_pl_v2_qa/` (sheet_*.jpg 1 fps; dense_*.jpg every 3rd frame of 16.5-35.5 and 77-82).
- half1_pl_v2 final (re-rendered after scaling the resting / UI hats in chorus too): zero fallbacks, no warnings. Flag-off: 19 stills identical to
  the first baseline (checked before the last hat-scale edit; 45.0 / 62.0 re-checked after it). 3D half 83 / 86 / 86.5 / 90 / 120 identical flag on vs off.
- Pending names the art side could add: `fx_charlie_hat_trampoline_cap` (then point FX_HI at it), a pencil-cursor strip (engine `Pencil` prop is
  procedural), `skid`-specific nothing. Sparkle is unused in the first half.
