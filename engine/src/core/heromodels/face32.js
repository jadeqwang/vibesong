// models_r7 face (Unit F, 2026-11-23): the 32x44 voxel face grid (faces/jade32.js) on the r7 head: bake + face rig with layered
// states. JS port of tools/sprites/face32.py resolve() / compose() (the reference implementation; keep the two in step).
// Only used with FIGDESIGN 'r7' (jade_r7.js bakes the neutral face, heroes.js nativeModel builds the rig); r6 never gets here.
//
// Grid contract: one cell = one fine voxel (0.4 design units at --figres 2.5) on the head's front plane, in r6 HEAD SPACE (the r7
// head is lifted by jade_r7.js LIFT). Row r = lattice row j = ROW0 - r (voxel centre y = 93.4 - 0.4 r: row 0 right under the
// hairline's top, row 43 = the chin row, centre 76.2); column c = lattice column k = 15 - c (column 0 = image-left = the hero's
// right, +z).
//
// Switches (read like FIGDESIGN: page URL, then globalThis):
//   FACEDESIGN 'C' (default) | 'B' | 'A'   ?facedesign=   (render.js / tools/models_shots.js --facedesign)
//   FACEJAW    'r6' (default) | 'wide'     ?facejaw=      (--facejaw): the data's shapeProposal chin on the r7 face volume
//   FACEEMOTE  <emote name>                ?faceemote=    (--faceemote): DEV override, forces that emote on Jade (stills for review)
//
// State API (voxfig F.setFace / F.face.set), old keys unchanged:
//   { blink 0..1, look: [x, y] in -1..1, viseme: 'rest' | 'A' | 'E' | 'O' | 'U' | 'M' | 'F',      (the r6 rig's API)
//     emote: <name in data.emotes>, brows / eyes / mouth: <layer state name> }                   (new; a layer name overrides the emote's)
//   blink: < 0.3 keep, 0.3 .. 0.75 'half', >= 0.75 'closed' (data eyes.blink), only for eye states that have an iris; look shifts
//   the iris inside the aperture, the catchlight rides along; a viseme other than 'rest' replaces the mouth, 'rest' keeps it.
//   (`mouth` given as an OBJECT is MotionFigure's viseme-weight map, not a layer name: ignored here, as the r6 rig ignores it.)
import * as THREE from 'three';
import DATA from './faces/jade32.js';
import { faceBlocks, voxelAt } from './sdf.js';

const qs = (k) => { try { return new URLSearchParams(globalThis.location?.search || '').get(k); } catch (e) { return null; } };
export const FACEDESIGN = (() => { for (const v of [qs('facedesign'), globalThis.FACEDESIGN]) if (v && DATA.designs[String(v).toUpperCase()]) return String(v).toUpperCase(); return 'C'; })();
export const FACEJAW = (() => { for (const v of [qs('facejaw'), globalThis.FACEJAW]) if (v === 'wide' || v === 'r6') return v; return 'r6'; })();
export const FACEEMOTE = (() => { for (const v of [qs('faceemote'), globalThis.FACEEMOTE]) if (v && DATA.emotes[v]) return v; return null; })();
/** profile eye mark (the dark mark on each side of the head): design x range, as the r6 profileEye */
const PROF_X = [4.9, 6.5];
export const FACE32 = { data: DATA, ROWS: DATA.grid.rows, COLS: DATA.grid.cols };
const ROWS = DATA.grid.rows, COLS = DATA.grid.cols, VOX = DATA.grid.voxel;
const ROW0 = Math.round(DATA.grid.yTop / VOX - 0.5) - 1;   // head-space lattice row of grid row 0 (233: voxel centre 93.4)
const FALLBACK = { brows: 'neutral', eyes: 'open', mouth: 'rest' };

/** the r7 face-shape chin for the jaw switch ({ w, h, k, rk }) */
export function faceChin(r6chin) { return FACEJAW === 'wide' ? { ...r6chin, ...DATA.shapeProposal.chin } : r6chin; }
/** face materials -> colours for a design (shared palette + the design's overrides) */
export function facePalette(dname = FACEDESIGN) { return { ...DATA.palette, ...(DATA.designs[dname].palette || {}) }; }
/** [first, last] grid row any state of any design can touch (the faceplate rows) */
export const PLATE_ROWS = (() => { let a = ROWS, b = 0; for (const D of Object.values(DATA.designs)) {
  const box = (anchor, n) => { a = Math.min(a, anchor[0]); b = Math.max(b, anchor[0] + n - 1); };
  for (const s of D.static || []) box(s.anchor, s.rows.length);
  for (const L of ['brows', 'mouth']) box(D[L].anchor, Object.values(D[L].states)[0].length);
  box(D.eyes.anchor, Object.values(D.eyes.states)[0].rows.length); }
return [Math.max(0, a), Math.min(ROWS - 1, b)]; })();

/**
 * sel { emote, brows, eyes, mouth, look, blink, viseme } -> concrete { brows, eyes, mouth, dc, dr } for a design (face32.py
 * resolve + the look shift). Missing states fall back (design A has few): layer -> neutral / open / rest; a missing viseme mouth
 * -> 'sing' for the open vowels when the design has it, else rest; a missing blink state -> any closed-type eye state at >= 0.75.
 */
export function resolve(dname, sel = {}) {
  const D = DATA.designs[dname], s = { ...(DATA.emotes[sel.emote] || {}) };
  for (const k of ['brows', 'eyes', 'mouth']) if (typeof sel[k] === 'string') s[k] = sel[k];
  for (const k of ['brows', 'eyes', 'mouth']) { const has = (n) => n && (k === 'eyes' ? D.eyes.states[n] : D[k].states[n]); if (!has(s[k])) s[k] = FALLBACK[k]; }
  const vis = sel.viseme;
  if (vis && vis !== 'rest') { const m = DATA.visemes?.[vis] ?? vis; if (D.mouth.states[m]) s.mouth = m; else if ('AEOU'.includes(vis) && D.mouth.states.sing) s.mouth = 'sing'; }
  const b = Math.max(0, Math.min(1, +sel.blink || 0)), E = D.eyes;
  if (b > 0 && E.states[s.eyes].iris) for (const [thr, name] of E.blink || [[0.3, 'half'], [0.75, 'closed']]) { if (b < thr) continue;
    if (E.states[name]) s.eyes = name; else if (thr >= 0.75) { const c = Object.keys(E.states).find((n) => !E.states[n].iris); if (c) s.eyes = c; } }
  const L = E.look || { dx: 2, dy: 1 }, lk = Array.isArray(sel.look) ? sel.look : [0, 0], cl = (v) => Math.max(-1, Math.min(1, +v || 0));
  // look[0] > 0 = toward the hero's right (+z) = image-left = lower column; look[1] > 0 = up = lower row (the r6 rig's signs)
  s.dc = -Math.round(cl(lk[0]) * L.dx) || 0; s.dr = -Math.round(cl(lk[1]) * L.dy) || 0;
  if (!E.states[s.eyes].iris) s.dc = s.dr = 0;
  return s;
}
export const stateKey = (s) => `${s.brows}|${s.eyes}|${s.mouth}|${s.dc}|${s.dr}`;

/** resolved state -> ROWS x COLS array of material names (null = skin). Port of face32.py compose(). */
export function compose(dname, s) {
  const D = DATA.designs[dname], leg = DATA.legend, g = Array.from({ length: ROWS }, () => new Array(COLS).fill(null));
  const put = (r, c, ch) => { if (ch !== '.' && r >= 0 && r < ROWS && c >= 0 && c < COLS) g[r][c] = leg[ch]; };
  const block = (a, rows) => rows.forEach((row, dr) => { for (let dc = 0; dc < row.length; dc++) put(a[0] + dr, a[1] + dc, row[dc]); });
  for (const b of D.static || []) block(b.anchor, b.rows);
  block(D.brows.anchor, D.brows.states[s.brows]);
  const E = D.eyes, st = E.states[s.eyes], rows = st.rows, a = E.anchor, W = rows[0].length, ap = new Set(E.aperture || 'we');
  for (const mirror of [false, true]) {
    const cells = new Map(), K = (r, c) => r * 64 + c;
    rows.forEach((row, r) => { for (let c = 0; c < W; c++) if (row[c] !== '.') cells.set(K(r, mirror ? W - 1 - c : c), row[c]); });
    const oc = mirror ? COLS - a[1] - W : a[1];
    if (st.iris) {
      const I = E.iris[st.iris], iw = I.rows[0].length, ar = I.at[0], ac = mirror ? W - I.at[1] - iw : I.at[1], vis = new Map();
      I.rows.forEach((row0, r) => { const row = mirror ? [...row0].reverse().join('') : row0;
        for (let c = 0; c < iw; c++) { const rr = ar + r + s.dr, cc = ac + c + s.dc; if (row[c] !== '.' && cc >= 0 && cc < 64 && ap.has(cells.get(K(rr, cc)))) vis.set(K(rr, cc), row[c]); } });
      if (I.glint && vis.size) {   // the catchlight rides with the iris (never mirrored); hidden -> the nearest visible iris cell
        const gr = ar + I.glint[0] + s.dr, gc = ac + I.glint[1] + s.dc; let gk = K(gr, gc);
        if (!vis.has(gk)) { let best = null; for (const k of vis.keys()) { const r = Math.floor(k / 64), c = k % 64, d = Math.abs(r - gr) + Math.abs(c - gc);
          if (!best || d < best[0] || (d === best[0] && (r < best[1] || (r === best[1] && c < best[2])))) best = [d, r, c, k]; } gk = best[3]; }
        vis.set(gk, 'g');
      }
      for (const [k, ch] of vis) cells.set(k, ch);
    }
    for (const [k, ch] of cells) put(a[0] + Math.floor(k / 64), oc + (k % 64), ch);
  }
  block(D.mouth.anchor, D.mouth.states[s.mouth]);
  return g;
}
/**
 * rows of the profile eye mark for an eye state: the grid rows where the eye block's outer columns (image-left block columns
 * 0 .. 3: the lash flick and the eye's outer corner) are painted, so the mark on the head side continues the eye round the
 * corner, sits at the new eye height and closes with a blink.
 */
export function profileRows(dname, eyes) {
  const E = DATA.designs[dname].eyes, rows = E.states[eyes].rows, out = new Set(), dark = new Set(['k', ...(E.aperture || 'we')]);
  rows.forEach((row, r) => { for (let c = 0; c < 4; c++) if (dark.has(row[c])) { out.add(E.anchor[0] + r); break; } });
  return out;
}
const rowOfY = (y) => Math.round((DATA.grid.yTop - y) / VOX - 0.5);   // head-space voxel-centre y -> grid row

/**
 * Bake the rest face (emote 'neutral') into a head being authored in r6 head space: a +x projection decal on the skin for the
 * grid, and the profile eye marks on both sides. (jade_r7.js lifts the decals with the rest of the head.)
 */
export function paintFace32(M, dname = FACEDESIGN) {
  const s = resolve(dname, { emote: 'neutral' }), g = compose(dname, s), pr = profileRows(dname, s.eyes);
  M.decals.push({ kind: 'proj', axis: '+x', parts: ['head'], mats: ['skin'], fn: (y, z, iy, iz) => { const r = ROW0 - iy, c = COLS / 2 - 1 - iz; return r >= 0 && r < ROWS && c >= 0 && c < COLS ? g[r][c] : null; } });
}

/**
 * Profile eye marks of the rest face, painted straight into the voxelized head (M.post, before the tone pass): skin voxels that
 * show a side (+-z) face but NO front face, in the mark's x range, on the rest eye state's profile rows. Front-visible voxels are
 * never touched, so the front view stays exactly the 2D grid. liftRows = the head's lift in fine rows.
 */
export function paintProfile32(G, liftRows = 0, dname = FACEDESIGN) {
  const { nx, ny, nz, occ, mat, matNames, X0, h, J0 } = G, pr = profileRows(dname, resolve(dname, { emote: 'neutral' }).eyes), skin = matNames.indexOf('skin');
  let lash = matNames.indexOf('lash'); if (lash < 0) { matNames.push('lash'); lash = matNames.length - 1; } const sxy = nx * ny, Z0 = G.Z0;
  for (let k = 1; k < nz - 1; k++) for (let j = 0; j < ny; j++) { if (!pr.has(ROW0 + liftRows - (j + J0))) continue;
    for (let i = 0; i < nx - 1; i++) { const n = i + nx * (j + ny * k); if (!occ[n] || mat[n] !== skin || !occ[n + 1]) continue; const x = X0 + (i + 0.5) * h; if (x < PROF_X[0] || x >= PROF_X[1]) continue;
      const z = Z0 + (k + 0.5) * h; if (Math.abs(z) < 5.0 || occ[n + (z > 0 ? sxy : -sxy)]) continue; mat[n] = lash; } }
}
const linHex = (h) => [1, 3, 5].map((i) => { const c = parseInt(h.slice(i, i + 2), 16) / 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); });   // = voxel.js SRGB2LIN
/**
 * r7 face rig: every exposed voxel face of the head's front-most face voxel in each grid cell of PLATE_ROWS x all columns
 * (front faces AND the side / top faces of the voxels on the rounded cheek corner, so a state wraps the corner as one piece), plus
 * the profile-mark voxels on the head sides, become the per-figure 'faceplate' mesh. Same shape as the r6 faceRig result (voxfig
 * buildFigure consumes it unchanged): mats(st) -> the material of every used voxel-face block; recolouring keeps each vertex's
 * baked jitter / AO factor. liftRows = the head's lift in fine lattice rows (jade_r7 LIFT * RES).
 */
export function faceRig32(m, palette, liftRows = 0, dname = FACEDESIGN) {
  const FB = faceBlocks(m), mats0 = new Set(Object.keys(facePalette(dname)));
  const vox = (b) => { const li = [FB.li[b * 3], FB.li[b * 3 + 1], FB.li[b * 3 + 2]]; const v = voxelAt(m, ...li); v.gi = li[0] + m.crop[0] + m.G.I0; v.gj = li[1] + m.crop[1] + m.G.J0; v.gk = li[2] + m.crop[2] + m.G.K0; return v; };
  const K = (r, c) => r * 64 + c, row0 = ROW0 + liftRows;
  // 1. the front-most face voxel of every grid cell (it must show a +x face)
  const front = new Map();
  for (let b = 0; b < FB.n; b++) { if (FB.ax[b] !== 0 || FB.sg[b] < 0) continue; const v = vox(b); if (!mats0.has(v.mat) || v.x < 4.0) continue;
    const r = row0 - v.gj, c = COLS / 2 - 1 - v.gk; if (r < PLATE_ROWS[0] || r > PLATE_ROWS[1] || c < 0 || c >= COLS) continue;
    const o = front.get(K(r, c)); if (!o || v.gi > o.gi) front.set(K(r, c), { r, c, gi: v.gi, n: v.n, mat: v.mat }); }
  const byVoxel = new Map([...front.values()].map((o) => [o.n, o]));
  // 2. the profile-mark voxels: side-facing skin / lash voxels in the mark's x range, over the rows any eye state's mark can use
  const E = DATA.designs[dname].eyes, pr = { a: ROWS, b: 0 }; for (const n of Object.keys(E.states)) for (const r of profileRows(dname, n)) { pr.a = Math.min(pr.a, r); pr.b = Math.max(pr.b, r); }
  const prof = new Map(), frontFaced = new Set(); for (let b = 0; b < FB.n; b++) if (FB.ax[b] === 0 && FB.sg[b] > 0) frontFaced.add(vox(b).n);
  for (let b = 0; b < FB.n; b++) { if (FB.ax[b] !== 2) continue; const v = vox(b); if (frontFaced.has(v.n) || (v.mat !== 'skin' && v.mat !== 'lash') || v.x < PROF_X[0] || v.x >= PROF_X[1] || FB.sg[b] * v.z <= 0 || Math.abs(v.z) < 5.0) continue;
    const r = row0 - v.gj; if (r < pr.a || r > pr.b) continue; prof.set(v.n, { r, c: -1, n: v.n, mat: v.mat, prof: v.z > 0 ? 1 : -1 }); }
  // 3. all exposed faces of those voxels (not the back faces)
  const used = [];
  for (let b = 0; b < FB.n; b++) { if (FB.ax[b] === 0 && FB.sg[b] < 0) continue; const v = vox(b); const o = byVoxel.get(v.n) || prof.get(v.n); if (o) used.push({ b, r: o.r, c: o.c, mat: o.mat, prof: o.prof || 0 }); }
  // faceplate geometry: the used blocks' 8 vertices each, triangles re-indexed; the head index without them (as the r6 rig)
  const src = m.geo, idx = src.index.array, sel = new Int32Array(FB.n).fill(-1); used.forEach((c, q) => { sel[c.b] = q; });
  const g = new THREE.BufferGeometry(), nU = used.length;
  for (const [k, a] of Object.entries(src.attributes)) { const w = a.itemSize, arr = new a.array.constructor(nU * 8 * w); used.forEach((c, q) => arr.set(a.array.subarray(c.b * 8 * w, (c.b + 1) * 8 * w), q * 8 * w)); g.setAttribute(k, new THREE.BufferAttribute(arr, w, a.normalized)); }
  const fi = [], hi = []; for (let t = 0; t < idx.length; t += 3) { const b = Math.floor(idx[t] / 8), q = sel[b]; if (q < 0) { hi.push(idx[t], idx[t + 1], idx[t + 2]); continue; } for (let e = 0; e < 3; e++) fi.push(q * 8 + idx[t + e] - b * 8); }
  g.setIndex(fi); g.computeBoundingBox(); g.computeBoundingSphere();
  const col0 = g.attributes.color.array.slice(), lin = Object.fromEntries(Object.keys(palette).map((k) => [k, linHex(palette[k])]));
  const fac = new Float32Array(nU * 8); used.forEach((c, q) => { const L0 = lin[c.mat], mx = Math.max(...L0) || 1; for (let v = 0; v < 8; v++) { const o = (q * 8 + v) * 3; fac[q * 8 + v] = Math.max(col0[o], col0[o + 1], col0[o + 2]) / mx; } });
  const cache = new Map();
  /** desired material per used block for a state (cached per resolved state) */
  function mats(st = {}) {
    const s = resolve(dname, FACEEMOTE ? { emote: FACEEMOTE, look: st.look } : st), key = stateKey(s); let out = cache.get(key); if (out) return out;
    const grid = compose(dname, s), pr2 = profileRows(dname, s.eyes);
    out = used.map((c) => c.prof ? (pr2.has(c.r) ? 'lash' : 'skin') : (grid[c.r][c.c] || 'skin'));
    if (cache.size > 400) cache.clear(); cache.set(key, out); return out;
  }
  const D = DATA.designs[dname];
  return { geo: g, head: new Uint32Array(hi), fp: sel, used: used.map((c) => ({ r: c.r, c: c.c, mat: c.mat, prof: c.prof })), col0, fac, lin, mats, eyes: 2, face32: true, design: dname, force: FACEEMOTE,
    cells: front.size, profCells: prof.size, resolve: (st) => resolve(dname, st), compose: (st) => compose(dname, resolve(dname, st)),
    emotes: Object.keys(DATA.emotes), states: { brows: Object.keys(D.brows.states), eyes: Object.keys(D.eyes.states), mouth: Object.keys(D.mouth.states) }, visemes: Object.keys(DATA.visemes || { rest: 1 }) };
}
