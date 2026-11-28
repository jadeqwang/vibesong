// (engine_gltf) OPT-IN ?gltf=v1: glue between the act3 turn walk-dance and core/heromodels/cast_gltf.js (the bake-off glTF cast).
// The r10 MotionFigures still run (cameras, hat, beams and the trio framing read them) but their meshes are hidden; the glTF heroes
// are drawn instead, on the engine's hero material (hero lighting, no plaster paint). Without the param nothing here runs.
import * as THREE from 'three';
import { GLTF_CAST, loadCastGltf, buildGltfCast } from '../../core/heromodels/cast_gltf.js';
import { patchPaint } from './world/paint.js';
export { GLTF_CAST };
export async function gltfSetup(MO) {
  const D = await loadCastGltf(); if (!D) return null;
  const mk = (old, extra = {}) => { const m = new THREE.MeshStandardMaterial({ map: old.map || null, color: old.color ? old.color.clone() : 0xffffff, roughness: 0.75, metalness: 0, ...extra });
    m.userData.noPaint = true; patchPaint(m, { noPaint: true, hero: true }); return m; };
  return buildGltfCast(D, MO.F.jade.group.parent, mk);
}
export function gltfApply(MO, HP, t) {
  for (const n of ['jade', 'charlie', 'max']) { const g = MO.gltf[n], fig = HP[n];
    if (!fig) { g.outer.visible = false; continue; }
    fig.group.traverse((o) => { if (o.isMesh) o.visible = false; });
    g.outer.visible = true; g.pose(t, { hatless: fig === MO.F.charlieNH });
  }
}
