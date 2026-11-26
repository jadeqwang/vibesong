# half1_v3 / unit act1 (6.7-41 s) — checkpoint

Brief: docs/half1_v3_brief.md. Owner files: engine/src/scenes/act1/*. Assets: assets/sprites/pixellab/act1_hi/. Scripts: tools/sprites/act1_hi/.
Proof: engine/out/dev/half1_v3/act1/ (v2ref/ = frames pulled from half1_pl_v2.mp4).
PixelLab balance at start: 1531.75 remaining. Budget 200.

## My shot list (what reads lower-fidelity than the PixelLab heroes in v2), by time
- 6.7-11 save screen: baked illustration layers, consistent with itself; candles/bricks chunky but a different "screen" (UI). Low priority.
- 11-13.8 press start: PaperBG dither is 2x2 blocks (floor(vW)); Hanzi strokes blurry soft blobs (core Hanzi2D); START button + PRESS = 1x UI
  panel/font; the 一 ledge Jade stands on = blur blob; sparkles 1x plus; no ambient life; Jade pops between two poses; camera static until dive.
- 13.8-14.5 dive: the giant 一 is huge blocks (zoom 26 on a 1x stroke texture); level card 1x.
- 14-16.7 room 1: skyline = 1 px line hills + flat diagonal hatch + line-only arches/columns/cypress, no tone, 2x2 blocks; lyric letter tiles 1x font;
  flowers 1x (flat 2-colour); crate 1x; speed lines / sparkle crosses 1x; bloom sparkles; floor body bricks are fine but flat (no depth shade under cap);
  heroes: identical run phase offsets, feet slide (frame from x/7 not matched to stride); crate jumps have no squash / anticipation; camera rigidly locked.
- 16.7-17.8 freeze + re-hit: erased edge = hard ragged step, erased area flat white; rub streaks 1x; "!" 1x (core props); chord arcs 1x; Eraser arrives with
  no weight (slide + 1 px shake).
- 18-20 blossoms bridge: letters 1x 4-px cells; petals 3x2 px; pillar 1x; hat trampoline ok (hi); BOING text 1x.
- 21.4-25.5 chasm: near pillar + far column 1x; chain links 1x; 'linked' label 1x; life sign + "life" block letters 1x; post (Hanzi blur).
- 25.4-27.5 surge: crumbs hi; sweat / bang 1x; landing on life has no puff weight.
- 27.5-31 colour: colour caps 1x flat; SQUEAK burst 1x; thought bubble 1x; tip banner UI.
- 31.3-34.3 draw-ahead: 一 platforms blur blobs; pencil cursor (core); checker tiles = flat blocks; spring 1x; wall + door 1x; torn page edge 1x.
- 34-41 void: grid 1 px at 1x; cubes / checker squares / lorem 1x; extruded words = fp12 x3 (6x6 texel blocks); bubble (core); axis gizmo UI; 未来 ok-ish (Hanzi).
- Motion all through: linear x lerps in set pieces (rejoin, runTo), parabolas with 2-frame jump, no landing squash/dust on most hops, camera = lead x - 36 exactly.

## Plan / status
1. [in progress] backgrounds: act1_hi/bg_{sky,far,mid}.png layered graphite parallax, hi paper shader, under-floor shading, press-start bg.
2. [todo] props at 2x.
3. [todo] motion (core/motion2d.js).

## PixelLab jobs
(appended below)
- style refs (uploads, 3 days): assets/sprites/pixellab/act1_hi/_work/style/uploads.txt (built by tools/sprites/act1_hi/style.py)
- J1 aqueduct 256 (10): 6c871f1b-7e95-4d7e-8470-7192f739b515
- J2 temple 256 (10): bb5f2530-8077-4553-b4a7-98b0531b0c8a
- J3 hills 128x4 (10): 0451f1e0-c4e2-46bc-af72-9ca213e7f64d
- J4 ruin pieces 128x4 (10): 0a54970c-fd11-45c2-9397-3460ccb8d1de
- J5 clouds 128x4 (10): 08fb4be0-ce74-4d8e-b025-51cc547daa09
- J6 flowers 32x64 (10): a2f43ccf-1b8e-46c2-b01f-5279566a4a2f ; J7 props 64x16 (10): d4eda03f-c8b5-485c-a74e-417e633887c6
- ALL 7 DONE + downloaded to act1_hi/_work/gen/{aqueduct,temple,hills,ruins,clouds,flowers,props}/ (sheets _*.png). All on-style, usable. 70 gens so far.
- flag-off baseline stills (before any act1 edit): out/dev/half1_v3/act1/base_off/off_*.png (23 stills, 1280x720)
- J8 console/cartridge/play switch 128x4 (10): 40218aed-e4d4-4a31-a28e-ebdfdce0a639 (for paint_run_ship 4.19-6.75; in flight)

## Done so far (all behind st.dens > 1 = art2d 'pl'; old THREE objects still built, new ones under quietRandom)
- tools/sprites/act1_hi/{style,build_bg,build_props,sheet}.py -> assets/sprites/pixellab/act1_hi/*.png + props.json (rebuild any time, 0 gens)
- engine/src/scenes/act1/art_hi.js (NEW): loadHi, PaperHiBG (2x tooth, soft dithered rub edge + ghost strokes), ParallaxLayer (ragged dithered
  Eraser clip), scale2x, letterTileHi, addParticlesHi, speedLineHi, blossomLetterHi, petalCanvasesHi, extrudedCharHi, cubeCanvasHi, lifeSignHi.
- kaizo.js: bg layers sky 0.08 / far 0.2 / mid 0.5 (old hills + ruins hidden), PaperHi, shaded floor fill, hi flowers / caps / crate / pillar / links /
  petals / letter tiles / blossoms bridge / life sign + letters / wall + door / spring / torn edge / void words + cubes / "!" (core bangCanvasHi) /
  thought / burst / sweat / checker tiles; batches on the 640 grid; void = act2/void_bg.js upgradeVoid (same canvas as Act II).
- common.js act1Atlas(lib, hi): 2x particles, speed lines, arcs, small flowers registered first under the old names (k 0.5).
## Next: press_start + paint_run_ship art, then motion pass (kaizo camera / runs / jumps / contact FX), identity checks, pairs + clips.
- J8 DONE (console c0, play button c2 used; lever c3 unused). J9 cartridge 64x16 (10): a10907d0-1029-4d76-8bd8-c765ec4c7a0a DONE (c4 used).
  PixelLab gens used by this unit: 90 (9 calls x 10).

## Done (second block)
- press_start.js: PaperHi + 2x particles (Hanzi / START / text are core's and already 2x).
- paint_run_ship.js (4.19-6.75, a 2D game scene the brief's critique skipped): PaperHi (shot A), sunburst rays on the fine grid (shader patched in place),
  shaded floor, 2x flowers / particles / arcs, PixelLab play button (off / on), console (LED on), cartridge sliding INTO the console slot (console front
  redrawn over it), name plates rebuilt at 2x with core's hi-density type (introPlateHi).
- kaizo.js motion pass (MV = flag): camera = critically damped follow in SCENE time u (freezes / stutters with the party; look-ahead 2/omega keeps the
  old framing in a steady run) + trauma shake with per-event weights (SHK); jump arcs with apex hang (HANG 2.5: course jumps and every arc()), 1-unit
  crouch before take-off and give after landing on course jumps, Jade's flip rotation eased; catch-up runs accelerate (EIN); time-driven run frames on
  the crate / ledge replaced; contact FX table buildFX() (take-off dust + landings for every hero x course jump not under an override, set-piece
  landings, skids at the chasm stop and for the Eraser's arrival / leap, rings on hat / spring / trampoline / word slams, impact stars on chord hit,
  lunge, leap, squeaks); Eraser: brakes with a rock-back on arrival, 2-frame hit-stop + sink when it lands the leap; pops (BOING, "!", thought) settle.
- void (34-41): act2/void_bg.js editor canvas on kaizo's BlueprintBG (import from act2: read-only use), 2x word blocks, cubes, axis gizmo.
## Identity: flag-off 23/23 stills identical to base_off (after all edits). 3D-half on vs off: see hand-back.
## In flight: clips out/dev/half1_v3/act1/clips/v3_{04-14,14-27,27-41}.mp4, pairs out/dev/half1_v3/act1/pairs/.

## HAND-BACK STATE (complete)
- Proof (engine/out/dev/half1_v3/act1/): pairs/pair_<t>.png (40 x `v2 | v3`, 720p each side, 4.5-40.8 s); clips/v3_{04-14,14-27,27-41}.mp4 (720p, audio);
  strips/ (dense v2_* vs v3_* motion strips: crate jumps, Eraser arrival, run start, lunge, leap); v2ref/ (v2 frames); still.sh / clip.sh (re-render helpers).
- Identity (run after the last edit): flag-off 23/23 stills (7-40.8 s) bit-identical to base_off/ taken before any act1 edit, and 5/5 identical to the older
  art2d_pl r720 `_old` baselines (12.5 / 14.2 / 17.6 / 25.0 / 33.0). 3D half: 86.5 / 90 / 120 identical flag on vs off in a run that also sets up
  paint_run_ship, char_select, press_start and kaizo (id3d/seq_*; the solo 83-120 run is identical too). NOT verified: flag-off 4.19-6.75
  (paint_run_ship) has no pre-edit baseline; its flag-off path was only checked by reading the diff (hi = null everywhere).
- PixelLab: 90 gens (9 from_style calls). Account 1531.75 -> 1426.75 (three agents).
- No core edits. One cross-unit import: kaizo.js uses act2/void_bg.js (upgradeVoid / voidUpdate) so the void at 34-41 is Act II's canvas.

## Judged not worth doing / still weak
- Save screen 6.7-11: untouched (baked layers; consistent with itself).
- press_start: only the paper + particles are mine; Jade still pops between two poses, no ambient motion; the dive at zoom 26 shows huge stroke blocks.
- Far hills are scripted (hatched ridges), not PixelLab; their tree marks are blobs. Mid ruins repeat every 800 units of layer travel.
- Lyric floor letters (fp12@2) read thin; "life" block letters are outline cells; the thought-bubble flower is graded grey (untagged, as before).
- Missing-texture checker, sunburst, CheckerRect squares stay flat geometry (finer cells only).
- Motion: no crouch / land ART frames (1-unit dips only); hit-stop only on the Eraser's leap landing (the lunge at 25.62 keeps its old position jump
  from the arc end to the rub line); set-piece run frames still x / 7 for every hero (strides not tuned per strip); heroes other than Jade get no skid
  at stops; Eraser chase punches have no per-beat impact.
- Clips were rendered while core / act2 were still editing shared code: re-check after their hand-back.
