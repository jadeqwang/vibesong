// motion_r14: dump the engine's EVALUATED hero joints (world) per sample time, no GPU draw. No engine edits.
// node dump.mjs --out x.json --from 82 --to 86.6 --rate 120 [--q "&cast=r10&pants=v1&walk=mix"] [--hero jade]
import puppeteer from 'puppeteer-core'; import fs from 'node:fs'; import { spawn } from 'node:child_process';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]); return a; }, []));
const ENG = '/home/jade/Documents/vibesong/engine'; const port = 8500 + Math.floor(Math.random() * 400);
const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu'], protocolTimeout: 1800000 });
const page = await browser.newPage(); await page.setViewport({ width: 320, height: 180 });
const logs = []; page.on('console', (m) => { const s = m.text(); if (/walk|error/i.test(s)) { logs.push(s); } }); page.on('pageerror', (e) => console.log('[pageerror]', e.message));
await page.goto(`http://127.0.0.1:${port}/web/index.html?fig=native&figscale=1.3&figres=2.5${A.q || '&cast=r10'}&art2d=pl`, { waitUntil: 'load' });
await page.waitForFunction(() => !!window.ENGINE);
const from = +A.from, to = +A.to, rate = +(A.rate || 120), hero = A.hero || 'jade';
await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: 320, height: 180, fps: 30, from, to: to + 0.04, look: 'k08b+cs' });
await page.evaluate((hero) => { const P = window.ENGINE.post; window.__hero = hero;
  P.render = (scene, camera) => { window.__last = { scene, camera }; }; }, hero);
const out = { from, to, rate, q: A.q, samples: [] };
for (let k = 0; ; k++) { const t = from + k / rate; if (t > to + 1e-9) break;
  await page.evaluate((tt) => window.ENGINE.render(tt), t);
  const s = await page.evaluate((t) => { const { scene, camera } = window.__last; let F = null;
    scene.traverse((o) => { const f = o.userData?.F; const vn = f?.model?.r10?.vname || f?.model?.vname || ''; if (f && vn.startsWith(window.__hero)) { let v = true; for (let p = o; p; p = p.parent) v &&= p.visible; if (v && !F) F = { f, o }; } });
    if (!F) { const L = []; scene.traverse((o) => { const f = o.userData?.F; if (f) { const ch = []; for (let p = o; p; p = p.parent) ch.push(p.visible ? 1 : 0); L.push([f.model?.r10?.vname, ch.join(""), f.J.legs.getWorldPosition(camera.position.clone()).toArray().map(Math.round)]); } }); return { t, none: true, L, nsc: scene.children.length }; } scene.updateMatrixWorld(true); const J = F.f.J, d = {};
    for (const [n, j] of Object.entries(J)) { if (!j?.getWorldPosition) continue; const p = j.getWorldPosition(camera.position.clone()); d[n] = [p.x, p.y, p.z].map((v) => +v.toFixed(3)); }
    let H = null; if (!window.__H) { const T = window.ENGINE.constructor; } 
    // sole points: lowest world y of each foot subtree's mesh bounding boxes (approx, cheap): ankle subtree box min
    const sole = {}; for (const sd of ['R', 'L']) { const a = J['ankle' + sd]; if (!a) continue; let mn = 1e9, mx = [0, 0, 0];
      a.traverse((o) => { if (o.isMesh) { o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox; const M = o.matrixWorld; const v = camera.position.clone();
        for (const x of [b.min.x, b.max.x]) for (const y of [b.min.y, b.max.y]) for (const z of [b.min.z, b.max.z]) { v.set(x, y, z).applyMatrix4(M); if (v.y < mn) { mn = v.y; } } } });
      sole[sd] = +mn.toFixed(3); }
    // whole-figure world bbox (top of head, lowest point)
    let top = -1e9, bot = 1e9; F.o.traverse((o) => { if (o.isMesh && o.visible) { o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox; const v = camera.position.clone();
      for (const x of [b.min.x, b.max.x]) for (const y of [b.min.y, b.max.y]) for (const z of [b.min.z, b.max.z]) { v.set(x, y, z).applyMatrix4(o.matrixWorld); top = Math.max(top, v.y); bot = Math.min(bot, v.y); } } });
    return { t, J: d, sole, top: +top.toFixed(3), bot: +bot.toFixed(3) }; }, t);
  out.samples.push(s); if (k % 100 === 0) console.log('t', t.toFixed(3));
}
out.logs = logs; fs.writeFileSync(A.out, JSON.stringify(out)); await browser.close(); srv.kill(); console.log('dump done', out.samples.length);
