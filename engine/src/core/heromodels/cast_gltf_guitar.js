// (engine_gltf) ?gltf=v2: port of the godot_fix_guitar hero.gd guitar layer (bakeoff/godot/scripts/hero.gd, "guitar (godot_fix_guitar)"):
// guitar in a TORSO frame (origin Hips, y Hips->Spine2, x left, z forward), body-clearance solved once against CPU-skinned torso vertices over
// the clip, 3 Hz strap sway (<= 2 cm, never into the belly); own analytic two-bone arm IK to the PALM contact with an explicit palm frame
// (rest finger joints), forearm takes half the hand roll, elbow pushed until the forearm clears the guitar, wrist limiter 55 deg; chord shapes
// on the neck (change every second beat), loose pick grip, strum = flick + deviation from the clip's strum rhythm; Charlie's hat throw
// (84.68-85.32 IK-weight blend to a keyed path); strap ribbon over the left shoulder; cap split into a rigid mesh (held in the hand from the
// grab until the engine's boomerang hat takes over; hidden while that one flies) + hair dome under it.
// All maths in the hero's metre frame (node detached while posing, as in cast_gltf.js). Functions take the GltfHero `H`.
import * as THREE from 'three';
import { STRAP_V, strap2, strapQA } from './cast_gltf_strap.js';
import { GLTF_BASE } from './cast_gltf_preset.js';   // (v7) ?gltf=v7 has base v6   // (strap_fix) ?strap=v2: strap on the skinned surface + QA gaps

const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const smooth01 = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
const DEG = Math.PI / 180;
const wpos = (o, out = V3()) => out.setFromMatrixPosition(o.matrixWorld);
const wq = (o) => { const q = new THREE.Quaternion(); o.matrixWorld.decompose(V3(), q, V3()); return q; };
const basisM = (x, y, z) => new THREE.Matrix4().makeBasis(x, y, z);            // columns (may be improper)
const col = (M, i) => V3(M.elements[i * 4], M.elements[i * 4 + 1], M.elements[i * 4 + 2]);
const qOfM = (M) => { const m = new THREE.Matrix4().extractRotation(M); return new THREE.Quaternion().setFromRotationMatrix(m); };
const rotAx = (v, ax, a) => v.clone().applyAxisAngle(ax.clone().normalize(), a);
function setWorldQuat(o, q) { const pq = o.parent ? wq(o.parent) : new THREE.Quaternion(); o.quaternion.copy(pq.invert().multiply(q)); o.updateMatrixWorld(true); }

export const GSHAPE = {
  strat: { body: { cx: 0.0, a: 0.227, b: 0.165, z0: -0.0225, z1: 0.0285 }, neck: { x0: 0.11, x1: 0.70, zc: 0.017, r: 0.022 }, strum_zone: { x0: -0.11, x1: 0.09, y: 0.035 }, strings_z: 0.040, nut_x: 0.60 },
  acoustic: { body: { cx: 0.0, a: 0.25, b: 0.195, z0: -0.05, z1: 0.05 }, neck: { x0: 0.24, x1: 0.713, zc: 0.042, r: 0.024 }, strum_zone: { x0: -0.04, x1: 0.16, y: 0.04 }, strings_z: 0.062, nut_x: 0.62 } };
const GPARAM = { max: { kind: 'strat', cx: -0.10, cy: 0.12, up: 18, fw: 18, tilt: 10, strum_x: 0.0 }, charlie: { kind: 'acoustic', cx: -0.09, cy: 0.11, up: 14, fw: 10, tilt: 10, strum_x: 0.07 } };
const CHORDS = [
  { dx: 0.0, curl: [[38, 62, 30], [48, 66, 32], [44, 64, 30], [40, 58, 28]], thumb: [12, 8] },
  { dx: -0.045, curl: [[46, 66, 34], [40, 60, 28], [50, 68, 34], [36, 54, 26]], thumb: [16, 10] },
  { dx: 0.035, curl: [[42, 70, 36], [50, 62, 30], [40, 60, 28], [46, 64, 32]], thumb: [10, 6] },
  { dx: -0.02, curl: [[50, 64, 30], [44, 68, 34], [46, 62, 30], [38, 56, 26]], thumb: [14, 8] }];

// ---------------------------------------------------------------- rest pose (skeleton space, from the bones' rest locals)
function restGlobal(H, name) {
  const chain = []; for (let b = H.B[name]; b && b.isBone; b = b.parent) chain.unshift(b);
  const M = new THREE.Matrix4(); for (const b of chain) { const r = H.rest[b.name]; M.multiply(new THREE.Matrix4().compose(r.p, r.q, V3(1, 1, 1))); }
  return M;
}
function handRest(H, s) {
  const g = (n) => restGlobal(H, s + n); const Hm = g('Hand');
  const w = V3().setFromMatrixPosition(Hm), i1 = V3().setFromMatrixPosition(g('HandIndex1')), m1 = V3().setFromMatrixPosition(g('HandMiddle1')), p1 = V3().setFromMatrixPosition(g('HandPinky1'));
  const d = m1.clone().sub(w).normalize(); let a = i1.clone().sub(p1);
  const n = (s === 'Right' ? a.clone().cross(d) : d.clone().cross(a)).normalize();
  a = (s === 'Left' ? n.clone().cross(d) : d.clone().cross(n)).normalize();
  const F = basisM(d, n, a); const HB = new THREE.Matrix4().extractRotation(Hm);
  const Fl = HB.clone().invert().multiply(F);
  const c = w.clone().multiplyScalar(0.5).add(i1.clone().add(m1).add(p1).multiplyScalar(0.5 / 3));
  const cw = c.clone().sub(w); const cF = V3(cw.dot(d), cw.dot(n), cw.dot(a));
  const kw = d.clone().cross(n).normalize(); const fingers = {};
  for (const f of ['Index', 'Middle', 'Ring', 'Pinky', 'Thumb']) { const axes = [];
    for (const j of [1, 2, 3]) { const bn = s + 'Hand' + f + j; const b = H.B[bn]; if (!b) continue;
      const PBi = new THREE.Matrix4().extractRotation(restGlobal(H, b.parent.name)).invert();
      let k = kw; if (f === 'Thumb') { const td = V3().setFromMatrixPosition(g('HandThumb3')).sub(V3().setFromMatrixPosition(g('HandThumb1'))).normalize(); k = td.cross(n).normalize(); }
      axes.push({ b, k: k.clone().transformDirection(PBi), rq: H.rest[bn].q.clone(), dl: d.clone().transformDirection(PBi) }); }
    fingers[f] = axes; }
  return { Fl, cF, len: m1.distanceTo(w), fingers };
}

// ---------------------------------------------------------------- setup
export function setupGuitar2(H, src) {
  const id = H.id; H.GP = GPARAM[id]; H.GS = GSHAPE[H.GP.kind];
  H.guitar = src; H.guitar.name = 'gltf_guitar_' + id; H.node.add(H.guitar);
  H.gpts = {}; H.guitar.traverse((o) => { if (o !== H.guitar && !o.isMesh) H.gpts[o.name] = o; if (o.isMesh) o.castShadow = o.receiveShadow = true; });
  H.strum = H.tm.strum || null;
  H.handRest = {}; H.armLen = {};
  for (const s of ['Left', 'Right']) { H.handRest[s] = handRest(H, s); H.armLen[s] = [H.rest[s + 'ForeArm'].p.length(), H.rest[s + 'Hand'].p.length()]; }
  H.gRot = guitarBasis(H.GP); solveGuitarPlace(H);
  // strap ribbon (positions rewritten per pose)
  const nP = 8 * 6 + 1; const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(nP * 2 * 3), 3)); geo.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(nP * 2 * 3), 3));
  const idx = []; for (let i = 0; i < nP - 1; i++) { const a = 2 * i; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } geo.setIndex(idx);
  H.strap = new THREE.Mesh(geo, H.mkMat({ color: new THREE.Color(0x3a2a20), map: null }, { side: THREE.DoubleSide })); H.strap.name = 'gltf_strap_' + id; H.strap.frustumCulled = false; H.strap.castShadow = H.strap.receiveShadow = true; H.node.add(H.strap);
  if (id === 'charlie' && H.B.Spring_Cap1) splitCap(H);
}
function guitarBasis(GP) {
  const up = GP.up * DEG, fw = GP.fw * DEG, tl = GP.tilt * DEG;
  const X = V3(Math.cos(up) * Math.cos(fw), Math.sin(up), Math.cos(up) * Math.sin(fw)).normalize();
  let Z = V3(0, Math.sin(tl), Math.cos(tl)); Z.sub(X.clone().multiplyScalar(Z.dot(X))).normalize(); const Y = Z.clone().cross(X).normalize();
  return basisM(X, Y, Z);
}
export function torsoFrame(H) {
  const hp = wpos(H.B.Hips), s2 = wpos(H.B.Spine2); const y = s2.sub(hp).normalize();
  const x = wpos(H.B.LeftUpLeg).sub(wpos(H.B.RightUpLeg)).normalize().add(wpos(H.B.LeftArm).sub(wpos(H.B.RightArm)).normalize());
  x.sub(y.clone().multiplyScalar(x.dot(y))).normalize(); const z = x.clone().cross(y).normalize();
  return basisM(x, y, z).setPosition(wpos(H.B.Hips));
}
function torsoSamples(H) {
  let seed = 77; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const TL = new Set(['Hips', 'Spine', 'Spine1', 'Spine2']); const out = [];
  H.model.traverse((m) => { if (!m.isSkinnedMesh) return; const g = m.geometry, SI = g.attributes.skinIndex, SW = g.attributes.skinWeight, n = g.attributes.position.count; const cand = [];
    for (let v = 0; v < n; v++) { let best = 0, bw = -1; for (let k = 0; k < 4; k++) { const w = SW.getComponent(v, k); if (w > bw) { bw = w; best = SI.getComponent(v, k); } } if (TL.has(m.skeleton.bones[best].name)) cand.push(v); }
    for (let j = 0; j < Math.min(2500, cand.length); j++) out.push([m, cand[Math.floor(rnd() * cand.length)]]); });
  return out;
}
const skinPts = (S) => S.map(([m, v]) => m.getVertexPosition(v, V3()).applyMatrix4(m.matrixWorld));
function solveGuitarPlace(H) {
  const B = H.GS.body, S = torsoSamples(H), o0 = V3(H.GP.cx, H.GP.cy, 0), kz = col(H.gRot, 2).z, gRT = H.gRot.clone().transpose();
  const need = [], front = [], halfw = []; const t0 = Math.max(H.presentFrom, H.tA - 0.4);
  for (let k = 0; k < 14; k++) { const tt = t0 + (86.38 - t0) * k / 13; H._evalAnim(tt); H.node.updateMatrixWorld(true);
    const Ti = torsoFrame(H).invert(); const s2y = wpos(H.B.Spine2).applyMatrix4(Ti).y; const zs = [];
    for (const p of skinPts(S)) { const q = p.applyMatrix4(Ti); if (Math.abs(q.y - s2y) < 0.05) { front.push(q.z); halfw.push(Math.abs(q.x)); }
      const l = q.clone().sub(o0).applyMatrix4(gRT); const ex = (l.x - B.cx) / B.a, ey = l.y / B.b; if (ex * ex + ey * ey > 1) continue; zs.push((l.z - (B.z0 - 0.012)) / kz); }
    zs.sort((a, b) => a - b); if (zs.length > 3) need.push(zs[zs.length - 3]); }
  need.sort((a, b) => a - b); const s = need.length ? need[need.length - 1] : 0.15; H.gPos = o0.clone().add(V3(0, 0, s));
  front.sort((a, b) => a - b); halfw.sort((a, b) => a - b);
  H.torsoDims = { front: front.length ? front[Math.floor(front.length * 0.97)] : 0.12, back: front.length ? front[Math.floor(front.length * 0.03)] : -0.1, halfw: halfw.length ? halfw[Math.floor(halfw.length * 0.97)] : 0.17 };
  console.log(`[engine] [gltf cast] ${H.id} guitar placed: torso origin ${H.gPos.toArray().map((v) => v.toFixed(3))} (${need.length} poses, ${S.length} pts), dims ${JSON.stringify(H.torsoDims, (k, v) => (typeof v === 'number' ? +v.toFixed(3) : v))}`);
}
/** guitar world (metre frame) target before sway */
export function guitarWant2(H) { return torsoFrame(H).multiply(H.gRot.clone().setPosition(H.gPos)); }

// ---------------------------------------------------------------- cap split (Charlie)
function splitCap(H) {
  const cb = H.B.Spring_Cap1;
  // charlie_hair (2026-11-27): the glb's `hair_hatless` skinned mesh (bakeoff tools/hair_hatless.py) replaces the dark dome; it is
  // hidden while the cap is on, and the cap-less body copy also drops every face touching a cap vertex (>= 0.5) or a vertex listed in
  // the hair node's extras.hide_body_verts (quantised glTF positions * 5000: cap-edge ring, cap-coloured shards, old hair it covers)
  // (charlie_hair_trim) ?hairlen=T1|T2|T3|P13 (render.js --hairlen; P13 charlie_hair_p13): the trimmed variant node hair_hatless_<T> instead of the default
  // (mc_wings_p13) ?gltf=v6: P13 is the default (Jade approved; cleaned P13c in charlie_w.glb); ?hairlen=curls = the old curly node
  const hl = (() => { try { const q = new URLSearchParams(globalThis.location?.search || ''); const v = q.get('hairlen') ?? (GLTF_BASE === 'v6' ? 'P13' : null); return v === 'curls' ? null : v; } catch (e) { return null; } })();
  const hairName = 'hair_hatless' + (hl ? '_' + hl : '');
  let hair = null; H.model.traverse((o) => { if (o.isMesh && String(o.name).startsWith('hair_hatless')) { o.visible = false; if (o.name === hairName) hair = o; } });
  const hk = hair ? (hair.userData.hide_body_verts || hair.parent?.userData?.hide_body_verts || []) : []; const hideKeys = new Set();
  for (let i = 0; i + 2 < hk.length; i += 3) hideKeys.add(hk[i] + ',' + hk[i + 1] + ',' + hk[i + 2]);
  H.model.traverse((m) => { if (!m.isSkinnedMesh || H.capSplit || String(m.name).startsWith('hair_hatless')) return; const ci = m.skeleton.bones.indexOf(cb); if (ci < 0) return;
    const g = m.geometry, SI = g.attributes.skinIndex, SW = g.attributes.skinWeight, n = g.attributes.position.count, cw = new Float32Array(n);
    for (let v = 0; v < n; v++) for (let k = 0; k < 4; k++) if (SI.getComponent(v, k) === ci) cw[v] += SW.getComponent(v, k);
    const I = g.index.array, keep = [], capi = []; const hid = new Uint8Array(n); if (hideKeys.size) { const PP = g.attributes.position; for (let v = 0; v < n; v++) hid[v] = hideKeys.has(Math.round(PP.getX(v) * 5000) + ',' + Math.round(PP.getY(v) * 5000) + ',' + Math.round(PP.getZ(v) * 5000)) ? 1 : 0; }
    const ring = []; for (let f = 0; f < I.length; f += 3) (cw[I[f]] >= 0.5 && cw[I[f + 1]] >= 0.5 && cw[I[f + 2]] >= 0.5 ? capi : hair && (cw[I[f]] >= 0.5 || cw[I[f + 1]] >= 0.5 || cw[I[f + 2]] >= 0.5 || hid[I[f]] + hid[I[f + 1]] + hid[I[f + 2]] > 0) ? ring : keep).push(I[f], I[f + 1], I[f + 2]);
    if (!capi.length) return;
    const nocap = g.clone(); nocap.setIndex(keep);
    const bind = m.skeleton.boneInverses[ci].clone().multiply(m.bindMatrix);   // mesh bind space -> cap bone rest-local
    const P = g.attributes.position, N = g.attributes.normal, pos = new Float32Array(n * 3), nrm = new Float32Array(n * 3); const lo = V3(1e9, 1e9, 1e9), hi = V3(-1e9, -1e9, -1e9); const nb = new THREE.Matrix3().getNormalMatrix(bind);
    for (let v = 0; v < n; v++) { const q = V3().fromBufferAttribute(P, v).applyMatrix4(bind); q.toArray(pos, v * 3); if (N) V3().fromBufferAttribute(N, v).applyMatrix3(nb).normalize().toArray(nrm, v * 3); if (cw[v] >= 0.5) { lo.min(q); hi.max(q); } }
    const cg = new THREE.BufferGeometry(); cg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); cg.setAttribute('normal', new THREE.BufferAttribute(nrm, 3)); if (g.attributes.uv) cg.setAttribute('uv', g.attributes.uv); cg.setIndex(capi);
    const cap = new THREE.Mesh(cg, m.material); cap.name = 'gltf_cap_flying'; cap.visible = false; cap.castShadow = cap.receiveShadow = true; cap.frustumCulled = false; H.node.add(cap);
    const dome = new THREE.Mesh(new THREE.SphereGeometry(0.5, 24, 16), H.mkMat({ color: new THREE.Color(0x1d1713), map: null }, { roughness: 0.9 })); dome.name = 'gltf_hair_dome'; dome.visible = false; dome.castShadow = true; H.node.add(dome);
    const ext = hi.clone().sub(lo), cen = lo.clone().add(hi).multiplyScalar(0.5);
    const domeCap = new THREE.Matrix4().makeScale(ext.x * 0.80, ext.y * 1.3, ext.z * 0.62).setPosition(cen.x, lo.y + ext.y * 0.15, cen.z - ext.z * 0.12);
    const domeXf = restGlobal(H, 'Head').invert().multiply(restGlobal(H, 'Spring_Cap1')).multiply(domeCap);
    H.capSplit = { m, orig: g, nocap, cap, dome, domeXf, hair };
    console.log(`[engine] [gltf cast] charlie cap split: ${capi.length / 3} cap faces, extent ${ext.toArray().map((v) => v.toFixed(3))}, hatless hair ${!!hair} (hide list ${hideKeys.size}, hidden faces ${ring.length / 3})`); });
}

// ---------------------------------------------------------------- arm / hand helpers (metre frame)
function armIK(H, s, W, pole) {
  const A = H.B[s + 'Arm'], FA = H.B[s + 'ForeArm'], HD = H.B[s + 'Hand'];
  const S = wpos(A), E0 = wpos(FA), W0 = wpos(HD); const [l1, l2] = H.armLen[s];
  const dv = W.clone().sub(S), dl = dv.length(); const dlc = Math.min(Math.max(dl, Math.abs(l1 - l2) + 0.01), (l1 + l2) * 0.995);
  const u = dv.divideScalar(Math.max(dl, 1e-6)); W = S.clone().add(u.clone().multiplyScalar(dlc));
  const ca = (l1 * l1 + dlc * dlc - l2 * l2) / (2 * l1 * dlc);
  let pv = pole.clone().sub(S); pv.sub(u.clone().multiplyScalar(pv.dot(u)));
  if (pv.length() < 1e-4) { pv = V3(0, -1, 0); pv.sub(u.clone().multiplyScalar(pv.dot(u))); } pv.normalize();
  const E = S.clone().add(u.clone().multiplyScalar(ca * l1)).add(pv.multiplyScalar(Math.sqrt(Math.max(l1 * l1 - (ca * l1) ** 2, 0))));
  const du = E0.clone().sub(S).normalize(), dn = E.clone().sub(S).normalize();
  const R1 = new THREE.Quaternion().setFromUnitVectors(du, dn); let Bu = R1.clone().multiply(wq(A));
  const bn0 = E0.clone().sub(S).cross(W0.clone().sub(E0)), bn = E.clone().sub(S).cross(W.clone().sub(E));
  if (bn0.length() > 1e-5 && bn.length() > 1e-5) { const b0 = bn0.applyQuaternion(R1); b0.sub(dn.clone().multiplyScalar(b0.dot(dn))).normalize(); const b1 = bn.clone().sub(dn.clone().multiplyScalar(bn.dot(dn))).normalize();
    Bu = new THREE.Quaternion().setFromAxisAngle(dn, Math.atan2(b0.clone().cross(b1).dot(dn), b0.dot(b1))).multiply(Bu); }
  setWorldQuat(A, Bu);
  const fdir = HD.position.clone().applyQuaternion(wq(FA)).normalize();
  setWorldQuat(FA, new THREE.Quaternion().setFromUnitVectors(fdir, W.clone().sub(E).normalize()).multiply(wq(FA)));
  return E;
}
function setHand(H, s, Hb, share) {
  const FA = H.B[s + 'ForeArm'], HD = H.B[s + 'Hand']; const Fq = wq(FA); const fd = HD.position.clone().applyQuaternion(Fq).normalize();
  const Hc = Fq.clone().multiply(HD.quaternion); const q = Hb.clone().multiply(Hc.invert());
  let tw = 2 * Math.atan2(V3(q.x, q.y, q.z).dot(fd), q.w); tw = ((tw + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
  setWorldQuat(FA, new THREE.Quaternion().setFromAxisAngle(fd, tw * share).multiply(Fq)); setWorldQuat(HD, Hb);
}
function palmFrame(s, d, n) { d = d.clone().normalize(); n = n.clone().sub(d.clone().multiplyScalar(n.dot(d))).normalize(); const a = s === 'Left' ? n.clone().cross(d) : d.clone().cross(n); return [d, n, a]; }
function palmBasis(H, s, d, n) { const [D, N, A] = palmFrame(s, d, n); return qOfM(basisM(D, N, A).multiply(H.handRest[s].Fl.clone().invert())); }
function wristFor(H, s, pc, d, n) { const [D, N, A] = palmFrame(s, d, n); const c = H.handRest[s].cF; return pc.clone().sub(D.multiplyScalar(c.x)).sub(N.multiplyScalar(c.y)).sub(A.multiplyScalar(c.z)); }
function poseFingers(H, s, curl, thumb) {
  const Fd = H.handRest[s].fingers;
  ['Index', 'Middle', 'Ring', 'Pinky'].forEach((f, fi) => Fd[f].forEach((e, j) => { e.b.quaternion.copy(new THREE.Quaternion().setFromAxisAngle(e.k, curl[fi][j] * DEG).multiply(e.rq)); }));
  Fd.Thumb.forEach((e, j) => { let q = new THREE.Quaternion().setFromAxisAngle(e.k, thumb[0] * (j > 0 ? 1 : 0.5) * DEG);
    if (j === 0) q = new THREE.Quaternion().setFromAxisAngle(e.dl, thumb[1] * (s === 'Right' ? 1 : -1) * DEG).multiply(q); e.b.quaternion.copy(q.multiply(e.rq)); });
  H.B[s + 'Hand'].updateMatrixWorld(true);
}
function forearmDepth(H, E, W, G, r) {
  const Gi = G.clone().invert(), B = H.GS.body, N = H.GS.neck; let worst = -1;
  for (let k = 0; k <= 10; k++) { const l = E.clone().lerp(W, k / 10).applyMatrix4(Gi);
    const ex = (l.x - B.cx) / B.a, ey = l.y / B.b, e = Math.sqrt(ex * ex + ey * ey); const rim = Math.max(e - 1, 0) * Math.min(B.a, B.b);
    const zc = 0.5 * (B.z0 + B.z1), hz = 0.5 * (B.z1 - B.z0), dz = Math.abs(l.z - zc) - hz;
    const dep = rim <= 0 && dz <= 0 ? r - dz : r - Math.sqrt(rim * rim + Math.max(dz, 0) ** 2);
    const xn = Math.min(Math.max(l.x, N.x0), N.x1); const dn = r + N.r - l.distanceTo(V3(xn, 0, N.zc)); worst = Math.max(worst, dep, dn); }
  return worst;
}
function reach(H, s, pc, d, n, pole, G, push, maxWrist) {
  d = d.clone(); n = n.clone(); pole = pole.clone();
  for (let it = 0; it < 4; it++) { const W = wristFor(H, s, pc, d, n); let E = null;
    for (let k = 0; k < 6; k++) { E = armIK(H, s, W, pole); if (!push || globalThis.__GD_NOPUSH || forearmDepth(H, E, W, G, 0.035) <= 0) break; pole.add(push); }   // hero.gd: whole push steps
    const fa = W.clone().sub(E).normalize(); const ang = fa.angleTo(d.clone().normalize()) / DEG; if (ang <= maxWrist || globalThis.__GD_NOWRIST) break;
    const ax = d.clone().cross(fa).normalize(); const rot = (ang - maxWrist + 2) * DEG; d = rotAx(d, ax, rot); n = rotAx(n, ax, rot); }
  return palmBasis(H, s, d, n);
}

// ---------------------------------------------------------------- timing
function chordAt(H, t) {
  const bs = (H.tm.beats_used || []).map((e) => +e.song); let idx = 0, k = 1;
  for (let i = 0; i < bs.length; i += 2) if (t >= bs[i] - 0.1) { idx = (i / 2 + 1) % CHORDS.length; k = smooth01((t - (bs[i] - 0.1)) / 0.1); }
  const c1 = CHORDS[idx]; let c0 = CHORDS[(idx + CHORDS.length - 1) % CHORDS.length]; if (idx === 0 && k >= 1) c0 = c1;
  return { dx: c0.dx + (c1.dx - c0.dx) * k, curl: c0.curl.map((r, f) => r.map((v, j) => v + (c1.curl[f][j] - v) * k)), thumb: [0, 1].map((j) => c0.thumb[j] + (c1.thumb[j] - c0.thumb[j]) * k) };
}
const strumVel = (H, t) => (H.strumAt(t + 0.01) - H.strumAt(t - 0.01)) / 0.02;
function hatWeight(H, t) { const hm = H.tm.marks?.hat_main; if (H.id !== 'charlie' || !hm) return 0; const [w0, w1] = hm.window; return smooth01((t - w0) / 0.1) * (1 - smooth01((t - (w1 - 0.12)) / 0.12)); }
function hatTarget(H, t, T) {
  const up = col(T, 1), fwd = col(T, 2), right = col(T, 0).negate(); const S = wpos(H.B.RightArm), head = wpos(H.B.Head);
  const a = (...v) => v.reduce((s, x) => s.add(x), V3());
  const keys = [[84.68, a(S, fwd.clone().multiplyScalar(0.30), up.clone().multiplyScalar(-0.30))], [84.82, a(head, up.clone().multiplyScalar(0.10), fwd.clone().multiplyScalar(0.05), right.clone().multiplyScalar(0.06))],
    [84.90, a(S, up.clone().multiplyScalar(0.24), right.clone().multiplyScalar(0.12), fwd.clone().multiplyScalar(-0.06))], [84.98, a(S, up.clone().multiplyScalar(0.12), fwd.clone().multiplyScalar(0.42), right.clone().multiplyScalar(0.10))],
    [85.08, a(S, up.clone().multiplyScalar(-0.02), fwd.clone().multiplyScalar(0.38), right.clone().multiplyScalar(-0.02))], [85.32, a(S, fwd.clone().multiplyScalar(0.30), up.clone().multiplyScalar(-0.30))]];
  let W = keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) if (t >= keys[i][0] && t <= keys[i + 1][0]) W = keys[i][1].clone().lerp(keys[i + 1][1], smooth01((t - keys[i][0]) / (keys[i + 1][0] - keys[i][0])));
  if (t > keys[keys.length - 1][0]) W = keys[keys.length - 1][1];
  let d = fwd.clone().multiplyScalar(0.7).add(up.clone().multiplyScalar(0.7)), n = fwd.clone().negate();
  if (t < 84.86) { d = up.clone(); n = a(fwd.clone().multiplyScalar(0.3), up.clone().multiplyScalar(-0.2), right.clone().multiplyScalar(-0.9)); }
  else if (t > 84.95) { d = fwd.clone().add(up.clone().multiplyScalar(0.2)); n = up.clone().negate(); }
  const pole = a(S, right.clone().multiplyScalar(0.35), up.clone().multiplyScalar(-0.25), fwd.clone().multiplyScalar(-0.05));
  d.normalize(); n.sub(d.clone().multiplyScalar(n.dot(d))).normalize();
  return { palm: W, pole, d, n, curl: t < 84.98 ? 35 : 12 };
}

// ---------------------------------------------------------------- per pose (after legs; lag = precomputed sway offset, metre frame)
export function guitarAndHands2(H, t, lag, hatless) {
  const T = torsoFrame(H); const want = T.clone().multiply(H.gRot.clone().setPosition(H.gPos));
  const wz = col(want, 2).normalize(); const lc = lag.clone(); if (lc.length() > 0.02) lc.setLength(0.02); lc.sub(wz.clone().multiplyScalar(Math.min(lc.dot(wz), 0)));   // never into the belly
  want.elements[12] += lc.x; want.elements[13] += lc.y; want.elements[14] += lc.z;
  new THREE.Matrix4().copy(H.node.matrixWorld).invert().multiply(want).decompose(H.guitar.position, H.guitar.quaternion, H.guitar.scale); H.guitar.updateMatrixWorld(true);
  const G = H.guitar.matrixWorld.clone(); const Xg = col(G, 0).normalize(), Yg = col(G, 1).normalize(), Zg = col(G, 2).normalize();
  const up = col(T, 1), fwd = col(T, 2), left = col(T, 0); const N = H.GS.neck, B = H.GS.body;
  // fretting hand (left): palm under the neck, thumb behind, fingers round onto the board
  const ch = chordAt(H, t); const gnx = H.gpts.grip_neck ? H.gpts.grip_neck.position.x : 0.4;
  const nk = V3(gnx + ch.dx, 0, N.zc).applyMatrix4(G);
  const dL = Yg.clone().multiplyScalar(0.55).add(Zg.clone().multiplyScalar(0.80)).sub(Xg.clone().multiplyScalar(0.10)).normalize();
  const nL = Yg.clone().multiplyScalar(0.80).sub(Zg.clone().multiplyScalar(0.60));
  const palmL = nk.clone().sub(nL.clone().sub(dL.clone().multiplyScalar(nL.dot(dL))).normalize().multiplyScalar(N.r + 0.018)).sub(dL.clone().multiplyScalar(0.012));
  const SL = wpos(H.B.LeftArm); const poleL = SL.clone().sub(up.clone().multiplyScalar(0.45)).sub(fwd.clone().multiplyScalar(0.08)).add(left.clone().multiplyScalar(0.12));
  setHand(H, 'Left', reach(H, 'Left', palmL, dL, nL, poleL, G, Zg.clone().multiplyScalar(-0.06).sub(Yg.clone().multiplyScalar(0.04)), 55), 0.5);
  poseFingers(H, 'Left', ch.curl, ch.thumb);
  // strumming hand (right): forearm over the body's upper edge, hand over the strings, pick to the strings
  const sv = H.strumAt(t), vel = strumVel(H, t);
  const pick = V3(H.GP.strum_x, sv * 0.03, H.GS.strings_z + 0.006).applyMatrix4(G);
  const flick = Math.min(1, Math.max(-1, -vel * 0.05)) * 14 * DEG;
  let dR = Xg.clone().multiplyScalar(0.30).sub(Yg.clone().multiplyScalar(0.88)).sub(Zg.clone().multiplyScalar(0.30)).normalize(); let nR = Zg.clone().negate();
  const aR = dR.clone().cross(nR.clone().sub(dR.clone().multiplyScalar(nR.dot(dR))).normalize());
  dR = rotAx(dR, aR, flick); nR = rotAx(nR, aR, flick); const dev = sv * 8 * DEG; dR = rotAx(dR, Zg, dev); nR = rotAx(nR, Zg, dev);
  const nRo = nR.clone().sub(dR.clone().multiplyScalar(nR.dot(dR))).normalize();
  let palmR = pick.clone().sub(nRo.clone().multiplyScalar(0.045)).sub(dR.clone().multiplyScalar(0.035));
  let poleR = V3(-0.10, B.b + 0.06, B.z0 - 0.04).applyMatrix4(G);
  const curlR = [[52, 64, 36], [58, 70, 44], [62, 74, 46], [66, 76, 46]], thR = [26, 30]; const hw = hatWeight(H, t);
  if (hw > 0) { const th = hatTarget(H, t, T); palmR = palmR.lerp(th.palm, hw); poleR = poleR.lerp(th.pole, hw);
    const q0 = qOfM(basisM(dR, nRo, dR.clone().cross(nRo))), q1 = qOfM(basisM(th.d, th.n, th.d.clone().cross(th.n))); const qd = q0.slerp(q1, hw);
    dR = V3(1, 0, 0).applyQuaternion(qd); nR = V3(0, 1, 0).applyQuaternion(qd); for (const r of curlR) for (let j = 0; j < 3; j++) r[j] += (th.curl - r[j]) * hw; }
  setHand(H, 'Right', reach(H, 'Right', palmR, dR, nR, poleR, G, Yg.clone().multiplyScalar(0.03).add(Zg.clone().multiplyScalar(0.02)), 55), 0.5);
  poseFingers(H, 'Right', curlR, thR);
  cap(H, t, T, hatless); strap(H, T);
}
// cap: on the head / held in the right hand from the grab until the engine's boomerang hat takes over (hatless) / hidden while it flies
function cap(H, t, T, hatless) {
  const C = H.capSplit; if (!C) { if (H.B.Spring_Cap1) H.B.Spring_Cap1.scale.setScalar(hatless ? 1e-4 : 1); return; }
  // engine mode: the engine's boomerang hat flies from the release (hat_main) and for its other throws (hatless); hero.gd's own flight is not used
  const hm = H.tm.marks?.hat_main; const grab = 84.82; const held = !hatless && hm && t >= grab && t < hm.release; const gone = hatless || (hm && t >= hm.release && t < hm.catch);
  if (!gone && !held) { C.m.geometry = C.orig; C.cap.visible = C.dome.visible = false; if (C.hair) C.hair.visible = false; return; }
  C.m.geometry = C.nocap; if (C.hair) C.hair.visible = true; else C.dome.visible = true;
  const ni = new THREE.Matrix4().copy(H.node.matrixWorld).invert(); const headW = H.B.Head.matrixWorld.clone();
  ni.clone().multiply(headW).multiply(C.domeXf).decompose(C.dome.position, C.dome.quaternion, C.dome.scale);
  if (gone) { C.cap.visible = false; return; }
  const r = H.rest.Spring_Cap1; const restCap = headW.clone().multiply(new THREE.Matrix4().compose(r.p, r.q, V3(1, 1, 1)));
  const hand = H.B.RightHand.matrixWorld; const palm = wpos(H.B.RightHand); const hq = wq(H.B.RightHand);
  const heldP = palm.add(V3(0, 0.06, 0).applyQuaternion(hq)).add(col(T, 1).multiplyScalar(0.04)); const rc = V3().setFromMatrixPosition(restCap);
  const P = rc.lerp(heldP, smooth01((t - grab) / 0.06)); const M = new THREE.Matrix4().extractRotation(restCap).setPosition(P);
  C.cap.visible = true; ni.multiply(M).decompose(C.cap.position, C.cap.quaternion, C.cap.scale); void hand;
}
function strap(H, T) {
  if (STRAP_V === 'v2') { strap2(H, T); if (H.strapQAOn) strapQA(H); return; }   // (strap_fix)
  strap1(H, T); if (H.strapQAOn) strapQA(H);
}
function strap1(H, T) {
  if (!H.gpts.strap_top || !H.gpts.strap_bottom) return;
  const up = col(T, 1); const Ti = T.clone().invert(); const { front: fr, back: bk, halfw: hw } = H.torsoDims;
  const ls = wpos(H.B.LeftShoulder).lerp(wpos(H.B.LeftArm), 0.55), s1 = wpos(H.B.Spine1), sp = wpos(H.B.Spine); const lsT = ls.clone().applyMatrix4(Ti); const c = 0.02;
  const Tp = (x, y, z) => V3(x, y, z).applyMatrix4(T); const s1y = s1.clone().applyMatrix4(Ti).y, spy = sp.clone().applyMatrix4(Ti).y;
  const pts = [wpos(H.gpts.strap_top), Tp(lsT.x - 0.01, lsT.y - 0.10, fr + c), Tp(lsT.x, lsT.y + 0.02, fr * 0.6 + c), ls.clone().add(up.clone().multiplyScalar(0.07)),
    Tp(lsT.x - 0.01, lsT.y + 0.02, bk * 0.7 - c), Tp(0.02, s1y + 0.02, bk - c), Tp(-hw * 0.7, spy - 0.02, bk * 0.8 - c), Tp(-hw - c, spy - 0.08, 0), wpos(H.gpts.strap_bottom)];
  const P = [];
  for (let i = 0; i < pts.length - 1; i++) { const p0 = pts[Math.max(i - 1, 0)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(i + 2, pts.length - 1)];
    for (let k = 0; k < 6; k++) { const u = k / 6; const v = V3();
      for (const [p, w] of [[p0, -u + 2 * u * u - u * u * u], [p1, 2 - 5 * u * u + 3 * u * u * u], [p2, u + 4 * u * u - 3 * u * u * u], [p3, -u * u + u * u * u]]) v.add(p.clone().multiplyScalar(0.5 * w));
      P.push(v); } }
  P.push(pts[pts.length - 1]);
  const ni = new THREE.Matrix4().copy(H.node.matrixWorld).invert(); const nn = new THREE.Matrix3().getNormalMatrix(ni);
  const pos = H.strap.geometry.attributes.position, nrm = H.strap.geometry.attributes.normal; const ax0 = V3().setFromMatrixPosition(T);
  for (let i = 0; i < P.length; i++) { const p = P[i]; const tg = P[Math.min(i + 1, P.length - 1)].clone().sub(P[Math.max(i - 1, 0)]).normalize();
    const ax = ax0.clone().add(up.clone().multiplyScalar(up.dot(p.clone().sub(ax0)))); const outv = p.clone().sub(ax); outv.sub(tg.clone().multiplyScalar(outv.dot(tg))).normalize();
    const side = tg.clone().cross(outv).normalize().multiplyScalar(0.025); const on = outv.clone().applyMatrix3(nn).normalize();
    p.clone().sub(side).applyMatrix4(ni).toArray(pos.array, i * 6); p.clone().add(side).applyMatrix4(ni).toArray(pos.array, i * 6 + 3); on.toArray(nrm.array, i * 6); on.toArray(nrm.array, i * 6 + 3); }
  pos.needsUpdate = nrm.needsUpdate = true; H.strap.geometry.computeBoundingSphere();
}

// (guitar_natural) shared with ?gltf=v3 (cast_gltf_guitar3.js)
export const V2 = { armIK, setHand, palmBasis, wristFor, poseFingers, forearmDepth, hatWeight, hatTarget, cap, strap, solveGuitarPlace, guitarBasis, CHORDS };
