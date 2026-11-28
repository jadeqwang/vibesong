// (guitar_natural) ?gltf=v3: natural guitar playing on top of the v2 port (cast_gltf_guitar.js, kept intact for ?gltf=v2).
// Diagnosis + numbers: engine/checkpoints/guitar_natural.md. What changes vs v2:
//  1. POSTURE FIRST: the strumming arm hangs relaxed (upper arm elev/flex/abd from real players), the elbow rests ON the guitar's upper edge,
//     the guitar is re-hung (height) so its edge sits under that relaxed elbow, and the strum point is picked where the relaxed forearm lands.
//     The hand follows the forearm (small flexion) instead of a hand direction fixed in the guitar frame (v2: 35-50 deg gooseneck wrist).
//  2. STRUM = continuous 8th-note pendulum on the song's beat grid (down on the beat, up on the &), pattern with accents, ghost strokes
//     (hand keeps moving, pick lifted off the strings) and asymmetric down/up; proximal-to-distal chain: the forearm leads, the wrist/pick
//     lags (whip), deterministic humanising jitter in time and size.
//  3. FRETTING: chord changes per bar (one half-bar change), anticipated: fingers lift staggered, hand slides with a lift arc, fingers land
//     staggered just before the beat; slow drift of the hand + small pressure pulses on accents.
//  4. GUITAR on a strap spring driven by the walk (lower, under-damped, + small rotation sway of the body about the strap).
//  5. Right clavicle relaxed down a little and answering the strokes; tiny spine twist on accents.
import * as THREE from 'three';
import { torsoFrame, V2 } from './cast_gltf_guitar.js';

const { armIK, setHand, palmBasis, wristFor, poseFingers, forearmDepth, hatWeight, hatTarget, cap, strap, solveGuitarPlace, guitarBasis, CHORDS } = V2;
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const DEG = Math.PI / 180;
const smooth01 = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
const wpos = (o, out = V3()) => out.setFromMatrixPosition(o.matrixWorld);
const wq = (o) => { const q = new THREE.Quaternion(); o.matrixWorld.decompose(V3(), q, V3()); return q; };
const col = (M, i) => V3(M.elements[i * 4], M.elements[i * 4 + 1], M.elements[i * 4 + 2]);
const rotAx = (v, ax, a) => v.clone().applyAxisAngle(ax.clone().normalize(), a);
const hash = (i) => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };       // deterministic 0..1
const vnoise = (t, f, seed) => { const x = t * f + seed * 17.3, i = Math.floor(x), u = x - i, k = u * u * (3 - 2 * u); return (hash(i + seed * 101) * (1 - k) + hash(i + 1 + seed * 101) * k) * 2 - 1; };

// per hero: relaxed strumming upper arm (deg, torso frame: elev from straight down, flex = forward, abd = out), elbow gap over the edge (m),
// wrist flexion toward the strings (deg), strum amplitude (m, half travel), clavicle drop (deg)
export const P3 = {
  // real players (ref/summary.md, GVHMR+MediaPipe on CC-BY busker clips): upper arm hangs at the SIDE (flex ~5-25, abd ~30, elbow on the
  // bout out to the side), elbow BENT ~80-115 (forearm across the body), wrist neutral..slightly extended; strum mostly wrist/forearm rotation
  max: { flex: 14, abd: 33, elbowA: 95, gap: 0.08, wflex: -6, amp: 0.09, wshare: 1.0, hingeMix: 0.5, clav: 4, up: 24, fw: 30, tiltMax: 20, seed: 3 },
  charlie: { flex: 14, abd: 33, elbowA: 95, gap: 0.03, wflex: -6, amp: 0.085, wshare: 1.0, hingeMix: 0.5, clav: 3, up: 24, fw: 26, tiltMax: 14, seed: 7 } };
// beat grid (timemap beats_used fit: song = B0 + BT * beat; 145.9 bpm), bars start on beat % 4 == 0
const DBG = (() => { try { return (globalThis.location?.search || '').includes('g3dbg'); } catch (e) { return false; } })();
const BT = 0.411355, B0 = 2.08026;
const beatAt = (t) => (t - B0) / BT;
// 8th-note pattern per bar (index = 8th slot; even = down on the beat, odd = up on the &): 1 = hit, g = ghost (pick off the strings), a = accent
const PATTERN = [['a', 'g', '1', '1', 'g', '1', '1', '1'], ['a', 'g', '1', '1', 'g', '1', '1', '1'], ['a', 'g', '1', '1', 'g', '1', '1', '1'], ['a', '1', '1', 'g', '1', '1', 'a', '1']];

// ---------------------------------------------------------------- setup (after setupGuitar2)
// vertex samples by dominant bone: torso (static belly clearance) and thighs (dynamic: a stepping thigh bumps the guitar out, v2 solved
// the static hang against the swinging RIGHT THIGH, which put Max's Strat 9 cm in front of his chest)
function samplePts(H) {
  let seed = 91; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const TL = new Set(['Hips', 'Spine', 'Spine1', 'Spine2']), UL = new Set(['LeftUpLeg', 'RightUpLeg']); const torso = [], thigh = [];
  H.model.traverse((m) => { if (!m.isSkinnedMesh || String(m.name).startsWith('hair_hatless')) return; const g = m.geometry, SI = g.attributes.skinIndex, SW = g.attributes.skinWeight, n = g.attributes.position.count; const ct = [], cu = [];
    for (let v = 0; v < n; v++) { let best = 0, bw = -1; for (let k = 0; k < 4; k++) { const w = SW.getComponent(v, k); if (w > bw) { bw = w; best = SI.getComponent(v, k); } } const nm = m.skeleton.bones[best].name; if (TL.has(nm)) ct.push(v); else if (UL.has(nm)) cu.push(v); }
    for (let j = 0; j < Math.min(2500, ct.length); j++) torso.push([m, ct[Math.floor(rnd() * ct.length)]]);
    for (let j = 0; j < Math.min(1500, cu.length); j++) thigh.push([m, cu[Math.floor(rnd() * cu.length)]]); });
  return { torso, thigh };
}
// current pose: guitar offset along the torso z needed so that no sample is inside the body slab (3rd largest, as v2 solveGuitarPlace)
function needZ(H, pts, o0) {
  const B = H.GS.body, kz = col(H.gRot, 2).z, gRT = H.gRot.clone().transpose(), Ti = torsoFrame(H).invert(); const zs = [];
  for (const [m, v] of pts) { const l = m.getVertexPosition(v, V3()).applyMatrix4(m.matrixWorld).applyMatrix4(Ti).sub(o0).applyMatrix4(gRT);
    const ex = (l.x - B.cx) / B.a, ey = l.y / B.b; if (ex * ex + ey * ey > 1) continue; zs.push((l.z - (B.z0 - 0.010)) / kz); }
  zs.sort((a, b) => a - b); return zs.length > 3 ? zs[zs.length - 3] : -1;
}
// median over poses of the smallest gap between the guitar back and the torso in the guitar's upper half
function upperGap(H, o0, sz, poses) {
  const B = H.GS.body, gRT = H.gRot.clone().transpose(); const g = [];
  for (const tt of poses) { H._evalAnim(tt); H.node.updateMatrixWorld(true); const Ti = torsoFrame(H).invert(); let best = 1;
    for (const [m, v] of H.pts3.torso) { const l = m.getVertexPosition(v, V3()).applyMatrix4(m.matrixWorld).applyMatrix4(Ti).sub(V3(o0.x, o0.y, sz)).applyMatrix4(gRT);
      if (l.y < 0.02 || ((l.x - B.cx) / B.a) ** 2 + (l.y / B.b) ** 2 > 1) continue; best = Math.min(best, B.z0 - l.z); }
    g.push(best); }
  g.sort((a, b) => a - b); return g[Math.floor(g.length / 2)];
}
function edgeY(B, x) { const xe = Math.min(Math.max(x, B.cx - B.a * 0.97), B.cx + B.a * 0.97); return B.b * Math.sqrt(1 - ((xe - B.cx) / B.a) ** 2); }
function bestStrum(H, El) {
  const Z = H.GS.strum_zone, l2 = H.armLen.Right[1]; let best = null;
  for (let x = Z.x0 - 0.04; x <= Z.x1 + 0.0001; x += 0.005) for (let y = -0.05; y <= 0.06; y += 0.005) {
    const W = handOffsets(H, V3(x, y, H.GS.strings_z), El).wrist; const e = Math.abs(W.distanceTo(El) - l2); const err = e + 0.15 * Math.abs(y) + 0.05 * Math.abs(x - (Z.x0 + Z.x1) / 2);
    if (!best || err < best.err) best = { x, y, err, e, d: W.distanceTo(El), W }; }
  return best;
}
export function setupGuitar3(H) {
  const P = H.P3 = P3[H.id]; if (!P) return; const B = H.GS.body;
  const t0 = Math.max(H.presentFrom, H.tA - 0.4); const poses = []; for (let k = 0; k < 12; k++) poses.push(t0 + (86.38 - t0) * k / 11);
  H.pts3 = samplePts(H);
  const Ss = []; const staticZ = (o0) => { let z = -1; for (const tt of poses) { H._evalAnim(tt); H.node.updateMatrixWorld(true); z = Math.max(z, needZ(H, H.pts3.torso, o0)); } return z; };
  // the arm_posture / real-player measuring frame (y = Hips->Neck, x = shoulders) expressed in this torso frame: the angle targets live there
  const ax = [V3(), V3(), V3()];
  for (const tt of poses) { H._evalAnim(tt); H.node.updateMatrixWorld(true); const Ti = torsoFrame(H).invert(); Ss.push(wpos(H.B.RightArm).applyMatrix4(Ti));
    const R0 = new THREE.Matrix3().setFromMatrix4(Ti); const yN = wpos(H.B.Neck).sub(wpos(H.B.Hips)).applyMatrix3(R0).normalize(); const xS = wpos(H.B.LeftArm).sub(wpos(H.B.RightArm)).applyMatrix3(R0);
    xS.sub(yN.clone().multiplyScalar(xS.dot(yN))).normalize(); ax[0].add(xS); ax[1].add(yN); ax[2].add(xS.clone().cross(yN)); }
  ax.forEach((v) => v.normalize()); const Rap = new THREE.Matrix4().makeBasis(ax[0], ax[1], ax[2]);
  const S = Ss.reduce((a, v) => a.add(v), V3()).multiplyScalar(1 / Ss.length); H.S3 = S; const l1 = H.armLen.Right[0];
  const v2pos = H.gPos.clone(); let o0 = V3(H.GP.cx, H.GP.cy, 0);
  // top tilt: lean the guitar back until its upper half rests on the belly too (v2: Max's Strat touched only the pelvis, chest gap 9-12 cm)
  H.GP = { ...H.GP, up: P.up, fw: P.fw ?? H.GP.fw }; H.gRot = guitarBasis(H.GP);   // neck higher (real 15-40 deg): the fretting hand comes closer, elbow bends
  const tilt0 = H.GP.tilt; let tiltLog = [];
  for (let tl = tilt0; tl <= P.tiltMax; tl += 2) { H.GP = { ...H.GP, tilt: tl }; H.gRot = guitarBasis(H.GP); const sz0 = staticZ(o0);
    const up = upperGap(H, o0, sz0, poses); tiltLog.push(`${tl}:${(up * 100).toFixed(1)}`); if (up <= 0.015) break; }
  const gRT = H.gRot.clone().transpose();
  let sz = staticZ(o0);
  let pick = null;
  for (let pass = 0; pass < 2; pass++) {
    pick = null;
    // search the relaxed upper arm (flex forward, abd out): elbow resting on the upper edge, edge brought under it by moving the guitar up/down
    for (let fl = -10; fl <= 45; fl += 2.5) for (let ab = 0; ab <= 55; ab += 2.5) {
      const u = V3(-Math.tan(ab * DEG), -1, Math.tan(fl * DEG)).normalize().transformDirection(Rap); const E = S.clone().add(u.multiplyScalar(l1));
      let dy = 0, El = null;
      for (let it = 0; it < 4; it++) { El = E.clone().sub(V3(o0.x, o0.y + dy, sz)).applyMatrix4(gRT); const d = El.y - (edgeY(B, El.x) + P.gap); dy += d / col(H.gRot, 1).y; }
      El = E.clone().sub(V3(o0.x, o0.y + dy, sz)).applyMatrix4(gRT);
      const zlo = B.z0, zhi = B.z1 + 0.03;   // elbow over the front corner of the edge: the forearm drapes over the top, not into it
      const zv = El.z < zlo ? zlo - El.z : El.z > zhi ? El.z - zhi : 0;
      const xv = Math.max(0, (B.cx - B.a * 0.85) - El.x, El.x - (B.cx + B.a * 0.25));
      const st = bestStrum(H, El);
      const elev = Math.acos(Math.min(1, E.clone().sub(S).normalize().negate().y)) / DEG;
      const Wt = st.W.clone().applyMatrix4(H.gRot.clone().setPosition(V3(o0.x, o0.y + dy, sz))); const elA = E.clone().sub(S).negate().angleTo(Wt.clone().sub(E)) / DEG;
      const dep = Math.max(0, forearmDepth(H, El, st.W, new THREE.Matrix4(), 0.03));   // forearm must drape OVER the edge, not through it
      const cost = (dep * 200) ** 2 + ((fl - P.flex) / 12) ** 2 + ((ab - P.abd) / 12) ** 2 + ((elA - P.elbowA) / 12) ** 2 + (zv * 100) ** 2 + (xv * 100) ** 2 + (st.e * 100) ** 2 + (Math.max(0, Math.abs(dy) - 0.10) * 100) ** 2;
      if (!pick || cost < pick.cost) pick = { fl, ab, elev, elA, dy, E, El, st, cost, zv, xv, dep }; }
    o0 = V3(o0.x, o0.y + pick.dy, 0); H.GP = { ...H.GP, cy: o0.y }; sz = staticZ(o0);
  }
  H.gPos = V3(o0.x, o0.y, sz); H.E3 = pick.E; H.strum3 = bestStrum(H, H.E3.clone().sub(H.gPos).applyMatrix4(gRT));
  console.log(`[engine] [gltf cast] v3 ${H.id}: relaxed upper arm flex ${pick.fl} abd ${pick.ab} (elev ${pick.elev.toFixed(1)}, elbow ${pick.elA.toFixed(0)}), elbow on the edge (forearm depth ${(pick.dep * 100).toFixed(1)} cm, slab miss ${(pick.zv * 100).toFixed(1)} cm, x miss ${(pick.xv * 100).toFixed(1)} cm), guitar ${v2pos.toArray().map((v) => v.toFixed(3))} -> ${H.gPos.toArray().map((v) => v.toFixed(3))} (torso-only clearance, tilt ${H.GP.tilt}: ${tiltLog.join(' ')}), strum point x ${H.strum3.x.toFixed(3)} y ${H.strum3.y.toFixed(3)} (forearm miss ${(H.strum3.e * 100).toFixed(1)} cm)`);
  simStrap3(H);
}
// hand frame (guitar frame) for a pick at `pick`, forearm from elbow El: fingers follow the forearm bent wflex toward the strings, palm faces the top
function handOffsets(H, pick, El, wflexDeg) {
  const wf = (wflexDeg ?? H.P3.wflex) * DEG; const fa = pick.clone().sub(El).normalize();
  const k = fa.clone().cross(V3(0, 0, -1)); const d = k.length() > 1e-4 ? rotAx(fa, k, wf) : fa.clone();
  const n = V3(0, 0, -1); n.sub(d.clone().multiplyScalar(n.dot(d))).normalize();
  const palm = pick.clone().sub(n.clone().multiplyScalar(0.045)).sub(d.clone().multiplyScalar(0.035));
  const c = H.handRest.Right.cF; const a = d.clone().cross(n);
  const wrist = palm.clone().sub(d.clone().multiplyScalar(c.x)).sub(n.clone().multiplyScalar(c.y)).sub(a.clone().multiplyScalar(c.z));
  return { d, n, palm, wrist };
}

// strap spring: guitar position/rotation lag driven by the walk (precomputed on a 120 Hz grid, like cast_gltf.js _simulate)
function simStrap3(H) {
  const R = 120, T0 = 81.4, T1 = 86.7, n = Math.round((T1 - T0) * R) + 1, dt = 1 / R;
  const w0 = 2 * Math.PI * 2.2, z = 0.32, wr = 2 * Math.PI * 1.6, zr = 0.4, wb = 2 * Math.PI * 2.8, zb = 0.45;
  // thigh bump: offset along the torso z the stepping thigh needs (30 Hz, interpolated); the guitar is pushed out, the strap swings it back
  const nb = Math.ceil(n / 4) + 1, bumpNeed = new Float32Array(nb); const o0 = V3(H.gPos.x, H.gPos.y, 0);
  for (let j = 0; j < nb; j++) { H._base(Math.min(T1, T0 + j * 4 * dt)); bumpNeed[j] = Math.max(0, needZ(H, H.pts3.thigh, o0) - H.gPos.z); }
  const lag = V3(), v = V3(); let ang = 0, av = 0, pv = null, b = 0, bv = 0; const out = new Float32Array(n * 5); let prevX = null;
  for (let i = 0; i < n; i++) { const t = T0 + i * dt; H._base(t);
    const W = torsoFrame(H).multiply(H.gRot.clone().setPosition(H.gPos)); const want = V3().setFromMatrixPosition(W); if (i === 0) lag.copy(want);
    const acc = lag.clone().sub(want).multiplyScalar(-w0 * w0).sub(v.clone().multiplyScalar(2 * z * w0)); v.add(acc.multiplyScalar(dt)); lag.add(v.clone().multiplyScalar(dt));
    // body roll about the strap, driven by the torso's sideways acceleration
    const X = col(W, 0).normalize(); const vel = prevX ? want.clone().sub(prevX).dot(X) / dt : 0; const la = pv === null ? 0 : (vel - pv) / dt; pv = vel; prevX = want.clone();
    const aacc = -wr * wr * ang - 2 * zr * wr * av - la * 0.35; av += aacc * dt; ang += av * dt;
    // bump: one-sided contact with the thigh
    const fj = i / 4, j0 = Math.min(Math.floor(fj), nb - 2), need = Math.min(0.035, bumpNeed[j0] + (bumpNeed[j0 + 1] - bumpNeed[j0]) * (fj - j0));
    bv += (-wb * wb * b - 2 * zb * wb * bv) * dt; b += bv * dt; if (b < need) { bv = Math.max(bv, (need - b) / dt * 0.5); b = need; }
    const lc = lag.clone().sub(want); if (lc.length() > 0.028) lc.setLength(0.028); lc.toArray(out, i * 5); out[i * 5 + 3] = Math.max(-4 * DEG, Math.min(4 * DEG, ang)); out[i * 5 + 4] = b; }
  H.strap3 = { out, T0, R, n };
  let mx = 0; for (let j = 0; j < nb; j++) mx = Math.max(mx, bumpNeed[j]); console.log(`[engine] [gltf cast] v3 ${H.id}: thigh bump need max ${(mx * 100).toFixed(1)} cm`);
}
function strapAt(H, t) {
  const S = H.strap3; const f = Math.min(Math.max((t - S.T0) * S.R, 0), S.n - 1.001), i = Math.floor(f), w = f - i, o = S.out;
  const g = (k) => o[i * 5 + k] * (1 - w) + o[(i + 1) * 5 + k] * w; return { lag: V3(g(0), g(1), g(2)), ang: g(3), bump: g(4) };
}

// ---------------------------------------------------------------- strum pattern
function slotInfo(H, s) {   // s = integer 8th index (beat*2)
  const bar = Math.floor(s / 8), k = ((s % 8) + 8) % 8; const pat = PATTERN[((bar % PATTERN.length) + PATTERN.length) % PATTERN.length]; const c = pat[k];
  const seed = H.P3.seed; const j = hash(s * 3.1 + seed);
  const down = k % 2 === 0;
  const amp = (c === 'a' ? 1.15 : c === 'g' ? 0.72 : (down ? 0.95 : 0.7)) * (0.9 + 0.2 * j);
  return { down, ghost: c === 'g', accent: c === 'a', amp, jit: (hash(s * 7.7 + seed) - 0.5) * 0.018 };
}
// pick height (guitar y) and lift off the strings at song time t; also the stroke phase velocity for the chain
export function strumPath(H, t) {
  const A = H.P3.amp; const p = beatAt(t) * 2;   // 8ths
  // extremes sit half-way between hits: E(m) for m = s + 0.5 ; hit s crosses the centre at p = s (+ jitter)
  const s0 = Math.floor(p + 0.5);   // stroke in progress: from extreme s0-0.5 to s0+0.5
  const I = slotInfo(H, s0);
  const ext = (m) => { const In = slotInfo(H, m); const dn = In.down; // extreme reached at the END of stroke m
    return dn ? -A * 0.95 * In.amp : A * (In.ghost ? 0.85 : 0.75) * In.amp; };
  const ya = ext(s0 - 1), yb = ext(s0);
  let u = p - (s0 - 0.5) - I.jit * 2 / BT; u = Math.min(1, Math.max(0, u));
  // asymmetric: down strokes accelerate through the strings (faster middle), up strokes rounder
  const sh = I.down ? 0.5 - 0.5 * Math.cos(Math.PI * Math.pow(u, 1.15)) : 0.5 - 0.5 * Math.cos(Math.PI * u);
  const y = ya + (yb - ya) * sh;
  // lift: ghosts pass ~1.6 cm over the strings; up strokes lift as they rise past the middle strings (only the high strings sound)
  let lift = I.ghost ? 0.016 * Math.sin(Math.PI * u) + 0.004 : 0;
  if (!I.down && !I.ghost) lift += 0.009 * smooth01((u - 0.45) / 0.4);
  return { y, lift, down: I.down, accent: I.accent, ghost: I.ghost, s: s0, u };
}

// ---------------------------------------------------------------- fretting timeline
// chord per bar; the last bar of each 4 changes again half-way (not every change on the same grid)
function chordIndexAtBeat(b) { const bar = Math.floor(b / 4); const half = (((bar % 4) + 4) % 4 === 3) && (b - bar * 4) >= 2; return ((bar + (half ? 1 : 0)) % CHORDS.length + CHORDS.length) % CHORDS.length + (half ? 0 : 0); }
function chordChanges(t) {
  const b = beatAt(t); const cur = Math.floor(b); // find next change beat >= b-1
  let prev = null, next = null;
  for (let k = cur - 6; k <= cur + 6; k++) if (k > 0 && chordIndexAtBeat(k) !== chordIndexAtBeat(k - 1)) { const tk = B0 + BT * k; if (tk <= t + 0.2) prev = k; else if (next === null) next = k; }
  return { prev, next };
}
function fretState(H, t) {
  const seed = H.P3.seed; const { prev } = chordChanges(t);
  const kNew = prev ?? Math.floor(beatAt(t)); const Tc = B0 + BT * kNew;   // change lands on beat kNew (time Tc)
  const c1 = CHORDS[chordIndexAtBeat(kNew)], c0 = CHORDS[chordIndexAtBeat(kNew - 1)];
  const lead = 0.17 + 0.03 * hash(kNew + seed);   // starts leaving the old shape this early
  const mv = smooth01((t - (Tc - lead + 0.03)) / (lead - 0.06));   // hand slide
  const dx = c0.dx + (c1.dx - c0.dx) * mv; const lift = 0.009 * Math.sin(Math.PI * mv) * (Math.abs(c1.dx - c0.dx) > 0.01 ? 1 : 0.4);
  const curl = c0.curl.map((r, f) => { const off = Tc - lead + 0.012 * f;   const on = Tc - 0.055 + 0.016 * f;   // lift staggered index->pinky, land staggered
    const up = smooth01((t - off) / 0.05) * (1 - smooth01((t - on) / 0.05)); const sw = smooth01((t - (off + on) / 2) / 0.04);
    return r.map((v, j) => { const a = v + (c1.curl[f][j] - v) * sw; return a * (1 - 0.45 * up); }); });
  const thumb = [0, 1].map((j) => c0.thumb[j] + (c1.thumb[j] - c0.thumb[j]) * mv);
  // drift: slow wander along the neck and of the wrist roll, small finger breathing
  const drift = 0.003 * vnoise(t, 0.7, seed) + 0.0015 * vnoise(t, 2.1, seed + 1);
  const roll = 2.5 * DEG * vnoise(t, 0.5, seed + 2);
  for (let f = 0; f < 4; f++) for (let j = 0; j < 3; j++) curl[f][j] += 3 * vnoise(t, 1.3, seed + 5 + f);
  return { dx: dx + drift, lift, curl, thumb, roll };
}

// ---------------------------------------------------------------- per pose
export function guitarAndHands3(H, t, _lagUnused, hatless) {
  const P = H.P3; H._t3 = t; const T0 = torsoFrame(H);
  const sp = strumPath(H, t), spLead = strumPath(H, t + 0.04);
  // 5. clavicle: relaxed down a little, answering the strokes (lags the hand); tiny spine twist on accents
  const cl = H.B.RightShoulder; if (cl) { const ax = col(T0, 2).normalize(); const a = (P.clav + 0.5 * (strumPath(H, t - 0.05).y / P.amp)) * DEG;   // + z rotation (forward axis) = right shoulder down
    const q = new THREE.Quaternion().setFromAxisAngle(ax, a).multiply(wq(cl)); setWorld(cl, q); }
  const sp2 = H.B.Spine2; if (sp2 && sp.accent) { const ax = col(T0, 1).normalize(); const a = 1.2 * DEG * Math.sin(Math.PI * sp.u); setWorld(sp2, new THREE.Quaternion().setFromAxisAngle(ax, -a).multiply(wq(sp2))); }
  const T = torsoFrame(H);
  // 4. guitar on the strap spring
  const st = strapAt(H, t); const want = T.clone().multiply(H.gRot.clone().setPosition(H.gPos));
  const wz = col(want, 2).normalize(); const lc = st.lag.clone(); lc.sub(wz.clone().multiplyScalar(Math.min(lc.dot(wz), 0)));
  const piv = V3(0.25, 0.12, 0).applyMatrix4(want);   // roll about a point up the neck (strap/arm support), butt swings
  const Rz = new THREE.Matrix4().makeRotationAxis(wz, st.ang);
  const M = new THREE.Matrix4().makeTranslation(piv.x, piv.y, piv.z).multiply(Rz).multiply(new THREE.Matrix4().makeTranslation(-piv.x, -piv.y, -piv.z)).multiply(want);
  M.elements[12] += lc.x; M.elements[13] += lc.y; M.elements[14] += lc.z;
  if (st.bump > 0) {   // thigh bump: the lower bout swings out about the upper edge (strap + forearm hold the top), small slide for the rest
    const B = H.GS.body; const pv = V3(0, B.b, B.z0).applyMatrix4(M); const ax = col(M, 0).normalize(); const ang = Math.min(st.bump * 0.7 / (1.6 * B.b), 8 * DEG);
    const Rb = new THREE.Matrix4().makeTranslation(pv.x, pv.y, pv.z).multiply(new THREE.Matrix4().makeRotationAxis(ax, -ang)).multiply(new THREE.Matrix4().makeTranslation(-pv.x, -pv.y, -pv.z));
    M.premultiply(Rb); const bz = col(T, 2).normalize().multiplyScalar(st.bump * 0.3); M.elements[12] += bz.x; M.elements[13] += bz.y; M.elements[14] += bz.z; }
  new THREE.Matrix4().copy(H.node.matrixWorld).invert().multiply(M).decompose(H.guitar.position, H.guitar.quaternion, H.guitar.scale); H.guitar.updateMatrixWorld(true);
  const G = H.guitar.matrixWorld.clone(), Gi = G.clone().invert(); const Xg = col(G, 0).normalize(), Yg = col(G, 1).normalize(), Zg = col(G, 2).normalize();
  const up = col(T, 1), fwd = col(T, 2), left = col(T, 0); const N = H.GS.neck;
  // 3. fretting hand
  const fs = fretState(H, t); const gnx = H.gpts.grip_neck ? H.gpts.grip_neck.position.x : 0.4;
  const nk = V3(gnx + fs.dx, 0, N.zc + fs.lift).applyMatrix4(G);
  let dL = Yg.clone().multiplyScalar(0.55).add(Zg.clone().multiplyScalar(0.80)).sub(Xg.clone().multiplyScalar(0.10)).normalize();
  let nL = Yg.clone().multiplyScalar(0.80).sub(Zg.clone().multiplyScalar(0.60)); dL = rotAx(dL, Xg, fs.roll); nL = rotAx(nL, Xg, fs.roll);
  const palmL = nk.clone().sub(nL.clone().sub(dL.clone().multiplyScalar(nL.dot(dL))).normalize().multiplyScalar(N.r + 0.018)).sub(dL.clone().multiplyScalar(0.012));
  const SL = wpos(H.B.LeftArm); const poleL = SL.clone().sub(up.clone().multiplyScalar(0.45)).sub(fwd.clone().multiplyScalar(0.08)).add(left.clone().multiplyScalar(0.12));
  setHand(H, 'Left', reachL(H, palmL, dL, nL, poleL, G), 0.5);
  poseFingers(H, 'Left', fs.curl, fs.thumb);
  // 1+2. strumming hand. Real players strum from a QUIET upper arm/shoulder: the forearm swings about the resting elbow (over the guitar top),
  // the wrist follows ahead of the pick, the hand flicks and the pick lags (whip). So: (a) IK once to the neutral stroke point -> elbow E0,
  // (b) swing the forearm about E0 around the guitar normal to the lead wrist position (upper arm stays put), (c) rotate the hand about the
  // wrist so the pick lands on the pattern path.
  const S3 = H.strum3; const Eg = H.E3.clone().applyMatrix4(H.gRot.clone().setPosition(H.gPos).invert());   // relaxed elbow in the guitar frame (rest hang)
  const drift = 0.006 * vnoise(t, 0.4, P.seed + 9); const sz = H.GS.strings_z + 0.004;
  const ho0 = handOffsets(H, V3(S3.x + drift, S3.y, sz), Eg);
  const leadG = V3(S3.x + drift, S3.y + P.wshare * spLead.y, sz + spLead.lift);
  const hoL = handOffsets(H, leadG, Eg);
  const W0 = ho0.wrist.clone().applyMatrix4(G); let poleR = Eg.clone().applyMatrix4(G);
  const pushR = Yg.clone().multiplyScalar(0.02).add(Zg.clone().multiplyScalar(0.02)); let E0 = null;
  let kp = 0; for (; kp < 8; kp++) { E0 = armIK(H, 'Right', W0, poleR); if (forearmDepth(H, E0, W0, G, 0.03) <= 0) break; poleR.add(pushR); }
  if (DBG && t > 83.4 && !H._dbg3) { H._dbg3 = 1; const f = (v) => v.clone().applyMatrix4(G.clone().invert()).toArray().map((x) => x.toFixed(3)).join(',');
    console.log(`[gltf v3 dbg] ${H.id} pushes ${kp} E0 ${f(E0)} pole0 ${f(Eg.clone().applyMatrix4(G))} W0 ${f(W0)} S ${f(wpos(H.B.RightArm))}`); }
  const WL = hoL.wrist.clone().applyMatrix4(G); const v0 = W0.clone().sub(E0), vL = WL.clone().sub(E0);
  // swing axis: between the guitar normal (forearm sweeps over the top) and the elbow flexion axis (wrist rises/falls: real wrist height
  // swing 5-14 cm); P.hingeMix of the flexion axis
  let fx = wpos(H.B.RightArm).sub(E0).cross(v0).normalize(); if (fx.dot(Zg) < 0) fx.negate();
  const HX = Zg.clone().multiplyScalar(1 - P.hingeMix).add(fx.multiplyScalar(P.hingeMix)).normalize();
  const p0 = v0.clone().sub(HX.clone().multiplyScalar(v0.dot(HX))), pL = vL.clone().sub(HX.clone().multiplyScalar(vL.dot(HX)));
  const th = Math.atan2(p0.clone().cross(pL).dot(HX), p0.dot(pL)) * (1 + 0.6 * P.hingeMix);
  let Wt = E0.clone().add(rotAx(v0, HX, th)).add(Zg.clone().multiplyScalar(vL.dot(Zg) - v0.dot(Zg)));   // + lift off the top for ghosts
  // hand: lead orientation swung with the forearm, then the whip rotation about the wrist brings the pick onto the path
  let dR = rotAx(hoL.d.clone().transformDirection(G), Zg, 0), nR = hoL.n.clone().transformDirection(G);
  const pickW = V3(S3.x + drift, S3.y + sp.y, sz + sp.lift).applyMatrix4(G);
  const off = pickW.clone().sub(Wt); const pEst = Wt.clone().add(leadG.clone().applyMatrix4(G).sub(WL));   // pick if the hand kept the lead pose
  const r = off.length(); const kx = off.clone().cross(Yg).normalize(); const alpha = Math.max(-0.8, Math.min(0.8, pickW.clone().sub(pEst).dot(Yg) / Math.max(r, 0.05)));
  dR = rotAx(dR, kx, alpha); nR = rotAx(nR, kx, alpha);
  const curlR = [[46, 60, 32], [56, 68, 40], [62, 72, 44], [66, 74, 44]], thR = [26, 30]; const hw = hatWeight(H, t);
  if (hw > 0) { const tg = hatTarget(H, t, T); const Wh = wristFor(H, 'Right', tg.palm, tg.d, tg.n); Wt = Wt.lerp(Wh, hw); poleR = E0.clone().lerp(tg.pole, hw);
    const q0 = qOfBasis(dR, nR), q1 = qOfBasis(tg.d, tg.n); const qd = q0.slerp(q1, hw);
    dR = V3(1, 0, 0).applyQuaternion(qd); nR = V3(0, 1, 0).applyQuaternion(qd); for (const rr of curlR) for (let j = 0; j < 3; j++) rr[j] += (tg.curl - rr[j]) * hw; }
  else poleR = E0.clone();
  armIK(H, 'Right', Wt, poleR);
  setHand(H, 'Right', palmBasis(H, 'Right', dR, nR), 0.5);
  for (const rr of curlR) rr[0] += sp.down ? 3 : -2;   // loose grip breathes with the stroke
  poseFingers(H, 'Right', curlR, thR);
  cap(H, t, T, hatless); strap(H, T);
  void Gi;
}
function qOfBasis(d, n) { const nn = n.clone().sub(d.clone().multiplyScalar(n.dot(d))).normalize(); return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(d.clone().normalize(), nn, d.clone().normalize().cross(nn))); }
function setWorld(o, q) { const pq = o.parent ? wq(o.parent) : new THREE.Quaternion(); o.quaternion.copy(pq.invert().multiply(q)); o.updateMatrixWorld(true); }
// right arm: IK with the relaxed elbow as pole; if the forearm cuts the guitar, lift the elbow a little at a time (never the hand)
function reachR(H, pc, d, n, pole, G, push) {
  const W = wristFor(H, 'Right', pc, d, n); pole = pole.clone(); let E = null;
  const pole0 = pole.clone(); let k = 0;
  for (; k < 8; k++) { E = armIK(H, 'Right', W, pole); if (forearmDepth(H, E, W, G, 0.035) <= 0) break; pole.add(push); }
  if (DBG && H._t3 > 83.4 && !H._dbg3) { H._dbg3 = 1; const Gi = G.clone().invert(); const f = (v) => v.clone().applyMatrix4(Gi).toArray().map((x) => x.toFixed(3)).join(',');
    console.log(`[gltf v3 dbg] ${H.id} pushes ${k} E ${f(E)} pole0 ${f(pole0)} W ${f(W)} S ${f(wpos(H.B.RightArm))} dep0 ${forearmDepth(H, armIK(H, 'Right', W, pole0), W, G, 0.035).toFixed(3)}`); armIK(H, 'Right', W, pole); }
  return palmBasis(H, 'Right', d, n);
}
function reachL(H, pc, d, n, pole, G) {
  d = d.clone(); n = n.clone(); pole = pole.clone(); const push = col(G, 2).normalize().multiplyScalar(-0.06).sub(col(G, 1).normalize().multiplyScalar(0.04));
  for (let it = 0; it < 4; it++) { const W = wristFor(H, 'Left', pc, d, n); let E = null;
    for (let k = 0; k < 6; k++) { E = armIK(H, 'Left', W, pole); if (forearmDepth(H, E, W, G, 0.035) <= 0) break; pole.add(push); }
    const fa = W.clone().sub(E).normalize(); const ang = fa.angleTo(d.clone().normalize()) / DEG; if (ang <= 30) break;   // v2: 55 (fret wrist flexed 48 deg; real ~0)
    const ax = d.clone().cross(fa).normalize(); const rot = (ang - 30 + 2) * DEG; d = rotAx(d, ax, rot); n = rotAx(n, ax, rot); }
  return palmBasis(H, 'Left', d, n);
}
