// (fret_hold, 2026-11-27) ?fret=hold: ONE static chord hand per guitarist, held rigidly on the guitar neck for the whole shot.
// Port of bakeoff/godot/scripts/fret_hold.gd. Data (engine-neutral, solved offline on the skinned hand mesh by
// bakeoff/common/tools/fret_solve.py; copied to assets/fret/): cast.json (character -> guitar, chord, pose file) and
// pose_<char>_<guitar>_<chord>.json: Hand bone rotation + wrist in the guitar frame, elbow pole (guitar frame), finger bone local
// rotations, QA sample points (bone-local bind offsets + weights). Per pose, after the guitar layer: wrist = guitar * hand.p
// (2-bone arm IK, pole = guitar * elbow_pole), Hand world rotation = guitar rotation * hand.q (forearm takes half the roll),
// finger bones = the stored local rotations. No chord changes, no timing. Without ?fret=hold the data is loaded QA-only
// (tools/gltf_cast/dump_gltf.mjs records the sample points for bakeoff/qa/fret_qa.py) and never touches the pose.
import * as THREE from 'three';
import { V2 } from './cast_gltf_guitar.js';

import { castParam } from './cast_gltf_preset.js';
export const FRET = castParam('fret');   // (v7) implied 'hold' by ?gltf=v7; ?fret=none = off

/** fetch cast.json + the pose files it names (null if missing: the layer is simply off) */
export async function loadFret(base = '/assets/fret/', carriage = null) {   // (v7) carriage: active upper-body layer tag -> cast pose_by_carriage[tag]
  try {
    const js = async (f) => { const r = await fetch(base + f, { cache: 'no-store' }); if (!r.ok) throw new Error(f + ' ' + r.status); return r.json(); };
    const cast = await js('cast.json'); const poses = {};
    await Promise.all(Object.entries(cast).filter(([k]) => !k.startsWith('_')).map(async ([id, c]) => { try { poses[id] = await js((carriage && c.pose_by_carriage?.[carriage]) || c.pose); } catch (e) { console.log('[engine] [fret] no pose for', id, e.message); } }));
    return { cast, poses };
  } catch (e) { console.log('[engine] [fret] no fret data:', e.message); return null; }
}

/** per hero: parsed pose (or null) */
export function setupFret(H, F) {
  const P = F?.poses?.[H.id]; if (!P || !H.guitar) return null;
  const q4 = (a) => new THREE.Quaternion(a[0], a[1], a[2], a[3]).normalize(); const v3 = (a) => new THREE.Vector3(a[0], a[1], a[2]);
  const bones = Object.entries(P.bones).filter(([n]) => H.B[n]).map(([n, q]) => [H.B[n], q4(q)]);
  const pts = P.sample_pts.map((s) => ({ label: s.label, b: s.bones.map((n) => H.B[n]), off: s.off.map(v3), w: s.w }));
  const R = { samples: () => fretSamples(H), on: FRET === 'hold', P, side: P.side || 'Left', q: q4(P.hand.q), p: v3(P.hand.p), pole: v3(P.elbow_pole), bones, pts, labels: pts.map((s) => s.label) };
  console.log(`[engine] [fret] ${H.id}: ${R.on ? 'ON' : 'qa-only'} ${P.chord} on ${P.guitar} (solved ${P.solved}; qa ${JSON.stringify(P.qa)})`);
  return R;
}

const _gq = new THREE.Quaternion(), _gp = new THREE.Vector3(), _gs = new THREE.Vector3();
/** apply the static chord hand (call after the guitar layer, guitar.matrixWorld current, metre frame) */
export function poseFret(H) {
  const F = H.fret; if (!F || !F.on || !H.guitar) return;
  H.guitar.updateMatrixWorld(true); const G = H.guitar.matrixWorld; G.decompose(_gp, _gq, _gs);
  const W = F.p.clone().applyMatrix4(G), pole = F.pole.clone().applyMatrix4(G);
  V2.armIK(H, F.side, W, pole);
  V2.setHand(H, F.side, _gq.clone().multiply(F.q), 0.5);
  for (const [b, q] of F.bones) b.quaternion.copy(q);
  H.B[F.side + 'Hand'].updateMatrixWorld(true);
}

/** QA sample points, world (bone matrixWorld frame: scene units when the node is attached) */
export function fretSamples(H, out = []) {
  const F = H.fret; if (!F) return out; const v = new THREE.Vector3(), acc = new THREE.Vector3();
  // bone matrixWorld = scene world (node attached, outer scaled); LBS: sum w * boneWorld * off (off = IBM * bind vertex, metres in bone space)
  for (const s of F.pts) { acc.set(0, 0, 0);
    for (let k = 0; k < s.b.length; k++) { v.copy(s.off[k]).applyMatrix4(s.b[k].matrixWorld); acc.addScaledVector(v, s.w[k]); }
    out.push(acc.clone()); }
  return out;
}
