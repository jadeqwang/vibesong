// (walk_keyA, 2026-11-25) HAND-KEYED walk-dance for the r10 heroes, 81.4-86.4 (act3.turn), studied from the video-model refs in
// out/review/walkref_r12 (checkpoint engine/checkpoints/walk_keyA.md):
//   F (Jade, side): "walk, walk, KNEE LIFT" groove walk; bent elbows swinging opposite at waist height with a chest twist;
//                   the jump lands feet together under the hips on soft knees and walks straight on
//   D (Jade, front): tuck jump with the arms pulled in / crossed at the chest; the landing opens one arm out to the side
//   B (ours, Veo):   bouncy steps with alternating shoulder pops and hip sway; Jade's high kick then a heel-down step;
//                   Max flings his strumming arm up overhead after a chord; Jade ends on a cute wrist-flick pose by her chin
// OPT-IN: ?walk=keyA (render.js --walk keyA), meant with --cast r10 --pants v1. Same paths, beat-locked footfalls, camera, story beats
// (step-off, twirl, flicks, hat tip, hat throws, chords) as the v48 walk; this only changes HOW they move:
//   - keyed arm-groove layers (replace the UAL 'dance' groove; actions still blend over them)
//   - an additive pose hook (track.post, figure.js poseAt): pelvis sway, shoulder pops, chest twist / pop, head nods, knee lifts
//   - root: weight shift over the planted foot, a sharper beat bounce, twirl prep dip and a soft landing
import * as T from '../../show/timing.js';
import * as THREE from 'three';
import { keyedClip } from '../motion/clips.js';

export const WALK_KEYA = (() => { try { return new URLSearchParams(globalThis.location?.search || '').get('walk') === 'keyA'; } catch (e) { return false; } })();

const DEG = Math.PI / 180;
const sm = (a, b, x) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };
const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1);
const _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion();

/** tunables (deg / world units at Jade's scale) */
export const KA = {
  end: [86.25, 86.55],
  twirl: [83.70, 84.10], prep: [83.48, 83.70], land: [84.10, 84.34],
  sway: { jade: 1.6, charlie: 1.2, max: 1.0 },              // root shift over the planted foot (world u)
  pelvis: { jade: 6, charlie: 4, max: 3.5 },                // pelvis roll (hip drops on the swing side)
  pop: { jade: 4.5, charlie: 5, max: 3 },                    // chest roll, alternating per beat (shoulder pop)
  twist: { jade: 9, charlie: 7, max: 3 },                    // chest yaw with the arm swing
  chest: { jade: 3, charlie: 2, max: 7 },                    // chest pitch pop forward on the beat (Max: a rock nod)
  nod: { jade: 5, charlie: 6, max: 9 },                      // head nod on the beat
  bounce: { jade: 1.6, charlie: 1.3, max: 1.8 },             // extra sharp dip on the beat (on top of the v48 dip)
  lift: { jade: { R: [38, 62], L: [14, 26] }, charlie: { R: [12, 22], L: [12, 22] }, max: { R: [10, 20], L: [22, 40] } },   // swing knee lift [hip, knee]
  kickAt: 84.56,                                             // Jade's kick: the swing whose middle is nearest this (B: kick on the "and")
  flings: [[83.13, 83.58], [85.59, 86.02]],                  // Max: arm flung up overhead after chords 2 (83.09) and 3 (85.56); peak before the 85.75 cut
  bow: [84.02, 84.50],                                       // Charlie: the hat tip becomes a little bow toward Jade
  wink: [85.93, 86.45],                                      // Jade: the end pose (left wrist flick at the chin)
};

/** keyed clips (new names only) */
export function keyAClips(C) {
  if (C.ka_arms_jade) return;
  // 2-beat arm groove, phase 0 = right-foot strike (left arm forward); a little elbow snap right after each beat
  const armsKeys = (abd, fwd, back, eF, eB, snap) => {
    const A = (L) => ({ shoulderL: [abd, 0, L ? fwd : back], elbowL: [0, 0, L ? eF : eB], shoulderR: [-abd, 0, L ? back : fwd], elbowR: [0, 0, L ? eB : eF] });
    const S = (L) => { const a = A(L); a.elbowL = [0, 0, a.elbowL[2] + snap]; a.elbowR = [0, 0, a.elbowR[2] + snap]; return a; };
    return [[0, A(true)], [0.1, S(true)], [0.5, A(false)], [0.6, S(false)], [1, A(true)]];
  };
  C.ka_arms_jade = keyedClip('ka_arms_jade', armsKeys(9, 34, -14, 98, 72, 14));
  C.ka_arms_charlie = keyedClip('ka_arms_charlie', armsKeys(15, 26, -10, 84, 66, 10));
  // Jade's twirl arms (D): prep = arms open (wind-up) -> pulled in, crossed at the chest through the spin
  C.ka_twirl = keyedClip('ka_twirl', [
    [0, { shoulderR: [-12, 0, 20], elbowR: [0, 0, 60], shoulderL: [12, 0, 20], elbowL: [0, 0, 60] }],
    [0.38, { shoulderR: [-58, 0, 22], elbowR: [0, 0, 28], shoulderL: [58, 0, 22], elbowL: [0, 0, 28] }],
    [0.55, { shoulderR: [6, 0, 58], elbowR: [0, 0, 128], shoulderL: [-6, 0, 62], elbowL: [0, 0, 124] }],
    [1, { shoulderR: [6, 0, 56], elbowR: [0, 0, 126], shoulderL: [-6, 0, 60], elbowL: [0, 0, 122] }]]);
  // landing (D): the left arm opens out to the side, then eases back into the groove
  C.ka_open_L = keyedClip('ka_open_L', [[0, { shoulderL: [-6, 0, 60], elbowL: [0, 0, 122] }], [0.35, { shoulderL: [72, 0, 18], elbowL: [0, 0, 12] }],
    [0.7, { shoulderL: [66, 0, 22], elbowL: [0, 0, 22] }], [1, { shoulderL: [20, 0, 20], elbowL: [0, 0, 70] }]]);
  // the kick (B): swing thigh up to ~hip height with the knee straightening, then a heel-down step
  for (const sd of ['R', 'L']) C['ka_kick_' + sd] = keyedClip('ka_kick_' + sd, [[0, { ['hip' + sd]: [0, 0, 18], ['knee' + sd]: [0, 0, -45] }],
    [0.25, { ['hip' + sd]: [0, 0, 52], ['knee' + sd]: [0, 0, -70] }], [0.5, { ['hip' + sd]: [0, 0, 82], ['knee' + sd]: [0, 0, -6] }],
    [0.68, { ['hip' + sd]: [0, 0, 70], ['knee' + sd]: [0, 0, -10] }], [1, { ['hip' + sd]: [0, 0, 16], ['knee' + sd]: [0, 0, -4] }]]);
  // Max (B): the strumming arm flung up overhead after the chord, fist high, then back to the strings
  C.ka_fling = keyedClip('ka_fling', [[0, { shoulderR: [-10, 0, 38], elbowR: [0, 0, 70], head: [0, 0, 0] }], [0.25, { shoulderR: [-38, 0, 168], elbowR: [0, 0, 14], head: [0, 0, 14] }],
    [0.65, { shoulderR: [-30, 0, 160], elbowR: [0, 0, 22], head: [0, 0, 10] }], [1, { shoulderR: [-10, 0, 38], elbowR: [0, 0, 70], head: [0, 0, 0] }]]);
  // Jade's end pose (B): left wrist flick up by the chin, head tilted
  C.ka_wink = keyedClip('ka_wink', [[0, {}], [0.3, { shoulderL: [-14, 0, 70], elbowL: [0, 0, 142], head: [-12, 0, 0] }], [1, { shoulderL: [-12, 0, 72], elbowL: [0, 0, 140], head: [-10, 0, 0] }]]);
}

/** swing intervals of a track view (gaps between its foot contacts) */
function swings(w, sd) { const C = w.contacts[sd]; const out = []; for (let i = 0; i < C.length - 1; i++) out.push({ sd, t0: C[i].t1, t1: C[i + 1].t0 }); return out; }
/** beat parity of the right foot's strikes after go (0 / 1), so the arm groove's phase 0 = a right-foot strike */
function rParity(w, go) { const f = w.contacts.R.find((iv) => iv.t0 > go + 0.3); return f ? ((Math.round(T.beatAt(f.t0)) % 2) + 2) % 2 : 0; }

/**
 * Wrap a hero's track view (turn.js wrap(n), after the v48 dip / spin and the pants landing): root sway + bounce, the additive
 * pose hook, Jade's kick. Returns info for keyALayers. go = the hero's step-off.
 */
export function keyAWrap(n, w, go) {
  const S = { R: swings(w, 'R'), L: swings(w, 'L') }; const par = rParity(w, go);
  const env = (t) => sm(go + 0.15, go + 0.6, t) * (1 - sm(KA.end[0], KA.end[1], t)) * (n === 'jade' ? 1 - sm(KA.prep[0] - 0.08, KA.prep[0], t) * (1 - sm(KA.land[1] - 0.04, KA.land[1] + 0.12, t)) : 1);
  // Jade's kick: the swing (either foot) whose middle is nearest KA.kickAt
  let kick = null; if (n === 'jade') for (const s of [...S.R, ...S.L]) { const m = (s.t0 + s.t1) / 2; if (s.t1 - s.t0 > 0.15 && (!kick || Math.abs(m - KA.kickAt) < Math.abs((kick.t0 + kick.t1) / 2 - KA.kickAt))) kick = s; }
  // weight on the right foot 0..1 (single support = 0 / 1; double support ramps toward the newer contact)
  const planted = (sd, t) => w.contacts[sd].find((iv) => t >= iv.t0 && t < iv.t1);
  const wR = (t) => { const r = planted('R', t), l = planted('L', t); if (r && !l) return 1; if (l && !r) return 0; if (!r && !l) return 0.5;
    return r.t0 > l.t0 ? sm(r.t0, Math.min(l.t1, r.t0 + 0.2), t) : 1 - sm(l.t0, Math.min(r.t1, l.t0 + 0.2), t); };
  const side = (t) => { let a = 0; for (const d of [-0.06, -0.03, 0, 0.03, 0.06]) a += wR(t + d); return 2 * a / 5 - 1; };   // -1 (left) .. +1 (right), smoothed
  const beatF = (t) => ((T.beatAt(t) % 1) + 1) % 1;
  const beatK = (t) => Math.floor(T.beatAt(t));
  const hitShape = (f) => Math.exp(-f / 0.18) * (1 - Math.exp(-f / 0.03));   // a sharp accent just after the beat, decaying
  const base = w.state;
  w.state = (t) => { const s = base(t); const k = env(t); let y = s.y, x = s.x, z = s.z;
    if (k > 0) { const sd = side(t) * KA.sway[n] * k; x += -Math.sin(s.h) * sd; z += Math.cos(s.h) * sd; y -= KA.bounce[n] * k * hitShape(beatF(t)) * 2.2; }
    if (n === 'jade') { const p = (t - KA.prep[0]) / (KA.prep[1] - KA.prep[0]), l = (t - KA.land[0]) / (KA.land[1] - KA.land[0]);
      if (p > 0 && p < 1) y -= 2.6 * Math.sin(Math.PI * p);          // a little dip to spring up
      if (l > 0 && l < 1) y -= 3.4 * Math.sin(Math.PI * Math.pow(l, 0.7)); }   // F: a soft landing on bent knees
    return { ...s, x, y, z }; };
  const kickW = (t) => kick ? sm(kick.t0 - 0.02, kick.t0 + 0.04, t) * (1 - sm(kick.t1 - 0.03, kick.t1 + 0.03, t)) : 0;
  w.post = (P, t, fig) => {
    const k = env(t); if (k <= 0) return;
    const sd = side(t), f = beatF(t), bk = beatK(t), hit = hitShape(f), alt = (bk % 2 === 0 ? 1 : -1);
    const ph = (((T.beatAt(t) - par) / 2) % 1 + 1) % 1;   // 0 = right strike (left arm forward)
    // pelvis: the swing-side hip drops (weight out over the planted foot)
    P.quat('legs', _q); _q2.setFromAxisAngle(X, -KA.pelvis[n] * DEG * sd * k); P.setQuat('legs', _q.premultiply(_q2));
    // chest: shoulder pop (alternating roll on each beat), yaw with the arm swing, pitch pop on the beat
    const roll = KA.pop[n] * alt * (0.35 + 0.65 * Math.min(1, hit * 2.2)), yaw = KA.twist[n] * Math.cos(2 * Math.PI * ph), pitch = -KA.chest[n] * Math.min(1, hit * 2.2);
    P.quat('body', _q); _q2.setFromEuler(new THREE.Euler(roll * DEG * k, yaw * DEG * k, pitch * DEG * k)); P.setQuat('body', _q.premultiply(_q2));
    // head: nod on the beat, counter the chest roll (the head stays level, K-pop style)
    P.quat('head', _q); _q2.setFromEuler(new THREE.Euler(-0.6 * roll * DEG * k, -0.5 * yaw * DEG * k, -KA.nod[n] * Math.min(1, hit * 2.2) * DEG * k)); P.setQuat('head', _q.premultiply(_q2));
    // knee lifts in the swing (F: walk, walk, LIFT); not on the kick swing
    const kw = kickW(t);
    for (const s of ['R', 'L']) { const iv = S[s].find((v) => t > v.t0 && t < v.t1); if (!iv) continue; const u = (t - iv.t0) / (iv.t1 - iv.t0); const a = Math.sin(Math.PI * u) ** 1.3 * k * (iv === kick ? 0 : 1);
      if (a <= 0) continue; const [hA, kA] = KA.lift[n][s];
      P.quat('hip' + s, _q); _q2.setFromAxisAngle(Z, hA * DEG * a); P.setQuat('hip' + s, _q.premultiply(_q2));
      P.quat('knee' + s, _q); _q2.setFromAxisAngle(Z, -kA * DEG * a); P.setQuat('knee' + s, _q.premultiply(_q2)); }
    if (kw > 0) { P.quat('body', _q); _q2.setFromAxisAngle(Z, 7 * DEG * kw); P.setQuat('body', _q.premultiply(_q2)); }   // lean back into the kick
    if (n === 'max') { let fw = 0; for (const [a, b] of KA.flings) fw = Math.max(fw, sm(a, a + 0.1, t) * (1 - sm(b - 0.12, b, t))); if (fw > 0) { P.quat('body', _q); _q2.setFromAxisAngle(Z, 6 * DEG * fw); P.setQuat('body', _q.premultiply(_q2)); } }
    if (n === 'charlie') { const bw = sm(KA.bow[0], KA.bow[0] + 0.12, t) * (1 - sm(KA.bow[1] - 0.14, KA.bow[1], t)); if (bw > 0) { P.quat('body', _q); _q2.setFromAxisAngle(Z, -12 * DEG * bw); P.setQuat('body', _q.premultiply(_q2)); } }
  };
  return { kick, par, go };
}

/**
 * Layer edits (turn.js WL / WLOOK after the v48 block): drop the UAL 'dance' groove, add the keyed arm grooves, Jade's twirl
 * arms + landing arm + kick + end pose, Max's arm fling after chord 3. info = { jade, charlie, max } from keyAWrap.
 */
export function keyALayers(WL, info) {
  for (const n of ['jade', 'charlie', 'max']) WL[n] = WL[n].filter((L) => L.clip !== 'dance');
  const grooveP = (n) => (t) => (((T.beatAt(t) - info[n].par) / 2) % 1 + 1) % 1;
  WL.jade.unshift({ clip: 'ka_arms_jade', t0: info.jade.go + 0.2, t1: KA.end[1], fade: 0.35, mask: { shoulderR: 0.9, elbowR: 0.9, shoulderL: 0.9, elbowL: 0.9 }, p: grooveP('jade') });
  WL.charlie.unshift({ clip: 'ka_arms_charlie', t0: info.charlie.go + 0.2, t1: KA.end[1], fade: 0.35, mask: { shoulderR: 0.85, elbowR: 0.85, shoulderL: 0.85, elbowL: 0.85 }, p: grooveP('charlie') });
  const [p0] = KA.prep, [, b] = KA.twirl, tw0 = p0 - 0.04, tw1 = b + 0.02;
  WL.jade.push({ clip: 'ka_twirl', t0: tw0, t1: tw1, fade: 0.08, mask: 'arms', p: (t) => (t - tw0) / (tw1 - tw0) });
  WL.jade.push({ clip: 'ka_open_L', t0: b - 0.04, t1: b + 0.55, fade: 0.1, mask: { shoulderL: 1, elbowL: 1 }, p: (t) => (t - b + 0.04) / 0.59 });
  const kk = info.jade.kick; if (kk) WL.jade.push({ clip: 'ka_kick_' + kk.sd, t0: kk.t0 - 0.02, t1: kk.t1 + 0.03, fade: 0.06, mask: { ['hip' + kk.sd]: 1, ['knee' + kk.sd]: 1 }, p: (t) => (t - kk.t0) / (kk.t1 - kk.t0) });
  WL.jade.push({ clip: 'ka_wink', t0: KA.wink[0], t1: KA.wink[1] + 0.3, fade: 0.12, mask: { shoulderL: 1, elbowL: 1, head: 0.6 }, p: (t) => (t - KA.wink[0]) / (KA.wink[1] - KA.wink[0]) });
  for (const [f0, f1] of KA.flings) WL.max.push({ clip: 'ka_fling', t0: f0, t1: f1, fade: 0.07, mask: { shoulderR: 1, elbowR: 1, head: 0.6 }, p: (t) => (t - f0) / (f1 - f0) });
  console.log(`[engine] [walk keyA] kick ${kk ? kk.sd + ' ' + kk.t0.toFixed(2) + '-' + kk.t1.toFixed(2) : 'none'}; groove parity J${info.jade.par} C${info.charlie.par} M${info.max.par}; go ${['jade', 'charlie', 'max'].map((n) => info[n].go.toFixed(2)).join('/')}`);
}
