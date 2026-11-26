// models_r7 design kit (2026-11-23): shape helpers for the redesigned heroes (FIGDESIGN 'r7') + the tone pass that gives every
// material a small ramp (shade2 / shade / base / light / light2) placed BY FORM (cavities and undersides darker, top-lit and convex
// surfaces lighter), the way the PixelLab sprites shade cloth. Nothing here runs for FIGDESIGN 'r6'.
// Conventions as sdf.js: design units, the hero faces +x, y up, +z = the hero's right. A primitive = { f(x, y, z) -> signed
// distance-ish (<= 0 inside), bb: [x0, y0, z0, x1, y1, z1] }.

export const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const lerp = (a, b, t) => a + (b - a) * t;
export const gauss = (d, w) => Math.exp(-(d * d) / (w * w));

/**
 * Lathe: a vertical solid whose cross-section is a superellipse (exponent n) that changes with height. keys = rows
 * [y, cx, cz, rx, rz] sorted by y (smoothstep between rows, so every key is a soft bulge / waist); ends rounded by rad.
 */
export function lathe(keys, n = 2.3, rad = 1.5) {
  const K = keys.length, y0 = keys[0][0], y1 = keys[K - 1][0]; let cx = 0, cz = 0, rx = 1, rz = 1;
  const at = (y) => { let i = 0; while (i < K - 2 && y > keys[i + 1][0]) i++; const a = keys[i], b = keys[i + 1]; const t = smooth(a[0], b[0], y);
    cx = a[1] + (b[1] - a[1]) * t; cz = a[2] + (b[2] - a[2]) * t; rx = a[3] + (b[3] - a[3]) * t; rz = a[4] + (b[4] - a[4]) * t; };
  let bx0 = 1e9, bz0 = 1e9, bx1 = -1e9, bz1 = -1e9; for (const k of keys) { bx0 = Math.min(bx0, k[1] - k[3]); bx1 = Math.max(bx1, k[1] + k[3]); bz0 = Math.min(bz0, k[2] - k[4]); bz1 = Math.max(bz1, k[2] + k[4]); }
  return { f: (px, py, pz) => { at(clamp(py, y0, y1));
    const q = Math.pow(Math.pow(Math.abs((px - cx) / rx), n) + Math.pow(Math.abs((pz - cz) / rz), n), 1 / n);
    const dxz = (q - 1) * Math.min(rx, rz) + rad, dy = Math.max(y0 - py, py - y1) + rad;
    return Math.hypot(Math.max(dxz, 0), Math.max(dy, 0)) + Math.min(Math.max(dxz, dy), 0) - rad; },
  bb: [bx0, y0, bz0, bx1, y1, bz1],
  /** cross-section at height y: [cx, cz, rx, rz] */
  sec: (y) => { at(clamp(y, y0, y1)); return [cx, cz, rx, rz]; } };
}
/** round tube along a polyline: pts = [[x, y, z, r], ...] (radius interpolated along each segment) */
export function tube(pts) {
  let b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (const p of pts) for (let i = 0; i < 3; i++) { b[i] = Math.min(b[i], p[i] - p[3]); b[i + 3] = Math.max(b[i + 3], p[i] + p[3]); }
  const S = []; for (let i = 0; i + 1 < pts.length; i++) { const a = pts[i], c = pts[i + 1]; const dx = c[0] - a[0], dy = c[1] - a[1], dz = c[2] - a[2]; S.push([a[0], a[1], a[2], dx, dy, dz, dx * dx + dy * dy + dz * dz || 1e-9, a[3], c[3] - a[3]]); }
  return { f: (x, y, z) => { let d = 1e9; for (const s of S) { const px = x - s[0], py = y - s[1], pz = z - s[2]; const t = clamp((px * s[3] + py * s[4] + pz * s[5]) / s[6], 0, 1);
    const ex = px - s[3] * t, ey = py - s[4] * t, ez = pz - s[5] * t; const q = Math.sqrt(ex * ex + ey * ey + ez * ez) - (s[7] + s[8] * t); if (q < d) d = q; } return d; }, bb: b };
}
/**
 * flat lock / strap along a polyline: pts = [[x, y, z, w, t], ...] with half-width w and half-thickness t; N = the thin axis
 * (unit-ish vector; the lock is t thick along N and w wide across it)
 */
export function ribbon(pts, N) {
  const L = Math.hypot(N[0], N[1], N[2]) || 1, nx = N[0] / L, ny = N[1] / L, nz = N[2] / L;
  let b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (const p of pts) { const r = Math.max(p[3], p[4]); for (let i = 0; i < 3; i++) { b[i] = Math.min(b[i], p[i] - r); b[i + 3] = Math.max(b[i + 3], p[i] + r); } }
  const S = []; for (let i = 0; i + 1 < pts.length; i++) { const a = pts[i], c = pts[i + 1]; const dx = c[0] - a[0], dy = c[1] - a[1], dz = c[2] - a[2]; S.push([a[0], a[1], a[2], dx, dy, dz, dx * dx + dy * dy + dz * dz || 1e-9, a[3], c[3] - a[3], a[4], c[4] - a[4]]); }
  return { f: (x, y, z) => { let d = 1e9; for (const s of S) { const px = x - s[0], py = y - s[1], pz = z - s[2]; const t = clamp((px * s[3] + py * s[4] + pz * s[5]) / s[6], 0, 1);
    const ex = px - s[3] * t, ey = py - s[4] * t, ez = pz - s[5] * t; const dn = ex * nx + ey * ny + ez * nz; const dp = Math.sqrt(Math.max(0, ex * ex + ey * ey + ez * ez - dn * dn));
    const w = s[7] + s[8] * t, th = s[9] + s[10] * t; const q = (Math.sqrt((dn / th) * (dn / th) + (dp / w) * (dp / w)) - 1) * Math.min(w, th); if (q < d) d = q; } return d; }, bb: b };
}
/** smooth union (polynomial smooth-min, blend radius k) */
export function sunion(k, ...Ps) {
  return { f: (x, y, z) => { let d = Ps[0].f(x, y, z); for (let i = 1; i < Ps.length; i++) { const e = Ps[i].f(x, y, z); const h = Math.max(k - Math.abs(d - e), 0) / k; d = Math.min(d, e) - h * h * k * 0.25; } return d; },
    bb: [0, 1, 2].map((i) => Math.min(...Ps.map((Q) => Q.bb[i])) - k * 0.3).concat([3, 4, 5].map((i) => Math.max(...Ps.map((Q) => Q.bb[i])) + k * 0.3)) };
}
/** intersection with a half-space-ish field g (keep where g <= 0) */
export const cap = (Pr, g) => ({ ...Pr, f: (x, y, z) => Math.max(Pr.f(x, y, z), g(x, y, z)) });
/** custom primitive from f + bb */
export const prim = (f, bb) => ({ f, bb });

// ------------------------------------------------------------------------------------------------ lift (head space -> model space)
/** move a primitive / cut up by dy design units */
export const liftPrim = (p, dy) => ({ ...p, f: (x, y, z) => p.f(x, y - dy, z), bb: [p.bb[0], p.bb[1] + dy, p.bb[2], p.bb[3], p.bb[4] + dy, p.bb[5]],
  ...(typeof p.mat === 'function' ? { mat: (x, y, z) => p.mat(x, y - dy, z) } : {}) });
/** move a decal up by dy design units (dy * res must be an integer: lattice indices shift by it) */
export function liftDecal(d, dy, res) {
  const di = Math.round(dy * res); if (Math.abs(di - dy * res) > 1e-6) throw new Error('liftDecal: dy must be a whole number of voxels');
  if (d.kind === 'vol') return { ...d, fn: (x, y, z, m, ix, iy, iz) => d.fn(x, y - dy, z, m, ix, iy - di, iz) };
  if (d.kind === 'add') { if (d.axis[1] === 'y') return d; return { ...d, at: d.at.map(([a0, a1, b0, b1, m]) => [a0 + dy, a1 + dy, b0, b1, m]) }; }
  if (d.axis[1] === 'y') return { ...d, fn: (a, b, ia, ib, y) => d.fn(a, b, ia, ib, y - dy) };
  return { ...d, fn: (a, b, ia, ib, y) => d.fn(a - dy, b, ia - di, ib, y === undefined ? y : y - dy) };
}

// ------------------------------------------------------------------------------------------------ tone pass
/** box mean of a 0/1 grid over a (2r+1)^3 window (outside the grid = empty) */
function boxBlur(occ, nx, ny, nz, r) {
  const N = nx * ny * nz, w = 2 * r + 1; let a = new Float32Array(N), b = new Float32Array(N); for (let i = 0; i < N; i++) a[i] = occ[i];
  const pass = (src, dst, n, stride, outer1, n1, outer2, n2) => {
    for (let p = 0; p < n1; p++) for (let q = 0; q < n2; q++) { const base = p * outer1 + q * outer2; let s = 0;
      for (let i = 0; i <= r && i < n; i++) s += src[base + i * stride];
      for (let i = 0; i < n; i++) { dst[base + i * stride] = s / w; const add = i + r + 1, sub = i - r; if (add < n) s += src[base + add * stride]; if (sub >= 0) s -= src[base + sub * stride]; } } };
  pass(a, b, nx, 1, nx, ny, nx * ny, nz); pass(b, a, ny, nx, 1, nx, nx * ny, nz); pass(a, b, nz, nx * ny, 1, nx, nx, ny);
  return b;
}
/**
 * Tone every surface voxel of a voxelized part: G.tone (Int8Array, -2..2) + G.ramp (colours per material and tone), read by
 * sdf.js meshGrid. Score s = wy * normal.y (top-lit) - wc1 * fine cavity - wc2 * broad cavity, then cfg.adjust(s, x, y, z, mat,
 * part, nrm) for painted effects (strands, sheen, seams); thresholds t1 / t2 give +-1 / +-2. cfg.k[mat] scales the score per
 * material (0 / missing ramp = never toned).
 */
export function tonePart(G, part, cfg) {
  const { nx, ny, nz, occ, mat, matNames, X0, Y0, Z0, h } = G; const N = nx * ny * nz, sxy = nx * ny;
  const B1 = boxBlur(occ, nx, ny, nz, cfg.r1 ?? 2), B2 = boxBlur(occ, nx, ny, nz, cfg.r2 ?? 5);
  const f1 = ((cfg.r1 ?? 2) + 1) / (2 * (cfg.r1 ?? 2) + 1), f2 = ((cfg.r2 ?? 5) + 1) / (2 * (cfg.r2 ?? 5) + 1);
  const tone = new Int8Array(N); const kOf = matNames.map((n) => cfg.ramp[n] ? (cfg.k?.[n] ?? 1) : 0);
  const wy = cfg.wy ?? 0.75, wc1 = cfg.wc1 ?? 4.0, wc2 = cfg.wc2 ?? 2.5, t1 = cfg.t1 ?? 0.45, t2 = cfg.t2 ?? 1.05; const nrm = [0, 0, 0];
  // pass 1: the form score of every surface voxel
  const sc = new Float32Array(N).fill(NaN); const surf = [];
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
    const n = i + nx * (j + ny * k); if (!occ[n]) continue; const km = kOf[mat[n]]; if (!km) continue;
    if (occ[n + 1] && occ[n - 1] && occ[n + nx] && occ[n - nx] && occ[n + sxy] && occ[n - sxy]) continue;   // interior
    let gx = B1[n + 1] - B1[n - 1], gy = B1[n + nx] - B1[n - nx], gz = B1[n + sxy] - B1[n - sxy]; const gl = Math.hypot(gx, gy, gz) || 1; nrm[0] = -gx / gl; nrm[1] = -gy / gl; nrm[2] = -gz / gl;
    let s = (wy * nrm[1] - wc1 * (B1[n] - f1) - wc2 * (B2[n] - f2)) * km;
    if (cfg.adjust) s = cfg.adjust(s, X0 + (i + 0.5) * h, Y0 + (j + 0.5) * h, Z0 + (k + 0.5) * h, matNames[mat[n]], part, nrm);
    sc[n] = s; surf.push(n);
  }
  // pass 2: smooth the form score over neighbouring surface voxels (clean clusters instead of lines along every voxel terrace),
  // then add the crisp painted term (designed creases, seams) and threshold
  const R = cfg.rs ?? 1;
  for (const n of surf) { let a = 0, c = 0;
    for (let dk = -R; dk <= R; dk++) for (let dj = -R; dj <= R; dj++) for (let di = -R; di <= R; di++) { const m = n + di + nx * dj + sxy * dk; const v = sc[m]; if (v === v && mat[m] === mat[n]) { a += v; c++; } }
    let s = a / c;
    if (cfg.paint) { const i = n % nx, j = Math.floor(n / nx) % ny, k = Math.floor(n / sxy); s = cfg.paint(s, X0 + (i + 0.5) * h, Y0 + (j + 0.5) * h, Z0 + (k + 0.5) * h, matNames[mat[n]], part); }
    tone[n] = s >= t2 ? 2 : s >= t1 ? 1 : s <= -t2 ? -2 : s <= -t1 ? -1 : 0; }
  G.tone = tone; G.ramp = cfg.ramp;
}
/** a 5-step ramp from a base colour: [shade2, shade, light, light2] given explicitly as hex */
export const ramp = (sh2, sh, hi, hi2 = hi) => ({ '-2': sh2, '-1': sh, 1: hi, 2: hi2 });
