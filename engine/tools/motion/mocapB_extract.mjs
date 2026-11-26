// (walk_mocapB, 2026-11-25) VIDEO mocap -> voxfig rig: GVHMR SMPL takes (engine/out/dev/mocap_r12/work/post_smpl.py -> take_<id>.json:
// world joint positions + rotations of the 22 SMPL body joints, gravity-up, 24 fps, contacts) retargeted with the same direction-based
// method as tools/motion/mocap_extract.mjs (whose UAL / HY paths are untouched; this is a separate tool on purpose).
//   node tools/motion/mocapB_extract.mjs <config.json>   -> assets/mocap/mocapB/mocapB_rig.json
// config: { clips: { name: { take: 'path/take_<id>.json', a: s, b: s, mirror?: bool } } }
// Differences from the UAL / HY extractor:
//   - the take is a one-shot PERFORMANCE (walk + jump + landing), not a loop. Its facing yaw (smoothed) and its pelvis ground track are
//     taken OUT of the pose and written as a per-frame trajectory `traj` [x, z, h] (design units, our axes, h = our heading), so the
//     engine (src/core/motion/mocapB.js) moves the figure group along it and the clip only holds the body (root dx = dz = 0).
//   - root height re-solved on OUR leg FK at the contact frames (planted sole at y = 0), flight frames = the take's pelvis motion + the
//     interpolated correction (as the HY path), so jumps keep their height.
//   - contacts per frame from the take (GVHMR static-joint logits OR low + slow feet), merged / de-flickered here; strike times listed
//     (clip seconds) for the engine's beat warp.
//   - no finger joints in SMPL body: wrist flex extras = 0.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as THREE from 'three';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const cfgPath = process.argv[2]; if (!cfgPath) { console.error('usage: mocapB_extract.mjs <config.json>'); process.exit(1); }
const CFG = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
export const JOINTS = ['legs', 'body', 'head', 'shoulderR', 'elbowR', 'shoulderL', 'elbowL', 'hipR', 'kneeR', 'hipL', 'kneeL'];
const RIG = { hip: 45.5, thigh: 21, shinAnkle: 18.5, shinSole: 24.5, legZ: 6.3, heel: -4.2, toe: 9.6 };
const MAP = { pelvis: 'Pelvis', spine_01: 'Spine1', spine_03: 'Spine3', neck_01: 'Neck', Head: 'Head', upperarm_r: 'R_Shoulder', lowerarm_r: 'R_Elbow', hand_r: 'R_Wrist',
  upperarm_l: 'L_Shoulder', lowerarm_l: 'L_Elbow', hand_l: 'L_Wrist', thigh_r: 'R_Hip', calf_r: 'R_Knee', foot_r: 'R_Ankle', ball_r: 'R_Foot', thigh_l: 'L_Hip', calf_l: 'L_Knee',
  foot_l: 'L_Ankle', ball_l: 'L_Foot' };
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const C = new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), Math.PI / 2), Ci = C.clone().invert();
const cv = (v) => v.clone().applyQuaternion(C);
const cq = (q) => C.clone().multiply(q).multiply(Ci);
const UP = V(0, 1, 0);
const gauss = (arr, sig) => { if (sig <= 0) return arr.slice(); const K = Math.ceil(3 * sig), w = []; for (let k = -K; k <= K; k++) w.push(Math.exp(-0.5 * (k / sig) ** 2));
  return arr.map((_, i) => { let a = 0, s = 0; for (let k = -K; k <= K; k++) { const j = Math.max(0, Math.min(arr.length - 1, i + k)); a += w[k + K] * arr[j]; s += w[k + K]; } return a / s; }); };
const MIRROR_NAME = (n) => (n.startsWith('L_') ? 'R_' + n.slice(2) : n.startsWith('R_') ? 'L_' + n.slice(2) : n);

/** one take window -> frames of { P: {ual bone: Vector3}, Q: {ual bone: Quaternion} } with the facing yaw removed + the trajectory */
function loadTake(spec) {
  const J = JSON.parse(fs.readFileSync(path.resolve(path.dirname(cfgPath), spec.take), 'utf8'));
  const fps = J.fps, i0 = Math.max(0, Math.round(spec.a * fps)), i1 = Math.min(J.L - 1, Math.round(spec.b * fps));
  const idx = J.names.reduce((m, n, i) => ((m[n] = i), m), {});
  const raw = [];
  for (let i = i0; i <= i1; i++) {
    const P = {}, Q = {};
    for (const n of J.names) {
      const src = spec.mirror ? MIRROR_NAME(n) : n; const p = J.P[i][idx[src]], q = J.Q[i][idx[src]];
      // mirror across the x = 0 plane (SMPL +x = left): positions x -> -x, rotations (x, y, z, w) -> (x, -y, -z, w)
      P[n] = spec.mirror ? V(-p[0], p[1], p[2]) : V(p[0], p[1], p[2]); Q[n] = spec.mirror ? new THREE.Quaternion(q[0], -q[1], -q[2], q[3]) : new THREE.Quaternion(q[0], q[1], q[2], q[3]);
    }
    raw.push({ P, Q });
  }
  // facing yaw per frame (hips line x up), unwrapped, smoothed; pelvis ground track smoothed lightly
  let yaw = raw.map((W) => { const d = W.P.L_Hip.clone().sub(W.P.R_Hip).cross(UP); return Math.atan2(d.x, d.z); });
  for (let i = 1; i < yaw.length; i++) { while (yaw[i] - yaw[i - 1] > Math.PI) yaw[i] -= 2 * Math.PI; while (yaw[i] - yaw[i - 1] < -Math.PI) yaw[i] += 2 * Math.PI; }
  const yawS = gauss(yaw, spec.yawSigma ?? 2.5);
  const px = gauss(raw.map((W) => W.P.Pelvis.x), spec.trajSigma ?? 1), pz = gauss(raw.map((W) => W.P.Pelvis.z), spec.trajSigma ?? 1);
  const frames = raw.map((W, i) => {
    const rot = new THREE.Quaternion().setFromAxisAngle(UP, -yawS[i]), o = V(px[i], 0, pz[i]);
    const P = {}, Q = {};
    for (const [u, s] of Object.entries(MAP)) { P[u] = W.P[s].clone().sub(o).applyQuaternion(rot); Q[u] = W.Q[s].clone().premultiply(rot); }
    return { P, Q };
  });
  // contacts (de-flickered: runs shorter than 2 frames removed both ways)
  const cont = {};
  for (const sd of ['R', 'L']) {
    const f = J.contact[sd].flag.slice(i0, i1 + 1).map(Boolean);
    for (const val of [true, false]) { let a = 0; for (let i = 0; i <= f.length; i++) { if (i < f.length && f[i] === val) continue; if (i - a < (val ? 2 : 2) && a > 0 && i < f.length) for (let k = a; k < i; k++) f[k] = !val; a = i + 1; } }
    cont[spec.mirror ? (sd === 'R' ? 'L' : 'R') : sd] = f;
  }
  // our-axes trajectory: mocap (x, z) -> ours (z, -x); heading h = -yaw (mocap yaw from +z toward +x)
  const traj = frames.map((_, i) => [pz[i], -px[i], -yawS[i]]);
  return { fps, frames, cont, traj, n: frames.length, yawRaw: yaw, take: J };
}

const TK = Object.fromEntries(Object.entries(CFG.clips).map(([n, s]) => [n, loadTake(s)]));
// bind = the SMPL rest (T-pose, identity world rotations)
const restOf = (tk) => { const R = tk.take.rest, idx = tk.take.names.reduce((m, n, i) => ((m[n] = i), m), {}); const P = {}, Q = {};
  for (const [u, s] of Object.entries(MAP)) { const p = R[idx[s]]; P[u] = V(p[0], p[1], p[2]); Q[u] = new THREE.Quaternion(); } return { P, Q }; };
const B0 = restOf(Object.values(TK)[0]);
const LEGM = (B0.P.thigh_l.distanceTo(B0.P.calf_l) + B0.P.calf_l.distanceTo(B0.P.foot_l)) * RIG.hip / (RIG.thigh + RIG.shinAnkle);
const K = RIG.hip / LEGM;

// hinge axes (elbow / knee) in the upper bone's local frame, averaged over every frame of every take (weighted by sin(bend))
const CH = { R: { arm: ['upperarm_r', 'lowerarm_r', 'hand_r'], leg: ['thigh_r', 'calf_r', 'foot_r'] }, L: { arm: ['upperarm_l', 'lowerarm_l', 'hand_l'], leg: ['thigh_l', 'calf_l', 'foot_l'] } };
const HINGE = {};
for (const sd of ['R', 'L']) for (const limb of ['arm', 'leg']) {
  const [a, b, c] = CH[sd][limb]; const acc = V(0, 0, 0);
  for (const tk of Object.values(TK)) for (const W of tk.frames) { const qi = W.Q[a].clone().invert();
    const du = W.P[b].clone().sub(W.P[a]).applyQuaternion(qi).normalize(), dl = W.P[c].clone().sub(W.P[b]).applyQuaternion(qi).normalize(); acc.add(du.clone().cross(dl)); }
  HINGE[sd + limb] = acc.normalize();
}
console.log('hinge axes (upper-bone local):', Object.fromEntries(Object.entries(HINGE).map(([k, v]) => [k, v.toArray().map((x) => +x.toFixed(3))])));

const basis = (d, n) => { const b = d.clone().cross(n); return new THREE.Matrix4().makeBasis(d, n, b); };
const REST = { arm: basis(V(0, -1, 0), V(0, 0, 1)), leg: basis(V(0, -1, 0), V(0, 0, -1)) };
const restInvT = { arm: REST.arm.clone().transpose(), leg: REST.leg.clone().transpose() };
function limbRot(kind, d, n, qp) {
  const qi = qp.clone().invert(); const dl = d.clone().applyQuaternion(qi).normalize(); let nl = n.clone().applyQuaternion(qi);
  nl.addScaledVector(dl, -nl.dot(dl)).normalize();
  const m = basis(dl, nl).multiply(restInvT[kind]); return new THREE.Quaternion().setFromRotationMatrix(m);
}
const hingeAngle = (du, dl, n) => Math.max(0, Math.min(2.7, Math.atan2(du.clone().cross(dl).dot(n), du.dot(dl))));

function frame(W, B) {
  const rel = (bone) => cq(W.Q[bone].clone().multiply(B.Q[bone].clone().invert()));
  const q = {};
  q.legs = rel('pelvis');
  q.body = rel('pelvis').slerp(rel('spine_03'), 0.8);
  q.head = q.body.clone().invert().multiply(rel('neck_01').slerp(rel('Head'), 0.6));
  const out = { q, ankle: {} };
  for (const sd of ['R', 'L']) {
    for (const limb of ['arm', 'leg']) {
      const [a, b, c] = CH[sd][limb];
      const du = cv(W.P[b].clone().sub(W.P[a])).normalize(), dl = cv(W.P[c].clone().sub(W.P[b])).normalize();
      const n = cv(HINGE[sd + limb].clone().applyQuaternion(W.Q[a])).normalize();
      const parent = limb === 'arm' ? q.body : q.legs; const th = hingeAngle(du, dl, n);
      if (limb === 'arm') { q['shoulder' + sd] = limbRot('arm', du, n, parent); q['elbow' + sd] = new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), th); }
      else { q['hip' + sd] = limbRot('leg', du, n, parent); q['knee' + sd] = new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), -th); }
    }
    const s = sd.toLowerCase(), fd = cv(W.P['ball_' + s].clone().sub(W.P['foot_' + s])).normalize(), fb = cv(B.P['ball_' + s].clone().sub(B.P['foot_' + s])).normalize();
    const shinQ = q.legs.clone().multiply(q['hip' + sd]).multiply(q['knee' + sd]); const fl = fd.applyQuaternion(shinQ.clone().invert());
    out.ankle[sd] = Math.atan2(fl.y, fl.x) - Math.atan2(fb.y, fb.x);
  }
  const b2 = rel('pelvis').slerp(rel('spine_01'), 0.6), chW = rel('spine_03'), nh = rel('neck_01').slerp(rel('Head'), 0.6);
  out.ex = { body2: b2, chest: b2.clone().invert().multiply(chW), head2: chW.clone().invert().multiply(nh) };
  out.pel = cv(W.P.pelvis);
  return out;
}
function legFK(fr, sd, dy = 0) {
  const H = V(0, RIG.hip + dy, 0), z = sd === 'R' ? RIG.legZ : -RIG.legZ;
  const qh = fr.q.legs.clone().multiply(fr.q['hip' + sd]); const qk = qh.clone().multiply(fr.q['knee' + sd]);
  const knee = H.clone().add(V(0, 0, z).applyQuaternion(fr.q.legs)).add(V(0, -RIG.thigh, 0).applyQuaternion(qh));
  const heel = knee.clone().add(V(RIG.heel, -RIG.shinSole, 0).applyQuaternion(qk)), toe = knee.clone().add(V(RIG.toe, -RIG.shinSole, 0).applyQuaternion(qk));
  return { low: Math.min(heel.y, toe.y), heel, toe };
}

const r4 = (x) => Math.round(x * 1e4) / 1e4;
const OUT = { meta: { source: 'GVHMR (zju3dv, video -> SMPL-X body params) on the walkref_r12 video-model reference clips (walk_mocapB); fixed neutral skeleton, no SMPL body-model files',
  generated: 'tools/motion/mocapB_extract.mjs', config: CFG, rig: RIG, joints: JOINTS, designPerMetre: r4(K),
  frame: 'per frame: [11 joint quats (44)] [root dx, dy, dz] [ankle pitch R, L] [contact R, L]; root dx = dz = 0 (travel + facing in traj)',
  traj: 'per frame [x, z (design units, our axes: +x = the take\'s start facing... raw, rotate in the engine), h (our heading, rad)]', extra: 'clip.ex per frame: [body2, chest, head2 quats, wrist R, L = 0]' }, clips: {} };

for (const [name, tk] of Object.entries(TK)) {
  const F = tk.frames.map((W) => frame(W, B0)), n = F.length, fps = tk.fps;
  const cont = tk.cont;
  // root height: contact frames solve the planted sole onto y = 0 on our legs; flight = take pelvis motion + interpolated correction
  const dyC = F.map((f, i) => { const lows = ['R', 'L'].filter((s) => cont[s][i]).map((s) => legFK(f, s).low); return lows.length ? -Math.max(...lows) : null; });
  const legLen = B0.P.thigh_l.distanceTo(B0.P.calf_l) + B0.P.calf_l.distanceTo(B0.P.foot_l) + 0.08;   // hip -> floor (m) at the rest stance (ankle ~8 cm)
  const dyM = F.map((f) => (f.pel.y - legLen - (B0.P.pelvis.y - B0.P.thigh_l.y)) * K);
  const corr = dyC.map((d, i) => (d === null ? null : d - dyM[i]));
  const dy = F.map((_, i) => {
    if (corr[i] !== null) return dyC[i];
    let a = -1, b = -1; for (let k = 1; k < n && (a < 0 || b < 0); k++) { if (a < 0 && i - k >= 0 && corr[i - k] !== null) a = k; if (b < 0 && i + k < n && corr[i + k] !== null) b = k; }
    const ca = a > 0 ? corr[i - a] : null, cb = b > 0 ? corr[i + b] : null; const c = ca === null ? (cb ?? 0) : cb === null ? ca : (ca * b + cb * a) / (a + b); return dyM[i] + c; });
  const dyS = gauss(dy, 1.0);
  const frames = [], ex = [];
  for (const [i, f] of F.entries()) {
    const row = []; for (const j of JOINTS) { const qq = f.q[j]; row.push(r4(qq.x), r4(qq.y), r4(qq.z), r4(qq.w)); }
    row.push(0, r4(dyS[i]), 0, r4(f.ankle.R), r4(f.ankle.L), cont.R[i] ? 1 : 0, cont.L[i] ? 1 : 0); frames.push(row);
    const e = f.ex, xr = []; for (const k of ['body2', 'chest', 'head2']) xr.push(r4(e[k].x), r4(e[k].y), r4(e[k].z), r4(e[k].w)); xr.push(0, 0); ex.push(xr);
  }
  // contact intervals in u (= frame / (n - 1)), strikes in clip seconds
  const ivs = { R: [], L: [] }, strikes = [];
  for (const s of ['R', 'L']) { let a = -1; for (let i = 0; i <= n; i++) { const on = i < n && cont[s][i]; if (on && a < 0) a = i; if (!on && a >= 0) { ivs[s].push([r4(a / (n - 1)), r4(Math.min(1, i / (n - 1)))]); if (a > 0) strikes.push({ t: r4(a / fps), foot: s }); a = -1; } } }
  strikes.sort((x, y) => x.t - y.t);
  const traj = tk.traj.map(([x, z, h]) => [r4(x * K), r4(z * K), r4(h)]);
  OUT.clips[name] = { src: CFG.clips[name].take + ` [${CFG.clips[name].a}, ${CFG.clips[name].b}] s`, loop: false, dur: r4((n - 1) / fps), fps, n, loco: false, phase0: 0, speedMocap: 0, speed: 0, stride: 0,
    contacts: ivs, strikes, traj, frames, ex };
  const air = F.map((_, i) => !cont.R[i] && !cont.L[i]).filter(Boolean).length;
  const tr0 = traj[0], tr1 = traj[n - 1];
  console.log(name.padEnd(12), `n ${n} dur ${((n - 1) / fps).toFixed(2)} strikes ${strikes.map((s) => s.foot + s.t.toFixed(2)).join(' ')} air frames ${air} dy ${Math.min(...dyS).toFixed(1)}..${Math.max(...dyS).toFixed(1)} travel ${Math.hypot(tr1[0] - tr0[0], tr1[1] - tr0[1]).toFixed(1)} du, yaw ${((tr1[2] - tr0[2]) * 57.3).toFixed(0)} deg`);
}
const out = path.join(ROOT, CFG.out || 'assets/mocap/mocapB/mocapB_rig.json');   // (walk_mix) CFG.out: another rig file (default unchanged)
fs.mkdirSync(path.dirname(out), { recursive: true }); fs.writeFileSync(out, JSON.stringify(OUT));
console.log('wrote', out, (fs.statSync(out).size / 1024).toFixed(0) + ' KB', 'K', K.toFixed(2));
