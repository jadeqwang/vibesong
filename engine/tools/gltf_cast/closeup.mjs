// engine_gltf: close-up stills of a glTF hero (?gltf=v1) — camera replaced by one aimed at a bone of that hero from a fixed direction.
// node closeup.mjs --out DIR --t 83.0,84.3 --hero jade --bone Head [--dist 40 (engine u) --dir 0.42,0.08,0.9 --fov 30 --res 960x540 --q "..."]
// --dir is in the hero's own frame when --local 1 (x = her left, z = her forward), else world. Writes DIR/<hero>_<bone>_<t>.png
// (fret_hold) --gdir x,y,z: direction in the hero's GUITAR frame (+X headstock, +Y bass, +Z top), aimed at the fretting hand on the neck; --gup 1: up = neck axis
import puppeteer from 'puppeteer-core'; import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]); return a; }, []));
const ENG = '/home/jade/Documents/vibesong/engine'; const out = path.resolve(A.out); fs.mkdirSync(out, { recursive: true });
const [W, H] = (A.res || '960x540').split('x').map(Number); const port = 9700 + Math.floor(Math.random() * 250);
const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', `--window-size=${W},${H}`, '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu'], protocolTimeout: 1800000 });
const page = await browser.newPage(); await page.setViewport({ width: W, height: H }); page.on('pageerror', (e) => console.log('[pageerror]', e.message));
const q = A.q ?? '&cast=r10&pants=v1&walk=mix&phys=r15&gltf=v1';
await page.goto(`http://127.0.0.1:${port}/web/index.html?fig=native&figscale=1.3&figres=2.5${q}&art2d=pl`, { waitUntil: 'load' });
await page.waitForFunction(() => !!window.ENGINE);
const ts = String(A.t).split(',').map(Number);
await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: W, height: H, fps: 30, from: Math.min(...ts), to: Math.max(...ts) + 0.04, look: 'k08b+cs' });
await page.evaluate((o) => { const P = window.ENGINE.post, orig = P.render.bind(P);
  P.render = (scene, camera, target) => { let GH = null, F = null; scene.traverse((x) => { if (x.userData?.GH?.id === o.hero) GH = x.userData.GH; });
    scene.updateMatrixWorld(true); const c = camera.clone(); const tg = camera.position.clone();
    if (GH && GH.outer.visible) { (GH.B[o.bone] || GH.B.Hips).getWorldPosition(tg); }
    else { scene.traverse((x) => { const f = x.userData?.F; if (f && (f.model?.r10?.vname || '').startsWith(o.hero) && x.visible) F = f; }); if (!F) return orig(scene, camera, target);
      const j = { Head: 'head', Hips: 'body', Spine2: 'chest', RightHand: 'handR', LeftHand: 'handL', LeftUpLeg: 'hipL', RightUpLeg: 'hipR' }[o.bone] || 'body'; F.J[j].getWorldPosition(tg); }
    const d = camera.position.clone().set(...o.dir).normalize();
    if (o.local && GH) { const q = GH.model.getWorldQuaternion(camera.quaternion.clone()); d.applyQuaternion(q); }
    let upv = null;
    if (o.gdir && GH && GH.guitar) {   // (fret_hold) --gdir x,y,z: direction in the GUITAR frame, aim = 0.4 hand + 0.6 neck point at the fret-hold x (= Godot fret cam)
      const G = GH.guitar.matrixWorld; const gq = GH.guitar.getWorldQuaternion(camera.quaternion.clone());
      const nx = GH.fret ? GH.fret.P.cam_x : (GH.gpts.grip_neck ? GH.gpts.grip_neck.position.x : 0.4);
      const np = camera.position.clone().set(nx, 0, 0.03).applyMatrix4(G); tg.lerp(np, 0.6);
      d.set(...o.gdir).applyQuaternion(gq).normalize(); if (o.gup) upv = camera.up.clone().set(1, 0, 0).applyQuaternion(gq); }
    c.fov = o.fov; c.near = 0.5; c.position.copy(tg).addScaledVector(d, o.dist); if (upv) c.up.copy(upv); c.lookAt(tg); c.updateProjectionMatrix(); c.updateMatrixWorld(true);
    return orig(scene, c, target); }; }, { hero: A.hero || 'jade', bone: A.bone || 'Head', dist: +(A.dist || 40), dir: (A.dir || '0.42,0.08,0.9').split(',').map(Number), fov: +(A.fov || 30), local: A.local === '1', gdir: A.gdir ? A.gdir.split(',').map(Number) : null, gup: A.gup === '1' });
for (const t of ts) { await page.evaluate((tt) => window.ENGINE.render(tt), t); const png = await page.evaluate(() => window.ENGINE.capture());
  fs.writeFileSync(`${out}/${A.tag ? A.tag + '_' : ''}${A.hero || 'jade'}_${A.bone || 'Head'}_${t.toFixed(3)}.png`, Buffer.from(png, 'base64')); }
await browser.close(); srv.kill(); console.log('closeups', ts.length, '->', out);
