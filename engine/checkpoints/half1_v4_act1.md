# half1_v4 / unit act1 — checkpoint

Brief: docs/half1_v4_brief.md (rules: docs/half1_v3_brief.md). Owner: engine/src/scenes/act1/*. Proof: engine/out/dev/half1_v4/act1/.
Helpers: out/dev/half1_v4/act1/still.sh (flag on), still_off.sh (flag off). before/ = frames from out/review/half1_pl_v3.mp4.
Work dir for new art: assets/sprites/pixellab/act1_hi/_work/v4/ (uploads.txt = upload refs).

## Baselines
- flag-off baseline (current tree, before any v4 act1 edit): out/dev/half1_v4/act1/base_off/ (23 stills, same list as v3).

## PixelLab jobs
- P1 chain link 32px from_style (10 gens): dde9833b-a22f-475d-8532-1113e2fff1ef
- P2 rainbow ribbon 64px from_style, Jade hi crop as style (10 gens): 0db23f4d-8b56-4a34-8d9f-99c07d881f1f

## Plan
1. 0:24 chain: PixelLab link (grey, palette-tinted to hyperlink blue / visited purple at build time), face-on/edge-on alternation,
   pre-rotated angle buckets so links follow the curve; same path, same cs tag on linkBatch, same animation.
2. 0:28 rainbow: scene-local override of the core fx quad (host._fxQ) with an animated shaded strip (kaizo only; core asset untouched).
3. Rest of the act1 weak list.

- P3 chain link 16px from_style (10 gens): b944c663-45e3-4262-8598-9b101e12a927 -> PICKED link16/c4.png
- ALL downloaded: _work/v4/link/ (P1, 26 px links, too big, unused), _work/v4/link16/ (P3), _work/v4/rb/ (P2: rejected, Jade baked
  into every candidate + flat bands). Contact sheets _work/v4/_link.png, _link16.png, _rb.png. Gens used: 30.

## Status
- DONE (art): tools/sprites/act1_hi/build_v4.py (0 gens, deterministic) -> assets/sprites/pixellab/act1_hi/chain_v4.png (link16/c4 tinted
  to blue / purple ramps + derived 4-texel edge-on link, 13 rotation buckets) and rainbow_v4.png (8 frames x 62x52, same registration as
  props_hi/fx_jade_draw_rainbow.png; hand-authored shaded ribbon, travelling glint + ripple, dithered tail, sparkles). Previews _work/v4/_chain_prev.png, _rainbow_prev.png.
- DONE (wiring, kaizo.js, flag-only via hi): loadHi adds chain_v4/rainbow_v4; atlas 'ck{F|E}{b|v}{0..12}' (k 0.5); chain loop collects
  points into CK and draws edge links then face rings, bucket from the tangent of neighbours; same path/timing/cs tag (linkBatch).
  Rainbow: after the hero loop, Jade's actor/poseQ `_fxQ` showing the core fx tex gets rbTex + frame floor(t*12)%8 (kaizo only; core untouched).
- Stills after/after_{22.5,23.1,24.0,25.8,28.0,28.2,32.8}.png (first pass). In flight: re-render 22.5-25.8 after edge-link thinning + draw-order swap.
- NEXT: judge chain crop; pairs into pairs/; dense strips 22-26.5 and 27.5-29; then weak list (PAINT IT card cold_open.js + name cards
  paint_run_ship.js dens; press_start two-pose pop; save screen; lyric tile letters; hit-stop 25.62 lunge); identity checks vs base_off/.
- DONE: chain judged (edge links 4 texels, drawn under the face rings); proof pairs/pair_24.0.png, pairs/zoom_chain_24.0.png,
  clips/v4_23.3-26.3.mp4, strips/chain_23.3-26.3.png; rainbow clips/v4_27.4-29.4.mp4, strips/rainbow_27.4-29.4.png, pairs/pair_28.0.png.
- Refactor: rainbow swap lives in art_hi.js `rainbowStream(lib)` (loads rainbow_v4.png itself); used by kaizo.js AND paint_run_ship.js
  (the 4.2-4.9 PAINT shot had the same flat rainbow).
- paint_run_ship.js: 画出来 / 跑起来 / 上线 rows: TextSprite dens 4 at scale 2 (hasHiFont('fp12',4)), flag only. Hero words PAINT/RUN/SHIP
  left alone (px pixel font at animated stamp scale 3-4: no integer density fits; chunky arcade title by design).
- kaizo.js: 25.62 lunge = 2-frame hit-stop + 2.5 sink at the landing, then easeOutCubic over 0.1 s back to the rub line (was a 34-unit snap).
- press_start.js: Jade tap = 1.5-unit jab that recoils over 0.25 s, sing pose runs its 2-frame loop (t-driven) instead of frame 0.
- NEXT: render stills/strips for these (4.5, 11.1-11.9 strip, 25.55-25.85 strip, 28.0), then lyric tile letters, save screen candles/brick, identity checks.
- P4 save-screen torch 16px from_style (10 gens): 92204c45-2a75-4d2e-aac2-62d4801f1762 (in flight; total gens 40)
- REJECTED: 画出来 dens 4 (fp12 is a pixel font; @4 bake = identical blocks) -> reverted. P4 torch16 rejected (blobs).
- P5 torch 64px from_style (10 gens, total 50): 29230440-4a07-494e-89ce-202cbd479aa9 -> _work/v4/torch64/ (USED: body c0, flames c0/c5/c10).
- DONE save screen: tools/sprites/act1_hi/build_save_hi.py -> media/act5/tex/save02_pl/{bg,flame0-2}.png + layout.json keys merged
  (backup of the previous save02_pl in _work/v4/save02_pl_backup/). Shaded 2x bricks (48x16 texel period), dithered torch glow, PixelLab
  sconces (right one mirrored), approved panels kept pixel-exact. WARNING: build_save02.py --pl-jade rewrites layout.json (re-run build_save_hi.py after it).
- DONE lyric tiles: art_hi.js letterTileHi faux-bold double strike.
- Stills after/after_{7,9,15.3,28.0}. NEXT: identity checks (flag-off vs base_off; 3D half on vs off), pairs, hand-back.

## Identity (after all edits)
- flag-off: 23/23 stills (7-40.8) bit-identical to base_off/ (taken before any v4 act1 edit) -> now_off/.
- 3D half: 86.5 / 90 / 120 identical flag on vs off in a run that also sets up 5 / 12 / 16 / 30 (id3d/seq_*).

## Rainbow API (for act2 / anyone)
- Asset: assets/sprites/pixellab/act1_hi/rainbow_v4.png (served at /sprites/pixellab/act1_hi/rainbow_v4.png): 8 frames side by side,
  each 62x52 texels at 2x density (0.5 world units per texel), loop at 12 fps. Same canvas, frame size and registration as
  props_hi/fx_jade_draw_rainbow.png (pencil tip at texel (-2, 22) from the frame's top-left; the manifest anchor of that strip). Pre-coloured
  (PAL.rainbow picks) - draw it on a quad with userData.cs = 1 so the colour script keeps it.
- Module: `import { rainbowStream } from '../act1/art_hi.js'`; `const rb = await rainbowStream(ctx.lib)` in setup (null without --art2d pl,
  so flag-off is untouched; creates its texture under quietRandom). Per frame, AFTER the Actor / PoseQuad showing jade_draw_rainbow was
  set: `if (rb) rb([actorOrPoseQuad, ...], t)`. It finds the host's core fx quad (host._fxQ, made by core art2d fxShow, already cs-tagged),
  and only if it currently shows the jade_draw_rainbow fx texture swaps in rainbow_v4 at frame floor(t*12)%8. No core edits, no other effect.
- If a scene draws its rainbow some other way (its own quad, not the hero fx): use the png directly with the numbers above.
- Rebuild: .venv/bin/python -I tools/sprites/act1_hi/build_v4.py (0 gens).

## HAND-BACK STATE (complete)
Proof out/dev/half1_v4/act1/: pairs/pair_{4.5,9,15.3,24.0,28.0}.png (v3 | v4), pairs/zoom_chain_24.0.png, pairs/zoom_rainbow_28.0.png,
clips/v4_{11.0-12.4,23.3-26.3,25.4-26.0,27.4-29.4}.mp4, strips/{chain,rainbow,lunge,press}_*.png.
Files: scenes/act1/{kaizo,art_hi,paint_run_ship,press_start}.js; tools/sprites/act1_hi/{build_v4,build_save_hi,sheet_v4}.py;
assets act1_hi/{chain_v4,rainbow_v4}.png; media/act5/tex/save02_pl/{bg,flame0-2}.png + layout.json. No core/ edits. PixelLab 50 gens.
Skipped: crouch/landing art frames (not cheap: new hero frames for 3 heroes); PAINT/RUN/SHIP + 画出来 type (pixel fonts, scale-stamped:
no clean density); press_start pose pop only softened (needs an in-between frame).
