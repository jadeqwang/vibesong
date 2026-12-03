// (btfx) Oracle for the battle's bugs / features 112.4-119.05 (battle.js r5 + RAP_V48 'face' + k09; unit FXB: engine/checkpoints/native_battle_fxb.md).
// Same harness as dump_fx_st.mjs (headless engine, post.render stubbed, state grabbed INSIDE the stub before render()'s finally resets it).
// Scope: everything under battle_cast (cast.C[n]: the bug rig, the feature rig, the morph's instanced voxel flight, the graphite draft).
// The battle_fx group / P.* props are unit FXP's (dump_fx_st's battle_fx part is left out here).
// Per sample, per bug: the state s battle.js passed to setBugState (t = the hit-stop's held time), g matrix, visibility of the bug / feature /
// voxel mesh / draft; bug joints (meshed parts) + material class per mesh ('.' / 'g' glitch / 's' silhouette / 'w' wing tint) + wing colour +
// emissive (firefly tail, ladybug spots); feature joints + bulb / spots emissive; in flights the morph's instance positions (all voxels) and
// every 7th voxel's full matrix / colour / glow; drafts: joint matrices, per-part revealed line count, line opacity, occluder fill + uFront.
// Static: bug + feature rigs (parts, geometry, materials, chains), the morph per-voxel constants (replicated from creatures/morph.js
// buildMorph: identical code, checked against the live instance matrices by tools/btfx_diff.py), draft line segments per part + stroke
// fronts (replicated from buildDraft), the wheel tyre radius.
//   node dump_fx_bt.mjs --out ../fx_bt/fx.json [--from 112.4] [--to 119.05] [--rate 120]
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
const from = +(A.from ?? 112.4), to = +(A.to ?? 119.05), rate = +(A.rate || 120);
await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: 320, height: 180, fps: 30, from, to: to + 0.04, look: 'k08b+cs' });
await page.evaluate(() => { const P = window.ENGINE.post; P.render = (scene, camera) => { window.__last = { scene, camera }; if (window.__grab) window.__out = window.__grab(camera); }; });
await page.evaluate((t) => window.ENGINE.render(t), from + 0.05);
await page.evaluate(async () => {
  const m = await import('/src/scenes/act3/world/build.js'); const W = window.__W = await m.getWorld();
  const c = W._battleCast; if (!c) throw new Error('no battle cast');
  window.__S = {}; const o = c.setBugState.bind(c); c.setBugState = (n, s) => { window.__S[n] = JSON.parse(JSON.stringify(s || {})); return o(n, s); };
  window.__morph = await import('/src/core/creatures/morph.js'); window.__vox = await import('/src/core/creatures/vox.js');
});

const grabStatic = () => page.evaluate(() => {
  const W = window.__W, c = W._battleCast; const arr = (a) => Array.from(a);
  const { strokePair } = window.__morph; const { mulberry, hash3, clamp01 } = window.__vox;
  const geo = (g) => { const o = {}; for (const [k, a] of Object.entries(g.attributes)) { if (k === 'aRestX') continue; o[k] = { n: a.itemSize, norm: !!a.normalized, data: arr(a.array) }; } o.index = g.index ? arr(g.index.array) : null; return o; };
  const mat = (m) => ({ type: m.type, name: m.name, color: m.color?.toArray(), emissive: m.emissive?.toArray(), emissiveIntensity: m.emissiveIntensity, roughness: m.roughness, metalness: m.metalness, envMapIntensity: m.envMapIntensity,
    opacity: m.opacity, transparent: m.transparent, vertexColors: m.vertexColors, side: m.side, blending: m.blending, depthWrite: m.depthWrite, depthTest: m.depthTest, toneMapped: m.toneMapped, alphaTest: m.alphaTest, map: !!m.map });
  const rigOf = (grp, meshList) => { const rig = grp.userData.rig, vox = grp.userData.vox; const mats = grp.userData.materials; const key = (mm) => Object.entries(mats).find(([, v]) => v === mm)?.[0];
    const parts = vox.parts.map((p) => { const g = rig.J[p.name]; const mesh = g.children.find((x) => x.isMesh && !x.isLineSegments2);
      return { name: p.name, parent: p.parent && rig.J[p.parent] ? p.parent : null, pivot: p.pivot || [0, 0, 0], mat: p.mat || 'base', p: rig.rest[p.name].p.toArray(),
        mesh: mesh ? { geo: geo(mesh.geometry), matKey: key(mesh.material), local: arr(mesh.matrix.elements), mi: meshList ? meshList.indexOf(mesh) : -1 } : null }; });
    return { s: grp.userData.s, seed: grp.userData.seed, stance: grp.userData.stance, kind: grp.userData.kind, name: grp.userData.name, N: grp.userData.N, parts,
      chain: { grp: arr(grp.matrix.elements), inner: arr(grp.userData.J.root.matrix.elements), root: arr(rig.root.matrix.elements) },
      mats: Object.fromEntries(Object.entries(mats).map(([k, v]) => [k, mat(v)])) }; };
  const out = { rigs: {}, CAST_S: c.C.ladybug.bug.userData.s };
  for (const [n, C] of Object.entries(c.C)) {
    C.g.updateMatrixWorld(true);
    const R = { bug: rigOf(C.bug, C.meshes), feat: rigOf(C.feat, null), mo: arr(C.mo.matrix.elements), hB: C.hB, hF: C.hF, wingNames: C.wings.map((w) => w.name),
      wingMat: mat(C.wingMat || C.bug.userData.materials.base) };
    // ---- morph per-voxel constants (creatures/morph.js buildMorph, verbatim)
    { const bug = C.bug, feat = C.feat, s = bug.userData.s; const A = bug.userData.vox.core, B = feat.userData.vox.core; const N = A.length; const arc = 1, spin = 1, stagger = 0.45;
      const { P, rank } = strokePair(A, B);
      const glowA = bug.userData.vox.parts.map((p) => p.mat === 'glow'), glowB = feat.userData.vox.parts.map((p) => p.mat === 'glow');
      const aoFactors = (cells) => { const S = new Set(cells.map((c) => c.x + ',' + c.y + ',' + c.z)); const f = new Float32Array(cells.length);
        cells.forEach((c, i) => { let n = 0; for (let dz = -1; dz <= 1; dz++) for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) if ((dx || dy || dz) && S.has((c.x + dx) + ',' + (c.y + dy) + ',' + (c.z + dz))) n++;
          f[i] = 1 - 0.32 * clamp01((n - 14) / 12) + 0.04 * clamp01((12 - n) / 6); }); return f; };
      const aoA = aoFactors(A), aoB = aoFactors(B);
      const Rr = mulberry(1234); const D = new Float32Array(N), H = new Float32Array(N), AX = new Float32Array(N * 3), TURN = new Float32Array(N), SW = new Float32Array(N);
      const SRGB = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
      const CA = new Float32Array(N * 3), CB = new Float32Array(N * 3), GA = new Float32Array(N), GB = new Float32Array(N);
      for (let i = 0; i < N; i++) { const a = A[i], b = B[P[i]];
        for (let k = 0; k < 3; k++) { CA[i * 3 + k] = SRGB(a.c[k]) * aoA[i]; CB[i * 3 + k] = SRGB(b.c[k]) * aoB[P[i]]; }
        GA[i] = glowA[a.p] ? 1 : 0; GB[i] = glowB[b.p] ? 1 : 0;
        D[i] = stagger * rank[i] + 0.05 * Rr();
        const dist = Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z); H[i] = (3 + 0.32 * dist + 5 * Rr()) * s * arc;
        const ax = new (C.g.position.constructor)(Rr() - 0.5, Rr() - 0.5, Rr() - 0.5).normalize(); AX.set([ax.x, ax.y, ax.z], i * 3);
        TURN[i] = spin * (1 + Math.floor(Rr() * 2)) * Math.PI * 2 * (Rr() < 0.5 ? -1 : 1); SW[i] = (Rr() - 0.5) * 2; }
      const locals = (cells, vox, pick) => { const L = new Float32Array(cells.length * 3), PI = new Int16Array(cells.length);
        cells.forEach((c, n) => { const i = pick ? pick[n] : n; const cc = cells[i]; const pv = vox.parts[cc.p].pivot || [0, 0, 0];
          L[n * 3] = (cc.x + 0.5 - pv[0]) * s; L[n * 3 + 1] = (cc.y + 0.5 - pv[1]) * s; L[n * 3 + 2] = (cc.z + 0.5 - pv[2]) * s; PI[n] = cc.p; }); return { L, PI }; };
      const LA = locals(A, bug.userData.vox), LB = locals(B, feat.userData.vox, P);
      const mesh = C.mo.userData.mesh;
      R.morph = { N, dur: 1 - stagger - 0.05, box: s * 0.98, D: arr(D), H: arr(H), AX: arr(AX), TURN: arr(TURN), SW: arr(SW), CA: arr(CA), CB: arr(CB), GA: arr(GA), GB: arr(GB),
        LA: arr(LA.L), PA: arr(LA.PI), LB: arr(LB.L), PB: arr(LB.PI), partsA: bug.userData.vox.parts.map((p) => p.name), partsB: feat.userData.vox.parts.map((p) => p.name), mat: mat(mesh.material) }; }
    // ---- wheel tyre radius (feature_anims wheel: J.tyre mesh boundingBox.max.y)
    if (C.feat.userData.J.tyre) { const tm = C.feat.userData.J.tyre.children[0]; R.tyreR = tm?.geometry.boundingBox?.max.y ?? 8; }
    // ---- draft (creatures/morph.js buildDraft): line segments per part (interleaved instanceStart/End: 6 floats / segment), global indices (gis),
    //      stroke fronts (replicated), material params
    if (C.draft) { const dr = C.draft, vox = dr.userData.vox, s = dr.userData.s; const J = dr.userData.J;
      const coreSet = new Set(vox.core); const byPart = vox.parts.map(() => []); for (const c of vox.cells) if (coreSet.has(c)) byPart[c.p].push(c);
      const all = []; const concave = false;
      byPart.forEach((cells, pi) => { if (!cells.length) return;
        const key = (x, y, z) => x + ',' + y + ',' + z; const M = new Map(cells.map((c) => [key(c.x, c.y, c.z), c])); const at = (x, y, z) => M.get(key(x, y, z));
        const grp = (c) => c.c[0] * 65536 + c.c[1] * 256 + c.c[2]; const segs = new Map();
        for (const c of cells) for (let a = 0; a < 3; a++) for (const sg of [-1, 1]) {
          const n = [0, 0, 0]; n[a] = sg; if (at(c.x + n[0], c.y + n[1], c.z + n[2])) continue;
          for (let eb = 1; eb <= 2; eb++) { const b = (a + eb) % 3; const e = 3 - a - b;
            for (const sb of [-1, 1]) { const d = [0, 0, 0]; d[b] = sb; const nb = at(c.x + d[0], c.y + d[1], c.z + d[2]); let draw;
              if (!nb) draw = true; else if (at(c.x + d[0] + n[0], c.y + d[1] + n[1], c.z + d[2] + n[2])) draw = concave; else draw = grp(nb) !== grp(c);
              if (!draw) continue;
              const p0 = [c.x, c.y, c.z], p1 = [c.x, c.y, c.z]; p0[a] += sg > 0 ? 1 : 0; p1[a] = p0[a]; p0[b] += sb > 0 ? 1 : 0; p1[b] = p0[b]; p1[e] += 1;
              const k = p0.join(',') + '|' + p1.join(','); if (!segs.has(k)) segs.set(k, [p0, p1, e]); } } }
        const byLine = new Map(); for (const [p0, , e] of segs.values()) { const k = e + ':' + p0.filter((_, i) => i !== e).join(','); if (!byLine.has(k)) byLine.set(k, []); byLine.get(k).push(p0[e]); }
        for (const [k, list] of byLine) { const e = +k[0]; const fix = k.slice(2).split(',').map(Number); list.sort((x, y) => x - y);
          let st = list[0], pr = list[0]; const flush = () => { const a0 = [0, 0, 0], a1 = [0, 0, 0]; let fi = 0; for (let i = 0; i < 3; i++) { if (i === e) { a0[i] = st; a1[i] = pr + 1; } else { a0[i] = a1[i] = fix[fi++]; } } all.push({ a0, a1, pi }); };
          for (let i = 1; i < list.length; i++) { if (list[i] === pr + 1) { pr = list[i]; continue; } flush(); st = pr = list[i]; } flush(); } });
      all.sort((r1, r2) => (Math.min(r1.a0[0], r1.a1[0]) - Math.min(r2.a0[0], r2.a1[0])) || (Math.max(r2.a0[1], r2.a1[1]) - Math.max(r1.a0[1], r1.a1[1])));
      const fronts = all.map((r) => Math.max(r.a0[0], r.a1[0]) * s); for (let i = 1; i < fronts.length; i++) fronts[i] = Math.max(fronts[i], fronts[i - 1]);
      const lines = {}; let lm = null;
      for (const pt of vox.parts) { const ln = J[pt.name].children.find((x) => x.isLineSegments2); if (!ln) continue; lm = ln.material;
        lines[pt.name] = { seg: arr(ln.geometry.attributes.instanceStart.data.array), n: ln.geometry.attributes.instanceStart.count }; }
      // the replicated gis per part (run order of `all` filtered by part): same as buildDraft's parts[].gis
      const gis = {}; all.forEach((r, gi) => { const nm = vox.parts[r.pi].name; (gis[nm] = gis[nm] || []).push(gi); });
      const om = dr.userData.J.root ? null : null;
      let occ = null; dr.traverse((m) => { if (!occ && m.isMesh && !m.isLineSegments2 && m.material?.type === 'MeshBasicMaterial') occ = m.material; });
      R.draft = { segments: all.length, fronts, gis, lines, lw: lm ? { color: lm.color.toArray(), linewidth: lm.linewidth, opacity: lm.opacity, res: lm.resolution.toArray() } : null,
        occ: occ ? mat(occ) : null, rig: rigOf(dr, null), chain: arr(dr.matrix.elements) };
    }
    out.rigs[n] = R;
  }
  return out;
});

await page.evaluate(() => {
  window.__grab = () => {
    const W = window.__W, c = W._battleCast;
    const r = (a, d = 8) => Array.from(a, (v) => +v.toPrecision(d)); const vis = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
    const mw = (o) => { o.updateWorldMatrix(true, false); return r(o.matrixWorld.elements); };
    const out = { bugs: {} };
    for (const [n, C] of Object.entries(c.C)) {
      const e = { v: vis(C.g), s: window.__S[n] ?? null };
      if (e.v) {
        e.g = mw(C.g); e.mo = vis(C.mo);
        e.bv = vis(C.bug); e.fv = vis(C.feat); e.mv = vis(C.mo.userData.mesh); e.dv = C.draft ? vis(C.draft) : false;
        if (e.bv) { e.J = {}; for (const [pn, g] of Object.entries(C.bug.userData.rig.J)) if (g.children.some((x) => x.isMesh)) e.J[pn] = mw(g);
          e.mc = C.meshes.map((m) => (m.material === C.wingMat ? 'w' : m.material.type === 'ShaderMaterial' ? 'g' : m.material.type === 'MeshBasicMaterial' ? 's' : '.')).join('');
          e.pv = C.meshes.map((m) => (vis(m) ? '1' : '0')).join('');
          if (C.wingMat) e.wc = r(C.wingMat.color.toArray());
          const J = C.bug.userData.rig.J; const em = (pn) => { const m = J[pn]?.children[0]?.material; return m && m.emissiveIntensity != null ? +m.emissiveIntensity.toPrecision(6) : null; };
          e.emi = { tail: em('tail'), spotsL: em('spotsL') }; }
        if (e.fv) { e.FJ = {}; for (const [pn, g] of Object.entries(C.feat.userData.rig.J)) if (g.children.some((x) => x.isMesh)) e.FJ[pn] = mw(g);
          const FJ = C.feat.userData.rig.J; const fm = (pn) => { const m = FJ[pn]?.children[0]?.material; return m ? { ei: +m.emissiveIntensity.toPrecision(6), em: r(m.emissive.toArray()) } : null; };
          e.femi = { bulb: fm('bulb'), spots: fm('spots') }; }
        if (e.mv) { const mesh = C.mo.userData.mesh; const ia = mesh.instanceMatrix.array, ic = mesh.instanceColor.array, ig = mesh.geometry.attributes.aGlow.array; const N = mesh.count;
          e.mw = mw(C.mo); const P = new Array(N * 3); for (let i = 0; i < N; i++) { P[i * 3] = ia[i * 16 + 12]; P[i * 3 + 1] = ia[i * 16 + 13]; P[i * 3 + 2] = ia[i * 16 + 14]; }
          e.ip = r(P, 7); const sub = []; for (let i = 0; i < N; i += 7) sub.push([i, r(ia.slice(i * 16, i * 16 + 16), 7), r(ic.slice(i * 3, i * 3 + 3), 6), +ig[i].toPrecision(6)]); e.isub = sub; }
        if (e.dv) { const dr = C.draft; e.DJ = {}; for (const [pn, g] of Object.entries(dr.userData.rig.J)) e.DJ[pn] = mw(g);
          e.dn = {}; for (const [pn, g] of Object.entries(dr.userData.rig.J)) { const ln = g.children.find((x) => x.isLineSegments2); if (ln) e.dn[pn] = ln.geometry.instanceCount; }
          let occ = null, ln0 = null, ov = []; dr.traverse((m) => { if (m.isLineSegments2) ln0 = ln0 || m; else if (m.isMesh && m.material?.type === 'MeshBasicMaterial') { occ = occ || m.material; ov.push(m.visible ? 1 : 0); } });
          e.dlo = ln0 ? +ln0.material.opacity.toPrecision(6) : null;
          if (occ) { const sh = { uniforms: {}, vertexShader: '#include <common>\n#include <begin_vertex>', fragmentShader: '#include <common>\nvoid main() {' }; occ.onBeforeCompile(sh);
            e.occ = { cw: occ.colorWrite, op: occ.opacity, front: sh.uniforms.uFront?.value ?? null, vis: ov.join('') }; } }
      }
      out.bugs[n] = e;
    }
    return out;
  };
});

const out = { from, to, rate, q, static: await grabStatic(), samples: [] }; const t0w = Date.now();
const n0 = Math.ceil(from * rate - 1e-6), n1 = Math.floor(to * rate + 1e-6);
for (let n = n0; n <= n1; n++) { const t = n / rate; const s = await page.evaluate(async (tt) => { window.__out = null; window.__S = {}; await window.ENGINE.render(tt); return window.__out; }, t);
  out.samples.push({ t, ...s }); if ((n - n0) % 120 === 0) console.log('t', t.toFixed(3), ((Date.now() - t0w) / 1000).toFixed(0) + 's'); }
out.logs = logs; fs.mkdirSync(path.dirname(path.resolve(A.out)), { recursive: true }); fs.writeFileSync(A.out, JSON.stringify(out)); await browser.close(); srv.kill();
console.log('dump done', out.samples.length, ((Date.now() - t0w) / 1000).toFixed(0) + 's');
