// stills: show camera + trio camera (unsmoothed centroid) at given times -> one tiled sheet. node stills.mjs --out sheet.png --q "..." [--times a,b,c]
import puppeteer from 'puppeteer-core'; import fs from 'node:fs'; import { spawn, execSync } from 'node:child_process';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]); return a; }, []));
const ENG = '/home/jade/Documents/vibesong/engine'; const port = 8450 + Math.floor(Math.random() * 300);
const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', '--window-size=640,360', '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu'], protocolTimeout: 1800000 });
const page = await browser.newPage(); await page.setViewport({ width: 640, height: 360 });
page.on('pageerror', (e) => console.log('[pageerror]', e.message));
await page.goto(`http://127.0.0.1:${port}/web/index.html?fig=native&figscale=1.3&figres=2.5&cast=r10${A.q || ''}&art2d=pl`, { waitUntil: 'load' });
await page.waitForFunction(() => !!window.ENGINE);
const times = (A.times || '82.6,83.0,83.4,83.8,84.0,84.15,84.3,84.6,85.0,85.4,85.8,86.2').split(',').map(Number);
await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: 640, height: 360, fps: 30, from: 81.4, to: 86.5, look: 'k08b+cs' });
await page.evaluate(() => { const P = window.ENGINE.post, orig = P.render.bind(P);
  P.render = (scene, camera, target) => { if (!window.__trio) return orig(scene, camera, target); const hs = []; scene.traverse((o) => { const F = o.userData?.F; const vn = F?.model?.r10?.vname || ''; if (F && /^(jade|charlie|max)/.test(vn)) { let v = true; for (let p = o; p; p = p.parent) v &&= p.visible; if (v) hs.push(F); } });
    if (hs.length < 3) return orig(scene, camera, target);
    scene.updateMatrixWorld(true); const c = camera.clone(); const tg = camera.position.clone().set(0, 0, 0);
    for (const F of hs) { const p = F.J.legs.getWorldPosition(camera.position.clone()); tg.add(p.setY(0)); } tg.multiplyScalar(1 / hs.length); tg.y = 34;
    const dir = camera.position.clone().set(0.42, 0.08, 0.9).normalize(); c.fov = 30; c.near = 1; c.position.copy(tg).addScaledVector(dir, 210); c.lookAt(tg); c.updateProjectionMatrix(); c.updateMatrixWorld(true);
    return orig(scene, c, target); }; });
const tmp = fs.mkdtempSync('/home/jade/Documents/vibesong/engine/out/dev/tmp/st'); let i = 0;
for (const trio of [false, true]) for (const t of times) { await page.evaluate((v) => { window.__trio = v; }, trio);
  await page.evaluate((tt) => window.ENGINE.render(tt), t); const png = await page.evaluate(() => window.ENGINE.capture());
  fs.writeFileSync(`${tmp}/i${String(i).padStart(2, '0')}.png`, Buffer.from(png, 'base64')); i++; }
await browser.close(); srv.kill();
const n = times.length; let lab = ''; 
execSync(`ffmpeg -loglevel error -y -framerate 1 -i ${tmp}/i%02d.png -vf "drawtext=text='%{eif\\:n\\:d}':x=6:y=6:fontsize=20:fontcolor=yellow,tile=${n / 2}x4" -frames:v 1 ${A.out}`);
fs.writeFileSync(A.out + '.times.txt', times.join(' ')); console.log('stills done', i);
