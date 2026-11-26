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
import { JOINTS, EXN, keyedClip } from './clips.js';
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
function mocapTrack(base, lib, n, go, unit) {
  const cfg = MX[n], clip = lib.clips[cfg.clip]; if (!clip) throw new Error('walkMix: missing clip ' + cfg.clip);
  const tA = go - cfg.lead, tEnd = MX.end, fps = clip.fps, N = clip.n;
  const W = beatWarp(clip, tA, tEnd, cfg.grid, cfg.rate || MX.rate), tau = (t) => Math.max(0, Math.min((N - 1) / fps, W.f(t)));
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
  const src = (tu, w) => ({ k: 'clip', c: cfg.clip, u: Math.min(1, tu * fps / (N - 1)), w });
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
  view.state = (t) => {
    if (t < tA) return base.state(t);
    const b = base.state(Math.min(t, base.t1)), m = mState(t), w = smooth((t - tA) / cfg.fade);
    const m2 = mState(t + 0.02), m1 = mState(t - 0.02); const v = Math.hypot(m2.x - m1.x, m2.z - m1.z) / 0.04;
    const air = !clip.contacts.R.some(([a, bb]) => m.tu * fps / (N - 1) >= a && m.tu * fps / (N - 1) < bb) && !clip.contacts.L.some(([a, bb]) => m.tu * fps / (N - 1) >= a && m.tu * fps / (N - 1) < bb);
    if (w >= 1) return { t, x: m.x, y: 0, z: m.z, h: m.h, v, ph: 0, f: 0, ax: 0, az: 0, src: [src(m.tu, 1)], air, idx: 0, hR: null, hL: null, land: undefined };
    return { ...b, t, x: b.x + (m.x - b.x) * w, y: b.y * (1 - w), z: b.z + (m.z - b.z) * w, h: b.h + wrapPi(m.h - b.h) * w, v: b.v + (v - b.v) * w, ax: b.ax * (1 - w), az: b.az * (1 - w),
      src: [...b.src.map((q) => ({ ...q, w: q.w * (1 - w) })), src(m.tu, w)], air: false };
  };
  view.mb = { tA, th, warp: W.used, tauEnd, travel: mlen, fps, pathLen: Math.hypot(db[0], db[1]), tau, clip: cfg.clip };
  return view;
}

/** setup hook (turn.js, after the walk tracks are built): every hero's track -> its mix view; Charlie's acoustic to the front */
export async function mixSetup(MO) {
  await addClips(MO.R.clips); keyAClips(MO.R.clips.clips);
  const H = ['jade', 'charlie', 'max'], base = Object.fromEntries(H.map((n) => [n, MO.tr[n]]));
  MX.pace = 1; const pre = Object.fromEntries(H.map((n) => [n, mocapTrack(base[n], MO.R.clips, n, MO.paths[n].go, MO.F[n].unit).mb]));
  const ratio = (n) => pre[n].travel / Math.max(1, pre[n].pathLen); MX.pace = Math.min(1, Math.max(...H.map(ratio))); MX.lead = base.jade;
  console.log(`[engine] [walk mix] spread ${SPREAD ? JSON.stringify(MX.spread) : 'off'}; pace ${MX.pace.toFixed(2)} (take travel / path: ${H.map((n) => n + ' ' + pre[n].travel.toFixed(0) + '/' + pre[n].pathLen.toFixed(0)).join(', ')})`);
  for (const n of H) {
    const v = mocapTrack(base[n], MO.R.clips, n, MO.paths[n].go, MO.F[n].unit); MO.tr[n] = v;
    console.log(`[engine] [walk mix] ${n}: tA ${v.mb.tA.toFixed(3)} rot ${(v.mb.th * 57.3).toFixed(0)} deg travel ${v.mb.travel.toFixed(0)} u, take 0..${v.mb.tauEnd.toFixed(2)} s; beats ${v.mb.warp.map((s) => s.foot + s.tau.toFixed(2) + '>' + s.t.toFixed(2)).join(' ')}`);
  }
  // Charlie plays his acoustic in front here (r10: slung on his back by default): while this turn poses him (t <= 86.7) the holder has
  // no 'slung' pose, so voxfig keeps it at the statue's playing position; outside that window (or without the flag) it is unchanged
  for (const k of ['charlie', 'charlieNH']) { const fig = MO.F[k], g = fig?.F?.items?.guitar; if (!g || !g.userData.slung) continue;
    const U = g.userData, slung = U.slung; let clk = -1; const ap = fig.apply.bind(fig);
    fig.apply = (tr, t, o) => { clk = t; return ap(tr, t, o); };
    Object.defineProperty(U, 'slung', { configurable: true, get: () => (clk >= 0 && clk <= 86.7 ? null : slung) }); }
  console.log(`[engine] [walk mix] formation x/z: ${[82.5, 83.0, 83.5, 84.0, 84.5, 85.0, 85.5, 86.0, 86.4].map((t) => t + ' ' + H.map((n) => { const s = MO.tr[n].state(t); return n[0] + Math.round(s.x) + '/' + Math.round(s.z); }).join(',')).join('; ')}`);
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
