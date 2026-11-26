// r10 CAST (cast_r10_engine, 2026-11-25): the r10 voxel statues (out/review/chars3d_r7/r10) segmented offline into rig parts
// (out/dev/cast_r10/work/seg.py + export.py -> assets/cast_r10/<hero>.json + .bin) and rigged on the r6 split-rig joint tree
// (body/pelvis, chest, head, shoulder/elbow/wrist/hand, legs/hip/knee/ankle/toe) so voxfig pose() and core/motion MotionFigure
// drive them unchanged. OPT-IN: ?cast=r10 (render.js / tools/models_shots.js --cast r10) or globalThis.CAST = 'r10', with
// --fig native --figres 2.5. Default: nothing here runs, every other path is untouched.
//
// Each limb part is meshed in its STATUE pose (the statues hold guitars / bent arms) and carries a fixed bind rotation that
// takes it to the rig's rest pose (limbs hanging straight down, elbow hinge on +z), so the mocap quaternions apply as on the
// r6 heroes. Joint plugs: each child part also holds the parent's voxels inside a ball at its pivot (hides the crease when a
// joint bends). Faces stay as baked (no face rig: no blinks / look / visemes in r10). Items: Max's Strat and Charlie's
// acoustic are separate meshes (guitar-local canonical frame + per-guitar g47 play table, voxfig playGuitar47); Charlie's cap
// is baked on the head (hatless variant = charlie_nohat asset when present). Jade keeps the baked bun pencils: no in-hand pencils.
import * as THREE from 'three';
import { meshVoxelGrid } from '../../voxel.js';

export const CAST = (() => { try { const q = new URLSearchParams(globalThis.location?.search || '').get('cast'); if (q) return q; } catch (e) { /* no location */ } return globalThis.CAST || null; })();
const HERO_OF = { jade_up: 'jade', jade_down: 'jade', charlie: 'charlie', charlie_nohat: 'charlie_nohat', max: 'max' };
const DATA = {};
// (walk_r11) OPT-IN ?skin=jade (render.js --skin jade): that hero is drawn as ONE smooth-skinned voxel mesh (weights from the Hyper3D
// auto-rig of her source mesh, out/dev/walk_r11/work/skin_r11.py -> assets/cast_r10/<hero>_skin.*) on the same joints; the rigid parts stay
// in the tree, hidden. Without the param nothing below runs.
export const SKIN = (() => { try { return new URLSearchParams(globalThis.location?.search || '').get('skin'); } catch (e) { return null; } })();
// (pants_r12) OPT-IN ?pants=v1 (render.js --pants v1): Jade's wide pants (pelvis + thigh + shin voxels) become one smooth-skinned cloth mesh
// (out/dev/pants_r12/work/pants.py -> assets/cast_r10/jade_pants1.*): waist on the pelvis, thighs on the hips, and below the knee the fabric
// hands over from the shin to a HEM bone that rides the ankle but hangs toward upright (it does not tip with the shin), so a bent knee no
// longer swings the whole flared leg like a rigid block. Knees aim over the toes (F.kneePole, core/motion/figure.js). Off: nothing runs.
export const PANTS = (() => { try { return new URLSearchParams(globalThis.location?.search || '').get('pants'); } catch (e) { return null; } })();
const PANTS_HANG = 0.75, PANTS_FOOT = 0.8;   // hem: 0 = rigid with the shin, 1 = fully upright (in the pelvis frame)
// (motion_r15) OPT-IN ?phys=r15 (render.js --phys r15): the loose parts baked into each head part's voxels (Jade's bun + pencils, Charlie's
// cap + back hair, Max's / hatless Charlie's hair top) are split off at model build into their own meshes on new identity-rest joints
// (F.J.bun / cap / hairBack / hairTop, pivot at the attachment) so core/motion/springs.js gives them follow-through; the pants hem bones
// take a spring offset (HemBone.sq). Plugs: the head keeps the piece's INTERIOR voxels within R15_BAND voxels of the cut (recessed below
// the surface, so nothing coincides at rest) and every newly exposed voxel takes the colour of the nearest original surface voxel.
// Without the param nothing below runs. Regions are in head-grid voxel indices (x forward, y up; out/dev/motion_r15/springs/*.py views).
export const PHYS = (() => { try { return new URLSearchParams(globalThis.location?.search || '').get('phys'); } catch (e) { return null; } })();
const R15 = PHYS === 'r15', R15_BAND = 3;
const capsule = (a, b, r, ext = 0) => { const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], L2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2], L = Math.sqrt(L2);
  return (x, y, z) => { let t = ((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / L2; if (t < -ext / L || t > 1) return false; t = Math.max(0, t);
    const ex = a[0] + d[0] * t - x, ey = a[1] + d[1] * t - y, ez = a[2] + d[2] * t - z; return ex * ex + ey * ey + ez * ez <= r * r; }; };
const _pencilA = capsule([18.5, 90.7, 0.5], [24.7, 69.8, 25.3], 3.9, 2), _pencilB = capsule([20.9, 90.4, 69.4], [26.6, 65.3, 38.1], 4.0, 2);
const _capCut = (x) => 54 + 3 * Math.min(1, Math.max(0, (x - 30) / 30));
export const R15_SPLIT = {
  // bun: back-top of the dome, behind the plane through its two notches (27,82)-(10,50) (z-independent), inside a ball; + both pencils
  jade: [{ name: 'bun', pivot: [19, 66, 35], sel: (x, y, z) => (y > 44 && -32 * (x - 27) + 17 * (y - 82) > 0 && (x - 12) ** 2 + (y - 68) ** 2 + (z - 35) ** 2 < 26 * 26) || (y > 62 && (_pencilA(x, y, z) || _pencilB(x, y, z))) }],
  // cap: everything above its lower edge (back y 53 -> front y 61) + the brim; hairBack: the curls below it at the back of the skull
  charlie: [{ name: 'cap', pivot: [35, 58, 35], sel: (x, y) => y > _capCut(x) },
    { name: 'hairBack', pivot: [15, 54, 35], sel: (x, y) => x < 28 && y >= 33 }],
  charlie_nohat: [{ name: 'hairTop', pivot: [35, 62, 35], sel: (x, y) => y > 62 }],
  max: [{ name: 'hairTop', pivot: [32, 64, 31], sel: (x, y) => y > 64 }],
};
/** label per head voxel: 0 head, k = R15_SPLIT[hero][k - 1] (first match wins); exported for the dev views */
export function r15SplitLabels(hero, nx, ny, nz, occ) {
  const S = R15_SPLIT[hero] || [], lab = new Uint8Array(nx * ny * nz);
  for (let z = 0; z < nz; z++) for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) { const i = x + nx * (y + ny * z); if (!occ[i]) continue;
    for (let k = 0; k < S.length; k++) if (S[k].sel(x, y, z)) { lab[i] = k + 1; break; } }
  return lab;
}
function headSplitGeo(D, p, hero, u) {
  const [nx, ny, nz] = p.dims, N = nx * ny * nz, occ = new Uint8Array(N), col = new Uint8Array(N * 3), has = new Uint8Array(N), s = D.meta.s;
  const bits = D.bin.subarray(p.occ[0], p.occ[0] + p.occ[1]), cols = D.bin.subarray(p.col[0], p.col[0] + p.col[1]);
  for (let i = 0; i < N; i++) occ[i] = (bits[i >> 3] >> (i & 7)) & 1;
  const at = (x, y, z) => (x < 0 || y < 0 || z < 0 || x >= nx || y >= ny || z >= nz) ? 0 : occ[x + nx * (y + ny * z)];
  const Q = new Int32Array(N); let qh = 0, qt = 0, c = 0;
  for (let z = 0; z < nz; z++) for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) { const i = x + nx * (y + ny * z); if (!occ[i]) continue;
    if (at(x - 1, y, z) && at(x + 1, y, z) && at(x, y - 1, z) && at(x, y + 1, z) && at(x, y, z - 1) && at(x, y, z + 1)) continue;
    col[i * 3] = cols[c * 3]; col[i * 3 + 1] = cols[c * 3 + 1]; col[i * 3 + 2] = cols[c * 3 + 2]; c++; has[i] = 1; Q[qt++] = i; }
  const surf = has.slice();
  const NB = [1, -1, nx, -nx, nx * ny, -nx * ny];
  const inb = (i, k) => { const x = i % nx, y = ((i / nx) | 0) % ny, z = (i / (nx * ny)) | 0;
    return k === 0 ? x < nx - 1 : k === 1 ? x > 0 : k === 2 ? y < ny - 1 : k === 3 ? y > 0 : k === 4 ? z < nz - 1 : z > 0; };
  while (qh < qt) { const i = Q[qh++]; for (let k = 0; k < 6; k++) { if (!inb(i, k)) continue; const j = i + NB[k]; if (!occ[j] || has[j]) continue;   // nearest-surface colour inward
    col[j * 3] = col[i * 3]; col[j * 3 + 1] = col[i * 3 + 1]; col[j * 3 + 2] = col[i * 3 + 2]; has[j] = 1; Q[qt++] = j; } }
  const lab = r15SplitLabels(hero, nx, ny, nz, occ), dist = new Uint8Array(N).fill(255); qh = qt = 0;
  for (let i = 0; i < N; i++) if (occ[i] && !lab[i]) { dist[i] = 0; Q[qt++] = i; }
  while (qh < qt) { const i = Q[qh++]; if (dist[i] >= R15_BAND) continue; for (let k = 0; k < 6; k++) { if (!inb(i, k)) continue; const j = i + NB[k];
    if (!occ[j] || dist[j] <= dist[i] + 1) continue; dist[j] = dist[i] + 1; Q[qt++] = j; } }
  const headOcc = new Uint8Array(N); for (let i = 0; i < N; i++) headOcc[i] = occ[i] && (!lab[i] || (dist[i] <= R15_BAND && !surf[i])) ? 1 : 0;
  const opt = { s, ...LOOK10 }, out = { head: meshVoxelGrid({ nx, ny, nz, occ: headOcc, col }, { ...opt, origin: p.origin }), pieces: [] };
  (R15_SPLIT[hero] || []).forEach((sp, k) => {
    const po = new Uint8Array(N); let n = 0, cx = 0, cy = 0, cz = 0;
    for (let i = 0; i < N; i++) if (lab[i] === k + 1) { po[i] = 1; n++; cx += i % nx; cy += ((i / nx) | 0) % ny; cz += (i / (nx * ny)) | 0; }
    if (!n) return;
    const pv = sp.pivot.map((v, a) => p.origin[a] + (v + 0.5) * s), cm = [cx / n, cy / n, cz / n].map((v, a) => p.origin[a] + (v + 0.5) * s);
    out.pieces.push({ name: sp.name, n, pivot: pv, dir: cm.map((v, a) => v - pv[a]), geo: meshVoxelGrid({ nx, ny, nz, occ: po, col }, { ...opt, origin: p.origin.map((o, a) => o - pv[a]) }) });
  });
  console.log(`[engine] [phys r15] ${hero} head split: ${out.pieces.map((q) => q.name + ' ' + q.n).join(', ')}`);
  return out;
}
let loading = null;
/** fetch the r10 assets once (no-op unless CAST === 'r10') */
export function loadCastR10(base = '/assets/cast_r10/') {
  if (CAST !== 'r10') return Promise.resolve(false);
  return (loading ||= (async () => {
    for (const h of ['jade', 'max', 'charlie', 'charlie_nohat']) {
      try { const r = await fetch(base + h + '.json', { cache: 'no-store' }); if (!r.ok) continue; const meta = await r.json();
        const b = await fetch(base + h + '.bin', { cache: 'no-store' }); DATA[h] = { meta, bin: new Uint8Array(await b.arrayBuffer()) };
        console.log(`[engine] [cast r10] ${h}: ${meta.parts.length} parts, ${(meta.bytes / 1e6).toFixed(1)} MB, height ${meta.height.toFixed(1)}`);
      } catch (e) { console.warn('[cast r10] ' + h + ': ' + e.message); }
    }
    if (SKIN) for (const h of SKIN.split(',')) {   // (walk_r11)
      const r = await fetch(base + h + '_skin.json', { cache: 'no-store' }); if (!r.ok) { console.warn('[cast r10] no skin for ' + h); continue; }
      const meta = await r.json(); const b = await fetch(base + h + '_skin.bin', { cache: 'no-store' }); DATA[h + '_skin'] = { meta, bin: new Uint8Array(await b.arrayBuffer()) };
      console.log(`[engine] [walk r11] skin ${h}: ${meta.nex} exposed voxels, ${meta.bones.length} bones`);
    }
    if (PANTS === 'v1') {   // (pants_r12)
      const r = await fetch(base + 'jade_pants1.json', { cache: 'no-store' });
      if (r.ok) { const meta = await r.json(); const b = await fetch(base + 'jade_pants1.bin', { cache: 'no-store' }); DATA.jade_pants = { meta, bin: new Uint8Array(await b.arrayBuffer()) };
        console.log(`[engine] [pants r12] jade pants v1: ${meta.nex} exposed voxels, ${meta.bones.length} bones`); } else console.warn('[pants r12] no jade_pants1 asset');
    }
    return true;
  })());
}
export function castR10Has(vname) { return CAST === 'r10' && !!DATA[HERO_OF[vname]]; }

const LOOK10 = { ao: 0.16, edge: 0, inset: 0.15 };   // low AO: the statues' smooth surfaces stair-step at 520 voxels; full AO speckled faces
function partGeo(D, p) {
  const [nx, ny, nz] = p.dims, N = nx * ny * nz, occ = new Uint8Array(N), col = new Uint8Array(N * 3);
  const bits = D.bin.subarray(p.occ[0], p.occ[0] + p.occ[1]), cols = D.bin.subarray(p.col[0], p.col[0] + p.col[1]);
  for (let i = 0; i < N; i++) occ[i] = (bits[i >> 3] >> (i & 7)) & 1;
  // colours were stored for the part's exposed voxels (6-neighbour) in index order
  const at = (x, y, z) => (x < 0 || y < 0 || z < 0 || x >= nx || y >= ny || z >= nz) ? 0 : occ[x + nx * (y + ny * z)];
  let c = 0;
  for (let z = 0; z < nz; z++) for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) { const i = x + nx * (y + ny * z); if (!occ[i]) continue;
    if (at(x - 1, y, z) && at(x + 1, y, z) && at(x, y - 1, z) && at(x, y + 1, z) && at(x, y, z - 1) && at(x, y, z + 1)) continue;
    col[i * 3] = cols[c * 3]; col[i * 3 + 1] = cols[c * 3 + 1]; col[i * 3 + 2] = cols[c * 3 + 2]; c++; }
  if (c !== p.nex) console.warn(`[cast r10] ${p.name}: ${c} exposed voxels, file has ${p.nex}`);
  return meshVoxelGrid({ nx, ny, nz, occ, col }, { s: D.meta.s, origin: p.origin, ...LOOK10 });
}
const V3 = (a) => new THREE.Vector3(a[0], a[1], a[2]);
/** voxfig-compatible model for a variant (geometries built once, shared by every figure of the variant) */
export function castR10Model(vname) {
  const D = DATA[HERO_OF[vname]]; const M = D.meta; const t0 = performance.now();
  const geo = {}; for (const p of M.parts) { geo[p.name] = { geo: partGeo(D, p), quat: new THREE.Quaternion(...p.quat), joint: p.joint }; }
  if (R15 && R15_SPLIT[HERO_OF[vname]]) { const p = M.parts.find((q) => q.name === 'head'); if (p) { const sp = headSplitGeo(D, p, HERO_OF[vname], M.u);   // (motion_r15)
    geo.head.geo.dispose(); geo.head.geo = sp.head; geo.head.r15 = sp.pieces; } }
  const R = M.piv, piv = { 1: V3(R.neck), 2: V3(R.hip), 3: V3(R.shoulderR), 4: V3(R.elbowR), 5: V3(R.shoulderL), 6: V3(R.elbowL), 7: V3(R.hipR), 8: V3(R.kneeR), 9: V3(R.hipL), 10: V3(R.kneeL) };
  const u = M.u;
  const model = { source: 'native', r10: { meta: M, geo, vname }, parts: {}, piv, u, height: M.height, handY: R.wristR[1],
    hands: { R: V3(R.wristR), L: V3(R.wristL) }, J: { neck: R.neck[1], hip: R.hip[1], knee: R.kneeR[1], shoulder: R.shoulderR[1], elbow: R.elbowR[1], wrist: R.wristR[1] },
    native: { res: u / M.s, scale: 1, hand: { R: V3(M.hand.R), L: V3(M.hand.L) } }, buildMs: 0 };
  model.buildMs = performance.now() - t0; console.log(`[engine] [cast r10] model ${vname} built in ${model.buildMs.toFixed(0)} ms`);
  return model;
}

/** the figure: same joint names / tree as voxfig splitRig (r6) so pose(), ikArm, MotionFigure work unchanged */
export function buildR10Figure(model, material, { hero = 'jade' } = {}) {
  const { meta: M, geo } = model.r10, R = M.piv, root = new THREE.Group(), J = {};
  const mk = (name) => { const g = geo[name]; if (!g) return null; const m = new THREE.Mesh(g.geo, material); m.quaternion.copy(g.quat); m.castShadow = m.receiveShadow = true; m.userData.noPaint = true; m.name = 'r10_' + name; return m; };
  const joint = (parent, at, parentAt, name) => { const g = new THREE.Group(); g.name = name; g.position.copy(V3(at)).sub(parentAt ? V3(parentAt) : new THREE.Vector3()); parent.add(g); J[name] = g; return g; };
  const add = (j, name) => { const m = mk(name); if (m) j.add(m); return m; };
  joint(root, R.hip, null, 'body'); add(J.body, 'pelvis');
  joint(J.body, R.waist, R.hip, 'chest'); J.chest.userData.chest = true; add(J.chest, 'chest');
  joint(J.chest, R.neck, R.waist, 'head'); add(J.head, 'head');
  if (geo.head?.r15) for (const pc of geo.head.r15) {   // (motion_r15) loose head parts on identity-rest spring joints (pivot head-local)
    const j = new THREE.Group(); j.name = pc.name; j.position.set(...pc.pivot); j.userData.r15 = { dir: pc.dir }; J.head.add(j); J[pc.name] = j;
    const m = new THREE.Mesh(pc.geo, material); m.castShadow = m.receiveShadow = true; m.userData.noPaint = true; m.name = 'r10_head_' + pc.name; j.add(m); }
  joint(root, R.hip, null, 'legs');
  const F = { root, J, items: {}, model, hands: {}, rig: { piv: {}, foot: {}, springs: [] } };
  for (const sd of ['R', 'L']) {
    joint(J.chest, R['shoulder' + sd], R.waist, 'shoulder' + sd); add(J['shoulder' + sd], 'uarm' + sd);
    joint(J['shoulder' + sd], R['elbow' + sd], R['shoulder' + sd], 'elbow' + sd); add(J['elbow' + sd], 'larm' + sd);
    joint(J['elbow' + sd], R['wrist' + sd], R['elbow' + sd], 'wrist' + sd); const fist = add(J['wrist' + sd], 'hand' + sd);
    const h = new THREE.Group(); h.name = 'hand' + sd; h.position.copy(V3(M.hand[sd])); J['wrist' + sd].add(h); J['hand' + sd] = h;
    F.hands[sd] = { fist: fist || new THREE.Group() };
    joint(J.legs, R['hip' + sd], R.hip, 'hip' + sd); add(J['hip' + sd], 'thigh' + sd);
    joint(J['hip' + sd], R['knee' + sd], R['hip' + sd], 'knee' + sd); add(J['knee' + sd], 'shin' + sd);
    joint(J['knee' + sd], R['ankle' + sd], R['knee' + sd], 'ankle' + sd); add(J['ankle' + sd], 'foot' + sd);
    joint(J['ankle' + sd], R['toe' + sd], R['ankle' + sd], 'toe' + sd); add(J['toe' + sd], 'toe' + sd);
    F.rig.foot[sd] = { heel: V3(M.foot[sd].heel), toe: V3(M.foot[sd].toe), ball: V3(R['toe' + sd]).sub(V3(R['ankle' + sd])), ankle: new THREE.Vector3() };
  }
  for (const [k, v] of Object.entries(R)) F.rig.piv[k] = V3(v);
  // items
  if (M.guitar && geo.guitar) {
    const G = M.guitar, gc = V3(G.centre), holder = new THREE.Group(); holder.name = 'guitar';
    const Qc = new THREE.Matrix4().set(G.Qc[0], G.Qc[1], G.Qc[2], 0, G.Qc[3], G.Qc[4], G.Qc[5], 0, G.Qc[6], G.Qc[7], G.Qc[8], 0, 0, 0, 0, 1);   // rows = canonical axes in statue space
    const qCan = new THREE.Quaternion().setFromRotationMatrix(Qc.clone().transpose());   // canonical -> statue
    const qH = new THREE.Quaternion().setFromEuler(new THREE.Euler(0.5, Math.PI / 2, 0)), qHi = qH.clone().invert();
    // frame: an empty mesh in the canonical guitar frame (voxfig playGuitar47 reads the first mesh child's matrix); then the voxels
    const frame = new THREE.Mesh(new THREE.BufferGeometry(), material); frame.visible = false; frame.quaternion.copy(qHi).multiply(qCan); frame.scale.setScalar(1);
    const gm = new THREE.Mesh(geo.guitar.geo, material); gm.quaternion.copy(qHi); gm.castShadow = gm.receiveShadow = true; gm.userData.noPaint = true; gm.name = 'r10_guitar';
    holder.add(frame, gm); J.chest.add(holder); F.items.guitar = holder;
    const base = gc.clone().sub(V3(R.waist));
    holder.userData = { base, g47: G.g47, gk: 1, fret: new THREE.Vector3(), strum: base.clone().multiplyScalar(0) };
    holder.userData.strum = new THREE.Vector3(G.g47.pick[0] * model.u, G.g47.pick[1] * model.u, (G.g47.face + G.g47.over) * model.u).applyQuaternion(frame.quaternion);   // holder-local (turn.js beam origin)
    if (G.slung) {   // on the back: holder quaternion = B * Qc^-1 * qH (statue -> canonical -> back orientation, with the child's qH^-1 undone)
      const X = V3(G.slung.x).normalize(), Z = V3(G.slung.z).normalize(), Y = new THREE.Vector3().crossVectors(Z, X);
      const B = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z));
      holder.userData.slung = { pos: V3(G.slung.pos).sub(V3(R.waist)), quat: B.multiply(qCan.clone().invert()).multiply(qH) };
      holder.position.copy(holder.userData.slung.pos); holder.quaternion.copy(holder.userData.slung.quat);
    } else { holder.position.copy(base); holder.quaternion.copy(qH); }
  }
  if (SKIN && DATA[HERO_OF[model.r10.vname] + '_skin']) addSkin(F, model, material, DATA[HERO_OF[model.r10.vname] + '_skin']);   // (walk_r11)
  else if (PANTS === 'v1' && HERO_OF[model.r10.vname] === 'jade' && DATA.jade_pants) addPants(F, model, material, DATA.jade_pants);   // (pants_r12)
  F.setHand = (sd, pose) => { F.handPose = { ...(F.handPose || {}), [sd]: 'fist' }; };
  F.setFace = () => {};
  root.userData.F = F;
  return F;
}

// (walk_r11) the skinned body: geometry built once per model; bone i = the rigid part's joint, inverse = part bind rotation x (-statue pivot)
function skinGeo(D, g) {   // g = mesh group (0 body, 1 right arm, 2 left arm)
  const M = D.meta, Gm = M.groups[g], [nx, ny, nz] = M.dims, N = nx * ny * nz, occ = new Uint8Array(N), col = new Uint8Array(N * 3), ord = new Int32Array(N).fill(-1);
  const bits = D.bin.subarray(Gm.occ[0], Gm.occ[0] + Gm.occ[1]), cols = D.bin.subarray(Gm.col[0], Gm.col[0] + Gm.col[1]), wts = D.bin.subarray(Gm.w[0], Gm.w[0] + Gm.w[1]);
  for (let i = 0; i < N; i++) occ[i] = (bits[i >> 3] >> (i & 7)) & 1;
  const at = (x, y, z) => (x < 0 || y < 0 || z < 0 || x >= nx || y >= ny || z >= nz) ? 0 : occ[x + nx * (y + ny * z)];
  let c = 0;
  for (let z = 0; z < nz; z++) for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) { const i = x + nx * (y + ny * z); if (!occ[i]) continue;
    if (at(x - 1, y, z) && at(x + 1, y, z) && at(x, y - 1, z) && at(x, y + 1, z) && at(x, y, z - 1) && at(x, y, z + 1)) continue;
    col[i * 3] = cols[c * 3]; col[i * 3 + 1] = cols[c * 3 + 1]; col[i * 3 + 2] = cols[c * 3 + 2]; ord[i] = c; c++; }
  if (c !== Gm.nex) console.warn(`[walk r11] skin group ${g}: ${c} exposed voxels, file has ${Gm.nex}`);
  const geo = meshVoxelGrid({ nx, ny, nz, occ, col }, { s: M.s, origin: M.origin, ...LOOK10 });
  const P = geo.attributes.position.array, Nn = geo.attributes.normal.array, nv = P.length / 3, si = new Uint16Array(nv * 4), sw = new Float32Array(nv * 4); let miss = 0;
  // per vertex: the mean weights of the exposed voxels sharing its corner (coincident vertices -> same weights: watertight), but only
  // voxels whose rigid part may blend with the face's own (meta.compat): where a hand touched the pants in the statue the skin opens
  const labs = D.bin.subarray(Gm.lab[0], Gm.lab[0] + Gm.lab[1]), CP = new Uint8Array(17 * 17);
  for (const [a, list] of Object.entries(M.compat)) for (const b of list) { CP[+a * 17 + b] = 1; CP[b * 17 + +a] = 1; }
  for (let a = 0; a < 17; a++) CP[a * 17 + a] = 1;
  const acc = new Float32Array(64);
  for (let f0 = 0; f0 < nv; f0 += 4) {
    let mx = 0, my = 0, mz = 0; for (let v = f0; v < f0 + 4; v++) { mx += P[v * 3]; my += P[v * 3 + 1]; mz += P[v * 3 + 2]; }
    const fv = (c, a) => Math.floor((c / 4 - M.origin[a]) / M.s - 0.5 * Nn[f0 * 3 + a] / 127);
    const fx = fv(mx, 0), fy = fv(my, 1), fz = fv(mz, 2); const fo = ord[fx + nx * (fy + ny * fz)]; const fl = fo >= 0 ? labs[fo] : -1;
    for (let v = f0; v < f0 + 4; v++) {
      const cx = Math.round((P[v * 3] - M.origin[0]) / M.s), cy = Math.round((P[v * 3 + 1] - M.origin[1]) / M.s), cz = Math.round((P[v * 3 + 2] - M.origin[2]) / M.s);
      acc.fill(0); let n = 0;
      for (let d = 0; d < 8; d++) { const xx = cx - 1 + (d & 1), yy = cy - 1 + ((d >> 1) & 1), zz = cz - 1 + ((d >> 2) & 1);
        if (xx < 0 || yy < 0 || zz < 0 || xx >= nx || yy >= ny || zz >= nz) continue; const o = ord[xx + nx * (yy + ny * zz)]; if (o < 0) continue;
        if (fl >= 0 && !CP[fl * 17 + labs[o]]) continue;
        for (let k = 0; k < 4; k++) acc[wts[o * 8 + k]] += wts[o * 8 + 4 + k] / 255; n++; }
      if (!n) { miss++; si[v * 4] = fl >= 0 ? fl : 0; sw[v * 4] = 1; continue; }
      let tot = 0;
      for (let k = 0; k < 4; k++) { let bi = 0; for (let j = 1; j < 64; j++) if (acc[j] > acc[bi]) bi = j; si[v * 4 + k] = bi; sw[v * 4 + k] = acc[bi]; tot += acc[bi]; acc[bi] = -1; }
      for (let k = 0; k < 4; k++) sw[v * 4 + k] = Math.max(0, sw[v * 4 + k]) / tot;
    }
  }
  if (miss) console.warn(`[walk r11] skin: ${miss} vertices without a voxel`);
  geo.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(si, 4)); geo.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4));
  return geo;
}
function addSkin(F, model, material, D) {
  const geos = (model.r10.skinGeo ||= D.meta.groups.map((_, g) => skinGeo(D, g))); const M = D.meta;
  F.root.traverse((o) => { if (o.isMesh && o.name.startsWith('r10_') && o.name !== 'r10_guitar') o.visible = false; });
  const bones = M.bones.map((b) => F.J[b.joint]);
  const inv = M.bones.map((b) => new THREE.Matrix4().makeRotationFromQuaternion(new THREE.Quaternion(...b.quat)).multiply(new THREE.Matrix4().makeTranslation(-b.piv[0], -b.piv[1], -b.piv[2])));
  const sk = new THREE.Skeleton(bones, inv); F.skin = [];
  for (const geo of geos) { const sm = new THREE.SkinnedMesh(geo, material); sm.name = 'r10_skin'; sm.castShadow = sm.receiveShadow = true; sm.userData.noPaint = true; sm.frustumCulled = false;
    F.root.add(sm); sm.bind(sk, new THREE.Matrix4()); F.skin.push(sm); }
}

// (pants_r12) the cloth pants: rigid pelvis / thigh / shin meshes hidden, one skinned mesh over body (pelvis), hipR/L, kneeR/L and two hem
// bones. A hem bone sits at its ankle; its rotation = the shin's, swung toward the pelvis' up axis by PANTS_HANG (the fabric hangs, the
// hem stays level-ish). It computes its matrixWorld in updateMatrixWorld from the already-updated leg joints (it is F.root's LAST child,
// so a root / scene update reaches it after the legs).
const _pq = [new THREE.Quaternion(), new THREE.Quaternion(), new THREE.Quaternion()], _pv = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
const _hq = [new THREE.Quaternion(), new THREE.Quaternion()], _hv = [new THREE.Vector3(), new THREE.Vector3()];
class HemBone extends THREE.Object3D {
  constructor(F, sd) { super(); this.F = F; this.sd = sd; this.name = 'hem' + sd; this.matrixAutoUpdate = false; }
  updateWorldMatrix(updateParents) { if (updateParents && this.parent) this.parent.updateWorldMatrix(true, false); this.updateMatrixWorld(); }
  updateMatrixWorld() {
    const J = this.F.J, kn = J['knee' + this.sd], an = J['ankle' + this.sd], lg = J.legs; an.updateWorldMatrix(true, false);   // (also refreshes knee + legs)
    kn.matrixWorld.decompose(_pv[0], _pq[0], _pv[1]); an.matrixWorld.decompose(_pv[2], _pq[1], _pv[3]);   // knee rot + scale, ankle pos
    lg.matrixWorld.decompose(_pv[3], _pq[2], _pv[3]);
    const a = _pv[0].set(0, 1, 0).applyQuaternion(_pq[0]), up = _pv[3].set(0, 1, 0).applyQuaternion(_pq[2]);
    const up_q = new THREE.Quaternion().setFromUnitVectors(a, up).multiply(_pq[0]);
    _pq[0].slerp(up_q, PANTS_HANG);
    if (this.sq) {   // (motion_r15) spring lag: sq (knee-local rotation, springs.js) swings the hem about the knee
      kn.matrixWorld.decompose(_hv[0], _hq[0], _hv[1]); _hq[1].copy(_hq[0]).multiply(this.sq).multiply(_hq[0].invert());
      _pv[2].sub(_hv[0]).applyQuaternion(_hq[1]).add(_hv[0]); _pq[0].premultiply(_hq[1]); }
    this.matrixWorld.compose(_pv[2], _pq[0], _pv[1]);
    for (const c of this.children) c.updateMatrixWorld(true);
  }
}
function addPants(F, model, material, D) {
  const geos = (model.r10.pantsGeo ||= D.meta.groups.map((_, g) => skinGeo(D, g))); const M = D.meta;
  for (const pn of M.hide) { F.root.traverse((o) => { if (o.isMesh && o.name === 'r10_' + pn) o.visible = false; }); }
  for (const sd of ['R', 'L']) { const h = new HemBone(F, sd); if (R15) h.sq = new THREE.Quaternion(); F.root.add(h); F.J['hem' + sd] = h; }
  const bones = M.bones.map((b) => F.J[b.joint]);
  const inv = M.bones.map((b) => new THREE.Matrix4().makeRotationFromQuaternion(new THREE.Quaternion(...b.quat)).multiply(new THREE.Matrix4().makeTranslation(-b.piv[0], -b.piv[1], -b.piv[2])));
  const sk = new THREE.Skeleton(bones, inv); F.pants = [];
  for (const geo of geos) { const sm = new THREE.SkinnedMesh(geo, material); sm.name = 'r10_pants'; sm.castShadow = sm.receiveShadow = true; sm.userData.noPaint = true; sm.frustumCulled = false;
    F.root.add(sm); sm.bind(sk, new THREE.Matrix4()); F.pants.push(sm); }
  F.root.children.sort((x, y) => (x instanceof HemBone) - (y instanceof HemBone));   // hem bones last
  // knees over the toes: the IK pole = the pelvis forward blended with the foot's own forward (horizontal), not the hip's twisted X axis
  F.kneePole = (sd, out) => { const q = _pq[2]; J_q(F.J.legs, q); const f = _pv[0].set(1, 0, 0).applyQuaternion(q); f.y = 0;
    J_q(F.J['ankle' + sd], q); const g = _pv[1].set(1, 0, 0).applyQuaternion(q); g.y = 0; if (g.lengthSq() > 1e-6) f.normalize().add(g.normalize());
    if (f.lengthSq() < 1e-8) f.set(1, 0, 0); return out.copy(f.normalize()); };
  // feet under the hips: a planted foot whose lock lands inside PANTS_FOOT x the hip half-width of the pelvis centre line (the UAL walk
  // crosses the feet onto one line: with these wide pants that read as knock-kneed / bowed) is moved out to it, sideways only
  const hw = Math.abs(F.rig.piv.hipR.z - F.rig.piv.hip.z);
  F.lockWiden = (sd, pv) => { const lg = F.J.legs; lg.updateWorldMatrix(true, false); const c = _pv[0].setFromMatrixPosition(lg.matrixWorld); const q = lg.getWorldQuaternion(_pq[2]);
    const r = _pv[1].set(0, 0, 1).applyQuaternion(q); r.y = 0; if (r.lengthSq() < 1e-8) return; r.normalize(); const sc = _pv[2].setFromMatrixScale(lg.matrixWorld).x;
    const want = PANTS_FOOT * hw * sc, d = (pv.x - c.x) * r.x + (pv.z - c.z) * r.z, sg = sd === 'R' ? 1 : -1;
    if (sg * d < want) { const m = sg * want - d; pv.x += r.x * m; pv.z += r.z * m; } };
}
function J_q(o, q) { o.updateWorldMatrix(true, false); return o.getWorldQuaternion(q); }
