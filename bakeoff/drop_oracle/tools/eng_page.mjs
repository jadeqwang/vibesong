// shared: open the engine page exactly like tools/gltf_cast/render.sh (v7: --gltf v7, look k08b+cs, show main) and hook post.render
// so the last (scene, camera) of a frame can be inspected. Usage: const E = await openEngine({W,H,from,to,mblur}); ... await E.close()
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process';
const ENG = '/home/jade/Documents/vibesong/engine';
const require = createRequire(ENG + '/package.json'); const puppeteer = require('puppeteer-core');
export async function openEngine({ W = 960, H = 540, from = 81.4, to = 86.4, mblur = 0, shutter = 0.33, gltf = 'v7', fps = 30 } = {}) {
  const port = 9000 + Math.floor(Math.random() * 400);
  const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
  const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', `--window-size=${W},${H}`, '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu', '--disable-gpu-watchdog'], protocolTimeout: 1800000 });
  const page = await browser.newPage(); await page.setViewport({ width: W, height: H });
  page.on('pageerror', (e) => console.log('[pageerror]', e.message));
  page.on('console', (m) => { if (['error'].includes(m.type())) console.log('[page]', m.text()); });
  const q = `fig=native&figscale=1.3&figres=2.5&cast=r10&pants=v1&walk=mix&phys=r15&gltf=${gltf}&art2d=pl`;
  await page.goto(`http://127.0.0.1:${port}/web/index.html?${q}`, { waitUntil: 'load' });
  await page.waitForFunction(() => !!window.ENGINE);
  const mb = mblur ? { mblur, shutter } : {};
  await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: W, height: H, fps, from, to: to + 0.04, look: 'k08b+cs', ...mb });
  await page.evaluate(() => { const P = window.ENGINE.post, orig = P.render.bind(P); window.__calls = [];
    P.render = (scene, camera, target) => { window.__calls.push({ scene, camera }); return orig(scene, camera, target); }; });
  return { page, browser, async close() { await browser.close(); srv.kill(); } };
}
