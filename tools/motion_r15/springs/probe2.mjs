// motion_r15 springs probe: close-up of one hero's head / legs / guitar, hero-relative camera; dumps spring angles (globalThis.__r15dbg)
// node probe2.mjs --out DIR --times a,b --q "&pants=v1&walk=mix&phys=r15" --hero jade|max|charlie --views head:side,head:back,legs:pz --res 640x640
import puppeteer from 'puppeteer-core'; import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]); return a; }, []));
const ENG = '/home/jade/Documents/vibesong/engine'; const out = path.resolve(A.out); fs.mkdirSync(out, { recursive: true });
const [W, H] = (A.res || '640x640').split('x').map(Number); const port = 8190 + Math.floor(Math.random() * 300);
const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', `--window-size=${W},${H}`, '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu'], protocolTimeout: 900000 });
const page = await browser.newPage(); await page.setViewport({ width: W, height: H });
page.on('console', (m) => { if (/phys r15|error/i.test(m.text())) console.log('[page]', m.text()); }); page.on('pageerror', (e) => console.log('[pageerror]', e.message));
await page.goto(`http://127.0.0.1:${port}/web/index.html?fig=native&figscale=1.3&figres=2.5&cast=r10${A.q || ''}&art2d=pl`, { waitUntil: 'load' });
await page.waitForFunction(() => !!window.ENGINE);
const times = A.times.split(',').map(Number);
await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: W, height: H, fps: 30, from: Math.min(...times), to: Math.max(...times) + 0.04, look: 'k08b+cs' });
await page.evaluate((h, hd, f) => { window.__hero = h; window.__hd = hd; globalThis.__r15dbg = {}; if (f) globalThis.__r15force = { axis: f.slice(0, 3), ang: f[3] }; }, A.hero || 'jade', A.hd || 70, A.force ? A.force.split(',').map(Number) : null);
await page.evaluate(() => { const P = window.ENGINE.post, orig = P.render.bind(P);
  P.render = (scene, camera, target) => { if (!window.__view) return orig(scene, camera, target);
    let F = null; scene.traverse((o) => { const f = o.userData?.F; if (f?.model?.r10?.vname?.startsWith(window.__hero)) { let v = true; for (let p = o; p; p = p.parent) v &&= p.visible; if (v) F = f; } });
    if (!F) return orig(scene, camera, target);
    const J = F.J; scene.updateMatrixWorld(true); const c = camera.clone(); const V = () => camera.position.clone(); const wp = (j) => J[j].getWorldPosition(V());
    const [what, dirn] = window.__view.split(':');
    let tg, dist; if (what === 'head') { tg = wp('head'); tg.y += 6; dist = +(window.__hd || 70); } else if (what === 'legs') { tg = wp('kneeR').add(wp('kneeL')).multiplyScalar(0.5); tg.y -= 6; dist = 110; } else if (what === 'gtr') { tg = wp('chest'); dist = 120; } else { tg = wp('legs'); tg.y += 10; dist = 210; }
    const q = J.legs.getWorldQuaternion(c.quaternion.clone()); const fwd = V().set(1, 0, 0).applyQuaternion(q); fwd.y = 0; fwd.normalize(); const right = V().set(0, 0, 1).applyQuaternion(q); right.y = 0; right.normalize();
    let dir; if (dirn === 'side') dir = right; else if (dirn === 'back') dir = fwd.clone().negate().add(right.clone().multiplyScalar(0.8)).normalize(); else if (dirn === 'front') dir = fwd.clone().add(right.clone().multiplyScalar(0.5)).normalize(); else if (dirn === 'nz') dir = V().set(-0.45, 0, -0.89); else if (dirn === 'nx') dir = V().set(-1, 0, 0.2).normalize(); else dir = V().set(0.45, 0, 0.89);
    c.fov = 30; c.near = 1; c.position.copy(tg).addScaledVector(dir, dist); c.position.y = tg.y + (what === 'head' ? 8 : 10); c.lookAt(tg); c.updateProjectionMatrix(); c.updateMatrixWorld(true);
    return orig(scene, c, target); }; });
const views = (A.views || 'head:side').split(','); const dump = {};
let ii = 0; for (const t of times) { ii++; for (const v of views) {
  await page.evaluate((vv) => { window.__view = vv; }, v); await page.evaluate((tt) => window.ENGINE.render(tt), t);
  const png = await page.evaluate(() => window.ENGINE.capture()); fs.writeFileSync(`${out}/${v.replace(":", "_")}_${t.toFixed(3)}${A.idx ? "_" + ii : ""}.png`, Buffer.from(png, 'base64')); }
  dump[t.toFixed(3)] = await page.evaluate(() => JSON.parse(JSON.stringify(globalThis.__r15dbg || {})));
}
fs.writeFileSync(`${out}/springs.json`, JSON.stringify(dump, null, 0)); await browser.close(); srv.kill(); console.log('probe done', times.length * views.length);
