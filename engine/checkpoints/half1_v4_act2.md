# half1_v4 / unit act2: checkpoint

Brief: docs/half1_v4_brief.md (act2 row). Outputs: out/dev/half1_v4/act2/. Helper: out/dev/half1_v4/act2/stills.sh (stills at 720p),
sheet.py (contact sheets, run with /home/jade/Documents/vibesong/.venv/bin/python).

## Baselines (taken before any edit)
- ident/base_off: 31 flag-off stills 41.2-86.0: byte-identical to v3 ident/base_off.
- ident/base_3d_on / base_3d_off (83 / 86 / 86.5 / 90 / 120): identical on vs off and to v3.
- before/: flag-on stills (times in before_times.txt).

## Findings
- "1:16 push-in": chorus' launch camera is fixed (zoom 1) through 72.1-77.757; the push-in is the turn's 2D cuts at z = 2
  (TRIP[1..3] = 78.03 / 78.45 / 78.86 -> 79.2), where pix = pix2D * 2 renders the voxel gate (P.gate2) and everything at 320x180 blocks.

## Status
- Item map (from before/ stills): chips / ENTER / ✓ in the prompt box are b_art 1x (UI); FIXTURES / FUNCTIONS = blockTextHi (4x4 bevelled
  cells = 1x look); chant row = fp12@2 at s 2; hatch h48g0 / h48r*_1 dense across the frame 55.9-59.4; ground = grass + 3 dirt rows,
  greyed flat; Jade (MV course) arrives ~70.4, flag-off arrived 71.75 (CRS.stop); slam / stomp dust still visible at 77.733;
  turn 2D phase: ground = TP.segments[0] (turn_props drawn strip, 1x tiles), P.lamp voxel 1x, P.tramp voxel old strip, P.gate2 voxel 出发.

## Done (code, not yet verified by render unless noted). PixelLab gens used: 0 (none in flight)
- chorus.js: chant row `dens: 4` (CHD) when HI && hasHiFont('fp12', 4); import hasHiFont.
- art_hi.js (appended "half1_v4" section): blockTextSolidHi, chipHi, enterKeyHi, checkHi, hatchCalmHi, dirtDeepHi; import raster;
  registerAtlasHi hud48: h48g0 + h48r*_1 now hatchCalmHi (fronts g1 / r*_2 unchanged).
- chorus.js: FIXTURES / FUNCTIONS -> blockTextSolidHi (FUNCTIONS gloss); chips / enter / check setMap(hi); atlas dirtD{v}_{2,3} + dirtNm()
  used for chunk dirt rows r >= 2.

## Next (exact)
1. Jade start line: course() MV branch -> one normalised run-in profile over [CRS.down, CRS.stop] for all three (momentum 2.1x jog,
   jog, 0.45 s brake, idle in the brake tail), gait stride shortened (min 24, 0.8 * speed) inside [CRS.down, CRS.stop + 1]; update
   courseEv skid time. 2. ContactFX / dust: nothing visible at >= 77.70 (cut cfx emits whose life crosses the seam).
3. turn 2D phase (t < IMP only, flag-gated, quietRandom): Hanzi2D 出发 (K 2, uPix 1, hue (tt - 73.555) * 0.25) instead of gate2;
   lamp plane lampHi(3, true); TP.segments[0] face map -> hi tiles; tramp via Actor voxel({ pl: true }).
4. render after/ with before_times.txt, pairs, strips, identity checks.

## Progress 2 (after renders: out/dev/half1_v4/act2/after/, sheets sh_after_*.png)
- Done + seen: chant fp12@4; chips / ENTER / ✓ hi; FIXTURES / FUNCTIONS solid letters (big win); calm hatch; dirt depth rows (4 variants,
  chorus only); Jade run-in RUNIN profile (arrive CRS.stop) + jog stride in gait; FX_CLEAR 77.69 (contacts compress their frames).
- turn_props.js: v4 = { lamp (lampHi card), tramp (Actor voxel pl: PixelLab prop), gate (2x Hanzi2D 出 发, uPix, dens 2), chars } built
  under quietRandom (hanzi data preloaded outside); strip front face map -> 2x grass/dirt canvas via hiList. turn.js: flat2D = TP.v4 && t < IMP
  hides P.gate2 / P.lamp / P.tramp, shows v4, hue = (tt - fa.erupt) * 0.25 (= chorus). Seam 77.74 | 77.757 出发 now matches.
- Next: verify Jade timing strip 69-72.2, dust at 77.733, identity checks (flag-off 31 stills; 3D on vs off), pairs + strips.
- Run-in tuned: momentum 3x (decay 0.5 s), Max hops down at tower.x0 + 52 (course DX param; courseEv updated). strip: strip_run_after.png
- turn gate Hanzi2D meshes: depthTest/depthWrite on (the bent 一 ramp passes in front again). turn_ui.js: flag-only fix for
  'LOADINGundefined' at 79.867 (dots index -1).
- Identity (before turn_ui / depth fix): flag-off 31 stills == base_off; 3D 83/86/86.5/90/120 on == off (also in a mixed list with 72.5/78.6).
- Next: re-run identity after the last edits, final pairs, report.

## HAND-BACK STATE (final)
- Identity on the final tree: flag-off 31 stills (41.2-86.0) byte-identical to ident/base_off (+ 79.867 rendered); 3D 83/86/86.5/90/120
  flag on == flag off (ident/end_3d_on vs base_3d_off) and in the mixed list (mix_on vs mix_off).
- Proof: pairs/t*_v3_v4.png (left v3 = before/, right v4 = after/), pairs/zoom_t79.0_v3_v4.png; strips strip_run_after.png /
  strip_run_before.png (v3 video frames), strip_seam_pair.png (rows: v3 / v4 77.633-77.733, then the seam), strip_turn_after.png,
  strip_hatch_after.png. PixelLab gens: 0.
- Files edited: src/scenes/act2/chorus.js, art_hi.js; src/scenes/act3/turn.js, turn_props.js, turn_ui.js. core/: none.
- Still weak: ground colour still changes at the seam (chorus greyed by the colour script, turn strip saturated brown); Max / Charlie
  pass close after the tower (70.3-70.5); chips' paperclip still reads as a "0"; deep-dirt strata are regular.

## v4b follow-up (coordinator: hard-edged black boxes in the calm hatch, pairs/t57.6)
- art_hi.js: hatchFadeHi(col, seed, keep, base) + atlas tiles h48r{i}_f{0..3} (calm wash + front strokes kept 0.8..0.2, dropped a whole
  stroke segment at a time) and h48r{i}_p{0..3} (sparse front strokes only, 0.45..0.08). chorus.js (HI only): behind the front a cell
  steps through _f0.._f3 over ~0.14 s (0.035 s / tier, per-cell hash jitter h01) before the calm _1; ahead of the front, cells within
  ~64 units get _p strokes over the graphite residue. Result: irregular stroke-like feather, calm interior kept (after/t57.8.png).
- Pairs refreshed: pairs/t{56.5,57.6,58.5,59.7}_v3_v4.png. Flag-off 56.5 / 57.6 / 59.7 / 60.5 == base_off (ident/end_off55).

## v4c: act1's rainbow stream wired (coordinator)
- Only use in scenes/act2: chorus.js functions touch (Jade 'draw_rainbow', FUN - 0.25 .. FUN + 0.6 = ~57.1-57.9 s). chorus imports
  rainbowStream from ../act1/art_hi.js; `const rb = await rainbowStream(ctx.lib)` after the jade Actor; `if (rb) rb([jade], t)` right
  after setJade. Null with the flag off. (turn.js draw_rainbow uses are the 3D whistle phase: not touched.)
- Pair: pairs/rainbow_t57.6_before_after.png + pairs/rainbow_t57.6_zoom.png. Flag-off 56.5 / 57.6 / 59.7 == base_off (ident/end_off_rb).
