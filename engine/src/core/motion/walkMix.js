// (walk_mix, 2026-11-25) COMBINED video-mocap walk-dance for the r10 heroes in act3.turn (~82.0-86.6), checkpoint engine/checkpoints/walk_mix.md.
// OPT-IN: ?walk=mix (render.js --walk mix; formation spread like ref B) or ?walk=mix0 (same, v44 lanes unchanged), meant with
// --cast r10 --pants v1. Nothing imports this unless act3/turn.js sees the flag. Built on walk_mocapB (core/motion/mocapB.js: the track
// view below is a copy of its mocapTrack, that file is untouched) with new composite takes:
//   out/dev/walk_mix/work/compose.py: GVHMR takes cross-faded into one continuous performance per hero (aligned pelvis + facing at each
//   overlap, matching foot phase): Jade = ref F walk (4 steps into F's own jump crouch) -> ref D tuck jump + double spin (net yaw rounded
//   to 2 turns) -> F walk again; Max = ref C track 3 (striped, electric) straight walk, looped; Charlie = ref C track 2 (cap, acoustic), looped.
//   tools/motion/mocapB_extract.mjs (config out -> assets/mocap/mocapMix/mix_rig.json) + strum.json (each take's right-wrist strum signal).
// On top: Max and Charlie PLAY (voxfig 'chord' on the arms, the picking hand driven by the take's own strum rhythm through the beat warp);
// Charlie's acoustic is in front (playing position) while the turn runs; his throws / catches / hat tip free only the right arm (the
// fretting hand stays on the neck). Story actions kept (Jade's flicks, the hat tip / throws, Max's chords on their hits); keyA's arm fling
// after Max's last chord; the UAL groove and the procedural twirl go (the takes carry them).
import * as T from '../../show/timing.js';
import * as THREE from 'three';
import { JOINTS, EXN, keyedClip, Pose, sampleClip, applyToFigure } from './clips.js';
import { keyAClips, KA } from '../heromodels/walk_keyA.js';

const MODE = (() => { try { return new URLSearchParams(globalThis.location?.search || '').get('walk'); } catch (e) { return null; } })();
export const WALK_MIX = MODE === 'mix' || MODE === 'mix0';
const SPREAD = MODE === 'mix';
const ROW = JOINTS.length * 4 + 3 + 2 + 2;
const DTS = 1 / 240;
const smooth = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
const wrapPi = (a) => Math.atan2(Math.sin(a), Math.cos(a));

/** per hero: clip, lead (s before the step-off), blend in, beat grid step, warp rate clamp; spread = [along the path x, lane z] (world u) */
export const MX = {
  jade: { clip: 'mx_jade', lead: 0.25, fade: 0.3, grid: 1, rate: [0.6, 1.9] },
  charlie: { clip: 'mx_charlie', lead: 0.25, fade: 0.3, grid: 1 },
  max: { clip: 'mx_max', lead: 0.25, fade: 0.3, grid: 1 },
  end: 86.6, rate: [0.6, 1.7], pace: null, lead: null,
  spinTau: [2.6, 3.7], spinArms: 0.5,   // Jade's D spin (take s): arms eased from D's wide 'airplane' toward a lower, bent carriage (weight)
  // (ref B) spread: v44 lanes are Jade +16 / Charlie 0 / Max -16 with Max a little ahead; the show camera looks from the +z side, ahead
  // of them, so Max (far lane) hid behind the others: wider lanes and Max / Charlie further ahead along the path
  spread: { jade: [-10, 4], charlie: [4, -2], max: [36, -8] }, spreadIn: [0.0, 1.4],
};
const spreadAt = (n, t, go) => { if (!SPREAD) return [0, 0]; const k = smooth((t - go - MX.spreadIn[0]) / MX.spreadIn[1]); const s = MX.spread[n]; return [s[0] * k, s[1] * k]; };

let STRUM = null;
async function addClips(lib, url = '/assets/mocap/mocapMix/mix_rig.json') {
  if (!STRUM) STRUM = await (await fetch('/assets/mocap/mocapMix/strum.json', { cache: 'no-store' })).json();
  if (lib._mix) return lib;
  const json = await (await fetch(url, { cache: 'no-store' })).json();
  for (const [name, c] of Object.entries(json.clips)) {
    if (lib.clips[name]) continue;
    const data = new Float32Array(c.frames.length * ROW); c.frames.forEach((r, i) => data.set(r, i * ROW));
    let exData = null; if (c.ex && c.ex.length === c.frames.length) { exData = new Float32Array(c.ex.length * EXN); c.ex.forEach((r, i) => exData.set(r, i * EXN)); }
    lib.clips[name] = { ...c, name, frames: undefined, ex: undefined, data, exData };
  }
  lib._mix = true; return lib;
}

/** monotone cubic (Fritsch-Carlson) through knots [[x, y]] (x increasing); linear extrapolation past the ends */
function monotone(K) {
  const n = K.length, d = [], m = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) d.push((K[i + 1][1] - K[i][1]) / (K[i + 1][0] - K[i][0]));
  m[0] = d[0]; m[n - 1] = d[n - 2]; for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
  for (let i = 0; i < n - 1; i++) { if (d[i] === 0) { m[i] = m[i + 1] = 0; continue; } const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b; if (s > 9) { const t = 3 / Math.sqrt(s); m[i] = t * a * d[i]; m[i + 1] = t * b * d[i]; } }
  return (x) => {
    if (x <= K[0][0]) return K[0][1] + m[0] * (x - K[0][0]); if (x >= K[n - 1][0]) return K[n - 1][1] + m[n - 1] * (x - K[n - 1][0]);
    let i = 0; while (x > K[i + 1][0]) i++; const h = K[i + 1][0] - K[i][0], t = (x - K[i][0]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * K[i][1] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * K[i + 1][1] + (t3 - t2) * h * m[i + 1];
  };
}

// (motion_r14) OPT-IN ?phys=r14 (render.js --phys r14), checkpoint engine/checkpoints/motion_uncanny_r14.md. Proof of fix for the
// floaty jump: the beat warp slowed Jade's airborne take frames (flight tau run at ~0.75-0.88x, so g x0.6) on top of an AI reference
// that is itself ~0.6 g. Here every airborne run of the take (no foot in contact, >= PH.minAir frames) plays at the constant rate
// PH.rAir (rate^2 scales the apparent g: chosen so the rendered COM arc falls at ~9.8 m/s2 for a 1.6 m Jade), anchored at the original
// apex time; the ground phases on either side (crouch, landing absorb) take up the difference through the monotone warp.
const PHYS = (() => { try { return new URLSearchParams(globalThis.location?.search || '').get('phys'); } catch (e) { return null; } })();
export const PH = { on: PHYS === 'r14' || PHYS === 'r15', r15: PHYS === 'r15', heroes: ['jade'], rAir: 1.37, minAir: 8 };   // r15 implies r14 (flight never time-warped)   // 1.37: rendered COM arc 9.9 m/s2 (1.25 -> 8.2, off = 4.3)
try { const r = +new URLSearchParams(globalThis.location?.search || '').get('physr'); if (r > 0) PH.rAir = r; } catch (e) { /* tuning only */ }
function physWarp(W, clip, fps, N) {
  const inC = (sd, i) => clip.contacts[sd].some(([a, b]) => i >= Math.round(a * (N - 1)) && i < Math.round(b * (N - 1)));
  const air = []; for (let i = 0; i < N; i++) air.push(!inC('R', i) && !inC('L', i));
  const runs = []; for (let i = 0; i < N; i++) { if (!air[i]) continue; let j = i; while (j + 1 < N && air[j + 1]) j++; if (j - i + 1 >= PH.minAir) runs.push([i, j]); i = j; }
  const inv = (f, u) => { let lo = 70, hi = 100; for (let k = 0; k < 60; k++) { const m = (lo + hi) / 2; if (f(m) < u) lo = m; else hi = m; } return (lo + hi) / 2; };
  for (const [i0, i1] of runs) {
    const u0 = (i0 - 1) / fps, u1 = (i1 + 1) / fps, f0 = W.f;   // takeoff = last contact frame, landing = first contact frame (take s)
    const tm = inv(f0, (u0 + u1) / 2), half = (u1 - u0) / PH.rAir / 2, t0 = tm - half, t1 = tm + half;
    const K = W.K.filter(([t, u]) => (t < t0 - 0.1 || t > t1 + 0.1) && (u < u0 || u > u1)); K.push([t0, u0], [t1, u1]); K.sort((a, b) => a[0] - b[0]);
    const g = monotone(K); W.f = (t) => (t >= t0 && t <= t1 ? u0 + PH.rAir * (t - t0) : g(t)); W.K = K;
    W.phys = (W.phys || []).concat([{ take: [u0, u1], song: [t0, t1], was: [inv(f0, u0), inv(f0, u1)] }]);
  }
  return W;
}

// (motion_r15) OPT-IN ?phys=r15 (render.js --phys r15; implies r14's never-warp-the-flight), checkpoint engine/checkpoints/motion_fix_r15.md.
// physWarp15: each airborne run (contact end -> next contact start, >= PH.minAir frames) plays at a constant rate over PH15.Tair s with the
// LANDING kept on its beat (the bar) and the takeoff moved later; the take's crouch bottom / absorb bottom frames get knots Tpush before
// the takeoff / Tabs after the landing (the walk-in to the crouch absorbs the time). root15: each hero's root = its own take travel
// (smoothed track scaled by a stride factor S, the step surge unscaled), rotated so it reaches its end mark (PH15.end) at PH15.tE; Jade's
// vertical root = a C1 plan: descent into a deep crouch, a push (Hermite), a BALLISTIC parabola at 9.81 m/s2 (PH15.upm u/m) in every
// flight, a landing absorb, back to the take; flight horizontals at constant velocity.
export const PH15 = { Tair: 0.40, Tpush: 0.17, Tabs: 0.12, Trec: 0.16, minHop: 3, g: 9.81, upm: 71.0 / 1.6, depth: 0.28, absorb: 0.08, tE: 86.4, S: [0.5, 2.8],
  end: { jade: [292, -21], charlie: [239, -5], max: [206, 17] } };   // lanes as they land (Max starts on the +z side of Charlie, so he stays there)   // world x / z at tE
const DYI = JOINTS.length * 4 + 1;
const airRuns = (clip, N, minLen) => { const inC = (sd, i) => clip.contacts[sd].some(([a, b]) => i >= Math.round(a * (N - 1)) && i < Math.round(b * (N - 1)));
  const air = []; for (let i = 0; i < N; i++) air.push(!inC('R', i) && !inC('L', i));
  const runs = []; for (let i = 0; i < N; i++) { if (!air[i]) continue; let j = i; while (j + 1 < N && air[j + 1]) j++; if (j - i + 1 >= minLen) runs.push([i, j]); i = j; }
  return { runs, air }; };
function physWarp15(W, clip, fps, N) {
  const { runs, air } = airRuns(clip, N, PH.minAir); const dyAt = (i) => clip.data[i * ROW + DYI];
  const inv = (f, u) => { let lo = 70, hi = 100; for (let k = 0; k < 60; k++) { const m = (lo + hi) / 2; if (f(m) < u) lo = m; else hi = m; } return (lo + hi) / 2; };
  for (const [i0, i1] of runs) {
    const u0 = i0 / fps, u1 = (i1 + 1) / fps, f0 = W.f, tL = inv(f0, u1), T = PH15.Tair, t0 = tL - T;   // contact end / start (take s); landing kept
    let ib = i0 - 1; for (let i = i0 - 1; i >= Math.max(0, i0 - 1 - Math.round(0.35 * fps)); i--) if (dyAt(i) < dyAt(ib)) ib = i;
    let ia = i1 + 1; for (let i = i1 + 1; i <= Math.min(N - 1, i1 + 1 + Math.round(0.25 * fps)); i++) { if (air[i]) break; if (dyAt(i) < dyAt(ia)) ia = i; }
    const ub = ib / fps, ua = ia / fps, tb = t0 - PH15.Tpush, ta = tL + PH15.Tabs;
    const K = W.K.filter(([t, u]) => (t < tb - 0.08 || t > ta + 0.08) && (u < ub || u > ua)); K.push([tb, ub], [t0, u0], [tL, u1], [ta, ua]); K.sort((a, b) => a[0] - b[0]);
    const g = monotone(K); W.f = (t) => (t >= t0 && t <= tL ? u0 + (u1 - u0) * (t - t0) / T : g(t)); W.K = K;
    W.phys = (W.phys || []).concat([{ take: [u0, u1], song: [t0, tL], was: [inv(f0, u0), tL], crouch: [ub, tb], absorb: [ua, ta], rate: (u1 - u0) / T }]);
  }
  return W;
}
/** COM - pelvis height (world u) of each take frame posed on this figure (FK, group at the origin; de Leva segment weights as in the r14 metrics) */
function comTable(fig, clip) {
  if (!fig) return null; const J = fig.F.J, g = fig.group, P = new Pose(), out = new Float32Array(clip.n), v = new THREE.Vector3();
  const y = (n) => (J[n] ? J[n].getWorldPosition(v).y : null), sp = [g.position.clone(), g.quaternion.clone()];
  g.position.set(0, 0, 0); g.quaternion.identity();
  for (let i = 0; i < clip.n; i++) {
    sampleClip(clip, i / (clip.n - 1), P, fig.rs); applyToFigure(fig.F, P); if (fig._splitRig) fig._splitRig(P); g.updateMatrixWorld(true);
    const pel = y('legs'), ch = y('chest') ?? y('body'); let m = 0.081 * y('head') + 0.497 * (0.5 * pel + 0.5 * ch), w = 0.081 + 0.497;
    for (const s of ['L', 'R']) { const hand = y('hand' + s), toe = y('toe' + s) ?? y('ankle' + s);
      for (const [k, a] of [[0.028, 0.5 * y('shoulder' + s) + 0.5 * y('elbow' + s)], [0.016, 0.5 * y('elbow' + s) + 0.5 * hand], [0.006, hand], [0.10, 0.57 * y('hip' + s) + 0.43 * y('knee' + s)], [0.0465, 0.56 * y('knee' + s) + 0.44 * y('ankle' + s)], [0.0145, 0.5 * y('ankle' + s) + 0.5 * toe]]) { m += k * a; w += k; } }
    out[i] = m / w - pel;
  }
  g.position.copy(sp[0]); g.quaternion.copy(sp[1]); g.updateMatrixWorld(true); return out;
}
function root15(base, clip, n, tA, tau, trajAt, smAt, unit, W, th, fig) {
  const fps = clip.fps, N = clip.n, P0 = base.state(tA), p0 = trajAt(0), q0 = smAt(0);
  const local = (tu, S) => { const p = trajAt(tu), q = smAt(tu); return [S * (q[0] - q0[0]) + (p[0] - q[0]) - (p0[0] - q0[0]), S * (q[1] - q0[1]) + (p[1] - q[1]) - (p0[1] - q0[1]), p[2]]; };
  // stride factor S and heading th2 so the root reaches the end mark at tE (S clamped: then it gets as close as it can)
  const tuE = tau(PH15.tE), E = PH15.end[n]; let S = 1, th2 = th;
  const qE = smAt(tuE), pE = trajAt(tuE), Lq = [qE[0] - q0[0], qE[1] - q0[1]], sg = [(pE[0] - qE[0]) - (p0[0] - q0[0]), (pE[1] - qE[1]) - (p0[1] - q0[1])];
  const nat = (() => { const l = local(tuE, 1), c = Math.cos(th), s = Math.sin(th); return [P0.x + (c * l[0] - s * l[1]) * unit, P0.z + (s * l[0] + c * l[1]) * unit]; })();
  if (E) { const G = [(E[0] - P0.x) / unit, (E[1] - P0.z) / unit];
    for (let k = 0; k < 6; k++) { const c = Math.cos(th2), s = Math.sin(th2), H = [G[0] - (c * sg[0] - s * sg[1]), G[1] - (s * sg[0] + c * sg[1])];
      S = Math.hypot(H[0], H[1]) / Math.max(1e-6, Math.hypot(Lq[0], Lq[1])); th2 = Math.atan2(H[1], H[0]) - Math.atan2(Lq[1], Lq[0]); }
    S = Math.min(PH15.S[1], Math.max(PH15.S[0], S)); }
  const c2 = Math.cos(th2), s2 = Math.sin(th2);
  const xz = (t) => { const tu = tau(t), l = local(tu, S); return { tu, x: P0.x + (c2 * l[0] - s2 * l[1]) * unit, z: P0.z + (s2 * l[0] + c2 * l[1]) * unit, h: l[2] + th2 }; };
  // vertical plan (the jumping heroes only)
  let plan = null, flights = [];
  if (PH.heroes.includes(n)) {
    const dyU = (tu) => { const f = Math.max(0, Math.min(N - 1, tu * fps)), i = Math.min(N - 2, Math.floor(f)), a = f - i; return (clip.data[i * ROW + DYI] * (1 - a) + clip.data[(i + 1) * ROW + DYI] * a) * unit; };
    const yT = (t) => dyU(tau(t)), vT = (t) => (yT(t + 0.01) - yT(t - 0.01)) / 0.02, gw = PH15.g * PH15.upm, D = PH15.depth * PH15.upm;
    const inv = (tu) => { let lo = tA - 1, hi = PH15.tE + 3; for (let k = 0; k < 60; k++) { const m = (lo + hi) / 2; if (W.f(m) < tu) lo = m; else hi = m; } return (lo + hi) / 2; };
    flights = airRuns(clip, N, PH15.minHop).runs.map(([i0, i1]) => ({ s0: inv(i0 / fps), s1: inv((i1 + 1) / fps), uL: (i0 - 1) / fps, main: i1 - i0 + 1 >= PH.minAir })).filter((f) => f.s1 > tA && f.s0 < PH15.tE + 0.3);
    // the COM (not the pelvis) flies the parabola: c(t) = COM - pelvis height of the take's pose (FK on this figure, de Leva weights)
    const CT = comTable(fig, clip), cAt = (t) => { if (!CT) return 0; const f = Math.max(0, Math.min(N - 1, tau(t) * fps)), i = Math.min(N - 2, Math.floor(f)), a = f - i; return CT[i] * (1 - a) + CT[i + 1] * a; };
    const cV = (t) => (cAt(t + 0.005) - cAt(t - 0.005)) / 0.01;
    const pts = [];
    for (const f of flights) {   // pelvis at takeoff = the last contact frame's height (the first air frame's legs already left the ground)
      const T = f.s1 - f.s0, y0 = dyU(f.uL), y1 = yT(f.s1), c0 = cAt(f.s0), c1 = cAt(f.s1), vc0 = (y1 + c1 - y0 - c0) / T + gw * T / 2, v0 = vc0 - cV(f.s0), v1 = vc0 - gw * T - cV(f.s1);
      Object.assign(f, { T, y0, y1, c0, vc0, v0, v1 }); let ap = -1e9; for (let k = 0; k <= 40; k++) { const u = T * k / 40; ap = Math.max(ap, y0 + c0 + vc0 * u - gw * u * u / 2 - cAt(f.s0 + u)); } f.apex = ap;
      const Tp = f.main ? PH15.Tpush : 0.1, Ta = f.main ? PH15.Tabs : 0.08; const prev = pts[pts.length - 1];
      if (!prev || f.s0 - Tp > prev.t + 0.12) {   // push from a still crouch (Yb, v 0) -> takeoff (y0, v0); monotone Hermite needs y0 - Yb >= v0 Tp / 3
        let Yb = Math.min(yT(f.s0 - Tp), y0 - 1.15 * v0 * Tp / 3); if (f.main) Yb = Math.min(Yb, f.apex - D); f.Yb = Yb;
        if (!prev) { const kn = W.K.filter(([t]) => t < f.s0 - Tp - 0.05).pop(); const tc = kn ? kn[0] : f.s0 - Tp - 0.25; pts.push({ t: tc, y: yT(tc), v: vT(tc) }); }
        pts.push({ t: f.s0 - Tp, y: Yb, v: 0 });
      }
      pts.push({ t: f.s0, y: y0, v: v0, f }, { t: f.s1, y: y1, v: v1 });
      const Ya = Math.min(yT(f.s1 + Ta), y1 - Math.max(f.main ? PH15.absorb * PH15.upm : 0.3, -1.15 * v1 * Ta / 3)); f.Ya = Ya;
      pts.push({ t: f.s1 + Ta, y: Ya, v: 0 });
    }
    if (pts.length) { const tr = pts[pts.length - 1].t + PH15.Trec; pts.push({ t: tr, y: yT(tr), v: vT(tr) }); }
    const herm = (A, B, t) => { const h = B.t - A.t, s = (t - A.t) / h, s2 = s * s, s3 = s2 * s; return (2 * s3 - 3 * s2 + 1) * A.y + (s3 - 2 * s2 + s) * h * A.v + (-2 * s3 + 3 * s2) * B.y + (s3 - s2) * h * B.v; };
    const Y = (t) => { if (!pts.length || t <= pts[0].t || t >= pts[pts.length - 1].t) return null; let i = 0; while (t >= pts[i + 1].t) i++; const A = pts[i];
      if (A.f) { const u = t - A.t, f = A.f; return f.y0 + f.c0 + f.vc0 * u - gw * u * u / 2 - cAt(t); } return herm(A, pts[i + 1], t); };
    plan = { pts, Y, yT };
  }
  const state = (t) => { const m = xz(t); let y = 0;
    if (plan) { const Yt = plan.Y(t); if (Yt !== null) y = Yt - plan.yT(t);
      for (const f of flights) if (t > f.s0 && t < f.s1) { const a = xz(f.s0), b = xz(f.s1), k = (t - f.s0) / (f.s1 - f.s0); m.x = a.x + (b.x - a.x) * k; m.z = a.z + (b.z - a.z) * k; } }
    m.y = y; return m; };
  const info = { S, th2: th2 * 57.3, th: th * 57.3, natural: nat.map(Math.round), end: E, flights: flights.map((f) => ({ s: [f.s0, f.s1].map((x) => +x.toFixed(3)), T: +f.T.toFixed(3), apexCm: +((f.apex - f.y0) / PH15.upm * 100).toFixed(1),
    Yb: f.Yb != null ? +f.Yb.toFixed(2) : null, Ya: +f.Ya.toFixed(2), y0: +f.y0.toFixed(2), v0: +f.v0.toFixed(1), v1: +f.v1.toFixed(1), vc0: +f.vc0.toFixed(1) })), pts: plan ? plan.pts.map((p) => [+p.t.toFixed(3), +p.y.toFixed(2), +p.v.toFixed(1)]) : null };
  return { state, info };
}

/** song t -> take tau: strikes snapped onto the beat grid (step = grid beats), first knot (tA, 0) */
function beatWarp(clip, tA, tEnd, grid, cfg_rate) {
  const K = [[tA, 0]]; let tPrev = tA, bPrev = -1e9; const used = [];
  for (const s of clip.strikes) {
    const tn = tPrev + (s.t - K[K.length - 1][1]);            // naive: real time from the last knot
    let b = Math.round(T.beatAt(tn) / grid) * grid; if (b <= bPrev) b = bPrev + grid;
    let tb = T.beat(b);
    const rate = (s.t - K[K.length - 1][1]) / (tb - K[K.length - 1][0]);
    if (rate < cfg_rate[0] || rate > cfg_rate[1] || tb <= K[K.length - 1][0] + 0.12) continue;   // a strike that does not fit the grid: free
    if (tb > tEnd + 0.4) break;
    K.push([tb, s.t]); tPrev = tb; bPrev = b; used.push({ foot: s.foot, tau: s.t, t: tb, beat: b });
  }
  // past the last snapped strike: carry on at real time
  const L = K[K.length - 1]; K.push([L[0] + 1, L[1] + 1]);
  return { f: monotone(K), K, used };
}

/**
 * The mocap track view for hero n over its built base MotionTrack. go = the v44 step-off (song s). Returns an object usable
 * everywhere a MotionTrack is (state / contacts / contactAt / footfalls), with .mb info for logs.
 */
function mocapTrack(base, lib, n, go, unit, fig = null) {
  const cfg = MX[n], clip = lib.clips[cfg.clip]; if (!clip) throw new Error('walkMix: missing clip ' + cfg.clip);
  const tA = go - cfg.lead, tEnd = MX.end, fps = clip.fps, N = clip.n;
  const W = beatWarp(clip, tA, tEnd, cfg.grid, cfg.rate || MX.rate);
  if (PH.r15 && PH.heroes.includes(n)) physWarp15(W, clip, fps, N); else if (PH.on && PH.heroes.includes(n)) physWarp(W, clip, fps, N);   // (motion_r14 / r15)
  const tau = (t) => Math.max(0, Math.min((N - 1) / fps, W.f(t)));
  // trajectory (design units, our axes) at take time tau (linear between frames)
  const TR = clip.traj; const trajAt = (tu) => { const f = Math.max(0, Math.min(N - 1, tu * fps)), i = Math.min(N - 2, Math.floor(f)), a = f - i, A = TR[i], B = TR[i + 1];
    return [A[0] + (B[0] - A[0]) * a, A[1] + (B[1] - A[1]) * a, A[2] + wrapPi(B[2] - A[2]) * a]; };
  // rotation: the take's overall travel onto the base path's travel over the same song window (falls back to facing for short travel)
  const s0 = base.state(tA), s1 = base.state(Math.min(tEnd, base.t1)); const tauEnd = tau(tEnd);
  const p0 = trajAt(0), p1 = trajAt(tauEnd); const dm = [p1[0] - p0[0], p1[1] - p0[1]], db = [s1.x - s0.x, s1.z - s0.z];
  const mlen = Math.hypot(dm[0], dm[1]) * unit;
  const th = mlen > 0.25 * Math.hypot(db[0], db[1]) && mlen > 8 ? Math.atan2(db[1], db[0]) - Math.atan2(dm[1], dm[0]) : wrapPi(s0.h - p0[2]);
  const c = Math.cos(th), sn = Math.sin(th);
  // formation: the root follows the hero's own v44 path (lanes, stagger: what the camera was keyed to) on a SLOWED clock
  // (MX.pace = the fastest take's travel / its path's length, shared by all three), plus the take's own surge and sway
  // around its smoothed track (the steps); takes slower than the pace glide a little (the foot locks absorb it)
  const TS = [0, 1].map((k) => { const sg = 8, R = 24, out = []; for (let i = 0; i < N; i++) { let a = 0, w = 0; for (let j = -R; j <= R; j++) { const q = TR[Math.max(0, Math.min(N - 1, i + j))]; const g = Math.exp(-0.5 * (j / sg) ** 2); a += g * q[k]; w += g; } out.push(a / w); } return out; });
  const smAt = (tu) => { const f = Math.max(0, Math.min(N - 1, tu * fps)), i = Math.min(N - 2, Math.floor(f)), a = f - i; return [TS[0][i] + (TS[0][i + 1] - TS[0][i]) * a, TS[1][i] + (TS[1][i + 1] - TS[1][i]) * a]; };
  const pace = MX.pace ?? 1;
  const mState = (t) => { const tu = tau(t), p = trajAt(tu), q = smAt(tu); const dx = (p[0] - q[0]) * unit, dz = (p[1] - q[1]) * unit;
    // group progress = the LEAD hero's path on the slowed clock; each hero keeps its real-clock offset from the lead (lanes, stagger)
    const tr = Math.min(base.t1, t), ts = Math.min(base.t1, tA + pace * (t - tA)), L = MX.lead, B = base.state(tr);
    const x = L ? L.state(ts).x + B.x - L.state(tr).x : base.state(ts).x;
    const sp = spreadAt(n, t, go);
    return { tu, x: x + c * dx - sn * dz + sp[0], z: B.z + sn * dx + c * dz + sp[1], h: p[2] + th }; };
  const src = (tu, w) => ({ k: 'clip', c: cfg.clip, u: Math.min(1, tu * fps / (N - 1)), w, ...(R15K ? { K: R15K } : {}) });
  // contacts: base intervals before tA, the take's after (song time through the inverse warp), merged across tA
  const inv = (tu) => { let lo = tA - 1, hi = tEnd + 3; for (let k = 0; k < 50; k++) { const m = (lo + hi) / 2; if (W.f(m) < tu) lo = m; else hi = m; } return (lo + hi) / 2; };
  const C = { R: [], L: [] }; const tLast = Math.max(base.t1, tEnd + 0.5);
  for (const sd of ['R', 'L']) {
    for (const iv of base.contacts[sd]) if (iv.t0 < tA) C[sd].push({ ...iv, t1: Math.min(iv.t1, tA) });
    for (const [a, b] of clip.contacts[sd]) {
      const ta = a <= 0 ? tA : inv(a * (N - 1) / fps), tb = b >= 1 ? tLast : inv(b * (N - 1) / fps); if (tb <= tA || ta >= tLast) continue;
      const prev = C[sd][C[sd].length - 1];
      if (prev && Math.abs(prev.t1 - Math.max(tA, ta)) < 0.02 && a <= 0) { prev.t1 = tb; continue; }   // standing through the switch: one lock
      const i0 = 100000 + Math.round((ta - tA) / DTS); C[sd].push({ i0, i1: i0 + Math.round((tb - ta) / DTS), t0: Math.max(tA, ta), t1: tb, lockT: Math.max(tA, ta) });
    }
  }
  const view = Object.create(base); view.id = null; view.contacts = C; view.t1 = tLast;
  const R15 = PH.r15 ? root15(base, clip, n, tA, tau, trajAt, smAt, unit, W, th, fig) : null;   // (motion_r15)
  const mS = R15 ? R15.state : mState;
  // (motion_r15) a longer stride is a bigger leg swing, not only more root travel: scale the take's leg rotations about its mean pose by S
  // (clips.js scaleGaitPose, arms untouched) so each stance's pelvis excursion stays within reach (the jumping heroes keep their poses)
  const R15K = R15 && !PH.heroes.includes(n) && Math.abs(R15.info.S - 1) > 0.05 ? { leg: R15.info.S, arm: 1, rootY: 1 } : null;
  view.state = (t) => {
    if (t < tA) return base.state(t);
    const b = base.state(Math.min(t, base.t1)), m = mS(t), w = smooth((t - tA) / cfg.fade);
    const m2 = mS(t + 0.02), m1 = mS(t - 0.02); const v = Math.hypot(m2.x - m1.x, m2.z - m1.z) / 0.04;
    const air = !clip.contacts.R.some(([a, bb]) => m.tu * fps / (N - 1) >= a && m.tu * fps / (N - 1) < bb) && !clip.contacts.L.some(([a, bb]) => m.tu * fps / (N - 1) >= a && m.tu * fps / (N - 1) < bb);
    if (w >= 1) return { t, x: m.x, y: m.y || 0, z: m.z, h: m.h, v, ph: 0, f: 0, ax: 0, az: 0, src: [src(m.tu, 1)], air, idx: 0, hR: null, hL: null, land: undefined };
    return { ...b, t, x: b.x + (m.x - b.x) * w, y: b.y * (1 - w) + (m.y || 0) * w, z: b.z + (m.z - b.z) * w, h: b.h + wrapPi(m.h - b.h) * w, v: b.v + (v - b.v) * w, ax: b.ax * (1 - w), az: b.az * (1 - w),
      src: [...b.src.map((q) => ({ ...q, w: q.w * (1 - w) })), src(m.tu, w)], air: false };
  };
  view.mb = { tA, th, warp: W.used, phys: W.phys, tauEnd, travel: mlen, fps, pathLen: Math.hypot(db[0], db[1]), tau, clip: cfg.clip, r15: R15 && R15.info };
  return view;
}

/** setup hook (turn.js, after the walk tracks are built): every hero's track -> its mix view; Charlie's acoustic to the front */
export async function mixSetup(MO) {
  await addClips(MO.R.clips); keyAClips(MO.R.clips.clips);
  const H = ['jade', 'charlie', 'max'], base = Object.fromEntries(H.map((n) => [n, MO.tr[n]]));
  MX.pace = 1; const pre = Object.fromEntries(H.map((n) => [n, mocapTrack(base[n], MO.R.clips, n, MO.paths[n].go, MO.F[n].unit, MO.F[n]).mb]));
  const ratio = (n) => pre[n].travel / Math.max(1, pre[n].pathLen); MX.pace = Math.min(1, Math.max(...H.map(ratio))); MX.lead = base.jade;
  console.log(`[engine] [walk mix] spread ${SPREAD ? JSON.stringify(MX.spread) : 'off'}; pace ${MX.pace.toFixed(2)} (take travel / path: ${H.map((n) => n + ' ' + pre[n].travel.toFixed(0) + '/' + pre[n].pathLen.toFixed(0)).join(', ')})`);
  for (const n of H) {
    const v = mocapTrack(base[n], MO.R.clips, n, MO.paths[n].go, MO.F[n].unit, MO.F[n]); MO.tr[n] = v;
    if (v.mb.r15) console.log(`[engine] [walk mix] phys r15 ${n}: ${JSON.stringify(v.mb.r15)}${v.mb.phys ? ' warp ' + JSON.stringify(v.mb.phys) : ''}`);
    if (v.mb.phys) console.log(`[engine] [walk mix] phys r14 ${n}: rAir ${PH.rAir} flights ${JSON.stringify(v.mb.phys.map((p) => ({ take: p.take.map((x) => +x.toFixed(3)), song: p.song.map((x) => +x.toFixed(3)), was: p.was.map((x) => +x.toFixed(3)) })))}`);
    console.log(`[engine] [walk mix] ${n}: tA ${v.mb.tA.toFixed(3)} rot ${(v.mb.th * 57.3).toFixed(0)} deg travel ${v.mb.travel.toFixed(0)} u, take 0..${v.mb.tauEnd.toFixed(2)} s; beats ${v.mb.warp.map((s) => s.foot + s.tau.toFixed(2) + '>' + s.t.toFixed(2)).join(' ')}`);
  }
  // Charlie plays his acoustic in front here (r10: slung on his back by default): while this turn poses him (t <= 86.7) the holder has
  // no 'slung' pose, so voxfig keeps it at the statue's playing position; outside that window (or without the flag) it is unchanged
  for (const k of ['charlie', 'charlieNH']) { const fig = MO.F[k], g = fig?.F?.items?.guitar; if (!g || !g.userData.slung) continue;
    const U = g.userData, slung = U.slung; let clk = -1; const ap = fig.apply.bind(fig);
    fig.apply = (tr, t, o) => { clk = t; return ap(tr, t, o); };
    Object.defineProperty(U, 'slung', { configurable: true, get: () => (clk >= 0 && clk <= 86.7 ? null : slung) }); }
  if (PH.r15) { let md = 1e9, mt = 0; for (let t = 82.4; t <= 86.4; t += 0.05) for (const [a, b] of [['jade', 'charlie'], ['charlie', 'max'], ['jade', 'max']]) { const A = MO.tr[a].state(t), B = MO.tr[b].state(t), d = Math.hypot(A.x - B.x, A.z - B.z); if (d < md) { md = d; mt = t + ' ' + a[0] + b[0]; } }
    console.log(`[engine] [walk mix] r15 min root distance ${md.toFixed(1)} u at ${mt}`); }
  console.log(`[engine] [walk mix] formation x/z: ${[82.5, 83.0, 83.5, 84.0, 84.5, 85.0, 85.5, 86.0, 86.4].map((t) => t + ' ' + H.map((n) => { const s = MO.tr[n].state(t); return n[0] + Math.round(s.x) + '/' + Math.round(s.z); }).join(',')).join('; ')}`);
  if (PH.r15) for (const k of ['jade', 'charlie', 'max', 'charlieNH']) if (MO.F[k]) MO.F[k].phys15 = true;   // (motion_r15) smooth pelvis drop, blended lock release (figure.js)
  MO.tw = null; MO.mix = true;
}

/** strum phase for voxfig 'chord' (picking hand = 2.6 px * sin(2 pi p)) from the take's strum signal through the hero's beat warp */
function strumP(MO, n) { const v = MO.tr[n].mb, S = STRUM.strum[n], fps = STRUM.fps;
  return (t) => { const f = Math.max(0, Math.min(S.length - 1, v.tau(t) * fps)), i = Math.min(S.length - 2, Math.floor(f)), z = S[i] + (S[i + 1] - S[i]) * (f - i);
    return ((Math.asin(Math.max(-1, Math.min(1, z))) / (2 * Math.PI)) + 1) % 1; }; }

/** layer hook (turn.js, after WL / WLOOK are built) */
export function mixLayers(WL, WLOOK, MO) {
  for (const n of ['jade', 'charlie', 'max']) WL[n] = WL[n].filter((L) => !(L.clip === 'dance' || L.clip === 'v48_tuck' || L.clip === 'hy_spin'));
  // Max: plays through the walk with the take's strum rhythm (replaces the procedural beat strum); the hit chords + neck-ups stay on top
  WL.max = WL.max.filter((L) => !(L.anim === 'chord' && L.t0 > 83.3 && L.t0 < 83.45));
  WL.max.unshift({ anim: 'chord', t0: MO.paths.max.go - 0.3, t1: MX.end + 0.5, fade: 0.3, mask: 'arms', p: strumP(MO, 'max') });
  // Jade: through the spin, D's arms are eased down / bent (a partial keyed layer; the jump itself keeps D's tucked arms)
  const C = MO.R.clips.clips; if (!C.mx_spin_arms) C.mx_spin_arms = keyedClip('mx_spin_arms', [[0, { shoulderR: [-42, 0, 22], elbowR: [0, 0, 75], shoulderL: [42, 0, 22], elbowL: [0, 0, 75] }], [1, { shoulderR: [-42, 0, 22], elbowR: [0, 0, 75], shoulderL: [42, 0, 22], elbowL: [0, 0, 75] }]]);
  const songAt = (n, tu) => { let lo = 81, hi = 88; for (let k = 0; k < 40; k++) { const m = (lo + hi) / 2; if (MO.tr[n].mb.tau(m) < tu) lo = m; else hi = m; } return (lo + hi) / 2; };
  const s0 = songAt('jade', MX.spinTau[0]), s1 = songAt('jade', MX.spinTau[1]), aw = MX.spinArms;
  WL.jade.unshift({ clip: 'mx_spin_arms', t0: s0, t1: s1, fade: 0.15, mask: { shoulderR: aw, elbowR: aw, shoulderL: aw, elbowL: aw }, p: () => 0.5 });
  console.log(`[engine] [walk mix] jade spin arms ${s0.toFixed(2)}-${s1.toFixed(2)}`);
  const [f0, f1] = KA.flings[1]; WL.max.push({ clip: 'ka_fling', t0: f0, t1: f1, fade: 0.07, mask: { shoulderR: 1, elbowR: 1, head: 0.6 }, p: (t) => (t - f0) / (f1 - f0) });   // (keyA) arm flung up after the last chord
  // Charlie: plays too (fretting hand stays on the neck); the talk goes; throws / catches only take the right arm (+ a little body / head)
  WL.charlie = WL.charlie.filter((L) => L.clip !== 'talk').map((L) => (L.anim === 'throw' ? { ...L, mask: L.mask === 'upper' ? { shoulderR: 1, elbowR: 1, body: 0.5, head: 0.5 } : { shoulderR: 1, elbowR: 1 } } : L));
  WL.charlie.unshift({ anim: 'chord', t0: MO.paths.charlie.go - 0.6, t1: MX.end + 0.5, fade: 0.3, mask: 'arms', p: strumP(MO, 'charlie') });
  console.log(`[engine] [walk mix] layers: jade ${WL.jade.length}, charlie ${WL.charlie.length}, max ${WL.max.length}`);
}
