// Strap drape + guitar support check with Rapier (rigid bodies + spherical joints). Guitar hangs on the strap only (hands off = worst case),
// clothed torso is a fixed trimesh. usage: node xmg_phys.mjs IN.json OUT.json
import RAPIER from '@dimforge/rapier3d-compat';
import fs from 'fs';
const [,, IN, OUT, SHRINK = '1.0', FRIC = '0.6', HANDS = '0'] = process.argv; const K = parseFloat(SHRINK); const S = JSON.parse(fs.readFileSync(IN));
await RAPIER.init();
const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 }); const DT = parseFloat(process.env.XMG_DT || '240'), SEGM = parseFloat(process.env.XMG_SEGM || '0.004'); world.timestep = 1 / DT;
const G_TORSO = 0x0001, G_GUIT = 0x0002, G_STRAP = 0x0004;
const grp = (m, f) => (m << 16) | f;
const torso = world.createRigidBody(RAPIER.RigidBodyDesc.fixed());
const CR = parseFloat(process.env.XMG_CELL_ROUND || '0');   // round 3: rounded torso cells = clearance margin so the settled strap stays outside the cloth
for (const c of S.cells) { const d = CR > 0 ? RAPIER.ColliderDesc.roundConvexHull(new Float32Array(c.flat()), CR) : RAPIER.ColliderDesc.convexHull(new Float32Array(c.flat())); if (d) world.createCollider(d.setCollisionGroups(grp(G_TORSO, G_GUIT | G_STRAP)).setFriction(0.6), torso); }
world.integrationParameters.numSolverIterations = parseInt(process.env.XMG_IT || '16');
const G_HAND = 0x0008;
if (HANDS === '1') for (const c of S.hands) { const d = RAPIER.ColliderDesc.convexHull(new Float32Array(c.flat())); if (d) world.createCollider(d.setCollisionGroups(grp(G_HAND, G_GUIT)).setFriction(0.8), torso); }
const gb = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setAngularDamping(0.8).setLinearDamping(0.3).setCcdEnabled(true));
let vol = 0; const hulls = [];
for (const p of S.pieces) { const d = RAPIER.ColliderDesc.convexHull(new Float32Array(p.flat())); hulls.push(d); }
for (const d of hulls) { d.setDensity(1.0); const c = world.createCollider(d, gb); vol += c.mass(); world.removeCollider(c, false); }
for (const d of hulls) { d.setDensity(S.mass / vol).setCollisionGroups(grp(G_GUIT, G_TORSO | G_HAND)).setFriction(0.5); world.createCollider(d, gb); }
const C = S.chain, n = C.length - 1, R = parseFloat(process.env.XMG_R || '0.0035'), segs = [];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], len = a => Math.hypot(...a);
function quatFromY(d) { const l = len(d), v = d.map(x => x / l), dot = v[1]; if (dot < -0.9999) return { x: 1, y: 0, z: 0, w: 0 };
  const ax = [v[2], 0, -v[0]]; const w = 1 + dot; const q = [ax[0], ax[1], ax[2], w]; const ql = Math.hypot(...q); return { x: q[0] / ql, y: q[1] / ql, z: q[2] / ql, w: q[3] / ql }; }
let L0 = 0;
for (let i = 0; i < n; i++) {
  const a = C[i], b = C[i + 1], d = sub(b, a), l = len(d); L0 += l; const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
  const body = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(...m).setRotation(quatFromY(d)).setLinearDamping(1.0).setAngularDamping(1.0));
  world.createCollider(RAPIER.ColliderDesc.capsule(Math.max(l / 2 - R, 0.001), R).setMass(SEGM).setCollisionGroups(grp(G_STRAP, G_TORSO)).setFriction(parseFloat(FRIC)), body);
  segs.push({ body, h: K * l / 2 });
}
const MB = process.env.XMG_MB === '1';     // reduced-coordinate (multibody) chain: guitar -> horn -> ... ; loop closed at the tail by an impulse joint
const J = (a, b, pa, pb) => MB ? world.createMultibodyJoint(RAPIER.JointData.spherical(pa, pb), a, b, true) : world.createImpulseJoint(RAPIER.JointData.spherical(pa, pb), a, b, true);
const O = S.origin;
J(gb, segs[0].body, { x: S.horn[0], y: S.horn[1], z: S.horn[2] }, { x: 0, y: -segs[0].h, z: 0 });
for (let i = 0; i < n - 1; i++) J(segs[i].body, segs[i + 1].body, { x: 0, y: segs[i].h, z: 0 }, { x: 0, y: -segs[i + 1].h, z: 0 });
world.createImpulseJoint(RAPIER.JointData.spherical({ x: S.tail[0], y: S.tail[1], z: S.tail[2] }, { x: 0, y: segs[n - 1].h, z: 0 }), gb, segs[n - 1].body, true);
const wpt = (b, p) => { const t = b.translation(), q = b.rotation();  // rotate p by q then translate
  const [x, y, z] = p, { x: qx, y: qy, z: qz, w: qw } = q; const ix = qw * x + qy * z - qz * y, iy = qw * y + qz * x - qx * z, iz = qw * z + qx * y - qy * x, iw = -qx * x - qy * y - qz * z;
  return [ix * qw + iw * -qx + iy * -qz - iz * -qy + t.x, iy * qw + iw * -qy + iz * -qx - ix * -qz + t.y, iz * qw + iw * -qz + ix * -qy - iy * -qx + t.z]; };
const GRIPK = parseFloat(process.env.XMG_GRIP || '0'); const GP = S.origin.map((o, i) => o + 0.64 * (S.head[i] - o)); let gripF = [0, 0, 0];
if (process.env.XMG_PIN === '1') {   // fretting hand as a ball-joint pin at the grip point (the hand holds the neck; the guitar can still rotate about it)
  const hb = world.createRigidBody(RAPIER.RigidBodyDesc.fixed().setTranslation(GP[0], GP[1], GP[2]));
  world.createImpulseJoint(RAPIER.JointData.spherical({ x: 0, y: 0, z: 0 }, { x: GP[0], y: GP[1], z: GP[2] }), hb, gb, true);
}
const track = []; const T = 6.0, steps = Math.round(T / world.timestep);
for (let k = 0; k <= steps; k++) {
  if (k % Math.round(DT / 10) === 0) { const v = gb.linvel(), w = gb.angvel(); track.push({ t: +(k * world.timestep).toFixed(3), o: wpt(gb, O), h: wpt(gb, S.head), v: len([v.x, v.y, v.z]), w: len([w.x, w.y, w.z]) }); }
  if (GRIPK > 0) {         // fretting hand as a stiff spring-damper at the grip point (neck at u=0.48, under the left hand); gb local == initial world
    const g = wpt(gb, GP), v = gb.linvel(), w = gb.angvel(), t = gb.worldCom(), r = sub(g, [t.x, t.y, t.z]);   // linvel is the COM velocity
    const vg = [v.x + w.y * r[2] - w.z * r[1], v.y + w.z * r[0] - w.x * r[2], v.z + w.x * r[1] - w.y * r[0]];
    gripF = sub(GP, g).map((d, i) => GRIPK * d - 60 * vg[i]); gb.resetForces(true); gb.addForceAtPoint({ x: gripF[0], y: gripF[1], z: gripF[2] }, { x: g[0], y: g[1], z: g[2] }, true);
  }
  if (k < steps) world.step();
}
const q = gb.rotation(); const ang = 2 * Math.acos(Math.min(1, Math.abs(q.w))) * 180 / Math.PI;
let maxDepth = 0, maxDepthG = 0;
world.contactPairsWith ? 0 : 0;
for (const s of segs) world.contactPairsWith(s.body.collider(0), (c2) => { world.contactPair(s.body.collider(0), c2, (man) => { for (let i = 0; i < man.numContacts(); i++) maxDepth = Math.max(maxDepth, -man.contactDist(i)); }); });
for (let i = 0; i < gb.numColliders(); i++) { const c = gb.collider(i); world.contactPairsWith(c, (c2) => { world.contactPair(c, c2, (man) => { for (let j = 0; j < man.numContacts(); j++) maxDepthG = Math.max(maxDepthG, -man.contactDist(j)); }); }); }
const chainEnd = [wpt(segs[0].body, [0, -segs[0].h, 0])]; for (const s of segs) chainEnd.push(wpt(s.body, [0, s.h, 0]));
let gapH = len(sub(wpt(gb, S.horn), chainEnd[0])), gapT = len(sub(wpt(gb, S.tail), chainEnd[n]));
const last = track[track.length - 1];
const res = { strap_rest_length_m: L0 * K, design_path_length_m: L0, sim_s: T, guitar_mass_kg: gb.mass(), guitar_origin_disp_mm: len(sub(last.o, O)) * 1000, headstock_disp_mm: len(sub(last.h, S.head)) * 1000,
  guitar_rot_deg: ang, final_linvel_mm_s: last.v * 1000, final_angvel_deg_s: last.w * 180 / Math.PI, strap_max_contact_depth_mm: maxDepth * 1000,
  guitar_max_contact_depth_mm: maxDepthG * 1000, joint_gap_mm: [gapH * 1000, gapT * 1000], grip_k_N_per_m: GRIPK, grip_force_N: gripF.map(x => +x.toFixed(2)), grip_force_mag_N: len(gripF), track, chain: chainEnd };
fs.writeFileSync(OUT, JSON.stringify(res));
const { track: _t, chain: _c, ...brief } = res; console.log('RAPIER', JSON.stringify(brief));
