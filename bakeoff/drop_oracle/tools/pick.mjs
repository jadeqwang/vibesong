// debug: which engine objects are under given pixels at time t (raycast from the frame's camera). node pick.mjs <t> x,y x,y ...
import { openEngine } from './eng_page.mjs';
const t = +process.argv[2]; const pts = process.argv.slice(3).map((s) => s.split(',').map(Number));
const E = await openEngine({ from: t - 0.1, to: t + 0.1 });
await E.page.evaluate((tt) => { window.__calls = []; return window.ENGINE.render(tt); }, t);
const r = await E.page.evaluate(async (pts) => { const THREE = await import('three'); const C = window.__calls; const { scene, camera } = C[C.length - 1]; scene.updateMatrixWorld(true);
  const rc = new THREE.Raycaster(); const out = [];
  for (const [x, y] of pts) { rc.setFromCamera(new THREE.Vector2(x / 960 * 2 - 1, -(y / 540 * 2 - 1)), camera);
    const hits = rc.intersectObjects(scene.children, true).filter((h) => { let v = true; for (let p = h.object; p; p = p.parent) v &&= p.visible; return v; }).slice(0, 3);
    out.push([x, y, hits.map((h) => { let s = []; for (let p = h.object; p && p !== scene; p = p.parent) s.unshift(p.name || p.type); const m = Array.isArray(h.object.material) ? h.object.material[0] : h.object.material;
      return `${s.join('/')} uuid=${h.object.uuid.slice(0, 8)} nv=${h.object.geometry.attributes.position.count} d=${h.distance.toFixed(0)} mat=${m.type} col=${m.color ? m.color.getHexString() : ''} map=${m.map ? m.map.image?.width + 'x' + m.map.image?.height : ''} vc=${!!m.vertexColors}`; })]); }
  return out; }, pts);
for (const x of r) console.log(x[0], x[1], '\n  ' + x[2].join('\n  '));
await E.close();
