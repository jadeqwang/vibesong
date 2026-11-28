// ACT III · act3.turn · 77.757-86.385 (game-design pass, docs/game_design_acts1-3.md "The triplet roll" .. "THE TURN")
//
// 77.757-79.635  THE TRIPLET ROLL = the launch combo, every hero on his own layer of the mix:
//                JADE drums graphite blocks into existence (one pump per roll hit) and climbs a pillar per triplet;
//                CHARLIE's hat-trampoline (the hats + snare are his solo) bounces him higher on every triplet, the hat
//                rim "chings" on every hit; MAX holds a rising note: its sound-waves bend Jade's last 一 stroke up
//                into the launch ramp. 79.36 一笔一画! slams. 79.635 (measured last hit): Jade leaves the ramp lip while
//                the hat bounces Charlie + Max -- all three launch together, the REALITY bar hits 100%.
// 79.87-80.805   silence: frozen at the apex, the 2° tilt, only the bar's text moves (100% · LOADING...)
// 80.815         THE TURN: the 2D HUD + bar shatter and fall away with the pixel grid (turn_ui.js), the camera whips
//                ortho -> perspective, Charlie's hat parachute opens and drifts Jade + Max down onto the causeway.
//                A small LEVEL LOADED toast. Whistle hook: Jade hand-colours a cypress on every whistle note.
// accent pairs   82.265 / 83.09 / 85.56 (/ 86.385 = act3.drop's first frame): Charlie's boomerang hat tags the next
//                far ▶ switch (a waypoint ping), Max's chord clicks it, and the next causeway chunk rises out of the
//                plaster just before Jade's feet need it.
import * as THREE from 'three';
import * as T from '../../show/timing.js';
import { turnParams } from '../../turn.js';
import { getWorld } from './world/build.js';
import { make3D, CUE, V, aim, persp, pathAt, runFrame, smooth, clamp01, LOOK, faceCam, CRISP, csTagObject } from './common.js';
import { TREE_HITS } from './paintlog.js';
import { buildTurnProps, STEP, colX, colTop, STROKE, strokeCurve, strokeTopAt, SEGS, SWITCH_X } from './turn_props.js';
import { makeTurnUI } from './turn_ui.js';
import { LAUNCH } from '../act2/launch_set.js';
import { R4, ensurePB, ensureR4 } from './prebattle_props.js';
import { MotionTrack, keyedClip } from '../../core/motion/index.js';
import { WALK_R11, addHymoClips } from '../../core/motion/hymo.js';
import { PANTS } from '../../core/heromodels/cast_r10.js';
import { WALK_KEYA, keyAClips, keyAWrap, keyALayers } from '../../core/heromodels/walk_keyA.js';   // (walk_keyA) opt-in ?walk=keyA
import { WALK_MB, mocapBSetup, mocapBLayers } from '../../core/motion/mocapB.js';   // (walk_mocapB) opt-in ?walk=mocapB
import { WALK_MIX, mixSetup, mixLayers, PH as MIXPH } from '../../core/motion/walkMix.js';   // (walk_mix) opt-in ?walk=mix | mix0
import { densFor } from '../../core/art2d.js';
import { GLTF_CAST, gltfSetup, gltfApply } from './turn_gltf.js';   // (engine_gltf) opt-in ?gltf=v1
import { upgradeVoidWall, voidWallUpdate } from '../act2/void_bg.js';

const DEG = Math.PI / 180;
const lerp = (a, b, u) => a + (b - a) * u;
const IMP = () => T.snap(CUE.impact);                 // the impact frame (80.815 measured)
const LAST = 79.635;                                  // measured: the drums' last hit = the launch (bar 100%)
const SIL0 = CUE.silence[0];
const TRIP = [0, 3, 6, 9].map((i) => CUE.roll[i]);    // triplet downbeats
const TRIP_END = 79.41;
// (v4b stage_3d) the cut to the wide sat on the last triplet onset 79.272 (64 ms off the timing.json grid); now on the 8th
// 79.2025 (bar 47 beat 4.5, frame 2376 = 79.200: -2.5 ms), so the chant 一 (79.36) still lands in the wide
const WIDE_CUT = 79.2025;
const rollIdx = (t) => T.lastIdx(t, CUE.roll);
const lastHit = (t) => { const i = rollIdx(t); return i < 0 ? -1e9 : T.snap(CUE.roll[i]); };

// ---------------------------------------------------------------- 2D layout (world units = game px; x = gx - 200, y = gy - 60)
// party at 77.757 = Act II's LAUNCH.party (HANDOFF_77 v6: gx 54 / 96 / 138, one pressure plate each)
const JADE0 = LAUNCH.party.jade - 200, CHAR0 = LAUNCH.party.charlie - 200, RICK0 = LAUNCH.party.max - 200, TRAMP_X = -96, HAT_TOP = 4;
const APEX = { jade: [100, 76], charlie: [68, 68], max: [40, 60] };
const BOUNCE_H = [0, 22, 28, 44];
const T2 = V(8, 46, 0);                               // the u = 0 framing of the turn (wide, held through the silence)
const bendAt = (t) => smooth(79.0, 79.5, t);          // Max's rising note bends the 一 up
const strokeDrawn = (t) => { let n = 0; for (let j = 0; j < 3; j++) if (T.on(t, CUE.roll[9 + j])) n = j + 1; return n; };

// ---------------------------------------------------------------- 3D choreography
const LAND_J = 81.6, LAND_C = 81.8, RUN_T = 82.3;
const STAND = { jade: 236, charlie: 205, max: 166 };
const HANDOFF = { jade: 613, charlie: 585, max: 561 };      // = act3.drop partyAt(86.385)
const ZOF = { jade: 0, charlie: -7, max: 7 };
const WHISTLE_HITS = TREE_HITS;                                // Jade's cypress flicks (one per whistle note)
const CLICKS = [CUE.pairs[0], CUE.pairs[1], CUE.pairs[2]];     // Max's chords in this scene (the 4th is act3.drop's first frame)
const HAT = [[81.93, 82.1, 82.42], [82.5, 82.84, 83.24], [84.98, 85.3, 85.66], [85.78, 86.04, 86.36]];   // boomerang: throw, tag, catch
// Break the blob: Jade leads, Charlie mid, Max trails. Each hero slows to act (flick / throw / plant for the chord) and the
// spacing breathes; positions are the integral of a per-hero speed shape, normalised to land on act3.drop's hand-off.
const RUN_END = CUE.pairs[3];
const ACT_WIN = { jade: WHISTLE_HITS.map(([te]) => [te - 0.05, te + 0.18]), charlie: HAT.map(([a]) => [a - 0.06, a + 0.24]), max: CUE.pairs.slice(0, 4).map((te) => [te - 0.16, te + 0.18]) };
const SLOW = { jade: 0.7, charlie: 0.45, max: 0.85 };
const BREATH = { jade: [0.16, 2.1, 0], charlie: [0.10, 1.6, 2.0], max: [0.14, 2.7, 5.0] };   // amp, period (s), phase
const speedShape = (n, t) => {
  let m = 1; for (const [a, b] of ACT_WIN[n]) { const w = smooth(a - 0.06, a + 0.04, t) * (1 - smooth(b - 0.04, b + 0.08, t)); m = Math.min(m, 1 - SLOW[n] * w); }
  const [A, P, ph] = BREATH[n]; return smooth(RUN_T - 0.05, RUN_T + 0.25, t) * m * (1 + A * Math.sin(2 * Math.PI * (t - RUN_T) / P + ph));
};
const RUN_TAB = {}; { const dt = 1 / 600;
  for (const n of ['jade', 'charlie', 'max']) { const tab = []; let S = 0; for (let t = RUN_T - 0.05; t <= RUN_END + 1e-9; t += dt) { tab.push(S); S += speedShape(n, t) * dt; } RUN_TAB[n] = { tab, S, dt }; } }
const runX = (n, t) => { const { tab, S, dt } = RUN_TAB[n]; const f = (t - RUN_T + 0.05) / dt; const i = Math.max(0, Math.min(tab.length - 2, Math.floor(f))); const u = clamp01(f - i);
  return STAND[n] + (HANDOFF[n] - STAND[n]) * (tab[i] + (tab[i + 1] - tab[i]) * u) / S; };
const runU = (t) => clamp01((t - RUN_T) / (RUN_END - RUN_T));

// ---------------------------------------------------------------- (v43 walk) mocap heroes on the causeway (81.62-86.385)
// The voxel heroes above (heroes(): 2-frame 'run' sprites slid along runX, speed swinging 3.0 -> 0.9 -> 2.8 m/s inside 0.3 s
// for every action, the whole body yawed to the camera) stay as the TABLE the camera / hat / beams were keyed to. With the
// talos_r4 figures (R4: --figres 2.5) the heroes are MotionFigures instead (core/motion, as in act3.drop): a landing out of the
// parachute, then a mocap gait along a smooth path from the landing spot to the same hand-off (act3.drop partyAt), with
// the table's own progress, Gaussian-smoothed in time (its 0.25 s near-stops for every action become gentle slow-downs; the
// actions are upper-body layers), so their feet plant and nobody slides, and the party stays where the camera expects it.
const W_LAND = { jade: LAND_J + 0.02, charlie: LAND_C, max: LAND_J + 0.02 };           // = when the voxel hero appeared
const W_SIG = { jade: 0.3, charlie: 0.3, max: 0.36 };     // smoothing sigma (s) of the table's x(t)
// the landing spot's offset from STAND is worked off: Jade (behind) in her first W_CATCH.jade s (a burst out of the landing,
// past Charlie before the table starts), Max (ahead) over the first W_CATCH.max of his progress (he eases off, never backs up)
const W_CATCH = { jade: 0.6, max: 0.35 };
const W_CAD = { jade: 1.3, charlie: 1.22, max: 1.15 };   // cadence x the gait model: Jade light and quick, Charlie steady, Max heavier / longer strides
function walkPaths(landX, tF) {
  const P = {}; const dt = 1 / 120, A = 80.8, B = 87.8, N = Math.round((B - A) / dt);
  for (const n of ['jade', 'charlie', 'max']) {
    const vEnd = runX(n, RUN_END) - runX(n, RUN_END - 1);      // past the hand-off: carry on at the last second's mean speed
    const rx = (t) => (t <= RUN_END ? runX(n, t) : runX(n, RUN_END) + vEnd * (t - RUN_END));
    const raw = Array.from({ length: N + 1 }, (_, i) => rx(A + i * dt)), sg = W_SIG[n], K = Math.ceil(3 * sg / dt);
    const w = Array.from({ length: 2 * K + 1 }, (_, k) => Math.exp(-0.5 * (((k - K) * dt) / sg) ** 2)), wS = w.reduce((a, b) => a + b, 0);
    const sm = raw.map((_, i) => { let a = 0; for (let k = -K; k <= K; k++) a += w[k + K] * raw[Math.max(0, Math.min(N, i + k))]; return a / wS; });
    const xs = (t) => { const f = (t - A) / dt, i = Math.max(0, Math.min(N - 1, Math.floor(f))); return sm[i] + (sm[i + 1] - sm[i]) * clamp01(f - i); };
    const off = landX[n] - STAND[n], span = HANDOFF[n] - STAND[n];
    const x0 = (t) => { const b = xs(t); return b + off * (n === 'jade' ? 1 - smooth(tF[n], tF[n] + W_CATCH.jade, t) : n === 'max' ? 1 - smooth(0, W_CATCH.max, (b - STAND[n]) / span) : 1); };
    const pop = x0(tF[n]) - landX[n];   // the smoothed table has crept ahead by the time the landing ends: start exactly on the spot
    P[n] = { x: (t) => x0(t) - pop * (1 - smooth(tF[n], tF[n] + 0.5, t)) };
  }
  return P;
}
const walkZ = (n, t) => ZOF[n] + ({ jade: -5 * Math.sin(2 * Math.PI * runU(t) * 1.5), charlie: 4 * Math.sin(2 * Math.PI * runU(t) + 1), max: 5 * Math.sin(2 * Math.PI * runU(t) * 1.2 + 2) }[n]) * Math.sin(Math.PI * runU(t));

// ---------------------------------------------------------------- (v44 walk) restaged as a real WALK (Jade's note on v4.3: "boring")
// ONE-LINE SWITCH: WALK_V44 = 'orbit' | 'lead' | 'side' | null (null = the v4.3 jog + side-on follow camera, unchanged).
// Shared by every variant: they land, settle, then step off one per beat (Jade 82.294 on the accent, Max, Charlie) into a
// staggered abreast echelon (Jade in the near lane, the far ones a little ahead so nobody hides behind her), walking at a natural
// 1.45-1.6 m/s with EVERY footfall on the beat (146 bpm = a strut on the drop; follow({ beats })); a dust puff on each footfall;
// a look exchange between Jade and Charlie (he talks with his hands), Max air-strums on the beats in between. The switch /
// chunk / hat / whistle cue times are unchanged (they are on the music); the road now builds AHEAD of them instead of under them.
//   orbit: low dolly orbits from behind (the whip's end) round to a front 3/4 on their faces, then cranes up to reveal the road ahead
//   lead : swoops round to the front and backs up ahead of them, low, long lens: a hero walk into the lens (faces), they grow in frame
//   side : a low, close side dolly at hip height that lags behind them, so they stride across the frame toward the road ahead
const WALK_V44 = 'orbit';   // (v4.5) Jade picked orbit
// ---------------------------------------------------------------- (v48 walk) the walk becomes a DANCE-walk (Jade on v4.7: "the walking is
// no longer glitchy, which is good, but like, maybe it can be more joyful, like dance moves maybe?"). Same paths, same beat-locked footfalls,
// same orbit camera; on top: a bounce (a knee dip on every footfall = every beat), an upper-body groove (UAL 'dance', CC0, at partial weight,
// one loop per 2 beats; Max's arms stay on the Strat), Max swings the neck up after each accent chord, Charlie tips his hat to Jade.
// 'twirl' adds Jade's hop-twirl into the 84.15 whistle flick.  ONE-LINE SWITCH: WALK_V48 = 'twirl' | 'groove' | null (null = v4.7).
const WALK_V48 = 'twirl';
const V48 = { dip: { jade: 3.4, charlie: 3.0, max: 3.2 },   // knee-dip depth on each footfall (world u; ~5 cm)
  grooveMask: { jade: { body: 0.3, head: 0.45, shoulderR: 0.35, elbowR: 0.3, shoulderL: 0.4, elbowL: 0.35 },
    charlie: { body: 0.35, head: 0.5, shoulderR: 0.4, elbowR: 0.35, shoulderL: 0.4, elbowL: 0.35 }, max: { body: 0.4, head: 0.55 } },
  twirl: [83.70, 84.10], hop: 7, tip: [83.95, 84.6] };
// (walk_r11) OPT-IN (?walk= / render.js --walk): the walk-dance gait from HY-Motion text-to-motion clips (core/motion/hymo.js) instead
// of the UAL walk; same paths, beat-locked footfalls, camera and action layers. gait = per-hero walk clip; groove = keep the UAL 'dance'
// upper-body layer (Max keeps his: arms on the Strat); spin = Jade's twirl limbs from the HY spin take (replaces the keyed tuck).
const R11 = { hymo: { gait: { jade: 'hy_skip', charlie: 'hy_strut', max: 'hy_strut' }, groove: { max: true }, spin: [0.12, 0.7] },
  hymo2: { gait: { jade: 'hy_strut', charlie: 'hy_skip', max: 'hy_skip' }, groove: { max: true, jade: true, charlie: true }, spin: [0.12, 0.7] } }[WALK_R11] || null;
const V44 = {
  go: { jade: 82.294, max: 82.294, charlie: 82.706 },        // step-off: Jade + Max on the 82.294 accent, Charlie a beat later
  mps: { jade: 1.46, charlie: 1.66, max: 1.68 },             // walking speeds (m/s): Max / Charlie draw level, then ahead (echelon)
  fz: { jade: 16, charlie: 0, max: -16 },                    // lanes (causeway half-width 24): Jade on the camera side (+z), Max on the tree side
};
// per-variant formation overrides: 'lead' is seen head-on, so Jade takes the point of a V in the middle lane
// and 'side' (profile) spreads them out along x (a loose file, ~30 apart) so nobody hides behind anybody
// (lead polish 10:55) a WIDE V: lanes to the plaster lips (walkable at y 0 out to |z| 30 along the risen segments), Jade a little toward
// Max (more room on Charlie's side; the guitar side has spare gap), both flankers ~25-30 behind her, so all three faces and bodies read separately
const V44F = { lead: { mps: { jade: 1.5, charlie: 1.43, max: 1.42 }, fz: { jade: 2, charlie: -24, max: 24 } },
  side: { mps: { jade: 1.55, charlie: 1.46, max: 1.24 }, fz: { jade: 10, charlie: 0, max: -10 } } };
if (WALK_V44 && V44F[WALK_V44]) Object.assign(V44, V44F[WALK_V44]);
// camera keys per variant: [t, azimuth deg (0 = ahead of them, 90 = their right side / +z, 180 = behind), dist, height, lag x,
// target x, y, z (rel. to the party anchor), fov]; the first key (82.31) is the whip's end pose, filled in at setup
const CAM44 = {
  orbit: [[83.0, 110, 205, 34, 0, 16, 34, 0, 44], [83.85, 44, 150, 22, 0, 6, 36, 0, 38], [85.15, 30, 136, 21, 0, 4, 37, 0, 35], [86.385, 96, 180, 72, 0, 62, 14, -16, 48]],
  lead: [[83.0, 70, 250, 34, 0, 20, 34, 0, 40], [83.75, 14, 235, 19, 0, 0, 38, 0, 30], [85.2, 7, 175, 17, 0, 0, 40, 0, 31], [86.385, 4, 152, 16, 0, 0, 40, 0, 36]],
  side: [[83.0, 96, 175, 22, 20, 24, 34, -6, 40], [84.2, 92, 150, 12, -6, 20, 36, -10, 38], [86.385, 90, 150, 11, -30, 26, 38, -12, 40]],
};
/** (v44 walk) root path x(t), z(t) from the landing spot: stand, step off at go (smooth ramp into the walk), merge into the lane */
function walkPaths44(land, tF, M) {
  const P = {}; const RAMP = 0.5;
  for (const n of ['jade', 'charlie', 'max']) {
    const go = Math.max(V44.go[n], tF[n] + 0.14), a = go - 0.12, v = V44.mps[n] * M;   // a >= the landing's end: the path starts on the spot
    const dx = (t) => { const u = (t - a) / RAMP; return u <= 0 ? 0 : u < 1 ? v * RAMP * (u * u * u - u * u * u * u / 2) : v * RAMP * 0.5 + v * (t - a - RAMP); };
    P[n] = { x: (t) => land[n] + dx(t), z: (t) => ZOF[n] + (V44.fz[n] - ZOF[n]) * smooth(a, go + 1.4, t), go };
  }
  return P;
}

/** the parachute rig (Charlie's feet F) after the impact */
function chuteAt(t) {
  const s = t - IMP(); const C0 = APEX.charlie;
  const gx = smooth(IMP(), LAND_C, t);
  const x = lerp(C0[0], STAND.charlie, gx);
  let y; if (t < LAND_J) { const u = clamp01((t - IMP()) / (LAND_J - IMP())); y = lerp(C0[1], 41, u * (0.55 + 0.45 * u)) + 5 * Math.sin(Math.PI * clamp01(s / 0.35)); }
  else y = lerp(41, 0, smooth(LAND_J, LAND_C, t));
  const open = smooth(IMP() + 0.03, IMP() + 0.13, t) * (1 + 0.18 * Math.sin(Math.PI * clamp01((s - 0.03) / 0.22))) * (1 - smooth(LAND_C - 0.02, LAND_C + 0.1, t));
  const sway = 7 * Math.sin((t - IMP()) * 5.2) * (1 - smooth(LAND_J - 0.1, LAND_J, t));
  return { x, y, open, sway };
}

/** hero states. 2D phase: frozen through the silence; 3D: chute -> stand -> run */
function heroes(t) {
  const tt = t >= SIL0 && t < IMP() ? SIL0 : t;
  const H = {}; const fly = (p0, a, tt) => { const u = clamp01((tt - LAST) / (SIL0 - LAST)); return { x: lerp(p0[0], a[0], u), y: lerp(p0[1], a[1], 1 - (1 - u) * (1 - u)) }; };
  if (t < IMP()) {
    // ---- JADE: drum -> hop a pillar up on every triplet -> tap the 一 -> run up the bending ramp -> leap
    const hitF = tt - lastHit(tt) < 0.06 ? 0 : 1;
    if (tt < TRIP[1]) H.jade = { x: lerp(JADE0, colX(-1) - 2, smooth(77.757, 77.86, tt)), y: 0, anim: 'drum', frame: tt < 77.757 ? 0 : hitF };
    else if (tt < 79.33) {
      let k = 1; for (let i = 1; i < 4; i++) if (tt >= TRIP[i]) k = i;
      const x0 = k === 1 ? colX(-1) - 2 : colX(k - 2), y0 = k === 1 ? 0 : colTop(k - 2), x1 = colX(k - 1), y1 = colTop(k - 1);
      const u = clamp01((tt - TRIP[k]) / 0.12);
      H.jade = u < 1 ? { x: lerp(x0, x1, u), y: lerp(y0, y1, u) + 9 * Math.sin(Math.PI * u), anim: 'jump', frame: 0 } : { x: x1, y: y1, anim: 'drum', frame: hitF };
    } else if (tt < LAST) {
      const u = Math.pow(clamp01((tt - 79.33) / (LAST - 79.33)), 1.25); const p = strokeTopAt(bendAt(tt), lerp(0.02, 1, u));
      H.jade = { x: p.x, y: p.y, anim: 'run', frame: Math.floor((tt - 79.33) * 12) % 2 };
    } else { const lip = strokeTopAt(1, 1); const p = fly([lip.x, lip.y], APEX.jade, tt); H.jade = { ...p, anim: 'jump', frame: 0 }; }
    H.jade.pencil = true;
    // ---- CHARLIE: flips his hat into a trampoline, bounces higher on every triplet, Max joins him, both launch
    if (tt < 77.95) H.charlie = { x: CHAR0, y: 0, anim: 'idle', t: 0 };
    else if (tt < TRIP[1]) H.charlie = { x: lerp(CHAR0, TRAMP_X - 4, smooth(77.95, 78.1, tt)), y: 0, anim: 'trampoline', t: tt - 77.95 };
    else if (tt < TRIP_END) {
      let k = 1; for (let i = 1; i < 4; i++) if (tt >= TRIP[i]) k = i;
      const t1 = k < 3 ? TRIP[k + 1] : TRIP_END; const u = clamp01((tt - TRIP[k]) / (t1 - TRIP[k]));
      H.charlie = { x: TRAMP_X - 4, y: HAT_TOP + BOUNCE_H[k] * 4 * u * (1 - u), anim: 'jump', frame: u < 0.5 ? 0 : 1 };
    } else if (tt < LAST) H.charlie = { x: TRAMP_X - 8, y: HAT_TOP - (tt > LAST - 0.08 ? 2 : 0), anim: 'idle', t: 0 };
    else H.charlie = { ...fly([TRAMP_X - 8, HAT_TOP], APEX.charlie, tt), anim: 'jump', frame: 0 };
    // ---- MAX: holds the rising note (sustain), hops onto the hat after the roll, launched with Charlie
    if (tt < 77.9) H.max = { x: RICK0, y: 0, anim: 'idle', t: 0 };
    else if (tt < 79.3) H.max = { x: RICK0, y: 0, anim: 'sustain', t: tt - 77.9 };
    else if (tt < 79.45) { const u = clamp01((tt - 79.3) / 0.15); H.max = { x: lerp(RICK0, TRAMP_X + 8, u), y: lerp(0, HAT_TOP, u) + 12 * Math.sin(Math.PI * u), anim: 'jump', frame: u < 0.5 ? 0 : 1 }; }
    else if (tt < LAST) H.max = { x: TRAMP_X + 8, y: HAT_TOP - (tt > LAST - 0.08 ? 2 : 0), anim: 'idle', t: 0 };
    else H.max = { ...fly([TRAMP_X + 8, HAT_TOP], APEX.max, tt), anim: 'jump', frame: 0 };
    H.charlie.z = -7; H.max.z = 7; H.jade.z = 0;
    return H;
  }
  // ---- 3D: parachute (handled in frame), then stand at the edge of the drawn level, then run the rising road
  const ch = chuteAt(t);
  for (const n of ['jade', 'charlie', 'max']) {
    let s;
    if (t < RUN_T) {
      const xl = n === 'charlie' ? ch.x : ch.x + (n === 'jade' ? 9 : -10);
      const k = smooth((n === 'charlie' ? LAND_C : LAND_J) + 0.02, 81.92, t);
      s = { x: lerp(xl, STAND[n], k), y: 0, anim: k > 0 && k < 1 ? 'run' : 'idle', frame: k > 0 && k < 1 ? runFrame(t, n === 'jade' ? 2 : 6, 3) : null, t: t - LAND_J };
    } else {
      // own gaits: Jade light and springy (2-frame run, a hop per stride), Charlie steady, Max heavy (slower cadence, dips)
      const ph = T.beatAt(t); const env = Math.sin(Math.PI * runU(t));
      if (n === 'jade') s = { x: runX(n, t), y: 2.2 * Math.abs(Math.sin(Math.PI * ph * 2)), anim: 'run', frame: runFrame(t, 2, 2) };
      else if (n === 'charlie') s = { x: runX(n, t), y: 0.8 * Math.abs(Math.sin(Math.PI * (ph * 3 + 0.3))), anim: 'run', frame: runFrame(t + 0.1, 6, 3) };
      else s = { x: runX(n, t), y: 1.2 * Math.abs(Math.sin(Math.PI * ph)), anim: 'run', frame: runFrame(t + 0.2, 6, 2) };
      s.zl = { jade: -5 * Math.sin(2 * Math.PI * runU(t) * 1.5), charlie: 4 * Math.sin(2 * Math.PI * runU(t) + 1), max: 5 * Math.sin(2 * Math.PI * runU(t) * 1.2 + 2) }[n] * env;
    }
    s.z = ZOF[n] + (s.zl || 0); H[n] = s;
  }
  H.jade.pencil = true;
  // abilities layered on the locomotion (one readable action at a time)
  const fl = WHISTLE_HITS.find(([te]) => t >= te - 0.03 && t < te + 0.16);
  if (fl) Object.assign(H.jade, { anim: 'draw_rainbow', frame: 0 });
  const th = HAT.find(([a]) => t >= a - 0.05 && t < a + 0.22);
  if (th) Object.assign(H.charlie, { anim: 'throw', t: t - th[0] + 0.05, frame: null });
  const ck = [...CLICKS, CUE.pairs[3]].find((te) => t >= te - 0.14 && t < te + 0.16);
  if (ck) Object.assign(H.max, { anim: 'chord', frame: t < T.snap(ck) - 1e-6 ? 0 : 1 });
  return H;
}

/** scene-local props, built once per page and shared with act3.drop's first beat. W.reset() hides them again (and gives the
 *  shared causeway strip back) for every other scene. */
export function ensureTurnProps(W, lib) {
  if (!W._turnProps) W._turnProps = buildTurnProps(W, lib).then((TP) => {
    const P = W.props; const r0 = W.reset;
    W.reset = function () { r0.call(this); TP.root.visible = false; TP.swapHi(false); if (P.drawnStrip) P.drawnStrip.visible = true; P.boomer.scale.set(1, 1, 1); };
    return TP;
  });
  return W._turnProps;
}

/** act3.drop's first beat (86.385): Max's 4th chord clicks switch 4 (Charlie tagged it at 86.04) and the last causeway chunk
 *  rises; call update(t, party) right after drop's partyAt(t), before the heroes are placed. Inactive after ~1 s. */
export async function turnCarry(ctx, W) {
  const TP = await ensureTurnProps(W, ctx.lib); const P = W.props; const te = CUE.pairs[3]; const sw = TP.switches[3];
  return {
    update(t, party) {
      const s = t - T.snap(te); if (s < -1e-6 || s > 1.0) return;
      TP.root.visible = true; if (P.drawnStrip) P.drawnStrip.visible = false;
      TP.swapHi(t < IMP() - 1e-6);   // half1_v3: 2x brick / plate / wire / cube textures through the flat 2D phase only (no-op without art2d 'pl')
      TP.root.children.forEach((o) => (o.visible = false));
      roadState(TP, t);
      TP.switches.forEach((g, i) => (g.visible = i === 3)); TP.pings.forEach((g, i) => (g.visible = g.visible && i === 3)); TP.lips.forEach((g) => (g.visible = false));
      if (party?.max && s < 0.17) party.max = { ...party.max, anim: 'chord', frame: 1 };
      if (s < 0.2) { const r = party.max; P.beam.visible = true; P.beam.set([V(r.x + 16, 25, r.z), V(sw.position.x, sw.position.y + 43, sw.position.z)], clamp01((s + 0.034) / 0.08), { width: 0.8 }); }
      P.sparks.visible = true; P.sparks.run(t, [
        { t0: te, x: sw.position.x, y: sw.position.y + 43, z: sw.position.z, n: 22, speed: 60, up: 30, g: 90, dur: 0.5, seed: 73, colors: ['#ffb02e', '#ffffff', '#3ad06a'] },
        { t0: te + 0.05, x: 740, y: 0, z: 0, n: 40, speed: 70, up: 26, g: 140, dur: 0.7, seed: 124, spread: 76, colors: ['#e8dcc6', '#5cc04a', '#6e4426'] }]);
    },
  };
}

/** causeway chunks + far switches + Charlie's pings at t (shared with act3.drop's first beat via turnCarry) */
function roadState(TP, t) {
  // ---- causeway chunks: the old 2D strip + chunks sunk in the plaster, raised on Max's clicks
  TP.segments.forEach((g, i) => {
    const te = g.userData.te; let y = 0, sat = 1;
    if (te !== null) { const s = t - T.snap(te); const u = clamp01(s / 0.16);
      y = s < 0 ? -40 : -40 * (1 - (1 + 2.2 * Math.pow(u - 1, 3) + 1.2 * Math.pow(u - 1, 2))); sat = s < 0 ? 0.05 : 0.05 + 0.95 * smooth(0, 0.35, s); }
    g.position.y = y; g.userData.uSat.value = sat; g.visible = t >= IMP() || i === 0;
  });
  TP.lips.forEach((g) => (g.visible = t >= IMP()));
  // ---- far switches: off -> (Charlie's hat tags it: waypoint ping) -> Max's chord: hit -> on -> sinks back
  TP.switches.forEach((g, i) => {
    g.visible = t >= IMP(); if (!g.visible) return;
    const te = [...CLICKS, CUE.pairs[3]][i]; const s = t - T.snap(te); const { mat, faces, cube } = g.userData;
    mat.map = s < 0 ? faces.off : s < 0.1 ? faces.hit : faces.on; cube.scale.setScalar(s >= 0 && s < 0.12 ? 1.18 - 1.5 * s : 1);
    g.children.forEach((m) => (m.position.y = -64 * smooth(0.55, 0.95, s)));
  });
  TP.pings.forEach((g, i) => {
    const [, tag] = HAT[i]; const te = [...CLICKS, CUE.pairs[3]][i]; const s = t - tag;
    g.visible = s >= 0 && t < T.snap(te) + 0.06; if (!g.visible) return;
    const sw = TP.switches[i].position; const pop = s < 0.12 ? 0.4 + 5 * s : 1;
    g.position.set(sw.x, sw.y, sw.z); const { dia, ring, pil } = g.userData;
    dia.position.y = 72 + 2 * Math.sin(s * 9); dia.rotation.y = s * 4; dia.scale.set(pop, 1.5 * pop, pop);
    const rp = (s % 0.4) / 0.4; ring.position.y = 1; ring.scale.setScalar(0.6 + 1.6 * rp); ring.material.opacity = 1 - rp;
    pil.scale.set(1, 110 * Math.min(1, s / 0.1), 1);
  });
}

/** ortho/perspective rig for the turn. u = 0 is pixel-exact 2D (with yaw/pitch/roll for the silent tilt). */
function rig(t, aspect, H2D, pix2D) {
  const tilt = smooth(CUE.silence[0], CUE.silence[1], t);                // the silent 2° creep (eased in)
  const yaw0 = -4 * tilt, pitch0 = 2 * tilt, roll0 = 2 * tilt;
  const u = clamp01((t - IMP()) / (82.31 - IMP()));
  const T3 = V(252, 60, -30);
  if (u <= 0) {
    const cam = rig.ortho ||= new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 3000);
    const hh = H2D / 2, hw = hh * aspect;
    const tg = T2.clone();
    if (tilt === 0) { tg.x = Math.round(tg.x - hw) + hw; tg.y = Math.round(tg.y - hh) + hh; }
    cam.left = -hw; cam.right = hw; cam.top = hh; cam.bottom = -hh;
    const dir = V(Math.sin(yaw0 * DEG) * Math.cos(pitch0 * DEG), Math.sin(pitch0 * DEG), Math.cos(yaw0 * DEG) * Math.cos(pitch0 * DEG));
    cam.position.copy(tg).addScaledVector(dir, 1000); cam.up.set(0, 1, 0); cam.lookAt(tg); cam.rotateZ(roll0 * DEG);
    cam.near = 500; cam.far = 1100; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    return { camera: cam, u: 0, p: turnParams(0), target: tg, pix: pix2D };
  }
  const p = turnParams(u);
  const eAz = 1 - Math.pow(1 - u, 3.2), eEl = smooth(0.05, 0.9, u), eF = 1 - Math.pow(1 - u, 2.4), eT = smooth(0.0, 1.0, u);
  const az = lerp(yaw0, -60, eAz) * DEG, el = lerp(pitch0, 7, eEl) * DEG;
  const roll = (roll0 * (1 - smooth(0, 0.45, u)) - 3.5 * Math.sin(Math.PI * Math.min(1, u * 1.3))) * DEG;
  const fov = 0.25 + (50 - 0.25) * Math.pow(eF, 1.5);
  const H = lerp(H2D, 300, eF);
  const tg = T2.clone().lerp(T3, eT);
  const cam = persp('turn', aspect);
  const dist = H / (2 * Math.tan(fov * DEG / 2));
  const dir = V(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el));
  cam.position.copy(tg).addScaledVector(dir, dist); cam.up.set(0, 1, 0); cam.lookAt(tg); cam.rotateZ(roll);
  cam.fov = fov; cam.aspect = aspect; cam.near = Math.max(1, dist - lerp(140, 900, smooth(0.2, 0.75, u)));   // early in the whip only the slice in front of the void renders (no sea-side occluders) cam.far = dist + 150 * Math.pow(90000 / 150, smooth(0.0, 0.6, u));
  cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  return { camera: cam, u, p, target: tg, pix: Math.max(1, lerp(pix2D, 1, smooth(0.04, 0.55, u))) };
}

// ---------------------------------------------------------------- 2D cuts through the roll (pixel camera; integer zooms only)
const CUTS = [
  [77.757, { c: [-8, 30], z: 1, act: null }],          // = Team A's last frame (no highlight on the frame)
  [77.95, { c: [-8, 30], z: 1, act: 'charlie' }],      // the hat flips into a trampoline: Charlie's solo      // = Team A's last frame (Stage2D centre (192, 90), zoom 1)
  [TRIP[1], { c: [-40, 36], z: 2, act: 'jade' }],       // Jade on pillar 1, drumming pillar 2 up; Charlie's bounce behind
  [TRIP[2], { c: [-106, 34], z: 2, act: 'charlie' }],   // Charlie's higher bounce, Max holding the note
  [TRIP[3], { c: [16, 58], z: 2, act: 'max' }],       // the last 一 tapped out and bending up on Max's waves
  [WIDE_CUT, { c: [T2.x, T2.y], z: 1, act: null }],     // wide = the turn's u = 0 frame: chant, launch, silence
];

export async function setup(ctx) {
  const W = await getWorld(ctx);
  const { width, height } = ctx; const aspect = width / height; const pix2D = height / (180 * densFor(ctx.entry));   // art2d 'pl': the 2D phase on the double-density grid
  const P = W.props;
  P.voidWall.userData.setBreak(APEX.jade[0], APEX.jade[1], 1500);
  upgradeVoidWall(P.voidWall.material); const DENS2D = densFor(ctx.entry);   // half1_v3: the 2D phase's void = Act II's editor canvas (act2/void_bg.js; no-op without art2d 'pl')
  const TP = await ensureTurnProps(W, ctx.lib);
  if (P.gate2) csTagObject(P.gate2);   // (v4b H9) the 3D 出发 strokes keep their rainbow under the colour script
  const ui = await makeTurnUI(ctx, { impact: CUE.impact });
  TP.chute.pop = (t) => { const s = t - IMP(); return 0.5 + 0.5 * smooth(0, 0.12, s) + 0.1 * Math.sin(Math.PI * clamp01((s - 0.06) / 0.2)); };   // the canopy blooms
  // cypress tips (bounding boxes: robust to the density pass re-sculpting the trees)
  const tips = W.avenue.map((m) => { const b = new THREE.Box3().setFromObject(m); return V((b.min.x + b.max.x) / 2, b.min.y + Math.min(110, (b.max.y - b.min.y) * 0.8), (b.min.z + b.max.z) / 2); });
  const treeTip = (k) => tips[k];

  // (v43 walk) mocap heroes for the 3D causeway (see W_LAND above); null on the default (carve / 1.25) path = the voxel table
  const KAI = {};   // (walk_keyA) per-hero info from keyAWrap
  const MO = R4 ? await (async () => {
    const PB = await ensurePB(W), R = await ensureR4(W, ctx), F = R.figs;
    if (R11) await addHymoClips(R.clips);   // (walk_r11)
    const land = { jade: chuteAt(W_LAND.jade).x + 9, charlie: STAND.charlie, max: chuteAt(W_LAND.max).x - 10 };
    const LANDO = { jade: { v: 300, recover: 0.24, settle: false, tail: 0 }, charlie: { v: 160, recover: 0.28, settle: false, tail: 0 }, max: { v: 320, recover: 0.32, settle: false, tail: 0 } };
    const mk = (n) => new MotionTrack(R.clips, { t0: W_LAND[n], pos: [land[n], ZOF[n]], heading: (n === 'charlie' ? 30 : 40) * DEG, unit: F[n].unit, ground: () => 0, timing: T, name: 'turn_' + n, ...(R11 ? { gaits: { walk: R11.gait[n] } } : {}) }).land(LANDO[n]);
    const tF = {}; for (const n of ['jade', 'charlie', 'max']) tF[n] = mk(n).build().t1;   // the landing's end = the path's start
    if (WALK_V44) {   // (v44 walk) the walk: own paths, footfalls on the beat
      const M = (R.clips.meta?.designPerMetre || 48.82) * F.jade.unit; const paths = walkPaths44(land, tF, M); const tr = {};
      for (const n of ['jade', 'charlie', 'max']) tr[n] = mk(n).follow((t) => [paths[n].x(t), paths[n].z(t)], { until: 86.6, beats: { every: 1 } }).build();
      const ff = (n) => tr[n].footfalls().filter((f) => f.t > paths[n].go && f.t < RUN_END).map((f) => (T.beatAt(f.t) % 1).toFixed(2));
      console.log(`[engine] [v44 walk] ${WALK_V44}: unit ${F.jade.unit.toFixed(3)} M ${M.toFixed(1)}; x at 86.385 ${['jade', 'charlie', 'max'].map((n) => n + ' ' + tr[n].state(RUN_END).x.toFixed(0)).join(' ')}; beat lock ${['jade', 'charlie', 'max'].map((n) => n + ' r=' + tr[n].beatLock?.r).join(' ')}; footfall beat phases J ${ff('jade').join(',')}`);
      for (const n of ['jade', 'charlie', 'max']) if (tr[n].warnings.length) console.log('[engine] [v44 walk] warn ' + tr[n].warnings.join('; '));
      let tw = null;
      if (WALK_V48) {   // (v48 walk) per-hero track views: the beat dip (y) and Jade's twirl (heading + hop) on top of the walk
        const dip = (n, t) => { const k = smooth(paths[n].go + 0.15, paths[n].go + 0.55, t) * (1 - smooth(86.25, 86.55, t)); if (k <= 0) return 0;
          const f = ((T.beatAt(t - 0.02) % 1) + 1) % 1; const c = 0.5 + 0.5 * Math.cos(2 * Math.PI * f); return k * V48.dip[n] * (F[n].unit / F.jade.unit) * c * c; };
        const spin = (t) => { if (WALK_V48 !== 'twirl') return null; const [a, b] = V48.twirl; if (t <= a || t >= b) return null; const u = (t - a) / (b - a);
          return { h: 2 * Math.PI * u * u * (3 - 2 * u), y: V48.hop * Math.sin(Math.PI * u) }; };
        const wrap = (n) => { const w = Object.create(tr[n]); w.id = null;
          w.state = (t) => { const s0 = tr[n].state(t); const sp = n === 'jade' ? spin(t) : null; return { ...s0, y: s0.y - dip(n, t) + (sp ? sp.y : 0), h: s0.h + (sp ? sp.h : 0) }; };
          if (PANTS && n === 'jade' && WALK_V48 === 'twirl') pantsLand(w, tr[n]);   // (pants_r12)
          if (WALK_KEYA) KAI[n] = keyAWrap(n, w, paths[n].go);   // (walk_keyA)
          return w; };
        // (pants_r12) OPT-IN ?pants=v1: a foot contact that starts inside the twirl was locked at a mid-spin heading (up to ~300 deg round),
        // so after the hop that foot planted crossed under her and far behind (a crossed deep lunge, the pelvis dropping ~13 u). Those
        // contacts now start when the spin has finished: the landing foot plants where the finished twirl puts it.
        const pantsLand = (w, base) => { const [a, b] = V48.twirl; const C = {};
          for (const sd of ['R', 'L']) C[sd] = base.contacts[sd].map((iv) => (iv.t0 > a && iv.t0 < b + 0.02 && iv.t1 > b + 0.06 ? { ...iv, t0: b + 0.02 } : iv));
          w.contacts = C; console.log(`[engine] [pants r12] twirl landing contacts: ${['R', 'L'].map((sd) => sd + ' ' + base.contacts[sd].filter((iv) => iv.t1 > a - 0.3 && iv.t0 < b + 0.6).map((iv) => iv.t0.toFixed(2) + '-' + iv.t1.toFixed(2)).join(',') + ' -> ' + C[sd].filter((iv) => iv.t1 > a - 0.3 && iv.t0 < b + 0.6).map((iv) => iv.t0.toFixed(2) + '-' + iv.t1.toFixed(2)).join(',')).join('; ')}`); };
        tw = { jade: wrap('jade'), charlie: wrap('charlie'), max: wrap('max') };
        const C = R.clips.clips; if (WALK_KEYA) keyAClips(C);   // (walk_keyA)   // synthetic keyed layers (new names only; the shared library is otherwise untouched)
        if (!C.v48_tip) C.v48_tip = keyedClip('v48_tip', [[0, {}], [0.4, { shoulderR: [-15, 0, 100], elbowR: [0, 0, 128] }], [0.62, { shoulderR: [-15, 0, 100], elbowR: [0, 0, 128], head: [0, 0, -14] }], [1, { shoulderR: [-12, 0, 96], elbowR: [0, 0, 124], head: [0, 0, 2] }]]);
        if (!C.v48_tuck) C.v48_tuck = keyedClip('v48_tuck', [[0, { hipR: [0, 0, 34], kneeR: [0, 0, -62], hipL: [0, 0, 12], kneeL: [0, 0, -70] }], [1, { hipR: [0, 0, 34], kneeR: [0, 0, -62], hipL: [0, 0, 12], kneeL: [0, 0, -70] }]]);
        console.log(`[engine] [v48 walk] ${WALK_V48}: dip ${JSON.stringify(V48.dip)}${WALK_V48 === 'twirl' ? ', twirl ' + V48.twirl.join('-') : ''}`);
      }
      return { PB, R, F, tr, paths, v44: true, tw };
    }
    const paths = walkPaths(land, tF);
    const tr = {}; for (const n of ['jade', 'charlie', 'max']) tr[n] = mk(n).follow((t) => [paths[n].x(t), walkZ(n, t)], { until: 86.6, cadence: W_CAD[n] }).build();
    const M = (R.clips.meta?.designPerMetre || 48.82) * F.jade.unit; const rng = (n) => { let lo = 1e9, hi = 0; for (let t = 82.9; t < RUN_END; t += 0.01) { const v = (paths[n].x(t + 0.01) - paths[n].x(t - 0.01)) / 0.02 / M; lo = Math.min(lo, v); hi = Math.max(hi, v); } return `${lo.toFixed(2)}-${hi.toFixed(2)}`; };
    console.log(`[engine] [v43 walk] turn heroes on mocap: unit ${F.jade.unit.toFixed(3)}, speeds after 82.9: ${['jade', 'charlie', 'max'].map((n) => n + ' ' + rng(n) + ' m/s (land -> path pop ' + Math.hypot(tr[n].S.find((r) => r.t >= tr[n].segs[1].t0).x - land[n], 0).toFixed(2) + ')').join(', ')}`);
    { let g1 = 1e9, g2 = 1e9, o1 = 1e9, o2 = 1e9, dev = 0; for (let t = 82.4; t < RUN_END; t += 0.01) { const X = (n) => paths[n].x(t); g1 = Math.min(g1, X('jade') - X('charlie')); g2 = Math.min(g2, X('charlie') - X('max'));
        o1 = Math.min(o1, runX('jade', t) - runX('charlie', t)); o2 = Math.min(o2, runX('charlie', t) - runX('max', t)); const mean = (X('jade') + X('charlie') + X('max')) / 3, mt = (runX('jade', t) + runX('charlie', t) + runX('max', t)) / 3; dev = Math.max(dev, Math.abs(mean - mt)); }
      console.log(`[engine] [v43 walk] min x gaps J-C ${g1.toFixed(1)} C-R ${g2.toFixed(1)} (table ${o1.toFixed(1)} / ${o2.toFixed(1)}), party centre vs the camera's table <= ${dev.toFixed(1)}`); }
    return { PB, R, F, tr, paths };
  })() : null;
  if (MO?.v44 && WALK_MB) await mocapBSetup(MO);   // (walk_mocapB) video-mocap track views from the step-off
  if (MO?.v44 && WALK_MIX) await mixSetup(MO);   // (walk_mix) combined mocap track views from the step-off
  if (MO?.v44 && WALK_MIX && GLTF_CAST) MO.gltf = await gltfSetup(MO);   // (engine_gltf) glTF cast over the hidden r10 figures
  const hatOff = (t) => HAT.some(([a0, , c0]) => t >= a0 + 0.04 && t < c0);
  // Charlie's hand for the boomerang (the table's, or his mocap root when the heroes are on mocap)
  const charlieAt = (ts) => { if (!MO) return heroes(ts).charlie; const st = MO.tr.charlie.state(ts); return { x: st.x, z: st.z }; };
  // ---- Charlie's boomerang hat: a big readable arc out to the next switch, a loop around it (the tag), back to his hand
  // (motion_r15b) with Jade ahead of Charlie (Max | Charlie | Jade) the boomerang leaves / comes back steeply over her, not through her
  const HATLIFT = MO && WALK_MIX && MIXPH.r15 ? [210, 190] : null;
  const hatPos = (i, ts) => {
    const [a, tag, c] = HAT[i]; const sw = TP.switches[i].position; const chs = charlieAt(ts);
    const hand = HATLIFT ? V(chs.x + 2, 40, chs.z + 14) : V(chs.x + 11, 34, chs.z), sp = V(sw.x, sw.y + 44, sw.z);
    if (ts < tag) { const u = (ts - a) / (tag - a); const mid = hand.clone().lerp(sp, 0.5).add(V(0, HATLIFT ? HATLIFT[0] : 46, 40)); return hand.clone().multiplyScalar((1 - u) * (1 - u)).addScaledVector(mid, 2 * u * (1 - u)).addScaledVector(sp, u * u); }
    const u = (ts - tag) / (c - tag); const loop = clamp01(u / 0.3) * Math.PI * 2;
    if (u < 0.3) return sp.clone().add(V(Math.cos(loop) * 13 - 13, 7 * Math.sin(loop), Math.sin(loop) * 13));
    const v = clamp01((u - 0.3) / 0.7); const mid = sp.clone().lerp(hand, 0.5).add(V(0, HATLIFT ? HATLIFT[1] : 36, 44));
    return sp.clone().multiplyScalar((1 - v) * (1 - v)).addScaledVector(mid, 2 * v * (1 - v)).addScaledVector(hand, v * v);
  };
  // (v43 walk) the actions as upper-body layers on the gait, and where each hero looks
  const ALL_CLICKS = [...CLICKS, CUE.pairs[3]];
  const WL = {
    jade: WHISTLE_HITS.map(([te]) => ({ anim: 'draw_rainbow', t0: te - 0.13, t1: te + 0.27, fade: 0.1, mask: { shoulderR: 1, elbowR: 1, head: 0.4 }, p: () => 0 })),
    charlie: HAT.flatMap(([a, , c]) => [{ anim: 'throw', t0: a - 0.3, t1: a + 0.34, fade: 0.12, mask: 'upper', p: (t) => clamp01((t - a + 0.3) / 0.62) },
      { anim: 'throw', t0: c - 0.12, t1: c + 0.28, fade: 0.1, mask: 'arms', p: () => 0.25 }]),
    max: ALL_CLICKS.map((te) => ({ anim: 'chord', t0: te - 0.2, t1: te + 0.24, fade: 0.08, mask: 'armsHead', p: (t) => 0.75 + 0.5 * smooth(te - 0.05, te + 0.01, t) })),
  };
  const WLOOK = {
    jade: WHISTLE_HITS.map(([te, k]) => ({ at: treeTip(k), t0: te - 0.35, t1: te + 0.3, fade: 0.15 })),
    charlie: HAT.map(([a, , c], i) => ({ at: (tk) => hatPos(i, Math.min(c - 1e-3, Math.max(a, tk))), t0: a, t1: c, fade: 0.12 })),
    max: ALL_CLICKS.map((te, i) => ({ at: TP.switches[i].position.clone().add(V(0, 40, 0)), t0: te - 0.5, t1: te + 0.25, fade: 0.2 })),
  };
  // (v44 walk) character beats in the gap 83.2-84.9: Jade and Charlie look at each other (he talks with his hands), Max
  // air-strums on the beats and then looks over at Jade; everyone looks ahead down the road while it builds
  if (MO?.v44) {
    const head = (n) => (tk) => { const s = MO.tr[n].state(tk); return [s.x, 54, s.z]; };
    const strum = (t) => { const b = T.beatAt(t + 0.06); const f = b - Math.floor(b); return 0.75 + 0.5 * (f < 0.3 ? smooth(0, 0.3, f) : 1 - smooth(0.3, 1, f)); };
    WLOOK.jade.push({ at: head('charlie'), t0: 83.2, t1: 83.95, fade: 0.15 }, { at: (tk) => [MO.tr.jade.state(tk).x + 200, 40, 0], t0: 84.5, t1: 85.15, fade: 0.2 });
    WLOOK.charlie.push({ at: head('jade'), t0: 83.3, t1: 84.2, fade: 0.15 });
    WLOOK.max.push({ at: head('jade'), t0: 84.15, t1: 84.95, fade: 0.2 });
    WL.charlie.push({ clip: 'talk', t0: 83.28, t1: 84.2, fade: 0.18, mask: 'arms', p: (t) => 0.15 + (t - 83.28) / 2.93 });
    WL.max.push({ anim: 'chord', t0: 83.38, t1: 84.95, fade: 0.12, mask: 'armsHead', p: strum });
    if (WALK_V48) {   // (v48 walk) groove first (the actions above blend over it), then the new beats
      const grooveP = (t) => ((T.beatAt(t) / 2) % 1 + 1) % 1;
      for (const n of ['jade', 'charlie', 'max']) if (!R11 || R11.groove[n]) WL[n].unshift({ clip: 'dance', t0: MO.paths[n].go + 0.25, t1: 86.6, fade: 0.35, mask: V48.grooveMask[n], p: grooveP });
      for (const te of ALL_CLICKS.slice(0, 3)) WL.max.push({ anim: 'sustain', t0: te + 0.05, t1: te + 0.5, fade: 0.1, mask: 'upper', p: () => 0 });   // neck up after the chord
      const tl = WL.charlie.find((L) => L.clip === 'talk'); if (tl) tl.t1 = V48.tip[0] + 0.05;   // he talks, then tips his hat to her
      WL.charlie.push({ clip: 'v48_tip', t0: V48.tip[0], t1: V48.tip[1], fade: 0.12, mask: { shoulderR: 1, elbowR: 1, head: 0.8 }, p: (t) => clamp01((t - V48.tip[0]) / (V48.tip[1] - V48.tip[0])) });
      WLOOK.charlie.push({ at: head('jade'), t0: V48.tip[0], t1: V48.tip[1], fade: 0.12 });
      if (WALK_V48 === 'twirl') { const [a, b] = V48.twirl;
        WLOOK.jade[WLOOK.jade.findIndex((L) => L.t0 === 83.2)].t1 = a - 0.05;   // she looks at Charlie, then twirls into the flick
        if (R11?.spin) { const [u0, u1] = R11.spin;   // (walk_r11) the HY spin take's limbs (the heading spin stays procedural)
          WL.jade.push({ clip: 'hy_spin', t0: a - 0.06, t1: b + 0.06, fade: 0.08, mask: { hipR: 1, kneeR: 1, hipL: 1, kneeL: 1, shoulderR: 0.8, elbowR: 0.8, shoulderL: 0.8, elbowL: 0.8, head: 0.5 }, p: (t) => u0 + (u1 - u0) * clamp01((t - a + 0.06) / (b - a + 0.12)) });
        } else WL.jade.push({ clip: 'v48_tuck', t0: a - 0.02, t1: b + 0.02, fade: 0.1, mask: { hipR: 1, kneeR: 1, hipL: 1, kneeL: 1 }, p: () => 0.5 }); }
      if (WALK_KEYA && KAI.jade) keyALayers(WL, KAI);   // (walk_keyA)
    }
  }
  if (MO?.mocapB) mocapBLayers(WL, WLOOK, MO);   // (walk_mocapB)
  if (MO?.mix) mixLayers(WL, WLOOK, MO);   // (walk_mix)

  // fly-over camera keys (anchor = Jade's x); the first key is the turn's end pose
  const endPose = (() => { const r = rig(82.31, aspect, 180, pix2D); return { pos: r.camera.position.clone(), tgt: r.target.clone() }; })();
  const jx = (t) => { const h = heroes(t); return (h.jade.x + h.charlie.x + h.max.x) / 3 + 22; };   // camera anchor: the party (Jade-leaning), so the trailing Max stays in frame
  const A0 = jx(82.31);
  const camKeys = [[82.31, endPose.pos.clone().sub(V(A0, 0, 0))], [83.6, V(-28, 42, 188)], [85.0, V(-14, 60, 214)], [86.4, V(-4, 50, 196)]];
  const tgtKeys = [[82.31, endPose.tgt.clone().sub(V(A0, 0, 0))], [83.6, V(44, 22, -36)], [85.0, V(58, 18, -44)], [86.4, V(48, 22, -40)]];

  // (v44 walk) the walk camera: polar keys around the party anchor (Jade-weighted), Catmull-Rom; the first key = the whip's end
  const cam44 = MO?.v44 ? (() => {
    const anchor = (t) => { let x = 0, z = 0; for (const [n, w] of [['jade', 0.4], ['charlie', 0.3], ['max', 0.3]]) { const s = MO.tr[n].state(t); x += w * s.x; z += w * s.z; } return V(x, 0, z); };
    const A0 = anchor(82.31), rel = endPose.pos.clone().sub(A0), tg = endPose.tgt.clone().sub(A0);
    const k0 = [82.31, Math.atan2(rel.z, rel.x) / DEG, Math.hypot(rel.x, rel.z), rel.y, 0, tg.x, tg.y, tg.z, 50];
    const K = [k0, ...CAM44[WALK_V44]];
    const kA = K.map((k) => [k[0], V(k[1], k[2], k[3])]), kB = K.map((k) => [k[0], V(k[4], k[8], 0)]), kC = K.map((k) => [k[0], V(k[5], k[6], k[7])]);
    console.log(`[engine] [v44 walk] camera start key az ${k0[1].toFixed(1)} dist ${k0[2].toFixed(0)} h ${k0[3].toFixed(0)}`);
    return (t) => { const a = pathAt(t, kA), b = pathAt(t, kB), c = pathAt(t, kC); const O = anchor(t).add(V(b.x, 0, 0));
      if (WALK_MIX && MIXPH.r15) a.y *= 1 + 0.15 * smooth(83.0, 83.85, t);   // (motion_r15b) Jade walks out ahead (nearest this camera): pull back so her landing is not cropped
      const pos = O.clone().add(V(Math.cos(a.x * DEG) * a.y, a.z, Math.sin(a.x * DEG) * a.y)); return { pos, tgt: O.clone().add(c), fov: b.y }; };
  })() : null;
  // (v44 walk) a dust puff on every footfall (plaster dust; the steps land on the beat)
  const puffs44 = MO?.v44 ? ['jade', 'charlie', 'max'].flatMap((n, j) => MO.tr[n].footfalls().filter((f) => f.t > MO.paths[n].go - 0.05 && f.t < 86.5).map((f, i) => {
    const s = MO.tr[n].state(f.t), side = (f.foot === 'R' ? 1 : -1) * 4.5; return { t0: f.t, x: s.x + Math.cos(s.h) * 7 - Math.sin(s.h) * side, y: 0.5, z: s.z + Math.sin(s.h) * 7 + Math.cos(s.h) * side, n: 5, speed: 26, up: 9, g: 90, dur: 0.42, seed: 300 + 40 * j + i, size: 0.75, cone: 0.25 }; })) : [];
  const CH = [[-124, 98], [-84, 98], [-44, 98], [-4, 98]];   // chant centres (scaled 0.8): top-left, under the bar

  const sc = await make3D(ctx, W, {
    inWorldSubs: [18],
    frame(t, fx) {
      const r = rig(t, aspect, 180, pix2D);
      let camera = r.camera, target = r.target, look, pix = r.pix, shadowExtent = 420;
      const P2 = r.p; let act = null;
      // ---- 2D section: cuts on the triplets (pixel camera with zoom)
      if (t < T.snap(WIDE_CUT) - 1e-6) {
        const cut = CUTS.reduce((a, c) => (t >= T.snap(c[0]) - 1e-6 ? c : a), CUTS[0])[1]; act = cut.act;
        const cam = camera; const hh = 90 / cut.z, hw = hh * aspect;
        const cx = Math.round(cut.c[0] - hw) + hw, cy = Math.round(cut.c[1] - hh) + hh;
        cam.left = -hw; cam.right = hw; cam.top = hh; cam.bottom = -hh; cam.position.set(cx, cy, 1000); cam.up.set(0, 1, 0); cam.lookAt(cx, cy, 0);
        cam.updateProjectionMatrix(); cam.updateMatrixWorld(); target = V(cx, cy, 0); pix = pix2D * cut.z;
        voidWallUpdate(P.voidWall.material, cx - hw, cy - hh, cut.z, DENS2D);
      } else voidWallUpdate(P.voidWall.material, Math.round(T2.x - 90 * aspect), Math.round(T2.y - 90), 1, DENS2D);   // the wide (and frozen through the whip)
      look = { flat: P2.flat, light: P2.light, shadow: P2.shadow, tone: P2.tone, palette: P2.palette, pix, outline: P2.outline, bloom: P2.bloom, dof: P2.dof * 0.6, grade: P2.grade,
        rays: 0.3 * smooth(0.45, 1, r.u), ao: smooth(0.3, 0.8, r.u), dofAmount: 0.2, ...CRISP, atmos: CRISP.atmos * smooth(0.12, 0.7, r.u), hazeStart: CRISP.hazeStart * r.u, contrast: 1 + (CRISP.contrast - 1) * r.u, accent: 1 + (CRISP.accent - 1) * r.u };
      let flyPos = null;
      let virtFov = r.u > 0 ? 1 - smooth(0.3, 0.95, r.u) : 1;
      if (t >= 82.31) {
        const A = jx(t);
        const pos = pathAt(t, camKeys).add(V(A, 0, 0)), tgt = pathAt(t, tgtKeys).add(V(A, 0, 0));
        // a brief lean toward each switch while it is tagged -> clicked (so the ping + the click read at 960x540)
        let lean = 0, lp = null;
        HAT.forEach(([, tag], i) => { const te = [...CLICKS, CUE.pairs[3]][i]; const w = smooth(tag - 0.3, tag + 0.05, t) * (1 - smooth(te + 0.12, te + 0.5, t)); if (w > lean) { lean = w; lp = TP.switches[i].position; } });
        if (lp) tgt.lerp(V(lp.x, lp.y + 34, lp.z), 0.32 * lean);
        camera = aim(persp('fly', aspect), pos, tgt, lerp(42, 50, smooth(83.6, 85.0, t)) - 6 * lean); target = tgt;
        if (cam44) { const c = cam44(t); pos.copy(c.pos); tgt.copy(c.tgt); camera = aim(persp('fly', aspect), pos, tgt, c.fov); target = tgt; }   // (v44 walk)
        flyPos = pos; look = LOOK({ rays: 0.35, dofAmount: 0.15 }); virtFov = 0; shadowExtent = 700;
      }
      const tt = t >= SIL0 && t < IMP() ? SIL0 : t;     // frozen scene clock through the silence

      // ---- world state
      TP.root.visible = true; if (P.drawnStrip) P.drawnStrip.visible = false;
      TP.swapHi(t < IMP() - 1e-6);   // half1_v3: 2x brick / plate / wire / cube textures through the flat 2D phase only (no-op without art2d 'pl')
      const ut = t - IMP();
      P.gate2.visible = true; P.lamp.visible = true;
      const V4 = TP.v4, flat2D = !!V4 && t < IMP() - 1e-6;   // half1_v4 (art2d 'pl'): 2x 出发 / lamp / trampoline stand in for the world props through the flat 2D phase
      if (V4) { V4.gate.visible = V4.lamp.visible = flat2D; V4.tramp.visible = false;
        if (flat2D) { P.gate2.visible = P.lamp.visible = false; const hs = (tt - LAUNCH.fa.erupt) * 0.25; V4.chars.forEach((h) => { h.u.uHueShift.value = hs; }); } }
      // Act II's VOID gizmo cubes (2D, parallax 0.6 against the camera's left edge in Stage2D px), tumbling away on the impact
      { const camLeftG = (camera.isOrthographicCamera ? camera.position.x + camera.left : T2.x - 160) + 200;
        TP.cubes2D.forEach((m, i) => { const [x, y] = m.userData.home; const s = Math.max(0, ut); m.visible = s < 2.0;
          const gx = x + (Math.min(camLeftG, 1e9) - 32) * 0.6, gy = y + Math.round(3 * Math.sin(tt * 1.1 + i));
          m.position.set(gx - 200 + m.geometry.parameters.width / 2 + 40 * s, gy - 60 + m.geometry.parameters.height / 2 + 60 * s - 200 * s * s, -20 - 160 * s); m.rotation.set(3 * s, 2 * s, 4 * s); }); }
      P.voidWall.visible = ut < 2.4; P.voidWall.material.uniforms.uT.value = ut;

      // ---- JADE's graphite blocks: each roll hit pumps the current pillar up by c+1 bricks (pop + dust)
      for (const b of TP.bricks) {
        const te = CUE.roll[b.hit]; const vis = T.on(tt, te); b.mesh.visible = vis; if (!vis) continue;
        const s = T.since(tt, te); const pop = s < 0.07 ? 0.55 + 0.45 * (s / 0.07) : 1;
        b.mesh.position.set(colX(b.c), (b.k + 0.5) * STEP.bh * pop, 0); b.mesh.scale.set(1 + 0.12 * (1 - pop), pop, 1);
      }
      // ---- the 一 she taps out in the last triplet, bent up into the ramp by Max's rising note
      { const nDrawn = strokeDrawn(tt); const per = STROKE.n / 3; const { pts } = strokeCurve(bendAt(tt));
        TP.strokeSegs.forEach((m, i) => { const vis = i < nDrawn * per; m.visible = vis; if (!vis) return; const p = pts[i]; m.position.set(p.x, p.y, 0); m.rotation.set(0, 0, p.a); }); }
      // ---- Max's sound-waves: arcs leave the guitar on the beat and fly to the stroke's tip (the bend), then stop
      TP.waves.forEach((w, i) => {
        const t0 = 78.2 + i * 0.16; const s = tt - t0; const dur = 0.42; w.visible = s >= 0 && s < dur && tt < LAST + 0.05; if (!w.visible) return;
        const u = s / dur; const tip = strokeCurve(bendAt(tt)).tip;
        const a = V(RICK0 + 14, 26, 8), b = V(tip.x - 6, tip.y - 6, 8);
        w.position.set(lerp(a.x, b.x, u), lerp(a.y, b.y, u) + 24 * Math.sin(Math.PI * u), 8); w.scale.setScalar(0.7 + 0.6 * u); w.rotation.set(0, 0, 0.5 * (1 - u));
      });
      // ---- trampoline: the hat on the floor; squash on every take-off, the rim "chings" on every roll hit (hi-hat)
      if (tt >= 78.05) {
        P.tramp.visible = true; const takeoffs = [TRIP[1], TRIP[2], TRIP[3], LAST];
        const s = Math.min(...takeoffs.map((e) => { const d = tt - T.snap(e); return d >= -0.05 ? Math.abs(d + 0.0) : 9; }));
        if (flat2D) P.tramp.visible = false;
        W.put(flat2D ? V4.tramp : P.tramp, { x: TRAMP_X, y: 0, z: 0, anim: 'rest', frame: t < IMP() ? (s < 0.04 ? 1 : s < 0.1 ? 2 : 0) : 0 });
      }

      // ---- heroes
      const H = heroes(t);
      const chuteOn = t >= IMP() && t < LAND_C + 0.12;
      for (const [n, s] of Object.entries(H)) {
        TP.heroes2D[n].visible = false;
        const hide = chuteOn && (n === 'charlie' ? t < LAND_C : t < LAND_J + 0.02);
        if (hide) continue;
        if (MO && t >= IMP()) continue;   // (v43 walk) mocap figures below
        W.put(t < IMP() ? TP.heroes2D[n] : W.heroes[n], { ...s, rotY: t >= IMP() && !flyPos ? -45 * smooth(IMP(), 81.9, t) * DEG : 0 });
      }
      if (flyPos && !MO) faceCam(Object.values(W.heroes), flyPos, 0.6 * smooth(82.31, 83.0, t));
      // the boomerang hat is in the air -> Charlie is hatless (density 2b figures: set({ hat: false }), per call)
      if (!MO && t >= IMP() && W.heroes.charlie.visible && W.heroes.charlie.figure && hatOff(t)) W.heroes.charlie.set({ hat: false });
      // (v43 walk) the mocap heroes: visible from their landing (the chute carries them until then); hatless Charlie while the hat flies
      const HP = {};
      if (MO && t >= IMP()) {
        MO.PB.begin(); MO.R.begin(); const F = MO.F;
        for (const n of ['jade', 'charlie', 'max']) {
          if (t < W_LAND[n] - 1e-6) continue;
          const fig = n === 'charlie' && hatOff(t) ? F.charlieNH : F[n]; fig.group.visible = true;
          const tw = MO.tw?.[n]; const air = !MO.mocapB && !MO.mix && WALK_V48 === 'twirl' && n === 'jade' && t > V48.twirl[0] && t < V48.twirl[1];   // (v48 walk) FK in the hop
          fig.apply(tw || MO.tr[n], t, { layers: WL[n], look: WLOOK[n], pencil: n === 'jade', ik: !air }); HP[n] = fig;
        }
        if (MO.gltf) gltfApply(MO, HP, t);   // (engine_gltf)
      }
      // ---- the hat parachute: Charlie under the canopy, Jade (front boot) + Max (back boot) dangling
      const C = TP.chute; [C.charlie, C.jade, C.max, ...(C.canopy ? [C.canopy] : []), ...C.strings].forEach((o) => (o.visible = false));
      if (chuteOn) {
        const ch = chuteAt(t); const rz = ch.sway * DEG; const k = smooth(IMP(), IMP() + 0.24, t);
        const zc = lerp(24, -7, smooth(81.25, LAND_J, t));   // drift in FRONT of the 出发 gate, then onto Charlie's lane
        if (t < LAND_C) {
          W.put(C.charlie, { x: ch.x, y: ch.y + C.cH, z: zc, anim: 'pose', t: t * 1.0 }); C.charlie.rotation.set(0, -30 * DEG * smooth(IMP(), 81.5, t), rz * 0.5);
          if (C.canopy && ch.open > 0.01) {
            const hy = ch.y + (C.canopyH ?? C.cH); W.put(C.canopy, { x: ch.x, y: hy + 10, z: zc, anim: 'pose', t: t }); C.canopy.scale.set(ch.open, ch.open, 1); C.canopy.rotation.set(0, -30 * DEG * smooth(IMP(), 81.5, t), rz * 0.5);
            C.strings.forEach((m, i) => { const ox = [-30, -12, 12, 30][i] * 1.25 * ch.open, a = V(ch.x + ox, hy + 10 + 2, zc), b = V(ch.x + (i < 2 ? -3 : 3), hy - 1, zc);
              const d = b.clone().sub(a); m.visible = true; m.position.copy(a); m.scale.set(1, d.length(), 1); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); });
          }
        }
        // grab points: the art's per-frame boots (charlie_parachute_carry) or the stand-in's boots; yaw-rotated with Charlie
        const yaw = -30 * DEG * smooth(IMP(), 81.5, t), pop = C.hasCarry ? C.pop(t) : 1;
        if (C.hasCarry) C.charlie.scale.set(pop, pop, pop);
        if (t < LAND_J + 0.02) for (const n of ['jade', 'max']) {
          const [ox, oy] = C.boot[n]; const bx = ox * pop * Math.cos(yaw), bz = -ox * pop * Math.sin(yaw);
          const free = { x: APEX[n][0], y: APEX[n][1] - 60 * Math.pow(Math.max(0, t - IMP()), 2) };
          const hang = { x: ch.x + bx, y: ch.y + oy * pop };
          const g = C[n]; W.put(g, { x: lerp(free.x, hang.x, k), y: lerp(free.y + 41, hang.y, k), z: zc + bz + (n === 'jade' ? 2 : -2), anim: 'pose', t: t + (n === 'jade' ? 0.3 : 0) });
          g.rotation.set(0, yaw, rz + (C.hasCarry ? (n === 'jade' ? -4 : 4) : (n === 'jade' ? -12 : 12)) * DEG * k);
        }
      }

      // ---- the four chant characters slam in the VOID sky (stroke order, fast), then hang in the 3D sky
      P.chant.forEach((g, i) => {
        const te = CUE.chant[i]; if (t < T.snap(te) - 1e-6) return; g.visible = true;
        const s = t - te; const n = g.hz.vox.strokeCount;
        for (let k = 0; k < n; k++) g.hz.setProgress(k, clamp01((s - k * 0.025) / 0.05));
        const punch = (s < 0.12 ? 1.25 - 0.25 * (s / 0.12) : 1) * 0.8;
        g.scale.setScalar(punch); g.position.set(CH[i][0] - (g.box.w * punch) / 2, CH[i][1] - (g.box.h * punch) / 2, 2);
      });

      roadState(TP, t);
      // ---- Charlie's boomerang hat (hatPos, in setup)
      const hatTrail = [];
      const hf = HAT.find(([a, , c]) => t >= a && t < c);
      if (hf && t >= IMP()) {
        const i = HAT.indexOf(hf); const p = hatPos(i, t);
        W.put(P.boomer, { x: p.x, y: p.y, z: p.z, anim: 'spin', t: t * 2 }); P.boomer.scale.set(2, 2, 2);
        for (let ts = hf[0]; ts < t; ts += 0.035) if (t - ts < 0.3) { const q = hatPos(i, ts); hatTrail.push({ t0: ts, x: q.x, y: q.y, z: q.z, n: 2, speed: 6, up: 2, g: 10, dur: 0.3, seed: Math.round(ts * 1000), colors: ['#ffb02e', '#ffe14d'] }); }
      }
      // ---- Max's chord: a beam from the guitar to the switch on the click
      P.beam.visible = false;
      const ci = CLICKS.findIndex((te) => t >= T.snap(te) - 1e-6 && t < te + 0.2);
      if (ci >= 0 && t >= IMP()) {
        const rp = W.heroes.max.position; const sw = TP.switches[ci].position; const te = CLICKS[ci];
        const gtr = HP.max?.F.items.guitar; const from = HP.max ? (gtr?.userData.strum ? gtr.localToWorld(gtr.userData.strum.clone()) : HP.max.group.position.clone().add(V(16, 25, 0))) : V(rp.x + 16, 25, rp.z);   // (v43 walk) from his guitar
        P.beam.visible = true; P.beam.set([from, V(sw.x, sw.y + 43, sw.z)], clamp01((t - te + 0.034) / 0.08), { width: 0.8 });
      }
      // ---- Jade's flick: a short rainbow streak from her pencil to the cypress tip (the tree colours from the tip down)
      const fl = WHISTLE_HITS.find(([te]) => t >= te - 0.02 && t < te + 0.16);
      if (fl && t >= IMP()) {
        const [te, k] = fl; const jp = W.heroes.jade.position.x;
        const pen = HP.jade?.F.items.pencilR;   // (v43 walk) from her rainbow pencil (mocap hand)
        const a = HP.jade ? (pen ? pen.getWorldPosition(V(0, 0, 0)) : HP.jade.hand('R')) : V(jp + 26, (H.jade.y || 0) + 36, W.heroes.jade.position.z + 2), b = treeTip(k);   // from the rainbow pencil's tip
        P.beam2.visible = true; P.beam2.set([a, b], clamp01((t - te + 0.02) / 0.1), { width: 0.9, colors: ['#ff4d6d', '#ffb02e', '#ffe14d', '#4fd06a', '#2bb4e8', '#a35cff'] });
      }
      // ---- particles: tree sparks, ping pops, road dust, landing dust, drum-block dust, hi-hat chings
      P.sparks.visible = true; P.sparks.run(t, [
        ...hatTrail,
        ...WHISTLE_HITS.map(([te, k], i) => { const p = treeTip(k); return { t0: te + 0.08, x: p.x, y: p.y, z: p.z, n: 14, speed: 50, up: 20, g: 60, dur: 0.6, seed: 10 + i, colors: ['#ff4d6d', '#ffe14d', '#4fd06a', '#2bb4e8', '#a35cff'] }; }),
        ...CLICKS.map((te, i) => { const sw = TP.switches[i].position; return { t0: te, x: sw.x, y: sw.y + 43, z: sw.z, n: 22, speed: 60, up: 30, g: 90, dur: 0.5, seed: 70 + i, colors: ['#ffb02e', '#ffffff', '#3ad06a'] }; }),
        ...(t < IMP() ? CUE.roll.map((te, i) => ({ t0: te, x: TRAMP_X + (i % 2 ? 22 : -22), y: 7, z: 4, n: 4, speed: 34, up: 30, g: 120, dur: 0.22, seed: 90 + i, colors: ['#ffe14d', '#ffffff'] })) : []),
      ]);
      P.burst.visible = true; P.burst.run(t, [
        ...['jade', 'max', 'charlie'].map((n, i) => { const tl = n === 'charlie' ? LAND_C : LAND_J; const ch = chuteAt(tl); return { t0: tl, x: ch.x + (n === 'jade' ? 9 : n === 'max' ? -10 : 0), y: 0, z: ZOF[n], n: 12, speed: 40, up: 18, g: 120, dur: 0.6, seed: 3 + i, size: 1.2 }; }),
        ...(t >= 82.2 ? puffs44 : []),   // (v44 walk)
        ...TP.bricks.filter((b) => b.k === 0 || (b.k % (b.c + 1)) === 0).map((b, i) => ({ t0: CUE.roll[b.hit], x: colX(b.c), y: (b.k + 1) * STEP.bh, z: 0, n: 5, speed: 30, up: 30, g: 200, dur: 0.3, seed: 40 + i, size: 0.7 })),
        ...SEGS.slice(1, 4).map(([x0, x1, te], i) => ({ t0: te + 0.05, x: (x0 + x1) / 2, y: 0, z: 0, n: 40, speed: 70, up: 26, g: 140, dur: 0.7, seed: 120 + i, size: 1.6, spread: (x1 - x0) / 2 })),
      ]);
      if (T.exactFrame(t, [IMP()])) fx.flash = 0.35;

      // ---- UI: HUD (+ acting hero) and the build bar; they shatter on the impact (turn_ui.js)
      const chantOn = t >= 79.36 && t < 81.0;
      const slotFlash = act === 'jade' ? T.pulse(tt, CUE.roll, 0.08) : act === 'charlie' ? T.pulse(tt, TRIP, 0.12) : act === 'max' ? 0.45 : 0;
      ui.update(t, { singing: { jade: chantOn, charlie: chantOn, max: chantOn }, active: t < IMP() ? act : null, slot: act ? 0 : null, slotFlash });
      return { camera, target, focus: HP.jade ? V(HP.jade.group.position.x, 20, 0) : V(H.jade.x, 20, 0), look, shadowExtent, virtFov, distOffset: 0, ui2d: { scene: ui.scene, cam: ui.cam }, noSubs: t < IMP() };
    },
  });
  const r0 = sc.render;
  sc.render = (t, target) => { ui.renderPre(); r0(t, target); };
  return sc;
}
