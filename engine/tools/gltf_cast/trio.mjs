// (engine_gltf) copy of out/dev/motion_r15/trio.mjs (the bake-off trio camera; heroes found via the r10 MotionFigures, which still run under ?gltf=v1).
// motion_r15 trio close-up: the show's frames with the camera replaced by a fixed-direction close-up on the three heroes' centroid
// (smoothed: centroid of the roots, low-passed by sampling the pelvis every frame and easing). Motion blur via ENGINE.init mblur.
// node trio.mjs --out DIR --from 81.4 --to 86.4 --fps 30 [--q "&pants=v1&walk=mix&phys=r15"] [--res 960x540] [--mblur 8 --shutter 0.33]
import puppeteer from 'puppeteer-core'; import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]); return a; }, []));
const ENG = '/home/jade/Documents/vibesong/engine'; const out = path.resolve(A.out); fs.mkdirSync(out, { recursive: true });
const [W, H] = (A.res || '960x540').split('x').map(Number); const port = 8700 + Math.floor(Math.random() * 250);
const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', `--window-size=${W},${H}`, '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu'], protocolTimeout: 1800000 });
const page = await browser.newPage(); await page.setViewport({ width: W, height: H });
page.on('pageerror', (e) => console.log('[pageerror]', e.message));
await page.goto(`http://127.0.0.1:${port}/web/index.html?fig=native&figscale=1.3&figres=2.5&cast=r10${A.q || ''}&art2d=pl`, { waitUntil: 'load' });
await page.waitForFunction(() => !!window.ENGINE);
const fps = +(A.fps || 30), from = +A.from, to = +A.to;
const mb = A.mblur ? { mblur: +A.mblur, shutter: A.shutter != null ? +A.shutter : 0.33 } : {};
await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: W, height: H, fps, from, to: to + 0.04, look: 'k08b+cs', ...mb });
// camera target: a smooth function of t (centroid of the three tracks' roots, eased over a +-0.4 s window) from the scene each call
await page.evaluate((d) => { window.__dist = d; const P = window.ENGINE.post, orig = P.render.bind(P);
  P.render = (scene, camera, target) => { const hs = []; scene.traverse((o) => { const F = o.userData?.F; const vn = F?.model?.r10?.vname || ''; if (F && /^(jade|charlie|max)/.test(vn)) { let v = true; for (let p = o; p; p = p.parent) v &&= p.visible; if (v) hs.push(F); } });
    if (hs.length < 3) return orig(scene, camera, target);
    scene.updateMatrixWorld(true); const c = camera.clone(); const tg = camera.position.clone().set(0, 0, 0);
    for (const F of hs) { const p = F.J.legs.getWorldPosition(camera.position.clone()); tg.add(p.setY(0)); } tg.multiplyScalar(1 / hs.length);
    const s = window.__sm; if (s) tg.lerp(s, 0.85); window.__sm = tg.clone(); tg.y = 34;
    const dir = camera.position.clone().set(0.42, 0.08, 0.9).normalize(); c.fov = 30; c.near = 1; c.position.copy(tg).addScaledVector(dir, +window.__dist); c.lookAt(tg); c.updateProjectionMatrix(); c.updateMatrixWorld(true);
    return orig(scene, c, target); }; }, A.dist || 210);
let k = 0; for (let f = Math.round(from * fps); f <= Math.round(to * fps); f++, k++) {
  await page.evaluate((tt) => window.ENGINE.render(tt), f / fps);
  const png = await page.evaluate(() => window.ENGINE.capture()); fs.writeFileSync(`${out}/f${String(k).padStart(4, '0')}.png`, Buffer.from(png, 'base64'));
  if (k % 30 === 0) console.log('t', (f / fps).toFixed(3));
}
await browser.close(); srv.kill(); console.log('trio done', k);
