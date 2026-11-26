// (walk_mocapB, 2026-11-25) VIDEO MOCAP walk-dance for the r10 heroes in act3.turn (~82.0-86.6): GVHMR (video -> SMPL) on the
// walkref_r12 video-model reference clips, retargeted offline by tools/motion/mocapB_extract.mjs -> assets/mocap/mocapB/mocapB_rig.json
// (checkpoint engine/checkpoints/walk_mocapB.md). OPT-IN: ?walk=mocapB (render.js --walk mocapB), meant with --cast r10 --pants v1.
// Nothing imports this unless act3/turn.js sees the flag.
//
// Each hero's take is one PERFORMANCE clip (body only) + a trajectory (pelvis ground track + facing). A track VIEW over the v44/v48
// MotionTrack (same landing, same step-off) switches to it at the step-off:
//   - time warp song t -> take tau: the take's footfalls are snapped to the beat grid (one strike per beat, or per half beat when the
//     take steps faster), monotone cubic between them, rate clamped
//   - root: the v44 paths on a slowed shared clock (MB.pace = the fastest take's travel / its path; lanes + stagger kept on the real
//     clock) + the take's own surge / sway around its smoothed track, its facing rotated onto the path (or the hero's heading)
//   - contacts from the take (GVHMR static-joint logits | low + slow feet), so MotionFigure's foot locks / leg IK plant them; the
//     pants_r12 hooks (--pants v1: knees over toes, feet >= 0.8 hip width) keep the feet under the hips
//   - layers: the story actions (Jade's flicks, Charlie's hat, Max's chords) stay; the UAL groove and the procedural twirl go
//     (the take has its own groove and jump); Max holds a chord on the Strat in between (his arms stay ours, the guitar needs them)
import * as T from '../../show/timing.js';
import { JOINTS, EXN } from './clips.js';

export const WALK_MB = (() => { try { return new URLSearchParams(globalThis.location?.search || '').get('walk') === 'mocapB'; } catch (e) { return false; } })();
const ROW = JOINTS.length * 4 + 3 + 2 + 2;
const DTS = 1 / 240;
const smooth = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
const wrapPi = (a) => Math.atan2(Math.sin(a), Math.cos(a));

/** per hero: clip, song start tA (s before the step-off), the blend in, the beat grid step (1 = a footfall per beat), take window */
export const MB = {
  jade: { clip: 'mb_jade', lead: 0.25, fade: 0.3, grid: 1 },
  charlie: { clip: 'mb_charlie', lead: 0.25, fade: 0.3, grid: 1 },
  max: { clip: 'mb_max', lead: 0.25, fade: 0.3, grid: 1 },
  end: 86.6, rate: [0.6, 1.7], pace: null, lead: null,   // pace: set at setup (shared slowed clock on the v44 paths)
};

async function addClips(lib, url = '/assets/mocap/mocapB/mocapB_rig.json') {
  if (lib._mocapB) return lib;
  const json = await (await fetch(url, { cache: 'no-store' })).json();
  for (const [name, c] of Object.entries(json.clips)) {
    if (lib.clips[name]) continue;
    const data = new Float32Array(c.frames.length * ROW); c.frames.forEach((r, i) => data.set(r, i * ROW));
    let exData = null; if (c.ex && c.ex.length === c.frames.length) { exData = new Float32Array(c.ex.length * EXN); c.ex.forEach((r, i) => exData.set(r, i * EXN)); }
    lib.clips[name] = { ...c, name, frames: undefined, ex: undefined, data, exData };
  }
  lib._mocapB = true; lib._mocapBmeta = json.meta; return lib;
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
function beatWarp(clip, tA, tEnd, grid) {
  const K = [[tA, 0]]; let tPrev = tA, bPrev = -1e9; const used = [];
  for (const s of clip.strikes) {
    const tn = tPrev + (s.t - K[K.length - 1][1]);            // naive: real time from the last knot
    let b = Math.round(T.beatAt(tn) / grid) * grid; if (b <= bPrev) b = bPrev + grid;
    let tb = T.beat(b);
    const rate = (s.t - K[K.length - 1][1]) / (tb - K[K.length - 1][0]);
    if (rate < MB.rate[0] || rate > MB.rate[1] || tb <= K[K.length - 1][0] + 0.12) continue;   // a strike that does not fit the grid: free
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
  const cfg = MB[n], clip = lib.clips[cfg.clip]; if (!clip) throw new Error('mocapB: missing clip ' + cfg.clip);
  const tA = go - cfg.lead, tEnd = MB.end, fps = clip.fps, N = clip.n;
  const W = beatWarp(clip, tA, tEnd, cfg.grid), tau = (t) => Math.max(0, Math.min((N - 1) / fps, W.f(t)));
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
  // (MB.pace = the fastest take's travel / its path's length, shared by all three), plus the take's own surge and sway
  // around its smoothed track (the steps); takes slower than the pace glide a little (the foot locks absorb it)
  const TS = [0, 1].map((k) => { const sg = 8, R = 24, out = []; for (let i = 0; i < N; i++) { let a = 0, w = 0; for (let j = -R; j <= R; j++) { const q = TR[Math.max(0, Math.min(N - 1, i + j))]; const g = Math.exp(-0.5 * (j / sg) ** 2); a += g * q[k]; w += g; } out.push(a / w); } return out; });
  const smAt = (tu) => { const f = Math.max(0, Math.min(N - 1, tu * fps)), i = Math.min(N - 2, Math.floor(f)), a = f - i; return [TS[0][i] + (TS[0][i + 1] - TS[0][i]) * a, TS[1][i] + (TS[1][i + 1] - TS[1][i]) * a]; };
  const pace = MB.pace ?? 1;
  const mState = (t) => { const tu = tau(t), p = trajAt(tu), q = smAt(tu); const dx = (p[0] - q[0]) * unit, dz = (p[1] - q[1]) * unit;
    // group progress = the LEAD hero's path on the slowed clock; each hero keeps its real-clock offset from the lead (lanes, stagger)
    const tr = Math.min(base.t1, t), ts = Math.min(base.t1, tA + pace * (t - tA)), L = MB.lead, B = base.state(tr);
    const x = L ? L.state(ts).x + B.x - L.state(tr).x : base.state(ts).x;
    return { tu, x: x + c * dx - sn * dz, z: B.z + sn * dx + c * dz, h: p[2] + th }; };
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
  view.mb = { tA, th, warp: W.used, tauEnd, travel: mlen, fps, pathLen: Math.hypot(db[0], db[1]) };
  return view;
}

/** setup hook (turn.js, after the walk tracks are built): every hero's track -> its mocap view; the procedural twirl wrap goes */
export async function mocapBSetup(MO) {
  await addClips(MO.R.clips);
  const H = ['jade', 'charlie', 'max'], base = Object.fromEntries(H.map((n) => [n, MO.tr[n]]));
  // pass 1: each take's travel over its window vs its v44 path length -> one shared pace (the fastest take's), so the formation holds
  MB.pace = 1; const pre = Object.fromEntries(H.map((n) => [n, mocapTrack(base[n], MO.R.clips, n, MO.paths[n].go, MO.F[n].unit).mb]));
  const ratio = (n) => pre[n].travel / Math.max(1, pre[n].pathLen); MB.pace = Math.min(1, Math.max(...H.map(ratio))); MB.lead = base.jade;
  console.log(`[engine] [walk mocapB] pace ${MB.pace.toFixed(2)} (take travel / path: ${H.map((n) => n + ' ' + pre[n].travel.toFixed(0) + '/' + pre[n].pathLen.toFixed(0)).join(', ')})`);
  for (const n of H) {
    const v = mocapTrack(base[n], MO.R.clips, n, MO.paths[n].go, MO.F[n].unit); MO.tr[n] = v;
    console.log(`[engine] [walk mocapB] ${n}: tA ${v.mb.tA.toFixed(3)} rot ${(v.mb.th * 57.3).toFixed(0)} deg travel ${v.mb.travel.toFixed(0)} u, take 0..${v.mb.tauEnd.toFixed(2)} s; beats ${v.mb.warp.map((s) => s.foot + s.tau.toFixed(2) + '>' + s.t.toFixed(2)).join(' ')}`);
  }
  MO.tw = null; MO.mocapB = true;
}

/** layer hook (turn.js, after WL / WLOOK are built): drop the UAL groove and the twirl tuck / spin; Max holds a chord between actions */
export function mocapBLayers(WL, WLOOK, MO) {
  for (const n of ['jade', 'charlie', 'max']) WL[n] = WL[n].filter((L) => !(L.clip === 'dance' || L.clip === 'v48_tuck' || L.clip === 'hy_spin'));
  WL.max.unshift({ anim: 'chord', t0: MO.paths.max.go - 0.3, t1: MB.end + 0.5, fade: 0.3, mask: 'arms', p: () => 0.75 });
}
