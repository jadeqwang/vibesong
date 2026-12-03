// (bt fxp) Oracle for the battle's non-bug FX props of act3 (battle.js fxAt + P.petals + k9 tip, 112.4-119.05; unit FXP:
// engine/checkpoints/native_battle_fxp.md). Same harness as dump_fx_st.mjs (state grabbed INSIDE the post.render stub).
// Per sample: every visible child of the shown battle_fx group (index, matrixWorld, opacity, colour; instanced: count + instance
// matrices), P.petals (count, instance matrices + colours), P.pencil + the k9 rainbow tip (matrixWorld), engine anchors (hero roots,
// Charlie's hand R / L, cast.anchor(b) for the bugs, cast.C[b].g.position), camera, hitStop time.
// Static: the battle_fx children (geometry type / params, materials), capGeo (attributes), the tip geometry, the petals geometry.
//   node dump_fxp_bt.mjs --out ../fxp_bt/fx.json [--from 112.4] [--to 119.05] [--rate 60]
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]); return a; }, []));
const ENG = '/home/jade/Documents/vibesong/engine'; const puppeteer = createRequire(ENG + '/package.json')('puppeteer-core'); const port = 8800 + Math.floor(Math.random() * 300);
const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu'], protocolTimeout: 3600000 });
const page = await browser.newPage(); await page.setViewport({ width: 320, height: 180 });
const logs = []; page.on('console', (m) => { const s = m.text(); if (/warning|error/i.test(s)) logs.push(s); }); page.on('pageerror', (e) => console.log('[pageerror]', e.message));
const q = A.q || '&cast=r10&pants=v1&walk=mix&phys=r15';
await page.goto(`http://127.0.0.1:${port}/web/index.html?fig=native&figscale=1.3&figres=2.5${q}&gltf=v7&art2d=pl`, { waitUntil: 'load' });
await page.waitForFunction(() => !!window.ENGINE);
const from = +(A.from ?? 112.4), to = +(A.to ?? 119.05), rate = +(A.rate || 60);
await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: 320, height: 180, fps: 30, from, to: to + 0.04, look: 'k08b+cs' });
await page.evaluate(() => { const P = window.ENGINE.post; P.render = (scene, camera) => { window.__last = { scene, camera }; if (window.__grab) window.__out = window.__grab(camera); }; });
await page.evaluate((t) => window.ENGINE.render(t), from + 0.05);
await page.evaluate(async () => { const m = await import('/src/scenes/act3/world/build.js'); window.__W = await m.getWorld(); if (!window.__W._battleCast) throw new Error('no battle cast'); });

const grabStatic = () => page.evaluate(() => {
  const W = window.__W, P = W.props; const arr = (a) => Array.from(a);
  const geo = (g) => { const o = {}; for (const [k, a] of Object.entries(g.attributes)) o[k] = { n: a.itemSize, norm: !!a.normalized, data: arr(a.array) }; o.index = g.index ? arr(g.index.array) : null; return o; };
  const mat = (m) => ({ type: m.type, color: m.color?.toArray(), emissive: m.emissive?.toArray(), emissiveIntensity: m.emissiveIntensity, roughness: m.roughness, metalness: m.metalness,
    opacity: m.opacity, transparent: m.transparent, vertexColors: m.vertexColors, side: m.side, blending: m.blending, depthWrite: m.depthWrite, depthTest: m.depthTest, toneMapped: m.toneMapped,
    polygonOffset: m.polygonOffset, polygonOffsetFactor: m.polygonOffsetFactor, map: !!m.map, rep: m.map ? m.map.repeat.toArray() : null });
  const fxgs = W.scene.children.filter((o) => o.name === 'battle_fx'); const fxg = fxgs[fxgs.length - 1];
  const fx = fxg.children.map((o, i) => ({ i, type: o.type, isInst: !!o.isInstancedMesh, n: o.isInstancedMesh ? o.count : 0, mat: mat(o.material), geoType: o.geometry.type, params: o.geometry.parameters || null,
    bbox: (o.geometry.computeBoundingBox(), [...o.geometry.boundingBox.min.toArray(), ...o.geometry.boundingBox.max.toArray()]), renderOrder: o.renderOrder }));
  const capG = fxg.children[7].geometry; const k9r = W.scene.getObjectByName('flood_k09_heroes'); const tip = k9r ? k9r.children[0] : null;
  return { fx, cap: geo(capG), tip: tip ? { geo: geo(tip.geometry), mat: mat(tip.material) } : null,
    petals: { geoType: P.petals.geometry.type, params: P.petals.geometry.parameters, mat: mat(P.petals.material), n: P.petals.n },
    pencil: { mat: P.pencil.children?.length ?? 0 } };
});

await page.evaluate(() => {
  window.__grab = (camera) => {
    const W = window.__W, c = W._battleCast, P = W.props; const V3 = c.C.ladybug.g.position.constructor;
    const r = (a) => Array.from(a, (v) => +v.toPrecision(8)); const vis = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
    const mw = (o) => { o.updateWorldMatrix(true, false); return r(o.matrixWorld.elements); };
    const inst = (m) => { const n = m.count; return { n, m: r(m.instanceMatrix.array.slice(0, n * 16)), c: m.instanceColor ? r(m.instanceColor.array.slice(0, n * 3)) : null }; };
    const out = { fx: [] };
    const fxgs = W.scene.children.filter((o) => o.name === 'battle_fx'); const fxg = fxgs.find((o) => o.visible) || fxgs[0];
    out.fxk = fxgs.indexOf(fxg);
    fxg.children.forEach((o, i) => { if (!vis(o)) return; const e = { i, m: mw(o), o: o.material.opacity, col: r(o.material.color?.toArray() || []) }; if (o.isInstancedMesh) Object.assign(e, inst(o)); out.fx.push(e); });
    out.petals = vis(P.petals) && P.petals.count > 0 ? { mw: mw(P.petals), ...inst(P.petals) } : null;
    out.pencil = vis(P.pencil) ? mw(P.pencil) : null;
    const k9r = W.scene.getObjectByName('flood_k09_heroes'); const tip = k9r ? k9r.children[0] : null; out.tip = tip && vis(tip) ? mw(tip) : null;
    out.H = {}; for (const n of ['jade', 'charlie', 'max']) { const h = W.heroes[n]; out.H[n] = { v: h.visible, p: r(h.position.toArray()) };
      if (h.hand) { out.H[n].hR = r(h.hand('R', new V3()).toArray()); out.H[n].hL = r(h.hand('L', new V3()).toArray()); } }
    out.B = {}; for (const [n, C] of Object.entries(c.C)) out.B[n] = { v: vis(C.g), g: r(C.g.position.toArray()), a: r(c.anchor(n, new V3()).toArray()) };
    out.cam = { p: r(camera.position.toArray()), q: r(camera.quaternion.toArray()), fov: camera.fov };
    return out;
  };
});

const out = { from, to, rate, q, static: await grabStatic(), samples: [] }; const t0w = Date.now();
const n0 = Math.ceil(from * rate - 1e-6), n1 = Math.floor(to * rate + 1e-6);
for (let n = n0; n <= n1; n++) { const t = n / rate; const s = await page.evaluate(async (tt) => { window.__out = null; await window.ENGINE.render(tt); return window.__out; }, t);
  out.samples.push({ t, ...s }); if ((n - n0) % 60 === 0) console.log('t', t.toFixed(3), ((Date.now() - t0w) / 1000).toFixed(0) + 's'); }
out.logs = logs; fs.mkdirSync(path.dirname(path.resolve(A.out)), { recursive: true }); fs.writeFileSync(A.out, JSON.stringify(out)); await browser.close(); srv.kill();
console.log('dump done', out.samples.length, ((Date.now() - t0w) / 1000).toFixed(0) + 's');
