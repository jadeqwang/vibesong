// act3 smooth cast (engine/checkpoints/smooth_cast_act3.md): dump the engine's EVALUATED voxel hero skeletons (r10 MotionFigures / Actors,
// every motion layer baked in) for retargeting onto the glTF cast. No engine edits; post.render stubbed (no GPU draw).
// Per sample (default 120 Hz): for each hero (jade / charlie / max; first VISIBLE figure per hero, so charlie <-> charlieNH swaps follow),
// matrixWorld of every F.J joint + the guitar holder. Static per figure variant: rest pivots (F.rig.piv, figure-root space, design units),
// foot heel/toe (ankle space), root world scale.
// node dump_skel.mjs --out skel.json --from 86.385 --to 88.05 [--rate 120] [--q "&cast=r10&pants=v1&walk=mix&phys=r15"]
import { createRequire } from 'node:module'; import fs from 'node:fs'; import { spawn } from 'node:child_process';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]); return a; }, []));
const ENG = '/home/jade/Documents/vibesong/engine'; const puppeteer = createRequire(ENG + '/package.json')('puppeteer-core'); const port = 8500 + Math.floor(Math.random() * 300);
const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu'], protocolTimeout: 3600000 });
const page = await browser.newPage(); await page.setViewport({ width: 320, height: 180 });
const logs = []; page.on('console', (m) => { const s = m.text(); if (/talos|warning|error/i.test(s)) logs.push(s); }); page.on('pageerror', (e) => console.log('[pageerror]', e.message));
const q = A.q || '&cast=r10&pants=v1&walk=mix&phys=r15';
await page.goto(`http://127.0.0.1:${port}/web/index.html?fig=native&figscale=1.3&figres=2.5${q}&gltf=v7&art2d=pl`, { waitUntil: 'load' });
await page.waitForFunction(() => !!window.ENGINE);
const from = +(A.from ?? 86.385), to = +(A.to ?? 88.05), rate = +(A.rate || 120);
await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: 320, height: 180, fps: 30, from, to: to + 0.04, look: 'k08b+cs' });
await page.evaluate(() => { const P = window.ENGINE.post; P.render = (scene, camera) => { window.__last = { scene, camera }; }; });
const grab = (t) => page.evaluate((t) => {
  const { scene } = window.__last; scene.updateMatrixWorld(true);
  const r = (a) => Array.from(a, (v) => +v.toPrecision(7)); const vis = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
  const H = {}, Hi = {}; scene.traverse((o) => { const F = o.userData?.F; const vn = F?.model?.r10?.vname || ''; const m = /^(jade|charlie|max)/.exec(vn); if (F && m && !H[m[1]] && vis(o)) H[m[1]] = { F, o, vn }; if (F && m && o.parent && F.J?.body) (Hi[m[1]] ||= []).push({ F, o, vn, hidden: 1 }); });
  // (cast a2) a hero the scene hides (e.g. Jade in the 89.28-90.1 insert) still has its posed skeleton: the hidden figure nearest her last position
  window.__lp ||= {}; const bp = (F) => F.J.body.getWorldPosition(new F.J.body.position.constructor());
  for (const k of Object.keys(Hi)) if (!H[k] && window.__lp[k]) { let b = null, bd = 1e9; for (const c of Hi[k]) { const d = bp(c.F).distanceTo(window.__lp[k]); if (d < bd) { bd = d; b = c; } } H[k] = b; }
  for (const [k, v] of Object.entries(H)) window.__lp[k] = bp(v.F);
  const out = { t, h: {} }; window.__st ||= {};
  for (const [hero, { F, o, vn }] of Object.entries(H)) {
    const e = { vn, J: {}, hidden: H[hero].hidden || 0 }; for (const [n, j] of Object.entries(F.J)) if (j?.isObject3D) e.J[n] = r(j.matrixWorld.elements);
    e.root = r(o.matrixWorld.elements);
    const g = F.items?.guitar; if (g) e.gtr = { m: r(g.matrixWorld.elements), vis: vis(g), slung: !!g.userData.slung && g.position.distanceTo(g.userData.slung.pos) < 1e-3 };
    if (!window.__st[vn]) { const piv = {}; for (const [k, v] of Object.entries(F.rig?.piv || {})) piv[k] = v.toArray();
      const foot = {}; for (const [s, f] of Object.entries(F.rig?.foot || {})) foot[s] = { heel: f.heel.toArray(), toe: f.toe.toArray(), ball: f.ball?.toArray() };
      const loc = {}; for (const [n, j] of Object.entries(F.J)) if (j?.isObject3D) loc[n] = { parent: Object.entries(F.J).find(([, p]) => p === j.parent)?.[0] || null, pos: j.position.toArray() };
      window.__st[vn] = 1; out.static ||= {}; out.static[vn] = { piv, foot, loc, u: F.model.u, hand: F.model.r10.meta.hand }; }
    out.h[hero] = e;
  }
  // (v2cast) room props the cast's hands touch (duck-typed, visible only): tripods (prebattle_props Tripod: legs / feet / crystal),
  // amps (userData.jack / lens: the jack in world), gear housings (userData.cog). World matrices / points, engine units.
  const P = {}; scene.traverse((o) => { if (!o.isObject3D || !vis(o)) return;
    if (o.legs && o.feet && o.crystal && typeof o.set === 'function') (P.tripod ||= []).push({ m: r(o.matrixWorld.elements), H: o.H, legs: o.legs.map((l) => r(l.matrixWorld.elements)), feet: o.feet.map((f) => r(f.matrixWorld.elements)) });
    else if (o.userData?.jack?.isVector3 && o.userData?.lens?.isVector3) (P.amp ||= []).push({ m: r(o.matrixWorld.elements), jack: r(o.localToWorld(o.userData.jack.clone()).toArray()) });
    else if (o.userData?.cog?.isObject3D && o.userData?.skin) (P.housing ||= []).push({ cog: r(o.userData.cog.matrixWorld.elements), w: o.userData.w }); });
  if (Object.keys(P).length) out.props = P;
  return out; }, t);
const out = { from, to, rate, q, samples: [], static: {} }; const t0w = Date.now();
const n0 = Math.ceil(from * rate - 1e-6), n1 = Math.floor(to * rate + 1e-6);
for (let n = n0; n <= n1; n++) { const t = n / rate; await page.evaluate((tt) => { window.__last = undefined; window.ENGINE.render(tt); }, t);
  if (!(await page.evaluate(() => !!window.__last))) continue;   // (st) no 3D draw at t (e.g. the card 05 paper video 107.233-109.6): no sample
  const s = await grab(t);
  if (s.static) { Object.assign(out.static, s.static); delete s.static; } out.samples.push(s);
  if ((n - n0) % 60 === 0) console.log('t', t.toFixed(3), Object.keys(s.h).join(','), ((Date.now() - t0w) / 1000).toFixed(0) + 's'); }
out.logs = logs; fs.writeFileSync(A.out, JSON.stringify(out)); await browser.close(); srv.kill(); console.log('dump done', out.samples.length, ((Date.now() - t0w) / 1000).toFixed(0) + 's');
