// (v48_walk, DANCE_V48) Beat-locked dance library for the 3D heroes (built for Jade; works on any voxfig figure).
// Jade on v4.7: "just wondering if her choreography while they're playing could be better, like dance moves as good as the shots in
// rare earth techno remix" (rare-earth sd12/sd14/sd17/sd18: sharp K-pop moves on every beat, head snaps, a point move, hands by the
// face, a strong finishing pose). Procedural, so it needs no mocap licence; every move is a function of the MEASURED beat grid
// (show/timing.js beatAt, analysis/timing.json), so it stays on the accelerating tempo.
//
// Nothing changes until a scene calls it. Additive: no shared code is edited.
//   import { poseDance, routine, danceView } from '../../core/motion/dance48.js';
//   const SPEC = routine(149.79, 154.26, { accents: [151.2, 152.9], finishAt: 154.0 });   // or write the spec by hand (below)
//   // voxfig-driven scenes (placeHero / Actor.set): pose with the scene's anim first, then
//   poseDance(F, t, SPEC);                        // F = the voxfig figure (figOf(group)); sets joints + bob + spin
//   // MotionFigure scenes (fig.apply with IK legs): upper body only, and the bounce / spin through a track view
//   fig.apply(danceView(track, SPEC), t, opts); poseDance(fig.F, t, SPEC, { upperOnly: true });
//
// SPEC = [ { move: 'groove' | 'twostep' | 'frame', t0, t1, fade = 0.25 },          continuous, loop on the beat
//          { move: 'point' | 'finish' | 'hit', at, hold = 0.35, attack = 0.06, release = 0.18, side: 'R' | 'L' },   accents (snap in)
//          { move: 'spin', t0, t1, hop = 0 } ]                                       a 360 on the spot (arms out, one knee tucked)
// Moves: groove = knee bounce on every beat + a shoulder roll on alternate beats + head bob; twostep = side steps on the beat with both
// arms up in a V, swaying one cycle per 2 beats; frame = both hands up by the face, head-tilt snaps on each beat (the K-pop "cute" move;
// the figures have no fingers, so no open/close flashes); point = the sharp K-pop point (arm out-up on the diagonal, other fist at the
// chest, head snapped toward it, weight on one leg); hit = a down-beat chest pop (both fists in, chin down); finish = one arm straight up,
// other hand on the hip, chin up.
// Canon: pencils stay in her hands (the pose never touches the items), so hair-down Jade keeps her pencils; with the bun (empty hands)
// the same moves work. Callers choose the variant as before.
import * as THREE from 'three';
import * as T from '../../show/timing.js';

/** ONE-LINE SWITCH: null = poseDance / danceView are no-ops, so wiring can be merged before it is switched on */
export const DANCE_V48 = 'on';

const D = Math.PI / 180;
const sm = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const clamp01 = (x) => Math.max(0, Math.min(1, x));
const beat = (t) => { const b = T.beatAt(t); const k = Math.floor(b); return { b, k, ph: b - k }; };
const dipOf = (ph) => { const c = 0.5 + 0.5 * Math.cos(2 * Math.PI * ph); return c * c; };   // 1 on the beat, 0 on the off-beat

// pose maps: { joint: [z, x, y] } in degrees (voxfig set() order: z = swing forward / up, x = out / roll, y = twist) + bob (design px, < 0 = down).
// Note the x sign: the roll is applied after the swing, so 'outward' is -x (R) / +x (L) for an arm below the shoulder and +x (R) / -x (L) above it.
const MOVES = {
  groove(t) { const { k, ph } = beat(t); const d = dipOf(ph); const sd = k % 2 ? 1 : -1; const r = Math.sin(Math.PI * ph);
    return { bob: -2.6 * d, kneeR: [-24 * d], kneeL: [-24 * d], hipR: [13 * d], hipL: [13 * d], body: [-5 * d, 0, 9 * sd * r], head: [-9 * d, 6 * sd * r, 4 * sd * r],
      shoulderR: [18 + 10 * d + (sd > 0 ? 24 * r : 0), -12 - (sd > 0 ? 10 * r : 0)], shoulderL: [18 + 10 * d + (sd < 0 ? 24 * r : 0), 12 + (sd < 0 ? 10 * r : 0)], elbowR: [55 + 25 * d], elbowL: [55 + 25 * d] }; },
  twostep(t) { const { b, k, ph } = beat(t); const d = dipOf(ph); const sd = k % 2 ? 1 : -1; const s = Math.sin(Math.PI * b);
    return { bob: -1.6 * d, hipR: [sd > 0 ? 14 * d : 2], kneeR: [sd > 0 ? -22 * d : -4], hipL: [sd < 0 ? 14 * d : 2], kneeL: [sd < 0 ? -22 * d : -4], body: [-2, 0, 10 * s], head: [4, 6 * s, -6 * s],
      shoulderR: [160, 30 - 14 * s], elbowR: [16], shoulderL: [160, -30 - 14 * s], elbowL: [16] }; },
  frame(t) { const { k, ph } = beat(t); const d = dipOf(ph); const sd = k % 2 ? 1 : -1; const e = sm(ph / 0.1);   // the tilt snaps to the new side in 0.1 beat
    const tilt = 12 * (sd * e - sd * (1 - e));
    return { bob: -1.2 * d, kneeR: [-10 * d], kneeL: [-10 * d], shoulderR: [64, -22], elbowR: [138], shoulderL: [64, 22], elbowL: [138], head: [2, tilt, 0], body: [0, 0.3 * tilt, 0] }; },
  point() { return { bob: -0.8, shoulderR: [128, 36], elbowR: [0], shoulderL: [40, 24], elbowL: [112], body: [-4, 0, -16], head: [6, 0, -22], hipR: [4], kneeR: [0], hipL: [-6, 8], kneeL: [-24] }; },
  hit() { return { bob: -2.2, shoulderR: [48, -14], elbowR: [120], shoulderL: [48, 14], elbowL: [120], body: [-8], head: [-10], kneeR: [-18], kneeL: [-18], hipR: [10], hipL: [10] }; },
  finish() { return { bob: 0, shoulderR: [174, 10], elbowR: [0], shoulderL: [-22, 42], elbowL: [104], body: [5], head: [10], hipL: [0, 12], kneeL: [-4], hipR: [0, -2] }; },
  spin() { return { shoulderR: [10, -82], elbowR: [10], shoulderL: [10, 82], elbowL: [10], hipL: [30], kneeL: [-70], head: [6] }; },
};
const LOWER = new Set(['hipR', 'kneeR', 'hipL', 'kneeL', 'legs']);
function mirror(m) {   // R <-> L, and the out / twist components flip sign
  const o = { bob: m.bob };
  for (const [j, v] of Object.entries(m)) { if (j === 'bob') continue; const jj = j.endsWith('R') ? j.slice(0, -1) + 'L' : j.endsWith('L') ? j.slice(0, -1) + 'R' : j; o[jj] = [v[0] || 0, -(v[1] || 0), -(v[2] || 0)]; }
  return o;
}

/** the dance state at t: { cont: { map, w }, acc: { map, w }, yaw, hop } (pure in t) */
export function danceAt(t, spec) {
  if (!DANCE_V48 || !spec) return null;
  let cw = 0; const cmaps = []; let acc = null, aw = 0, yaw = 0, hop = 0;
  for (const S of spec) {
    if (S.t0 !== undefined && (S.move === 'groove' || S.move === 'twostep' || S.move === 'frame')) {
      const f = S.fade ?? 0.25; const w = Math.min(sm((t - S.t0) / f), 1 - sm((t - (S.t1 - f)) / f)); if (w <= 0) continue;
      cmaps.push([MOVES[S.move](t), w]); cw = Math.max(cw, w);
    } else if (S.move === 'spin') {
      if (t <= S.t0 || t >= S.t1) continue; const u = (t - S.t0) / (S.t1 - S.t0); const w = Math.min(sm(u / 0.2), sm((1 - u) / 0.2));
      yaw = 2 * Math.PI * sm(u) * (S.dir ?? 1); hop = (S.hop || 0) * Math.sin(Math.PI * u);
      if (w > aw) { aw = w; acc = MOVES.spin(t); }
    } else if (S.at !== undefined) {
      const a = S.attack ?? 0.06, h = S.hold ?? (S.move === 'finish' ? 9 : 0.35), r = S.release ?? 0.18;
      const w = t < S.at - a ? 0 : t < S.at ? sm((t - (S.at - a)) / a) : t < S.at + h ? 1 : 1 - sm((t - S.at - h) / r); if (w <= 0) continue;
      if (w > aw) { aw = w; const m = MOVES[S.move](t); acc = S.side === 'L' ? mirror(m) : m; }
    }
  }
  // continuous moves cross-fade: weighted average of their angles
  let cmap = null;
  if (cmaps.length === 1) cmap = cmaps[0][0];
  else if (cmaps.length > 1) { cmap = { bob: 0 }; const tot = cmaps.reduce((s, [, w]) => s + w, 0);
    for (const [m, w] of cmaps) for (const [j, v] of Object.entries(m)) { if (j === 'bob') { cmap.bob += v * w / tot; continue; } const o = (cmap[j] ||= [0, 0, 0]); for (let i = 0; i < 3; i++) o[i] += (v[i] || 0) * w / tot; } }
  return { cont: { map: cmap, w: cw }, acc: { map: acc, w: aw }, yaw, hop };
}

const _e = new THREE.Euler(), _q = new THREE.Quaternion();
const toQ = (v) => _q.setFromEuler(_e.set((v[1] || 0) * D, (v[2] || 0) * D, (v[0] || 0) * D));
/**
 * Pose a voxfig figure F (after its scene pose) with the dance at t. opts: { upperOnly (MotionFigure: legs stay with the IK),
 * weight (0..1 global), spin = true (apply the spin yaw to F.root) }. Returns the dance state (or null).
 */
export function poseDance(F, t, spec, opts = {}) {
  const st = danceAt(t, spec); if (!st || !F?.J) return st;
  const W = opts.weight ?? 1; const up = !!opts.upperOnly;
  for (const [layer, wl] of [[st.cont.map, st.cont.w], [st.acc.map, st.acc.w]]) {
    if (!layer || wl <= 0) continue;
    for (const [j, v] of Object.entries(layer)) { if (j === 'bob' || (up && LOWER.has(j)) || !F.J[j]) continue; F.J[j].quaternion.slerp(toQ(v), Math.min(1, wl * W)); }
    if (!up && layer.bob) F.root.position.y += layer.bob * (F.model?.u ?? 1) * wl * W;
  }
  if (!up && opts.spin !== false) { if (st.yaw || F._dance48yaw) { F.root.rotation.y = st.yaw; F._dance48yaw = !!st.yaw; } if (st.hop) F.root.position.y += st.hop * (F.model?.u ?? 1); }
  return st;
}

/** a MotionTrack view for MotionFigure scenes: the bounce (dip on each beat while a continuous move plays) + the spin heading / hop */
export function danceView(track, spec, { dip = 3.2 } = {}) {
  if (!DANCE_V48 || !spec) return track;
  const w = Object.create(track); w.id = null;
  w.state = (t) => { const s = track.state(t); const st = danceAt(t, spec); if (!st) return s;
    const d = st.cont.w * dipOf(beat(t - 0.02).ph) * dip; return { ...s, y: s.y - d + st.hop, h: s.h + st.yaw }; };
  return w;
}

/**
 * A ready-made routine over [t0, t1] on the measured grid: groove, twostep on alternate 2-bar phrases, a point on each accent
 * (alternating sides), a spin one beat before the finish, the finish held to t1. opts: { accents: [t], finishAt, spin: true, frameBars: [] }
 */
export function routine(t0, t1, opts = {}) {
  const { accents = [], finishAt = null, spin = true } = opts; const S = [];
  const b0 = Math.ceil(T.beatAt(t0) - 1e-6), end = finishAt ? (spin ? T.beat(T.beatAt(finishAt) - 1) : finishAt) : t1;
  let ph = 0; for (let b = b0; T.beat(b) < end; b += 8, ph++) {
    const a = ph === 0 ? t0 : T.beat(b), z = Math.min(end, T.beat(b + 8)); S.push({ move: ph % 2 ? 'twostep' : 'groove', t0: a - (ph ? 0.12 : 0), t1: z + 0.12, fade: ph ? 0.24 : 0.2 });
  }
  accents.forEach((at, i) => S.push({ move: 'point', at, side: i % 2 ? 'L' : 'R' }));
  if (finishAt) { if (spin) S.push({ move: 'spin', t0: T.beat(T.beatAt(finishAt) - 1), t1: finishAt }); S.push({ move: 'finish', at: finishAt, hold: Math.max(0.1, t1 - finishAt) }); }
  return S;
}
export const DANCE_MOVES = Object.keys(MOVES);
