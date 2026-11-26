// motion2d: the shared 2D motion kit for the first half under `--art2d pl` (docs/half1_v3_brief.md, unit `core`).
//
// Importing this file does nothing (no THREE objects, no canvases, no Math.random). Everything is a pure function of its
// arguments, so frames can be rendered in any order. Only `new ContactFX(stage)` creates objects; it does so under
// quietRandom(), so it is safe in flag-only branches (still: only construct it when ART2D_PL / stage.dens > 1).
//
// ---------------------------------------------------------------- API (extend additively; never change a signature)
// Easing (u in 0..1, clamped):
//   linear, smooth, easeInQuad, easeOutQuad, easeInOutQuad, easeInCubic, easeOutCubic, easeInOutCubic, easeOutExpo,
//   easeOutBack(u, s = 1.70158)        overshoots 1 then settles (pops, arrivals)
//   easeInBack(u, s)                   pulls back first (anticipation before a dash)
//   spring(t, damping = 0.5, freq = 3) under-damped step response 0 -> 1, t in SECONDS; damping 0..1 (1 = no overshoot), freq in Hz
//   bounce(t, amp, damping, freq)      decaying offset around 0 (a settle after a pop / landing), t in seconds
//   clamp01(u), lerp(a, b, u), remap(t, a, b) -> 0..1, tween(t, t0, t1, a, b, ease)
// Grid:
//   snap(v, dens = 2)                  round to the pixel grid (dens fine pixels per world unit; stage.dens)
//   snapXY([x, y], dens)
// Jumps:
//   jumpArc(u, { h, anticip, hang, land })
//       u = 0..1 over the WHOLE action (crouch + air + landing). anticip / land = fractions of it spent on the ground
//       before / after (defaults 0.12 / 0.14); hang 0..1 = how long the apex floats (0 = parabola, default 0.35).
//   jumpArc(t, { t0, t1, h, anticip, hang, land })
//       time form for jumps whose take-off (t0) and touch-down (t1) are fixed by the choreography: anticip / land are
//       SECONDS before t0 / after t1 (defaults 0.10 / 0.12). The air time and positions at t0 / t1 are unchanged.
//       -> { y, phase, k, air, vy }   y = offset above the ground (0..h); phase = 'ground' | 'crouch' | 'rise' | 'apex' |
//          'fall' | 'land'; k = 0..1 progress inside the phase; air = 0..1 through the airborne part; vy = sign of motion.
//   jumpFrame(phase, map)              pick a frame from { crouch, rise, apex, fall, land, ground } with fallbacks
//                                      (old 2-frame jump strips: { rise: 0, fall: 1 })
// Runs:
//   runFrame(distance, strideUnits, frames, phase = 0)   frame of a run cycle from DISTANCE travelled (world units), so feet
//       do not slide: one full cycle (all `frames`) per `strideUnits`. Typical PixelLab 88 px heroes: STRIDE.run (see below).
//   runSpeedFps(speed, strideUnits, frames)              the fps a time-driven cycle would need at `speed` units / s
//   stagger(i, n, spread = 1, jitter = 0)                per-hero offset in 0..spread (hero 0 leads), optional hashed jitter
//   hash(n), hash2(a, b)                                 deterministic 0..1
// Camera (all return world units snapped to the grid):
//   makeFollow(targetFn, { t0, omega = 6, lookAhead = 0, maxLead = 40, step = 1/60, dens = 2 }) -> (t) => x
//       critically damped follow of targetFn(t) (a number) with velocity look-ahead (seconds of lead, capped at maxLead
//       units). Integrated from t0 on a fixed step and memoised, so any t gives the same answer in any order.
//   makeFollow2(targetFn -> [x, y], opts) -> (t) => [x, y]
//   traumaShake(t, events, { amp = 3, decay = 2.5, freq = 28, seed = 1, dens = 2, pow = 2 }) -> [dx, dy]
//       events: [time, ...] or [{ t, a = 1 }, ...]. trauma = sum of (a - decay * age), clamped 0..1; offset = amp * trauma^pow
//       * noise. NOTE PixelCamera rounds to its own grid (1 / cam.dens when set, see stage2d.js).
//   hitStop(t, events, { dur = 0.066, catchup = 0.10 })  time warp: holds at each event for `dur`, then catches up
//       smoothly over `catchup` (no jump cut, later timing unchanged). events: [time, ...] or [{ t, dur }, ...].
// Parallax:
//   parallax(camX, factor, { origin = 0, dens = 2 })     x offset to ADD to a layer drawn in world space so it scrolls at
//       `factor` of the camera speed (0 = glued to the screen, 1 = world-locked), snapped to the grid.
// Contact effects (2x pixel sprites, 0.5 world units per texel, graphite outline + paper-white body: read on paper and on black):
//   FX_KINDS = dust | land | ring | skid | star | streak | sparkle | poof
//   const cfx = new ContactFX(stage, { z = Z.FX, cap = 600 })     own Atlas + Batch, added to the stage
//   each frame:  cfx.begin(t);  cfx.emit(x, y, t0, kind, opts);  ...;  cfx.end();
//       x, y = the contact point (feet / impact point), t0 = event time (song or scene seconds, same clock as begin(t)).
//       opts: { dir = 0 (-1 left, +1 right: skid / streak / one-sided dust), s = 1 (INTEGER scale), seed, color (multiply),
//               solid (replace), n (count for sparkle / streak), r (radius for sparkle), clipX (via cfx.clipX = worldX) }
//       Calls with t outside the effect's life draw nothing, so a scene can emit unconditionally from its event list.
//   cfx.clipX = x          Eraser rub-out line (same meaning as Batch clipX)
//   Low level (a scene with its own Atlas / Batch):  addContactSprites(atlas);  emitFx(batch, t, x, y, t0, kind, opts)
//       (set batch.material.side = THREE.DoubleSide: the left-hand dust / mirrored stars are drawn with a negative x scale)
//   FX_LIFE[kind]          seconds an effect lasts
import { Atlas, Batch } from './fx.js';
import { pixelCanvas } from './gfx.js';
import { quietRandom } from './art2d.js';

// ------------------------------------------------------------------ easing
export const clamp01 = (u) => (u < 0 ? 0 : u > 1 ? 1 : u);
export const lerp = (a, b, u) => a + (b - a) * u;
export const remap = (t, a, b) => (b === a ? (t >= b ? 1 : 0) : clamp01((t - a) / (b - a)));
export const linear = (u) => clamp01(u);
export const smooth = (u) => { u = clamp01(u); return u * u * (3 - 2 * u); };
export const easeInQuad = (u) => { u = clamp01(u); return u * u; };
export const easeOutQuad = (u) => { u = clamp01(u); return 1 - (1 - u) * (1 - u); };
export const easeInOutQuad = (u) => { u = clamp01(u); return u < 0.5 ? 2 * u * u : 1 - 2 * (1 - u) * (1 - u); };
export const easeInCubic = (u) => { u = clamp01(u); return u * u * u; };
export const easeOutCubic = (u) => { u = clamp01(u); return 1 - Math.pow(1 - u, 3); };
export const easeInOutCubic = (u) => { u = clamp01(u); return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; };
export const easeOutExpo = (u) => { u = clamp01(u); return u >= 1 ? 1 : 1 - Math.pow(2, -10 * u); };
export const easeOutBack = (u, s = 1.70158) => { u = clamp01(u); const v = u - 1; return 1 + (s + 1) * v * v * v + s * v * v; };
export const easeInBack = (u, s = 1.70158) => { u = clamp01(u); return (s + 1) * u * u * u - s * u * u; };
/** under-damped step response 0 -> 1 (t seconds). damping 1 = critically damped (no overshoot) */
export function spring(t, damping = 0.5, freq = 3) {
  if (t <= 0) return 0;
  const w = 2 * Math.PI * freq, z = Math.min(1, Math.max(0.01, damping));
  if (z >= 1) return 1 - Math.exp(-w * t) * (1 + w * t);
  const wd = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * t) * (Math.cos(wd * t) + (z * w / wd) * Math.sin(wd * t));
}
/** decaying oscillation around 0 starting at +amp (settle after a pop / landing); t seconds */
export function bounce(t, amp = 1, damping = 0.35, freq = 4) { return t <= 0 ? amp : amp * (1 - spring(t, damping, freq)); }
export const tween = (t, t0, t1, a, b, ease = easeInOutCubic) => lerp(a, b, ease(remap(t, t0, t1)));

// ------------------------------------------------------------------ grid + hash
export const snap = (v, dens = 2) => Math.round(v * dens) / dens;
export const snapXY = (p, dens = 2) => [snap(p[0], dens), snap(p[1], dens)];
export function hash(n) { let h = Math.imul((n | 0) ^ 0x9e3779b9, 0x85ebca6b); h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16; return (h >>> 0) / 4294967296; }
export const hash2 = (a, b) => hash(Math.imul(a | 0, 73856093) ^ Math.imul(b | 0, 19349663));

// ------------------------------------------------------------------ jumps
const AIR = (a, hang) => 1 - Math.pow(Math.abs(2 * a - 1), 2 + 3 * clamp01(hang));   // 0 at a = 0 / 1, 1 at the apex; a flatter top with more hang
/** see the header. Returns { y, phase, k, air, vy } */
export function jumpArc(t, o = {}) {
  const h = o.h ?? 1, hang = o.hang ?? 0.35;
  let a, pre, post;      // a = air progress (unclamped), pre / post = 0..1 progress inside crouch / land (or -1)
  if (o.t0 != null && o.t1 != null) {
    const an = o.anticip ?? 0.10, ld = o.land ?? 0.12;
    a = (t - o.t0) / Math.max(1e-6, o.t1 - o.t0);
    pre = t < o.t0 ? (an > 0 && t >= o.t0 - an ? (t - (o.t0 - an)) / an : -1) : -1;
    post = t >= o.t1 ? (ld > 0 && t < o.t1 + ld ? (t - o.t1) / ld : -1) : -1;
  } else {
    const an = o.anticip ?? 0.12, ld = o.land ?? 0.14, u = clamp01(t);
    a = (u - an) / Math.max(1e-6, 1 - an - ld);
    pre = u < an ? (an > 0 ? u / an : -1) : -1;
    post = u >= 1 - ld ? (ld > 0 ? (u - (1 - ld)) / ld : -1) : -1;
  }
  if (a < 0) return pre >= 0 ? { y: 0, phase: 'crouch', k: pre, air: 0, vy: 0 } : { y: 0, phase: 'ground', k: 0, air: 0, vy: 0 };
  if (a >= 1) return post >= 0 ? { y: 0, phase: 'land', k: post, air: 1, vy: 0 } : { y: 0, phase: 'ground', k: 1, air: 1, vy: 0 };
  const y = h * AIR(a, hang), w = 0.10 + 0.16 * clamp01(hang);   // half-width of the apex window in air progress
  if (a < 0.5 - w) return { y, phase: 'rise', k: a / (0.5 - w), air: a, vy: 1 };
  if (a > 0.5 + w) return { y, phase: 'fall', k: (a - 0.5 - w) / (0.5 - w), air: a, vy: -1 };
  return { y, phase: 'apex', k: (a - 0.5 + w) / (2 * w), air: a, vy: 0 };
}
const JF = { crouch: ['crouch', 'land', 'ground', 'rise'], rise: ['rise', 'apex', 'fall'], apex: ['apex', 'rise', 'fall'], fall: ['fall', 'apex', 'rise'], land: ['land', 'crouch', 'ground', 'fall'], ground: ['ground', 'land', 'crouch', 'fall'] };
/** frame for a phase from a partial map, e.g. jumpFrame(p.phase, { rise: 0, fall: 1 }) */
export function jumpFrame(phase, map) { for (const k of JF[phase] || []) if (map[k] != null) return map[k]; return 0; }

// ------------------------------------------------------------------ runs
/** world units per full run cycle for the PixelLab heroes (measured from the frames' foot travel; tune per scene if a strip differs) */
export const STRIDE = { run: 44, walk: 30 };
export function runFrame(distance, strideUnits = STRIDE.run, frames = 6, phase = 0) {
  const c = distance / strideUnits + phase; return Math.floor((c - Math.floor(c)) * frames + 1e-6) % frames;
}
export const runSpeedFps = (speed, strideUnits = STRIDE.run, frames = 6) => Math.abs(speed) / strideUnits * frames;
/** per-hero offset 0..spread (hero 0 = 0). jitter 0..1 adds a hashed +- share of one step so three heroes never tick together */
export function stagger(i, n, spread = 1, jitter = 0) {
  const step = spread / Math.max(1, n - 1 || 1);
  return i * step + (jitter ? (hash(i * 7919 + n) - 0.5) * step * jitter : 0);
}

// ------------------------------------------------------------------ camera
/** critically damped follow with look-ahead; memoised fixed-step integration from t0 (see the header) */
export function makeFollow(targetFn, { t0 = 0, omega = 6, lookAhead = 0, maxLead = 40, step = 1 / 60, dens = 2, snapped = true } = {}) {
  const xs = [targetFn(t0)], vs = [0], ls = [0];      // position, velocity, smoothed lead per step
  const upto = (k) => {
    for (let i = xs.length; i <= k; i++) {
      const tt = t0 + i * step, tgt = targetFn(tt), tv = (tgt - targetFn(tt - step)) / step;
      const lead0 = Math.max(-maxLead, Math.min(maxLead, tv * lookAhead));
      const lead = ls[i - 1] + (lead0 - ls[i - 1]) * Math.min(1, step * omega * 0.5);   // the lead itself eases (no snap when the hero stops)
      const goal = tgt + lead; let x = xs[i - 1], v = vs[i - 1];
      v += (omega * omega * (goal - x) - 2 * omega * v) * step; x += v * step;
      xs.push(x); vs.push(v); ls.push(lead);
    }
  };
  return (t) => {
    const f = Math.max(0, (t - t0) / step), k = Math.floor(f); upto(k + 1);
    const x = xs[k] + (xs[k + 1] - xs[k]) * (f - k); return snapped ? snap(x, dens) : x;
  };
}
export function makeFollow2(targetFn, opts = {}) {
  const fx = makeFollow((t) => targetFn(t)[0], opts), fy = makeFollow((t) => targetFn(t)[1], opts);
  return (t) => [fx(t), fy(t)];
}
const vnoise = (x, seed) => { const i = Math.floor(x), f = x - i, a = hash2(i, seed), b = hash2(i + 1, seed), s = f * f * (3 - 2 * f); return (a + (b - a) * s) * 2 - 1; };
export function traumaAt(t, events, decay = 2.5) {
  let tr = 0; for (const e of events) { const te = typeof e === 'number' ? e : e.t, a = typeof e === 'number' ? 1 : e.a ?? 1, s = t - te; if (s >= 0) tr += Math.max(0, a - decay * s); }
  return Math.min(1, tr);
}
export function traumaShake(t, events, { amp = 3, decay = 2.5, freq = 28, seed = 1, dens = 2, pow = 2 } = {}) {
  const tr = traumaAt(t, events, decay); if (tr <= 0) return [0, 0];
  const k = amp * Math.pow(tr, pow);
  return [snap(k * vnoise(t * freq, seed * 2 + 1), dens), snap(k * vnoise(t * freq + 31.7, seed * 2 + 2), dens)];
}
/** hold time at each event for `dur`, then catch up over `catchup`; continuous, identity outside the windows */
export function hitStop(t, events, { dur = 0.066, catchup = 0.10 } = {}) {
  for (const e of events) {
    const te = typeof e === 'number' ? e : e.t, d = typeof e === 'number' ? dur : e.dur ?? dur, s = t - te;
    if (s < 0 || s >= d + catchup) continue;
    if (s < d) return te;
    const u = (s - d) / catchup; return te + (d + catchup) * u * u * (3 - 2 * u) * (u < 1 ? 1 : 1);   // smooth catch-up back onto real time
  }
  return t;
}

// ------------------------------------------------------------------ parallax
export function parallax(camX, factor, { origin = 0, dens = 2 } = {}) { return snap((camX - origin) * (1 - factor), dens); }

// ------------------------------------------------------------------ contact effect sprites (authored in code at 2x; texels = fine pixels)
const TONE = { hi: '#ffffff', base: '#e4dfd2', shade: '#aaa598', line: '#4a4741' };
/** mask(x, y) -> bool  =>  shaded sprite: body lit from the top-left, 1 texel graphite outline */
function toned(w, h, mask) {
  return pixelCanvas(w, h, (g, px) => {
    const m = (x, y) => x >= 0 && y >= 0 && x < w && y < h && mask(x + 0.5, y + 0.5);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      if (m(x, y)) px(x, y, !m(x - 1, y - 1) || !m(x, y - 2) ? TONE.hi : !m(x + 1, y + 1) || !m(x + 1, y + 2) ? TONE.shade : TONE.base);
      else if (m(x - 1, y) || m(x + 1, y) || m(x, y - 1) || m(x, y + 1)) px(x, y, TONE.line);
    }
  });
}
const circ = (x, y, cx, cy, r) => (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r * r;
const holes = (x, y, f, amt) => hash2(Math.floor(x / 2) + f * 57, Math.floor(y / 2)) < amt;      // 2 texel dissolve holes (late frames break up)
const SPR = {
  // one puff drifting up-right as it grows, then breaks up (emitters mirror it)
  dust: { w: 24, h: 24, n: 6, fps: 15, anchor: [8, 20], mask: (f) => { const R = [3, 5, 6.5, 6.5, 5.5, 4][f], d = f * 1.6, a = [0, 0, 0, 0.12, 0.38, 0.62][f];
    return (x, y) => !holes(x, y, f, a) && (circ(x, y, 8 + d, 18 - f * 1.5, R) || circ(x, y, 5 + d * 0.6, 19 - f * 0.6, R * 0.7) || circ(x, y, 12 + d * 1.2, 20 - f * 0.9, R * 0.62)); } },
  // flat landing ring spreading along the ground
  ring: { w: 60, h: 16, n: 6, fps: 18, anchor: [30, 12], mask: (f) => { const rx = [6, 12, 17, 21, 24, 26][f], ry = Math.max(2, rx * 0.24), th = [3, 3, 2.4, 2, 1.6, 1.2][f], gap = [0, 0, 0, 0.2, 0.45, 0.7][f];
    return (x, y) => { const dx = (x - 30) / rx, dy = (y - 10) / ry, d = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
      return Math.abs(d - 1) * Math.min(rx, ry * 2.2) <= th * 0.5 + 0.2 && hash2(Math.floor((ang + 3.2) * 5), f) >= gap; }; } },
  // low dust kicked forward-up from a braking foot (drawn for motion to the RIGHT: the dust trails left; flip for the other way)
  skid: { w: 36, h: 16, n: 5, fps: 15, anchor: [30, 14], mask: (f) => { const a = [0, 0, 0.1, 0.35, 0.6][f];
    return (x, y) => !holes(x, y, f, a) && (circ(x, y, 27 - f * 3.5, 12 - f * 0.6, 2.6 + f * 0.5) || circ(x, y, 21 - f * 4, 11.5 - f * 0.9, 2 + f * 0.75) || circ(x, y, 15 - f * 3, 12.5 - f * 0.4, Math.max(0, f * 0.9))); } },
  // impact star: a 4-point burst with short diagonals, then hollow
  star: { w: 36, h: 36, n: 5, fps: 20, anchor: [18, 18], mask: (f) => { const R = [6, 12, 16, 17, 17][f], r2 = R * 0.55, inner = [0, 0, 5, 10, 14][f];
    return (x, y) => { const dx = Math.abs(x - 18), dy = Math.abs(y - 18), st = Math.sqrt(dx) + Math.sqrt(dy) <= Math.sqrt(R), dg = Math.sqrt(Math.abs(dx - dy) * 0.7071) + Math.sqrt((dx + dy) * 0.7071) <= Math.sqrt(r2);
      return (st || dg) && Math.max(dx, dy) + Math.min(dx, dy) * 0.5 >= inner; }; } },
  // speed lines (drawn trailing to the LEFT of the anchor: motion to the right)
  streak: { w: 48, h: 14, n: 4, fps: 15, anchor: [46, 7], mask: (f) => { const L = [[40, 26, 32], [44, 34, 38], [30, 22, 26], [14, 8, 10]][f], off = [0, 4, 12, 22][f];
    return (x, y) => { const row = y < 4 ? 0 : y > 5 && y < 9 ? 1 : y > 10 ? 2 : -1; if (row < 0) return false; const x1 = 46 - off - (row === 1 ? 0 : 5), x0 = x1 - L[row];
      const yc = [2, 7, 12][row]; return x >= x0 && x <= x1 && Math.abs(y - yc) <= (x > x0 + L[row] * 0.45 ? 1 : 0.5); }; } },
  // 4-point twinkle
  sparkle: { w: 16, h: 16, n: 6, fps: 14, anchor: [8, 8], mask: (f) => { const L = [1, 3.5, 6.5, 5, 3, 1.2][f], c = [1, 1.5, 2, 1.5, 1, 0.6][f];
    return (x, y) => { const dx = Math.abs(x - 8), dy = Math.abs(y - 8); return (dx <= 0.6 && dy <= L) || (dy <= 0.6 && dx <= L) || dx + dy <= c; }; } },
  // appear / vanish poof: a ring of puffs bursting outward
  poof: { w: 44, h: 44, n: 6, fps: 15, anchor: [22, 22], mask: (f) => { const d = [3, 7, 11, 14, 16, 17.5][f], R = [5, 6, 5.5, 4.5, 3.5, 2.5][f], a = [0, 0, 0.08, 0.25, 0.45, 0.65][f], core = [6, 5, 0, 0, 0, 0][f];
    return (x, y) => { if (holes(x, y, f, a)) return false; if (core && circ(x, y, 22, 22, core)) return true;
      for (let i = 0; i < 6; i++) { const an = i * 1.0472 + 0.4; if (circ(x, y, 22 + Math.cos(an) * d, 22 + Math.sin(an) * d * 0.9, R * (i % 2 ? 0.8 : 1))) return true; } return false; }; } },
};
export const FX_KINDS = ['dust', 'land', 'ring', 'skid', 'star', 'streak', 'sparkle', 'poof'];
export const FX_LIFE = { dust: 0.4, land: 0.4, ring: 6 / 18, skid: 5 / 15, star: 0.25, streak: 4 / 15, sparkle: 0.62, poof: 0.4 };
let CANV = null;
/** name -> { frames: [canvas], fps, anchor } (built once, on first use) */
export function contactCanvases() {
  if (CANV) return CANV; CANV = {};
  for (const [k, s] of Object.entries(SPR)) CANV[k] = { fps: s.fps, n: s.n, anchor: s.anchor, w: s.w, h: s.h, frames: [...Array(s.n)].map((_, f) => toned(s.w, s.h, s.mask(f))) };
  return CANV;
}
/** replace a kind's frames (e.g. with a PixelLab strip from assets/sprites/pixellab/fx_hi/): img = horizontal strip of n frames. Call before addContactSprites. */
export function setContactStrip(kind, img, n, { fps, anchor } = {}) {
  const C = contactCanvases(), w = Math.round(img.width / n), h = img.height;
  C[kind] = { fps: fps ?? (C[kind] ? C[kind].fps : 15), n, w, h, anchor: anchor || [w / 2, h / 2], frames: [...Array(n)].map((_, f) => pixelCanvas(w, h, (g) => g.drawImage(img, f * w, 0, w, h, 0, 0, w, h))) };
}
/** register the contact sprites in an Atlas as `cfx_<kind><frame>` (anchor in texels, y up from the bottom like every Atlas entry) */
export function addContactSprites(atlas) {
  for (const [k, s] of Object.entries(contactCanvases())) s.frames.forEach((cv, f) => atlas.add('cfx_' + k + f, cv, [s.anchor[0], s.h - s.anchor[1]]));
  return atlas;
}
function one(batch, kind, f, x, y, o, flip) {
  const s = contactCanvases()[kind]; if (f < 0 || f >= s.n) return;
  const k = 0.5 * Math.max(1, Math.round(o.s || 1));
  batch.draw('cfx_' + kind + f, snap(x), snap(y), { s: k, flip, snap: false, ...(o.solid ? { solid: o.solid } : o.color ? { color: o.color } : {}) });
}
const frameOf = (kind, s) => Math.floor(s * contactCanvases()[kind].fps + 1e-6);
/** draw effect `kind` born at t0 at (x, y) into a Batch whose atlas has addContactSprites(). Pure function of t. */
export function emitFx(batch, t, x, y, t0, kind, o = {}) {
  const s = t - t0; if (s < 0 || s >= (FX_LIFE[kind] || 0.4) + (kind === 'sparkle' ? 0 : 0.001)) return;
  const dir = o.dir || 0, seed = (o.seed ?? 0) + Math.round(t0 * 1000);
  switch (kind) {
    case 'dust': {
      const f = frameOf('dust', s), d = 7 * easeOutCubic(s / 0.4);
      if (dir >= 0) one(batch, 'dust', f, x + 2 + d, y, o, false);      // the puff sprite drifts up-right; mirrored on the other side
      if (dir <= 0) one(batch, 'dust', f, x - 2 - d, y, o, true);
      break; }
    case 'land': emitFx(batch, t, x, y, t0, 'ring', o); emitFx(batch, t, x, y, t0, 'dust', { ...o, dir: 0 }); break;
    case 'ring': one(batch, 'ring', frameOf('ring', s), x, y, o, false); break;
    case 'skid': one(batch, 'skid', frameOf('skid', s), x, y, o, dir < 0); break;                      // dir = direction of travel
    case 'star': one(batch, 'star', frameOf('star', s), x, y, o, hash(seed) < 0.5); break;
    case 'poof': one(batch, 'poof', frameOf('poof', s), x, y, o, hash(seed) < 0.5); break;
    case 'streak': { const n = o.n || 1; for (let i = 0; i < n; i++) { const si = s - i * 0.03; if (si >= 0) one(batch, 'streak', frameOf('streak', si), x - (dir < 0 ? -1 : 1) * i * 3, y + (i - (n - 1) / 2) * 9, o, dir < 0); } break; }
    case 'sparkle': { const n = o.n || 4, R = o.r ?? 12;
      for (let i = 0; i < n; i++) { const si = s - hash(seed + i * 131) * 0.2; if (si < 0) continue; const a = hash(seed + i * 17 + 5) * 6.2832, d = R * (0.35 + 0.65 * hash(seed + i * 29 + 11));
        one(batch, 'sparkle', frameOf('sparkle', si), x + Math.cos(a) * d, y + Math.sin(a) * d, o, false); }
      break; }
    default: break;
  }
}

/** a stage-owned contact-effect layer (see the header). Construct only under the flag (stage.dens > 1). */
export class ContactFX {
  constructor(stage, { z = 70, cap = 600, atlasSize = 512 } = {}) {
    this.stage = stage; this.t = 0;
    quietRandom(() => { this.atlas = addContactSprites(new Atlas(atlasSize)); this.batch = new Batch(this.atlas, cap); });
    this.batch.material.side = 2;   // THREE.DoubleSide: mirrored sprites (negative x scale) must not be back-face culled
    stage.add(this.batch, z);
  }
  set clipX(v) { this.batch.material.uniforms.clipX.value = v; }
  begin(t) { this.t = t; this.batch.begin(); return this; }
  emit(x, y, t0, kind, opts) { emitFx(this.batch, this.t, x, y, t0, kind, opts); return this; }
  end() { this.batch.end(); return this; }
}
