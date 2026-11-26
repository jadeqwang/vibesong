// models r8 cast (2026-11-24): MAX on an r7-style body (Jade r7 proportions: ~6.1 heads, crown ~139.8 design units at unitScale
// K7 = 96.4 / 139.8, same world height as r6) with the r8 GM-recipe grafted head (faces/gen_max_gm.js: Hunyuan hy31_front face at
// ~390 density, fixed white eye whites, gentle 55% sculpt, smooth face normals, PixelLab state edits in faces/genstates_max_gm.js).
// Outfit after the max_v2 sprite (canon): white shirt with thin blue vertical stripes, untucked, open collar, sleeves rolled to
// mid-forearm; the dark-navy guitar strap from his left shoulder to his right hip; straight blue jeans; white sneakers; black
// tousled hair (in the graft). His Strat is the r6 item (heroes.js stratGeo), scaled to its r6 WORLD size (M.strat).
// Only with FIGDESIGN 'r7' + FACEDESIGN GM8 (facegen.js CASTGM8; heroes.js nativeModel). r6 Max is untouched.
import { ellipsoid, superEllipsoid, roundBox, cone, cylinder, clip, P } from './sdf.js';
import { lathe, tube, prim, liftPrim, tonePart, ramp, smooth, gauss, clamp } from './r7kit.js';
import { genHeadPrim, genPalette, genFaceRig } from './facegen.js';
import MAXH8 from './faces/gen_max_gm.js';
import ST_MAX8 from './faces/genstates_max_gm.js';
import MAXH_E from './faces/gen_max_ae.js';
import ST_MAX_E from './faces/genstates_max_ae.js';
import MAXH_F from './faces/gen_max_af.js';
import ST_MAX_F from './faces/genstates_max_af.js';
// r8e (Jade: Max must evoke her anime turnaround, inputs/max-anime.png): MAXDESIGN 'r8e' (default) = slender build, short straight
// hair head, calm face, wide-stripe loose shirt, navy strap down the left chest, light-wash loose jeans, natural-wood Strat;
// 'r8' = the first r8 Max (for comparison). ?maxdesign= / globalThis.MAXDESIGN / render.js --maxdesign.
const MAXD = (() => { try { const q = new URLSearchParams(globalThis.location?.search || '').get('maxdesign'); if (q === 'r8' || q === 'r8e' || q === 'r8f') return q; } catch (e) { /* no location */ }
  const g = globalThis.MAXDESIGN; return g === 'r8' || g === 'r8e' ? g : 'r8f'; })();
// r8f (Jade on r8e: good from the front, weird from the side; use the Hunyuan head shape): r8e body + the Hunyuan anime head's own
// 3D shape (skull depth, back curve, jaw / chin, brow, ears, tousled hair; graft --mix 1.0) with the r8e face colours / states baked on
const F8 = MAXD === 'r8f', E8 = MAXD === 'r8e' || F8;

export const LIFT = 40.8, CROWN = 139.8, K7 = 96.4 / CROWN;

const PAL = { skin: '#f0c4a4', skinShade: '#dba88a', shirt: '#f1f3f7', stripe: '#6d8ccb', placket: '#e6e9f0', button: '#b9bfcc', strap: '#26304e', strapHi: '#3a4670',
  jeans: '#4f72a8', jeansSeam: '#c99a4a', shoe: '#f4f4f2', shoeG: '#c9ccd4', sole: '#d9dbe0', soleD: '#9a9ea8', lace: '#dfe2e8', belt: '#2a2220' };
const RAMP = {
  skin: ramp('#c98d74', '#e0aa8c', '#fbdcc2'), shirt: ramp('#a9b4cc', '#cdd5e3', '#ffffff'), stripe: ramp('#3f5a94', '#5674b3', '#87a3dc', '#9bb4e6'),
  placket: ramp('#a3aec6', '#c7cfdd', '#f8f9fb'), jeans: ramp('#26406e', '#3a5a8f', '#6a8cc2', '#7c9ccf'), strap: ramp('#11162a', '#1b223b', '#3a4670'),
  shoe: ramp('#b2b9c9', '#d3d8e2', '#ffffff'), shoeG: ramp('#8b93a6', '#a7aebe', '#dde1e9'), sole: ramp('#b4b9c5', '#cdd1d9', '#f7f7f7'),
};
const PAL_E = { skin: '#f3c7a5', shirt: '#f3f4f6', stripe: '#86a0cc', placket: '#e9ebf0', strap: '#1c2233', strapHi: '#2c3550', jeans: '#7b9ac8', shoe: '#efede6', shoeG: '#d6d3ca', sole: '#e4e2db', lace: '#e8e6df' };
const RAMP_E = { shirt: ramp('#aab5ca', '#d0d7e4', '#ffffff'), stripe: ramp('#4f6a9e', '#6c88bd', '#a2b7dc', '#b4c6e4'), jeans: ramp('#3e5c8e', '#5c7cb0', '#9bb4da', '#adc3e2'),
  strap: ramp('#0a0d16', '#131826', '#2c3550'), shoe: ramp('#b9b6ad', '#d8d5cc', '#ffffff'), shoeG: ramp('#a29e94', '#bdb9ae', '#e9e6de') };
const WY = 0.75;
const crease = (th, y, th0, y0, halfLen, slope, depth, w, R = 8) => { let d = th - th0; if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI;
  const win = smooth(halfLen, halfLen * 0.45, Math.abs(d)); return win <= 0 ? 0 : depth * win * gauss(y - y0 - slope * d * R, w); };
const dsp = (Pr, g, grow = 1.6) => ({ f: (x, y, z) => Pr.f(x, y, z) + g(x, y, z), bb: Pr.bb.map((v, i) => v + (i < 3 ? -grow : grow)) });
/** Ramanujan perimeter of an ellipse with radii a, b */
const perim = (a, b) => Math.PI * (3 * (a + b) - Math.sqrt((3 * a + b) * (a + 3 * b)));

export function maxR7(H) {
  const { skeleton, LOOK, bi } = H;
  const MAXH = F8 ? MAXH_F : E8 ? MAXH_E : MAXH8, ST_MAX = F8 ? ST_MAX_F : E8 ? ST_MAX_E : ST_MAX8;
  const S = skeleton({ neck: 76 + LIFT, hip: 65.7, knee: 34.6, ankle: 6, shY: E8 ? 106.2 : 106.6, shZ: E8 ? 11.6 : 12.6, elY: 83.6, wrY: 62.2, legZ: E8 ? 6.6 : 7.0 });
  const M = { prims: [], cuts: [], decals: [], palette: { ...PAL, ...(E8 ? PAL_E : {}) }, unitScale: K7, look: { ...LOOK, ao: 0.2 } };
  const FOLD = {}; const RAMPX = { ...RAMP, ...(E8 ? RAMP_E : {}) };
  const W = E8 ? 0.88 : 1, WX = E8 ? 0.9 : 1;   // r8e: slender torso (z = width, x = depth scale)

  const add = (shape, part, mat, prio = 1) => M.prims.push(P(shape, part, mat, { prio }));
  const vol = (parts, mats, fn) => M.decals.push({ kind: 'vol', parts, mats, fn });
  const STRIPE = E8 ? 2.6 : 2.3, SW = E8 ? 1.15 : 0.75;   // stripe period / blue width (design units, along the arc)
  const stripeAt = (s) => { const f = s - STRIPE * Math.floor(s / STRIPE); return f < SW ? 'stripe' : 'shirt'; };

  // ---------------------------------------------------------------------------------------------- torso
  // jeans seat (shows below the untucked shirt hem), a dark belt hidden under the hem
  add(lathe([[57.0, 0.2, 0, 7.3 * WX, 12.6 * W], [62, 0.2, 0, 7.5 * WX, 13.0 * W], [68, 0.2, 0, 7.3 * WX, 12.6 * W], [73.5, 0.2, 0, 6.9 * WX, 11.9 * W]], 2.8, 1.2), 'torso', 'jeans', 2);
  for (const sg of [1, -1]) add(roundBox([-7.2, 63.6, sg * 6.4], [0.8, 3.0, 3.6], 0.5), 'torso', 'jeans', 2);   // back pockets
  // shirt: untucked, straight-ish, slightly fuller at the chest, falls loose to the hem
  const SK = E8 ? [[64.6, 0.4, 0, 7.6, 12.4], [70, 0.3, 0, 7.3, 12.0], [80, 0.2, 0, 6.7, 11.1], [90, 0.2, 0, 6.8, 11.4], [99, 0.3, 0, 7.0, 11.8], [106, 0.1, 0, 6.7, 11.7], [113.6, 0, 0, 5.6, 10.6]]
    : [[67.6, 0.4, 0, 7.8, 12.9], [72, 0.3, 0, 7.6, 12.6], [80, 0.2, 0, 7.1, 12.0], [90, 0.2, 0, 7.4, 12.5], [99, 0.3, 0, 7.8, 13.0], [106, 0.1, 0, 7.4, 12.8], [114, 0, 0, 6.0, 11.4]];   // r8e: slimmer chest, loose longer hem
  const SB = lathe(SK, 3.0, 1.8);
  const roofY = (x, z) => 113.4 - 0.26 * Math.max(0, Math.abs(z) - 3.6) - 0.08 * Math.abs(x);
  const sfold = (x, y, z) => { const ph = Math.atan2(z, x), az = Math.abs(z); let g = 0;
    if (x > 0) { g += 0.5 * gauss((az - 6.6) - (104 - y) * 0.22, 0.55) * smooth(107, 103, y) * smooth(84, 90, y);           // drape from each shoulder toward the placket
      g += 0.45 * gauss((az - 10.6) + (90 - y) * 0.15, 0.5) * smooth(86, 82, y) * smooth(72, 76, y); }                    // a soft pull at the waist sides
    else g += 0.45 * gauss((az - 8.6) - (104 - y) * 0.1, 0.6) * smooth(108, 104, y) * smooth(86, 92, y);
    g += 0.35 * smooth(SK[0][0] + 6.4, SK[0][0] + 2.4, y) * Math.pow(Math.max(0, Math.sin(ph * 9 + 0.7)), 3);                                     // the loose hem ripples
    return g; };
  FOLD.torso = sfold;
  const shirtMat = (x, y, z) => { const [cx, cz, rx, rz] = SB.sec(y); const t = Math.atan2((z - cz) / rz, (x - cx) / rx); return stripeAt((t / (2 * Math.PI) + 0.5) * perim(rx, rz)); };
  const openV = (x, y, z) => x > 2.2 && y > 104.5 && Math.abs(z) < 0.7 + (y - 104.5) * 0.42;
  add({ f: (x, y, z) => openV(x, y, z) ? 1 : Math.max(SB.f(x, y, z), (y - roofY(x, z)) * 0.9) + sfold(x, y, z), bb: [SB.bb[0] - 0.5, SK[0][0], SB.bb[2] - 0.5, SB.bb[3] + 0.5, 114, SB.bb[5] + 0.5] }, 'torso', shirtMat, 3);
  add(lathe([[100, 0.2, 0, 6.4 * WX, 10.8 * W], [108, 0.2, 0, 6.0 * WX, 9.8 * W], [113, 0.2, 0, 4.6, 8.2 * W]], 2.4, 1.0), 'torso', 'skin', 1);   // chest under the open neck
  // collar: a soft band round the back of the neck, the two points lying open on the chest
  add(clip(prim((x, y, z) => { const r = Math.hypot(x - 0.1, z), ro = 4.9 + 0.12 * (y - 112.4), ri = ro - 0.9;
    return Math.max(ri - r, r - ro, 112.0 - y, y - (115.4 - 1.2 * smooth(0.5, 4.5, x))); }, [-6, 112, -6, 6, 115.6, 6]), (x, y, z) => !(x > 2.2 && Math.abs(z) < 2.6)), 'torso', 'shirt', 4);
  for (const sg of [1, -1]) add(prim((x, y, z) => { const u = sg * z;   // collar point: a flat triangle-ish flap, from the band down to a point on the chest
    const tri = Math.max(1.2 - u + (113.4 - y) * 0.15, u - 5.0 + (113.4 - y) * 0.55, 108.8 - y, y - 113.6);
    return Math.max(tri, Math.abs(x - (SB.sec(y)[2] + 0.45 + 0.35 * (y - 109))) - 0.45); }, [3, 108.6, sg > 0 ? 0.8 : -5.6, 9.6, 113.8, sg > 0 ? 5.6 : -0.8]), 'torso', 'shirt', 5);
  vol(['torso'], ['shirt', 'stripe'], (x, y, z) => x > 4 && Math.abs(z) < 0.55 && y < 104.6 && y > SK[0][0] ? ((y - 70.4) - 4.6 * Math.floor((y - 70.4) / 4.6) < 0.75 && Math.abs(z) < 0.4 ? 'button' : 'placket') : null);   // placket + buttons
  // guitar strap: from the top of his LEFT shoulder across the chest to the RIGHT hip (raised band over the shirt), and down the back
  // r8e (the sheet): a wide navy strap straight down his LEFT chest to the guitar's upper horn (front), and across the back to the
  // RIGHT hip where the guitar's tail end is; both ends stop ON the shirt (no loop below the hem)
  const zl = E8 ? (x, y) => x > 0 ? -6.6 - (113.0 - y) * 0.04 : -9.0 + (113.0 - y) * 0.62 : (x, y) => -10.4 + (113.0 - y) * 0.6;
  const yEnd = E8 ? (x) => x > 0 ? 91.0 : 80.0 : () => 70.5, sw = E8 ? 1.55 : 1.25;
  const strapF = (x, y, z) => Math.max(SB.f(x, y, z) - 0.45, Math.abs(z - zl(x, y)) - sw, yEnd(x) - y, (y - roofY(x, z)) - 0.5);
  add(prim(strapF, [-9, 70, -13, 9.5, 114.2, 13]), 'torso', (x, y, z) => Math.abs(Math.abs(z - zl(x, y)) - (sw - 0.2)) < 0.22 ? 'strapHi' : 'strap', 6);

  // ---------------------------------------------------------------------------------------------- arms (sleeves rolled to mid-forearm)
  const armFold = (sg, zc) => (x, y, z) => { const th = Math.atan2(sg * (z - zc), x); let g = 0;
    g += crease(th, y, -0.5, 86.4, 1.3, -0.12, 0.7, 0.7, 4.6) + crease(th, y, 0.1, 81.6, 1.2, 0.14, 0.6, 0.7, 4.6);           // elbow break
    g += crease(th, y, 0.6, 93.0, 1.0, 0.3, 0.4, 0.7, 4.8) + crease(th, y, -0.2, 101.6, 1.1, -0.3, 0.45, 0.8, 4.8);          // upper sleeve
    return g; };
  for (const A of [S.R, S.L]) {
    const sg = A.sg, U = sg > 0 ? 'uarmR' : 'uarmL', L = sg > 0 ? 'larmR' : 'larmL', zc = sg * S.shZ, fold = armFold(sg, zc); FOLD[U] = FOLD[L] = fold;
    const sleeveMat = (x, y, z) => { const t = Math.atan2(z - zc, x); return stripeAt((t / (2 * Math.PI) + 0.5) * 2 * Math.PI * 4.4); };
    const ar = E8 ? 0.92 : 1;   // r8e: slimmer arms
    add(dsp(lathe([[83.0, 0, zc, 4.2 * ar, 4.2 * ar], [90, 0, zc, 4.4 * ar, 4.4 * ar], [100, 0.1, zc + sg * 0.2, 4.7 * ar, 4.6 * ar], [106.5, 0, zc, 4.6 * ar, 4.4 * ar], [111.0, 0, zc - sg * 0.5, 3.3, 3.2]], 2.6, 2.6), fold), U, sleeveMat, 2);
    add(ellipsoid([0, 83.6, zc], [4.25 * ar, 4.2, 4.25 * ar]), L, sleeveMat, 2);
    add(dsp(lathe([[75.6, 0.1, zc, 4.1 * ar, 4.1 * ar], [80.5, 0, zc, 4.15 * ar, 4.15 * ar], [84.2, 0, zc, 4.15 * ar, 4.15 * ar]], 2.6, 1.6), fold), L, sleeveMat, 2);
    add(lathe([[72.6, 0.1, zc, 4.15, 4.15], [74.4, 0.1, zc, 4.45, 4.45], [76.4, 0.1, zc, 4.3, 4.3]], 2.4, 0.7), L, (x, y) => y > 74.4 && y < 74.9 ? 'stripe' : 'shirt', 3);   // rolled cuff (inside of the shirt: white, one stripe)
    add(lathe([[61.0, 0.2, zc, 2.25, 2.25], [66, 0.2, zc, 2.75, 2.7], [73.5, 0.1, zc, 3.3, 3.2]], 2.4, 1.0), L, 'skin', 1);   // bare forearm
    for (const p of hand7('fist', S, A, L)) M.prims.push(p);
  }

  // ---------------------------------------------------------------------------------------------- legs: straight jeans, white sneakers
  const LZ = S.legZ + 0.2;   // r8e: loose STRAIGHT light-wash legs (no taper), the hem breaking on the shoe
  const TH = E8 ? (sg) => lathe([[34.0, 0.3, sg * LZ, 6.3, 6.1], [46, 0.3, sg * LZ, 6.4, 6.2], [58, 0.2, sg * LZ, 6.7, 6.4], [66.5, 0.2, sg * LZ, 6.9, 6.6]], 2.8, 2.4)
    : (sg) => lathe([[34.0, 0.3, sg * 7.2, 6.3, 6.1], [46, 0.3, sg * 7.1, 6.7, 6.5], [58, 0.2, sg * 7.0, 7.1, 6.8], [66.5, 0.2, sg * 7.0, 7.3, 7.0]], 2.8, 2.4);
  const SH = E8 ? (sg) => lathe([[2.4, 0.5, sg * LZ, 6.3, 6.1], [8.0, 0.3, sg * LZ, 6.0, 5.8], [16, 0.1, sg * LZ, 5.9, 5.8], [26, 0.1, sg * LZ, 6.0, 5.9], [35.0, 0.3, sg * LZ, 6.3, 6.1]], 2.8, 1.0)
    : (sg) => lathe([[3.0, 0.4, sg * 7.3, 5.9, 5.8], [8.0, 0.2, sg * 7.3, 5.5, 5.4], [16, 0.0, sg * 7.3, 5.3, 5.2], [26, 0.1, sg * 7.2, 5.7, 5.6], [35.0, 0.3, sg * 7.2, 6.3, 6.1]], 2.8, 1.0);
  const legFold = (sg, th3, sh3) => (x, y, z) => { const c = y > 34.6 ? th3.sec(y) : sh3.sec(y); const th = Math.atan2(sg * (z - c[1]), x - c[0]); let g = 0;
    g += crease(th, y, 0.2, 37.6, 0.9, 0.16, 0.75, 0.7) + crease(th, y, -0.25, 33.2, 0.9, -0.2, 0.65, 0.7) + crease(th, y, Math.PI, 35.2, 0.9, 0.1, 0.7, 0.8);   // knee break
    g += crease(th, y, -0.5, 60.0, 0.8, -0.5, 0.6, 0.7) + crease(th, y, -0.3, 57.4, 0.7, -0.45, 0.5, 0.7);                 // crotch whiskers
    g -= 0.5 * gauss(y - 6.4 - 0.6 * Math.sin(2 * th + 0.3), 1.4);                                                          // a small stack over the shoe
    g += crease(th, y, 0.5, 10.4, 1.3, 0.2, 0.7, 0.65) + crease(th, y, -0.7, 13.2, 1.2, -0.22, 0.6, 0.65) + crease(th, y, Math.PI, 11.0, 1.2, 0.15, 0.6, 0.7);
    return g; };
  const hemY = E8 ? (x) => 1.8 + 2.8 * smooth(-3.0, 6.0, x) : (x) => 2.6 + 3.4 * smooth(-3.0, 6.0, x);
  for (const A of [S.R, S.L]) {
    const sg = A.sg, T = sg > 0 ? 'thighR' : 'thighL', Sh = sg > 0 ? 'shinR' : 'shinL', th3 = TH(sg), sh3 = SH(sg), fold = legFold(sg, th3, sh3);
    FOLD[T] = FOLD[Sh] = fold; add(dsp(th3, fold), T, 'jeans', 2);
    add(dsp(ellipsoid([0.3, 34.6, sg * (E8 ? LZ : 7.2)], [6.3, 6.0, 6.1]), fold), Sh, 'jeans', 2);
    add(clip(dsp(sh3, fold), (x, y) => y > hemY(x)), Sh, 'jeans', 2);
    // canvas sneaker: low white upper, grey toe cap + side stripe, rubber sole
    const zc = sg * (E8 ? LZ + 0.2 : 7.5);
    const shoeMat = (x, y, z) => { const dz = Math.abs(z - zc); if (y < 0.9) return 'soleD'; if (y < 2.4) return 'sole';
      if (x > 11.4 && y < 4.4) return 'shoeG';
      if (dz < 1.5 && x > 2.0 && x < 9.4 && y > 4.2) return (Math.floor(x / 0.8) & 1) ? 'lace' : 'shoe';
      if (dz > 2.6 && x > -3.0 && x < 9.0 && Math.abs((y - 3.6) - 0.18 * (x - 2.0)) < 0.55) return 'shoeG';
      return 'shoe'; };
    add(clip(roundBox([4.0, 1.3, zc], [10.2, 1.3, 4.4], 1.1), (x, y) => y > (x - 11.8) * 0.5 && y > (-4.6 - x) * 0.55), Sh, shoeMat, 1);
    add(superEllipsoid([-0.6, 4.6, zc], [5.6, 3.0, 4.1], 2.8), Sh, shoeMat, 1);
    add(ellipsoid([8.8, 3.6, zc], [5.2, 2.6, 4.2]), Sh, shoeMat, 1);
    add(roundBox([4.2, 4.3, zc], [4.6, 2.3, 3.9], 1.5), Sh, shoeMat, 1);
  }

  // ---------------------------------------------------------------------------------------------- head: the r8 grafted GM head
  Object.assign(M.palette, genPalette(MAXH, ST_MAX));
  // hair tone: the generated hair is one flat blue-black; give it the sprite's soft grey sheen on the upper slopes, broken by locks
  const hairMats = new Set(MAXH.hair.map((q) => `g${MAXH.tag}_${q}`)); const HR = ramp('#030409', '#080a12', '#2b3140', '#434b5c');
  for (const n of hairMats) RAMPX[n] = HR;
  const Hh = [];
  Hh.push(P(cone([0.4, 70.0, 0], [0.4, 79.4, 0], 3.2, 3.1), 'head', 'skin'));                                           // neck (open collar)
  const GH = genHeadPrim(MAXH); Hh.push(P(GH, 'head', GH.mat, { prio: 3 }));
  if (E8 && !F8) {   // r8e (the sheet): short tousled hair breaks into a few pointed tufts at the crown and along the fringe (not a smooth bowl)
    const hm = `g${MAXH.tag}_${MAXH.hair[Math.floor(MAXH.hair.length / 2)]}`;
    const T = (pts) => Hh.push(P(tube(pts), 'head', hm, { prio: 4 }));
    // fringe: short pointed locks falling forward over the forehead, slightly uneven
    for (const [z, len, dz] of [[-4.6, 3.4, -0.7], [-2.4, 4.2, -0.3], [-0.2, 3.6, 0.2], [2.0, 4.4, 0.4], [4.2, 3.2, 0.8]]) T([[5.6, 97.6, z * 0.9, 1.05], [7.4, 95.4, z, 0.8], [8.0, 97.6 - len, z + dz, 0.22]]);
    // crown / top: tufts sticking up and back
    for (const [x, z, dx, dy, dz] of [[1.5, -3.0, -1.0, 2.4, -1.2], [0.0, 2.6, -1.4, 2.6, 1.1], [-2.6, 0.0, -2.2, 2.6, 0.2], [-5.0, -3.4, -2.4, 1.8, -1.3], [-5.4, 3.2, -2.4, 1.6, 1.4], [-8.0, 0.4, -2.2, 0.6, 0.3], [3.6, 0.6, 0.6, 2.2, 0.2]]) {
      const y0 = 103.2 - 0.06 * x * x - 0.08 * z * z; T([[x, y0 - 1.2, z, 1.3], [x + dx, y0 + dy, z + dz, 0.25]]); }
    for (const sg of [1, -1]) Hh.push(P(superEllipsoid([-0.3, 84.4, sg * 7.9], [1.15, 1.9, 0.7], 2.2), 'head', 'skin', { prio: 5 }));   // ears (the sheet shows them; the graft's were flat)
    // sides: short pointed locks over the temples
    for (const sg of [1, -1]) for (const [x, y] of [[3.8, 94.6], [1.2, 95.2], [-1.6, 95.0]]) T([[x, y + 1.6, sg * 8.6, 0.95], [x + 0.8, y - 2.6, sg * 9.2, 0.25]]);
  }
  for (const p of Hh) M.prims.push(liftPrim(p, LIFT));
  M.partLook = { head: { ...M.look, ao: 0.05, edge: 0.01, jitter: 0.008, edgeAttr: false } };   // GM recipe: smooth-shaded face, almost no AO / edge rings
  M.handC = [0.5, S.wrY - 3.6 - S.elY, 0];
  // the r6 Strat at its r6 world size (r7 units are K7 smaller: scale the mesh by 1 / K7 * 0.93); base = body centre, J.body space (hip pivot)
  M.strat = { gscale: 0.93 / K7, base: E8 ? [10.6, 9.4, 3.4] : [11.2, 8.6, 3.6], pal: E8 ? { body: '#d7b07a', guard: '#f4f1e8', maple: '#e6c995', board: '#5a3a26' } : null };   // r8e: natural-wood body, white guard

  // ---------------------------------------------------------------------------------------------- rig data (heroes.js buildRig)
  const chestMats = new Set(['shirt', 'stripe', 'placket', 'button', 'strap', 'strapHi']);
  M.rig = { waist: 80.2, footMats: ['shoe', 'sole', 'soleD', 'shoeG', 'lace'], ankleTop: 7.6, ballX: 8.0, footX: [-5.8, 13.4],
    chest: (x, y, z, m) => chestMats.has(m) || (m === 'skin' && y >= 80.2) };
  M.springs = () => [];
  M.handPoses = ['relax', 'grip', 'point', 'open'];
  M.handPose = (pose, S2, A) => hand7(pose, S2, A, 'hv');

  // ---------------------------------------------------------------------------------------------- tone pass
  const lockC = (x, y, z) => Math.sin(8 * Math.atan2(z, x + 1.5) + 0.9 * Math.sin(0.5 * y)) ;   // tousled locks radiating from the crown
  const strandM = E8 ? (x, y, z) => Math.sin(27 * Math.atan2(z, x + 1.5) + 0.35 * Math.sin(0.4 * y))   // r8e: short straight hair, near-straight strands from the crown
    : (x, y, z) => Math.sin(23 * Math.atan2(z, x + 1.5) + 1.4 * Math.sin(0.7 * y + 2 * Math.atan2(z, x)));
  const CFG = { ramp: RAMPX, wy: WY, r1: 3, r2: 6, wc1: 2.0, wc2: 3.4, rs: 2, k: { skin: 0.85, strap: 0.8 },
    adjust: (s, x, y, z, mat, part, n) => {
      if (mat === 'skin' && part === 'head') return 0;   // the neck: flat (no dark band under the hair / jaw)
      if (hairMats.has(mat)) { const cl = lockC(x, y - LIFT, z); return (s - WY * n[1]) * 0.6 + 1.0 * gauss(n[1] - 0.55, 0.2) * (cl > 0 ? 1 : 0.2) - (cl < -0.8 ? 0.5 : 0); }
      if (mat === 'jeans' && part === 'torso' && x > 6 && Math.abs(z - 0.2) < 0.25 && y < 73 && y > 60) return s - 0.7;   // fly seam
      return s; },
    paint: (s, x, y, z, mat, part) => {
      const f = FOLD[part];
      if (f && (mat === 'jeans' || mat === 'shirt' || mat === 'stripe')) { const g = f(x, y, z); if (g > 0.28) return s - 0.3 - 0.9 * g; if (g < -0.4) return s + 0.5; if (f(x, y + 1.0, z) > 0.5) return s + 0.55; return s; }
      if (hairMats.has(mat)) return strandM(x, y - LIFT, z) > 0.85 ? s - 0.6 : s;
      return s; } };
  M.post = (G, part) => tonePart(G, part, CFG);
  M.faceRig = (m, palette) => genFaceRig(m, palette, Math.round(LIFT * H.RES), ST_MAX);
  return { M, S };
}

/** r7 hands (copy of jade_r7.js hand7, so Jade's file stays untouched): 'fist' | 'relax' | 'open' | 'point' | 'grip' */
function hand7(pose, S, A, part) {
  const sg = A.sg, zc = A.sh[2], wy = S.wrY, hc = [0.5, wy - 3.6, zc]; const out = []; const sk = (sh) => out.push(P(sh, part, 'skin', { prio: 6 }));
  const fingers = (lens, curl) => [2.0, 0.8, -0.4, -1.6].forEach((fx, i) => { const top = wy - 5.0, L = lens[i];
    if (!curl) { sk(roundBox([fx, top - L / 2 + 0.2, zc], [0.42, L / 2 + 0.2, 0.62], 0.25)); return; }
    sk(roundBox([fx, top - L * 0.3 + 0.2, zc], [0.42, L * 0.3 + 0.2, 0.62], 0.25)); sk(roundBox([fx, top - L * 0.78, zc - sg * 0.4], [0.42, L * 0.24, 0.6], 0.25)); });
  const palm = () => sk(superEllipsoid([0.3, wy - 2.7, zc], [2.3, 2.75, 1.25], 2.6));
  if (pose === 'relax') { palm(); fingers([3.3, 3.8, 3.4, 2.6], true); sk(cone([2.2, wy - 2.0, zc - sg * 0.5], [3.3, wy - 5.2, zc - sg * 1.0], 0.8, 0.62)); }
  else if (pose === 'open') { palm(); fingers([3.9, 4.4, 4.0, 3.1], false); sk(cone([2.2, wy - 2.0, zc - sg * 0.4], [4.6, wy - 3.6, zc - sg * 0.9], 0.8, 0.62)); }
  else if (pose === 'point') {
    const fist = superEllipsoid([0.0, wy - 3.2, zc], [2.3, 2.9, 1.9], 2.6);
    sk({ f: (x, y, z) => fist.f(x, y, z) + (y < wy - 4.6 && [0.2, -1.0].some((gx) => Math.abs(x - gx) < 0.21) ? 0.45 : 0), bb: fist.bb });
    sk(roundBox([1.8, wy - 7.6, zc], [0.45, 2.5, 0.62], 0.3)); sk(cone([1.6, wy - 1.9, zc - sg * 1.3], [2.9, wy - 4.2, zc - sg * 1.6], 0.85, 0.7));
  } else if (pose === 'grip') {
    const hy = hc[1];
    sk(superEllipsoid([hc[0] - 1.4, hy, zc], [1.5, 3.2, 2.2], 2.6));
    const fr = superEllipsoid([hc[0] + 1.0, hy - 0.4, zc], [1.7, 2.9, 2.2], 2.6);
    sk({ f: (x, y, z) => (x - hc[0] - 0.2) ** 2 + (y - (hy + 0.1)) ** 2 <= 1.2 * 1.2 ? 1 : fr.f(x, y, z) + (x > hc[0] + 1.2 && [-1.0, 0.2, 1.4].some((gz) => Math.abs(z - zc - gz * 0.8) < 0.21) ? 0.45 : 0), bb: fr.bb });
    sk(cone([hc[0] + 0.4, hy + 2.0, zc - sg * 1.4], [hc[0] + 2.1, hy + 0.9, zc - sg * 1.7], 0.85, 0.75));
  } else {
    const a = [0.565, -0.825], pf = [0.825, 0.565];
    const core = cylinder(hc, [a[0], a[1], 0], 2.55, 2.7, 1.0);
    sk({ f: (x, y, z) => { const px = x - hc[0], py = y - hc[1]; const t = px * a[0] + py * a[1], q = px * pf[0] + py * pf[1];
      return core.f(x, y, z) + (q > -1.0 && [-1.35, 0, 1.35].some((tc) => Math.abs(t - tc) < 0.22) ? 0.45 : 0); }, bb: core.bb });
    sk(cone([0.2, wy - 0.2, zc], [hc[0] - 0.6, hc[1] + 1.0, zc], 2.0, 2.3));
    const T0 = [hc[0] + pf[0] * 2.2 - a[0] * 1.5, hc[1] + pf[1] * 2.2 - a[1] * 1.5, zc - sg * 1.1], T1 = [hc[0] + pf[0] * 2.45 + a[0] * 0.9, hc[1] + pf[1] * 2.45 + a[1] * 0.9, zc - sg * 1.3];
    sk(cone(T0, T1, 0.85, 0.7));
  }
  return out;
}
