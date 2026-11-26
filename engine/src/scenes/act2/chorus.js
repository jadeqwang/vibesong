// ACT II · 41.028-77.757 · VOID / EDITOR (chorus 1 + build) · v5, game-design pass (docs/game_design_acts1-3.md)
//  41.03  CUT: the party rides Charlie's hat-parachute up into a sky of floating pages (Jade on the left boot, Max on
//         the right boot playing the updraft). Jade drops onto her page (41.45), Max onto his (41.86), Charlie
//         steers back and lands in the middle (42.28). Each grabs a page they'd really read: Jade 字帖, Charlie SPEC.
//  42.42  "stuff": Max's TAB blows out of reach; 42.70 Charlie's boomerang hat curves out, hooks it (43.12) and
//         drops it in Max's hands (43.54). 43.72 "read": all three read.  43.90-44.47 STOP = reading freeze.
//  44.47  the pages fold into the HUD as context chips (字帖 / tab / spec), one per beat; the pages carry them down
//         onto the editor canvas (46.05).
//  48.62  the prompt box lands with the chips attached; `// what do I need?` typed on "I just ask my-self",
//         `> level up reality` one word per syllable ("is" "that" "I"), ENTER on "need?" (52.62): "✓ on it", the
//         REALITY build bar docks (src/show/build_bar.js) and the answer sketches in as blueprints.
//  55.7   "the fixtures": the graphite pencil sweeps the gray level in (every block = +1 LINE OF CODE, +bar);
//  57.42  "the functions": the rainbow touch floods it alive (switches + their functions stay gray).
//  59.56 / 59.98 / 60.43  oh oh oh: Max's chord clicks switch 1 (spring: Jade bounces), 2 (lift: Charlie rides
//         up to his perch), 3 (door: Max walks through). +5% each.
//  61.30-67.78 "And everything goes from there": PAINT + RUN + SHIP in parallel, staged as three closer shots and a
//         pull-back: S1 Charlie pulls hat after hat and throws them (HUD 🎩 ×1 -> ×99; every landing seeds a gray
//         chunk: +chunk size LOC); S2 Max's sound rings make every COLOURED block they touch execute; S3 Jade runs
//         and paints the chunks Charlie seeds just ahead of her feet; S4 pull back: her rainbow floods the rest.
//  67.78  the build: the bar sticks at 99%; everyone runs right to the start line.
//  72.125 HARD CUT (shout) to the 出发 gate; three pressure plates: Max (从), Charlie (这里), Jade (出) -> exit open,
//         出 73.057 / 发 73.555 erupt; red lights 75.27 / 76.10 / 76.93; GREEN 77.757 = handoff (HANDOFF_77.md).
//  v45_lvl: Max's power chord presses ENTER (ENTER_V45); in the 出发 shot the REALITY bar only jumps on Max's strums
//         (LVL_V45: notes / bolt), last big strum = windmill jump + slam at 77.367; Charlie nods/stomps. See the LVL block.
// Timings / layout / every drawn block's frame: ./plan.js (shared with src/show/loc.js and src/show/build_bar.js).
import * as THREE from 'three';
import * as T from '../../show/timing.js';
import { locAt } from '../../show/loc.js';
import { BuildBar, buildAt } from '../../show/build_bar.js';
import { Stage2D, Z, ZUI } from '../../core/stage2d.js';
import { PAL } from '../../core/palette.js';
import { BlueprintBG, Atlas, Batch, addParticleSprites, dust, debris, sparkle, shake, freeze } from '../../core/fx.js';
import { Actor } from '../../core/sprites.js';
import { TextSprite, blockText, hasHiFont } from '../../core/text.js';
import { Quad, canvasTex, pixelCanvas, rect, loadImage, imageTex } from '../../core/gfx.js';
import { HUD, HUD_H, Subtitle, subtitleFor, panel } from '../../core/ui.js';
import { Hanzi2D } from '../../core/hanzi2d.js';
import { Pencil, flowerCanvas, FLOWER_COLORS, iconCanvas } from '../../core/props.js';
import { arcCanvas } from '../act1/common.js';
import { cubeCanvas } from '../act1/kaizo_art.js';
import * as A2 from './art.js';
import * as B from './b_art.js';
import { buildLaunchSet, LAUNCH } from './launch_set.js';
import { plan, CUE, LAY, FLOOR } from './plan.js';
import { upgradeVoid, voidUpdate } from './void_bg.js';
import * as A2H from './art_hi.js';
import { rainbowStream } from '../act1/art_hi.js';   // half1_v4: act1's PixelLab rainbow stream (null without art2d 'pl')
import { HANDOFF as A1HANDOFF } from '../act1/level.js';
import { mulberry32 } from '../../util.js';
import { art2dOpt, quietRandom, loadVoidObjects, propTex, propRec, ART2D_PL, JADETRANS } from '../../core/art2d.js';
import * as M from '../../core/motion2d.js';   // half1_v3 motion pass (flag-only: every use is behind MV)

// Jade holds both pencils through all of Act II -> hair DOWN in every strip (canon gate, checked on every set()).
const JADE_OK = new Set(['jade_sing', 'jade_drum', 'jade_draw_graphite', 'jade_draw_rainbow', 'jade_run_hairdown', 'jade_back_hairdown',
  'jade_back_hairdown_run', 'jade_read', 'jade_dangle']);

export async function setup(ctx) {
  const lib = ctx.lib, S = (x) => T.snap(x), B_ = (n) => S(T.beat(n));
  const P = plan();
  // (v4 Pass B, type unit: cut snap) the three "oh" hits (chord click, switch, sparkle, 0.45 flash, shake) land on the
  // nearest 8th of analysis/timing.json (59.643 / 60.061 / 60.478; frame-snapped -10 / +6 / -11 ms) instead of the sung
  // onsets 59.555 / 59.975 / 60.425 (they were 45-94 ms off the grid). Was: OHS = P.OHS
  const T0 = ctx.entry.t0, STOP = CUE.stop.map(S), OHS = P.OHS.map((e) => S(T.nearestBeat(e, 2))), SHOUT = S(CUE.shout);
  const GOES = S(CUE.goes), BUILD = S(CUE.build), ENTER = S(CUE.enter);
  // (v4 Pass B, type unit: cut snap) the "functions" touch (rainbow pencil, 0.45 flash, shake, sparkle, FUNCTIONS letters) lands
  // on the nearest 8th (57.345, frame-snapped 57.333 = -12 ms) instead of the sung onset (57.42, the cut read +88 ms off the grid).
  // plan.js's core flood still radiates from its own FUN (57.42), 0.09 s after the touch. Was: P.FUN everywhere below.
  const FUN = S(T.nearestBeat(P.FUN, 2));
  const SHOTS = [GOES, B_(148), B_(152), B_(156), BUILD];          // S1 Charlie, S2 Max, S3 Jade, S4 pull back
  // v48_chorus (docs/v48_brief.md A2, Jade 2026-10-21): chorus 1 was three sprites standing in a row in an empty void under the prompt.
  //   CHORUS_V48 = 'huddle' : after landing, Charlie and Max run in and huddle round Jade; they groove on the beat while she types
  //                (Charlie nods, Max strums), the camera pushes in to 1.6 under a raised prompt box; on "That's it" they burst
  //                back out to their posts; the fixtures sweep lays graphite hatching across the whole frame and the functions touch
  //                sends a full-frame rainbow wavefront (the same 800 px/s front that brings the level alive, plan.js tc)
  //                null : v4.7
  const CHORUS_V48 = 'huddle';
  const MV = ART2D_PL;   // half1_v3 motion pass (engine/checkpoints/half1_v3_act2.md, Fork C): eased / staggered moves, distance-driven run cycles, jump hang, contact effects, damped camera
  const HUD48 = CHORUS_V48 === 'huddle';
  const st = new Stage2D(ctx, { bg: PAL.void });
  const bgq = st.add(new BlueprintBG(), Z.BG); upgradeVoid(bgq.material);   // half1_v3: the editor canvas with depth (act2/void_bg.js; no-op without art2d 'pl')

  // ---------------------------------------------------------------- atlas
  // art2d 'pl' (half1_v3): 2x redraws of the Act II art (./art_hi.js) go into the atlas FIRST under the same names (Atlas.add keeps the
  // first entry; entries carry k = 0.5 world units per texel); the procedural adds below are then no-ops for those names.
  const HI = ART2D_PL; if (HI) await A2H.readyHi();
  const hiTex = (cv) => quietRandom(() => canvasTex(cv));
  const atlas = addParticleSprites(HI ? A2H.registerParticlesHi(new Atlas(2048)) : new Atlas(2048));
  if (HI) A2H.registerAtlasHi(atlas, { hud48: true });
  if (HI) [0, 1, 2, 3].forEach((v) => [2, 3].forEach((d) => atlas.add(`dirtD${v}_${d}`, A2H.dirtDeepHi(v, d), [0, 0], 0.5)));   // half1_v4: deeper dirt rows darker + stratified (tonal structure in the ground mass)
  const dirtNm = (col, r) => (HI && r >= 2 ? `dirtD${(((col * 5 + r * 3) % 4) + 4) % 4}_${Math.min(3, r)}` : 'dirt' + ((col + r) & 1));
  FLOWER_COLORS.forEach((c, i) => { for (let s = 0; s <= 4; s++) atlas.add(`flower${i}_${s}`, flowerCanvas(i, s), [2, 0]); });
  [8, 12, 16, 20, 24].forEach((r) => atlas.add('arc' + r, arcCanvas(r), [0, r + 1]));
  [6, 10, 14].forEach((L) => atlas.add('speed' + L, pixelCanvas(L, 1, (g, px) => px(0, 0, '#9ec2ff', L, 1)), [L, 0]));
  // v45_lvl: pixel notes (white fill, ink outline; tinted per hit) for Max's strums -> the REALITY bar
  atlas.add('note8', pixelCanvas(8, 10, (g, px) => { const I = PAL.ink, W = '#ffffff';
    px(4, 0, I, 3, 1); px(3, 1, I, 1, 6); px(4, 1, W, 1, 6); px(5, 1, W, 2, 1); px(7, 1, I, 1, 3); px(5, 2, W, 1, 2); px(6, 2, W, 1, 1); px(5, 3, I, 2, 1); px(6, 4, I, 1, 1);
    px(0, 6, I, 4, 4); px(1, 5, I, 3, 1); px(1, 7, W, 3, 2); px(1, 6, W, 2, 1); px(4, 7, I, 1, 2); }), [2, 1]);
  atlas.add('note16', pixelCanvas(11, 10, (g, px) => { const I = PAL.ink, W = '#ffffff';
    px(3, 0, I, 8, 1); px(3, 1, W, 7, 2); px(10, 1, I, 1, 2); px(3, 3, I, 8, 1); px(2, 1, I, 1, 6); px(3, 4, W, 1, 3); px(9, 4, W, 1, 3); px(4, 4, I, 1, 3); px(8, 4, I, 1, 3); px(10, 4, I, 1, 3);
    px(0, 7, I, 4, 3); px(1, 7, W, 2, 2); px(6, 7, I, 4, 3); px(7, 7, W, 2, 2); px(0, 6, I, 1, 1); px(6, 6, I, 3, 1); px(3, 6, I, 1, 1); }), [2, 1]);
  [6, 10, 14, 18, 22, 26].forEach((r) => atlas.add('wup' + r, B.waveUp(r), [r + 1, 0]));
  atlas.add('fix', A2.fixtureTile(0), [0, 0]); atlas.add('fix1', A2.fixtureTile(1), [0, 0]);
  [0, 1, 2].forEach((v) => atlas.add('grass' + v, A2.grassTile(v), [0, 0])); [0, 1].forEach((v) => atlas.add('dirt' + v, A2.dirtTile(v), [0, 0]));
  atlas.add('brick', A2.brickTile(0), [0, 0]);
  PAL.rainbow.forEach((h, i) => atlas.add('cblk' + i, pixelCanvas(16, 16, (g, px) => { px(0, 0, '#14121c', 16, 16); px(1, 1, h, 14, 14); px(1, 1, '#ffffff', 14, 2); px(1, 13, '#00000055', 14, 2); }), [0, 0]));
  atlas.add('spawn', pixelCanvas(16, 16, (g, px) => { px(0, 0, '#ffffff', 16, 1); px(0, 15, '#ffffff', 16, 1); px(0, 0, '#ffffff', 1, 16); px(15, 0, '#ffffff', 1, 16); }), [0, 0]);
  atlas.add('bp', pixelCanvas(16, 16, (g, px) => { for (let i = 0; i < 16; i += 3) { px(i, 0, PAL.gizmoBlue, 2, 1); px(i, 15, PAL.gizmoBlue, 2, 1); px(0, i, PAL.gizmoBlue, 1, 2); px(15, i, PAL.gizmoBlue, 1, 2); } px(7, 7, '#1f3d7a', 2, 2); }), [0, 0]);
  atlas.add('bpHi', pixelCanvas(16, 16, (g, px) => { px(0, 0, '#9ec2ff', 16, 1); px(0, 15, '#9ec2ff', 16, 1); px(0, 0, '#9ec2ff', 1, 16); px(15, 0, '#9ec2ff', 1, 16); px(1, 1, '#14306a', 14, 14); }), [0, 0]);
  atlas.add('dash', pixelCanvas(4, 1, (g, px) => px(0, 0, PAL.gizmoBlue, 2, 1)), [0, 0]);
  atlas.add('bang', pixelCanvas(9, 14, (g, px) => { px(1, 0, PAL.ink, 7, 12); px(0, 1, PAL.ink, 9, 10); px(1, 1, PAL.white, 7, 10); px(3, 2, PAL.red, 3, 5); px(3, 8, PAL.red, 3, 2); }), [4, 0]);
  atlas.add('spring0', A2.springCanvas(0, false), [7, 0]); atlas.add('spring0a', A2.springCanvas(0, true), [7, 0]); atlas.add('spring1a', A2.springCanvas(1, true), [7, 0]);
  [0, 0.5, 1].forEach((o, i) => atlas.add('door' + i, pixelCanvas(20, 30, (g, px) => { px(0, 0, '#14121c', 20, 30); px(1, 1, '#0d1430', 18, 29); for (let y = 4; y < 30; y += 5) px(3 + (y % 3), y, '#2b4a9a', 12, 1); px(1, 1, '#ffd23f', 18, 1); px(1, 1, '#ffd23f', 1, 29); px(18, 1, '#ffd23f', 1, 29); const w = Math.round(17 * (1 - o)); if (w > 0) { px(1, 1, '#a86a2a', w, 29); px(1, 1, '#c88a4a', w, 2); if (w > 6) px(w - 3, 15, PAL.yellow, 2, 2); } }), [10, 0])); atlas.add('doorG', A2.doorCanvas(0, false), [10, 0]);
  atlas.add('liftA', B.liftCanvas(), [0, 0]);
  atlas.add('liftG', pixelCanvas(32, 8, (g, px) => { px(0, 0, '#14121c', 32, 8); px(1, 1, PAL.g4, 30, 6); px(1, 1, PAL.g5, 30, 1); for (let x = 4; x < 30; x += 6) px(x, 3, PAL.g3, 2, 2); }), [0, 0]);
  [1, 2, 3].forEach((n) => ['off', 'on', 'hit'].forEach((s) => atlas.add(`sw${n}${s}`, B.switchBlock(n, s), [9, 9])));
  atlas.add('swG', pixelCanvas(18, 18, (g, px) => { px(0, 0, '#14121c', 18, 18); px(1, 1, PAL.g4, 16, 16); px(1, 1, PAL.g5, 16, 2); for (let y = -4; y <= 4; y++) px(7, 9 + y, PAL.g2, Math.round((4 - Math.abs(y)) * 1.3) + 1, 1); }), [9, 9]);
  ['wireG', 'wireOn', 'wireHit'].forEach((k, i) => atlas.add(k, B.dot(['#4a4a58', '#3ad06a', '#ffe14d'][i], 2), [1, 1]));
  atlas.add('arrowUp', B.arrowUp(), [3, 0]);
  atlas.add('impact', B.impactCanvas(14), [14, 14]); atlas.add('impactS', B.impactCanvas(9), [9, 9]);
  const PAGES = ['page', 'manual', 'forum', 'code'];
  for (let i = 0; i < 12; i++) atlas.add('pg' + i, A2.pageCanvas(PAGES[i % 4], i + 1), [0, 0]);
  [14, 18, 24].forEach((s) => { atlas.add('cube' + s, cubeCanvas(s, PAL.gizmoBlue, false), [0, 0]); atlas.add('cubeD' + s, cubeCanvas(s, PAL.gizmoBlue, true), [0, 0]); });
  // art2d 'pl': hi-res cap strips (2x texels) go into the atlas under the same names and are drawn at HS / BS = 0.5
  const hatHi = propRec(lib, 'charlie_hat_boomerang', 'chorus'), boomHi = propRec(lib, 'charlie_prop_boomerang', 'chorus'); const HS = hatHi ? hatHi.k * 0.75 : 1, BS = boomHi ? boomHi.k : 1;   // (thrown caps at 0.75: sized toward the cap on PixelLab Charlie's head)
  if (hatHi) for (let f = 0; f < hatHi.n; f++) atlas.add('hat' + f, lib.pl.frameCanvas(hatHi, f), [hatHi.east.w / 2, 0]);
  if (boomHi) for (let f = 0; f < boomHi.n; f++) atlas.add('boom' + f, lib.pl.frameCanvas(boomHi, f), [boomHi.east.ax, boomHi.east.h - 1 - boomHi.east.ay]);
  [0, 1, 2].forEach((f) => atlas.add('hat' + f, B.spriteFrame(lib, 'charlie_hat_boomerang', f), [8, 0]));
  { const sp = lib.get('charlie_prop_boomerang'); for (let f = 0; f < sp.n; f++) atlas.add('boom' + f, B.spriteFrame(lib, 'charlie_prop_boomerang', f), [sp.meta.anchor[0], sp.h - 1 - sp.meta.anchor[1]]); }
  const clouds = st.add(new Batch(atlas, 400), Z.PARALLAX);
  const back = st.add(new Batch(atlas, 4000), Z.BACK);
  const tiles = st.add(new Batch(atlas, 6000), Z.PLATFORM);
  // art2d 'pl+tiles2' (TRIAL, engine/checkpoints/art2d_pl.md): the ground tiles (fixture / grass / dirt / brick) in their own batch whose
  // shader adds fine-grid (640x360) pencil detail to the SAME 16 px tiles: ragged half-texel edges between rows, paper tooth, broken
  // 45 deg hatch strokes. Tile-local + a per-column seed (moves with the tile, no shimmer); amplitude uHi fades out before the 77.757 seam.
  const gTiles = art2dOpt('tiles2') ? quietRandom(() => { const b = st.add(new Batch(atlas, 6000), Z.PLATFORM); const m = b.material;
    m.uniforms.uHi = { value: 1 }; m.uniforms.uAtlas = { value: atlas.size };
    m.vertexShader = m.vertexShader.replace('varying float vWX;', 'varying float vWX; varying vec2 vLT; varying float vSeed; uniform float uAtlas;')
      .replace('vWX = w.x;', 'vWX = w.x; vLT = uv * aRect.zw * uAtlas; vec4 o = modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0); vSeed = fract(sin(floor(o.x / 16.0 + 0.5) * 12.9898) * 43758.5453);');
    m.fragmentShader = m.fragmentShader.replace('varying float vWX;', `varying float vWX; varying vec2 vLT; varying float vSeed; uniform float uAtlas, uHi;
      float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }`)
      .replace('vec4 c = texture2D(map, vUv);', `vec4 c = texture2D(map, vUv);
      if (uHi > 0.0) {
        vec2 tp = vUv * uAtlas; vec2 ctr = (floor(tp) + 0.5) / uAtlas; vec2 fc = floor(vLT * 2.0);
        if (fract(tp.y) > 0.5) { vec4 up = texture2D(map, ctr + vec2(0.0, 1.0 / uAtlas)); if (up.a > 0.5 && c.a > 0.5 && distance(up.rgb, c.rgb) > 0.02 && h2(vec2(fc.x + vSeed * 37.0, floor(vLT.y))) < 0.4 * uHi) c = up; }
        float tooth = h2(fc + vSeed * 91.0) - 0.5;
        float dg = mod(fc.x + fc.y + floor(vSeed * 7.0), 6.0);
        float stroke = (dg < 0.5 && h2(vec2(floor((fc.x - fc.y) / 5.0), fc.x + fc.y + vSeed * 13.0)) > 0.35) ? 1.0 : 0.0;
        c.rgb *= 1.0 + uHi * (0.08 * tooth - 0.10 * stroke);
      }`);
    return b; }) : null;
  const gT = gTiles || tiles;
  const props = st.add(new Batch(atlas, 1500), Z.PROP);
  const fx = st.add(new Batch(atlas, 6000), Z.FX);
  // v4 colour script (engine/COLOR_REQUESTS.md H5-H7, tags only, no timing): what Jade's rainbow pencil touches keeps its colour
  const cTiles = st.add(new Batch(atlas, 1500), Z.PLATFORM); cTiles.userData.cs = 1;   // H5: the rainbow chunk tiles
  const cFx = st.add(new Batch(atlas, 600), Z.FX); cFx.userData.cs = 1;                // H5: her paint sparks, launch trail, paint tip
  const cHats = st.add(new Batch(atlas, 200), Z.PROP); cHats.userData.cs = 1;           // (v43 hat) Charlie's hats (in flight / seeding chunks) + the boomerang: canon tan, never graded
  const lvlUi = st.addUI(new Batch(atlas, 300), ZUI.DIALOG + 3); lvlUi.userData.cs = 1;   // v45_lvl: the bar's hit sparks (UI px)
  const cBack = st.add(new Batch(atlas, 1200), Z.BACK); cBack.userData.cs = 1;            // v48_chorus: the rainbow wavefront behind the level (never graded)
  const FIX2 = HI && A2H.ACT2FIX === 'v1';   // act2fix v1 (engine/checkpoints/act2_fix.md): the duck stays + turns yellow on "functions"; Max's switches light up in colour
  const cProps = FIX2 ? st.add(new Batch(atlas, 60), Z.PROP) : null; if (cProps) cProps.userData.cs = 1;     // act2fix: the lit switches (never graded)
  const cWire = FIX2 ? st.add(new Batch(atlas, 400), Z.BACK) : null; if (cWire) cWire.userData.cs = 1;      // act2fix: the powered wires (never graded)
  if (HUD48) {   // v48_chorus hatch tiles: graphite paper (residue / sweep front) and rainbow hatch (front / fresh / settled) per hue
    const hatch = (col, a) => pixelCanvas(16, 16, (g, px) => { for (let i = 0; i < 16; i++) { px(i, (i * 1) % 16, col + a, 1, 1); px(i, (i + 8) % 16, col + a, 1, 1); if (a !== '33') px(i, (i + 4) % 16, col + a, 1, 1); } });
    atlas.add('h48g0', hatch('#c8c8d0', 'a8'), [0, 0]); atlas.add('h48g1', hatch('#d8d8e0', 'b8'), [0, 0]);
    PAL.rainbow.forEach((h, i) => ['33', '80', 'd8'].forEach((a, k) => atlas.add(`h48r${i}_${k}`, hatch(h.slice(0, 7), a), [0, 0])));
  }

  // ---------------------------------------------------------------- the launch set (end state, shared with Team B)
  const groundChunk = (x) => P.chunks.find((c) => c.kind === 'ground' && x >= c.x && x < c.x + c.n * 16);
  const set = await buildLaunchSet(st, ctx, { withBackground: false, withGround: false,
    platesFrom: Math.min(...Object.values(LAUNCH.party).map((x) => groundChunk(x).land)), lampFrom: P.chunks.find((c) => c.lamp).land });

  // ---------------------------------------------------------------- page sky props (B4 canvases, Jade-approved)
  const pagePlat = Object.fromEntries(Object.entries(LAY.read).map(([h, [x, y]], i) => {
    const q = st.add(new Quad(canvasTex(B.platformPage(48, i + 1)), 48, 10), Z.PLATFORM); if (HI) q.material.setMap(hiTex(A2H.platformPageHi(48, i + 1))); return [h, { q, x, y }]; }));
  const readCv = { jade: B.copybookPage(), charlie: B.specPage(), max: B.tabPage() };
  const readQ = Object.fromEntries(Object.entries(readCv).map(([h, cv]) => [h, st.add(new Quad(canvasTex(cv), cv.width, cv.height, { anchor: [0, 0] }), Z.ACTOR_FRONT)]));
  if (HI) { readQ.jade.material.setMap(hiTex(A2H.copybookPageHi())); readQ.charlie.material.setMap(hiTex(A2H.specPageHi())); readQ.max.material.setMap(hiTex(A2H.tabPageHi())); }
  const PROP_PG = { jade: 'prop_page_zitie', charlie: 'prop_page_spec', max: 'prop_page_tab' };
  const smallQ = Object.fromEntries(Object.entries(PROP_PG).map(([h, n]) => {
    if (lib.has(n)) { const sp = lib.get(n); return [h, st.add(new Quad(propTex(lib, n, 'chorus') || sp.tex, sp.w, sp.h, { anchor: [sp.meta.anchor[0], sp.h - 1 - sp.meta.anchor[1]] }), Z.ACTOR_FRONT)]; }
    const cv = readCv[h]; const q = st.add(new Quad(canvasTex(cv), cv.width, cv.height, { anchor: [Math.floor(cv.width / 2), cv.height - 1] }), Z.ACTOR_FRONT); q.setScale(0.45); return [h, q];
  }));
  const chute = lib.get('charlie_prop_parachute');
  const canopy = st.add(new Quad(propTex(lib, 'charlie_prop_parachute', 'chorus') || chute.tex, chute.w, chute.h, { anchor: [chute.meta.anchor[0], chute.h - 1 - chute.meta.anchor[1]] }), Z.ACTOR + 3); canopy.userData.cs = 1;   // (v43 hat)
  const boomSp = lib.get('charlie_prop_boomerang');
  const lai = await Hanzi2D.create('来', { size: 96, style: 'rainbow', shadowColor: '#0a1030', bold: 2 }); lai.setAll(1); st.add(lai.group, Z.PLATFORM + 1); if (lai.u.uPix && st.dens > 1) lai.u.uPix.value = 1;
  const CARRY = lib.has('charlie_parachute_carry');

  // ---------------------------------------------------------------- actors (Jade: canon gate below)
  const jade = st.add(new Actor(lib, 'jade', { name: 'jade', strict: false }), Z.ACTOR + 2);
  const rb = await rainbowStream(ctx.lib);   // half1_v4: the upgraded rainbow out of Jade's pencil on the functions touch (swaps the hero fx quad's texture only)
  const charlie = st.add(new Actor(lib, 'charlie'), Z.ACTOR + 1);
  const max = st.add(new Actor(lib, 'max'), Z.ACTOR);
  const has = (n) => lib.has(n);
  // art2d 'pl': void dressing, data-driven from assets/sprites/pixellab/void_objects/manifest.json (schema: core/art2d.js loadVoidObjects).
  // Story rule (Jade): the void holds only re-used terrain scraps and stray programming objects. Behind everything (Z.BACK); a grounded
  // piece appears when the ground under it exists; nothing right of x = -150, so the 77.757 seam into the turn (which has none) is clean.
  const PLC = !!(lib.pl && lib.pl.has('jade_run_hairdown_cycle') && lib.pl.has('jade_jump_hairdown'));   // art2d 'pl': real hair-down run cycle + jump (Actor maps 'run' / 'jump' with the pencil out)
  const VO = await loadVoidObjects();
  const voidDress = VO ? quietRandom(() => VO.placements.filter((p) => p.screen || p.x <= -150).map((p) => { const o = VO.objects[p.object];
    const q = st.add(new Quad(o.tex, o.w, o.h, { anchor: o.anchor }), Z.BACK); q.visible = false; const grounded = !p.screen && p.y == null, ch = grounded ? groundChunk(p.x) : null;
    const from = p.from != null ? T.snap(p.from) : !grounded ? -1e9 : p.x < LAY.core[1] ? P.FIX[1] : ch ? ch.land : 1e9;
    const core = !p.screen && (p.y == null || p.y === FLOOR) && p.x >= LAY.core[0] && p.x < LAY.core[1] && from < P.FIX[0] ? P.core.find((c) => c.kind === 'ground' && p.x >= c.x && p.x < c.x + 16) : null;   // standing where the fixtures sweep will draw: gone as the sweep reaches it
    return { q, o, p, from, to: p.to != null ? T.snap(p.to) : 67.78, X: p.x, Y: grounded ? FLOOR : p.y, ref: null, sweep: core ? core.t : 1e9 }; })) : [];
  // act2fix v1: the rubber duck no longer leaves at 55.9. It stays on the ground by Max to the end of the chorus' dressing (67.78), hops
  // when the fixtures sweep draws the ground under it, and goes grey -> yellow when the "functions" flood reaches it (wiped left to right
  // over 0.1 s, a white pop, a little hop). The yellow copy is its own Quad tagged cs (exempt from the colour script).
  if (FIX2) for (const d of voidDress) if (d.p.object === 'rubber_duck') { try {
    const img = await loadImage('/sprites/act2_fix/rubber_duck_yellow.png'); const cv = pixelCanvas(img.width, img.height, (g) => g.drawImage(img, 0, 0));
    const yq = quietRandom(() => st.add(new Quad(imageTex(cv), d.o.w, d.o.h, { anchor: d.o.anchor }), Z.BACK)); yq.visible = false; yq.userData.cs = 1;
    d.duck = { yq, hopT: d.sweep < 1e9 ? d.sweep : P.FIX[0] + 0.2, colT: S(P.FUN + Math.hypot(d.X - P.FUNC_C[0], d.Y + 8 - P.FUNC_C[1]) / 800) };
    d.to = 67.78; d.sweep = 1e9;
  } catch (e) { console.warn('[act2fix] yellow duck: ' + e.message); } }
  const setJade = (s) => {
    let anim = s.anim; if (anim === 'jade_read' && !has('jade_read')) anim = 'sing'; if (anim === 'jade_dangle' && !has('jade_dangle')) anim = 'drum';
    const strip = jade.stripFor(anim, true);
    if (!JADE_OK.has(strip)) throw new Error('Act II Jade canon: pencils in hand -> hair down, but strip ' + strip);
    jade.set({ facing: 1, ...s, anim, pencil: true });
  };
  const rawOr = (name, fb) => (has(name) ? name : fb);
  // jade_trans (--jadetrans v1|v1b; engine/checkpoints/jade_trans.md): 5 PixelLab in-betweens (12 fps) instead of the one-frame sing f0 <-> stand
  // (drum f0) pop. JT(k0) = the in-between strip and its frame for k = 0..4 frames into a sing -> stand move, or null when off / finished
  const JTS = JADETRANS && lib.pl && lib.pl.has('jade_sing_to_stand_' + JADETRANS) ? 'jade_sing_to_stand_' + JADETRANS : null;
  if (JTS) JADE_OK.add(JTS);
  const JT_N = 5, JT_FPS = 12, jtFrame = (dt) => (JTS && dt >= 0 && dt < JT_N / JT_FPS ? Math.floor(dt * JT_FPS + 1e-6) : -1);

  // ---------------------------------------------------------------- the level they build (FIXTURES / FUNCTIONS)
  const fxText = blockText('FIXTURES', { font: 'px', cell: 2, face: PAL.g2, hi: PAL.g3, lo: PAL.g0, edge: PAL.g0 });
  const fixQ = st.add(new Quad(canvasTex(fxText.canvas), fxText.w, fxText.h), Z.PLATFORM + 2); fixQ.place(-834, 45);
  // half1_v4: solid bevelled letters at 2x (A2H.blockTextSolidHi; v3 = A2H.blockTextHi, every font pixel a bevelled 4 x 4 cell = the 1x look)
  if (HI) fixQ.material.setMap(hiTex(A2H.blockTextSolidHi('FIXTURES', { face: PAL.g2, hi: PAL.g3, lo: PAL.g0, edge: PAL.g0 }).canvas));
  const fnHi = HI ? A2H.blockTextSolidHi('FUNCTIONS', {}, { gloss: true }) : null;
  const fnText = blockText('FUNCTIONS', { font: 'px', cell: 2 });
  const fnQ = fnText.letters.map((L, i) => { const c = PAL.rainbow[(i * 4) % 12]; const q = st.add(new Quad(canvasTex(L.draw({ face: c, hi: '#ffffff', lo: PAL.ink, edge: PAL.ink })), L.w, L.h), Z.PLATFORM + 2); q.userData.cs = 1; /* H6: the FUNCTIONS word is the stroke */ if (HI) q.material.setMap(hiTex(fnHi.letters[i].draw({ face: c, hi: A2H.mix(c, '#ffffff', 0.45), lo: A2H.sh(c, -0.35), edge: PAL.ink }))); return { q, x: -700 + L.x0 }; });
  const gPencil = st.add(new Pencil({ kind: 'graphite', len: 60 }), Z.FRONT + 2);
  const rPencil = st.add(new Pencil({ kind: 'rainbow', len: 60 }), Z.FRONT + 2);
  if (HUD48) { gPencil.scale.setScalar(2); rPencil.scale.setScalar(2); }   // v48_chorus: hero-size pencils for the sweep and the touch
  // blueprint answer after ENTER: the plan of the level sketches in, a quarter per beat
  const BPG = [B_(124), B_(125), B_(126), B_(127)];
  const bpAt = (x) => BPG[Math.min(3, Math.floor((x - LAY.core[0]) / 112))];
  const switchT = (i) => OHS[i];

  // ---------------------------------------------------------------- UI
  // (v4) no HUD (LINES OF CODE / portraits / the hat counter retired); ONE subtitle slot, bottom centre (core/ui.js SUB_*)
  const sub = st.addUI(new Subtitle(), ZUI.SUBS);
  const bar = st.addUI(new BuildBar(), ZUI.BANNER);
  const pauseLbl = st.addUI(new TextSprite({ text: '❚❚ READ', font: 'sk', color: '#9ec2ff', outline: '#05060d' }, { anchor: 'tl' }), ZUI.BANNER); pauseLbl.place(6, 176);
  // CONTEXT ASSEMBLY (44.5-47.7): the prompt box frames up out of blueprint gizmos while each reader's page flies into
  // it as an attachment chip, one per beat (CLICK); the box goes solid on beat 111 so 48.62 starts typing at once.
  const CHIPS = [['charlie', 'spec'], ['jade', '字帖'], ['max', 'tab']];
  const CLICK = { jade: B_(108), max: B_(109), charlie: B_(110) };
  const FOLD = Object.fromEntries(Object.entries(CLICK).map(([h, e]) => [h, e - 0.3]));   // a page leaves its reader
  const BOX_GIZMO = B_(107), BOX_EDGES = [B_(107), B_(108)], BOX_SOLID = B_(111);
  // the prompt box, staged like mock B5 but bigger: 290x66 centred over Jade; the command line at 2x
  const PB = { x: 15, y: HUD48 ? 108 : 84, w: 290, h: 66 };   // v48_chorus: raised so the pushed-in huddle fits under it
  const chipQ = CHIPS.map(([h, lab]) => { const cv = B.chipCanvas(lab); const q = st.addUI(new Quad(canvasTex(cv), cv.width, cv.height), ZUI.DIALOG + 1); if (HI) q.material.setMap(hiTex(A2H.chipHi(lab))); return { h, q, w: cv.width }; });   // half1_v4: 2x chip (b_art 1x)
  { let x = PB.x + 7; chipQ.forEach((c) => { c.inBox = [x, PB.y + PB.h - 17]; x += c.w + 4; }); }
  const box = st.addUI(panel(PB.w, PB.h, 'dialog'), ZUI.DIALOG);
  const bpFill = st.addUI(rect(PB.w - 2, PB.h - 2, '#0a1840', 0.55), ZUI.DIALOG); bpFill.place(PB.x + 1, PB.y + 1);
  const edges = [0, 1, 2, 3].map(() => st.addUI(rect(1, 1, '#4f8bff'), ZUI.DIALOG + 0.2));
  const gizmos = [[PB.x, PB.y], [PB.x + PB.w, PB.y], [PB.x, PB.y + PB.h], [PB.x + PB.w, PB.y + PB.h]].map(([x, y]) => { const q = st.addUI(rect(5, 5, '#9ec2ff'), ZUI.DIALOG + 0.3); q.place(x - 2, y - 2); return q; });
  const l1 = st.addUI(new TextSprite({ text: '', font: 'fp12', color: '#7aa08a' }, { anchor: 'bl' }), ZUI.DIALOG + 0.5);
  const l2 = st.addUI(new TextSprite({ text: '', font: 'fp12', color: PAL.termGreen }, { anchor: 'bl' }), ZUI.DIALOG + 0.5); l2.setScale(2);
  const cursor = st.addUI(rect(5, 9, PAL.termGreen), ZUI.DIALOG + 0.6);
  const entQ = [false, true].map((p) => { const q = st.addUI(new Quad(canvasTex(B.enterKey(p)), 15, 13), ZUI.DIALOG + 0.6); q.setScale(2); if (HI) q.material.setMap(hiTex(A2H.enterKeyHi(p))); return q; });   // half1_v4: 4x (drawn at s 2)
  const ckQ = st.addUI(new Quad(canvasTex(B.checkGlyph()), 8, 7), ZUI.DIALOG + 1.6); if (HI) ckQ.material.setMap(hiTex(A2H.checkHi()));
  const okQ = st.addUI(new TextSprite({ text: 'on it', font: 'fp12', color: PAL.yellow }, { anchor: 'bl' }), ZUI.DIALOG + 1.5);
  // the reply is a solid sticker over the box corner (so the box border never cuts through the glyphs)
  const badgeO = st.addUI(rect(86, 32, PAL.yellow), ZUI.DIALOG + 1.1), badgeI = st.addUI(rect(84, 30, '#14121c'), ZUI.DIALOG + 1.2);
  const COMMENT = ['//', ' what', ' do', ' I', ' need?'], CMD = [' level', ' up', ' reality'];
  const typedText = (t, toks, times, pre = '') => { let s = pre; toks.forEach((tok, i) => { const a = t - S(times[i]); if (a >= 0) s += tok.slice(0, Math.min(tok.length, 1 + Math.floor(a * 45))); }); return s; };
  // hat counter in Charlie's empty item slot
  // (loose meshes sort before every Group, so UI drawn over the HUD group goes in its own Group)
  const grp = (o, z) => { const g = new THREE.Group(); g.add(o); st.addUI(g, z); return o; };
  const hatIc = grp(new Quad(canvasTex(iconCanvas('hat')), 14, 14), ZUI.HUD + 3); hatIc.place(62, 11);
  const hatN = grp(new TextSprite({ text: '×1', font: 'skb', color: PAL.yellow, shadow: { dx: 1, dy: -1, color: '#000000' } }, { anchor: 'bc' }), ZUI.HUD + 4);
  // chant row (hero type) + translation
  const W17 = T.words(17); const CH = [['一', 0], ['切', 1], ['从', 2], ['这', 3], ['里', 3], ['出', 4], ['发', 5]];
  // half1_v4: the row is drawn at s 2, so under art2d 'pl' it is rasterised at 4x (fp12@4): one texel = one 640x360 block (was 2x type scaled up)
  const CHD = HI && hasHiFont('fp12', 4) ? { dens: 4 } : {};
  const chant = CH.map(([ch, wi], i) => { const q = new TextSprite({ text: ch, font: 'fp12', color: i >= 5 ? PAL.rainbow[i === 5 ? 0 : 8] : PAL.white, outline: PAL.ink, outline8: true, shadow: { dx: 1, dy: -1, color: PAL.ink }, ...CHD }, { anchor: 'c' });
    if (i >= 5) q.userData.cs = 1;   // H7: the 出 发 chant echoes the rainbow 出发 (一切从这里 stays white)
    st.addUI(q, ZUI.BANNER); return { q, on: i === 0 ? SHOUT : S(W17[wi].start) + (ch === '里' ? 0.12 : 0), x: 140 - 3 * 28 + i * 28 }; });
  const words = [12, 13, 14, 16, 17].flatMap((id) => T.words(id));

  // ---------------------------------------------------------------- choreography helpers
  const lerp = T.lerp, E = T.ease;
  const arc = (t, t0, t1, x0, y0, x1, y1, h) => { const q = T.clamp01((t - t0) / (t1 - t0));
    if (MV) { const b = y1 < y0 ? q * q : y1 > y0 ? 1 - (1 - q) * (1 - q) : q;   // gravity-shaped drop / climb + an apex hang (same take-off / landing time and place)
      return [x0 + (x1 - x0) * q, M.snap(y0 + (y1 - y0) * b + h * (1 - Math.pow(Math.abs(2 * q - 1), 2.6))), q]; }
    return [x0 + (x1 - x0) * q, y0 + (y1 - y0) * q + h * 4 * q * (1 - q), q]; };
  const bob = (u, k) => Math.round(Math.sin(u * 2 + k * 1.7));
  // parachute (Charlie's boots) path: rise with the updraft, drop Jade, drift right, drop Max, steer back, land
  // 41.028 matches act1/level.js HANDOFF.screen (feet, zoom 1): Charlie (146,122), Jade (124,96), Max (168,94)
  // 41.028 continues Act I's last frame exactly (act1/level.js HANDOFF, final for act1_v5): same screen position and grips,
  // still rising/drifting at Act I's speed for the first frames, then easing into the page-sky framing.
  const HO = A1HANDOFF, HOdt = T0 - HO.t;
  const SC0 = [HO.screen.charlie[0] + HO.driftSpeed * HOdt, HO.screen.charlie[1] + HO.riseSpeed * HOdt];
  const GRIP = { jade: [HO.screen.jadeHand[0] - HO.screen.charlie[0], HO.screen.jadeHand[1] - HO.screen.charlie[1]],
    max: [HO.screen.maxHand[0] - HO.screen.charlie[0], HO.screen.maxHand[1] - HO.screen.charlie[1]] };   // hand / strap points from Charlie's boots anchor
  const FEET = { jade: [GRIP.jade[0] - 9, GRIP.jade[1] - 41], max: [GRIP.max[0] + 2, GRIP.max[1] - 46] };   // dangle strip anchor -> feet
  const LAI0 = [165, -40];   // 来's box bottom-left on screen at 41.028 (its top strokes peek over the HUD, as in Act I)
  const S0 = [-690, 248], CAM0 = [S0[0] - SC0[0] + 160, S0[1] - SC0[1] + 90];
  const V0 = [HO.driftSpeed, HO.riseSpeed], LIN = T0 + 0.12;
  const CHUTE = [[LIN, S0[0] + V0[0] * (LIN - T0), S0[1] + V0[1] * (LIN - T0)], [S(41.25), LAY.read.jade[0] - FEET.jade[0], LAY.read.jade[1] - FEET.jade[1] + 2],
    [S(41.70), LAY.read.max[0] - FEET.max[0], LAY.read.max[1] - FEET.max[1] + 2], [B_(99), LAY.read.charlie[0], LAY.read.charlie[1]]];
  const chuteAt = (u) => {
    if (u < LIN) return [S0[0] + V0[0] * (u - T0), S0[1] + V0[1] * (u - T0)];
    let i = 0; while (i < CHUTE.length - 2 && u >= CHUTE[i + 1][0]) i++;
    const [ta, xa, ya] = CHUTE[i], [tb, xb, yb] = CHUTE[i + 1]; const k = (i === 0 ? E.out : E.inOut)(T.clamp01((u - ta) / (tb - ta)));
    return [lerp(xa, xb, k), lerp(ya, yb, k)];
  };
  const JDROP = S(41.25), JLAND = B_(97), RDROP = S(41.70), RLAND = B_(98), CLAND = B_(99);
  const GRAB = { jade: B_(98), charlie: CLAND + 0.1 };
  const GUST = S(T.word(12, 3).start), THROW = B_(100), HOOK = B_(101), CATCH = B_(102), HATBACK = S(43.80), READ = S(T.word(12, 5).start);
  const DESC = [B_(105) + 0.02, B_(107)];                     // pages carry them down onto the editor canvas (still reading)
  const platTop = (h, u) => { const [, y] = LAY.read[h]; return Math.round(lerp(y, FLOOR, E.inOut(T.span(u, DESC[0], DESC[1])))) + (u < DESC[0] ? bob(u, h.length) : 0); };
  // TAB: drifts in, gust blows it up-right, boomerang hooks it and brings it back to Max
  const TAB_FAR = [-568, 292];
  const handPt = (h, x, y) => [x + 16, y + 1];
  const boomPath = (u, rx, ry, cx, cy) => {          // -> [x, y] or null
    if (u < THROW || u >= HATBACK) return null;
    const bez = (a, c, b, q) => [(1 - q) * (1 - q) * a[0] + 2 * (1 - q) * q * c[0] + q * q * b[0], (1 - q) * (1 - q) * a[1] + 2 * (1 - q) * q * c[1] + q * q * b[1]];
    const A = [cx + 10, cy + 32];
    if (u < HOOK) return bez(A, [-690, 350], TAB_FAR, E.out(T.span(u, THROW, HOOK)));
    if (u < CATCH) return bez(TAB_FAR, [-548, 330], [rx + 6, ry + 40], E.inOut(T.span(u, HOOK, CATCH)));
    return bez([rx + 6, ry + 40], [-700, 330], [cx, cy + 46], E.in(T.span(u, CATCH, HATBACK)));
  };
  // ohs: lift rise, spring bounce
  const LIFT_UP = [OHS[1], OHS[1] + 0.33];
  const liftTop = (u) => Math.round(lerp(LAY.lift.top[0], LAY.lift.top[1], E.inOut(T.span(u, LIFT_UP[0], LIFT_UP[1]))));
  const RWALK = [S(60.62), S(61.22)];
  const JLAUNCH = [GOES, S(LAY.jadeLand[1])];
  // build run (67.78-72.1): Jade jogs right to the start line; the others catch up from their posts
  // the course to the gate is built from the hat-seeded chunks: sprint, drop into the PIT onto the spring (a function
  // they made), launch onto the TOWER, hop down, jog to the start line. Followers run the same path behind her:
  // Charlie an 8th, Max (heavy) a beat behind; his spring landing on the tower edge is the near-miss.
  const STOPS = { jade: LAUNCH.party.jade - 34, charlie: LAUNCH.party.charlie - 34, max: LAUNCH.party.max - 34 };
  const DELAY = { jade: 0, charlie: T.beat(162.5) - T.beat(162), max: T.beat(164) - T.beat(162) };   // Max (heaviest) trails two beats
  const PIT = LAY.pit, TOWER_TOP = LAY.tower.rows[0] + 16, PIT_TOP = PIT.rows[0] + 16;
  const CRS = { a: S(68.45), spring: B_(162), tower: B_(163), off: S(69.22), down: B_(164), stop: S(71.75) };
  const course = (t, LX = LAY.tower.x0 + 16, LH = 46, SX = STOPS.jade, DX = LAY.tower.x0 + 60) => {          // Jade's path from the build downbeat; t < BUILD extends it left (followers sprint in)
    const X0 = P.jadeX(BUILD);
    if (t < BUILD) return { x: X0 - 240 * (BUILD - t), y: FLOOR, anim: 'run', frame: Math.floor(T.beatAt(t) * 4) % 4 };
    if (t < CRS.a) return { x: lerp(X0, PIT.x0 - 8, T.span(t, BUILD, CRS.a)), y: FLOOR, anim: 'run', frame: Math.floor(T.beatAt(t) * 4) % 4 };
    if (t < CRS.spring) { const [x, y] = arc(t, CRS.a, CRS.spring, PIT.x0 - 8, FLOOR, PIT.spring, PIT_TOP + 12, 8); return { x, y, anim: 'jump', frame: 1, air: true }; }
    if (t < CRS.tower) { const [x, y, q] = arc(t, CRS.spring, CRS.tower, PIT.spring, PIT_TOP + 12, LX, TOWER_TOP, LH); return { x, y, anim: 'jump', frame: q < 0.5 ? 0 : 1, air: true }; }
    if (t < CRS.off) return { x: lerp(LX, LAY.tower.x0 + 42, E.in(T.span(t, CRS.tower, CRS.off))), y: TOWER_TOP, anim: 'run', frame: Math.floor(T.beatAt(t) * 4) % 4 };
    if (t < CRS.down) { const [x, y, q] = arc(t, CRS.off, CRS.down, LAY.tower.x0 + 42, TOWER_TOP, DX, FLOOR, 12); return { x, y, anim: 'jump', frame: q < 0.5 ? 0 : 1, air: true }; }
    if (MV) { const xa = DX, r = RUNIN(t - CRS.down);   // half1_v4: arrive on CRS.stop again (as flag-off; v3 got there ~1.3 s early): landing momentum -> jog -> brake
      return { x: xa + (SX - xa) * r.k, y: FLOOR, anim: r.moving ? 'run' : 'idle', frame: 0 }; }
    return { x: lerp(LAY.tower.x0 + 60, STOPS.jade, E.out(T.span(t, CRS.down, CRS.stop))), y: FLOOR, anim: t < CRS.stop ? 'run' : 'idle', frame: Math.floor(T.beatAt(t) * 4) % 4 };
  };
  // half1_v4 run-in to the start line: speed shape (landing momentum 3x the jog, decaying in 0.5 s; jog; 0.45 s brake) normalised to
  // the full CRS.down -> CRS.stop window, so every hero (same shape, own distance, own DELAY) arrives when the flag-off cut has them arrive
  const RUNIN = (() => { const TT = CRS.stop - CRS.down, N = 600, sm = (a, b, x) => { const k = T.clamp01((x - a) / (b - a)); return k * k * (3 - 2 * k); };
    const v = (s) => (1 + 2.0 * Math.exp(-s / 0.5)) * (1 - sm(TT - 0.45, TT, s)); const F = [0]; for (let i = 1; i <= N; i++) F.push(F[i - 1] + v((i - 0.5) * TT / N));
    return (s) => { if (s <= 0) return { k: 0, moving: true }; if (s >= TT) return { k: 1, moving: false }; const f = s / TT * N, i = Math.floor(f);
      return { k: (F[i] + (F[i + 1] - F[i]) * (f - i)) / F[N], moving: v(s) > 0.15 }; }; })();
  const springFire = (u) => Object.values(DELAY).some((d) => u >= CRS.spring + d && u < CRS.spring + d + 0.12);
  // plates: one per chant beat
  const PL = LAUNCH.plates.step;

  // ================================================================ v45_lvl: Max's guitar levels up reality (72.125-77.757)
  // Jade v4.4: "1:15, maybe Max's guitar playing is needed to help level up reality". After the run the REALITY bar stalls
  // (it blinks at its run value) until Max is on his plate; then every strum is a real max_strum frame cycle
  // (up -> hit -> ring) on an onset of the demucs "other" stem, and each strum's charge jumps the bar (no smooth fill).
  // The last big strum: windmill jump at 77.17, SLAM on landing at 77.367 (the beat before the LV2/green hit) -> 98%.
  // Charlie nods on every beat and stomps on the three red lights. Sprites: tools/sprites/v45_lvl_jam.py.
  //   LVL_V45 = 'notes' : each strum fires pixel notes up the left edge into the bar panel (bar jumps on arrival, 4 frames)
  //             'bolt'  : each strum fires a zig-zag charge from the headstock into the panel (bar jumps on the hit frame)
  //             null    : v4.4 (bar fills smoothly beat by beat, Max and Charlie stand idle)
  const LVL_V45 = 'notes';
  // v45_lvl setup (coordinator, from the v45 scout): who presses ENTER on "need?" (52.62), so reality's level-up starts with them
  //   ENTER_V45 = 'chord' : Max winds up on the 52.33 stem hit and his power chord shot presses ENTER
  //               'hat'   : Charlie throws a spare hat on 52.33 (boomerang curve under the box); it lands on ENTER (presses it) and rides the box away
  //               null    : v4.4 (Jade's typing presses ENTER)
  const ENTER_V45 = 'chord';
  const ENTER_UP = S(52.334), ENTER_SHOT = 2 / T.fps();
  // v48_chorus huddle: positions (38 px apart, the formation spacing), run in over the two beats after landing, back out on "That's it"
  const HUDDLE = { charlie: -738, jade: -700, max: -662 }, HIN = [DESC[1], B_(109)], HOUT = [S(54.84), S(54.84) + 0.5];
  const HCAM = { zoom: 1.6, cy: 93.1 };   // floor at screen y 37 (as v4.7), heads clear of the raised box (UI y 108)
  const LVL = (() => {
    const hits = [73.190, 73.612, 74.859, 75.280, 75.709, 76.103, 76.550, 76.940].map(S);   // other-stem onset peaks (beats +0-36 ms)
    const wind = S(77.172), slam = S(77.367), land = S(PL.max), X = LAUNCH.party.max;
    const travel = LVL_V45 === 'bolt' ? 0 : 4 / T.fps();
    const p0 = buildAt(SHOUT - 1e-3).pct, D = 98 - p0, dSlam = Math.round(D * 0.22);
    const w = hits.map((_, i) => 1 + 0.3 * i), ws = w.reduce((a, b) => a + b, 0);
    let acc = 0; const steps = hits.map((h, i) => { const prev = Math.round(acc); acc += (D - dSlam) * w[i] / ws; return { h, at: h + travel, d: Math.round(acc) - prev, n: 2 }; });
    steps.push({ h: slam, at: slam + travel, d: 98 - p0 - steps.reduce((a, q) => a + q.d, 0), n: 6, big: true });
    const reds = LAUNCH.lights.reds.map(S), beats = T.beatsIn(73.0, 77.75, 1).map(S);
    return { hits, wind, slam, land, X, travel, p0, steps, reds, beats,
      pct(t) { let p = p0; for (const q of steps) if (t >= q.at) p += q.d; return p; },
      flash(t) { for (const q of steps) { const a = t - q.at; if (a >= 0 && a < (q.big ? 0.2 : 0.1)) return q.big ? 2 : 1; } return 0; },
      max(u) {
        if (u < land) return null;
        if (u >= wind && u < slam) { const [x, y] = arc(u, wind, slam, X, FLOOR, X, FLOOR, 12); return { x, y, anim: 'max_strum', frame: 3, ...(MV ? { air: true } : {}) }; }
        if (u >= slam) return { x: X, y: FLOOR, anim: 'max_strum', frame: u < slam + 0.23 ? 4 : 2 };
        if (u < hits[0] - 0.1) return null;                                   // just landed: idle
        let f = 2;
        for (const h of hits) { if (u >= h - 0.1 && u < h) f = 0; else if (u >= h && u < h + 0.1) f = 1; }
        if (u >= hits[hits.length - 1] + 0.1 && u >= wind - 0.1) f = 3;
        return { x: X, y: FLOOR, anim: 'max_strum', frame: f };
      },
      charlie(u) {
        if (u < S(PL.charlie) + 0.25 || u < beats[0]) return null;
        if (reds.some((r) => u >= r - 0.12 && u < r)) return { anim: 'charlie_jam', frame: 2 };   // stomp: foot up on the 8th before the red
        if (beats.some((b) => u >= b && u < b + 0.13)) return { anim: 'charlie_jam', frame: 1 };  // nod on the beat
        return { anim: 'charlie_jam', frame: 0 };
      },
    };
  })();

  // ---- half1_v3 motion (MV): heroState = heroRaw + polish. Run frames come from the distance each hero has really travelled
  // (cycles integrated on a fixed 1/60 step from T0 and memoised: order-independent), a 1-unit crouch before take-off and settle after landing.
  const HK = ['J', 'C', 'R'], RUN_N = { J: 8, C: 6, R: 6 }, RUN_STRIDE = { J: 50, C: 44, R: 44 }, RUN_CPS = 2.5;   // above RUN_CPS cycles / s the stride stretches (sprints) instead of the legs strobing
  const gait = (() => { const st = 1 / 60, cyc = [[0, 0.37, 0.71]]; let prev = null;
    const at = (j) => { const tt = T0 + j * st, H = heroRaw(tt, tt); return HK.map((k) => [H[k].x, H[k].facing ?? 1]); };
    return (uu) => { const K = Math.max(0, Math.round((uu - T0) / st));
      for (let j = cyc.length; j <= K; j++) { if (!prev || prev.j !== j - 1) prev = { j: j - 1, v: at(j - 1) }; const cur = at(j);
        cyc.push(cur.map(([x, f], i) => { let d = (x - prev.v[i][0]) * f; if (Math.abs(d) > 6) d = 0; const sp = Math.abs(d) / st, tt = T0 + j * st, jog = tt >= CRS.down && tt < CRS.stop + 1;   // half1_v4: the slow run-in to the line takes shorter, quicker steps
        const stride = jog ? Math.min(RUN_STRIDE[HK[i]], Math.max(24, sp * 0.8)) : RUN_STRIDE[HK[i]]; return cyc[j - 1][i] + d / Math.max(stride, sp / RUN_CPS); })); prev = { j, v: cur }; }
      return cyc[K]; }; })();
  const airborne = (s) => s.anim === 'jump' || !!s.air;
  function polish(u, H) {
    const cy = gait(u), nx = heroRaw(u + 0.067, u + 0.067), pv = heroRaw(u - 0.067, u - 0.067);
    HK.forEach((k, i) => { const s = H[k];
      if (s.anim === 'run' && !s.air) { const c = cy[i]; s.frame = Math.floor((c - Math.floor(c)) * RUN_N[k] + 1e-6) % RUN_N[k]; }
      if (!airborne(s) && !/dangle|carry|hang/.test(s.anim || '')) { if ((airborne(nx[k]) && !/dangle|carry|hang/.test(pv[k].anim || '')) || airborne(pv[k])) s.y -= 1; }   // crouch (2 frames before take-off) / landing give (2 frames after)
    });
    return H;
  }
  function heroState(u, t) { const H = heroRaw(u, t); return MV ? polish(u, H) : H; }
  function heroRaw(u, t) {
    const J = {}, C = {}, R = {};
    const [cx, cy] = chuteAt(u);
    // ------------------------------------------------ page sky (41.03-46.05)
    if (u < DESC[1] + 0.001) {
      // Charlie
      if (u < CLAND) Object.assign(C, { x: cx, y: cy, anim: CARRY ? 'charlie_parachute_carry' : 'charlie_hang', frame: Math.floor(T.beatAt(u)) % (CARRY ? 3 : 2) });
      else {
        const y = platTop('charlie', u); Object.assign(C, { x: LAY.read.charlie[0], y, anim: 'idle', frame: 0 });
        if (u >= THROW && u < THROW + 0.2) Object.assign(C, { anim: 'throw', frame: u < THROW + 0.07 ? 0 : 1 });
      }
      // Jade
      if (u < JDROP) Object.assign(J, has('jade_dangle') ? { x: cx + GRIP.jade[0], y: cy + GRIP.jade[1], anim: 'jade_dangle', frame: Math.floor(T.beatAt(u)) % 2 } : { x: cx + FEET.jade[0], y: cy + FEET.jade[1], anim: 'drum', frame: 1 });
      else if (u < JLAND) { const [x, y] = arc(u, JDROP, JLAND, cx + FEET.jade[0], cy + FEET.jade[1], LAY.read.jade[0], LAY.read.jade[1], 8); Object.assign(J, { x, y, anim: PLC ? 'jump' : 'run_pencil', frame: 1 }); }
      else Object.assign(J, { x: LAY.read.jade[0], y: platTop('jade', u), anim: u >= GRAB.jade && u < FOLD.jade ? 'jade_read' : 'sing', frame: 0 });
      // Max (hangs by his strap, playing the updraft)
      if (u < RDROP) Object.assign(R, has('max_dangle_play') ? { x: cx + GRIP.max[0], y: cy + GRIP.max[1], anim: 'max_dangle_play', frame: Math.floor(T.beatAt(u) * 2) % 2 } : { x: cx + FEET.max[0], y: cy + FEET.max[1], anim: 'sustain', frame: Math.floor(u * 8) % 2, facing: -1 });
      else if (u < RLAND) { const [x, y] = arc(u, RDROP, RLAND, cx + FEET.max[0], cy + FEET.max[1], LAY.read.max[0], LAY.read.max[1], 6); Object.assign(R, { x, y, anim: 'jump', frame: 1 }); }
      else Object.assign(R, { x: LAY.read.max[0], y: platTop('max', u), anim: u >= CATCH && u < FOLD.max ? rawOr('max_read', 'idle') : 'idle', frame: 0 });
      if (C.anim === 'idle' && u >= GRAB.charlie && u < FOLD.charlie) C.anim = rawOr('charlie_read', 'idle');
      return { J, C, R };
    }
    // ------------------------------------------------ editor floor: prompt, fixtures/functions, ohs (46.05-61.30)
    if (u < GOES) {
      const P0 = LAY.party;
      Object.assign(J, { x: P0.jade, y: FLOOR, anim: 'sing', frame: 0 });
      Object.assign(C, { x: P0.charlie, y: FLOOR, anim: 'idle', frame: 0 });
      Object.assign(R, { x: P0.max, y: FLOOR, anim: 'idle', frame: 0, facing: -1 });
      // v48_chorus huddle: run in round Jade, groove on the beat while she types, burst back out to the posts on "That's it"
      if (HUD48 && u < HOUT[1]) {
        const k = u < HOUT[0] ? E.inOut(T.span(u, HIN[0], HIN[1])) : 1 - E.inOut(T.span(u, HOUT[0], HOUT[1]));
        C.x = lerp(P0.charlie, HUDDLE.charlie, k); R.x = lerp(P0.max, HUDDLE.max, k);
        const inRun = u >= HIN[0] && u < HIN[1], outRun = u >= HOUT[0];
        if (MV) {   // staggered: Charlie (springy) goes first and arrives first, Max (heavy) starts a beat-fraction late; both still inside the same windows
          const ee = M.easeInOutCubic, isIn = u < HOUT[0];
          const kC = isIn ? ee(T.span(u, HIN[0], HIN[1] - 0.12)) : 1 - ee(T.span(u, HOUT[0], HOUT[1] - 0.1)), kR = isIn ? ee(T.span(u, HIN[0] + 0.12, HIN[1])) : 1 - ee(T.span(u, HOUT[0] + 0.1, HOUT[1]));
          C.x = lerp(P0.charlie, HUDDLE.charlie, kC); R.x = lerp(P0.max, HUDDLE.max, kR);
          const mvC = isIn ? u >= HIN[0] && kC < 1 : kC > 0, mvR = isIn ? u >= HIN[0] + 0.12 && kR < 1 : u >= HOUT[0] + 0.1 && kR > 0;
          const bt = T.beatAt(u), q = bt - Math.floor(bt);
          if (mvC) Object.assign(C, { anim: 'run', frame: 0, facing: isIn ? 1 : -1 }); else if (isIn) Object.assign(C, { anim: 'charlie_jam', frame: q < 0.28 ? 1 : 0, facing: 1 });
          if (mvR) Object.assign(R, { anim: 'run', frame: 0, facing: isIn ? -1 : 1 }); else if (isIn ? kR >= 1 : u < HOUT[0] + 0.1) Object.assign(R, { anim: 'max_strum', frame: q > 0.86 ? 0 : q < 0.24 ? 1 : 2, facing: -1 });
        } else if (inRun || outRun) { const f = Math.floor(T.beatAt(u) * 4) % 6; Object.assign(C, { anim: 'run', frame: f, facing: inRun ? 1 : -1 }); Object.assign(R, { anim: 'run', frame: (f + 3) % 6, facing: inRun ? -1 : 1 }); }
        else if (u >= HIN[1]) {
          const bt = T.beatAt(u), q = bt - Math.floor(bt);
          Object.assign(C, { anim: 'charlie_jam', frame: q < 0.28 ? 1 : 0, facing: 1 });                       // nods on every beat
          Object.assign(R, { anim: 'max_strum', frame: q > 0.86 ? 0 : q < 0.24 ? 1 : 2, facing: -1 });       // strums on every beat
        }
      }
      // typing: Jade drums the keys with her pencils on the syllables
      const keys = [...CUE.comment, CUE.promptChar, ...CUE.cmd, CUE.enter].map(S);
      if (u >= S(CUE.comment[0]) - 0.05 && u < ENTER + 0.4) { const k = keys.filter((e) => u >= e).length; J.anim = 'drum'; J.frame = (k + (u - keys[Math.max(0, k - 1)] < 0.1 ? 1 : 0)) % 2; }
      if (JTS && J.anim === 'sing') { const f = jtFrame(u - (ENTER + 0.4)); if (f >= 0) { J.anim = JTS; J.frame = JT_N - 1 - f; } }   // jade_trans: typing done -> back up into the singing pose (the move reversed)
      // ENTER: the others jump for joy
      if (MV) { [[C, ENTER + 0.12, 0.34, 11], [R, ENTER + 0.17, 0.3, 7]].forEach(([s, e0, d, h]) => { if (u >= e0 && u < e0 + d) { const q = (u - e0) / d; s.y += M.snap(h * (1 - Math.pow(Math.abs(2 * q - 1), 2.6))); s.anim = 'jump'; s.frame = q < 0.55 ? 0 : 1; } }); }   // Charlie springs first and higher, Max a beat-fraction later and lower
      else if (u >= ENTER + 0.12 && u < ENTER + 0.48) { const q = (u - ENTER - 0.12) / 0.36; const dy = Math.round((HUD48 ? 9 : 14) * 4 * q * (1 - q)); C.y += dy; R.y += dy; C.anim = R.anim = 'jump'; C.frame = R.frame = q < 0.5 ? 0 : 1; }
      if (ENTER_V45 === 'chord' && u >= ENTER_UP && u < ENTER + 0.12) Object.assign(R, { anim: 'chord', frame: u >= ENTER - ENTER_SHOT ? 1 : 0, ...(HUD48 ? { facing: 1 } : {}) });   // v48: in the huddle he turns to the key
      if (ENTER_V45 === 'hat' && u >= ENTER_UP - 0.14 && u < ENTER_UP + 0.17) Object.assign(C, { anim: 'throw', frame: u >= ENTER_UP ? 1 : 0 });
      // the fixtures sweep / the functions touch
      if (u >= P.FIX[0] - 0.12 && u < P.FIX[1] + 0.2) { J.anim = 'draw_graphite'; J.frame = 0; }
      if (u >= FUN - 0.25 && u < FUN + 0.6) { J.anim = 'draw_rainbow'; J.frame = 0; }
      // to their posts after the touch: Jade onto the gray spring, Charlie onto the gray lift
      const POST = [B_(137), B_(138)];
      if (u >= POST[0]) {
        const k = T.span(u, POST[0], POST[1]);
        const sy = 72;                                                   // compressed spring top
        if (u < POST[1]) { const [x, y] = arc(u, POST[0], POST[1], P0.jade, FLOOR, LAY.spring, sy, 10); Object.assign(J, { x, y, anim: PLC ? 'jump' : 'run_pencil', frame: 1 }); }
        else Object.assign(J, { x: LAY.spring, y: sy, anim: 'sing', frame: 0 });
        const lx = LAY.lift.x0 + 16;
        if (u < POST[1]) { const [x, y] = arc(u, POST[0] + 0.1, POST[1], P0.charlie, FLOOR, lx, LAY.lift.top[0], 8); Object.assign(C, { x: u < POST[0] + 0.1 ? P0.charlie : x, y: u < POST[0] + 0.1 ? FLOOR : y, anim: 'jump', frame: 1 }); }
        else Object.assign(C, { x: lx, y: liftTop(u), anim: 'idle', frame: 0 });
        void k;
      }
      // oh 1: the spring runs -> Jade bounces on it (one bounce per beat)
      if (u >= OHS[0]) {
        const bt = (T.beatAt(u) - T.beatAt(OHS[0])); const q = bt - Math.floor(bt);
        const h = 22 + 10 * Math.min(1, bt);
        Object.assign(J, { x: LAY.spring, y: 84 + Math.round(h * 4 * q * (1 - q)), anim: q > 0.15 && q < 0.85 ? 'drum' : 'sing', frame: q > 0.15 && q < 0.85 ? 1 : 0 });
      }
      // Max clicks the switches (power chord facing left)
      OHS.forEach((e) => { if (u >= e - 0.03 && u < e + 0.22) Object.assign(R, { anim: 'chord', frame: u >= e ? 1 : 0, facing: -1 }); });
      // oh 3: the door opens -> Max walks through to his post
      if (u >= RWALK[0]) { const k = T.span(u, RWALK[0], RWALK[1]); Object.assign(R, { x: lerp(P0.max, LAY.maxPlay, MV ? M.easeInOutQuad(k) : k), y: FLOOR, anim: k < 1 ? 'run' : 'sustain', frame: k < 1 ? Math.floor(T.beatAt(u) * 4) % 4 : 0, facing: 1 }); }
      return { J, C, R };
    }
    // ------------------------------------------------ everything goes from there (61.30-67.78)
    if (u < BUILD) {
      // Charlie on his perch: pull, throw, pull, throw...
      const th = P.chunks.map((c) => c.throw);
      let k = -1; for (let i = 0; i < th.length; i++) if (u >= th[i]) k = i;
      const prev = k >= 0 ? th[k] : GOES, next = k + 1 < th.length ? th[k + 1] : BUILD;
      const a = u - prev, I = next - prev;
      const tgt = P.chunks[Math.min(th.length - 1, k + 1)];
      const face = tgt.tx >= LAY.charliePerch[0] ? 1 : -1;
      if (k >= 0 && a < 0.08) Object.assign(C, { anim: 'throw', frame: 1 });
      else if (I > 0.28) Object.assign(C, { anim: 'pull', frame: Math.min(2, Math.floor(T.clamp01((a - 0.08) / (I - 0.16)) * 3)) });
      else Object.assign(C, { anim: 'throw', frame: 0 });
      Object.assign(C, { x: LAY.charliePerch[0], y: LAY.charliePerch[1], facing: face });
      // Max plays the runtime
      Object.assign(R, { x: LAY.maxPlay, y: FLOOR, anim: 'sustain', frame: Math.floor(u * 8) % 2, facing: 1 });
      // the last bar: the others leave their posts and sprint after Jade (seen leaving in the pull-back)
      const LEAVE = S(67.36), ACC = (d, tau = 0.08) => (MV ? d - tau * (1 - Math.exp(-d / tau)) : d);   // MV: ease up to speed instead of an instant 240 px/s
      if (u >= LEAVE) { const [x, y, q] = arc(u, LEAVE, LEAVE + 0.3, LAY.charliePerch[0], LAY.charliePerch[1], LAY.charliePerch[0] + 40, FLOOR, 10); Object.assign(C, u < LEAVE + 0.3 ? { x, y, anim: 'jump', frame: q < 0.5 ? 0 : 1, facing: 1 } : { x: LAY.charliePerch[0] + 40 + 240 * ACC(u - LEAVE - 0.3), y: FLOOR, anim: 'run', frame: Math.floor(T.beatAt(u) * 4) % 4, facing: 1 }); }
      if (u >= LEAVE + 0.1) Object.assign(R, { x: LAY.maxPlay + 220 * ACC(u - LEAVE - 0.1, 0.14), anim: 'run', frame: Math.floor(T.beatAt(u) * 4) % 4 });
      // Jade: spring launch, then runs right painting the chunks as they land
      if (u < JLAUNCH[1]) { const [x, y, q] = arc(u, JLAUNCH[0], JLAUNCH[1], LAY.spring, 84, LAY.jadeLand[0], FLOOR, 90); Object.assign(J, PLC ? { x, y, anim: 'jump', frame: q < 0.5 ? 0 : 1 } : { x, y, anim: 'run_pencil', frame: q < 0.5 ? 1 : 0 }); }
      else Object.assign(J, PLC ? { x: P.jadeX(u), y: FLOOR, anim: 'run', frame: Math.floor(T.beatAt(u) * 4) } : { x: P.jadeX(u), y: FLOOR, anim: 'run_pencil', frame: Math.floor(T.beatAt(u) * 4) % 2 ? 1 : 0 });
      return { J, C, R };
    }
    // ------------------------------------------------ the build run + the 出发 plates (67.78-77.76)
    const leg = (h) => { const c = MV ? (h === 'max' ? course(u - DELAY[h], LAY.tower.x0 + 3, 38, STOPS.max, LAY.tower.x0 + 52) :   /* v4: Max hops down a little short of the others' spot (Charlie is slower off it now) */ h === 'charlie' ? course(u - DELAY[h], LAY.tower.x0 + 20, 54, STOPS.charlie) : course(u - DELAY[h])) : h === 'max' ? course(u - DELAY[h], LAY.tower.x0 + 3, 38) : course(u - DELAY[h]);   /* Max (shortest jump) lands on the very edge */ return !c.air && c.x >= STOPS[h] ? { ...c, x: STOPS[h], anim: 'idle', frame: 0 } : c; };
    const cj = leg('jade'); Object.assign(J, PLC && cj.anim !== 'idle' ? { ...cj } : { ...cj, anim: cj.anim === 'run' || cj.anim === 'jump' ? 'run_pencil' : 'sing', frame: cj.anim === 'idle' ? 0 : cj.anim === 'jump' ? 1 : cj.frame % 2 });
    if (MV && cj.anim === 'idle' && u < SHOUT) { J.anim = 'drum'; J.frame = 0; }   // waiting at the line (she now gets there early): pencils ready, not the singing pose with notes
    Object.assign(C, leg('charlie')); Object.assign(R, leg('max'));
    // staggered formation on the last stretch: never closer than 38 px (Max trails)
    if (u >= CRS.down) { if (!C.air && C.x > J.x - 38 && J.x - 38 > 4) C.x = J.x - 38; if (!R.air && R.x > C.x - 38 && C.x - 38 > 4) R.x = C.x - 38; }
    // plates, front to back, one per chant syllable (hops of 0.3 s): Jade 从, Charlie 这里, Max 出 (completes the exit)
    const hop = (x0, x1, tl, h) => { const t0 = tl - 0.3; if (u < t0) return null; if (u >= tl) return { x: x1, y: FLOOR, anim: 'idle', frame: 0 }; const [x, y, q] = arc(u, t0, tl, x0, FLOOR, x1, FLOOR, h); return { x, y, anim: 'jump', frame: q < 0.5 ? 0 : 1 }; };
    const rP = hop(STOPS.max, LAUNCH.party.max, S(PL.max), 12); if (rP) Object.assign(R, rP);
    const cP = hop(STOPS.charlie, LAUNCH.party.charlie, S(PL.charlie), 14); if (cP) Object.assign(C, cP);
    const jP = hop(STOPS.jade, LAUNCH.party.jade, S(PL.jade), 18); if (jP) Object.assign(J, { ...jP, anim: jP.anim === 'idle' ? 'sing' : PLC ? 'jump' : 'run_pencil', frame: jP.anim === 'idle' ? 0 : 1 });
    if (t >= LAUNCH.lights.reds[0] && J.anim === 'sing') { const f = jtFrame(t - LAUNCH.lights.reds[0]); J.anim = f >= 0 ? JTS : 'drum'; J.frame = f >= 0 ? f : 0; }   // jade_trans: the first red light -> she lowers the mic and settles into the stand over 5 frames
    if (u >= SHOUT) { R.facing = C.facing = J.facing = 1; }
    if (LVL_V45 && u >= SHOUT) { const r = LVL.max(u); if (r) Object.assign(R, r); const c = LVL.charlie(u); if (c && C.anim === 'idle') Object.assign(C, c); }
    return { J, C, R };
  }

  // ---------------------------------------------------------------- camera
  // MV: damped camera follows (look-ahead = 2 / omega: no steady-state lag at running speed; eases through jumps, starts and stops)
  const camS3 = MV ? M.makeFollow((tt) => heroRaw(tt, tt).J.x + 34, { t0: SHOTS[2], omega: 12, lookAhead: 2 / 12, maxLead: 40 }) : null;
  const camRun = MV ? M.makeFollow((tt) => heroRaw(tt, tt).J.x + 30, { t0: BUILD, omega: 11, lookAhead: 2 / 11, maxLead: 44 }) : null;
  function camera(u, t, H) {
    let cx, cy, zoom = 1;
    if (u < DESC[0]) {                                   // page sky
      // hold Act I's framing for 0.12 s (the trio keeps rising on screen), then follow the chute up, then settle on the page sky
      const followX = u < LIN ? CAM0[0] : chuteAt(u)[0] + (CAM0[0] - S0[0]) - V0[0] * (LIN - T0);
      cx = lerp(followX, -700, T.span(u, S(41.3), S(41.75), E.inOut));
      const follow = u < LIN ? CAM0[1] : chuteAt(u)[1] + (CAM0[1] - S0[1]) - V0[1] * (LIN - T0);
      cy = lerp(follow, 250, T.span(u, S(41.3), S(41.7), E.inOut));
      const push = T.span(u, READ, S(STOP[0]), E.out) * (1 - T.span(u, S(STOP[1]), S(STOP[1]) + 0.3, E.inOut));
      zoom = 1 + 0.04 * push; cy += 2 * push; cx += 10 * T.span(u, S(41.7), GRAB.charlie + 0.3, E.inOut);
    } else if (u < S(54.84)) {                           // descend, then push in on Jade under the forming prompt
      const k = E.inOut(T.span(u, DESC[0], DESC[1])); const pk = E.inOut(T.span(u, B_(110), B_(112)));
      zoom = lerp(1, 1.1, pk); cx = -700; cy = lerp(lerp(250, 112, k), 108.2, pk);   // zoom 1.1: floor at screen y 37
      if (HUD48) {                                       // v48: push in on the huddle as it forms; a small punch on ENTER
        const hk = E.inOut(T.span(u, DESC[1], BOX_SOLID));
        zoom = lerp(1, HCAM.zoom, hk) + 0.05 * Math.exp(-Math.max(0, u - ENTER) / 0.12) * (u >= ENTER ? 1 : 0);
        cy = lerp(lerp(250, 112, k), HCAM.cy, hk);
      }
    } else if (u < GOES) {                               // fixtures / functions / ohs (carving clear of the subtitle)
      const k = E.inOut(T.span(u, S(54.84), S(55.5))); const k2 = E.inOut(T.span(u, S(59.3), OHS[0]));
      zoom = lerp(HUD48 ? HCAM.zoom : 1.1, 1, k); cx = lerp(-700, -690, k); cy = lerp(HUD48 ? HCAM.cy : 108.2, 64, k) + 20 * k2;
      if (HUD48) zoom += 0.03 * T.span(u, P.FIX[0], P.FIX[1], E.out) * (1 - T.span(u, P.FIX[1], FUN)) + 0.06 * (u >= FUN ? Math.exp(-(u - FUN) / 0.15) : 0);   // lean into the sweep, punch on the touch
    } else if (u < SHOTS[1]) { zoom = 1.5; cx = -770; cy = 130; }                         // S1 Charlie
    else if (u < SHOTS[2]) { zoom = 1.5; cx = LAY.maxPlay - 6; cy = 73; }               // S2 Max
    else if (u < SHOTS[3]) { zoom = 1.5; cx = MV ? camS3(u) : H.J.x + 34; cy = 73; }                      // S3 Jade (tracking)
    else if (u < BUILD) {                                                                  // S4 pull back
      // ride Jade's rainbow flood back across everything they built (hats raining in, rings, chunks executing)
      const k = E.inOut(T.span(u, SHOTS[3], BUILD - 0.15)); zoom = lerp(1.5, 0.75, k);
      cx = lerp(MV ? camS3(u) : H.J.x + 34, -560, k); cy = lerp(73, 128, k);
    } else {                                                                               // the build run
      zoom = 1.25; cx = MV ? camRun(u) : H.J.x + 30;                                                         // CUT on bar 41 to the run
      cy = T.keys(u, [[CRS.a, 86], [CRS.tower, 112], [CRS.off, 112], [CRS.down + 0.25, 86]], E.inOut);
      if (t >= SHOUT) { zoom = LAUNCH.camera.zoom; cx = LAUNCH.camera.x; cy = LAUNCH.camera.y; }
    }
    return { cx, cy, zoom };
  }

  // ---------------------------------------------------------------- rings: Max's runtime
  const RING_V = 230, RING_MAX = 700;
  const ringHit = (u, x, y) => {      // seconds since the latest ring reached (x, y), or Infinity
    const d = Math.hypot(x - LAY.ringC[0], y - LAY.ringC[1]);
    for (let k = P.RINGS.length - 1; k >= 0; k--) { const h = P.RINGS[k] + d / RING_V; if (h <= u) return d / RING_V > RING_MAX / RING_V ? Infinity : u - h; }
    return Infinity;
  };
  const execBob = (u, x, y) => { const a = ringHit(u, x, y); return a < 0.28 ? Math.round(3 * (1 - a / 0.28)) : 0; };

  // ---------------------------------------------------------------- active hero (HUD highlight) timeline
  const ACT = [[T0, 'max', 0], [JDROP, 'charlie', 0], [GUST, 'max', null], [THROW, 'charlie', 0], [CATCH, 'max', null], [READ, null, null],
    [S(CUE.comment[0]), 'jade', null], [ENTER + 0.4, null, null], [P.FIX[0], 'jade', 0], [FUN - 0.2, 'jade', 1], [FUN + 0.8, null, null],
    [OHS[0] - 0.05, 'max', 0], [RWALK[1], null, null], [GOES, 'charlie', 0], [SHOTS[1], 'max', 0], [SHOTS[2], 'jade', 1], [SHOTS[3], 'all', null],
    [BUILD, null, null], [S(PL.max), 'max', null], [S(PL.charlie), 'charlie', null], [S(PL.jade), 'jade', null], [S(CUE.fa) + 0.4, null, null]];
  ACT.sort((a, b) => a[0] - b[0]);
  const FLASHES = { charlie: [THROW, ...P.chunks.map((c) => c.throw)], jade: [P.FIX[0], FUN], max: [...OHS] };

  // ---------------------------------------------------------------- MV: contact effects, spawn settle, shake events (all pure functions of time)
  const SET = (s, amp = 2) => (MV && s >= 0.066 && s < 0.24 ? M.snap(amp * Math.exp(-14 * (s - 0.066)) * Math.cos(30 * (s - 0.066)), 1) : 0);   // a new block lands a little high, dips once, sits (whole units: Batch snaps)
  const cfx = MV ? new M.ContactFX(st, { z: Z.FX, cap: 400 }) : null;
  const FX_CLEAR = 77.69;   // half1_v4: no contact effect on screen from here to the seam (77.757): the last two chorus frames are clean
  const courseEv = (h) => { const d = DELAY[h], sx = STOPS[h], lx = h === 'max' ? LAY.tower.x0 + 3 : h === 'charlie' ? LAY.tower.x0 + 20 : LAY.tower.x0 + 16, dur = CRS.stop - CRS.down - 0.1;   // half1_v4: the skid sits in the brake of the restored run-in
    return [[PIT.x0 - 8, FLOOR, CRS.a + d, 'dust', { dir: -1 }], [PIT.spring, PIT_TOP + 12, CRS.spring + d, 'ring'], [lx, TOWER_TOP, CRS.tower + d, 'land', h === 'max' ? { s: 2 } : {}], [LAY.tower.x0 + 42, TOWER_TOP, CRS.off + d, 'dust', { dir: -1 }],
      [h === 'max' ? LAY.tower.x0 + 52 : LAY.tower.x0 + 60, FLOOR, CRS.down + d, 'land'], [sx + 4, FLOOR, CRS.down + d + dur - 0.22, 'skid', { dir: 1 }]]; };
  const CONTACTS = !MV ? [] : [
    [LAY.read.jade[0], LAY.read.jade[1], JLAND, 'land'], [LAY.read.max[0], LAY.read.max[1], RLAND, 'land'], [LAY.read.charlie[0], LAY.read.charlie[1], CLAND, 'land'],
    ...['jade', 'charlie', 'max'].map((h) => [LAY.party[h], FLOOR, DESC[1], 'dust']),
    [LAY.party.charlie, FLOOR, HIN[0] + 0.03, 'dust', { dir: -1 }], [LAY.party.max, FLOOR, HIN[0] + 0.15, 'dust', { dir: 1 }], [HUDDLE.charlie - 2, FLOOR, HIN[1] - 0.3, 'skid', { dir: 1 }], [HUDDLE.max + 2, FLOOR, HIN[1] - 0.18, 'skid', { dir: -1 }],
    [HUDDLE.charlie, FLOOR, ENTER + 0.46, 'land'], [HUDDLE.max, FLOOR, ENTER + 0.47, 'land'],
    [HUDDLE.charlie, FLOOR, HOUT[0] + 0.03, 'dust', { dir: 1 }], [HUDDLE.max, FLOOR, HOUT[0] + 0.13, 'dust', { dir: -1 }],
    [LAY.party.jade, FLOOR, B_(137), 'dust'], [LAY.spring, 72, B_(138), 'ring'], [LAY.lift.x0 + 16, LAY.lift.top[0], B_(138), 'land'],
    ...OHS.map((e, i) => [LAY.switches[i][0], LAY.switches[i][1], e + 0.1, 'star', { s: 2 }]),
    [LAY.spring, 84, GOES, 'ring'], [LAY.spring + 6, 104, GOES + 0.03, 'streak', { dir: 1, n: 3 }], [LAY.jadeLand[0], FLOOR, S(LAY.jadeLand[1]), 'land'],
    [LAY.charliePerch[0] + 40, FLOOR, S(67.36) + 0.3, 'land'], [LAY.maxPlay, FLOOR, S(67.36) + 0.12, 'dust', { dir: -1 }],
    ...['jade', 'charlie', 'max'].flatMap(courseEv),
    ...['jade', 'charlie', 'max'].flatMap((h) => [[STOPS[h], FLOOR, S(PL[h]) - 0.3, 'dust', { dir: -1 }], [LAUNCH.party[h], FLOOR + 1, S(PL[h]), 'land']]),
    ...LVL.reds.map((r) => [LAUNCH.party.charlie + 6, FLOOR, r, 'dust']),
    [LVL.X, FLOOR, LVL.slam, 'land', { s: 2 }], [LVL.X + 10, FLOOR + 22, LVL.slam, 'star', { s: 2 }],
  ];
  const SHAKES = !MV ? [] : [{ t: JLAND, a: 0.45 }, { t: RLAND, a: 0.5 }, { t: CLAND, a: 0.5 }, { t: DESC[1], a: 0.7 }, { t: S(STOP[1]), a: 0.5 }, { t: ENTER, a: 0.8 }, { t: FUN, a: 1 }, ...OHS.map((e) => ({ t: e, a: 0.7 })),
    { t: CRS.tower, a: 0.45 }, { t: CRS.tower + DELAY.charlie, a: 0.45 }, { t: CRS.tower + DELAY.max, a: 0.75 }, { t: CRS.down + DELAY.max, a: 0.5 },
    { t: SHOUT, a: 0.8 }, { t: LAUNCH.chu.erupt, a: 1 }, { t: LAUNCH.fa.erupt, a: 1 }];
  return {
    stage: st,
    update(t) {
      const u = freeze(t, STOP[0], STOP[1]);
      const frozen = t >= STOP[0] && t < STOP[1];
      const H = heroState(u, t);
      const cam = camera(u, t, H);
      const sh = shake(t, [JLAND, CLAND, S(STOP[1]), ENTER, FUN, ...OHS, SHOUT, LAUNCH.chu.erupt, LAUNCH.fa.erupt], { amp: 1, dur: 0.12 });
      for (const d of voidDress) { const { q, o, p } = d; q.visible = t >= d.from - 1e-6 && t < d.to - 1e-6 && t < 67.78 && u < d.sweep; if (!q.visible) continue;
        q.material.uniforms.flash.value = p.lift || 0;
        if (p.screen && !d.ref) { const t0 = Math.max(d.from, ctx.entry.t0), u0 = freeze(t0, STOP[0], STOP[1]), c0 = camera(u0, t0, heroState(u0, t0));   // pinned to the camera at `from` (pure: depends only on the placement)
          d.ref = c0; d.X = c0.cx - 160 / c0.zoom + p.screen[0] * 0.5 / c0.zoom + o.w / 2; d.Y = c0.cy + 90 / c0.zoom - p.screen[1] * 0.5 / c0.zoom - o.h; }
        if (o.n > 1) q.setRect((Math.floor(t * o.fps) % o.n) / o.n, 0, 1 / o.n, 1); else q.setRect(0, 0, 1, 1);
        const dr = p.drift, ph = dr ? (t / (dr[2] || 6)) * 2 * Math.PI + (d.X || 0) * 0.05 : 0, par = p.parallax != null ? p.parallax : o.layer === 'parallax' && !p.screen ? 0.4 : 1;
        const dt = p.vel ? Math.max(0, t - Math.max(d.from, ctx.entry.t0)) : 0, rx = d.ref ? d.ref.cx : d.X, ry = d.ref ? d.ref.cy : d.Y;
        q.material.uniforms.dissolve.value = p.fade ? T.span(t, p.fade[0], p.fade[1]) : 0;
        const h5 = (v) => Math.round(v * 2) / 2;   // the fine (640x360) grid
        q.place(h5(d.X + (cam.cx - rx) * (1 - par) + (p.vel ? p.vel[0] * dt : 0) + (dr ? dr[0] * Math.sin(ph) : 0)),
          h5(d.Y + (cam.cy - ry) * (1 - par) + (p.vel ? p.vel[1] * dt : 0) + (dr ? dr[1] * Math.cos(ph) : 0) + (p.bob ? p.bob * Math.round(T.beatPulse(t, 1, 0.2)) : 0)), false);
        if (d.duck) { const D = d.duck, hop = (t0, dur, hgt) => { const k = (u - t0) / dur; return k > 0 && k < 1 ? 4 * hgt * k * (1 - k) : 0; };
          const y = q.py + h5(hop(D.hopT - 0.04, 0.36, 9) + hop(D.colT, 0.3, 5)); q.place(q.px, y, false);
          const k = T.span(u, D.colT, D.colT + 0.1); D.yq.visible = u >= D.colT; q.visible = k < 1;
          if (D.yq.visible) { D.yq.place(q.px, y, false); const L0 = q.px - d.o.anchor[0]; D.yq.U.clipR.value = k < 1 ? L0 + d.o.w * k : 1e9; D.yq.flash = 0.85 * Math.exp(-(u - D.colT) / 0.08); D.yq.U.dissolve.value = 0; }
        } }
      const shM = MV ? (t >= LAUNCH.lights.reds[2] ? (t < 77.66 ? M.traumaShake(t, [{ t: LVL.slam, a: 0.85 }], { amp: 3, decay: 3.4, dens: 1 }) : [0, 0]) : (t >= GOES && t < BUILD) ? [0, 0] : M.traumaShake(t, SHAKES, { amp: 3, decay: 3.2, dens: 1 })) : null;
      st.cam.set({ x: cam.cx, y: cam.cy, zoom: cam.zoom, shake: MV ? shM : t >= LAUNCH.lights.reds[2] || (t >= GOES && t < BUILD) ? [0, 0] : sh });
      bgq.cover(st.cam); bgq.u.uTime.value = t; voidUpdate(bgq.material, st.cam, st.dens);
      const L = st.cam.left, Rr = L + st.cam.vw, Bt = st.cam.bottom, Tp = Bt + st.cam.vh;
      const inView = (x, y, m = 40) => x > L - m && x < Rr + m && y > Bt - m && y < Tp + m;
      const launchShot = t >= SHOUT;

      if (gTiles) { gTiles.begin(); gTiles.material.uniforms.uHi.value = 1 - T.span(t, 76.9, 77.6); }
      clouds.begin(); back.begin(); tiles.begin(); props.begin(); fx.begin(); cTiles.begin(); cFx.begin(); cHats.begin(); cBack.begin(); if (cProps) { cProps.begin(); cWire.begin(); }
      if (cfx) { cfx.begin(u); for (const [x, y, e, kind, o] of CONTACTS) {
        // half1_v4: an effect whose life would cross into the 77.757 seam (the slam's landing dust) plays its frames faster and is gone by FX_CLEAR
        const life = M.FX_LIFE[kind] || 0.4; if (e < FX_CLEAR && e + life > FX_CLEAR && u >= e) { cfx.t = e + (u - e) * life / (FX_CLEAR - e); cfx.emit(x, y, e, kind, o); cfx.t = u; } else cfx.emit(x, y, e, kind, o); } }
      // the finished rainbow 来 they rode up from: under them on the cut, then it drops away out of frame (we rise)
      lai.group.visible = u < T0 + 0.35;
      if (lai.group.visible) { const k = u - T0; lai.place(CAM0[0] - 160 + LAI0[0], CAM0[1] - 90 + LAI0[1] - Math.round(150 * k + 420 * k * k)); }
      // ================================================================ page sky
      const sky = u < DESC[1] + 0.3;
      if (sky) {
        for (let i = 0; i < 24; i++) {
          const rr = mulberry32(i * 31 + 5);
          const x = -1000 + rr() * 560 - (u - T0) * (6 + rr() * 10), y = 150 + rr() * 260 - Math.max(0, 41.6 - u) * 60;
          clouds.draw('pg' + (i % 12), x, y + Math.round(2 * Math.sin(u * 1.5 + i)), { color: i % 2 ? '#5a6080' : '#8a90b0' });
        }
        // the updraft (Max's held note) while they ride the chute
        if (u < RDROP) { const [cx, cy] = chuteAt(u); [6, 10, 14, 18, 22].forEach((r, i) => back.draw('wup' + r, cx + 24, cy - 8 + i * 8 + Math.floor(((u - T0) * 40) % 8))); }
        // parachute canopy + ropes
        canopy.visible = !CARRY && u < CLAND + 0.12;
        if (canopy.visible) {
          const [cx, cy] = u < CLAND ? chuteAt(u) : [LAY.read.charlie[0], platTop('charlie', u)];
          const fold = T.span(u, CLAND, CLAND + 0.12);
          canopy.setRect((Math.floor(u * 4) % 2) / chute.n, 0, 1 / chute.n, 1); canopy.setScale(1 - 0.7 * fold, 1 - 0.5 * fold); canopy.place(cx, cy + 46 - 10 * fold);
          if (fold === 0) { rope(fx, cx - 26, cy + 47, cx - 9, cy + 41, '#5a3a18'); rope(fx, cx + 26, cy + 47, cx + 9, cy + 41, '#5a3a18'); }
          if (u < RDROP) rope(fx, cx + 4, cy + 1, cx + 12, cy - 12, '#3a2a10');   // Max's strap on Charlie's boot
        }
        // page platforms
        for (const [h, p] of Object.entries(pagePlat)) { const y = platTop(h, u); p.q.visible = u < DESC[1] + 0.1; p.q.place(p.x - 24, y - 10); }
        if (T.on(u, DESC[1])) ['jade', 'charlie', 'max'].forEach((h, i) => sparkle(fx, u, DESC[1], LAY.party[h], FLOOR + 2, { n: 8, r: 16, seed: i + 2, color: '#ffffff' }));
      } else { canopy.visible = false; Object.values(pagePlat).forEach((p) => (p.q.visible = false)); }
      // reading pages: a small page drifts in and is grabbed (the hero switches to the *_read pose, page in hand); Max's
      // TAB blows away and the boomerang fetches it; on "read" each page opens as a big readable panel beside its reader
      // (the mocks' B4 pages); the panels fold into the HUD chips one per beat.
      const sOf = (h) => (h === 'jade' ? H.J : h === 'charlie' ? H.C : H.R);
      for (const h of ['jade', 'charlie', 'max']) {
        const sq = smallQ[h], q = readQ[h], s = sOf(h);
        let sx = null, sy = 0;
        if (h === 'jade' && u < GRAB.jade) { const k = E.out(T.span(u, T0, GRAB.jade)); sx = lerp(-880, s.x + 10, k); sy = lerp(300, s.y + 20, k) + Math.round(3 * Math.sin(u * 4)); }
        if (h === 'charlie' && u >= S(41.5) && u < GRAB.charlie) { const k = E.out(T.span(u, S(41.5), GRAB.charlie)); sx = lerp(-660, s.x + 10, k); sy = lerp(350, s.y + 20, k) + Math.round(3 * Math.sin(u * 4 + 1)); }
        if (h === 'max' && u >= S(41.6) && u < CATCH) {
          const hx = LAY.read.max[0] + 10, hy = LAY.read.max[1] + 20;
          if (u < GUST) { const k = E.out(T.span(u, S(41.6), GUST)); sx = lerp(-470, hx, k); sy = lerp(310, hy, k) + Math.round(2 * Math.sin(u * 5)); }
          else if (u < HOOK) { const k = E.out(T.span(u, GUST, GUST + 0.45)); sx = lerp(hx, TAB_FAR[0], k) + Math.round(3 * Math.sin(u * 13)); sy = lerp(hy, TAB_FAR[1] - 22, k) + Math.round(2 * Math.cos(u * 11)); }
          else { const b = boomPath(u, H.R.x, H.R.y, H.C.x, H.C.y); sx = b[0]; sy = b[1] - 24; }
        }
        sq.visible = sx !== null; if (sq.visible) sq.place(sx, sy);
        // the big panel (opens on "read", folds into its chip)
        const open = S(READ) - 0.02; let vis = u >= open && u < FOLD[h] + 0.3;
        q.visible = vis;
        if (vis) {
          let x = s.x + 15, y = s.y + 2, sc = E.back(T.span(u, open, open + 0.12)), scy = sc;
          if (u >= FOLD[h]) {
            const k = E.in(T.span(u, FOLD[h], FOLD[h] + 0.3)); const c = chipQ.find((c) => c.h === h);
            const wx = L + (c.inBox[0] + 4) / st.cam.zoom, wy = Bt + (c.inBox[1] + 2) / st.cam.zoom;   // into its chip slot
            x = lerp(x, wx, k); y = lerp(y, wy, k); sc = lerp(1, 0.18, k); scy = sc * lerp(1, 0.4, T.span(u, FOLD[h], FOLD[h] + 0.15));
          } else for (let k = 0; k < 3; k++) fx.draw('px1', s.x + 9 + k * 2, s.y + 24 + k, { solid: '#9ec2ff' });   // magnifier dots
          q.setScale(Math.max(0.05, sc), Math.max(0.05, scy)); q.place(x, y);
        }
      }
      // boomerang hat
      { const b = boomPath(u, H.R.x, H.R.y, H.C.x, H.C.y); if (b) cFx.draw('boom' + (Math.floor(u * 16) % boomSp.n), b[0], b[1] - 10, BS !== 1 ? { s: BS } : {}); }
      if (u >= GUST && u < GUST + 0.6) { fx.draw('bang', H.R.x, H.R.y + 48 + (u - GUST < 0.067 ? 3 : 0)); for (let k = 0; k < 4; k++) fx.draw('speed' + [14, 10, 6][k % 3], H.R.x - 10 + k * 9, H.R.y + 26 + k * 5); }
      if (u >= READ && u < S(STOP[1])) for (const s of [H.J, H.C, H.R]) for (let k = 0; k < 3; k++) fx.draw('px1', s.x + 8 + k * 2, s.y + 34 - k, { solid: '#ffffff' });
      if (!MV) STONE_DUST(fx, u);
      { const e = CRS.tower + DELAY.max; if (u >= e && u < e + 0.45) { fx.draw('bang', H.R.x + 4, H.R.y + 48 + (u - e < 0.07 ? 3 : 0)); if (!MV) dust(fx, u, e, LAY.tower.x0 + 2, TOWER_TOP, { n: 5, seed: 31 }); debris(fx, u, e, LAY.tower.x0 + 1, TOWER_TOP - 2, { n: 4, seed: 32, names: ['crumb0', 'crumb1'], vx: [-40, -10], vy: [10, 60] }); } }

      // ================================================================ the editor level (core)
      const showCore = u >= DESC[1] - 0.2;
      if (showCore) {
        // dashed selection: the editor canvas (until the sweep has drawn the ground)
        if (u < P.FIX[1] + 0.1) for (let x = LAY.core[0] - 16; x < LAY.core[1] + 32; x += 4) { const swept = P.core.find((c) => c.kind === 'ground' && x >= c.x && x < c.x + 16 && u >= c.t); if (swept) continue; tiles.draw('dash', x + Math.floor(u * 16) % 4, FLOOR - 1); }
        // blueprint answer (after ENTER) until the sweep draws each block
        const pulse = T.beatPulse(u, 1, 0.12) > 0.6;
        for (const c of [...P.core, ...P.stand]) {
          if (c.kind === 'under' || u < bpAt(c.x) || u >= c.t) continue;
          const nm = (pulse || T.exactFrame(t, [B_(128)])) ? 'bpHi' : 'bp';
          if (c.kind === 'switch') tiles.draw(nm, c.x - 8, c.y - 8); else if (c.kind === 'spring' || c.kind === 'door') tiles.draw(nm, c.x - 8, c.y); else tiles.draw(nm, c.x, c.y);
        }
        for (const c of P.core) {
          if (u < c.t) continue;
          const alive = u >= c.tc, pop = u - c.t < 0.067;
          const dy = alive && t >= GOES ? execBob(u, c.x + 8, c.y + 8) : 0;
          const nm = c.kind === 'under' ? (alive ? 'dirt' + (((c.x / 16) & 1)) : 'fix1') : c.kind === 'ground' ? (alive ? 'grass' + (((c.x / 16) % 3 + 3) % 3) : 'fix') : alive ? 'brick' : 'fix';
          gT.draw(pop ? 'spawn' : nm, c.x, c.y + (c.kind === 'brick' ? dy : 0) + (c.kind === 'under' ? 0 : SET(u - c.t)));
          if (alive && c.kind === 'brick' && dy) props.draw('arrowUp', c.x + 8, c.y + 18 + dy, { color: '#9ee6ff' });
          if (alive && c.kind === 'ground' && (c.x / 16) % 2 === 0) { const age = u - c.tc; const st_ = Math.min(4, Math.floor(age * 20)) ; const pop2 = execBob(u, c.x + 8, FLOOR) > 1 ? 4 : st_; props.draw(`flower${((c.x / 32) % 7 + 7) % 7}_${Math.max(0, pop2)}`, c.x + 6, FLOOR); }
        }
        // the three functions + switches (gray until clicked)
        const sp = P.stand;
        for (const c of sp) {
          if (u < c.t) continue; const pop = u - c.t < 0.067;
          const on = u >= switchT(c.fn), hit = on && u < switchT(c.fn) + 0.15;
          if (c.kind === 'switch' && cProps && on && !pop) { cProps.draw(hit ? `sw${c.fn + 1}hit` : `swC${c.fn + 1}`, c.x, c.y + SET(u - c.t) + SET(u - switchT(c.fn) + 0.067, 1)); continue; }   // act2fix: lit in its hue, stays
          if (c.kind === 'switch') { props.draw(pop ? 'spawn' : on ? `sw${c.fn + 1}${hit ? 'hit' : 'on'}` : 'swG', c.x + (pop ? -8 : 0), c.y + (pop ? -8 : 0) + SET(u - c.t) + (on ? SET(u - switchT(c.fn) + 0.067, 1) : 0)); continue; }
          if (c.kind === 'spring') {
            let nm = on ? 'spring0a' : 'spring0';
            if (on) { const bt = T.beatAt(u) - T.beatAt(OHS[0]); const q = bt - Math.floor(bt); nm = q < 0.12 || q > 0.92 ? 'spring1a' : 'spring0a'; if (u >= JLAUNCH[0] && u < JLAUNCH[0] + 0.15) nm = 'spring1a'; if (t >= GOES && execBob(u, c.x, 70) > 1) nm = 'spring1a'; }
            props.draw(pop ? 'spawn' : nm, c.x + (pop ? -8 : 0), c.y); continue;
          }
          if (c.kind === 'lift') { if (c.x === LAY.lift.x0) props.draw(pop ? 'spawn' : on ? 'liftA' : 'liftG', c.x, liftTop(u) - 8); continue; }
          if (c.kind === 'door') { const o = on ? Math.min(2, Math.floor((u - switchT(2)) * 12)) : -1; props.draw(pop ? 'spawn' : o >= 0 ? 'door' + o : 'doorG', c.x + (pop ? -8 : 0), c.y + SET(u - c.t)); }
        }
        // wires: switch -> function (gray, then green; yellow on the click)
        if (u >= P.stand.find((c) => c.kind === 'switch').t) {
          const W = [[LAY.switches[0], [[LAY.switches[0][0], LAY.switches[0][1] - 10], [LAY.switches[0][0], 92], [LAY.spring + 8, 92]]],
            [LAY.switches[1], [[LAY.switches[1][0], LAY.switches[1][1] - 10], [LAY.switches[1][0], liftTop(u) + 2], [LAY.lift.x0, liftTop(u) + 2]]],
            [LAY.switches[2], [[LAY.switches[2][0] + 10, LAY.switches[2][1]], [-566, LAY.switches[2][1]], [-566, 106]]]];
          W.forEach(([, pts], i) => {
            const on = u >= switchT(i), hit = on && u < switchT(i) + 0.2; const nm = hit ? 'wireHit' : on ? 'wireOn' : 'wireG';
            const wb = cWire && on ? cWire : back, wn = cWire && on && !hit ? `wC${i}` : nm;   // act2fix: a powered wire keeps its switch's hue
            for (let s = 0; s + 1 < pts.length; s++) { const [a, b] = [pts[s], pts[s + 1]]; const n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 4)); for (let j = 0; j <= n; j++) wb.draw(wn, a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n); }
          });
          ['1 SPRING', '2 LIFT', '3 DOOR'].forEach(() => {});
        }
        // the clicks: chord shot from Max's guitar to the switch
        OHS.forEach((e, i) => {
          const ag = t - e; if (ag < 0 || ag > 0.16) return;
          const [x0, y0] = LAY.muzzle, [x1, y1] = LAY.switches[i]; const k = Math.min(1, ag / 0.1);
          const n = Math.round(Math.hypot(x1 - x0, y1 - y0) / 3 * k);
          for (let j = 0; j < n; j++) back.draw('px2', x0 + (x1 - x0) * j * 3 / Math.hypot(x1 - x0, y1 - y0), y0 + (y1 - y0) * j * 3 / Math.hypot(x1 - x0, y1 - y0), { solid: j % 3 ? '#ffe14d' : '#ffffff' });
          if (k >= 1) { fx.draw('impact', x1, y1); }
          sparkle(fx, t, e + 0.1, x1, y1, { n: 10, r: 18, color: PAL.yellow });
        });
        // functions running: sparkles at each function when its switch fires
        sparkle(fx, u, OHS[0], LAY.spring, 80, { n: 10, r: 16, seed: 3, color: '#3ad06a' });
        sparkle(fx, u, OHS[1], LAY.lift.x0 + 16, 74, { n: 10, r: 18, seed: 4, color: '#9ee6ff' });
        sparkle(fx, u, OHS[2], LAY.door, 76, { n: 10, r: 16, seed: 5, color: '#ffc27a' });
        if (u >= LIFT_UP[0] && u < LIFT_UP[1] + 0.2) [LAY.lift.x0 - 8, LAY.lift.x0 + 40].forEach((x, i) => fx.draw('arrowUp', x, liftTop(u) - 14 + i * 4 + Math.floor(u * 20) % 6, { color: '#9ee6ff' }));
        // the sweep debris + touch sparkle
        if (u > P.FIX[0] && u < P.FIX[1] + 0.1) for (let k = 0; k < 6; k++) { const e = u - k / 30; const kk = T.span(e, P.FIX[0], P.FIX[1]); debris(fx, u, e, LAY.core[0] + (LAY.core[1] + 16 - LAY.core[0]) * kk, 66 + 40 * Math.sin(Math.PI * kk), { n: 2, seed: k + Math.floor(e * 30), names: ['crumb1', 'px1'], color: PAL.g1, dur: 0.4 }); }
        sparkle(fx, u, FUN, P.FUNC_C[0], P.FUNC_C[1], { n: 18, r: 70, dur: 0.7 });
        // v48_chorus: the whole frame takes part. The fixtures sweep front lays graphite hatching over the void behind it; the
        // functions front (800 px/s from FUNC_C, = plan.js tc) runs a rainbow hatch wave over everything, which settles faint until GOES.
        const h01 = (x, y) => { let h = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
        if (HUD48 && u >= P.FIX[0] && t < GOES) {
          const xf = LAY.core[0] + (LAY.core[1] + 16 - LAY.core[0]) * T.span(u, P.FIX[0], P.FIX[1]);
          const rr = (u - P.FUN) * 800;
          for (let gx = Math.floor(L / 16) * 16; gx < Rr; gx += 16) for (let gy = Math.floor(Bt / 16) * 16; gy < Tp; gy += 16) {
            const d = Math.hypot(gx + 8 - P.FUNC_C[0], gy + 8 - P.FUNC_C[1]);
            if (rr > d) {
              const age = (u - P.FUN) - d / 800, hue = Math.floor(d / 20) % 12;
              const hold = u < OHS[0] - 0.25, fk = HI && hold && age >= 0.08 ? Math.floor((age - 0.08) / 0.035 + 0.5 * h01(gx, gy)) : 9;   // half1_v4b: the front thins out over ~4 cells (jittered per cell) instead of a hard edge
              cBack.draw(fk < 4 ? `h48r${hue}_f${fk}` : `h48r${hue}_${age < 0.08 ? 2 : hold ? 1 : 0}`, gx, gy);   // front, then the whole frame holds and dims together before the ohs
            } else if (gx + 16 <= xf) { cBack.draw('h48g0', gx, gy);
              const pk = HI && u < OHS[0] - 0.25 ? Math.floor((d - rr) / 16 + 0.6 * h01(gx + 7, gy)) : 9; if (pk >= 0 && pk < 4) cBack.draw(`h48r${Math.floor(d / 20) % 12}_p${pk}`, gx, gy); }   // half1_v4b: a few strokes run ahead of the wave
            else if (gx < xf + 8) cBack.draw('h48g1', gx, gy);
          }
        }
      }
      // FIXTURES / FUNCTIONS carved into the ground face
      fixQ.visible = showCore && u >= P.FIX[0] + 0.25 && !launchShot;
      fnQ.forEach((f, i) => { f.q.visible = showCore && u >= FUN + 0.05 + i * 0.03 && !launchShot; f.q.place(f.x, 45 + (u - FUN - 0.05 - i * 0.03 < 0.05 ? 3 : 0)); });
      if (HUD48) {   // v48_chorus: the words land with a stamp (2x -> 1x about their centre) so they read as the beat, not floor texture
        const stamp = (q, x, y, w, h, t0) => { const s = 1 + 1.2 * (1 - E.out(T.clamp01((u - t0) / 0.2))); q.setScale(s); q.place(x - w * (s - 1) / 2, y - h * (s - 1) / 2); };
        if (fixQ.visible) stamp(fixQ, -834, 45, fxText.w, fxText.h, P.FIX[0] + 0.25);
        fnQ.forEach((f, i) => { if (f.q.visible) stamp(f.q, f.x, 45, f.q.w, f.q.h, FUN + 0.05 + i * 0.03); });
      }
      // pencils (fixtures sweep / functions touch)
      gPencil.visible = u >= P.FIX[0] - 0.15 && u < P.FIX[1] + 0.25;
      if (gPencil.visible) { const k = T.span(u, P.FIX[0], P.FIX[1]); gPencil.set({ x: LAY.core[0] + (LAY.core[1] + 16 - LAY.core[0]) * k, y: 66 + 40 * Math.sin(Math.PI * k) + 10, angle: -38 + 10 * Math.sin(u * 30) }); }
      rPencil.visible = u >= FUN - 0.25 && u < FUN + 0.6;
      if (rPencil.visible) { const k = T.span(u, FUN - 0.25, FUN, E.out); rPencil.set({ x: P.FUNC_C[0] - 30 + 30 * k, y: P.FUNC_C[1] + 60 - 50 * k, angle: -30 }); }

      // ================================================================ hats, chunks, rings (61.3 ->)
      if (u >= GOES - 0.5) {
        for (const c of P.chunks) {
          // the hat in flight
          if (u >= c.throw && u < c.land) {
            const [hx, hy] = P.hand; const q = (u - c.throw) / (c.land - c.throw);
            const x = hx + (c.tx - hx) * q, y = hy + (c.ty - hy) * q + c.apex * 4 * q * (1 - q);
            if (inView(x, y, 20)) cHats.draw('hat' + (Math.floor(u * 15 + c.i) % 3), x, y - 6, HS !== 1 ? { s: HS } : {});
            continue;
          }
          if (u < c.land) continue;
          const pop = u - c.land < 0.067;
          const rows = c.rows || [c.y, c.y - 16], top = rows[0] + 16;
          if (!inView(c.x + c.n * 8, c.y, c.n * 8 + 70)) continue;
          for (let i = 0; i < c.n; i++) {
            const x = c.x + i * 16; const alive = u >= c.tcCol(x);
            const dy = alive && t < BUILD ? execBob(u, x + 8, rows[0] + 8) : 0;
            rows.forEach((y, r) => {
              let nm;
              if (pop) nm = 'spawn';
              else if (!alive) nm = r === 0 ? 'fix' : 'fix1';
              else if (c.kind === 'brick') nm = 'brick';
              else if (c.kind === 'rainbow') nm = 'cblk' + (((x / 16) + r * 3) % 12 + 12) % 12;
              else nm = r === 0 ? 'grass' + (((x / 16) % 3 + 3) % 3) : dirtNm(x / 16, r);
              (nm.startsWith('cblk') ? cTiles : gT).draw(nm, x, y + (c.kind === 'ground' ? (r === 0 ? Math.min(dy, 2) : 0) : dy) + SET(u - c.land - Math.abs(x + 8 - c.tx) / 900, 3));   // H5
            });
            if (alive && !pop && c.kind !== 'ground' && i === 0) { if (dy) fx.draw('arrowUp', c.x + c.n * 8, c.y + 22 + dy, { color: '#9ee6ff' }); }
            if (alive && !pop && c.kind === 'grass' && i % 2 === 1) props.draw(`flower${(c.i + i) % 7}_${dy ? 4 : Math.min(4, Math.floor((u - c.tcCol(x)) * 16))}`, x + 6, c.y + 16 + dy);
            if (alive && !pop && c.kind === 'ground' && (x / 16) % 3 === 0 && x < 0) props.draw(`flower${((x / 16) % 7 + 7) % 7}_${dy ? 4 : Math.min(4, Math.floor((u - c.tcCol(x)) * 16))}`, x + 6, top + Math.min(dy, 2));
          }
          if (c.kind === 'spring' && !pop) { const alive = u >= c.tc; const fire = alive && execBob(u, c.tx, c.y + 16) > 1; props.draw(!alive ? 'spring0' : fire ? 'spring1a' : 'spring0a', c.x + 8, c.y + 16); }
          if (c.kind === 'ground' && !pop && u < c.tc) cHats.draw('hat0', c.tx, top, HS !== 1 ? { s: HS } : {});
          if (c.spring !== null && c.spring !== undefined && !pop) props.draw(u < c.tc ? 'spring0' : springFire(u) ? 'spring1a' : 'spring0a', c.spring, top);
          if (c.kind !== 'ground' && !pop && c.kind !== 'spring') cHats.draw('hat0', c.tx, c.y + 16 + (u >= c.tc && t < BUILD ? execBob(u, c.tx, c.y + 8) : 0), HS !== 1 ? { s: HS } : {});
          if (cfx) cfx.emit(c.tx, c.ty + 1, c.land, 'poof', { seed: c.i });
          if (pop || u - c.land < 0.3) sparkle(fx, u, c.land, c.tx, c.ty + 2, { n: 6, r: 14, seed: c.i + 3, dur: 0.3 });
          // Jade's paint: rainbow sparks where her pencil colours a column
          if (c.kind === 'ground') for (let i = 0; i < c.n; i++) { const x = c.x + i * 16, e = c.tcCol(x); if (u >= e && u < e + 0.3 && e > c.land + 0.05) sparkle(cFx, u, e, x + 8, top + 2, { n: 5, r: 10, seed: c.i * 7 + i, dur: 0.3 }); }
        }
        // rings
        if (u >= P.RINGS[0] && t < BUILD) {
          for (const e of P.RINGS) {
            const r = (u - e) * RING_V; if (r < 4 || r > RING_MAX) continue;
            const n = Math.max(24, Math.min(900, Math.round(2 * Math.PI * r / (5 / Math.max(0.6, st.cam.zoom)))));
            const col = r < 120 ? '#c8fbff' : r < 320 ? '#7ad8ff' : '#2bb4e8';
            for (let j = 0; j < n; j++) { if (j % 4 === 3) continue; const a = j / n * Math.PI * 2; const x = LAY.ringC[0] + Math.cos(a) * r, y = LAY.ringC[1] + Math.sin(a) * r; if (inView(x, y, 2)) fx.draw('px2', x, y, { solid: col }); }
          }
        }
        // Jade's spring launch trail + paint tip
        if (u >= JLAUNCH[0] && u < BUILD) { for (let k = 1; k < 5; k++) { const e = u - k * 0.03; if (e < JLAUNCH[0]) break; const s = heroState(e, e).J; cFx.draw('px2', s.x - 4, s.y + 18, { solid: PAL.rainbow[(k * 3 + Math.floor(u * 30)) % 12] }); } }
        if (u >= JLAUNCH[1] && u < BUILD) { const s = H.J; cFx.draw('px2', s.x + 14, s.y + 3, { solid: PAL.rainbow[Math.floor(u * 30) % 12] }); cFx.draw('px1', s.x + 17, s.y + 1, { solid: PAL.rainbow[(Math.floor(u * 30) + 4) % 12] }); }
      }

      // ================================================================ launch set + plates
      set.update(t, { showCubes: launchShot });
      sparkle(fx, t, LAUNCH.chu.erupt, LAUNCH.chu.x + 48, 90, { n: 14, r: 50, dur: 0.6 });
      sparkle(fx, t, LAUNCH.fa.erupt, LAUNCH.fa.x + 48, 90, { n: 14, r: 50, dur: 0.6 });
      debris(fx, t, LAUNCH.chu.erupt, LAUNCH.chu.x + 48, 62, { n: 12, seed: 5, names: ['crumb0', 'crumb2'], vx: [-90, 90], vy: [60, 180], floor: 60 });
      debris(fx, t, LAUNCH.fa.erupt, LAUNCH.fa.x + 48, 62, { n: 12, seed: 6, names: ['crumb0', 'crumb2'], vx: [-90, 90], vy: [60, 180], floor: 60 });
      Object.entries(PL).forEach(([h, e], i) => sparkle(fx, t, S(e), LAUNCH.party[h], FLOOR + 3, { n: 6, r: 10, seed: 20 + i, color: PAL.yellow }));
      if (launchShot) [[60, 140, 'cube18'], [-8, 74, 'cubeD14']].forEach(([x, y, n], i) => clouds.draw(n, x, y + Math.round(3 * Math.sin(t + i))));
      // v45_lvl: Max's strums -> sound rings + notes / bolt into the REALITY bar; Charlie's stomp dust on the reds
      if (LVL_V45 && launchShot) {
        const GX = LVL.X - 4, GY = FLOOR + 16;                        // guitar body (world px, launch camera = screen + 32)
        if (!MV) LVL.reds.forEach((r, i) => dust(fx, t, r, LAUNCH.party.charlie + 6, FLOOR, { n: 4, seed: 40 + i }));
        LVL.steps.forEach((q, i) => {
          const a = t - q.h; if (a < 0 || a > 0.5) return;
          for (let k = 0; k < (q.big ? 3 : 2); k++) {                 // sound rings (right half, dotted) off the strings
            const ak = a - k * 0.06, r = 5 + ak * (q.big ? 130 : 95); if (ak < 0 || r > (q.big ? 48 : 30)) continue;
            const n = Math.round(r * 1.7); for (let j = 0; j < n; j++) { if (j % 3 === 2) continue; const g = -1.15 + 2.3 * j / n; fx.draw(r < 20 ? 'px2' : 'px1', GX + 8 + Math.cos(g) * r, GY + Math.sin(g) * r, { solid: r < 14 ? '#ffffff' : r < 22 ? '#c8fbff' : '#7ad8ff' }); }
          }
          if (LVL_V45 === 'notes') {
            const dur = 4 / T.fps();
            for (let k = 0; k < q.n; k++) {
              const s0 = k * (q.big ? 0.03 : 0.045), cxk = 24 + 7 * (k % 3), col = q.big ? PAL.rainbow[(k * 2 + i) % 12] : (i + k) % 2 ? '#9ee6ff' : '#ffe14d';
              const bz = (p) => { const m = 1 - p; return [m * m * (GX + 4) + 2 * m * p * cxk + p * p * 88, m * m * (GY + 6) + 2 * m * p * 172 + p * p * 171]; };
              const p = (a - s0) / dur; if (p < 0 || p > 1.05) continue;
              [0.36, 0.24, 0.12].forEach((d, j) => { if (p - d > 0) { const [x, y] = bz(Math.min(1, p - d)); cFx.draw(j ? 'px2' : 'px1', x, y, { solid: col }); } });
              if (p <= 1 && p >= 0.2) { const [x, y] = bz(p); cFx.draw((i + k) % 2 ? 'note16' : 'note8', x - 6, y - 8, { color: col, s: 2 }); }
            }
          } else if (LVL_V45 === 'bolt' && a < 0.2) {
            const rr = mulberry32(i * 53 + 11), J = () => Math.round((rr() - 0.5) * 6);
            const pts = [[LVL.X + 12, FLOOR + 23], [50 + J(), 104], [62 + J(), 122], [42 + J(), 142], [64 + J(), 160], [88, 170]];
            const dotted = a >= 0.1;
            for (let s2 = 0; s2 + 1 < pts.length; s2++) { const [x0, y0] = pts[s2], [x1, y1] = pts[s2 + 1]; const n = Math.round(Math.hypot(x1 - x0, y1 - y0) / 2);
              for (let j = 0; j < n; j++) { if (dotted && j % 2) continue; const x = x0 + (x1 - x0) * j / n, y = y0 + (y1 - y0) * j / n; cFx.draw('px2', x - 1, y, { solid: q.big ? PAL.rainbow[(j + s2 * 3) % 12] : '#ffe14d' }); if (!dotted) cFx.draw('px1', x, y, { solid: '#ffffff' }); } }
          }
        });
      }

      // ================================================================ heroes
      setJade(H.J); if (rb) rb([jade], t);
      charlie.set({ facing: 1, ...H.C });
      max.set({ facing: 1, ...H.R });
      if (gTiles) gTiles.end();
      clouds.end(); back.end(); tiles.end(); props.end(); fx.end(); cTiles.end(); cFx.end(); cHats.end(); cBack.end(); if (cProps) { cProps.end(); cWire.end(); } if (cfx) cfx.end();

      // ================================================================ UI
      const singing = words.some((w) => t >= w.start && t < w.end) && Math.floor(t * 8) % 2 === 0;
      let act = null, slot = null, at = -1; for (const [e, h, s] of ACT) if (u >= e) { act = h; slot = s; at = e; }
      if (act === 'all') { act = ['charlie', 'jade', 'max'][Math.floor(T.beatAt(u) * 2) % 3]; slot = 0; }
      const fl = act && FLASHES[act] ? Math.max(0, ...FLASHES[act].filter((e) => e <= u).slice(-1).map((e) => 1 - (u - e) / 0.2)) : 0;
      void at; void fl; void singing;
      // build bar
      lvlUi.begin();
      if (LVL_V45 && t >= SHOUT) {                                    // v45_lvl: the bar only moves on Max's strums
        const b = buildAt(t), pct = LVL.pct(t), fl = LVL.flash(t), wait = t < LVL.steps[0].at;
        bar.set({ ...b, pct, text: pct + '%', stuck: wait, glitch: 0, color: fl ? (fl > 1 ? PAL.goldHi : '#ffffff') : undefined }, t);
        bar.spin.visible = false; if (fl) bar.inner.position.y = fl;
        for (const q of LVL.steps) {
          const tip = bar.bx + Math.round(bar.bw * LVL.pct(q.at) / 100);
          sparkle(lvlUi, t, q.at, tip, bar.y0 + 7, { n: q.big ? 14 : 6, r: q.big ? 26 : 11, dur: q.big ? 0.45 : 0.28, seed: 60 + Math.round(q.h * 10), color: q.big ? PAL.goldHi : '#ffe14d' });
          if (LVL_V45 === 'notes' || LVL_V45 === 'bolt') sparkle(lvlUi, t, q.at, 55, bar.y0 + 1, { n: 4, r: 7, dur: 0.2, seed: 80 + Math.round(q.h * 10), color: '#9ee6ff' });
        }
      } else bar.update(t);
      // hat counter
      const thrown = P.chunks.filter((c) => u >= c.throw).length;
      const hatsOn = t >= GOES && t < SHOUT;
      hatIc.visible = hatN.visible = false; void hatsOn; void thrown;   // (v4) the hat counter lived in the retired HUD
      // subtitles
      let c = null;
      for (const id of [12, 13, 14, 16]) { const q = subtitleFor(t, id, { hold: id === 14 ? 0.08 : 0.3 }); if (q) c = q; }
      if (t > S(T.word(16, 4).start + 0.46) && t < 72) c = null;   // the held "there": let the world extend (type M3: keyed to "there" 65.68, was a fixed 64.6 = old 64.14 + 0.46, which hid the bar before "from there" was sung)
      sub.set(c);   // (v4) the one slot (the bar no longer docks at ENTER, so line 13 keeps its tail)
      // pause label during the reading freeze
      pauseLbl.visible = false; void frozen;   // (v4) chorus: no UI beyond the prompt box (the ❚❚ READ label is retired)
      // ---- the prompt box: blueprint gizmos -> edges draw -> chips click in (one per beat) -> solid -> typing
      const P0 = S(CUE.comment[0]), OUT = S(54.84), dy = boxDy(t);
      const asm = t >= BOX_GIZMO && t < OUT + 0.15;
      gizmos.forEach((q, i) => { q.visible = asm && t < BOX_SOLID + 0.1; if (q.visible) q.place([PB.x, PB.x + PB.w][i % 2] - 2, [PB.y, PB.y + PB.h][i >> 1] - 2 + dy); });
      const ek = E.out(T.span(t, BOX_EDGES[0], BOX_EDGES[1]));
      const EW = Math.max(1, Math.round(PB.w * ek)), EH = Math.max(1, Math.round(PB.h * ek));
      edges.forEach((q) => (q.visible = asm && t < BOX_SOLID + 0.1));
      if (edges[0].visible) {
        edges[0].setSize(EW, 1); edges[0].place(PB.x, PB.y + PB.h + dy);                  // top: left -> right
        edges[1].setSize(1, EH); edges[1].place(PB.x + PB.w, PB.y + PB.h - EH + dy);      // right: top -> down
        edges[2].setSize(EW, 1); edges[2].place(PB.x + PB.w - EW, PB.y + dy);             // bottom: right -> left
        edges[3].setSize(1, EH); edges[3].place(PB.x, PB.y + dy);                          // left: bottom -> up
      }
      bpFill.visible = asm && t >= BOX_EDGES[1] && t < BOX_SOLID; bpFill.place(PB.x + 1, PB.y + 1 + dy);
      box.visible = t >= BOX_SOLID && t < OUT + 0.15; box.place(PB.x, PB.y + dy);
      chipQ.forEach((ch) => {
        const arrive = CLICK[ch.h]; ch.q.visible = u >= arrive && t < OUT + 0.15;
        if (ch.q.visible) ch.q.place(ch.inBox[0], ch.inBox[1] + dy + (u - arrive < 0.07 ? 2 : 0));
      });
      const boxOn = t >= BOX_SOLID && t < OUT + 0.15;
      l1.visible = l2.visible = boxOn;
      entQ.forEach((q) => (q.visible = false)); ckQ.visible = okQ.visible = cursor.visible = badgeO.visible = badgeI.visible = false;
      if (boxOn) {
        l1.set({ text: typedText(t, COMMENT, CUE.comment) }); l1.place(PB.x + 8, PB.y + 35 + dy);
        const cmd = t >= S(CUE.promptChar) ? typedText(t, CMD, CUE.cmd, '>') : '';
        l2.set({ text: cmd }); l2.place(PB.x + 8, PB.y + 6 + dy);
        const onL2 = t >= S(CUE.promptChar);
        cursor.visible = (Math.floor(t * 4) % 2 === 0 || Math.abs(t - P0) < 0.1) && t < ENTER;
        if (onL2) { cursor.setSize(9, 20); cursor.place(PB.x + 10 + (cmd ? l2.w * 2 : 0), PB.y + 7 + dy); }
        else { cursor.setSize(5, 10); cursor.place(PB.x + 9 + l1.w, PB.y + 36 + dy); }
        if (t >= S(CUE.cmd[2])) { const pressed = t >= ENTER && t < ENTER + 0.3; const q = entQ[pressed ? 1 : 0]; q.visible = true; q.place(PB.x + 14 + l2.w * 2, PB.y + 6 + dy - (pressed ? 2 : 0)); }
        // v45_lvl: Max's chord shot / Charlie's hat presses ENTER (UI px; world -> UI through the camera)
        if (ENTER_V45 && t >= ENTER_UP - 0.2) {
          const toUI = (x, y) => [(x - L) * 320 / st.cam.vw, (y - Bt) * 180 / st.cam.vh];
          const kx = PB.x + 14 + l2.w * 2 + 15, ky = PB.y + 6 + dy + 13, pressed = t >= ENTER && t < ENTER + 0.3 ? 2 : 0;
          if (ENTER_V45 === 'chord') {
            const ag = t - (ENTER - ENTER_SHOT);
            if (ag >= 0 && ag < ENTER_SHOT + 0.16) {
              const [x0, y0] = toUI(H.R.x + (HUD48 ? 16 : -16), H.R.y + 21), k = Math.min(1, ag / ENTER_SHOT), Ls = Math.hypot(kx - x0, ky - y0), n = Math.round(Ls / 3 * k);
              for (let j = 0; j < n; j++) { if (ag > ENTER_SHOT + 0.1 && j % 2) continue; lvlUi.draw('px2', x0 + (kx - x0) * j * 3 / Ls, y0 + (ky - y0) * j * 3 / Ls, { solid: j % 3 ? '#ffe14d' : '#ffffff' }); }
              if (k >= 1 && ag < ENTER_SHOT + 0.1) lvlUi.draw('impact', kx, ky);
            }
            sparkle(lvlUi, t, ENTER, kx, ky, { n: 10, r: 22, color: PAL.yellow, seed: 91 });
          } else if (ENTER_V45 === 'hat' && t < OUT + 0.15) {
            if (t >= ENTER_UP && t < ENTER) {
              const [x0, y0] = toUI(H.C.x + 12, H.C.y + 30), q = (t - ENTER_UP) / (ENTER - ENTER_UP);
              const m = 1 - q, cx1 = kx + 50, cy1 = 40;   // boomerang curve: under the box, hooking up into the key from the right (never over the prompt text)
              lvlUi.draw('hat' + (Math.floor(t * 15) % 3), m * m * x0 + 2 * m * q * cx1 + q * q * kx, m * m * y0 + 2 * m * q * cy1 + q * q * (ky + 11), { s: 1.5 * HS });
            } else if (t >= ENTER) lvlUi.draw('hat0', kx, ky + 11 - pressed - (t - ENTER < 0.067 ? -1 : 0), { s: 1.5 * HS });
            sparkle(lvlUi, t, ENTER, kx, ky + 12, { n: 8, r: 18, color: PAL.yellow, seed: 92 });
          }
        }
        // the reply lands as a stamp on the box's top-right corner on "need?"
        if (t >= ENTER + 0.1) {
          const a = t - ENTER - 0.1, sc = a < 0.034 ? 3 : a < 0.1 ? 2.4 : 2;
          ckQ.visible = okQ.visible = badgeO.visible = badgeI.visible = true; ckQ.setScale(sc); okQ.setScale(sc);
          const bx = PB.x + PB.w - 94, by = PB.y + PB.h - 22 + dy; badgeO.place(bx, by); badgeI.place(bx + 1, by + 1);
          ckQ.place(bx + 6, by + 9); okQ.place(bx + 25, by + 3);
        }
      }
      // chant row (hero type) + translation
      chant.forEach((c) => { const a = t - T.snap(c.on); c.q.visible = t >= SHOUT && a >= 0 && t < 75.4; if (c.q.visible) { c.q.setScale(a < 0.034 ? 2.8 : a < 0.067 ? 2.3 : 2); c.q.place(c.x, 144); } });
      // (v4) 一切从这里出发 is type in the scene (the chant row + the rainbow 出发): no translation chip on top of it
      lvlUi.end();
      st.fx.flash = T.exactFrame(t, [SHOUT]) ? 0.9 : T.exactFrame(t, [FUN, ...OHS, LAUNCH.lights.green]) ? 0.45 : T.exactFrame(t, [STOP[0], ENTER]) ? 0.35 : 0;
    },
  };
  function boxDy(t) { return Math.round(120 * E.in(T.span(t, S(54.84), S(54.84) + 0.15))); }   // flies up into the bar on "That's it"
  function rope(b, x0, y0, x1, y1, c) { const n = Math.max(1, Math.round(Math.hypot(x1 - x0, y1 - y0))); for (let i = 0; i <= n; i++) b.draw('px1', x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, { solid: c }); }
  function STONE_DUST(b, u) { dust(b, u, JLAND, LAY.read.jade[0], LAY.read.jade[1], { n: 4, seed: 3 }); dust(b, u, RLAND, LAY.read.max[0], LAY.read.max[1], { n: 4, seed: 4 }); dust(b, u, CLAND, LAY.read.charlie[0], LAY.read.charlie[1], { n: 5, seed: 5 }); dust(b, u, DESC[1], -700, FLOOR, { n: 10, seed: 9, spread: 40 }); }
}
