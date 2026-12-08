// Rapier check: rigid headphones (convex hulls of their parts) dropped from the placed pose onto the fixed clothed neck/shoulders
// (trimesh of body + neck top + top + jacket near the collar), Blender frame, gravity -z. usage: node hp_phys.mjs IN.json OUT.json
import RAPIER from '@dimforge/rapier3d-compat';
import fs from 'fs';
const [,, IN, OUT] = process.argv; const S = JSON.parse(fs.readFileSync(IN));
await RAPIER.init();
const world = new RAPIER.World({ x: 0, y: 0, z: -9.81 }); world.timestep = 1 / 480; world.integrationParameters.numSolverIterations = 16;
const fixed = world.createRigidBody(RAPIER.RigidBodyDesc.fixed());
world.createCollider(RAPIER.ColliderDesc.trimesh(new Float32Array(S.sV.flat()), new Uint32Array(S.sF.flat())).setFriction(S.fric ?? 0.6), fixed);
const hb = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setLinearDamping(0.5).setAngularDamping(1.0).setCcdEnabled(true));
for (const p of S.pieces) { const d = RAPIER.ColliderDesc.convexHull(new Float32Array(p.flat())); if (d) world.createCollider(d.setDensity(S.density).setFriction(S.fric ?? 0.6), hb); }
const track = []; const T = S.T ?? 4.0, steps = Math.round(T / world.timestep);
for (let k = 0; k <= steps; k++) {
  if (k % 48 === 0) { const t = hb.translation(), q = hb.rotation(), v = hb.linvel(); track.push({ t: +(k * world.timestep).toFixed(3), p: [t.x, t.y, t.z], q: [q.x, q.y, q.z, q.w], v: Math.hypot(v.x, v.y, v.z) }); }
  world.step();
}
const t = hb.translation(), q = hb.rotation(), v = hb.linvel(), com = hb.localCom();
fs.writeFileSync(OUT, JSON.stringify({ p: [t.x, t.y, t.z], q: [q.x, q.y, q.z, q.w], v: Math.hypot(v.x, v.y, v.z), mass: hb.mass(), com: [com.x, com.y, com.z], track }, null, 1));
console.log('HP_PHYS', JSON.stringify({ p: [t.x, t.y, t.z].map(x => +x.toFixed(5)), q: [q.x, q.y, q.z, q.w].map(x => +x.toFixed(5)), v: +Math.hypot(v.x, v.y, v.z).toFixed(5), mass: +hb.mass().toFixed(4) }));
