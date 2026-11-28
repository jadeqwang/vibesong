// list what the engine draws at song time t (show cam): visible meshes, materials, lights, post params -> json
import { openEngine } from './eng_page.mjs'; import fs from 'node:fs';
const t = +(process.argv[2] || 83.0), out = process.argv[3] || '/dev/stdout';
const E = await openEngine({ from: t - 0.1, to: t + 0.1 });
await E.page.evaluate((tt) => { window.__calls = []; return window.ENGINE.render(tt); }, t);
const info = await E.page.evaluate(() => {
  const C = window.__calls; const { scene, camera } = C[C.length - 1]; scene.updateMatrixWorld(true);
  const vis = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
  const items = [];
  scene.traverse((o) => {
    if (!vis(o)) return;
    if (o.isLight) { items.push({ kind: 'light', type: o.type, name: o.name, color: o.color?.toArray(), intensity: o.intensity, ground: o.groundColor?.toArray(), pos: o.getWorldPosition(o.position.clone()).toArray(), target: o.target ? o.target.getWorldPosition(o.position.clone()).toArray() : null, castShadow: o.castShadow, shadow: o.shadow ? { mapSize: o.shadow.mapSize.toArray(), bias: o.shadow.bias, normalBias: o.shadow.normalBias, radius: o.shadow.radius, cam: o.shadow.camera.isOrthographicCamera ? [o.shadow.camera.left, o.shadow.camera.right, o.shadow.camera.top, o.shadow.camera.bottom, o.shadow.camera.near, o.shadow.camera.far] : null } : null }); return; }
    if (!(o.isMesh || o.isPoints || o.isLine || o.isSprite)) return;
    const g = o.geometry; const ms = Array.isArray(o.material) ? o.material : [o.material];
    let path = []; for (let p = o; p && p !== scene; p = p.parent) path.unshift(p.name || p.type);
    items.push({ kind: o.isInstancedMesh ? 'inst' : o.isSkinnedMesh ? 'skin' : o.type, path: path.join('/'), name: o.name, uuid: o.uuid,
      verts: g?.attributes?.position?.count, count: o.count, attrs: g ? Object.keys(g.attributes) : [], ud: Object.keys(o.userData || {}),
      bs: g?.boundingSphere ? [...o.localToWorld(g.boundingSphere.center.clone()).toArray().map((x) => +x.toFixed(1)), +g.boundingSphere.radius.toFixed(1)] : null,
      cast: o.castShadow, recv: o.receiveShadow, ro: o.renderOrder,
      mats: ms.map((m) => ({ type: m.type, name: m.name, color: m.color?.toArray().map((x) => +x.toFixed(3)), emissive: m.emissive?.toArray(), rough: m.roughness, metal: m.metalness, vc: m.vertexColors, map: !!m.map, transparent: m.transparent, opacity: m.opacity, side: m.side, env: m.envMapIntensity, obc: !!m.onBeforeCompile && m.onBeforeCompile.toString().length, key: m.customProgramCacheKey ? m.customProgramCacheKey() : null, ud: Object.keys(m.userData || {}), uni: m.uniforms ? Object.keys(m.uniforms) : null })) });
  });
  const P = window.ENGINE.post, F = P.finalMat.uniforms; const fin = {};
  for (const k of Object.keys(F)) { const v = F[k].value; if (typeof v === 'number') fin[k] = v; else if (v && v.toArray && !v.isTexture) fin[k] = v.toArray(); }
  const r = window.ENGINE.renderer;
  return { cam: { type: camera.type, fov: camera.fov, near: camera.near, far: camera.far, pos: camera.position.toArray(), quat: camera.quaternion.toArray() },
    calls: C.length, params: P.params, fin, fog: scene.fog ? { type: scene.fog.type, color: scene.fog.color.toArray(), near: scene.fog.near, far: scene.fog.far, density: scene.fog.density } : null,
    bg: scene.background?.isColor ? scene.background.toArray() : !!scene.background, env: !!scene.environment, envInt: scene.environmentIntensity,
    exposure: r.toneMappingExposure, shadowType: r.shadowMap.type, items };
});
fs.writeFileSync(out, JSON.stringify(info, null, 1)); await E.close(); console.log('probe done', info.items.length);
