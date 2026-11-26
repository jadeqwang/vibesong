// models r8 (2026-11-24): GRAFTED generated heads for r7 Jade (FIGDESIGN 'r7' only). A head made by fal.ai Hunyuan3D from the
// PixelLab sprite (engine/out/review/chars3d_r7/gen3d/<name>) is resampled by tools/sprites/graft_head.py into the r7 head-space
// lattice (fine voxel 0.4, chin 76.2, face front ~7.6, +x facing, +z = her right) and shipped as faces/gen_<tag>.js (RLE). This
// module turns that into ONE voxel primitive (exact lattice lookup: the voxelizer samples cell centres) with its own palette
// materials, and a face rig with layered states (faces/genstates_<tag>.js, made by tools/sprites/genface_states.py) that keeps the
// faceRig API (blink / look / viseme / emote / layer names) of face32.js.
//
// Switch: FACEDESIGN (same URL / globalThis / --facedesign flag as face32.js): 'G' = hy31_front raw 390 on a flat face plate,
// 'GC' = the clean 390 variant on the plate, 'GS' = raw 390 with the generated (sculpted) face surface; further tags in GEN. Any other value -> null (face32.js designs; r7 as before). r6 never reaches this file's code.
import * as THREE from 'three';
import { faceBlocks, voxelAt } from './sdf.js';
import HYF_RAW from './faces/gen_hyf_raw.js';
import HYF_CLEAN from './faces/gen_hyf_clean.js';
import HYF_RAW_DOWN from './faces/gen_hyf_raw_down.js';
import HYF_CLEAN_DOWN from './faces/gen_hyf_clean_down.js';
import ST_RAW from './faces/genstates_hyf_raw.js';
import ST_CLEAN from './faces/genstates_hyf_clean.js';
import HYF_SCULPT from './faces/gen_hyf_sculpt.js';
import HYF_SCULPT_DOWN from './faces/gen_hyf_sculpt_down.js';
import ST_SCULPT from './faces/genstates_hyf_sculpt.js';
import HYK from './faces/gen_hyk.js';
import HYK_DOWN from './faces/gen_hyk_down.js';
import ST_HYK from './faces/genstates_hyk.js';
import HYF_MIX from './faces/gen_hyf_mix.js';
import HYF_MIX_DOWN from './faces/gen_hyf_mix_down.js';
import ST_MIX from './faces/genstates_hyf_mix.js';
import HYF_MIX2 from './faces/gen_hyf_mix2.js';
import HYF_MIX2_DOWN from './faces/gen_hyf_mix2_down.js';
import ST_MIX2 from './faces/genstates_hyf_mix2.js';
import GA_UP from './faces/gen_ga_up.js';   // r8f GA (Jade's anime sheet head, faces/gen_ga_*)
import GA_DOWN from './faces/gen_ga_down.js';
import ST_GA_UP from './faces/genstates_ga_up.js';
import ST_GA_DOWN from './faces/genstates_ga_down.js';

const GEN = { G: { up: HYF_RAW, down: HYF_RAW_DOWN, st: ST_RAW }, GC: { up: HYF_CLEAN, down: HYF_CLEAN_DOWN, st: ST_CLEAN }, GS: { up: HYF_SCULPT, down: HYF_SCULPT_DOWN, st: ST_SCULPT },
  GK: { up: HYK, down: HYK_DOWN, st: ST_HYK } };   // GK = a fresh Hunyuan run from the CANON front sprite (gen3d/canon_hy31_front), plate
const qs = (k) => { try { return new URLSearchParams(globalThis.location?.search || '').get(k); } catch (e) { return null; } };
GEN.G8 = GEN.G;   // G8 = Jade's G face + the r8 cast heads for Max / Charlie (cast8.js)
// r8b mix (Jade's r8 notes): G's colours + fixed WHITE eye whites + a gentle sculpt (GS's smoothed chin / cheeks, nose inpainted,
// tiny modelled nose) shaded with SMOOTH normals on the face (no voxel terraces). GM = sculpt blended 55% over the flat plate, GM2 = 100%.
GEN.GM = { up: HYF_MIX, down: HYF_MIX_DOWN, st: ST_MIX, smooth: true };
GEN.GM2 = { up: HYF_MIX2, down: HYF_MIX2_DOWN, st: ST_MIX2, smooth: true };
// r8c (Jade picked GM; her note: the hair-down hair SHAPE is weird): GM's face / bun-up unchanged, hair down redesigned in jade_r7.js
// hairDown8c: 'd1' = straight curtain, 'd2' = softer layered fall
GEN.GMD1 = { ...GEN.GM, hair: 'd1' };
GEN.GMD2 = { ...GEN.GM, hair: 'd2' };
// r8 cast (Jade approved GM, 2026-11-24): GM8 = Jade's GM face + GMd2 hair-down, PLUS the r8 cast (Charlie / Max: GM-recipe grafted heads
// on r7-style bodies; charlie_r7.js / cast8.js). Every other value leaves Charlie / Max as before.
GEN.GM8 = { ...GEN.GMD2 };
GEN.GM8F = { ...GEN.GMD2 };   // r8f: GM8 + Charlie's head SHAPE from the Hunyuan anime-sheet head run (charlie_r7.js CHARLIE8F); GM8 keeps r8e
// r8f GA (Jade: 'what would mine look like with my anime sheet'): head / profile / jaw / long hair from Hunyuan 3.1 on the anime sheet's
// head crop (gen3d/ja_head_hy31; graft_head.py --hair_floor), GM's face baked on the front (face_r8/r8f/ga_target.py), GM states;
// bun-up = that face / skull + GM's updo hair + bun (face_r8/r8f/ga_up.py). hair 'ga' = no engine hair-down (the generated hair is used).
GEN.GA = { up: GA_UP, down: GA_DOWN, st: ST_GA_UP, stDown: ST_GA_DOWN, smooth: true, hair: 'ga' };
GEN.GA8 = { ...GEN.GA };   // r8f: GA Jade + the r8e cast (Max / Charlie as GM8) for the trio / in-cut comparison
export const GENDESIGN = (() => { for (const v of [qs('facedesign'), globalThis.FACEDESIGN]) if (v && GEN[String(v).toUpperCase()]) return String(v).toUpperCase(); return null; })();
export const CAST8 = GENDESIGN === 'G8';
export const CASTGM8 = GENDESIGN === 'GM8' || GENDESIGN === 'GM8F' || GENDESIGN === 'GA8';   // r8 cast on the approved GM recipe (+ r7-style cast bodies)
export const CHARLIE8F = GENDESIGN === 'GM8F';   // r8f Charlie head (Max / Jade as GM8)
const FORCE = (() => { for (const v of [qs('faceemote'), globalThis.FACEEMOTE]) if (v) return v; return null; })();

const cache = new Map();
function decode(D) {
  if (cache.has(D)) return cache.get(D);
  const bin = atob(D.rle), N = D.nx * D.ny * D.nz, v = new Uint8Array(N); let p = 0;
  for (let q = 0; q < bin.length; q += 2) { const val = bin.charCodeAt(q), run = bin.charCodeAt(q + 1); v.fill(val, p, p + run); p += run; }
  if (p !== N) throw new Error('facegen: RLE size mismatch ' + p + ' vs ' + N);
  const out = { v, mat: D.palette.map((_, q) => `g${D.tag}_${q}`) }; cache.set(D, out); return out;
}
/** the active design's data ({ D, S }) for a hair variant, or null */
export function genData(down) { if (!GENDESIGN) return null; const g = GEN[GENDESIGN]; return { D: down ? g.down : g.up, U: g.up, S: down && g.stDown ? g.stDown : g.st, design: GENDESIGN, smooth: !!g.smooth, hair: g.hair || null }; }
/** material name -> colour for the grafted head (+ the state-only materials) */
export function genPalette(D, S, U = null) { const o = {};
  for (const X of U && U !== D ? [U, D] : [D]) { const { mat } = decode(X); mat.forEach((n, q) => { o[n] = X.palette[q]; }); }   // the states name the bun-up head's materials: a hair-down head carries them too
  Object.assign(o, S?.extraPalette || {}); return o; }
/**
 * the grafted head as one primitive in HEAD SPACE (lift it like the other head prims): f < 0 inside an occupied lattice cell,
 * mat = that cell's palette material. keep(x, y, z, mat) (optional) drops cells (e.g. hair cut for a variant).
 */
export function genHeadPrim(D, keep = null) {
  const { v, mat } = decode(D), h = D.h;
  const at = (x, y, z) => { const i = Math.floor(x / h) - D.i0, j = Math.floor(y / h) - D.j0, k = Math.floor(z / h) - D.k0;
    if (i < 0 || j < 0 || k < 0 || i >= D.nx || j >= D.ny || k >= D.nz) return 0; return v[i + D.nx * (j + D.ny * k)]; };
  return { f: (x, y, z) => { const q = at(x, y, z); if (!q) return 1; if (keep && !keep(x, y, z, mat[q - 1])) return 1; return -1; },
    mat: (x, y, z) => mat[at(x, y, z) - 1],
    bb: [D.i0 * h, D.j0 * h, D.k0 * h, (D.i0 + D.nx) * h, (D.j0 + D.ny) * h, (D.k0 + D.nz) * h], at, hairMats: new Set(D.hair.map((q) => mat[q])) };
}

/**
 * r8b: SMOOTH shading on the sculpted face. Every voxel face block of the face region (head space y 75.2..95.4, x > 1, |z| < 10.4; ears: x > -4 below y 91)
 * gets per-vertex normals of the blurred occupancy (centre of mass of the (2R)^3 voxels around each lattice corner, R = 4) instead of its axis normal,
 * so the gentle sculpt reads as a soft round surface and the 0.4 lattice steps (terraces, the corner columns' streaks) do not
 * catch the light. Geometry and colours are unchanged. Edits m.geo's normal attribute in place (before genFaceRig copies it).
 */
function smoothFaceNormals(m, FB, liftRows, R = 4, hair = false, o8 = {}) {   // o8 (r8 cast, Charlie): y0 = lower edge of the face region (neck), hairW = hair / cap smoothing weight
  const { G, crop } = m, { nx, ny, nz, occ } = G, arr = m.geo.attributes.normal.array, pos = m.geo.attributes.position.array, h = G.h;
  const at = (i, j, k) => (i >= 0 && j >= 0 && k >= 0 && i < nx && j < ny && k < nz ? occ[i + nx * (j + ny * k)] : 0);
  const memo = new Map();
  // per VERTEX (lattice corner): the corners shared by neighbouring faces get one normal, so the shading is continuous across steps
  const cornerN = (ci, cj, ck) => { const key = ci + 4096 * (cj + 4096 * ck); let n = memo.get(key); if (n) return n; let sx = 0, sy = 0, sz = 0;
    for (let k = ck - R; k < ck + R; k++) for (let j = cj - R; j < cj + R; j++) for (let i = ci - R; i < ci + R; i++) if (at(i, j, k)) { sx += i + 0.5 - ci; sy += j + 0.5 - cj; sz += k + 0.5 - ck; }
    const l = Math.hypot(sx, sy, sz) || 1; n = [-sx / l, -sy / l, -sz / l]; memo.set(key, n); return n; };
  for (let b = 0; b < FB.n; b++) {
    const i = FB.li[b * 3] + crop[0], j = FB.li[b * 3 + 1] + crop[1], k = FB.li[b * 3 + 2] + crop[2];
    const x = G.X0 + (i + 0.5) * h, yh = (j + G.J0 - liftRows + 0.5) * h, z = G.Z0 + (k + 0.5) * h;
    const faceZ = !(yh < (o8.y0 ?? 75.2) || yh > 95.4 || x < -4.0 || (x < 1.0 && yh > 91.0) || Math.abs(z) > 10.4);   // face + ears
    if (!faceZ && !(hair && yh > 86.0)) continue;   // r8c hair-down (GMd*): also the hair dome / crown, so it reads round, not as terraced rings
    const ax = FB.ax[b], sg = FB.sg[b];
    for (let q = 0; q < 8; q++) { const o = (b * 8 + q) * 3;
      const ci = Math.round((pos[o] - m.org[0]) / m.vs) + crop[0], cj = Math.round((pos[o + 1] - m.org[1]) / m.vs) + crop[1], ck = Math.round((pos[o + 2] - m.org[2]) / m.vs) + crop[2];
      const n = cornerN(ci, cj, ck), w = faceZ ? 0.9 : o8.crownY != null && yh < o8.crownY ? 0.5 : (o8.hairW ?? 0.5);   // r8e: o8.crownY = only the crown above it takes hairW   // hair: half smoothed (step edges soften without a glossy helmet sheen)
      const v = [w * n[0], w * n[1] * (faceZ ? 1 : (o8.yDamp ?? 0.7)), w * n[2]]; v[ax] += (1 - w) * sg; const l = Math.hypot(...v) || 1;
      for (let c = 0; c < 3; c++) arr[o + c] = Math.round(v[c] / l * 127); }
    if (!faceZ && o8.topDark) { const col = m.geo.attributes.color.array, kd = ax === 1 && sg > 0 ? o8.topDark : (o8.domeDark ?? 1); for (let q = 0; q < 24; q++) col[b * 24 + q] *= kd; }   // r8e crown: the lit tops of the dome's lattice steps (thin bright rings in the cut) go down to the step-side tone
  }
  m.geo.attributes.normal.needsUpdate = true; if (o8.topDark) m.geo.attributes.color.needsUpdate = true;
}

/** state selection -> { eyes, mouth, brows } layer names (face32.js resolve rules, simplified: no iris look on the grafted face) */
export function genResolve(S, sel = {}) {
  const s = { ...(S.emotes[sel.emote] || S.emotes.neutral) };
  for (const k of ['brows', 'eyes', 'mouth']) if (typeof sel[k] === 'string' && S.layers[k]?.[sel[k]]) s[k] = sel[k];
  const vis = sel.viseme; if (vis && vis !== 'rest') { const m = S.visemes?.[vis] ?? vis; if (S.layers.mouth[m]) s.mouth = m; }
  const b = Math.max(0, Math.min(1, +sel.blink || 0)); const open = s.eyes === 'open' || s.eyes === 'wide';
  if (open && b >= 0.75 && S.layers.eyes.closed) s.eyes = 'closed'; else if (open && b >= 0.3 && S.layers.eyes.half) s.eyes = 'half';
  return s;
}

/**
 * face rig for a grafted head: every exposed face of the front-most voxel of each (row j, column k) lattice cell inside the
 * states' bounding box (S.box = [j0, j1, k0, k1], head space) becomes the faceplate; mats(st) recolours it from the layer
 * cell lists (S.layers.<layer>.<state> = [[j, k, mat], ...]). Same result shape as face32.js faceRig32 (voxfig buildFigure).
 */
export function genFaceRig(m, palette, liftRows, S, opts = {}) {
  const FB = faceBlocks(m);
  if (GEN[GENDESIGN]?.smooth) smoothFaceNormals(m, FB, liftRows, 4, !!opts.hairSmooth, opts.smooth8 || {});   // r8b GM / GM2 (+ r8c GMd*: hair dome on the hair-down head)
  const vox = (b) => { const li = [FB.li[b * 3], FB.li[b * 3 + 1], FB.li[b * 3 + 2]]; const v = voxelAt(m, ...li); v.gi = li[0] + m.crop[0] + m.G.I0; v.gj = li[1] + m.crop[1] + m.G.J0; v.gk = li[2] + m.crop[2] + m.G.K0; return v; };
  const [j0, j1, k0, k1] = S.box, K = (j, k) => j * 4096 + (k + 2048);
  const front = new Map();
  for (let b = 0; b < FB.n; b++) { if (FB.ax[b] !== 0 || FB.sg[b] < 0) continue; const v = vox(b); const j = v.gj - liftRows, k = v.gk;
    if (j < j0 || j > j1 || k < k0 || k > k1 || v.x < 2.0) continue; const o = front.get(K(j, k)); if (!o || v.gi > o.gi) front.set(K(j, k), { j, k, gi: v.gi, n: v.n, mat: v.mat }); }
  const byVoxel = new Map([...front.values()].map((o) => [o.n, o]));
  const used = [];
  // r8e (GM family + GM8): the state colours also cover the exposed faces of the voxels up to DEEP behind the front one in each
  // (row, col) cell. On a sculpted face a step exposes the side of a deeper voxel; it kept its base colour (eye white / pupil fill),
  // which showed as 1-2 specks under closed / half eyes. Those faces keep their own base colour in the rest state.
  const DEEP = GEN[GENDESIGN]?.smooth ? 4 : 0;
  for (let b = 0; b < FB.n; b++) { if (FB.ax[b] === 0 && FB.sg[b] < 0) continue; const v = vox(b); const o = byVoxel.get(v.n); if (o) { used.push({ b, j: o.j, k: o.k, mat: o.mat, n: v.n }); continue; }
    if (!DEEP) continue; const j = v.gj - liftRows, o2 = front.get(K(j, v.gk)); if (o2 && v.gi < o2.gi && v.gi >= o2.gi - DEEP) used.push({ b, j, k: v.gk, mat: v.mat, n: v.n }); }
  const src = m.geo, idx = src.index.array, sel = new Int32Array(FB.n).fill(-1); used.forEach((c, q) => { sel[c.b] = q; });
  const g = new THREE.BufferGeometry(), nU = used.length;
  for (const [key, a] of Object.entries(src.attributes)) { const w = a.itemSize, arr = new a.array.constructor(nU * 8 * w); used.forEach((c, q) => arr.set(a.array.subarray(c.b * 8 * w, (c.b + 1) * 8 * w), q * 8 * w)); g.setAttribute(key, new THREE.BufferAttribute(arr, w, a.normalized)); }
  const fi = [], hi = []; for (let t = 0; t < idx.length; t += 3) { const b = Math.floor(idx[t] / 8), q = sel[b]; if (q < 0) { hi.push(idx[t], idx[t + 1], idx[t + 2]); continue; } for (let e = 0; e < 3; e++) fi.push(q * 8 + idx[t + e] - b * 8); }
  g.setIndex(fi); g.computeBoundingBox(); g.computeBoundingSphere();
  const lin = Object.fromEntries(Object.keys(palette).map((k) => [k, [1, 3, 5].map((i) => { const c = parseInt(palette[k].slice(i, i + 2), 16) / 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); })]));
  const col0 = g.attributes.color.array.slice(), fac = new Float32Array(nU * 8);
  // r8e (GM family + GM8): the per-vertex shading factor is measured against the colour the voxel was really meshed with. A
  // character's tone pass can ramp a grafted material (Max / Charlie: the hair ramps also hit the dark lash / pupil materials), so
  // col0 / palette gave factors of 3-18 (an override painted cream-white) or 0.1 (painted near-black): the "specks" in closed eyes.
  const G = m.G, linHex = (hx) => [1, 3, 5].map((i) => { const c = parseInt(hx.slice(i, i + 2), 16) / 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); });
  const meshLin = (c) => { if (!DEEP || !G?.tone || !G.ramp || c.n == null) return lin[c.mat]; const t = G.tone[c.n], r = G.ramp[c.mat]; return t && r && r[t] ? linHex(r[t]) : lin[c.mat]; };
  used.forEach((c, q) => { const L0 = meshLin(c), mx0 = Math.max(...L0), mx = DEEP ? mx0 : mx0 || 1; for (let v = 0; v < 8; v++) { const o = (q * 8 + v) * 3; fac[q * 8 + v] = DEEP && mx < 2e-3 ? 0.95 : Math.max(col0[o], col0[o + 1], col0[o + 2]) / mx; } });   // r8e: a near-black base carries no shading information
  const at = new Map(used.map((c, q) => [K(c.j, c.k), null]));
  const cacheS = new Map();
  // r8e (GM family + GM8): closed / happy eyes come from PixelLab edits that can leave 1-3 cell specks inside the closed lid (a light
  // catchlight / sclera remnant, or a stray dark or brown cell). In the state's eye area, the final cells are split into skin (close to
  // the state's dominant skin colour) and the rest; light or dark groups of <= 3 cells that touch no larger feature become that skin.
  const Y = (m) => { const c = lin[m]; return c ? 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2] : 0; };
  const frontMat = new Map([...front.values()].map((o) => [K(o.j, o.k), o.mat]));
  function despeckle(ov, cells) {
    if (!cells.length) return; const cnt = new Map();
    for (const [, , m] of cells) { const y = Y(m), c = lin[m]; if (c && y > 0.25 && c[0] > c[2]) cnt.set(m, (cnt.get(m) || 0) + 1); }
    let dom = null, best = 0; for (const [m, n] of cnt) if (n > best) { best = n; dom = m; } if (!dom) return;
    const yd = Y(dom), js = cells.map((c) => c[0]), ks = cells.map((c) => c[1]);
    const ja = Math.min(...js) - 1, jb = Math.max(...js) + 1, ka = Math.min(...ks) - 1, kb = Math.max(...ks) + 1;
    const matAt = (j, k) => ov.get(K(j, k)) || frontMat.get(K(j, k));
    const cls = (m) => { if (!m) return 0; const y = Y(m); return y > yd * 1.12 ? 1 : y < yd * 0.55 ? 2 : 0; };   // 1 light, 2 dark, 0 skin
    const seen = new Set();
    for (let j = ja; j <= jb; j++) for (let k = ka; k <= kb; k++) { const c0 = cls(matAt(j, k)); if (!c0 || seen.has(K(j, k))) continue;
      const comp = [[j, k]], st = [[j, k]]; seen.add(K(j, k)); let big = false;
      while (st.length) { const [a, b] = st.pop(); for (let dj = -1; dj <= 1; dj++) for (let dk = -1; dk <= 1; dk++) { const jj = a + dj, kk = b + dk, q = K(jj, kk);
        if (seen.has(q) || cls(matAt(jj, kk)) !== c0) continue; if (jj < ja || jj > jb || kk < ka || kk > kb) { big = true; continue; } seen.add(q); comp.push([jj, kk]); st.push([jj, kk]); } }
      if (!big && comp.length <= 3) for (const [a, b] of comp) ov.set(K(a, b), dom); }
  }
  function mats(st = {}) {
    const s = genResolve(S, FORCE ? { emote: FORCE, look: st.look } : st), key = `${s.brows}|${s.eyes}|${s.mouth}`; let out = cacheS.get(key); if (out) return out;
    const ov = new Map(); for (const L of ['brows', 'eyes', 'mouth']) for (const [j, k, mt] of (S.layers[L]?.[s[L]] || [])) ov.set(K(j, k), mt);
    if (DEEP && (s.eyes === 'closed' || s.eyes === 'happy')) despeckle(ov, S.layers.eyes[s.eyes] || []);
    out = used.map((c) => ov.get(K(c.j, c.k)) || c.mat); cacheS.set(key, out); return out;
  }
  return { geo: g, head: new Uint32Array(hi), fp: sel, used: used.map((c) => ({ mat: c.mat })), col0, fac, lin, mats, eyes: 2, gen: true, force: FORCE,
    cells: front.size, emotes: Object.keys(S.emotes), states: Object.fromEntries(Object.entries(S.layers).map(([k, v]) => [k, Object.keys(v)])), visemes: Object.keys(S.visemes || {}) };
}
