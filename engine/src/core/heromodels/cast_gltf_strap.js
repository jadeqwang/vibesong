// (strap_fix, 2026-11-27) ?strap=v2 (render.js --strap v2): guitar strap that lies ON the CPU-skinned body surface.
// The old strap (cast_gltf_guitar.js strap()) is a Catmull-Rom through guide points built from joints (shoulder = joint + 7 cm up, chest/back
// from the clip's 97th-percentile torso depth + 2 cm): it floated 2-6 cm over the shoulder and ran inside the back. This one:
//   surface    torso + shoulder vertices of every body mesh (dominant bone Hips/Spine*/Neck/*Shoulder/LeftArm, 8 mm voxel-deduped in bind
//              space), skinned on the CPU each pose (positions + normals, linear blend like three's shader); signed distance = 1/d-weighted
//              plane distance to the 4 nearest skinned vertices (hash grid 2.5 cm)
//   path       guide points cast onto the outer surface (shoulder top from above, chest from the front, back from behind, right flank from the
//              side) -> resampled -> relaxed as a taut string (Laplacian shortening) with collision push-out to OFF (4 mm) above the skin, the
//              shoulder crossing kept in its sagittal plane (mid trapezius) so it cannot slide off; free spans (button -> chest, flank -> end
//              pin) come out straight
//   ribbon     3 vertices across (edges pushed out of the skin too), 4.5 cm wide, oriented by the smoothed surface normal
// strapQA(H): signed gap of every ribbon vertex (old or new strap) -> H.strapQA for the dumper (tools/gltf_cast/dump_gltf.mjs) / guitar_qa.py
import * as THREE from 'three';

export const STRAP_V = (() => { try { return new URLSearchParams(globalThis.location?.search || '').get('strap'); } catch (e) { return null; } })();
const STRAP_COL = 0x9a7a52;
const SH_LERP = 0.4;   // shoulder crossing between the clavicle joint (0) and the shoulder joint (1): mid trapezius, clear of the deltoid
const PHI_B = 165;
const EXIT_DPSI = 0.35;
const EDGE_MAX = 0.03;   // (mc_wings strap C) max conforming move of a ribbon edge vertex out of the skin   // (mc_wings strap C) back helix ends this far (rad) before the end pin's azimuth round the torso   // shoulder arc ends this far round (deg; 180 = horizontal backwards)
// signed plane distance is only trusted near the skin: farther out the nearest samples can be the inside of a loose shirt hem
// (normals facing the body) and the sign flips; a strap that really enters the body crosses the NEAR band first (samples ~2 cm apart)
const NEAR = 0.03;
const OFF = 0.004, HALFW = 0.0225, NS = 64, ITER = 24, CELL = 0.025, VOX = 0.006;
const CORE_BONES = new Set(['Hips', 'Spine', 'Spine1', 'Spine2']);   // (mc_wings strap C) back helix casts on these only
const SURF_BONES = new Set(['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'LeftShoulder', 'RightShoulder']);   // not the arms: a raised fretting arm beside the front span twisted the ribbon; the arm may cover the strap, as on a real player
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const wpos = (o, out = V3()) => out.setFromMatrixPosition(o.matrixWorld);

// ---------------------------------------------------------------- surface samples (once)
// The voxel-remeshed bodies are decimated unevenly (Max's back: triangles of several cm, few vertices), so the surface is sampled on the
// TRIANGLES: every torso-region vertex (deduped on a VOX grid) + area-uniform barycentric points (one per VOX^2); skinned through their
// triangle's three vertices.
function setupSurf(H) {
  const S = { meshes: [], n: 0 }; let seed = 4242; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  H.model.traverse((m) => { if (!m.isSkinnedMesh || String(m.name).startsWith('hair_hatless')) return;
    const g = m.geometry, P = g.attributes.position, N = g.attributes.normal, SI = g.attributes.skinIndex, SW = g.attributes.skinWeight; if (!N) return;
    const nv = P.count, inSet = new Uint8Array(nv);
    for (let v = 0; v < nv; v++) { let best = 0, bw = -1; for (let k = 0; k < 4; k++) { const w = SW.getComponent(v, k); if (w > bw) { bw = w; best = SI.getComponent(v, k); } }
      const bn_ = m.skeleton.bones[best].name; inSet[v] = SURF_BONES.has(bn_) ? (CORE_BONES.has(bn_) ? 2 : 1) : 0; }
    const I = g.index ? g.index.array : Array.from({ length: nv }, (_, i) => i);
    const loc = new Int32Array(nv).fill(-1), vi = []; const L = (v) => (loc[v] < 0 ? (loc[v] = vi.push(v) - 1) : loc[v]);
    const smp = [], bw = [], cf = []; const seen = new Set(); const a = V3(), b = V3(), c = V3();
    for (let f = 0; f + 2 < I.length; f += 3) { const v0 = I[f], v1 = I[f + 1], v2 = I[f + 2]; if (!(inSet[v0] && inSet[v1] && inSet[v2])) continue;
      const l0 = L(v0), l1 = L(v1), l2 = L(v2);
      const core = inSet[v0] === 2 && inSet[v1] === 2 && inSet[v2] === 2 ? 1 : 0;
      for (const [v, l] of [[v0, l0], [v1, l1], [v2, l2]]) { const key = Math.round(P.getX(v) / VOX) + ',' + Math.round(P.getY(v) / VOX) + ',' + Math.round(P.getZ(v) / VOX);
        if (!seen.has(key)) { seen.add(key); smp.push(l, l, l); bw.push(1, 0, 0); cf.push(core); } }
      a.fromBufferAttribute(P, v0); b.fromBufferAttribute(P, v1).sub(a); c.fromBufferAttribute(P, v2).sub(a); const area = 0.5 * b.cross(c).length();
      let ns = area / (VOX * VOX); ns = Math.floor(ns) + (rnd() < ns - Math.floor(ns) ? 1 : 0);
      for (let k = 0; k < ns; k++) { let u = rnd(), w = rnd(); if (u + w > 1) { u = 1 - u; w = 1 - w; } smp.push(l0, l1, l2); bw.push(1 - u - w, u, w); cf.push(core); } }
    if (!vi.length) return;
    const k = vi.length, bp = new Float32Array(k * 3), bn = new Float32Array(k * 3), si = new Uint16Array(k * 4), sw = new Float32Array(k * 4);
    vi.forEach((v, i) => { bp[i * 3] = P.getX(v); bp[i * 3 + 1] = P.getY(v); bp[i * 3 + 2] = P.getZ(v); bn[i * 3] = N.getX(v); bn[i * 3 + 1] = N.getY(v); bn[i * 3 + 2] = N.getZ(v);
      for (let j = 0; j < 4; j++) { si[i * 4 + j] = SI.getComponent(v, j); sw[i * 4 + j] = SW.getComponent(v, j); } });
    const ns = smp.length / 3; S.meshes.push({ m, k, bp, bn, si, sw, vi, smp: Int32Array.from(smp), bw: Float32Array.from(bw), cf: Uint8Array.from(cf), ns, vp: new Float32Array(k * 3), vn: new Float32Array(k * 3) }); S.n += ns; });
  S.pos = new Float32Array(S.n * 3); S.nrm = new Float32Array(S.n * 3); S.core = new Uint8Array(S.n); { let o = 0; for (const M of S.meshes) { S.core.set(M.cf, o); o += M.ns; } }
  console.log(`[engine] [gltf cast] ${H.id} strap surface: ${S.n} samples on ${S.meshes.reduce((x, M) => x + M.k, 0)} skinned vertices`);
  return S;
}
// CPU skinning (linear blend, as three's shader) into the current matrixWorld frame (hero metre frame while posing) + samples + hash grid
function skinSurf(H) {
  const S = H.strapSurf ||= setupSurf(H); const A = new THREE.Matrix4(), e = new Float32Array(16); let o = 0;
  for (const M of S.meshes) { const { m, k, bp, bn, si, sw, vp, vn, smp, bw, ns } = M; const bones = m.skeleton.bones, inv = m.skeleton.boneInverses; const nb = bones.length;
    const pre = new THREE.Matrix4().copy(m.matrixWorld).multiply(m.bindMatrixInverse); const BM = new Float32Array(nb * 16);
    for (let b = 0; b < nb; b++) { A.copy(pre).multiply(bones[b].matrixWorld).multiply(inv[b]).multiply(m.bindMatrix); BM.set(A.elements, b * 16); }
    for (let i = 0; i < k; i++) { e.fill(0);
      for (let j = 0; j < 4; j++) { const w = sw[i * 4 + j]; if (w <= 0) continue; const b = si[i * 4 + j] * 16; for (let q = 0; q < 16; q++) e[q] += w * BM[b + q]; }
      const x = bp[i * 3], y = bp[i * 3 + 1], z = bp[i * 3 + 2], nx = bn[i * 3], ny = bn[i * 3 + 1], nz = bn[i * 3 + 2];
      vp[i * 3] = e[0] * x + e[4] * y + e[8] * z + e[12]; vp[i * 3 + 1] = e[1] * x + e[5] * y + e[9] * z + e[13]; vp[i * 3 + 2] = e[2] * x + e[6] * y + e[10] * z + e[14];
      vn[i * 3] = e[0] * nx + e[4] * ny + e[8] * nz; vn[i * 3 + 1] = e[1] * nx + e[5] * ny + e[9] * nz; vn[i * 3 + 2] = e[2] * nx + e[6] * ny + e[10] * nz; }
    for (let s = 0; s < ns; s++) { let px = 0, py = 0, pz = 0, qx = 0, qy = 0, qz = 0;
      for (let j = 0; j < 3; j++) { const w = bw[s * 3 + j]; if (!w) continue; const v = smp[s * 3 + j] * 3; px += w * vp[v]; py += w * vp[v + 1]; pz += w * vp[v + 2]; qx += w * vn[v]; qy += w * vn[v + 1]; qz += w * vn[v + 2]; }
      const l = Math.hypot(qx, qy, qz) || 1; S.pos[o * 3] = px; S.pos[o * 3 + 1] = py; S.pos[o * 3 + 2] = pz; S.nrm[o * 3] = qx / l; S.nrm[o * 3 + 1] = qy / l; S.nrm[o * 3 + 2] = qz / l; o++; } }
  const grid = new Map(); for (let i = 0; i < S.n; i++) { const key = cellKey(S.pos[i * 3], S.pos[i * 3 + 1], S.pos[i * 3 + 2]); let L = grid.get(key); if (!L) grid.set(key, (L = [])); L.push(i); }
  S.grid = grid; return S;
}
const cellKey = (x, y, z) => Math.floor(x / CELL) + ',' + Math.floor(y / CELL) + ',' + Math.floor(z / CELL);
/** signed distance of p to the skinned surface (+ outside) and the local normal; brute force when nothing is within ~1.5 cells */
function sdf(S, p, out = { d: 0, n: V3(), dist: 0 }) {
  const best = [[1e9, -1], [1e9, -1], [1e9, -1], [1e9, -1]];
  const consider = (i) => { const dx = p.x - S.pos[i * 3], dy = p.y - S.pos[i * 3 + 1], dz = p.z - S.pos[i * 3 + 2]; const d2 = dx * dx + dy * dy + dz * dz;
    if (d2 < best[3][0]) { best[3] = [d2, i]; best.sort((a, b) => a[0] - b[0]); } };
  const cx = Math.floor(p.x / CELL), cy = Math.floor(p.y / CELL), cz = Math.floor(p.z / CELL);
  for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (let c = -1; c <= 1; c++) { const L = S.grid.get((cx + a) + ',' + (cy + b) + ',' + (cz + c)); if (L) for (const i of L) consider(i); }
  if (best[3][1] < 0 || best[0][0] > CELL * CELL) for (let i = 0; i < S.n; i++) consider(i);
  let ws = 0, d = 0; out.n.set(0, 0, 0);
  for (const [d2, i] of best) { if (i < 0) continue; const w = 1 / (Math.sqrt(d2) + 1e-3); ws += w;
    const nx = S.nrm[i * 3], ny = S.nrm[i * 3 + 1], nz = S.nrm[i * 3 + 2];
    d += w * ((p.x - S.pos[i * 3]) * nx + (p.y - S.pos[i * 3 + 1]) * ny + (p.z - S.pos[i * 3 + 2]) * nz); out.n.x += w * nx; out.n.y += w * ny; out.n.z += w * nz; }
  out.d = d / ws; out.n.normalize(); out.dist = Math.sqrt(best[0][0]); return out;
}
/** outermost surface point along direction dir on the line p + s*dir, s in [smin, smax]: (mc_wings strap C) a CONTINUOUS envelope
 *  max_i (s_i - e_i^2 / 2Rb) over samples within 2.5 r of the line (a ball of radius Rb rolled along the ray), returned ON the ray + OFF.
 *  The old version returned the single outermost sample itself (lateral jumps of up to r and a discrete winner each frame: strap flutter). */
function castOuter(S, p, dir, r = 0.012, smin = -1e9, smax = 1e9, coreOnly = false) {
  const Rb = 1.5 * r, rr = 6.25 * r * r; let bs = -1e9;
  for (let i = 0; i < S.n; i++) { if (coreOnly && !S.core[i]) continue; const dx = S.pos[i * 3] - p.x, dy = S.pos[i * 3 + 1] - p.y, dz = S.pos[i * 3 + 2] - p.z; const s = dx * dir.x + dy * dir.y + dz * dir.z;
    if (s < smin || s > smax) continue;
    const ex = dx - s * dir.x, ey = dy - s * dir.y, ez = dz - s * dir.z; const e2 = ex * ex + ey * ey + ez * ez; if (e2 > rr) continue;
    const v = s - e2 / (2 * Rb); if (v > bs) bs = v; }
  if (bs < -1e8) return r < 0.05 ? castOuter(S, p, dir, r * 2, smin, smax, coreOnly) : p.clone();
  return p.clone().addScaledVector(dir, bs + OFF);
}
function resample(pts, n) {
  const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + pts[i].distanceTo(pts[i - 1])); const out = [];
  for (let k = 0; k < n; k++) { const s = L[L.length - 1] * k / (n - 1); let i = 1; while (i < L.length - 1 && L[i] < s) i++;
    const u = (s - L[i - 1]) / Math.max(L[i] - L[i - 1], 1e-9); out.push(pts[i - 1].clone().lerp(pts[i], Math.min(1, Math.max(0, u)))); }
  return out;
}

// ---------------------------------------------------------------- the strap
export function strap2(H, T) {
  if (!H.gpts.strap_top || !H.gpts.strap_bottom) return;
  const S = skinSurf(H); const Ti = T.clone().invert();
  const X = V3().setFromMatrixColumn(T, 0), Y = V3().setFromMatrixColumn(T, 1), Zf = V3().setFromMatrixColumn(T, 2);
  const toT = (p) => p.clone().applyMatrix4(Ti), fromT = (x, y, z) => V3(x, y, z).applyMatrix4(T);
  // path by construction on the outer surface (robust: a free taut-string solve tunnels through the body at coarse resolution):
  //  (b) over the shoulder: rays in the sagittal plane x = xs from a centre under the shoulder, front (phi 0) -> top (90) -> back (PHI_B)
  //  (c) across the back: helix on the torso (rays from the vertical torso axis), azimuth from the shoulder's back end round the right
  //      flank, height falling linearly = the unrolled straight line (geodesic of the cylinder)
  //  (a)/(d) free spans: the strap leaves the body at the tangent point (first ray whose surface point sees the strap button) and runs
  //      straight to the button / end pin
  const A = wpos(H.gpts.strap_top), Bp = wpos(H.gpts.strap_bottom);
  const shT = toT(wpos(H.B.LeftShoulder).lerp(wpos(H.B.LeftArm), SH_LERP)), s1T = toT(wpos(H.B.Spine1)), spT = toT(wpos(H.B.Spine)), s2T = toT(wpos(H.B.Spine2));
  const xs = shT.x, BpT = toT(Bp); void s2T;
  const fz = toT(castOuter(S, fromT(0, s1T.y, 0), Zf)).z, bz = toT(castOuter(S, fromT(0, s1T.y, 0), Zf.clone().negate())).z, zc = (fz + bz) / 2;
  const sees = (sp, d, tgt) => tgt.clone().sub(sp).dot(d) >= 0;
  // (b) shoulder arc, centre 12 cm under the shoulder line
  const C = fromT(xs, shT.y - 0.12, zc); const arc = [];
  for (let k = 0; k <= 36; k++) { const ph = (-40 + (PHI_B + 40) * k / 36) * Math.PI / 180;
    const d = Y.clone().multiplyScalar(Math.sin(ph)).addScaledVector(Zf, Math.cos(ph)).normalize(); arc.push({ ph, d, s: castOuter(S, C, d, 0.012, 0, 0.22) }); }
  let i0 = arc.findIndex((a) => a.ph >= Math.PI / 2); while (i0 > 0 && !sees(arc[i0].s, arc[i0].d, A)) i0--;   // front tangent point
  // (mc_wings strap C) continuous tangent point: interpolate between the last arc sample that sees the button and the next one
  const gs = (a, tgt) => tgt.clone().sub(a.s).dot(a.d); let front = null;
  if (i0 + 1 < arc.length && gs(arc[i0], A) >= 0 && gs(arc[i0 + 1], A) < 0) { const g0 = gs(arc[i0], A), g1 = gs(arc[i0 + 1], A); front = arc[i0].s.clone().lerp(arc[i0 + 1].s, g0 / (g0 - g1)); }
  // (c) back helix from the arc's back end, round the right flank (x -) to the end pin's side
  const last = toT(arc[arc.length - 1].s), y0 = last.y, yE = Math.max(BpT.y + 0.04, spT.y - 0.10);
  const psi0 = Math.atan2(last.x, -(last.z - zc)), psi1 = -Math.PI * 0.75; const hel = [];
  // (mc_wings strap C) the helix ends at a fixed azimuth before the end pin's (continuous in the pose), then a straight span to the pin.
  // The old exit = first helix sample that 'sees' the pin: near the flank that test grazes, so the exit (and 10-16 cm of strap) jumped
  // between frames -> Max's strap flapped behind him. Fixed sample count, y profile unchanged (function of the azimuth).
  const psiB = Math.atan2(BpT.x, -(BpT.z - zc)); const psiE = Math.min(psi0, Math.max(psi1, psiB + EXIT_DPSI));
  for (let k = 1; k <= 40; k++) { const ps = psi0 + (psiE - psi0) * k / 40, u = (ps - psi0) / (psi1 - psi0), y = y0 + (yE - y0) * Math.min(1, u * 1.25);
    const d = X.clone().multiplyScalar(Math.sin(ps)).addScaledVector(Zf, -Math.cos(ps)).normalize(); const s = castOuter(S, fromT(0, y, zc), d, 0.012, 0, 0.30);
    hel.push({ d, s, u }); }
  const helPts = hel.map((h) => h.s);
  const pts = [A, ...(front ? [front, ...arc.slice(i0 + 1).map((a) => a.s)] : arc.slice(i0).map((a) => a.s)), ...helPts, Bp];
  H.strapDbg = { psiB, psiE, psi0, y0, yE, Tm: Array.from(T.elements), R0: null, zc, fz, bz, shT: shT.toArray(), C: toT(C).toArray(), i0, arc: arc.map((a) => toT(a.s).toArray().map((v) => +v.toFixed(3))), hel: hel.map((h) => toT(h.s).toArray().map((v) => +v.toFixed(3))), A: toT(A).toArray(), Bp: BpT.toArray() };
  let R = resample(pts, NS);
  // (mc_wings strap C) only the body-contact part (front tangent point .. back exit point) is pushed out of the skin; the free spans to
  // the button and the end pin stay straight (taut). Pushing the free span out of the loose shirt hem (signed distance flips sign there)
  // kinked it by up to 16 cm between frames: Max's strap 'flapped' behind him.
  const cum = [0]; for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + pts[i].distanceTo(pts[i - 1]));
  const f0 = (cum[1] - 0.02) / cum[cum.length - 1], f1 = (cum[cum.length - 2] + 0.02) / cum[cum.length - 1];
  const onBody = (i) => { const f = i / (NS - 1); return f >= f0 && f <= f1; };
  // light settle: smoothing (keeps the shoulder crossing in its plane) + push-out
  let ish = 1; const shTop = arc[18].s; for (let i = 1; i < NS - 1; i++) if (R[i].distanceToSquared(shTop) < R[ish].distanceToSquared(shTop)) ish = i;
  const plane = { n: X.clone(), c: X.dot(shTop) }; const q = { d: 0, n: V3(), dist: 0 }; const tmp = V3();
  for (let it = 0; it < ITER; it++) {
    for (let i = 1; i < NS - 1; i++) { tmp.copy(R[i - 1]).add(R[i + 1]).multiplyScalar(0.5); R[i].lerp(tmp, 0.35); }
    R[ish].addScaledVector(plane.n, plane.c - plane.n.dot(R[ish]));
    for (let i = 1; i < NS - 1; i++) { if (!onBody(i)) continue; sdf(S, R[i], q); if (q.d < OFF && q.dist < NEAR) R[i].addScaledVector(q.n, OFF - q.d); }
  }
  H.strapDbg.R0 = R.map((p) => toT(p).toArray().map((v) => +v.toFixed(4)));
  R = resample(R, NS); for (let it = 0; it < 4; it++) { for (let i = 1; i < NS - 1; i++) { if (!onBody(i)) continue; sdf(S, R[i], q); if (q.d < OFF && q.dist < NEAR) R[i].addScaledVector(q.n, OFF - q.d); } }
  H.strapDbg.R1 = R.map((p) => toT(p).toArray().map((v) => +v.toFixed(4)));
  // normals: surface normal near the skin, radial from the spine axis in free air; smoothed along the strap
  const ax0 = V3().setFromMatrixPosition(T); const Nn = [];
  for (let i = 0; i < NS; i++) { sdf(S, R[i], q); const rad = R[i].clone().sub(ax0); rad.addScaledVector(Y, -rad.dot(Y)).normalize();
    const w = Math.min(1, Math.max(0, (q.dist - 0.02) / 0.04)); Nn.push(q.n.clone().lerp(rad, w).normalize()); }
  for (let pass = 0; pass < 3; pass++) for (let i = 1; i < NS - 1; i++) Nn[i] = Nn[i - 1].clone().add(Nn[i]).add(Nn[i]).add(Nn[i + 1]).normalize();
  // ribbon (3 across), kept flat: a row whose edge would enter the skin (concave spine groove, arm beside the strap) is lifted as a whole
  // along its normal, the lifts dilated + blurred along the strap (a stiff strap bridges, it does not zigzag)
  ensureGeo(H);
  const ni = new THREE.Matrix4().copy(H.node.matrixWorld).invert(); const nn = new THREE.Matrix3().getNormalMatrix(ni);
  const pos = H.strap.geometry.attributes.position, nrm = H.strap.geometry.attributes.normal;
  const rows = [], nr = [];
  for (let i = 0; i < NS; i++) { const tg = R[Math.min(i + 1, NS - 1)].clone().sub(R[Math.max(i - 1, 0)]).normalize();
    const n = Nn[i].clone().addScaledVector(tg, -Nn[i].dot(tg)).normalize(); const sd = tg.clone().cross(n).normalize().multiplyScalar(HALFW);
    rows.push([R[i].clone().sub(sd), R[i].clone(), R[i].clone().add(sd)]); nr.push(n); }
  // (mc_wings strap C) the soft strap CONFORMS across its width: an edge vertex inside the skin moves out along the local surface normal
  // (displacements blurred along the strap), the centre row stays where the path put it. The old version lifted whole rows (2 stacked
  // passes, up to 9 cm at Max's right-back flank fold) and the lift jumped between frames -> the strap 'flapped'.
  const disp = rows.map(() => [V3(), V3(), V3()]);
  for (let i = 1; i < NS - 1; i++) { if (!onBody(i)) continue;
    for (const j of [0, 2]) { const p = rows[i][j]; sdf(S, p, q); if (q.d < 0.5 * OFF && q.dist < NEAR) disp[i][j].copy(q.n).multiplyScalar(Math.min(EDGE_MAX, 0.5 * OFF - q.d)); } }
  for (let i = 1; i < NS - 1; i++) for (const j of [0, 2]) { const acc = V3(); let c = 0;
    for (let k = -2; k <= 2; k++) { const i2 = i + k; if (i2 < 1 || i2 > NS - 2) continue; acc.add(disp[i2][j]); c++; }
    acc.multiplyScalar(1 / c); if (acc.lengthSq() < disp[i][j].lengthSq()) acc.copy(disp[i][j]); rows[i][j].add(acc); }
  for (let i = 0; i < NS; i++) { const on = nr[i].clone().applyMatrix3(nn).normalize();
    for (let j = 0; j < 3; j++) { rows[i][j].clone().applyMatrix4(ni).toArray(pos.array, (i * 3 + j) * 3); on.toArray(nrm.array, (i * 3 + j) * 3); } }
  pos.needsUpdate = nrm.needsUpdate = true; H.strap.geometry.computeBoundingSphere();
  H.strapRows = 3;
}
function ensureGeo(H) {
  if (H.strap.userData.v2) return;
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(NS * 3 * 3), 3)); geo.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(NS * 3 * 3), 3));
  const idx = []; for (let i = 0; i < NS - 1; i++) for (let j = 0; j < 2; j++) { const a = i * 3 + j, b = a + 1, c = a + 3, d = a + 4; idx.push(a, b, c, b, d, c); } geo.setIndex(idx);
  H.strap.geometry.dispose(); H.strap.geometry = geo; H.strap.userData.v2 = true;
  // reference photos (inputs/rna_band*.png): both play on light tan straps; the old dark brown one also vanished on Charlie's black T-shirt
  H.strap.material = H.mkMat({ color: new THREE.Color(STRAP_COL), map: null }, { side: THREE.DoubleSide });
  if (/strapdbg/.test(globalThis.location?.search || '')) { H.strap.material.depthTest = false; H.strap.renderOrder = 999; }   // debug: strap through everything
}

/** QA: signed gap (m) of every ribbon vertex of the current strap (old 2-across or new 3-across) vs the skinned surface -> H.strapQA
 *  { rows, gap: Float32Array (per vertex, row-major along the strap) }; positions = the strap geometry (hero node local) */
export function strapQA(H) {
  if (!H.strap) return null; const S = skinSurf(H); const pos = H.strap.geometry.attributes.position; const M = H.node.matrixWorld;
  const rows = H.strap.userData.v2 ? 3 : 2; const gap = new Float32Array(pos.count); const q = { d: 0, n: V3(), dist: 0 }; const p = V3();
  for (let i = 0; i < pos.count; i++) { p.fromBufferAttribute(pos, i).applyMatrix4(M); sdf(S, p, q); gap[i] = q.dist < NEAR ? q.d : q.dist; }
  H.strapQA = { rows, gap }; return H.strapQA;
}
