// models r8 cast (2026-11-24): CHARLIE on an r7-style body (Jade r7 proportions, ~6.1 heads, same skeleton / design space / unit
// scale K7) with his own outfit from the PixelLab canon sprite charlie_v3 (charcoal tee, brown leather guitar strap, slim dark-blue
// jeans with rolled cuffs, brown leather boots), the GM-recipe grafted head (faces/gen_charlie_gm.js: hy31_front face at ~390,
// fixed white sclera, 55% sculpt, smooth face normals, PixelLab face states faces/genstates_charlie_gm.js) and a MODELLED beige tweed
// flat cap (soft eight-panel crown pulled forward onto a short stiff brim) with his brown curls showing under it.
// Only with FIGDESIGN 'r7' + FACEDESIGN 'GM8' (facegen.js CASTGM8; heroes.js nativeModel). r6 Charlie is untouched.
// Head space as jade_r7.js (chin 76.2, face front x 7.6; lifted by LIFT); +x = facing, +z = his right.
import { ellipsoid, superEllipsoid, roundBox, cone, cylinder, ring, clip, P, hash } from './sdf.js';
import { lathe, tube, prim, liftPrim, liftDecal, tonePart, ramp, smooth, gauss, clamp } from './r7kit.js';
import { genPalette, genHeadPrim, genFaceRig } from './facegen.js';
import { LIFT, K7 } from './jade_r7.js';
// r8e (Jade's anime sheet): the head is now gen_charlie_e (Hunyuan hy31_front on a PixelLab cute redraw of the sheet's front head:
// longer lean face, gentle half-smile, near-black curls). The r8 head (gen_charlie_gm) stays on disk for comparison.
import CHE from './faces/gen_charlie_e.js';
import STE from './faces/genstates_charlie_e.js';
// r8f (Jade on r8e: good from the front, weird from the side): FACEDESIGN GM8F = the head SHAPE of the Hunyuan run on her anime sheet's
// head close-up (skull depth, back curve, jaw / chin, cheeks, ears, brow profile, the hair mass under the cap) with the r8e face and
// states painted on its front (tools/sprites/charlie_head8f.py -> gen_charlie_f / genstates_charlie_f). GM8 keeps r8e.
import CHF from './faces/gen_charlie_fc.js';   // route C (chosen): the r8e source mesh's own 3D shape, raw sculpt (no plate)
import STF from './faces/genstates_charlie_fc.js';
import { CHARLIE8F } from './facegen.js';
const CH = CHARLIE8F ? CHF : CHE, ST = CHARLIE8F ? STF : STE;

const PAL = { skin: '#f1c3a2', skinShade: '#d99f80', tee: '#5d5f66', teeRib: '#4b4d54', strap: '#7a4526', strapHi: '#9a5e37', buckle: '#b8a07a',
  jeans: '#3a5888', jeansHi: '#5576a8', jeansSeam: '#c69a52', boot: '#8a5330', bootD: '#5e341c', bootSole: '#3a2a22', lace: '#4a2c1a',
  cap8: '#cdb994', capTw8: '#c3ae89', capSeam8: '#a3916f', capShade8: '#998764', capBrim8: '#b9a886', capBtn8: '#bfae8e', hair8: '#211a17' };
const RAMP = {
  skin: ramp('#c38669', '#dba283', '#f6cba8'), tee: ramp('#35373d', '#46484f', '#73757d', '#858790'), teeRib: ramp('#2e3035', '#3d3f45', '#5d5f66'),
  strap: ramp('#4a2713', '#5f341c', '#94593a', '#a86c48'), jeans: ramp('#22365a', '#2e4670', '#4f70a4', '#6283b8'), jeansHi: ramp('#36507c', '#45618f', '#6c8ec2'),
  boot: ramp('#4f2a14', '#6c3d21', '#a96c42', '#bd7f52'), bootD: ramp('#38200f', '#4a2a16', '#76472a'), bootSole: ramp('#221812', '#2e211a', '#4b3a30'),
  cap8: ramp('#9a896a', '#b3a283', '#d9cbae', '#e3d7bd'), capTw8: ramp('#94835f', '#ab9a78', '#d2c3a2'), capSeam8: ramp('#7e6e52', '#958466', '#b8a888'),
  capShade8: ramp('#7e6e54', '#958569', '#bcae92'), capBrim8: ramp('#8c7c5e', '#a19172', '#c2b394'), hair8: ramp('#0a0807', '#120f0d', '#3a302b', '#4e423b'),
};
const WY = 0.75;
const crease = (th, y, th0, y0, halfLen, slope, depth, w, R = 8) => { let d = th - th0; if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI;
  const win = smooth(halfLen, halfLen * 0.45, Math.abs(d)); return win <= 0 ? 0 : depth * win * gauss(y - y0 - slope * d * R, w); };
const dsp = (Pr, g, grow = 1.6) => ({ f: (x, y, z) => Pr.f(x, y, z) + g(x, y, z), bb: Pr.bb.map((v, i) => v + (i < 3 ? -grow : grow)) });

/** the flat cap's band (bottom edge) height in head space: lower at the front (over the fringe), higher at the back */
const capYb = (x) => 94.1 + 0.12 * x;   // r8e: pulled a little lower at the front
const CAPC = [-1.8, 0], CAPR = [12.1, 12.1];   // r8e: a bigger, puffier crown (the sheet / Hunyuan head-run cap)   // crown footprint centre (x, z) / radii
/** the crown's top height over (x, z) (head space): domed, highest behind the middle, sloping down to the front; a soft puff at the back */
function capTopY(x, z) { const [cx, cz] = CAPC, [rx, rz] = CAPR, r2 = ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2; if (r2 >= 1) return -1e9;
  const dome = Math.pow(1 - r2, 0.42), front = smooth(-6.0, 9.0, x);
  return capYb(x) + (8.4 - 4.0 * front) * dome + 1.3 * Math.pow(1 - r2, 3) * (1 - front); }

/** Charlie r7 body + grafted head. hat: the flat cap on (else the curl dome: 'charlie_nohat') */
export function charlieR7(hat, H) {
  const { skeleton, RES, bi, LOOK } = H;
  const S = skeleton({ neck: 76 + LIFT, hip: 65.7, knee: 34.6, ankle: 6, shY: 106.4, shZ: 11.8, elY: 83.6, wrY: 62.2, legZ: 7.4 });
  const M = { prims: [], cuts: [], decals: [], palette: { ...PAL }, unitScale: K7, look: { ...LOOK, ao: 0.2 } };
  const FOLD = {};
  const add = (shape, part, mat, prio = 1) => M.prims.push(P(shape, part, mat, { prio }));
  const vol = (parts, mats, fn) => M.decals.push({ kind: 'vol', parts, mats, fn });

  // ---------------------------------------------------------------------------------------------- torso
  // jeans seat (slim, mid rise) under the untucked tee
  add(lathe([[57.0, 0.2, 0, 7.6, 13.2], [62, 0.2, 0, 7.8, 13.4], [67.5, 0.2, 0, 7.6, 12.9], [74.5, 0.2, 0, 6.7, 11.3], [79.5, 0.2, 0, 6.3, 10.6], [82.0, 0.2, 0, 6.2, 10.4]], 2.7, 1.2), 'torso', 'jeans', 2);
  for (const sg of [1, -1]) add(roundBox([-7.2, 69.4, sg * 5.8], [0.7, 3.4, 3.4], 0.5), 'torso', 'jeans', 2);   // back pockets
  vol(['torso'], ['jeans'], (x, y, z) => (x < -6.5 && y > 66 && y < 72.8 && Math.abs(Math.abs(z) - 5.8) > 3.0 && Math.abs(Math.abs(z) - 5.8) < 3.45) ? 'jeansSeam' : null);   // back-pocket stitch
  // charcoal crew-neck tee: straight, a little loose, hem at the high hip, sloped shoulders
  const roofY = (x, z) => 113.0 - 0.3 * Math.max(0, Math.abs(z) - 3.6) - 0.08 * Math.abs(x);
  const TK = [[74.6, 0.3, 0, 6.8, 11.2], [79, 0.3, 0, 6.5, 10.8], [87, 0.3, 0, 6.1, 10.2], [95, 0.4, 0, 6.3, 10.7], [102, 0.4, 0, 6.5, 11.2], [108, 0.3, 0, 6.1, 11.1], [113, 0.2, 0, 5.0, 9.6]];   // r8e: leaner
  const TB = lathe(TK, 2.6, 1.6);
  const tfold = (x, y, z) => { const az = Math.abs(z); let g = 0;
    g += 0.45 * gauss((az - 6.4) - (106 - y) * 0.18, 0.55) * smooth(108, 103, y) * smooth(92, 96, y);    // drape from the shoulder seam
    g += 0.4 * gauss(az - 8.6 + (y - 80) * 0.25, 0.5) * smooth(86, 82, y) * smooth(75.5, 78, y);          // soft folds above the hem at the sides
    g += 0.35 * gauss(az - 2.5 - (y - 82) * 0.1, 0.5) * smooth(86, 82, y) * smooth(75.5, 78, y) * (x > 0 ? 1 : 0.6);
    return g; };
  FOLD.torso = tfold;
  add({ f: (x, y, z) => Math.max(TB.f(x, y, z), (y - roofY(x, z)) * 0.9) + tfold(x, y, z), bb: [TB.bb[0] - 0.5, 74.6, TB.bb[2] - 0.5, TB.bb[3] + 0.5, 113.4, TB.bb[5] + 0.5] }, 'torso', 'tee', 3);
  for (const sg of [1, -1]) add(ellipsoid([0.2, 107.0, sg * 10.2], [3.9, 3.6, 3.4]), 'torso', 'tee', 3);       // shoulder points
  add(clip(CHARLIE8F ? ring(0.6, 0, 111.2, 113.4, 3.9, 5.0) : ring(0.3, 0, 111.4, 113.6, 3.2, 4.25), () => true), 'torso', 'teeRib', 4);   // r8f: wider for the thicker neck                             // ribbed crew neck
  vol(['torso'], ['tee'], (x, y) => y < 75.6 ? 'teeRib' : null);                                                   // hem stitch line
  // brown leather guitar strap: over his LEFT shoulder, down his left chest (front), diagonally across the back to his right hip
  const zF = (y) => -6.9 - (112 - y) * 0.055, zB = (y) => -6.6 + (112 - y) * 0.47;
  const strapF = (x, y, z) => x > 0 && y > 76 && y < 112.5 && Math.abs(z - zF(y)) < 1.55;
  const strapB = (x, y, z) => x < 0 && y > 77 && y < 112.5 && Math.abs(z - zB(y)) < 1.55 * 1.1;
  const strapT = (x, y, z) => y > 108.5 && Math.abs(z + 6.85) < 1.55;
  add(prim((x, y, z) => { if (!(strapF(x, y, z) || strapB(x, y, z) || strapT(x, y, z))) return 1; return Math.max(TB.f(x, y, z), (y - roofY(x, z)) * 0.9) - 0.45; }, [TB.bb[0] - 1, 76, TB.bb[2] - 1, TB.bb[3] + 1, 114, TB.bb[5] + 1]), 'torso',
    (x, y, z) => (strapF(x, y, z) && Math.abs(Math.abs(z - zF(y)) - 1.35) < 0.2) || (strapB(x, y, z) && Math.abs(Math.abs(z - zB(y)) - 1.5) < 0.2) ? 'strapHi' : 'strap', 5);
  add(roundBox([6.7, 98.0, zF(98)], [0.5, 1.2, 1.5], 0.3), 'torso', (x, y, z) => Math.abs(y - 98) < 0.6 && Math.abs(z - zF(98)) < 0.7 ? 'strap' : 'buckle', 6);   // strap buckle

  // ---------------------------------------------------------------------------------------------- arms (short sleeves, bare forearms)
  const armFold = (sg, zc) => (x, y, z) => { const th = Math.atan2(sg * (z - zc), x); return crease(th, y, 0.4, 101.5, 1.0, 0.3, 0.45, 0.6, 4.6) + crease(th, y, -0.4, 104.2, 1.0, -0.3, 0.4, 0.6, 4.6); };
  for (const A of [S.R, S.L]) {
    const sg = A.sg, U = sg > 0 ? 'uarmR' : 'uarmL', L = sg > 0 ? 'larmR' : 'larmL', zc = sg * S.shZ, fold = armFold(sg, zc); FOLD[U] = fold;
    add(lathe([[82.6, 0, zc, 3.5, 3.5], [90, 0, zc, 3.85, 3.8], [98, 0.1, zc, 4.15, 4.1], [106, 0, zc, 4.3, 4.2], [110, 0, zc - sg * 0.3, 3.8, 3.7]], 2.3, 1.6), U, 'skin', 1);
    add(dsp(lathe([[95.2, 0.1, zc + sg * 0.25, 5.15, 5.05], [99, 0.1, zc + sg * 0.3, 5.3, 5.15], [105.5, 0, zc + sg * 0.2, 5.3, 5.05], [111.2, 0, zc - sg * 0.5, 3.9, 3.7]], 2.6, 1.6), fold), U, 'tee', 2);
    vol([U], ['tee'], (x, y) => y < 96.0 ? 'teeRib' : null);                                                       // sleeve hem
    add(ellipsoid([0, 83.6, zc], [3.45, 3.5, 3.45]), L, 'skin', 1);                                                  // elbow
    add(lathe([[61.6, 0.3, zc, 2.2, 2.1], [64.5, 0.3, zc, 2.55, 2.45], [71, 0.3, zc, 3.25, 3.1], [77.5, 0.2, zc, 3.45, 3.35], [84, 0, zc, 3.4, 3.4]], 2.3, 1.2), L, 'skin', 1);
    for (const p of hand7('fist', S, A, L)) M.prims.push(p);
  }

  // ---------------------------------------------------------------------------------------------- legs: slim straight jeans, rolled cuffs, boots
  const TH = (sg) => lathe([[34.0, 0.3, sg * 7.6, 6.2, 6.1], [45, 0.3, sg * 7.7, 6.7, 6.6], [57, 0.2, sg * 7.7, 7.3, 7.1], [66.5, 0.2, sg * 7.5, 7.6, 7.4]], 2.7, 2.0);
  const SH = (sg) => lathe([[10.6, -0.2, sg * 8.0, 5.8, 5.8], [16, -0.1, sg * 7.9, 5.7, 5.7], [26, 0.1, sg * 7.8, 6.1, 6.0], [35.0, 0.3, sg * 7.7, 6.6, 6.5]], 2.6, 1.0);
  const legFold = (sg, th3, sh3) => (x, y, z) => { const c = y > 34.6 ? th3.sec(y) : sh3.sec(y); const th = Math.atan2(sg * (z - c[1]), x - c[0]); let g = 0;
    g += crease(th, y, 0.15, 37.6, 0.9, 0.16, 0.65, 0.65) + crease(th, y, -0.3, 33.2, 0.9, -0.2, 0.55, 0.6) + crease(th, y, Math.PI, 35.2, 0.9, 0.1, 0.6, 0.7);   // knee break + back of the knee
    g += crease(th, y, -0.55, 60.5, 0.8, -0.5, 0.55, 0.6) + crease(th, y, -0.75, 57.6, 0.7, -0.45, 0.45, 0.6);       // crotch whiskers
    g += crease(th, y, 0.4, 15.6, 1.2, 0.2, 0.55, 0.6) + crease(th, y, -0.6, 18.4, 1.1, -0.22, 0.5, 0.6);           // a little stacking above the cuff
    return g; };
  for (const A of [S.R, S.L]) {
    const sg = A.sg, T = sg > 0 ? 'thighR' : 'thighL', Sh = sg > 0 ? 'shinR' : 'shinL', th3 = TH(sg), sh3 = SH(sg), fold = legFold(sg, th3, sh3);
    FOLD[T] = FOLD[Sh] = fold; add(dsp(th3, fold), T, 'jeans', 2);
    add(dsp(ellipsoid([0.3, 34.6, sg * 7.7], [6.6, 5.6, 6.5]), fold), Sh, 'jeans', 2);
    add(dsp(sh3, fold), Sh, 'jeans', 2);
    add(lathe([[10.0, -0.2, sg * 8.0, 6.35, 6.35], [13.2, -0.2, sg * 8.0, 6.3, 6.3]], 2.4, 0.6), Sh, 'jeansHi', 3);   // rolled cuff (lighter inside)
    vol([Sh], ['jeansHi'], (x, y) => Math.abs(y - 11.6) < 0.25 ? 'jeans' : null);
    // brown leather lace-up boot: rounded toe, low heel, dark sole, shaft under the cuff
    const zc = sg * 8.0;
    const bootMat = (x, y, z) => { if (y < 1.1) return 'bootSole'; if (y < 1.7 && x > -4) return 'bootD';
      if (Math.abs(z - zc) < 1.4 && x > 1.6 && x < 7.4 && y > 4.6 && (Math.floor(y / 0.8) & 1)) return 'lace';
      if (x > 8.4 && y < 4.6) return 'bootD'; return 'boot'; };
    add(clip(roundBox([3.4, 1.0, zc], [9.4, 1.0, 4.4], 0.8), (x, y) => y > (x - 12.2) * 0.6), Sh, bootMat, 1);   // sole
    add(superEllipsoid([-0.6, 5.8, zc], [5.2, 4.4, 4.5], 2.6), Sh, bootMat, 1);                                 // heel / ankle
    add(ellipsoid([7.6, 3.9, zc], [5.0, 2.8, 4.3]), Sh, bootMat, 1);                                            // toe
    add(roundBox([3.6, 5.0, zc], [4.6, 3.0, 4.2], 1.6), Sh, bootMat, 1);                                         // vamp
    add(cone([0.0, 6.0, zc], [0.1, 11.4, zc], 5.2, 5.1), Sh, bootMat, 1);                                        // shaft (under the cuff)
  }

  // ---------------------------------------------------------------------------------------------- head (head space, lifted)
  const Hh = { prims: [], cuts: [], decals: [] };
  const hadd = (shape, mat, prio = 1) => Hh.prims.push(P(shape, 'head', mat, { prio }));
  Object.assign(M.palette, genPalette(CH, ST));
  for (const q of CH.hair) { const n = `g${CH.tag}_${q}`, c = M.palette[n]; if (!c) continue;   // r8e: the graft's curls -> near-black, a touch warm (the anime sheet)
    const v = [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)), t = [30, 23, 20], k = 0.55; M.palette[n] = '#' + v.map((a, i) => Math.round(a + (t[i] - a) * k).toString(16).padStart(2, '0')).join(''); }
  if (CHARLIE8F) { hadd(cone([0.2, 69.4, 0], [1.0, 77.6, 0], 4.0, 3.6), 'skin'); hadd(ellipsoid([-0.6, 70.6, 0], [4.8, 2.4, 6.0]), 'skin'); }   // r8f: a thicker neck leaning a little forward, flaring into the trapezius
  else hadd(cone([0.4, 69.6, 0], [0.4, 79.0, 0], 3.0, 3.1), 'skin');                                                    // neck (into the crew neck)
  // the graft gives the FACE, ears and the fringe / sideburn curls in front (x > -1.5); its generated hair behind flares far out
  // under the generated cap (|z| 14, x -17, a box in profile), so the back and sides are MODELLED: a round skull of hair + curl clumps
  // that peek out under the cap band and taper to the nape. Graft cells above the cap band (the generated cap) are dropped.
  const front = (x, y, z) => x > -1.5 && ((x + 1.6) / 10.3) ** 2 + ((y - 87.5) / 12.6) ** 2 + (z / 11.6) ** 2 <= 1;
  const GH0 = genHeadPrim(CH);
  const capLike = new Set(CH.palette.map((h, q) => { const c = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)); return c[0] - c[2] < 76 && 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2] > 100 ? `g${CH.tag}_${q}` : null; }).filter(Boolean));
  const envF = (x, y, z) => ((x + 1.6) / (11.8 - 1.8 * smooth(86, 79, y))) ** 2 + ((y - 88.0) / 13.6) ** 2 + (z / (12.4 - 1.2 * smooth(85, 79, y))) ** 2;   // r8f: trims the generated hair's boxy back / straight-cut bottom into a rounded back + tapered nape
  const napeF = (x, z) => 74.0;   // r8f: the generated hair now hangs below the chin line (graft --hair_floor); the locks below break its edge
  const hairM = genHeadPrim(CH).hairMats;
  const GH = CHARLIE8F ? genHeadPrim(CH, (x, y, z, mat) => y < capYb(x) + 0.4 && !(capLike.has(mat) && (x < 2.5 || y > 92.0)) && (!hairM.has(mat) || x > 2.0 || (envF(x, y, z) <= 1 && y > napeF(x, z))))   // r8f: the generated head whole (its own skull, ears, hair mass) up to the cap band, minus the generated cap's beige underside
    : genHeadPrim(CH, (x, y, z, mat) => y < capYb(x) + 0.4 && (!GH0.hairMats.has(mat) ? x > -1.5 || y < 79.0 : front(x, y, z) && !(y < 88.6 && Math.abs(z) > 7.0 && x < 5.0)));
  if (CHARLIE8F) {   // r8f: no tee remnants below the collar line; the pixel-art jaw outline and the nostril dots -> skin (no dark dot at 3/4)
    const rgbOf = (m) => { const h = M.palette[m]; return h ? [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)) : [0, 0, 0]; };
    const skinM = Object.keys(M.palette).find((m) => m.startsWith(`g${CH.tag}_`) && (([r, g, b]) => r > 240 && r - b > 90 && g > 180)(rgbOf(m))) || 'skin';
    const f0 = GH.f, m0 = GH.mat;
    GH.f = (x, y, z) => { const v = f0(x, y, z); if (v > 0 || y >= 78.0) return v; const c = rgbOf(m0(x, y, z)), skin = c[0] > 150 && c[0] - c[2] > 40;
      if (!skin) return y >= 77.5 || 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2] < 42 ? v : 1;   /* tee remnants (grey) go, the hanging hair (near-black) stays */ return ((x - 0.6) / 4.6) ** 2 + (z / 4.4) ** 2 <= 1 ? v : 1; };   // below the jaw: skin only inside the neck column (no shoulder slab)
    GH.mat = (x, y, z) => { const m = m0(x, y, z), c = rgbOf(m), L = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2];
      if (L < 150 && c[0] - c[2] > 22 && ((y < 81.5 && !(y < 79.0 && x < -2.0)) || (Math.abs(z) < 1.8 && y > 83.0 && y < 87.0 && x > 5.0))) return skinM;   // brown jaw line / nostril
      return m; };
  }
  hadd(GH, GH.mat, 3);
  const HC = [-2.0, 88.0, 0];
  const napeY = (x, z) => 79.4 + 0.18 * Math.abs(z) + 2.4 * smooth(6.5, 9.5, Math.abs(z));     // the hair line at the back: low in the middle, up behind the ears
  const skullH = superEllipsoid([HC[0], 89.6, 0], [9.2, 10.0, 9.9], 2.3);
  hadd(clip(skullH, (x, y, z) => x < 0.6 && y > napeY(x, z) && (hat ? y < capYb(x) + 0.6 : true)), 'hair8', 2);
  // r8e (Jade's anime sheet): near-black, loose TOUSLED curls spilling from under the cap at the sides, back and forehead. Each
  // curl is a short hooked lock (a tapered tube that leaves the head, falls and flicks back), not a round bump.
  const curls = [];
  const hook = (p, out, down, side, len, r, seed) => { const a = 0.8 + 0.5 * hash(seed, 41), pts = [];
    for (let t = 0; t <= 4; t++) { const u = t / 4, ang = u * a * Math.PI;
      pts.push([p[0] + out[0] * len * 0.55 * Math.sin(ang) + side[0] * len * 0.25 * u, p[1] - down * len * (0.35 * u + 0.4 * (1 - Math.cos(ang))), p[2] + out[2] * len * 0.55 * Math.sin(ang) + side[2] * len * 0.25 * u, r * (1 - 0.55 * u)]); }
    curls.push(tube(pts)); };
  const N = CHARLIE8F ? (hat ? 0 : 120) : hat ? 190 : 260;   // r8f: the generated hair mass replaces the modelled locks (hatless keeps a crown of them)
  for (let q = 0; q < N; q++) { const u = hash(q, 3), v = hash(q, 7), w = hash(q, 17);
    const th = (0.22 + 1.56 * u) * Math.PI;                                                          // around the back half + sides (front = graft)
    const y = hat ? 80.2 + v * (capYb(-2) - 79.6) : 80.2 + v * 20.0;
    const ry = (y - 88.5) / 11.0, k = Math.sqrt(Math.max(0.05, 1 - ry * ry * (hat ? 0.6 : 0.9)));
    const x = HC[0] + 9.0 * k * Math.cos(th), z = 9.9 * k * Math.sin(th);
    if (y < napeY(x, z) + 0.6 || (x > 1.5 && y < 90.5) || (x > 3.5 && !hat && y < 95.5) || (x > -3.4 && x < 2.2 && y > 80.8 && y < 88.2 && Math.abs(z) > 6.6)) continue;   // the ear stays free
    const out = [Math.cos(th), 0, Math.sin(th)], side = [-Math.sin(th) * (w > 0.5 ? 1 : -1), 0, Math.cos(th) * (w > 0.5 ? 1 : -1)];
    hook([x, y, z], out, 1, side, 2.4 + 1.4 * w, 0.78 + 0.25 * hash(q, 19), q); }
  if (CHARLIE8F) for (let q = 0; q < 46; q++) {   // r8f: curls hanging from the hair's lower edge (back + sides): an irregular, curl-broken edge; the nape ones tuck in
    const th = (0.66 + 0.68 * hash(q, 51)) * Math.PI, x = -1.8 + 8.4 * Math.cos(th), z = 9.4 * Math.sin(th), y = 80.2 + 2.0 * hash(q, 53);
    const back = smooth(0.6, 1.0, Math.abs(Math.cos(th))) * (Math.cos(th) < 0 ? 1 : 0);
    const out = [Math.cos(th) * (1 - 1.6 * back), 0, Math.sin(th)];
    hook([x, y, z], out, 1, [-out[2], 0, out[0]], 1.4 + 1.4 * hash(q, 57), 0.65 + 0.15 * hash(q, 59), 400 + q); }
  if (CHARLIE8F) for (let q = 0; q < 10; q++) { const z = -2.6 + 5.2 * hash(q, 61), y = 80.6 + 3.6 * hash(q, 63), x = -9.0 - 0.6 * hash(q, 67) + 0.02 * z * z;   // r8f: the nape gap in the generated hair, closed with curls tucking toward the neck
    hook([x, y, z], [-0.4, 0, Math.sign(z) * 0.3 || 0.3], 1, [0, 0, 1], 1.6 + hash(q, 69), 0.8, 500 + q); }
  if (hat) {
    for (let q = 0; q < 34; q++) { const th = (0.06 + 1.88 * hash(q, 23)) * Math.PI, x = -2.2 + 10.4 * Math.cos(th), z = 10.9 * Math.sin(th);
      if (x > 5.0) continue; const out = [Math.cos(th), 0, Math.sin(th)];                          // locks spilling out under the band all round
      hook([x, capYb(x) - 0.3, z], out, 1, [-out[2], 0, out[0]], 2.8 + 1.6 * hash(q, 29), 0.85, 100 + q); }
    if (false) for (let q = 0; q < 9; q++) { const z = -5.6 + 11.2 * (q + 0.5 * hash(q, 43)) / 9, x = 7.0 - 0.045 * z * z;   // (off: the graft's own fringe covers the forehead; these hid the eyes)
      hook([x, capYb(x) - 0.2, z], [1, 0, 0.15 * Math.sign(z)], 1, [0, 0, Math.sign(z) || 1], 2.2 + 1.2 * hash(q, 47), 0.7, 200 + q); }
  } else for (let q = 0; q < 14; q++) { const z = -6 + 12 * hash(q, 31), x = 6.2 - 0.05 * z * z;
    hook([x, 95.2 + 1.2 * hash(q, 37), z], [1, 0, 0.1 * Math.sign(z)], 1, [0, 0, 1], 2.6 + hash(q, 39), 0.85, 300 + q); }   // hatless: fringe over the forehead
  for (const c of curls) hadd(clip(c, (x, y, z) => !hat || y < capYb(x) + 0.2), 'hair8', 4);
  if (hat) for (const p of flatCapR7()) Hh.prims.push(p);
  else hadd(clip(superEllipsoid([HC[0] + 0.4, 92.2, 0], [9.0, 8.2, 9.6], 2.2), (x, y) => y > 90.0 || x < 1.0), 'hair8', 2);
  for (const p of Hh.prims) M.prims.push(liftPrim(p, LIFT));
  for (const d of Hh.decals) M.decals.push(liftDecal(d, LIFT, RES));
  M.partLook = { head: { ...M.look, ao: 0.05, edge: 0.01, jitter: 0.008, edgeAttr: false } };   // GM recipe: smooth-shaded face, (almost) no AO / edge rings
  M.handC = [0.5, S.wrY - 3.6 - S.elY, 0];
  if (hat) { M.capItem8 = capItem8(); M.capTop8 = capTop() + LIFT - S.neck; }   // heroes.js: the hand-held / thrown cap prop = this cap; the crown top above the head pivot (scene riders)
  // the acoustic (heroes.js nativeModel): r7 body-space positions (design units of this model) and the guitar's own scale (1 / K7 =
  // the r6 guitar size in the world, which fits the r7 arm reach)
  M.acoustic8 = { k: 1 / K7, slung: [-7.6, 26.5, 0.7], base: [8.4, 18.0, 4.2], fret: [22, 0, 5.4], strum: [1.5, 0, 5.6] };

  // ---------------------------------------------------------------------------------------------- rig data (heroes.js buildRig)
  const chestMats = new Set(['tee', 'teeRib', 'strap', 'strapHi', 'buckle']);
  M.rig = { waist: 82.6, footMats: ['boot', 'bootD', 'bootSole', 'lace'], ankleTop: 9.6, ballX: 6.8, footX: [-5.6, 12.6],
    chest: (x, y, z, m) => chestMats.has(m) && y >= 80.0 || (m === 'skin' && y >= 82.6) };
  M.springs = () => {
    if (!hat) return [];
    const capM = (m) => m === 'cap8' || m === 'capTw8' || m === 'capSeam8' || m === 'capShade8' || m === 'capBtn8' || m === 'capBrim8';
    return [{ name: 'cap', part: 'head', parent: 'head', pivot: [8.2, capYb(8.2) + LIFT, 0], test: (x, y, z, m) => capM(m) && x <= 9.0 && y - LIFT > capYb(x) - 0.6 },
      { name: 'capBrim', part: 'head', parent: 'cap', pivot: [9.0, capYb(9.0) + LIFT, 0], test: (x, y, z, m) => capM(m) && x > 9.0 }];
  };
  M.handPoses = ['relax', 'grip', 'point', 'open'];
  M.handPose = (pose, S2, A) => hand7(pose, S2, A, 'hv');

  // ---------------------------------------------------------------------------------------------- tone pass
  const CFG = { ramp: RAMP, wy: WY, r1: 3, r2: 6, wc1: 2.0, wc2: 3.4, rs: 2, k: { skin: 0.85, tee: 0.55, strap: 0.8, cap8: 0.7, capTw8: 0.7, capSeam8: 0.7, capShade8: 0.6 },
    adjust: (s, x, y, z, mat, part, n) => {
      if (mat === 'skin' && part === 'head') return n[1] < -0.5 ? Math.min(s, -0.6) : 0;
      if (mat === 'teeRib' && y > 110) return s - ((Math.floor(y / 0.8) & 1) ? 0.5 : 0);
      if (mat.startsWith('cap')) { const yh = y - LIFT; return s - (n[1] < -0.3 ? 0.9 : 0) - 0.7 * smooth(capYb(x) + 1.2, capYb(x), yh) * (x < 8.6 ? 1 : 0); }   // the crown's rolled lower edge + the brim underside darker
      if (mat === 'hair8') return (s - WY * n[1]) * 0.7 + 0.8 * gauss(n[1] - 0.5, 0.2) - 0.2;
      return s; },
    paint: (s, x, y, z, mat, part) => {
      const f = FOLD[part];
      if (mat === 'skin' && (part.startsWith('larm') || part.startsWith('uarm'))) {   // r8e: painterly skin on the bare arms: warm lit front, a soft elbow crease, wrist shade
        const zc = part.endsWith('R') ? 11.8 : -11.8, fr = clamp((x - 0.3) / 2.6, -1, 1), sd = clamp((Math.abs(z) - 11.8) / 2.8, -1, 1);
        return s + 0.18 * fr + 0.1 * sd - 0.35 * gauss(y - 84.6, 1.1) * (x > -0.5 ? 1 : 0.3) - 0.15 * gauss(y - 63.6, 0.9); }
      if (f && (mat === 'jeans' || mat === 'tee')) { const g = f(x, y, z); if (g > 0.26) return s - 0.3 - 0.9 * g; if (f(x, y + 1.0, z) > 0.45) return s + 0.5; return s; }
      return s; } };
  M.post = (G, part) => tonePart(G, part, CFG);
  M.faceRig = (m, palette) => genFaceRig(m, palette, Math.round(LIFT * RES), ST, { hairSmooth: true, smooth8: { y0: 69.0, hairW: 0.75 } });   // smooth face + half-smoothed curls / cap (no terrace rings)
  return { M, S };
}

/**
 * the beige tweed FLAT CAP (newsboy), modelled in head space: a soft crown whose footprint is an ellipse a little bigger than the head,
 * domed highest behind the middle and sloping down to the front where it is pulled over the brim; eight panel seams from the button;
 * a herringbone-ish tweed fleck; the rolled lower edge darker; a short stiff brim. Materials cap8 / capTw8 / capSeam8 / capShade8 / capBtn8.
 */
function flatCapR7() {
  const [cx, cz] = CAPC, [rx, rz] = CAPR, out = [];
  const topY = capTopY;
  const crownF = (x, y, z) => { const r = Math.sqrt(((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2), yb = capYb(x);
    const dr = (r - 1) * Math.min(rx, rz), t = topY(x, z); return Math.max(dr, yb - y, r < 1 ? y - t : 1); };
  const seam = (x, z) => { const a = Math.atan2(z - cz, x - cx); return Math.abs(Math.sin(4 * a)) < 0.075; };
  const crownMat = (x, y, z) => { const yb = capYb(x);
    if (Math.hypot(x - (cx - 0.6), z - cz) < 1.0 && y > topY(x, z) - 0.9) return 'capBtn8';
    if (y < yb + 0.8) return 'capShade8';
    if (seam(x, z) && y > yb + 1.6) return 'capSeam8';
    const n = Math.sin(x * 0.55 + 1.3 * Math.sin(z * 0.4)) + Math.sin(z * 0.62 + y * 0.3 + 0.9 * Math.sin(x * 0.35)) + 0.6 * Math.sin((x + z) * 1.3 + y);   // r8e: soft worn watercolour mottle
    return n > 1.55 ? 'capTw8' : 'cap8'; };
  out.push(P(prim(crownF, [cx - rx - 0.5, capYb(cx - rx) - 0.5, cz - rz - 0.5, cx + rx + 0.5, capYb(cx) + 9.5, cz + rz + 0.5]), 'head', crownMat, { prio: 6 }));
  // button
  out.push(P(superEllipsoid([cx - 0.6, topY(cx - 0.6, 0) + 0.1, cz], [0.9, 0.5, 0.9], 2), 'head', 'capBtn8', { prio: 7 }));
  // brim: short, stiff, rounded front, angled a little down; it emerges from under the crown's front edge
  const bx0 = 7.0, bx1 = 11.9, bz = 7.6;
  const brimF = (x, y, z) => { const xr = (x - bx0) / (bx1 - bx0); if (xr < 0) return 1;
    const zr = Math.abs(z) / (bz * (1 - 0.55 * Math.pow(clamp(xr, 0, 1), 2.2))); const yt = capYb(bx0) + 0.5 - 0.36 * (x - bx0);
    return Math.max(xr - 1, zr - 1, y - yt, yt - 0.7 - y); };
  out.push(P(prim(brimF, [bx0, capYb(bx0) - 3, -bz - 0.2, bx1 + 0.2, capYb(bx0) + 1, bz + 0.2]), 'head', (x, y) => y < capYb(bx0) + 0.5 - 0.36 * (x - bx0) - 0.45 ? 'capShade8' : 'capBrim8', { prio: 6 }));
  return out;
}

/** the crown's highest point (head space) */
function capTop() { let t = -1e9; for (let x = -12; x <= 9; x += 0.25) t = Math.max(t, capTopY(x, 0)); return t; }
/** the same flat cap as an ITEM (the hat-in-hand / thrown / trampoline prop): band bottom at y = 0, crown centred, brim toward +x */
export function capItem8() {
  const dx = -CAPC[0] - 1.2, dy = -capYb(0);
  const sh = (p) => ({ ...p, part: 'item', f: (x, y, z) => p.f(x - dx, y - dy, z), bb: [p.bb[0] + dx, p.bb[1] + dy, p.bb[2], p.bb[3] + dx, p.bb[4] + dy, p.bb[5]],
    ...(typeof p.mat === 'function' ? { mat: (x, y, z) => p.mat(x - dx, y - dy, z) } : {}) });
  return { prims: flatCapR7().map(sh), palette: { ...PAL } };
}
/** r7 hands (copy of jade_r7.js hand7, which is not exported): 'fist' default, 'relax', 'open', 'point', 'grip' */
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
