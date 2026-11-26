// motion_r15b formation check: per frame (30 fps, sequential like trio.mjs), each hero's joints projected by the SHOW camera and by the
// trio close-up camera -> screen x interval (px at 960 wide, padded) ; pairwise gaps; world pelvis distance. No GPU draw.
// node sep.mjs --out x.json --q "&pants=v1&walk=mix&phys=r15" [--from 81.4 --to 86.4]
import puppeteer from 'puppeteer-core'; import fs from 'node:fs'; import { spawn } from 'node:child_process';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]); return a; }, []));
const ENG = '/home/jade/Documents/vibesong/engine'; const port = 8100 + Math.floor(Math.random() * 300);
const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu'], protocolTimeout: 1800000 });
const page = await browser.newPage(); await page.setViewport({ width: 960, height: 540 });
const logs = []; page.on('console', (m) => { const s = m.text(); if (/walk mix|error/i.test(s)) logs.push(s); }); page.on('pageerror', (e) => console.log('[pageerror]', e.message));
await page.goto(`http://127.0.0.1:${port}/web/index.html?fig=native&figscale=1.3&figres=2.5&cast=r10${A.q || ''}&art2d=pl`, { waitUntil: 'load' });
await page.waitForFunction(() => !!window.ENGINE);
const fps = 30, from = +(A.from || 81.4), to = +(A.to || 86.4);
await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: 960, height: 540, fps, from, to: to + 0.04, look: 'k08b+cs' });
await page.evaluate(() => { window.ENGINE.post.render = (scene, camera) => { window.__last = { scene, camera }; }; });
const out = { q: A.q, samples: [] };
for (let f = Math.round(from * fps); f <= Math.round(to * fps); f++) { const t = f / fps;
  await page.evaluate((tt) => window.ENGINE.render(tt), t);
  const s = await page.evaluate((t) => { const { scene, camera } = window.__last; const hs = {};
    scene.traverse((o) => { const F = o.userData?.F; const vn = F?.model?.r10?.vname || ''; const m = /^(jade|charlie|max)/.exec(vn); if (F && m) { let v = true; for (let p = o; p; p = p.parent) v &&= p.visible; if (v && !hs[m[1]]) hs[m[1]] = F; } });
    scene.updateMatrixWorld(true); const V = () => camera.position.clone();
    // trio camera (as trio.mjs)
    const c = camera.clone(); const tg = V().set(0, 0, 0); const L = Object.values(hs);
    for (const F of L) tg.add(F.J.legs.getWorldPosition(V()).setY(0)); tg.multiplyScalar(1 / L.length);
    if (L.length < 3) return { t, h: {} }; if (window.__sm) tg.lerp(window.__sm, 0.85); window.__sm = tg.clone(); tg.y = 34;
    const dir = V().set(0.42, 0.08, 0.9).normalize(); c.fov = 30; c.near = 1; c.position.copy(tg).addScaledVector(dir, 210); c.lookAt(tg); c.aspect = 960 / 540; c.updateProjectionMatrix(); c.updateMatrixWorld(true);
    const r = { t, h: {}, VP: camera.projectionMatrix.clone().multiply(camera.matrixWorldInverse).elements.map((v) => +v.toPrecision(7)), cp: camera.position.toArray().map((v) => +v.toFixed(2)) };
    for (const [n, F] of Object.entries(hs)) { const P = []; for (const [k, j] of Object.entries(F.J)) { if (!j?.getWorldPosition || /^(item|gtr|guitar)/i.test(k)) continue; P.push([k, j.getWorldPosition(V())]); }
      const pel = F.J.legs.getWorldPosition(V()); const e = { pel: [pel.x, pel.y, pel.z].map((v) => +v.toFixed(2)) };
      for (const [cn, cam] of [['show', camera], ['trio', c]]) { let lo = 1e9, hi = -1e9, tlo = 1e9, thi = -1e9, d = 0;
        for (const [k, p] of P) { const q = p.clone().project(cam); const x = (q.x + 1) * 480; lo = Math.min(lo, x); hi = Math.max(hi, x);
          if (/^(chest|body|shoulder|hip|legs|head|neck)/.test(k)) { tlo = Math.min(tlo, x); thi = Math.max(thi, x); } }
        const pc = pel.clone().applyMatrix4(cam.matrixWorldInverse); d = -pc.z;
        // px per world unit at the hero's depth
        const ppu = 270 / (d * Math.tan(cam.fov * Math.PI / 360));
        e[cn] = { lo: +lo.toFixed(1), hi: +hi.toFixed(1), tlo: +tlo.toFixed(1), thi: +thi.toFixed(1), d: +d.toFixed(1), ppu: +ppu.toFixed(3), fov: cam.fov }; }
      r.h[n] = e; }
    return r; }, t);
  out.samples.push(s); if (f % 30 === 0) console.log('t', t.toFixed(2));
}
out.logs = logs; fs.writeFileSync(A.out, JSON.stringify(out)); await browser.close(); srv.kill(); console.log('sep done', out.samples.length);
