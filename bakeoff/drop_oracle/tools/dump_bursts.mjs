// Burst particle InstancedMeshes (props.js Burst: closed form in t, count/matrices rewritten every frame) at every motion-blur
// sub-frame time of the reference (t + i/8 * 0.33/30) -> world/bursts.json { uuids: [...], path, t: [...], s: [[count, mats(16*count), cols(3*count)] per uuid] }
import { openEngine } from './eng_page.mjs'; import fs from 'node:fs';
const OUT = process.argv[2]; const fps = 30, from = +(process.env.FROM || 81.4), to = +(process.env.TO || 86.367);   // (drop_oracle) FROM / TO env
const E = await openEngine({ from, to: to + 0.05 });
const times = []; for (let f = Math.round(from * fps); f <= Math.round(to * fps); f++) for (let i = 0; i < 8; i++) times.push(f / fps + i / 8 * 0.33 / fps);
const res = { t: times, s: [] };
for (const [k, t] of times.entries()) {
  await E.page.evaluate((tt) => { window.__calls = []; return window.ENGINE.render(tt); }, t);
  const r = await E.page.evaluate(() => { const C = window.__calls; if (!C.length) return null; const { scene } = C[C.length - 1]; const out = [];   // (a2) null = no 3D pass (dance video insert)
    scene.traverse((o) => { if (o.isInstancedMesh && typeof o.run === 'function') { let v = true; for (let p = o; p; p = p.parent) v &&= p.visible; o.updateMatrixWorld();
      out.push({ uuid: o.uuid, v: v ? 1 : 0, n: o.count, w: o.matrixWorld.elements.slice(), m: Array.from(o.instanceMatrix.array.slice(0, o.count * 16)).map((x) => Math.round(x * 1000) / 1000), c: o.instanceColor ? Array.from(o.instanceColor.array.slice(0, o.count * 3)).map((x) => Math.round(x * 1000) / 1000) : null,
        em: o.material.emissive ? o.material.emissive.toArray() : null, ei: o.material.emissiveIntensity, col: o.material.color.toArray() }); } }); return out; });
  res.s.push(r ?? res.s[res.s.length - 1] ?? []); if (k % 80 === 0 && r) console.log('t', t.toFixed(3), r.map((x) => x.n).join(','));
}
fs.writeFileSync(OUT, JSON.stringify(res)); await E.close(); console.log('bursts done');
