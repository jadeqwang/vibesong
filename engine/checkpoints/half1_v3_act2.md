# half1_v3 / unit act2 (41-86.4 s): checkpoint

Brief: docs/half1_v3_brief.md. Reference frames of v2: out/dev/half1_v3/act2/v2ref/ (1 fps stills s_NNN.png = 41 s + N-1, sheets).
PixelLab balance at start: 1531.75 left (468.25 used). Budget for this unit: 200.

## Shot-by-shot: what reads lower-fidelity than the PixelLab heroes (v2)
- 41.0-46.0 page sky: flat black + 1-unit grid; drifting page "clouds" (pg*: flat grey slab, single-tone lines, no edge shading);
  white platform pages (flat slab, 3 grey lines); big SPEC / TAB / 字帖 panels at 1x (blocky text, flat paper); "!" bang, dust puffs,
  updraft arcs, speed lines, magnifier dots all 1x. Void objects (PixelLab) and the small in-hand pages are fine.
- 46.0-52.6 prompt: dashed selection line at the floor (1x dashes), gizmo box (UI layer; core's panel).
- 52.6-55.7 blueprint answer: `bp` dashed squares with a centre dot, `bpHi` flat filled squares: 1x, single tone.
- 55.7-57.4 fixtures sweep: diagonal hatch fill is 1-unit lines (moire, flat); fixture tiles = flat light slab + 6 ticks; play-button
  switches, lift, door, spring = flat grey boxes; FIXTURES block letters 1x; sweep crumbs 1x; giant pencil prop is 1x (core Pencil).
- 57.4-61.3 functions / ohs: rainbow hatch (same 1-unit lines); grass / dirt tiles (greyed) flat with blobby specks; flowers
  (greyed = the "skull markers") 1x; wires = 2-unit dots; switch on / hit; impact star; sparkles; lift arrows; brick blocks flat;
  open door flat.
- 61.3-67.8 goes: sound rings = 2-unit dots; `spawn` white square pop (no settle); rainbow `cblk` blocks flat; Jade's paint trail dots.
- 67.8-72.1 build run: big flat ground, pit spring, lamp post (flat dark box), pressure plates + wires 1x.
- 72.1-77.76 出发: chant row Hanzi (UI font x2: 4x4 blocks), EXIT text, wireframe cubes (1-unit lines), rainbow 出发 (smooth-edged
  blobs, no outline / shade), strum arcs (dots), notes drawn at s:2 (4x4 blocks), lamp, plates, debris.
- 77.76-80.8 turn 2D phase: same ground / lamp / 出发 / cubes; white 一笔一画 brush Hanzi; hat trampoline + stair blocks + tube (old art).
- Motion: see "Motion list" below (written by the motion pass from dense strips).

## Plan / architecture (all behind ART2D pl; flag-off builds the same THREE objects)
1. `core/fx.js` (additive): Atlas.add(name, cv, anchor, k) + Batch.draw scales by entry.k -> 2x canvases drawn at 0.5.
2. `scenes/act2/art_hi.js` (new): 2x redraws of every Act II procedural canvas, same designs, graphite shading (3-5 tones, outline,
   highlight / core shadow, paper tooth, pencil hatch). chorus.js registers them first under the same atlas names (Atlas.add keeps the
   first), Quads keep their flag-off texture object and get `material.setMap(hi)` (a Quad's world size is independent of texel count).
3. `scenes/act2/void_bg.js` (new): patches the BlueprintBG material in place (no new THREE objects): layered grids with parallax,
   ticks, coordinate glyphs, guides, dithered falloff; shared by chorus, launch_set and the turn's 2D phase so the 77.757 seam matches.
4. Motion pass with core/motion2d.js after the art.

## Status
- [in flight] art pass (fork A): art_hi.js + wiring. void pass (fork B): void_bg.js, Hanzi, turn 2D phase.
- [todo] motion pass. identity checks. before/after pairs + clips. hand-back.

## Motion list (fork C, from dense strips of v2: out/dev/half1_v3/act2/motion/v2strips/)
- Runs: every run frame came from beat time (`beatAt * 4`), so feet slid at all speeds (huddle 60 u/s, sprints 240 u/s, and a 2.5 s slow glide to the start line).
- Jumps: bare parabolas (drops as straight lerps + bump), frame flip at q 0.5, no crouch / hang / landing give, no contact effect.
- Identical phase: Charlie and Max jump as one on ENTER; huddle run-in / burst-out exact mirrors; course followers = pure time delays.
- Starts / stops: constant-velocity lerps (Max's door walk, LEAVE sprints start at full speed, followers stop dead at their marks).
- Spawns: tiles / chunks / switches appear on a 2-frame white square with no settle.
- Contact: only 1x `dust` on the three page landings, the descent and Charlie's stomps. None on the course, plates, ENTER, slam, switches.
- Camera: rigid `Jade.x + 34 / + 30` tracks (S3, S4 start, build run), integer 1-unit shake of fixed length.

## Fork C (motion) — DONE (chorus.js only; all behind `MV = ART2D_PL`)
- heroState = heroRaw (old choreography, flag-gated tweaks) + polish: run frames from integrated distance (`gait`, 1/60 fixed step from T0,
  memoised; stride J 50 / C 44 / R 44, stretched above 2.5 cycles / s), 1-unit crouch 2 frames before take-off and give 2 frames after landing.
- `arc()`: apex hang (exp 2.6) + gravity-shaped drop / climb; same take-off / landing time and place.
- Stagger: huddle in / out (Charlie first, Max 0.1-0.12 s later), ENTER jump (Charlie +0.12 s h 11, Max +0.17 s h 7), course (Charlie lands
  tower x0+20 with a 54 arc; each hero brakes to their own mark at ~80 u/s average with easeOutQuad instead of stopping dead / gliding 2.5 s).
  Jade waits at the line in `drum` frame 0 (not the singing pose) until SHOUT. Max's door walk eased; LEAVE sprints accelerate.
- Spawn settle `SET()` on core tiles, switches (+ a click nudge), door, hat-seeded chunks (rippling out from the hat). Whole units (Batch snaps).
- ContactFX layer `cfx` (table `CONTACTS`): landings, take-off dust, skids, spring rings, launch streaks, switch stars, hat `poof`, slam star.
  Old 1x `dust` calls skipped under the flag.
- Camera: `camS3` / `camRun` damped follows with look-ahead; trauma shake (`SHAKES`; slam allowed after the last red, zero from 77.66).
- Not done: hit-stop (would warp `u` against t-driven bar / notes), sub-unit positions (Quad.place and PixelCamera still round to whole units:
  core's item), the turn's 2D-phase heroes (voxel path shared with 3D, fork B still in those files), UI chip pops, plates (launch_set).
- Known: the slam's landing dust (life 0.4 s) can still show its last frame at 77.757; jump strips have only rise / fall frames (no crouch art).
- Clips out/dev/half1_v3/act2/motion/m_*.mp4 (+ m1_67.3-71.5.mp4, rendered before the stop-pace tweak), strips v3_*.png vs v2strips/v2_*.png.
- Flag-off: 17 stills (41.2 ... 77.4, motion/off/) byte-identical to ident/base_off/.

## Fork A (art) — DONE
- `src/scenes/act2/art_hi.js` (new): 2x canvases, same designs / hexes: fix, fix1, grass0-2, dirt0-1, brick, cblk0-11, spawn (+ spawn1 / spawn2
  bracket frames registered but not drawn by anything yet), bp / bpHi, dash, bang, spring0 / 0a / 1a, door0-2 / doorG, liftA / liftG,
  sw{1,2,3}{off,on,hit} / swG, wire dots, arrowUp, impact / impactS, pg0-11, cube / cubeD, h48g* / h48r* pencil hatch, note8 / note16 (4x canvas,
  k 0.25, because the scene draws them at s: 2), wup*, speed*, flowers, particles (puff1-5, spark, crumb0-2, px2 rounded).
  Quad textures: platformPageHi, copybookPageHi (Kai face thresholded to texels: `await readyHi()`), specPageHi, tabPageHi, plateHi, lampHi,
  wireStripHi, cubeHi, blockTextHi (FIXTURES / FUNCTIONS at cell 4).
- Wiring: chorus.js (`HI`, `hiTex`, registerParticlesHi + registerAtlasHi before the procedural adds; setMap on pagePlat / readQ / fixQ / fnQ),
  launch_set.js (plates, wires, lamp, cubes). Flag-off still builds every old texture; hi textures are made under quietRandom.
- Anchors: all hi atlas anchors are exactly 2x the old ones, so no draw site changed. `h48r*_0` stays empty (old alpha 0x33 was discarded too).
- Left 1x: prompt box / chips / ENTER key / check badge (UI layer, core), EXIT text + chant row (fork B / core), `px1` dots, rope, the core Pencil prop,
  thrown-hat / boomerang (already props_hi), tiles2 trial shader untouched (still off).
- Stills out/dev/half1_v3/act2/art/t*.png (19 times), pairs out/dev/half1_v3/act2/pairs/art_t*_v2_v3.png. PixelLab gens used: 0.

## Fork B (void + turn) — DONE
- `scenes/act2/void_bg.js` (new): `upgradeVoid(mat)` / `voidUpdate(mat, cam, dens)` patch the BlueprintBG material in place (chorus.js `bgq`,
  launch_set.js when it owns a background); `upgradeVoidWall` / `voidWallUpdate` do the same for the turn's 3D void wall (P.voidWall, material only).
  Look: 3 near-black tones in a view-locked Bayer falloff; parallax 0.25 registration crosses (80 u); parallax 0.5 dotted grid (48 u); world-locked
  8-u dots, 32-u lines, 128-u lines with crosses and tile coordinates ("x:y", 3x5 texel digits, zoom >= 1 only); two dashed guides.
  Everything is evaluated per OUTPUT BLOCK (origin = snapped camera bottom-left, size 1 / (dens * zoom)): lines are one block wide at any zoom,
  no dropouts in the 45.2-46.2 descent or the 66-67.8 pull-back (clips + strips in out/dev/half1_v3/act2/void/).
- Turn 2D phase: the wall shows the same canvas (stage = turn + (200, 60)); each tile fades to the old shader as it breaks loose (vS 0 -> 0.25), so
  the shatter and everything after are the old look. The turn's 3D look quantises to its own palette, so the wall keeps the flat base tone (no
  falloff) and carries grid luminance on the void hue; the 77.74 | 77.76 seam matches in structure (void/seam.png), lines slightly warmer after.
- `turn_props.js` `swapHi(on)`: 2x textures for the graphite stair bricks + the 一 stroke (`graphiteBrickHi`), pressed plates / wires / gizmo cubes
  (art_hi.js plateHi / wireStripHi / cubeHi), swapped onto the SAME materials only while t < impact (80.815) and reset in W.reset.
- `core/hanzi2d.js` (additive): uniform `uPix` (default 0). 1 = rainbow in 12 dithered hue bands, dark outline cell, light inner rim. Set on 出发
  (launch_set.js) and 来 (chorus.js) when `st.dens > 1`. core has "Hanzi2D strokes" on its next list: if core doubles the voxel cells, keep uPix.
- Checks (1280x720, same still list as the baseline run): flag-on 83.0 / 86.0 / 86.5 / 90.0 / 120.0 byte-identical to ident/base_3d;
  flag-off 41.2 56.5 74.0 77.4 77.9 78.6 79.5 80.5 81.2 83.0 86.0 byte-identical to ident/base_off. NOTE: 3D stills are only comparable when the
  still list is the same (the seeded RNG depends on which scenes were set up before): rendering them after 2D stills in one call gives DIFF.
- Open / weak: the turn's ground strip, lamp, hat trampoline and voxel 出发 / 一笔一画 are shared 3D-world props (act3/world/props.js, not ours):
  still old art in 77.76-80.8; the lamp and ground change look at the seam as they did in v2. To lift them, add [material, hiTex] pairs to
  `hiList` in turn_props.js (P.lamp / drawn strip maps) using art_hi lampHi / grassHi / dirtHi. Chant row + EXIT text: core is redoing UI type
  (already hi-res in renders), nothing done here. Grid tone under the turn's palette is not pixel-equal to the chorus side.
- Pairs: out/dev/half1_v3/act2/pairs/void_t*_v2_v3.png, turn_t*_v2_v3.png. PixelLab gens: 0.

## Integration (parent, after forks A / B / C) — DONE
- Combined stills (all three passes): out/dev/half1_v3/act2/final/t*.png; `v2 | v3` pairs of the combined state: pairs/final_t*_v2_v3.png
  (pairs/art_*, void_*, turn_* are each fork's own, some predate the other passes).
- Clips of the combined state: out/dev/half1_v3/act2/clips/act2_v3_{41-56,56-72.2,72.2-86.4}.mp4 (720p, audio).
- Identity, run at the end on the combined tree (720p): flag-off 31 stills 41.2-86.0 byte-identical to ident/base_off (rendered before
  any act2 edit); 3D half 83.0 / 86.0 / 86.5 / 90.0 / 120.0 byte-identical flag on vs flag off (ident/end_3d_on vs end_3d_off).
  Note: 3D stills only compare equal when rendered with the same still list (noise state depends on the call).
- PixelLab: 0 generations used by this unit (balance unchanged by us: 1531.75 at start).
- Open / weak: see the hand-back list in the fork sections (hatch field still busy at 55.7-61; chant row + EXIT text are UI text = core;
  turn ground / lamp / trampoline / voxel 出发 are shared 3D props, still old art, look changes at the 77.757 seam as in v2;
  Jade reaches the start line ~1.3 s earlier and waits (motion pass); no hit-stop; sub-unit placement needs core's Quad / camera snapping;
  hanzi2d `uPix` may need reconciling with core's Hanzi work).
