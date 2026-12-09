// Rapier collision check of the two pencils (convex hulls of the real library pencil meshes) against the fixed head (trimesh),
// the fixed updo hair (trimesh) and each other, at their placed pose (glTF frame, y up). Reports contact pairs and the deepest
// contact distance per pair (negative = penetration), and hull-to-hull distances. Hair grip (friction holding the pencil) is NOT simulated.
// usage: node pencil_check.mjs IN.json OUT.json
import RAPIER from '@dimforge/rapier3d-compat';
import fs from 'fs';
const [,, IN, OUT] = process.argv; const S = JSON.parse(fs.readFileSync(IN));
await RAPIER.init();
const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
const fixed = world.createRigidBody(RAPIER.RigidBodyDesc.fixed());
const head = world.createCollider(RAPIER.ColliderDesc.trimesh(new Float32Array(S.head.V.flat()), new Uint32Array(S.head.F.flat())), fixed);
const hair = world.createCollider(RAPIER.ColliderDesc.trimesh(new Float32Array(S.hair.V.flat()), new Uint32Array(S.hair.F.flat())), fixed);
const P = {}, B = {};
for (const k of Object.keys(S.pencils)) {
  const b = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic()); B[k] = b;
  P[k] = world.createCollider(RAPIER.ColliderDesc.convexHull(new Float32Array(S.pencils[k].flat())).setDensity(600), b);   // wood + graphite ~600 kg/m3
}
const name = c => c.handle === head.handle ? 'head' : c.handle === hair.handle ? 'hair' : Object.keys(P).find(k => P[k].handle === c.handle);
const shapeDist = (a, b) => { const r = a.contactCollider ? a.contactCollider(b, 0.2) : null; return r ? +(r.distance * 1000).toFixed(2) : null; };
const distances = () => ( { 'pink-head': shapeDist(P.pink, head), 'blue-head': shapeDist(P.blue, head), 'pink-blue': shapeDist(P.pink, P.blue), 'pink-hair': shapeDist(P.pink, hair), 'blue-hair': shapeDist(P.blue, hair) });
const placed = distances();
world.step();   // build the broad/narrow phase at the placed pose (one tiny step; the pencils have not moved yet)
const res = { placed_mm: placed, contacts: {} };
for (const k of Object.keys(P)) {
  world.contactPairsWith(P[k], o => {
    let deep = 1e9, n = 0;
    world.contactPair(P[k], o, (m, flipped) => { for (let i = 0; i < m.numContacts(); i++) { deep = Math.min(deep, m.contactDist(i)); n++; } });
    res.contacts[`${k}-${name(o)}`] = { points: n, deepest_mm: +(deep * 1000).toFixed(2) };
  });
  world.intersectionPairsWith && 0;
}
// distance queries (no contact manifold = clear): closest distance pencil -> head, pencil -> pencil
res.dist_mm = distances();
fs.writeFileSync(OUT, JSON.stringify(res, null, 1)); console.log('PENCIL_CHECK', JSON.stringify(res));
