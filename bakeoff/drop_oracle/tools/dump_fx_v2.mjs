// (v2fx) Oracle for the hero-coupled FX of act3 verse 2 (verse2_r5.js frame(), unit FX: engine/checkpoints/native_verse2_fx.md).
// Same harness as dump_fx.mjs (headless engine, post.render stubbed). After frame(t), per sample:
//   beam0 (R.beams[0] segs), glows (R.glows[0-7]), crystals (tripod + receiver 2: gem emissiveIntensity / matrixWorld, glow sprite, pulse ring),
//   caps (PB.cap = Charlie's thrown cap in Room 2, X.cap2 = the spare cap in Room B), bugs (Q.ladybug, PB.bugs.beetle / firefly / moth:
//   group matrix, U, part matrices), glitch (PB.glitch: visible, uC, uR), cross (R.cross: g position, ring opacity / scale, dot opacity,
//   fp), camera, and the ANCHORS: per visible hero figure hand R / L, head, root, cap joint; lens0 (amp lens), stackHit, tripod crystal
//   centre, receiver 2 crystal centre, housing position, tree box.
// Once (static): the bug rigs (ladybug Q, beetle, moth, firefly), capGeo + material, the glitch tree geometry + matrix, crystal ring
//   material, cross geometry params.
//   node dump_fx_v2.mjs --out ../fx_v2/fx.json [--from 94.2] [--to 107.15] [--rate 120]
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]); return a; }, []));
const ENG = '/home/jade/Documents/vibesong/engine'; const puppeteer = createRequire(ENG + '/package.json')('puppeteer-core'); const port = 8800 + Math.floor(Math.random() * 300);
const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu'], protocolTimeout: 3600000 });
const page = await browser.newPage(); await page.setViewport({ width: 320, height: 180 });
const logs = []; page.on('console', (m) => { const s = m.text(); if (/talos|warning|error/i.test(s)) logs.push(s); }); page.on('pageerror', (e) => console.log('[pageerror]', e.message));
const q = A.q || '&cast=r10&pants=v1&walk=mix&phys=r15';
await page.goto(`http://127.0.0.1:${port}/web/index.html?fig=native&figscale=1.3&figres=2.5${q}&gltf=v7&art2d=pl`, { waitUntil: 'load' });
await page.waitForFunction(() => !!window.ENGINE);
const from = +(A.from ?? 94.2), to = +(A.to ?? 107.15), rate = +(A.rate || 120);
await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: 320, height: 180, fps: 30, from, to: to + 0.04, look: 'k08b+cs' });
await page.evaluate(() => { const P = window.ENGINE.post; P.render = (scene, camera) => { window.__last = { scene, camera }; }; });
await page.evaluate((t) => window.ENGINE.render(t), from + 0.05);
await page.evaluate(async () => { const m = await import('/src/scenes/act3/world/build.js'); window.__W = await m.getWorld(); const p = await import('/src/scenes/act3/paintlog.js'); window.__TH = p.TREE_HITS; });

const grabStatic = () => page.evaluate(() => {
  const W = window.__W, R = W._r4, PB = W._pb, Q = R.r5;
  const arr = (a) => Array.from(a);
  const geo = (g) => { const o = {}; for (const [k, a] of Object.entries(g.attributes)) o[k] = { n: a.itemSize, norm: !!a.normalized, data: arr(a.array) }; o.index = g.index ? arr(g.index.array) : null; return o; };
  const mat = (m) => ({ type: m.type, color: m.color?.toArray(), emissive: m.emissive?.toArray(), emissiveIntensity: m.emissiveIntensity, roughness: m.roughness, metalness: m.metalness, opacity: m.opacity, transparent: m.transparent, vertexColors: m.vertexColors, side: m.side, blending: m.blending, depthWrite: m.depthWrite, toneMapped: m.toneMapped });
  const rigOf = (b) => { const rig = b.userData.rig; const parts = [];
    for (const [n, g] of Object.entries(rig.J)) { const r = rig.rest[n]; const mesh = g.children.find((c) => c.isMesh);
      parts.push({ name: n, parent: g.parent === rig.root ? null : g.parent.name, p: r.p.toArray(), q: r.q.toArray(), s: r.s.toArray(),
        mesh: mesh ? { geo: geo(mesh.geometry), mat: mat(mesh.material), matKey: Object.entries(b.userData.materials).find(([, v]) => v === mesh.material)?.[0], local: arr(mesh.matrix.elements) } : null }); }
    return { name: b.userData.name, s: b.userData.s, seed: b.userData.seed, stance: b.userData.stance, rootName: rig.root.name, rootP: rig.root.position.toArray(), rootQ: rig.root.quaternion.toArray(), parts }; };
  const tree = W.avenue[window.__TH[1][1]]; tree.updateWorldMatrix(true, false);
  const XB = R.roomB5; const rc = XB.recv.userData.crystal, tc = XB.tripod.crystal;
  return { hs: R.hs, rigs: { ladybug: rigOf(Q.ladybug), beetle: rigOf(PB.bugs.beetle), moth: rigOf(PB.bugs.moth), firefly: rigOf(PB.bugs.firefly) },
    cap: { geo: geo(PB.cap.geometry), mat: mat(PB.cap.material) }, cap2SameGeo: XB.cap2.geometry.attributes.position.count === PB.cap.geometry.attributes.position.count,
    tree: { k: window.__TH[1][1], geo: geo(tree.geometry), m: arr(tree.matrixWorld.elements), glitchMat: mat(PB.glitch.material) },
    crystals: { recv: { r: rc.r, glowK: rc.glowK, emiK: rc.emiK, cy: rc.cy, glowMat: mat(rc.glow.material), ringMat: mat(rc.ring.material), gemMat: mat(rc.mat) },
      tripod: { r: tc.r, glowK: tc.glowK, emiK: tc.emiK, cy: tc.cy, glowMat: mat(tc.glow.material), ringMat: mat(tc.ring.material), gemMat: mat(tc.mat) } },
    cross: { asp: R.cross.asp, dot: mat(R.cross.dot.material), rim: mat(R.cross.rim.material), ring: mat(R.cross.ring.material) },
    beam: { radius: R.beams[0].radius, glowR: R.beams[0].glowR } };
});

const grab = (t) => page.evaluate((t) => {
  const W = window.__W, R = W._r4, PB = W._pb, Q = R.r5; const { camera } = window.__last;
  const r = (a) => Array.from(a, (v) => +v.toPrecision(8)); const vis = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
  const wp = (o) => { o.updateWorldMatrix(true, false); return r(o.getWorldPosition(new (o.position.constructor)()).toArray()); };
  const mw = (o) => { o.updateWorldMatrix(true, false); return r(o.matrixWorld.elements); };
  const out = { t };
  const b = R.beams[0]; out.beam0 = { v: vis(b), segs: b.segs.map(([c, g]) => ({ c: vis(c), g: vis(g), mc: mw(c), mg: mw(g) })) };
  out.glows = R.glows.map((s) => ({ v: vis(s), p: r(s.position.toArray()), s: +s.scale.x.toPrecision(8), o: +s.material.opacity.toPrecision(8) }));
  const XB = R.roomB5, X2 = R.room2r5;
  const cr = (c) => ({ v: vis(c), e: +c.mat.emissiveIntensity.toPrecision(8), gm: mw(c.gem), c: r(c.centre().toArray()), gv: vis(c.glow), gp: wp(c.glow), gs: +c.glow.scale.x.toPrecision(8), go: +c.glow.material.opacity.toPrecision(8),
    rv: vis(c.ring), rm: mw(c.ring), ro: +c.ring.material.opacity.toPrecision(8) });
  out.crys = { recv: cr(XB.recv.userData.crystal), tripod: cr(XB.tripod.crystal) };
  out.cap = { v: vis(PB.cap), m: mw(PB.cap) }; out.cap2 = { v: vis(XB.cap2), m: mw(XB.cap2) };
  const bug = (bb) => ({ v: vis(bb), m: mw(bb), U: JSON.parse(JSON.stringify(bb.userData.U || {})), st: { anim: bb.userData.state?.anim, beat: bb.userData.state?.beat, ringR: bb.userData.state?.ringR, glow: bb.userData.state?.glow, stance: bb.userData.state?.stance },
    J: vis(bb) ? Object.fromEntries(Object.entries(bb.userData.rig.J).map(([n, g]) => [n, mw(g)])) : null, root: vis(bb) ? mw(bb.userData.J.root) : null });
  out.bugs = { ladybug: bug(Q.ladybug), beetle: bug(PB.bugs.beetle), firefly: bug(PB.bugs.firefly), moth: bug(PB.bugs.moth) };
  out.glitch = { v: vis(PB.glitch), c: r(PB.glitchU.uC.value.toArray()), r: PB.glitchU.uR.value };
  const C = R.cross; out.cross = { g: r([C.g.position.x, C.g.position.y]), ro: C.ring.material.opacity, rs: r([C.ring.scale.x, C.ring.scale.y]), dop: C.dot.material.opacity };
  out.cam = { p: r(camera.position.toArray()), q: r(camera.quaternion.toArray()), fov: camera.fov };
  const F = R.figs; const H = {};
  for (const [n, f] of Object.entries(F)) { if (!f.group.visible) continue; const J = f.F.J; const e = { hR: wp(J.handR), hL: wp(J.handL), head: wp(J.head), root: r(f.group.position.toArray()), hv: J.head.visible };
    if (J.cap) e.capJ = mw(J.cap); if (f._capUp != null) e.capUp = f._capUp; H[n] = e; }
  out.H = H;
  if (XB) { XB.amp.updateMatrixWorld(true); out.lens = r(XB.amp.localToWorld(XB.amp.userData.lens.clone()).toArray()); out.tripod = mw(XB.tripod); }
  if (X2) out.housing = r(X2.housing.position.toArray());
  return out; }, t);

const out = { from, to, rate, q, static: await grabStatic(), samples: [] }; const t0w = Date.now();
const n0 = Math.ceil(from * rate - 1e-6), n1 = Math.floor(to * rate + 1e-6);
for (let n = n0; n <= n1; n++) { const t = n / rate; await page.evaluate((tt) => window.ENGINE.render(tt), t); out.samples.push(await grab(t));
  if ((n - n0) % 240 === 0) console.log('t', t.toFixed(3), ((Date.now() - t0w) / 1000).toFixed(0) + 's'); }
out.logs = logs; fs.mkdirSync(path.dirname(path.resolve(A.out)), { recursive: true }); fs.writeFileSync(A.out, JSON.stringify(out)); await browser.close(); srv.kill();
console.log('dump done', out.samples.length, ((Date.now() - t0w) / 1000).toFixed(0) + 's');
