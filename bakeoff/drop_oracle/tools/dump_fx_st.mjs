// (stfx) Oracle for the stage / T1 / RAP_FACE FX of act3 (battle.js, 109.6-112.45; unit FX: engine/checkpoints/native_stage_fx.md).
// Same harness as dump_fx_v2.mjs (headless engine, post.render stubbed), but the battle scene resets its FX / cast materials in
// render()'s finally block, so the state is grabbed INSIDE the post.render stub (after frame(t), before the reset).
// Per sample: the five battle bugs (cast.C[n]: the state s battle.js passed to setBugState, group visible + matrixWorld, the joint
// world matrices of every meshed part, per-mesh material class '.' normal / 'g' glitch checker / 's' silhouette / 'w' wing tint,
// firefly tail + ladybug spots emissiveIntensity, xseg visibility), the battle_fx group (checker floor, caps, boomer, rings, ...:
// visible + matrixWorld + opacity), the stage spots (cone / pool: visible, matrixWorld, colour, opacity; light: colour, intensity,
// position, target, angle), P.sparks / P.burst counts, hero positions, camera.
// Once (static): bug rigs (parts: name, parent, pivot, mat key, rest p, mesh geometry + local matrix), the chain matrices
// cast_<n> -> morph -> bug -> inner -> rig.root, materials, spot / checker material params.
//   node dump_fx_st.mjs --out ../fx_st/fx.json [--from 109.6] [--to 112.45] [--rate 120]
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
const from = +(A.from ?? 109.6), to = +(A.to ?? 112.45), rate = +(A.rate || 120);
await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: 320, height: 180, fps: 30, from, to: to + 0.04, look: 'k08b+cs' });
await page.evaluate(() => { const P = window.ENGINE.post; P.render = (scene, camera) => { window.__last = { scene, camera }; if (window.__grab) window.__out = window.__grab(camera); }; });
await page.evaluate((t) => window.ENGINE.render(t), from + 0.05);
await page.evaluate(async () => {
  const m = await import('/src/scenes/act3/world/build.js'); const W = window.__W = await m.getWorld();
  const c = W._battleCast; if (!c) throw new Error('no battle cast');
  window.__S = {}; const o = c.setBugState.bind(c); c.setBugState = (n, s) => { window.__S[n] = JSON.parse(JSON.stringify(s || {})); return o(n, s); };
  const rp = c.setRider.bind(c); c.setRider = (s) => { window.__rider = JSON.parse(JSON.stringify(s || {})); return rp(s); };
});

const grabStatic = () => page.evaluate(() => {
  const W = window.__W, c = W._battleCast, P = W.props; const arr = (a) => Array.from(a);
  const geo = (g) => { const o = {}; for (const [k, a] of Object.entries(g.attributes)) o[k] = { n: a.itemSize, norm: !!a.normalized, data: arr(a.array) }; o.index = g.index ? arr(g.index.array) : null; return o; };
  const mat = (m) => ({ type: m.type, name: m.name, color: m.color?.toArray(), emissive: m.emissive?.toArray(), emissiveIntensity: m.emissiveIntensity, roughness: m.roughness, metalness: m.metalness, envMapIntensity: m.envMapIntensity,
    opacity: m.opacity, transparent: m.transparent, vertexColors: m.vertexColors, side: m.side, blending: m.blending, depthWrite: m.depthWrite, depthTest: m.depthTest, toneMapped: m.toneMapped,
    polygonOffset: m.polygonOffset, polygonOffsetFactor: m.polygonOffsetFactor, alphaTest: m.alphaTest, map: !!m.map, rep: m.map ? m.map.repeat.toArray() : null, uniforms: m.uniforms ? Object.fromEntries(Object.entries(m.uniforms).map(([k, v]) => [k, v.value?.toArray ? v.value.toArray() : v.value])) : null });
  const rigs = {};
  for (const [n, C] of Object.entries(c.C)) {
    const bug = C.bug, rig = bug.userData.rig, vox = bug.userData.vox; const mats = bug.userData.materials; const key = (mm) => Object.entries(mats).find(([, v]) => v === mm)?.[0];
    const parts = vox.parts.map((p) => { const g = rig.J[p.name]; const mesh = g.children.find((x) => x.isMesh);
      return { name: p.name, parent: p.parent && rig.J[p.parent] ? p.parent : null, pivot: p.pivot || [0, 0, 0], mat: p.mat || 'base', p: rig.rest[p.name].p.toArray(),
        mesh: mesh ? { geo: geo(mesh.geometry), matKey: key(mesh.material), local: arr(mesh.matrix.elements), mi: C.meshes.indexOf(mesh) } : null }; });
    C.g.updateMatrixWorld(true);
    rigs[n] = { s: bug.userData.s, seed: bug.userData.seed, stance: bug.userData.stance, hB: C.hB, parts, meshNames: C.meshes.map((x) => x.name),
      chain: { mo: arr(C.mo.matrix.elements), bug: arr(bug.matrix.elements), inner: arr(bug.userData.J.root.matrix.elements), root: arr(rig.root.matrix.elements) },
      mats: Object.fromEntries(Object.entries(mats).map(([k, v]) => [k, mat(v)])), wingNames: C.wings.map((w) => w.name) };
  }
  const fxg = W.scene.getObjectByName('battle_fx');
  const fx = fxg.children.map((o, i) => ({ i, type: o.type, isInst: !!o.isInstancedMesh, mat: mat(o.material), geoType: o.geometry.type, params: o.geometry.parameters || null, matrix: arr(o.matrix.elements) }));
  const spots = P.spots.map((s) => ({ col: s.col, cone: { geoType: s.cone.geometry.type, params: s.cone.geometry.parameters, mat: mat(s.cone.material), name: s.cone.name },
    pool: { geoType: s.pool.geometry.type, params: s.pool.geometry.parameters, mat: mat(s.pool.material), name: s.pool.name }, light: { distance: s.light.distance, decay: s.light.decay, penumbra: s.light.penumbra } }));
  return { rigs, fx, spots, CAST_S: c.C.ladybug.bug.userData.s };
});

await page.evaluate(() => {
  window.__grab = (camera) => {
    const W = window.__W, c = W._battleCast, P = W.props;
    const r = (a) => Array.from(a, (v) => +v.toPrecision(8)); const vis = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
    const mw = (o) => { o.updateWorldMatrix(true, false); return r(o.matrixWorld.elements); };
    const out = { bugs: {}, fx: [], spots: [] };
    for (const [n, C] of Object.entries(c.C)) {
      const v = vis(C.bug) && vis(C.g); const e = { v, s: window.__S[n] ?? null };
      if (v) { e.g = mw(C.g); e.J = {}; for (const [pn, g] of Object.entries(C.bug.userData.rig.J)) if (g.children.some((x) => x.isMesh)) e.J[pn] = mw(g);
        e.mc = C.meshes.map((m) => (m.material === C.wingMat ? 'w' : m.material.type === 'ShaderMaterial' ? 'g' : m.material.type === 'MeshBasicMaterial' ? 's' : '.')).join('');
        e.mv = C.meshes.map((m) => (vis(m) ? '1' : '0')).join('');
        const J = C.bug.userData.rig.J; const em = (pn) => { const m = J[pn]?.children[0]?.material; return m && m.emissiveIntensity != null ? +m.emissiveIntensity.toPrecision(6) : null; };
        e.emi = { tail: em('tail'), spotsL: em('spotsL') }; e.st = C.bug.userData.state ? { anim: C.bug.userData.state.anim, beat: C.bug.userData.state.beat } : null;
        e.U = JSON.parse(JSON.stringify(C.bug.userData.U, (k, x) => (x && x.isLight ? undefined : x)));
        e.feat = vis(C.feat); e.draft = C.draft ? vis(C.draft) : false; }
      out.bugs[n] = e;
    }
    // stage.js and rap.js each run setupBattle (two battle_fx groups; the cast + spots are shared): take the one shown this frame
    const fxgs = W.scene.children.filter((o) => o.name === 'battle_fx'); const fxg = fxgs.find((o) => o.visible) || fxgs[0];
    out.fxv = vis(fxg); out.fxk = fxgs.indexOf(fxg);
    fxg.children.forEach((o, i) => { if (!vis(o)) return; out.fx.push({ i, m: mw(o), o: o.material.opacity, col: o.material.color?.toArray() }); });
    out.spots = P.spots.map((s) => ({ cv: vis(s.cone), cm: mw(s.cone), cc: r(s.cone.material.color.toArray()), co: +s.cone.material.opacity.toPrecision(8),
      pv: vis(s.pool), pm: mw(s.pool), pc: r(s.pool.material.color.toArray()), po: +s.pool.material.opacity.toPrecision(8),
      l: { c: r(s.light.color.toArray()), i: +s.light.intensity.toPrecision(8), p: r(s.light.position.toArray()), tg: r(s.tgt.position.toArray()), a: s.light.angle } }));
    out.counts = { sparks: P.sparks.count, burst: P.burst.count, petals: P.petals.count };
    out.H = Object.fromEntries(['jade', 'charlie', 'max'].map((n) => [n, { v: W.heroes[n].visible, p: r(W.heroes[n].position.toArray()) }]));
    out.rider = window.__rider ?? null;
    out.cam = { p: r(camera.position.toArray()), q: r(camera.quaternion.toArray()), fov: camera.fov };
    return out;
  };
});

const out = { from, to, rate, q, static: await grabStatic(), samples: [] }; const t0w = Date.now();
const n0 = Math.ceil(from * rate - 1e-6), n1 = Math.floor(to * rate + 1e-6);
for (let n = n0; n <= n1; n++) { const t = n / rate; const s = await page.evaluate(async (tt) => { window.__out = null; window.__S = {}; window.__rider = null; await window.ENGINE.render(tt); return window.__out; }, t);
  out.samples.push({ t, ...s }); if ((n - n0) % 120 === 0) console.log('t', t.toFixed(3), ((Date.now() - t0w) / 1000).toFixed(0) + 's'); }
out.logs = logs; fs.mkdirSync(path.dirname(path.resolve(A.out)), { recursive: true }); fs.writeFileSync(A.out, JSON.stringify(out)); await browser.close(); srv.kill();
console.log('dump done', out.samples.length, ((Date.now() - t0w) / 1000).toFixed(0) + 's');
