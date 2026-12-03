// drop_r5's per-frame world culls (hidden in scene.update, restored after the render, so invisible to the export's snapshot):
// snapshot effective visibility + zero-scaled InstancedMesh instances INSIDE post.render (culls active) and again after the frame.
// node dump_culls.mjs <out.json> [t,t,..]     -> { frames: [{t, hidden: [uuid], vox: {uuid: [instance idx]}}] }
import { openEngine } from './eng_page.mjs'; import fs from 'node:fs';
const OUT = process.argv[2]; const ts = (process.argv[3] || '86.4,86.6,86.8,87.5,88.0').split(',').map(Number);
const E = await openEngine({ from: Math.min(86.385, ...ts) - 0.01, to: Math.max(88.05, ...ts) + 0.01 });   // (a2) window follows the times asked
await E.page.evaluate(() => { const P = window.ENGINE.post; const orig = P.__o2 ||= P.render.bind(P);
  const snap = (scene) => { const vis = {}, vox = {}; scene.updateMatrixWorld(true);
    scene.traverse((o) => { if (!o.isMesh) return; let v = true; for (let p = o; p; p = p.parent) v &&= p.visible; vis[o.uuid] = v;
      if (o.isInstancedMesh && o.count >= 2000) { const z = []; const a = o.instanceMatrix.array; for (let i = 0; i < o.count; i++) { const b = i * 16; if (a[b] === 0 && a[b + 5] === 0 && a[b + 10] === 0) z.push(i); } vox[o.uuid] = z; } });
    return { vis, vox }; };
  window.__snapIn = null; P.render = (scene, camera, target) => { if (!window.__snapIn && camera.isPerspectiveCamera) window.__snapIn = snap(scene); window.__lastScene2 = scene; return orig(scene, camera, target); };
  window.__snapFn = snap; });
const res = { frames: [] };
for (const t of ts) {
  await E.page.evaluate(() => { window.__snapIn = null; });
  await E.page.evaluate((tt) => window.ENGINE.render(tt), t);
  const r = await E.page.evaluate(() => { const a = window.__snapIn; if (!a) return { hidden: null, vox: {} }; const b = window.__snapFn(window.__lastScene2); const hidden = [], vox = {};   // (a2) hidden null = no 3D pass (dance insert)
    for (const [u, v] of Object.entries(a.vis)) if (!v && b.vis[u]) hidden.push(u);
    for (const [u, z] of Object.entries(a.vox)) { const z0 = new Set(b.vox[u] || []); const d = z.filter((i) => !z0.has(i)); if (d.length) vox[u] = d; }
    return { hidden, vox }; });
  res.frames.push({ t, ...r }); console.log('t', t, 'hidden', r.hidden?.length, 'vox', Object.entries(r.vox).map(([u, z]) => z.length).join(','));
}
fs.writeFileSync(OUT, JSON.stringify(res)); await E.close();
