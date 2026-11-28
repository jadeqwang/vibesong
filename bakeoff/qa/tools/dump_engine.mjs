// bakeoff QA: raw engine dump for bakeoff-pose-v1 conversion (tools/convert_engine.py). No engine edits; GPU draw stubbed.
// Per 120 Hz sample: matrixWorld of every figure joint (F.J) + the guitar frame for jade / max / charlie (first visible figure per hero).
// Per 30 fps frame additionally: mesh matrixWorld + visibility of every r10 part mesh, skinned-mesh (pants) surface points in world,
// show camera (scene camera) and the trio close-up camera of engine/out/dev/motion_r15/trio.mjs. The trio camera's smoothing state
// (__sm lerp 0.85 per post.render call with >= 3 heroes) is replayed with the call sequence of ENGINE._renderMB for --mblur N --shutter S
// (probe t, t -/+ step, N subs, final t), i.e. the camera the trio_*.mp4 clips were rendered with (default N 8, S 0.33; --mblur 0 = plain).
// node dump_engine.mjs --out raw.json --q "&cast=r10&pants=v1&walk=mix" [--from 81.4 --to 86.6 --rate 120 --fps 30 --mblur 8 --shutter 0.33 --npts 3000]
import { createRequire } from 'node:module'; import fs from 'node:fs'; import zlib from 'node:zlib'; import { spawn } from 'node:child_process';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]); return a; }, []));
const ENG = '/home/jade/Documents/vibesong/engine'; const puppeteer = createRequire(ENG + '/package.json')('puppeteer-core'); const port = 8900 + Math.floor(Math.random() * 300);
const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu'], protocolTimeout: 3600000 });
const page = await browser.newPage(); await page.setViewport({ width: 320, height: 180 });
const logs = []; page.on('console', (m) => { const s = m.text(); if (/walk|error|cast r10|phys/i.test(s)) logs.push(s); }); page.on('pageerror', (e) => console.log('[pageerror]', e.message));
const q = A.q || '&cast=r10';
await page.goto(`http://127.0.0.1:${port}/web/index.html?fig=native&figscale=1.3&figres=2.5${q}&art2d=pl`, { waitUntil: 'load' });
await page.waitForFunction(() => !!window.ENGINE);
const from = +(A.from ?? 81.4), to = +(A.to ?? 86.6), rate = +(A.rate || 120), fps = +(A.fps || 30), sub = Math.round(rate / fps);
const MB = +(A.mblur ?? 8), SH = +(A.shutter ?? 0.33), NPTS = +(A.npts || 3000);
await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: 320, height: 180, fps, from, to: to + 0.04, look: 'k08b+cs' });
// post.render stub: remember scene/camera; when __trioOn, replay trio.mjs's camera update (same code) and keep the last trio camera
await page.evaluate((dist) => { const P = window.ENGINE.post; window.__trioOn = false; window.__dist = dist;
  P.render = (scene, camera) => { window.__last = { scene, camera }; if (!window.__trioOn) return;
    const hs = []; scene.traverse((o) => { const F = o.userData?.F; const vn = F?.model?.r10?.vname || ''; if (F && /^(jade|charlie|max)/.test(vn)) { let v = true; for (let p = o; p; p = p.parent) v &&= p.visible; if (v) hs.push(F); } });
    if (hs.length < 3) { window.__trio = { show: true, cam: camera }; return; }
    scene.updateMatrixWorld(true); const c = camera.clone(); const tg = camera.position.clone().set(0, 0, 0);
    for (const F of hs) { const p = F.J.legs.getWorldPosition(camera.position.clone()); tg.add(p.setY(0)); } tg.multiplyScalar(1 / hs.length);
    const s = window.__sm; if (s) tg.lerp(s, 0.85); window.__sm = tg.clone(); tg.y = 34;
    const dir = camera.position.clone().set(0.42, 0.08, 0.9).normalize(); c.fov = 30; c.near = 1; c.position.copy(tg).addScaledVector(dir, +window.__dist); c.lookAt(tg); c.updateProjectionMatrix(); c.updateMatrixWorld(true);
    window.__trio = { show: false, cam: c, tg: tg.toArray() }; }; }, +(A.dist || 210));

// one in-page extraction: full = also meshes + cameras (+ static part data the first time a figure variant is seen)
const grab = (t, full) => page.evaluate((t, full, NPTS) => {
  const { scene, camera } = window.__last; scene.updateMatrixWorld(true); const V = () => camera.position.clone();
  const r4 = (a) => Array.from(a, (v) => +v.toPrecision(7));
  const vis = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
  const H = {}; scene.traverse((o) => { const F = o.userData?.F; const vn = F?.model?.r10?.vname || ''; const m = /^(jade|charlie|max)/.exec(vn);
    if (F && m && !H[m[1]] && vis(o)) H[m[1]] = { F, o, vn }; });
  const out = { t, h: {} }; window.__static ||= {};
  for (const [hero, { F, o, vn }] of Object.entries(H)) {
    const e = { vn, J: {}, rootScale: o.getWorldScale(V()).x };
    const jname = new Map(); for (const [n, j] of Object.entries(F.J)) if (j?.isObject3D) { jname.set(j, n); e.J[n] = r4(j.matrixWorld.elements); }
    const g = F.items?.guitar; if (g) { const fr = g.children.find((c) => c.isMesh && !c.name); const gm = g.children.find((c) => c.name === 'r10_guitar');
      e.gtr = { frame: r4(fr.matrixWorld.elements), mesh: r4(gm.matrixWorld.elements), vis: vis(gm), u: F.model.u * (g.userData.gk || 1), g47: g.userData.g47 }; }
    if (full) {
      const meshes = []; o.traverse((m) => { if (m.isMesh && m.name.startsWith('r10_') && m.geometry?.attributes?.position?.count) meshes.push(m); });
      if (!window.__static[vn]) {   // static: subsampled quad centres (local), colour, owner joint; skinned: vertex ids
        const tot = meshes.reduce((a, m) => a + m.geometry.attributes.position.count / 4, 0); const S = { parts: {} };
        for (const m of meshes) { const P = m.geometry.attributes.position, C = m.geometry.attributes.color, nf = P.count / 4;
          let n = Math.max(m.name === 'r10_guitar' ? 1500 : 40, Math.round(NPTS * nf / tot)); if (/hand/.test(m.name)) n = Math.max(n, 150); n = Math.min(n, nf);
          const ids = []; for (let k = 0; k < n; k++) ids.push(Math.floor((k + 0.5) * nf / n));
          const loc = [], col = []; for (const f of ids) { let x = 0, y = 0, z = 0, r = 0, gg = 0, b = 0; for (let v = f * 4; v < f * 4 + 4; v++) { x += P.getX(v); y += P.getY(v); z += P.getZ(v); r += C.getX(v); gg += C.getY(v); b += C.getZ(v); }
            loc.push(+(x / 4).toFixed(4), +(y / 4).toFixed(4), +(z / 4).toFixed(4)); col.push(Math.round(r * 63.75), Math.round(gg * 63.75), Math.round(b * 63.75)); }
          const owner = m.isSkinnedMesh ? null : (jname.get(m.parent) || (m.parent === g ? 'guitar' : m.parent?.name));
          const part = { owner, skinned: !!m.isSkinnedMesh, faces: ids, loc, col };
          if (m.isSkinnedMesh) { const SI = m.geometry.attributes.skinIndex, SW = m.geometry.attributes.skinWeight, bones = m.skeleton.bones.map((b) => jname.get(b) || b.name);
            part.owners = ids.map((f) => { const acc = {}; for (let v = f * 4; v < f * 4 + 4; v++) for (let k = 0; k < 4; k++) { const b = bones[SI.getComponent(v, k)]; acc[b] = (acc[b] || 0) + SW.getComponent(v, k); }
              return Object.entries(acc).sort((a, b) => b[1] - a[1])[0][0]; }); }
          S.parts[m.name + '#' + meshes.indexOf(m)] = part; }
        window.__static[vn] = S; out.static = out.static || {}; out.static[vn] = S;
      }
      const S = window.__static[vn]; e.M = {};
      for (const m of meshes) { const key = m.name + '#' + meshes.indexOf(m), p = S.parts[key]; if (!p) continue;
        const rec = { vis: vis(m), mw: r4(m.matrixWorld.elements) };
        if (p.skinned && rec.vis) { const w = []; const v = V(), a = V(); for (const f of p.faces) { a.set(0, 0, 0); for (let i = f * 4; i < f * 4 + 4; i++) { m.getVertexPosition(i, v); a.add(v); } a.multiplyScalar(0.25).applyMatrix4(m.matrixWorld); w.push(+a.x.toFixed(3), +a.y.toFixed(3), +a.z.toFixed(3)); } rec.world = w; }
        e.M[key] = rec; }
    }
    out.h[hero] = e;
  }
  if (full) { const cam = (c) => ({ pos: r4(c.position.toArray()), quat: r4(c.quaternion.toArray()), mw: r4(c.matrixWorld.elements), fov: c.fov, aspect: c.aspect, near: c.near, far: c.far, zoom: c.zoom });
    camera.updateMatrixWorld(true); out.cam = { show: cam(camera) }; const T = window.__trio; if (T) out.cam.trio = { ...cam(T.cam), show_fallback: T.show, tg: T.tg }; }
  return out; }, t, full, NPTS);

const keyAt = (tt) => page.evaluate((tt) => { const R = window.ENGINE.runner; return R.entries.map((e, i) => (e.inst && tt >= e.t0 - 1e-9 && tt < e.t1) ? i : '').join(','); }, tt);
const out = { from, to, rate, fps, q, mblur: MB, shutter: SH, dist: +(A.dist || 210), samples: [], frames: [], static: {} };
const t0w = Date.now(); const f0 = Math.round(from * fps), f1 = Math.round(to * fps);
for (let f = f0; f <= f1; f++) { const t = f / fps;
  // trio camera: replay the mblur call sequence (state carried in window.__sm), the final call at t is the frame's camera
  if (MB > 1) { const dt = SH / fps, step = dt / MB, k0 = await keyAt(t); const seq = [t]; for (const tp of [t - step, t + step]) if (await keyAt(tp) === k0) seq.push(tp);
    for (let i = 0; i < MB; i++) { const ti = t + (i / MB) * dt; if (await keyAt(ti) === k0) seq.push(ti); }
    await page.evaluate(() => { window.__trioOn = true; }); for (const ti of seq) await page.evaluate((tt) => window.ENGINE.render(tt), ti); }
  await page.evaluate(() => { window.__trioOn = true; }); await page.evaluate((tt) => window.ENGINE.render(tt), t); await page.evaluate(() => { window.__trioOn = false; });
  const fr = await grab(t, true); if (fr.static) { Object.assign(out.static, fr.static); delete fr.static; }
  out.frames.push({ t, cam: fr.cam, h: Object.fromEntries(Object.entries(fr.h).map(([k, e]) => [k, { vn: e.vn, M: e.M }])) });
  out.samples.push({ t, h: Object.fromEntries(Object.entries(fr.h).map(([k, e]) => [k, { vn: e.vn, J: e.J, gtr: e.gtr, rs: e.rootScale }])) });
  if (f === f1) break;
  for (let k = 1; k < sub; k++) { const ts = (f * sub + k) / rate; await page.evaluate((tt) => window.ENGINE.render(tt), ts); const s = await grab(ts, false);
    out.samples.push({ t: ts, h: Object.fromEntries(Object.entries(s.h).map(([kk, e]) => [kk, { vn: e.vn, J: e.J, gtr: e.gtr, rs: e.rootScale }])) }); }
  if ((f - f0) % 15 === 0) console.log('t', t.toFixed(3), ((Date.now() - t0w) / 1000).toFixed(0) + 's');
}
out.logs = logs; const js = JSON.stringify(out);
fs.writeFileSync(A.out, A.out.endsWith('.gz') ? zlib.gzipSync(js) : js); await browser.close(); srv.kill(); console.log('dump done', out.samples.length, out.frames.length, ((Date.now() - t0w) / 1000).toFixed(0) + 's');
