// models_r7 (2026-11-23): JADE redesigned after the 256 px PixelLab sprite (assets/sprites/pixellab/jade_v3_hi: proportions,
// stance, silhouette, shading and fold language), made canon-correct (memory jade-character-rules: white band collar + snap tab,
// headphones around the neck, one orange band per sleeve + the chest band, NO stripe on the back but the big pale-blue dot + RARE
// EARTH, round b/w 1420 MHz patch on the LEFT sleeve band only, white ribbed hem / cuffs, crop top + bare midriff strip, baggy
// cargo pants with hanging orange straps, chunky white sneakers, pencils through the bun with both caps up).
// Only used with FIGDESIGN 'r7' at --figres 2.5 (heroes.js nativeModel); the r6 Jade is untouched.
//
// DESIGN SPACE: the figure is ~6.1 heads, so it is authored TALLER than r6 (crown 139.8 design units instead of 96.4) and built
// with a smaller model unit (unitScale K7 = 96.4 / 139.8), so her WORLD height is unchanged. The HEAD is authored in the r6
// "head space" (chin y 76.2, hairline 93.8, flat face plane x = 7.6, 14 units wide: the face mask / face rig contract) and
// lifted by LIFT = 40.8 units (51 base rows = 102 fine rows). Hip pivot 65.7 * K7 = 45.3 r6 units: clip root motion as r6.
import { ellipsoid, superEllipsoid, roundBox, cone, sprism, cylinder, ring, clip, P, textTest, FONT36 } from './sdf.js';
import { lathe, tube, ribbon, prim, liftPrim, liftDecal, tonePart, ramp, smooth, lerp, gauss, clamp } from './r7kit.js';
import { paintFace32, paintProfile32, facePalette, faceChin, faceRig32 } from './face32.js';
import { genData, genPalette, genHeadPrim, genFaceRig } from './facegen.js';

export const LIFT = 40.8, CROWN = 139.8, K7 = 96.4 / CROWN;

const PAL_ADD = { jacket: '#f2f1ee', jacketRib: '#d6d8de', zip: '#9aa0ad', jacketSeam: '#b3b9c9', pants: '#283260', hair: '#221b1f', top: '#1c1c22', soleD: '#8c919e', shoeG: '#c3c8d4', lace: '#d6dae3',
  hpMesh: '#4b4b55', hpCup: '#ee7a26', hpPlate: '#26262c', orange: '#f27a22', belt: '#17171b', skinShade: '#e4b596' };
const RAMP = {
  skin: ramp('#c98d74', '#e2ac8d', '#fbd9bd'), jacket: ramp('#a3b1cd', '#cbd4e4', '#ffffff'), jacketRib: ramp('#9aa5bd', '#bcc3d2', '#ecedee'),
  orange: ramp('#a8480e', '#d2600f', '#ff9a48', '#ffb46e'), top: ramp('#0d0d11', '#141419', '#30313c', '#454758'),
  pants: ramp('#151b3a', '#1d254c', '#35447c', '#485999'), belt: ramp('#0b0b0e', '#101014', '#2f2f37'),
  hair: ramp('#0b090a', '#141011', '#352c2f', '#4d4347'), shoe: ramp('#b2b9c9', '#d3d8e2', '#ffffff'), shoeG: ramp('#8b93a6', '#a7aebe', '#dde1e9'),
  sole: ramp('#b4b9c5', '#cdd1d9', '#f7f7f7'), snap: ramp('#6c717d', '#888d98', '#dadee5'), hpCup: ramp('#a8480e', '#cc5e14', '#ff9c4c'),
  hpPlate: ramp('#131316', '#1b1b20', '#40404a'), hpBand: ramp('#0b0b0e', '#111115', '#2f2f37'), hpBand8: ramp('#0f0f13', '#18181d', '#3c3c46', '#4c4c58'), hpMesh: ramp('#2c2c33', '#3a3a43', '#62626e'),
};
const WY = 0.75;   // top-light weight of the tone pass

/** a crease on a limb: th = angle around the limb axis, valley through (th0, y0) running slope * arc along th; returns carve depth */
const crease = (th, y, th0, y0, halfLen, slope, depth, w, R = 8) => { let d = th - th0; if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI;
  const win = smooth(halfLen, halfLen * 0.45, Math.abs(d)); return win <= 0 ? 0 : depth * win * gauss(y - y0 - slope * d * R, w); };
/** displaced primitive: f + g (g > 0 carves, g < 0 bulges), bb grown */
const dsp = (Pr, g, grow = 1.6) => ({ f: (x, y, z) => Pr.f(x, y, z) + g(x, y, z), bb: Pr.bb.map((v, i) => v + (i < 3 ? -grow : grow)) });

export function jadeR7(down, H) {
  const { skeleton, faceShape, jadeFace, JADE_PAL, RES, bi, LOOK } = H;
  const S = skeleton({ neck: 76 + LIFT, hip: 65.7, knee: 34.6, ankle: 6, shY: 106.4, shZ: 12.0, elY: 83.6, wrY: 62.2, legZ: 8.0 });
  const M = { prims: [], cuts: [], decals: [], palette: { ...JADE_PAL, ...PAL_ADD, ...facePalette() }, unitScale: K7, look: { ...LOOK, ao: 0.2 } };   // lighter baked AO: the tone pass does the form shading
  const FOLD = {};   // part -> fold field (carve depth), shared by the geometry and the tone paint
  const add = (shape, part, mat, prio = 1) => M.prims.push(P(shape, part, mat, { prio }));
  const vol = (parts, mats, fn) => M.decals.push({ kind: 'vol', parts, mats, fn });

  // ---------------------------------------------------------------------------------------------- torso
  // pants seat: high waist cinched by the belt, wide hips, a low (baggy) crotch gusset between the legs
  add(lathe([[57.0, 0.2, 0, 8.1, 14.2], [62, 0.2, 0, 8.3, 15.4], [67.5, 0.2, 0, 8.4, 15.6], [75.5, 0.2, 0, 7.2, 12.9], [80.8, 0.2, 0, 6.0, 10.9], [84.4, 0.2, 0, 5.9, 10.7]], 2.8, 1.2), 'torso', 'pants', 2);
  add(lathe([[80.8, 0.2, 0, 6.35, 11.25], [84.4, 0.2, 0, 6.25, 11.05]], 2.8, 0.5), 'torso', 'belt', 3);
  add(roundBox([6.55, 82.6, 0], [0.5, 1.6, 2.0], 0.3), 'torso', (x, y, z) => Math.abs(z) < 1.1 && Math.abs(y - 82.6) < 0.75 ? 'belt' : 'snap', 5);   // square buckle
  for (const [x, z] of [[5.95, 7.4], [5.95, -7.4], [-5.5, 6.6], [-5.5, -6.6], [-6.0, 0]]) add(roundBox([x, 82.6, z], [0.45, 2.15, 0.7], 0.2), 'torso', 'pants', 4);   // belt loops
  for (const sg of [1, -1]) add(roundBox([-7.6, 68.6, sg * 6.6], [0.9, 3.6, 4.0], 0.5), 'torso', 'pants', 2);   // back patch pockets
  // waist (bare midriff strip above the belt), black high-neck crop top
  add(lathe([[79, 0.2, 0, 5.4, 9.9], [85, 0.2, 0, 5.3, 9.7], [90, 0.3, 0, 5.6, 10.0], [94, 0.3, 0, 5.8, 10.2]], 2.4, 1.0), 'torso', 'skin', 1);
  add(lathe([[88.9, 0.3, 0, 5.8, 10.25], [96, 0.4, 0, 6.2, 10.7], [104, 0.3, 0, 6.0, 10.7], [110.5, 0.2, 0, 5.0, 9.4]], 2.4, 1.4), 'torso', 'top', 2);
  for (const sg of [1, -1]) add(ellipsoid([3.3, 99.0, sg * 4.3], [3.7, 3.7, 4.5]), 'torso', 'top', 2);
  add(cone([0.4, 108.5, 0], [0.4, 115.2, 0], 4.4, 3.65), 'torso', 'top', 2);                                           // high neck
  M.decals.push({ kind: 'proj', axis: '+x', parts: ['torso'], mats: ['skin'], fn: (y, z) => y >= 86.0 && y < 86.8 && Math.abs(z) < 0.4 ? 'skinShade' : null });   // navel
  // the open cropped racer jacket: puffy blouson body gathered into a ribbed hem, sloped shoulders, wide open front
  const roofY = (x, z) => 112.7 - 0.2 * Math.max(0, Math.abs(z) - 3) - 0.1 * Math.abs(x);
  const gap = (y) => 5.5 + 0.012 * (100 - y) - 1.7 * smooth(104, 111, y);   // half width of the open front
  const JK = [[80.4, 0.2, 0, 7.5, 12.8], [83.8, 0.2, 0, 7.8, 13.1], [88.5, 0.2, 0, 8.3, 13.7], [98, 0.2, 0, 8.3, 13.5], [106, 0.1, 0, 7.7, 12.8], [114, 0, 0, 6.8, 12.0]];
  const JBf = lathe(JK, 3.2, 2.0), JBb = lathe(JK, 3.8, 2.0);   // the back half is squarer: a flat back for the dot + lettering
  const JB = { f: (x, y, z) => x >= 0.2 ? JBf.f(x, y, z) : Math.max(JBb.f(x, y, z), -7.85 - x), bb: JBf.bb };
  const jfold = (x, y, z) => { const ph = Math.atan2(z, x); let g = 0;
    g += 0.5 * smooth(91.5, 86, y) * smooth(83.4, 84.6, y) * Math.pow(Math.max(0, Math.sin(ph * 19 + 0.4)), 3);              // gathers above the ribbed hem
    const az = Math.abs(z);
    if (x > 0) { g += 0.55 * gauss((az - 7.2) - (106 - y) * 0.16, 0.55) * smooth(108, 104, y) * smooth(88, 93, y);           // drape from the shoulder across each front panel
      g += 0.45 * gauss((az - 11.6) + (100 - y) * 0.1, 0.5) * smooth(104, 100, y) * smooth(86, 90, y); }
    else { g += 0.5 * gauss((az - 9.4) - (104 - y) * 0.12, 0.6) * smooth(108, 104, y) * smooth(90, 95, y); }                 // back: a soft fold from each shoulder blade
    return g; };
  FOLD.torso = jfold;
  add({ f: (x, y, z) => (x > 0.6 && Math.abs(z) < gap(y)) ? 1 : Math.max(JB.f(x, y, z), (y - roofY(x, z)) * 0.9) + jfold(x, y, z), bb: [JB.bb[0] - 0.5, 80.4, JB.bb[2] - 0.5, JB.bb[3] + 0.5, 113.2, JB.bb[5] + 0.5] }, 'torso', 'jacket', 3);
  // band collar, popped and open, with the snap throat-tab hanging on her right end
  add(prim((x, y, z) => { const r = Math.hypot(x - 0.2, z), ro = 5.0 + 0.16 * (y - 111.2), ri = ro - 1.0;
    if (x > 2.0 && Math.abs(z) < 2.3 + 0.3 * (y - 111)) return 1;
    return Math.max(ri - r, r - ro, 110.6 - y, y - (115.0 - 1.0 * smooth(0.5, 4.8, x))); }, [-6.2, 110.6, -6.2, 6.2, 115.2, 6.2]), 'torso', 'jacket', 4);
  add(roundBox([5.0, 112.5, 2.0], [0.45, 0.9, 1.5], 0.3), 'torso', (x, y, z) => Math.abs(z - 1.4) < 0.45 && Math.abs(y - 112.5) < 0.45 ? 'snap' : 'jacket', 5);
  // snap epaulets on the shoulder slope
  for (const sg of [1, -1]) add(prim((x, y, z) => Math.max(Math.abs(x - 0.2) - 1.5, 5.2 - sg * z, sg * z - 10.4, Math.abs(y - (roofY(0.2, z) + 0.1)) - 0.55), [-1.4, 109.8, sg > 0 ? 5.2 : -10.4, 1.8, 113, sg > 0 ? 10.4 : -5.2]),
    'torso', (x, y, z) => Math.abs(z) > 9.2 && Math.abs(z) < 10.0 && Math.abs(x - 0.2) < 0.45 ? 'snap' : 'jacket', 5);
  vol(['torso'], ['jacket'], (x, y) => y >= 96.0 && y < 99.2 && x > -2.5 ? 'orange' : null);                               // chest band (front + sides only: NO stripe across the back)
  vol(['torso'], ['jacket'], (x, y, z) => x > 2 && Math.abs(z) - gap(y) < 0.42 ? 'zip' : null);                               // zip along both front edges
  vol(['torso'], ['jacket'], (x, y, z) => y < 83.8 && ((bi(x) + bi(z)) & 1) ? 'jacketRib' : null);                            // ribbed hem
  vol(['torso'], ['jacket'], (x, y, z) => { if (x < 3) return null; const az = Math.abs(z), t = clamp(((az - 7.8) * 2.6 + (y - 86.2) * 4.4) / (2.6 * 2.6 + 4.4 * 4.4), 0, 1);
    return Math.hypot(az - 7.8 - 2.6 * t, y - 86.2 - 4.4 * t) < 0.42 ? 'jacketSeam' : null; });                              // slanted welt pockets
  M.decals.push({ kind: 'proj', axis: '+x', parts: ['torso'], mats: ['jacket'], fn: (y, z) => (y - 101.9) ** 2 + (z + 9.3) ** 2 <= 1.55 * 1.55 ? 'dotArt' : null });   // small pale-blue chest dot (her left)
  { const TXT = textTest('RARE EARTH', 1, FONT36), j0 = Math.ceil(85.6 * RES), half = TXT.W >> 1, r = 6.0, yc = 97.6;   // back: big pale-blue dot over RARE EARTH on one line
    M.decals.push({ kind: 'proj', axis: '-x', parts: ['torso'], mats: ['jacket'], fn: (y, z, iy, iz) => (y - yc) ** 2 + z * z <= r * r ? 'dotArt' : TXT.at(iz + half, iy - j0) ? 'letter' : null }); }
  // headphones AROUND THE NECK: black band behind the collar, yokes over the shoulders, dark cups with orange rims on the collarbones
  const R8E_TOP = 1.0, R8E_DOME = 1.0, R8E_W = 0.9, R8E_Y = 0.3;   // r8e: hair-down crown step tops darkened (facegen.js smoothFaceNormals topDark)
  const HP8 = !!genData(false)?.smooth;   // r8d: the GM-family faces (FACEDESIGN GM / GM2 / GMd1 / GMd2) get the visible band; r6 / r7 / G* unchanged
  { const C = { x: 8.4, y: 108.8, z: 5.7, r: 3.5, h: 1.25, yaw: 0.42, el: 0.28 };
    for (const sg of [1, -1]) {
      const c = [C.x, C.y, sg * C.z], ax = [Math.cos(C.yaw) * Math.cos(C.el), Math.sin(C.el), sg * Math.sin(C.yaw) * Math.cos(C.el)];
      const mat = (x, y, z) => { const px = x - c[0], py = y - c[1], pz = z - c[2]; const t = px * ax[0] + py * ax[1] + pz * ax[2]; const rr = Math.sqrt(Math.max(0, px * px + py * py + pz * pz - t * t));
        return t > 0.15 ? (rr < 1.0 ? 'hpMesh' : rr < 2.05 ? 'hpPlate' : rr < 3.0 ? 'hpCup' : 'hpPlate') : (t > -0.5 ? 'hpPlate' : 'hpBand'); };
      add(cylinder(c, ax, C.r, C.h, 0.7), 'torso', mat, 6);
      if (!HP8) add(tube([[1.6, 113.3, sg * 6.0, 0.8], [5.2, 112.4, sg * 5.9, 0.8], [7.6, 110.6, sg * 5.5, 0.75]]), 'torso', 'hpBand', 6);
      else {   // r8d (GM family, Jade: "the headphones appear to not be attached to anything"): a silver yoke from each cup's top rim, then
        // the black band rises OUTSIDE the band collar beside the neck and arcs round the back of the neck (under the hair-down hair)
        M.palette.hpBand8 = '#232329';   // charcoal, not pure black: it has to separate from the black hair and the black high neck
        add(tube([[8.0, 111.4, sg * 6.5, 0.5], [7.0, 113.4, sg * 7.0, 0.5], [5.4, 114.7, sg * 7.2, 0.45]]), 'torso', 'snap', 7);   // silver slider arm
        add(tube([[5.4, 114.7, sg * 7.2, 0.75], [3.4, 115.3, sg * 7.2, 0.8], [0.6, 115.4, sg * 7.0, 0.8], [-2.6, 114.9, sg * 6.4, 0.8], [-5.0, 114.2, sg * 4.6, 0.8], [-6.1, 113.9, sg * 2.2, 0.8], [-6.3, 113.8, 0, 0.8]]), 'torso', 'hpBand8', 6);
      }
    }
    if (!HP8) add(clip(ring(0.2, 0, 112.5, 114.0, 5.6, 6.6), (x) => x < 2.4), 'torso', 'hpBand', 6); }

  // ---------------------------------------------------------------------------------------------- arms
  const armFold = (sg, zc) => (x, y, z) => { const th = Math.atan2(sg * (z - zc), x); let g = 0;   // th: 0 front, +pi/2 outer
    g += crease(th, y, -0.5, 86.6, 1.3, -0.12, 0.75, 0.7, 4.6) + crease(th, y, 0.1, 81.4, 1.2, 0.14, 0.7, 0.7, 4.6);          // elbow break (inner front)
    g += crease(th, y, 0.6, 92.4, 1.0, 0.3, 0.45, 0.7, 4.8) + crease(th, y, -0.2, 102.6, 1.1, -0.3, 0.5, 0.8, 4.8);         // upper sleeve drapes
    g += crease(th, y, 0.3, 76.6, 1.5, -0.2, 0.55, 0.7, 5.4) + crease(th, y, Math.PI * 0.75, 78.4, 1.3, 0.2, 0.5, 0.7, 5.4);   // forearm
    g -= 0.5 * gauss(y - 70.6 - 0.5 * Math.sin(2 * th + 1), 1.4);                                                          // the sleeve pools over the cuff
    return g; };
  for (const A of [S.R, S.L]) {
    const sg = A.sg, U = sg > 0 ? 'uarmR' : 'uarmL', L = sg > 0 ? 'larmR' : 'larmL', zc = sg * 12.0, fold = armFold(sg, zc); FOLD[U] = FOLD[L] = fold;
    add(dsp(lathe([[83.0, 0, zc, 4.3, 4.3], [90, 0, zc, 4.75, 4.75], [100, 0.1, zc + sg * 0.3, 5.0, 4.9], [106.5, 0, zc + sg * 0.2, 4.8, 4.6], [110.9, 0, zc - sg * 0.4, 3.4, 3.3]], 2.6, 2.6), fold), U, 'jacket', 2);
    add(sprism(0.05, zc + sg * 0.25, 96.0, 99.2, 5.3, 5.2, 5.3, 5.2, 2.2, 0.3), U, 'orange', 5);                           // ONE orange band per upper arm, level with the chest band
    add(ellipsoid([0, 83.6, zc], [4.45, 4.3, 4.45]), L, 'jacket', 2);
    add(dsp(lathe([[66.4, 0.2, zc, 4.4, 4.4], [69.6, 0.3, zc, 5.6, 5.5], [74.5, 0.2, zc, 5.6, 5.5], [80.5, 0, zc, 4.9, 4.9], [84.2, 0, zc, 4.3, 4.3]], 2.6, 2.2), fold), L, 'jacket', 2);
    add(sprism(0.2, zc, 63.2, 67.4, 3.3, 3.2, 3.5, 3.4, 2.2, 0.7), L, 'jacket', 3);                                        // ribbed cuff
    add(cone([0.2, 64.5, zc], [0.3, 61.0, zc], 2.25, 2.0), L, 'skin', 1);                                                  // wrist
    for (const p of hand7('fist', S, A, L)) M.prims.push(p);
    vol([L], ['jacket'], (x, y, z) => y < 67.3 && Math.hypot(x - 0.2, z - zc) < 3.85 && ((bi(x) + bi(z)) & 1) ? 'jacketRib' : null);
  }
  { // 1420 MHz patch: a round black-and-white badge centred ON the orange band of her LEFT sleeve, facing out and a little forward
    const ph = 35 * Math.PI / 180, d = [Math.sin(ph), 0, -Math.cos(ph)], eu = [Math.cos(ph), 0, Math.sin(ph)], c = [0.05 + d[0] * 4.75, 97.6, -12.25 + d[2] * 4.75], R = 3.5;
    const mat = (x, y, z) => { const px = x - c[0], pz = z - c[2]; const t = px * d[0] + pz * d[2], u = px * eu[0] + pz * eu[2], v = y - c[1], rr = Math.hypot(u, v);
      if (t < 0.3) return 'patchW'; if (rr > 3.1) return 'patchK'; if (rr > 2.7) return 'patchW'; if (rr > 2.0) return 'patchK';
      const col = Math.floor((1.8 - u) / 0.4);   // seen from her left side, reading direction = toward her back (-u)
      if (v >= 0.2 && v < 1.0) return [0, 2, 3, 5, 6, 8].includes(col) ? 'patchK' : 'patchW';                               // "1420"
      if (v >= -1.0 && v < -0.2) return [1, 2, 3, 5, 7].includes(col) ? 'patchK' : 'patchW';                              // "MHz"
      return 'patchW'; };
    add(cylinder(c, d, R, 0.95, 0.3), 'uarmL', mat, 6); }

  // ---------------------------------------------------------------------------------------------- legs: very baggy wide-leg cargo pants
  const TH = (sg) => lathe([[34.0, 0.3, sg * 8.9, 8.3, 8.2], [45, 0.3, sg * 8.7, 8.2, 8.0], [58, 0.2, sg * 8.3, 8.0, 7.8], [66.5, 0.2, sg * 8.0, 7.6, 7.6]], 3.0, 2.4);
  const SH = (sg) => lathe([[2.0, -1.3, sg * 9.6, 8.9, 9.0], [8.0, -1.0, sg * 9.6, 9.2, 9.2], [14, -0.5, sg * 9.4, 8.8, 8.9], [24, 0.0, sg * 9.1, 8.5, 8.5], [35.0, 0.3, sg * 8.9, 8.3, 8.2]], 3.0, 1.2);
  const legFold = (sg, th3, sh3) => (x, y, z) => { const c = y > 34.6 ? th3.sec(y) : sh3.sec(y); const th = Math.atan2(sg * (z - c[1]), x - c[0]); let g = 0;   // th: 0 front, +pi/2 outer, -pi/2 inner
    const ad = (t0) => { let d = th - t0; if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; return d; };
    const pl = 0.75 * smooth(33, 23, y) * smooth(5, 9, y);                                                                 // long vertical pleats below the knee
    if (pl > 0) g += pl * (gauss(ad(-1.9 - 0.012 * (y - 20)), 0.13) + gauss(ad(0.3 + 0.014 * (y - 20)), 0.13) + gauss(ad(2.25 - 0.01 * (y - 20)), 0.13));
    g += crease(th, y, 0.15, 38.2, 1.0, 0.16, 0.9, 0.75) + crease(th, y, -0.25, 32.8, 1.1, -0.2, 0.8, 0.7) + crease(th, y, Math.PI, 35.4, 1.0, 0.1, 0.85, 0.8);   // knee break + back of the knee
    g += crease(th, y, -0.55, 53.0, 1.0, -0.5, 0.75, 0.75) + crease(th, y, 0.5, 47.0, 0.8, 0.45, 0.6, 0.75) + crease(th, y, Math.PI - 0.3, 52.0, 0.9, 0.3, 0.7, 0.8);   // thigh drapes from the crotch / under the seat
    g -= 0.7 * gauss(y - 5.6 - 0.8 * Math.sin(2 * th + 0.3), 1.7);                                                         // the hem pools in a roll over the shoe...
    g += crease(th, y, 0.5, 9.6, 1.5, 0.22, 0.9, 0.7) + crease(th, y, -0.7, 13.4, 1.4, -0.24, 0.85, 0.7) + crease(th, y, 0.7, 17.4, 1.2, 0.2, 0.7, 0.7) + crease(th, y, Math.PI, 11.0, 1.4, 0.15, 0.85, 0.75) + crease(th, y, 2.6, 15.6, 1.0, -0.2, 0.65, 0.75);   // ...under zig-zag crumples
    return g; };
  const hemY = (x) => 2.2 + 5.2 * smooth(-3.0, 6.0, x);
  for (const A of [S.R, S.L]) {
    const sg = A.sg, T = sg > 0 ? 'thighR' : 'thighL', Sh = sg > 0 ? 'shinR' : 'shinL', th3 = TH(sg), sh3 = SH(sg), fold = legFold(sg, th3, sh3);
    FOLD[T] = FOLD[Sh] = fold; add(dsp(th3, fold), T, 'pants', 2);
    add(dsp(ellipsoid([0.3, 34.6, sg * 8.9], [8.3, 6.6, 8.2]), fold), Sh, 'pants', 2);
    add(clip(dsp(sh3, fold), (x, y) => y > hemY(x)), Sh, 'pants', 2);
    // cargo pocket on the outer thigh: bellows body, flap with a snap, an orange strap hanging from the flap past the knee
    add(roundBox([0.3, 44.2, sg * 15.6], [6.0, 6.8, 2.4], 0.6), T, 'pants', 2);
    add(roundBox([0.3, 53.0, sg * 15.9], [6.4, 2.3, 2.6], 0.5), T, 'pants', 3);
    add(roundBox([-3.4, 52.4, sg * 18.55], [0.6, 0.6, 0.3], 0.2), T, 'snap', 5);
    add(roundBox([3.6, 51.4, sg * 18.6], [0.95, 1.5, 0.45], 0), T, 'orange', 4);                                           // strap tab on the flap...
    add(roundBox([3.6, 50.0, sg * 18.95], [1.3, 0.95, 0.4], 0), T, (x, y) => Math.abs(x - 3.6) < 0.7 && Math.abs(y - 50.0) < 0.4 ? 'orange' : 'snap', 5);   // ...D-ring...
    add(roundBox([3.6, 40.4, sg * 18.95], [0.9, 9.6, 0.4], 0), T, 'orange', 4);                                            // ...strap hanging free to below the knee
    M.cuts.push({ ...roundBox([0.3, 43.4, sg * 18.0], [0.22, 5.4, 0.45], 0), parts: [T], mats: ['pants'] });               // bellows pleat
    // chunky sneaker: thick two-tone sole, toe cap, heel counter, side panel, laces
    const zc = sg * 9.3;
    const shoeMat = (x, y, z) => { const dz = Math.abs(z - zc); if (y < 0.95) return 'soleD'; if (y < 3.2) return 'sole';
      if (x > 13.0 && y < 5.4) return 'shoeG'; if (x < -4.6) return 'shoeG';
      if (dz < 1.7 && x > 1.4 && x < 9.6 && y > 5.2) return (Math.floor(x / 0.8) & 1) ? 'lace' : 'shoe';
      if (dz > 3.0 && x > -3.4 && x < 10.4 && Math.abs((y - 4.2) - 0.22 * (x - 2.0)) < 0.75) return 'shoeG';
      return 'shoe'; };
    add(clip(roundBox([4.2, 1.6, zc], [11.4, 1.6, 5.4], 1.3), (x, y) => y > (x - 13.0) * 0.5 && y > (-4.8 - x) * 0.55), Sh, shoeMat, 1);
    add(superEllipsoid([-0.4, 5.6, zc], [6.6, 3.8, 4.8], 2.8), Sh, shoeMat, 1);
    add(ellipsoid([9.6, 4.5, zc], [5.8, 3.3, 4.9]), Sh, shoeMat, 1);
    add(roundBox([4.8, 5.3, zc], [5.0, 2.9, 4.5], 1.7), Sh, shoeMat, 1);
  }
  // belt strap on her LEFT front (sprite / anime): fixed on the pelvis down to the hip, then hanging free to the knee, D-ring end
  add(roundBox([8.75, 73.0, -6.8], [0.4, 10.2, 0.95], 0), 'torso', 'orange', 4);
  add(roundBox([8.95, 79.6, -6.8], [0.45, 0.8, 1.3], 0), 'torso', 'snap', 5);
  add(roundBox([9.0, 52.4, -6.8], [0.4, 10.6, 0.95], 0), 'thighL', 'orange', 4);
  add(roundBox([9.05, 43.0, -6.8], [0.45, 1.5, 1.45], 0), 'thighL', (x, y, z) => Math.abs(z + 6.8) < 0.75 && Math.abs(y - 43.0) < 0.8 ? 'orange' : 'snap', 5);

  // ---------------------------------------------------------------------------------------------- head (r6 head space, lifted)
  const Hh = { prims: [], cuts: [], decals: [], palette: M.palette };
  const hadd = (shape, mat, prio = 1) => Hh.prims.push(P(shape, 'head', mat, { prio }));
  const skull = roundBox([0.4, 87.4, 0], [7.2, 8.0, 7.0], 3.4);
  hadd(cone([0.4, 70.0, 0], [0.4, 79.0, 0], 3.0, 3.0), 'skin');                                                         // neck: round, inside the high collar of the top
  hadd(clip(skull, (x, y) => y > 79.4 + 2.0 * smooth(0, -5, x)), 'skin');                                                   // the occiput rises toward the nape
  const jawY = (x) => 76.2 + 5.6 * smooth(5.2, -1.6, x);   // jaw line: from the chin up to the jaw angle under the ear (behind it: neck). The front plane (x > 5.2) is the r6 face
  hadd(clip(faceShape({ front: 7.6, back: -5.5, yChin: 76.2, yCheek: 83.4, yTop: 88.5, wCheek: 7.0, r: 3.0, chin: faceChin({ w: 3.2, h: 2.0, k: 0.68, rk: 0.5 }) }), (x, y) => y > jawY(x)), 'skin');   // the r6 face volume; only the 'keel' under the jaw line is cut away
  Hh.decals.push({ kind: 'add', axis: '+x', parts: ['head'], n: 1, at: [[80.6, 81.8, -0.8, 0.8, 'skin']] });               // a small nose tip (1 fine voxel proud) under the mask's nose shade
  paintFace32(Hh);   // Unit F: the 32x44 face grid (faces/jade32.js, emote 'neutral'; face32.js) instead of the r6 16-wide mask (jadeFace)
  const hairline = (z) => 93.8 - 0.2 * z * z;   // high, centre-parted (as r6)
  const window = (x, y, z) => x > 0.8 && y < hairline(z);
  // hair cap = the skull grown by a thickness that swells away from the hairline (no helmet lip) and gives the crown volume
  const thick = (x, y) => 0.7 + 1.1 * smooth(7.4, 3.0, x) + 0.6 * smooth(-2, -6, x) + 1.9 * smooth(7.6, 1.0, x) * smooth(88, 95, y);
  const bunC = [-5.6, 99.4, 0];
  const bax = [-0.466, 0.885], be2 = [0.885, 0.466];   // axis head centre -> bun (x, y), and the front-up perpendicular
  const strandUp = (x, y, z) => { const qx = x - 0.4, qy = y - 88; const ps = Math.atan2(z, qx * be2[0] + qy * be2[1]); return Math.sin(26 * ps + 1.3 * Math.sin(7 * ps)); };   // strands swept up and back, converging on the bun
  const strandDown = (x, y, z) => { if (x < -6.4 && y < 87) return Math.sin(z * 3.3 + 0.8 * Math.sin(y * 0.23) + 1.2 * Math.sin(z * 0.7)); const ps = Math.atan2(z, x + 1); return Math.sin(24 * ps + 1.3 * Math.sin(7 * ps)); };   // strands falling
  const HC = down ? genData(true)?.hair : null;   // r8c: strands from the centre part (sides) / falling straight (back)
  const strandC = (x, y, z) => x < -6.5 ? Math.sin(z * 3.3 + 0.8 * Math.sin(y * 0.23) + 1.2 * Math.sin(z * 0.7)) : Math.sin(x * 3.1 + 0.7 * Math.sin(y * 0.4) + 1.1 * Math.sin(x * 0.8));
  const strand = HC ? strandC : down ? strandDown : strandUp;
  const clump = HC ? (x, y, z) => (x < -6.5 ? Math.sin(z * 1.25 + 0.5 * Math.sin(y * 0.2)) : Math.sin(x * 1.2 + 0.5 * Math.sin(y * 0.3))) : down ? (x, y, z) => (x < -6.4 && y < 87 ? Math.sin(z * 1.25 + 0.5 * Math.sin(y * 0.2)) : Math.sin(9 * Math.atan2(z, x + 1) + 0.6)) : (x, y, z) => { const ps = Math.atan2(z, (x - 0.4) * be2[0] + (y - 88) * be2[1]); return Math.sin(9 * ps + 1.1 * Math.sin(4 * ps)); };   // wider locks (tone)
  const groove = (x, y, z) => strand(x, y, z) > 0.8 ? 0.42 : 0;
  const yLowUp = (x) => x > -2.2 ? 86.4 : lerp(86.4, 80.4, smooth(-2.2, -5.6, x));
  const capF = (x, y, z) => skull.f(x, y, z) - thick(x, y) + groove(x, y, z) + (Math.abs(z) < 0.4 && x > 0.5 ? 0.42 * smooth(89, 93, y) : 0);   // + the centre part
  const shell = clip(prim(capF, [-11, 76, -11, 11, 101, 11]), (x, y, z) => !window(x, y, z) && (down ? y > 78.4 : y > yLowUp(x)));
  hadd(shell, 'hair', 3);
  Hh.decals.push({ kind: 'vol', parts: ['head'], mats: ['skin'], fn: (x, y, z) => !window(x, y, z) && y > (down ? 79.6 : yLowUp(x) + 0.6) && x < 7.0 ? 'hair' : null });   // scalp under the hair = hair colour
  let bunPrim = null; const wisps = {};
  if (!down) {
    // swept up into a top-back bun that shows over the crown from the front; ears free; two wings framing the forehead; loose
    // face-framing strands down to the jaw; nape wisps
    const spiral = (x, y, z) => { const f = Math.atan2(y - bunC[1], z) / Math.PI * 3 + (x - bunC[0]) * 0.28; return (f - Math.floor(f)) < 0.17 ? 0.42 : 0; };
    bunPrim = dsp(superEllipsoid(bunC, [4.4, 4.3, 4.7], 2.3), spiral, 1); hadd(bunPrim, 'hair', 3);
    hadd(tube([[-8.4, 101.6, 1.4, 0.55], [-9.9, 103.2, 2.3, 0.3]]), 'hair', 3); hadd(tube([[-7.6, 102.6, -2.0, 0.55], [-8.4, 104.6, -3.0, 0.3]]), 'hair', 3);   // messy-bun flyaways
    hadd(tube([[-9.0, 98.0, -0.6, 0.5], [-10.8, 97.4, -1.4, 0.3]]), 'hair', 3);
    for (const sg of [1, -1]) {
      hadd(roundBox([-0.6, 84.3, sg * 7.25], [1.5, 2.3, 0.75], 0.6), 'skin', 4);                                           // ear
      hadd(ribbon([[7.3, 94.4, sg * 1.0, 1.4, 0.55], [7.75, 91.6, sg * 4.7, 1.9, 0.6], [6.8, 87.7, sg * 7.7, 1.4, 0.6], [4.6, 84.6, sg * 8.3, 1.1, 0.55], [2.3, 83.0, sg * 8.6, 0.6, 0.45]], [0.75, 0.25, 0.6 * sg]), 'hair', 3);   // wing
      wisps[sg] = tube([[4.4, 84.6, sg * 8.4, 0.6], [5.6, 80.6, sg * 8.0, 0.52], [5.9, 77.6, sg * 7.6, 0.45], [5.6, 75.0, sg * 7.3, 0.36]]); hadd(wisps[sg], 'hair', 3);   // loose face-framing strand
      hadd(tube([[-7.4, 81.4, sg * 2.6, 0.5], [-8.1, 78.6, sg * 3.1, 0.32]]), 'hair', 3);                                 // nape wisps
    }
    Hh.decals.push({ kind: 'vol', parts: ['head'], mats: ['skin'], fn: (x, y, z) => Math.abs(Math.abs(z) - 7.7) < 0.4 && Math.abs(x + 0.6) < 0.7 && Math.abs(y - 84.4) < 1.3 ? 'skinShade' : null });   // inner ear
  } else {
    // long and loose: face-framing front locks to the collarbone, side masses over the ears onto the shoulders, and the back as
    // ONE layered mass with tapered lock ends (ends above the RARE EARTH line)
    const endY = (z) => 56.6 + 0.03 * z * z + 2.2 * Math.abs(Math.sin(1.15 * z + 0.4));
    const end2 = (z) => 66.5 + 0.02 * z * z + 1.9 * Math.abs(Math.sin(1.0 * z + 1.9));
    const end3 = (z) => 76.5 + 1.6 * Math.abs(Math.sin(0.9 * z + 0.7));
    const backF = (x, y, z) => { const az = Math.abs(z);
      const hw = y > 70 ? lerp(9.5, 8.7, smooth(72, 86, y)) : lerp(8.2, 9.5, smooth(57, 70, y));                          // widest over the shoulders
      const xo = -8.2 - 2.9 * smooth(92, 80, y) * (0.55 + 0.45 * smooth(56, 64, y)) - (y > end2(z) ? 0.8 : 0) - (y > end3(z) ? 0.6 : 0);   // outer (back) surface: layers step out
      const xi = y > 80 ? -6.0 : -8.3;                                                                                     // inner surface: against the head, then clear of the jacket back
      const dx = Math.max(xo - x, x - xi) + 0.7, dz = az - hw + 0.7;
      const d = Math.hypot(Math.max(dx, 0), Math.max(dz, 0)) + Math.min(Math.max(dx, dz), 0) - 0.7;
      return Math.max(d, (endY(z) - y) * 0.8, y - 91) + groove(x, y, z); };
    hadd(prim(backF, [-12.6, 55.5, -10.4, -5.6, 91.2, 10.4]), 'hair', 3);
    for (const sg of [1, -1]) {
      hadd(ribbon([[0.2, 89.0, sg * 7.6, 2.6, 0.5], [-0.3, 85.5, sg * 8.5, 3.2, 1.0], [-0.8, 82.0, sg * 8.9, 3.3, 1.3], [-3.2, 75.0, sg * 9.4, 2.9, 1.25], [-5.8, 70.2, sg * 9.5, 2.3, 1.0]], [0, 0, 1]), 'hair', 3);   // side mass over the ear, down to the shoulder
      wisps[sg] = ribbon([[7.3, 94.2, sg * 1.2, 1.3, 0.7], [7.9, 91.2, sg * 4.8, 1.8, 0.9], [6.9, 87.4, sg * 7.9, 1.5, 0.9], [5.4, 82.5, sg * 8.7, 1.3, 0.8], [4.9, 77.5, sg * 8.5, 1.1, 0.7], [4.7, 74.6, sg * 8.1, 0.8, 0.6], [4.6, 72.6, sg * 7.8, 0.45, 0.4]], [0.6, 0, 0.8 * sg]);
      hadd(wisps[sg], 'hair', 3);                                                                                          // front lock
    }
  }
  // models r8: a GRAFTED generated head (facegen.js, FACEDESIGN G / GC) replaces the authored head, face, hair and bun; the r7
  // code above still runs (its helpers feed the tone pass) but its head primitives / decals are dropped
  const GD = genData(down); let GH = null;
  if (GD) {
    Hh.prims.length = 0; Hh.cuts.length = 0; Hh.decals.length = 0; Object.assign(M.palette, genPalette(GD.D, GD.S, GD.U));
    hadd(cone([0.4, 70.0, 0], [0.4, 79.0, 0], 3.0, 3.0), 'skin');                                                       // neck (into the high collar)
    GH = genHeadPrim(GD.D, down && GD.hair && GD.hair !== 'ga' ? (x) => x >= -3.0 : null);   /* r8c: the graft's updo remnants behind the ears go (hairDown8c owns the back) */ Hh.prims.push(P(GH, 'head', GH.mat, { prio: 3 }));
    if (down && GD.hair !== 'ga') for (const p of (GD.hair ? hairDown8c(GD.hair) : hairDown8(GD.D))) Hh.prims.push(p);   /* r8f GA: the generated long hair is in the graft */   // r8c (GMd1 / GMd2): domed hair-down
    M.partLook = { head: GD.smooth ? { ...M.look, ao: 0.05, edge: 0.01, jitter: 0.008, edgeAttr: false } : { ...M.look, ao: 0.12, edge: 0.06, jitter: 0.015, edgeAttr: false } };   // r8b GM / GM2: smooth-shaded face, (almost) no AO / edge rings   // soft: the curved generated face shows no AO / edge terraces
  }
  for (const p of Hh.prims) M.prims.push(liftPrim(p, LIFT));
  for (const c of Hh.cuts) M.cuts.push(liftPrim(c, LIFT));
  for (const d of Hh.decals) M.decals.push(liftDecal(d, LIFT, RES));
  if (!down && !GD) { M.bun = [bunC[0], bunC[1] + LIFT, 0]; M.bunPencil = { len: 15, a: 34 * Math.PI / 180, back: 0.22, tipIn: 3.2, R: 1.6, capLen: 3.5 }; }
  if (!down && GD) { const b = GD.D.bun; M.bun = [b[0], b[1] + LIFT, 0]; M.bunPencil = { shape: 'r8', len: 16.5, a: 30 * Math.PI / 180, back: 0.3, tipIn: 3.0, R: 1.5, capLen: 3.6 }; }   // r8: modelled hex pencils through the grafted bun
  M.pencil = { len: 26, R: 1.6, capLen: 4.6 };
  M.handC = [0.5, S.wrY - 3.6 - S.elY, 0];

  // ---------------------------------------------------------------------------------------------- rig data (heroes.js buildRig)
  const chestMats = new Set(['jacket', 'jacketRib', 'zip', 'jacketSeam', 'top', 'dotArt', 'letter', 'hpBand', 'hpBand8', 'hpCup', 'hpPlate', 'hpMesh']);
  M.rig = { waist: 84.6, footMats: ['shoe', 'sole', 'soleD', 'shoeG', 'lace'], ankleTop: 9.4, ballX: 8.8, footX: [-5.8, 14.2],
    chest: (x, y, z, m) => chestMats.has(m) || (m === 'snap' && y > 100) || (m === 'orange' && y > 90) || (m === 'skin' && y >= 84.6) };
  const hairish = (m) => m === 'hair';
  M.springs = (vname) => { const out = [];
    if (GD && !down) { /* r8 grafted bun-up head: no spring pieces (the bun is part of the generated volume) */ }
    else if (!down) {
      out.push({ name: 'bun', part: 'head', parent: 'head', pivot: [bunC[0] + 2.4, bunC[1] - 3.0 + LIFT, 0], test: (x, y, z, m) => hairish(m) && x < -1.0 && y - LIFT > 96.2 && bunPrim.f(x, y - LIFT, z) <= 0.5 && capF(x, y - LIFT, z) > 0.2 });
      for (const sg of [1, -1]) out.push({ name: sg > 0 ? 'wispR' : 'wispL', part: 'head', parent: 'head', pivot: [4.4, 84.4 + LIFT, sg * 8.4], test: (x, y, z, m) => hairish(m) && y - LIFT < 84.0 && sg * z > 6.4 && wisps[sg].f(x, y - LIFT, z) <= 0.3 });
    } else {
      out.push({ name: 'hairBack', part: 'head', parent: 'head', pivot: [-8.6, 80.4 + LIFT, 0], test: (x, y, z, m) => hairish(m) && x < -6.6 && y - LIFT < 80.4 && y - LIFT >= 68 });
      out.push({ name: 'hairBack2', part: 'head', parent: 'hairBack', pivot: [-9.6, 68 + LIFT, 0], test: (x, y, z, m) => hairish(m) && x < -6.6 && y - LIFT < 68 });
      if (!GD) for (const sg of [1, -1]) out.push({ name: sg > 0 ? 'wispR' : 'wispL', part: 'head', parent: 'head', pivot: [5.4, 82.0 + LIFT, sg * 8.7], test: (x, y, z, m) => hairish(m) && y - LIFT < 82.0 && x > 2.6 && sg * z > 6.0 && wisps[sg].f(x, y - LIFT, z) <= 0.3 });
    }
    const strap = (m) => m === 'orange' || m === 'snap';
    out.push({ name: 'strapL', part: 'thighL', parent: 'thighL', pivot: [9.0, 62.6, -6.8], test: (x, y, z, m) => strap(m) && x > 8.2 && Math.abs(z + 6.8) < 1.6 && y < 62.6 });
    for (const sg of [1, -1]) { const sd = sg > 0 ? 'R' : 'L'; out.push({ name: 'strapThigh' + sd, part: 'thigh' + sd, parent: 'thigh' + sd, pivot: [3.6, 49.0, sg * 18.9], test: (x, y, z, m) => strap(m) && sg * z > 18.5 && y < 49.0 && Math.abs(x - 3.6) < 1.0 }); }
    return out; };
  M.handPoses = ['relax', 'grip', 'point', 'open'];
  M.handPose = (pose, S2, A) => hand7(pose, S2, A, 'hv');

  // ---------------------------------------------------------------------------------------------- tone pass (form-placed ramps)
  const CFG = { ramp: RAMP, wy: WY, r1: 3, r2: 6, wc1: 2.0, wc2: 3.4, rs: 2, k: { skin: 0.85, top: 0.9, hpBand: 0.8, belt: 0.8 },
    adjust: (s, x, y, z, mat, part, n) => {
      if (mat === 'skin' && part === 'head') return n[1] < -0.5 ? Math.min(s, -0.6) : 0;               // the face plane stays flat (mask / face rig); only the underside of the jaw shades
      if (mat === 'hair') { const cl = clump(x, y - LIFT, z); return (s - WY * n[1]) * 0.7 + 0.95 * gauss(n[1] - 0.5, 0.16) * (cl > 0 ? 1 : 0.15) - (cl < -0.75 ? 0.5 : 0); }   // locks: a sheen ring on the upper slopes broken by lock, darker locks between; no flat top light
      if (mat === 'top' && part === 'torso' && y > 109.4) return s - ((Math.floor(y / 0.8) & 1) ? 0.6 : 0);               // ribbed high neck
      if (mat === 'pants' && part === 'torso' && x > 6 && z > 0 && z < 0.4 && y < 80 && y > 64) return s - 0.7;          // fly seam
      return s; },
    paint: (s, x, y, z, mat, part) => {   // crisp designed lines on top of the smoothed form shading
      const f = FOLD[part];
      if (f && (mat === 'pants' || mat === 'jacket')) { const g = f(x, y, z); if (g > 0.28) return s - 0.3 - 0.9 * g; if (g < -0.45) return s + 0.55; if (f(x, y + 1.0, z) > 0.5) return s + 0.6; return s; }   // crease = dark valley, a light lip under it; rolls catch light
      if (mat === 'hair') return strand(x, y - LIFT, z) > 0.8 ? s - 0.6 : s;
      return s; } };
  M.post = (G, part) => { if (part === 'head' && !GD) paintProfile32(G, Math.round(LIFT * RES)); tonePart(G, part, CFG); };   // Unit F: profile eye marks, then the tone pass
  M.faceRig = GD ? (m, palette) => genFaceRig(m, palette, Math.round(LIFT * RES), GD.S, { hairSmooth: down && !!GD.hair, smooth8: down && GD.hair ? { topDark: R8E_TOP, domeDark: R8E_DOME, hairW: R8E_W, yDamp: R8E_Y, crownY: 95.5 } : {} }) : (m, palette) => faceRig32(m, palette, Math.round(LIFT * RES));   // Unit F: layered face states (heroes.js nativeModel makeRig)
  return { M, S };
}

/**
 * models r8: long loose hair around a grafted hair-down base head (graft_head.py --down: the bun and the updo's top-back are
 * cut away). Head space, part 'head', material 'hair'.
 */
function hairDown8(D) {
  const out = [], H = (shape, prio = 3) => out.push(P(shape, 'head', 'hair', { prio }));
  const g = (x, y, z) => { const ps = Math.atan2(z, x + 1); return Math.sin(24 * ps + 1.3 * Math.sin(7 * ps)) > 0.8 ? 0.3 : 0; };   // strand grooves
  // crown: a soft round cap over the cut updo (top and back only: never over the face, hairline or ears)
  const cap = superEllipsoid([-1.2, 91.6, 0], [9.6, 9.4, 10.8], 2.0);
  H({ f: (x, y, z) => Math.max(cap.f(x, y, z) + g(x, y, z), (y < 96 && x > -2.6) ? 1 : -1), bb: cap.bb });
  // back: a fill slab under round locks that follow the back of the head, then fall straight; staggered rounded ends
  const capBig = superEllipsoid([-1.2, 92.0, 0], [10.6, 10.6, 11.4], 2.0);
  H(prim((x, y, z) => { const az = Math.abs(z), hw = y > 74 ? 9.6 : lerp(8.0, 9.6, smooth(58, 72, y));
    return Math.max(az - hw, x + (az > 6.5 && y < 94 ? 2.6 : 5.0), -10.4 - x, 60.0 + 0.04 * z * z - y, y > 86 ? capBig.f(x, y, z) : -1); }, [-11, 58, -10, -2, 102, 10]));   // reaches forward behind the ears (no gap to the side curtains)
  // crown locks: from the centre part over the top of the head into the back fall (strand clumps instead of a smooth dome that
  // terraces into rings on the lattice)
  for (const sg of [1, -1]) for (const [z0, r] of [[0.7, 1.7], [2.9, 1.8], [5.2, 1.8], [7.4, 1.7]]) {
    H(tube([[4.6, 99.0, sg * z0 * 0.6, r * 0.7], [2.0, 101.2, sg * z0 * 0.85, r], [-2.0, 101.4, sg * z0, r], [-5.6, 99.6, sg * z0 * 1.05, r], [-8.8, 95.8, sg * z0 * 1.1, r], [-10.6, 90.0, sg * z0 * 1.12, r * 0.9]]), 4); }
  const LOCKS = [[0, 56.0, 2.5], [2.6, 57.5, 2.4], [-2.6, 57.0, 2.4], [5.1, 59.0, 2.3], [-5.1, 58.6, 2.3], [7.4, 61.5, 2.1], [-7.4, 61.0, 2.1], [9.0, 64.5, 1.8], [-9.0, 64.0, 1.8]];
  for (const [z, yEnd, r] of LOCKS) { const sz = z * 1.06;
    H(tube([[-4.6, 101.4, z * 0.55, r * 0.8], [-7.8, 98.0, z * 0.75, r * 0.9], [-10.4, 91.0, z * 0.98, r], [-11.2, 83.0, sz, r], [-11.0, 75.0, sz * 1.03, r], [-10.6, 67.0, sz * 1.04, r * 0.95], [-10.2, yEnd + 2.4, sz, r * 0.8], [-9.9, yEnd, sz * 0.98, r * 0.35]])); }
  for (const sg of [1, -1]) {
    // side curtain: three round locks from the temple, OUTSIDE the cheek (|z| >= 9), over the ear, onto the front of the shoulder
    for (const [dx, zz, yEnd, r] of [[1.4, 9.7, 62.0, 1.5], [-0.4, 10.3, 59.5, 1.7], [-2.2, 10.4, 63.5, 1.6]]) {
      H(tube([[dx - 0.6, 96.5, sg * (zz - 2.6), r * 0.9], [dx, 91.5, sg * (zz - 0.4), r], [dx, 85.0, sg * zz, r], [dx - 0.4, 77.0, sg * (zz + 0.3), r], [dx - 0.9, 69.0, sg * (zz + 0.5), r * 0.95], [dx - 1.2, yEnd + 2.2, sg * (zz + 0.4), r * 0.8], [dx - 1.3, yEnd, sg * (zz + 0.2), r * 0.35]])); }
    // face-framing lock: from the hairline round the cheek's outer edge, ending under the jaw (never across the cheek)
    H(tube([[6.0, 92.2, sg * 6.4, 0.75], [6.7, 88.6, sg * 8.2, 0.8], [6.0, 84.0, sg * 8.9, 0.75], [5.0, 79.2, sg * 9.0, 0.6], [4.2, 75.4, sg * 8.8, 0.45], [3.8, 73.4, sg * 8.5, 0.3]]), 4);
  }
  return out;
}

/**
 * models r8c (FACEDESIGN GMd1 / GMd2 only): long loose hair for the grafted hair-down head, redesigned from Jade's r8b note
 * ("something about the hair shape is weird"): the hair HUGS a round skull dome (no crown block / hat), a high centre part,
 * locks that start at the part and follow the dome down each side (so the silhouette is round from every angle), then fall
 * past the shoulders, narrowing at the nape and draping a little forward over the shoulders; the curtains cover the ears.
 * style 'd1' = straight curtain (even, slightly U-shaped ends); 'd2' = softer layered fall (staggered lengths, ends tuck in).
 */
function hairDown8c(style) {
  const out = [], H = (shape, prio = 3) => out.push(P(shape, 'head', 'hair', { prio })), d2 = style === 'd2';
  const C = [-1.6, 90.4, 0], RX = 10.0, RY = 10.5, RZ = 10.4;                                    // the skull dome (top y 100.9)
  const dome = superEllipsoid(C, [RX, RY, RZ], 2.0);
  const face = (x, y, z) => x > -1.2 && y < 96.6 && Math.abs(z) < 9.4;                           // the face opening (the graft's own hairline hair fills its edge)
  const part = (x, y, z) => Math.abs(z) < 0.42 && x > -3.8 && y > 97.0;                          // the centre part: a thin groove from the forehead to the crown
  H({ f: (x, y, z) => Math.max(dome.f(x, y, z) + (part(x, y, z) ? 0.55 : 0), 85.0 - y, face(x, y, z) ? 1 : -1), bb: dome.bb });
  out.push(P(tube([[5.6, 97.4, 0, 0.42], [3.0, 99.9, 0, 0.42], [-0.6, 100.6, 0, 0.42], [-3.6, 100.2, 0, 0.42]]), 'head', 'skin', { prio: 2 }));   // scalp line under the part
  const onDome = (x, a, sg, r) => {                                                              // a point on the dome's cross-section x (polar angle a from the top), lifted by r
    const s = Math.sqrt(Math.max(0.05, 1 - ((x - C[0]) / RX) ** 2)); return [x, C[1] + (RY * s + r * 0.55) * Math.cos(a), sg * (RZ * s + r * 0.55) * Math.sin(a)]; };
  const D2R = Math.PI / 180, taper = (p, r) => [...p, r];
  for (const sg of [1, -1]) {
    // A: side locks from the part, over the dome, down the side (front ones drape slightly forward, outside the cheeks, over the ears)
    const U = [5.0, 3.5, 2.0, 0.5, -1.0, -2.5, -4.0, -5.5, -7.0];
    U.forEach((u, n) => {
      const r = n < 2 ? 1.35 : 1.6, pts = [];
      for (const a of [6, 30, 55, 78]) pts.push(taper(onDome(u - (a / 90) * (u > 0 ? 0.6 : 1.2), a * D2R, sg, r), r * (a < 10 ? 0.7 : 1)));
      const e = pts[pts.length - 1], zx = Math.max(Math.abs(e[2]), u > 0 ? 9.9 : 9.6);           // never over the cheek
      if (n < 2) {   // the two front locks drape forward over the shoulder onto the jacket front
        const yEnd = d2 ? 63.0 + 2.0 * n : 60.0 + 1.0 * n;
        pts.push([e[0] + 0.2, 84.0, sg * (zx + 0.1), r], [e[0] + 0.6, 76.0, sg * (zx + 0.2), r], [e[0] + 2.0, 69.5, sg * (zx - 0.2), r], [e[0] + 3.0, yEnd + 3.5, sg * (zx - 0.6), r * (d2 ? 0.8 : 0.9)], [e[0] + 3.3, yEnd, sg * (zx - 0.8), r * 0.35]);
      } else {
        const back = u <= -2.5, pin = back ? 0.86 : 1.0;                                             // the back half tucks in under the skull (nape), then spreads over the shoulders
        const yEnd = d2 ? 58.0 + 4.0 * Math.abs(Math.sin(1.9 * n + 0.3)) + (back ? 0 : 2.0) : 57.5 + (back ? 0 : 0.8);
        pts.push([e[0], 84.0, sg * (zx + 0.1), r], [e[0] - (back ? 0.6 : 0), 78.0, sg * (zx * pin + 0.2), r], [e[0] - (back ? 0.4 : 0.2), 70.0, sg * (zx * (back ? 0.97 : 1) + (d2 ? 0.7 : 0.5)), r * (d2 ? 0.95 : 1)]);
        pts.push([e[0] - 0.2, yEnd + 4.0, sg * (zx * (back ? 0.95 : 1) + (d2 ? 0.2 : 0.35)), r * (d2 ? 0.72 : 0.9)], [e[0] + (d2 ? 0.4 : 0), yEnd, sg * (zx * (back ? 0.93 : 1) - (d2 ? 0.6 : 0.1)), r * 0.35]);
      }
      H(tube(pts));
    });
    // r8e: strand ridges over the crown (thin locks from the part down each side, between the A locks): the dome's lattice
    // steps then read as strands running from the part instead of concentric rings (in the cut at 1:41)
    for (let u = 5.4; u > -8.6; u -= 0.9) { const r = 0.8, pts = [];
      for (const a of [4, 22, 42, 62, 80]) pts.push([...onDome(u - (a / 90) * (u > 0 ? 0.5 : 1.0), a * D2R, sg, r * 1.6), r * (a < 10 ? 0.6 : a > 70 ? 0.7 : 1)]);
      H(tube(pts)); }
    // B: back locks from the crown over the back of the dome, narrowing at the nape, then the fall over the back
    for (const w of [0.0, 2.1, 4.2, 6.2, 8.0]) { if (w === 0 && sg < 0) continue;
      const z0 = sg * w, s = Math.sqrt(Math.max(0.05, 1 - (w / RZ) ** 2)), r = 1.75, pts = [];
      for (const b of [25, 50, 72, 90]) { const a = b * D2R; pts.push([C[0] - (RX * s + r * 0.55) * Math.sin(a), C[1] + (RY * s + r * 0.55) * Math.cos(a), z0 * (0.75 + 0.25 * b / 90), r]); }
      const nape = 0.84, yEnd = d2 ? 54.5 + 0.08 * w * w + 1.6 * Math.abs(Math.sin(1.3 * w + 0.4)) : 56.0 + 0.03 * w * w;   // d1: soft U; d2: a gentle V with layered ends
      pts.push([-11.6, 85.0, z0 * 0.95, r], [-10.7, 78.5, z0 * nape, r], [-10.3, 71.0, z0 * 0.98, r], [-10.0, 63.0, z0 * 1.04, r * (d2 ? 0.85 : 0.95)], [-9.8, yEnd + 3.0, z0 * (d2 ? 0.98 : 1.03), r * (d2 ? 0.68 : 0.85)], [d2 ? -9.0 : -9.6, yEnd, z0 * (d2 ? 0.9 : 1.0), r * 0.35]);
      H(tube(pts));
    }
  }
  // fill behind the back locks (no see-through between them): narrow at the nape, wider over the shoulders, rounded bottom
  H(prim((x, y, z) => { const az = Math.abs(z), hw = y > 84 ? 9.2 : y > 77 ? lerp(7.6, 9.2, smooth(77, 84, y)) : lerp(9.0, 7.6, smooth(66, 77, y));
    return Math.max(az - hw, x + 6.4, -10.6 - x, 59.0 + 0.05 * z * z - y, y - 92.0); }, [-11, 55, -10, -6, 93, 10]));
  return out;
}

/**
 * r7 hands (skin primitives, prio 6) for side A: 'fist' = a closed hand around the pencil axis (the default; holds the pencils),
 * 'relax' = the natural hanging hand with four separate fingers (shown instead of 'fist' when the hand is empty), 'open' =
 * flat hand, fingers straight, 'point' = index finger out, 'grip' = C-shaped around a bar along z. part = the lower-arm part
 * name ('fist', voxelized with the arm) or 'hv' (pose meshes on the wrist).
 */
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
  } else {   // 'fist': fingers wrapped around the pencil (axis a = the in-hand pencil's direction, tip forward-down), thumb over them
    const a = [0.565, -0.825], pf = [0.825, 0.565];
    const core = cylinder(hc, [a[0], a[1], 0], 2.55, 2.7, 1.0);
    sk({ f: (x, y, z) => { const px = x - hc[0], py = y - hc[1]; const t = px * a[0] + py * a[1], q = px * pf[0] + py * pf[1];
      return core.f(x, y, z) + (q > -1.0 && [-1.35, 0, 1.35].some((tc) => Math.abs(t - tc) < 0.22) ? 0.45 : 0); }, bb: core.bb });
    sk(cone([0.2, wy - 0.2, zc], [hc[0] - 0.6, hc[1] + 1.0, zc], 2.0, 2.3));                                              // back of the hand to the wrist
    const T0 = [hc[0] + pf[0] * 2.2 - a[0] * 1.5, hc[1] + pf[1] * 2.2 - a[1] * 1.5, zc - sg * 1.1], T1 = [hc[0] + pf[0] * 2.45 + a[0] * 0.9, hc[1] + pf[1] * 2.45 + a[1] * 0.9, zc - sg * 1.3];
    sk(cone(T0, T1, 0.85, 0.7));
  }
  return out;
}
