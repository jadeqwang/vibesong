// engine_gltf QA: bakeoff-pose-v1 dump of the glTF cast as the ENGINE evaluates it (?gltf=v1). Mirrors bakeoff/godot/scripts/dumper.gd:
// joints = every bone except fingers (HandMiddle1 kept) incl. Spring_*, 120 Hz; surface = fixed random skinned-vertex subset (~3500 per hero,
// >= 150 per hand, dominant-bone labels, sRGB albedo colours) every `surf` samples, CPU-skinned (SkinnedMesh.getVertexPosition); guitars as
// props with their empties + guitar-frame points. World frame = engine world / engine_units_per_m (= bakeoff scene_82_86.json frame).
// GPU draw stubbed (post.render no-op). node dump_gltf.mjs --out file.pose.json.gz [--q "&cast=r10&pants=v1&walk=mix&phys=r15&gltf=v1"]
//   [--from 81.4 --to 86.38 --rate 120 --surf 4 --config engine_gltf]
import { createRequire } from 'node:module'; import fs from 'node:fs'; import zlib from 'node:zlib'; import { spawn } from 'node:child_process';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]); return a; }, []));
const ENG = '/home/jade/Documents/vibesong/engine'; const puppeteer = createRequire(ENG + '/package.json')('puppeteer-core'); const port = 9300 + Math.floor(Math.random() * 300);
const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu'], protocolTimeout: 3600000 });
const page = await browser.newPage(); await page.setViewport({ width: 320, height: 180 });
page.on('console', (m) => { const s = m.text(); if (/gltf|error/i.test(s)) console.log('[page]', s); }); page.on('pageerror', (e) => console.log('[pageerror]', e.message));
const q = A.q || '&cast=r10&pants=v1&walk=mix&phys=r15&gltf=v1';
await page.goto(`http://127.0.0.1:${port}/web/index.html?fig=native&figscale=1.3&figres=2.5${q}&art2d=pl`, { waitUntil: 'load' });
await page.waitForFunction(() => !!window.ENGINE);
const from = +(A.from ?? 81.4), to = +(A.to ?? 86.38), rate = +(A.rate || 120), SE = +(A.surf || 4);
await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: 320, height: 180, fps: 30, from, to: to + 0.04, look: 'k08b+cs' });
await page.evaluate(() => { const P = window.ENGINE.post; P.render = (scene, camera) => { window.__last = { scene, camera }; }; });
await page.evaluate((t) => window.ENGINE.render(t), 84.0);


const outD = []; for (let k = 0; k <= +(A.n || 30); k++) { const t = from + k / 30; await page.evaluate((tt) => window.ENGINE.render(tt), t);
  outD.push(await page.evaluate((t) => { const { scene } = window.__last; let H = null; scene.traverse((o) => { if (o.userData?.GH?.id === (window.__HID || 'max')) H = o.userData.GH; }); return { t, d: H.strapDbg }; }, t)); }
fs.writeFileSync(A.out, JSON.stringify(outD)); await browser.close(); srv.kill(); console.log('dbg done');
