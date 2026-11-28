// engine_gltf QA: bakeoff-pose-v1 dump of the glTF cast as the ENGINE evaluates it (?gltf=v1). Mirrors bakeoff/godot/scripts/dumper.gd:
// joints = every bone except fingers (HandMiddle1 kept) incl. Spring_*, 120 Hz; surface = fixed random skinned-vertex subset (~3500 per hero,
// >= 150 per hand, dominant-bone labels, sRGB albedo colours) every `surf` samples, CPU-skinned (SkinnedMesh.getVertexPosition); guitars as
// props with their empties + guitar-frame points. World frame = engine world / engine_units_per_m (= bakeoff scene_82_86.json frame).
// GPU draw stubbed (post.render no-op). node dump_gltf.mjs --out file.pose.json.gz [--q "&cast=r10&pants=v1&walk=mix&phys=r15&gltf=v1"]
//   [--from 81.4 --to 86.38 --rate 120 --surf 4 --config engine_gltf]
import { createRequire } from 'node:module'; import fs from 'node:fs'; import zlib from 'node:zlib'; import { spawn } from 'node:child_process';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]); return a; }, []));
const ENG = '/home/jade/Documents/vibesong/engine'; const puppeteer = createRequire(ENG + '/package.json')('puppeteer-core'); const port = 9300 + Math.floor(Math.random() * 300);
const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu'], protocolTimeout: 3600000 });
const page = await browser.newPage(); await page.setViewport({ width: 320, height: 180 });
page.on('console', (m) => { const s = m.text(); if (/gltf|error/i.test(s)) console.log('[page]', s); }); page.on('pageerror', (e) => console.log('[pageerror]', e.message));
const q = A.q || '&cast=r10&pants=v1&walk=mix&phys=r15&gltf=v1';
await page.goto(`http://127.0.0.1:${port}/web/index.html?fig=native&figscale=1.3&figres=2.5${q}&art2d=pl`, { waitUntil: 'load' });
await page.waitForFunction(() => !!window.ENGINE);
const from = +(A.from ?? 81.4), to = +(A.to ?? 86.38), rate = +(A.rate || 120), SE = +(A.surf || 4);
await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: 320, height: 180, fps: 30, from, to: to + 0.04, look: 'k08b+cs' });
await page.evaluate(() => { const P = window.ENGINE.post; P.render = (scene, camera) => { window.__last = { scene, camera }; }; });
await page.evaluate((t) => window.ENGINE.render(t), 84.0);

// ---- setup in page: joints, surface subsets, colours, guitar points
const meta = await page.evaluate(() => {
  const { scene } = window.__last; const GHs = {}; scene.traverse((o) => { if (o.userData?.GH) GHs[o.userData.GH.id] = o.userData.GH; });
  let seed = 1234; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const imgs = new Map(); const pix = (tex, u, v) => { let c = imgs.get(tex); if (!c) { const im = tex.image; const cv = document.createElement('canvas'); cv.width = im.width; cv.height = im.height;
    const g = cv.getContext('2d'); g.drawImage(im, 0, 0); c = { w: im.width, h: im.height, d: g.getImageData(0, 0, im.width, im.height).data }; imgs.set(tex, c); }
    u = u - Math.floor(u); v = v - Math.floor(v); if (tex.flipY) v = 1 - v; const x = Math.min(c.w - 1, Math.floor(u * c.w)), y = Math.min(c.h - 1, Math.floor(v * c.h)); const i = (y * c.w + x) * 4; return [c.d[i], c.d[i + 1], c.d[i + 2]]; };
  const base = (m) => { const c = m.color ? m.color.clone() : null; if (!c) return [255, 255, 255]; const o = {}; c.getRGB(o, 'srgb'); return [o.r * 255, o.g * 255, o.b * 255]; };
  const label = (b) => { while (b.name.startsWith('Spring_') && b.parent?.isBone) b = b.parent; const n = b.name;
    for (const s of ['Left', 'Right']) if (n.startsWith(s + 'Hand') && n !== s + 'Hand') return s + 'Hand'; return n === 'HeadTop_End' ? 'Head' : n; };
  const HAND = ['Hand', 'HandThumb1', 'HandThumb2', 'HandThumb3', 'HandIndex1', 'HandIndex2', 'HandIndex3', 'HandMiddle1', 'HandMiddle2', 'HandMiddle3', 'HandRing1', 'HandRing2', 'HandRing3', 'HandPinky1', 'HandPinky2', 'HandPinky3'];
  const out = {}; window.__D = {};
  for (const [id, H] of Object.entries(GHs)) {
    const bones = Object.values(H.B).filter((b) => !/Thumb|Index|Ring|Pinky/.test(b.name) && !(b.name.includes('HandMiddle') && !b.name.endsWith('Middle1')));
    const hand = []; for (const s of ['Left', 'Right']) for (const k of HAND) if (H.B[s + k]) hand.push(H.B[s + k]);
    const meshes = []; H.model.traverse((o) => { if (o.isSkinnedMesh && !String(o.name).startsWith('hair_hatless')) meshes.push(o); });   // charlie_hair: skip the hatless hair (hidden while the cap is on)
    const pts = [], labels = [], colors = []; const total = meshes.reduce((a, m) => a + m.geometry.attributes.position.count, 0);
    for (const m of meshes) { const g = m.geometry, SI = g.attributes.skinIndex, SW = g.attributes.skinWeight, UV = g.attributes.uv, nv = g.attributes.position.count; const by = {};
      for (let v = 0; v < nv; v++) { let best = 0, bw = -1; for (let k = 0; k < 4; k++) { const w = SW.getComponent(v, k); if (w > bw) { bw = w; best = SI.getComponent(v, k); } }
        const lab = label(m.skeleton.bones[best]); (by[lab] ||= []).push(v); }
      const bc = base(m.material);
      for (const [lab, L] of Object.entries(by)) { let want = Math.ceil(3500 * L.length / total); if (lab.endsWith('Hand')) want = Math.max(want, 150); want = Math.min(want, L.length);
        for (let j = 0; j < want; j++) { const v = L[Math.floor(rnd() * L.length)]; pts.push([m, v]); labels.push(lab);
          let c = bc; if (m.material.map && UV) { const p = pix(m.material.map, UV.getX(v), UV.getY(v)); c = [bc[0] * p[0] / 255, bc[1] * p[1] / 255, bc[2] * p[2] / 255]; }
          colors.push(c.map((x) => Math.round(Math.min(255, Math.max(0, x))))); } } }
    window.__D[id] = { H, bones, hand, pts };
    H.strapQAOn = true;   // (strap_fix) strap() records per-vertex signed gaps vs the skinned surface (cast_gltf_strap.js strapQA)
    const o = { joints: bones.map((b) => b.name), parents: bones.map((b) => (b.parent?.isBone ? b.parent.name : null)), height_m: H.SJ.heroes[id].height_m,
      hand_names: hand.map((b) => b.name), surface: { labels, colors } };
    if (H.guitar) { const gp = []; for (const n of ['grip_neck', 'grip_body', 'strum', 'strap_top', 'strap_bottom', 'body_bottom', 'body_top', 'headstock_end']) if (H.gpts[n]) gp.push(n);
      const gm = []; H.guitar.traverse((x) => { if (x.isMesh) gm.push(x); }); const gpts = [], gl = [], gc = []; let s2 = 99; const r2 = () => { s2 = (s2 * 1664525 + 1013904223) >>> 0; return s2 / 4294967296; };
      for (const m of gm) { const P = m.geometry.attributes.position; const bc = base(m.material); for (let j = 0; j < Math.min(600, P.count); j++) { const v = Math.floor(r2() * P.count); gpts.push([m, v]); gl.push(m.name); gc.push(bc.map(Math.round)); } }
      window.__D[id].g = { names: gp, gpts };
      o.guitar = { kind: { max: 'strat', charlie: 'acoustic' }[id], names: [...gp, 'g_origin', 'g_xtip', 'g_ytip', 'g_ztip'], surface: { labels: gl, colors: gc },
        hat: H.tm.marks?.hat_main?.window || null }; }
    if (H.fret) o.fret = { on: H.fret.on, labels: H.fret.labels, chord: H.fret.P.chord, guitar: H.fret.P.guitar, targets: H.fret.P.targets, thumb_style: H.fret.P.thumb_style, side: H.fret.side };   // (fret_hold)
    out[id] = o;
  }
  return { heroes: out, U: Object.values(GHs)[0].U, ground: Object.values(GHs)[0].ground };
});

const grab = (t, surf) => page.evaluate((t, surf) => {
  const { scene } = window.__last; scene.updateMatrixWorld(true); const D = window.__D; const U = Object.values(D)[0].H.U;
  const r = (x) => Math.round(x * 1e4) / 1e4; const vis = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
  const wp = (o) => { const e = o.matrixWorld.elements; return [r(e[12] / U), r(e[13] / U), r(e[14] / U)]; };
  const out = {};
  for (const [id, d] of Object.entries(D)) { const on = vis(d.H.outer); const o = { pos: d.bones.map((b) => (on ? wp(b) : [null, null, null])), hand: d.hand.map((b) => (on ? wp(b) : [null, null, null])) };
    if (surf) { const tv = d.H.outer.position.clone(); o.surf = d.pts.map(([m, i]) => { if (!on) return [null, null, null]; m.getVertexPosition(i, tv); tv.applyMatrix4(m.matrixWorld); return [r(tv.x / U), r(tv.y / U), r(tv.z / U)]; }); }
    if (d.g) { const gt = d.H.guitar; const tv = gt.position.clone();
      const gw = (x, y, z) => { tv.set(x, y, z).applyMatrix4(gt.matrixWorld); return [r(tv.x / U), r(tv.y / U), r(tv.z / U)]; };   // guitar-local metres -> world
      o.g = [...d.g.names.map((n) => wp(d.H.gpts[n])), gw(0, 0, 0), gw(0.1, 0, 0), gw(0, 0.1, 0), gw(0, 0, 0.1)];
      if (!on) o.g = o.g.map(() => [null, null, null]);
      if (surf && on && d.H.strap && d.H.strapQA) { const P = d.H.strap.geometry.attributes.position, M = d.H.node.matrixWorld; const sp = [];   // (strap_fix)
        for (let i = 0; i < P.count; i++) { tv.fromBufferAttribute(P, i).applyMatrix4(M); sp.push([r(tv.x / U), r(tv.y / U), r(tv.z / U)]); }
        o.strap = { rows: d.H.strapQA.rows, pos: sp, gap: Array.from(d.H.strapQA.gap, (x) => Math.round(x * 1e4) / 1e4) }; }
      if (surf) o.gs = d.g.gpts.map(([m, i]) => { if (!on) return [null, null, null]; tv.fromBufferAttribute(m.geometry.attributes.position, i).applyMatrix4(m.matrixWorld); return [r(tv.x / U), r(tv.y / U), r(tv.z / U)]; }); }
    if (d.H.fret) o.fret = on ? d.H.fret.samples().map((v) => [r(v.x / U), r(v.y / U), r(v.z / U)]) : [];   // (fret_hold) fretting-hand skin samples
    out[id] = o; }
  return out; }, t, surf);

const C = {}; for (const [id, h] of Object.entries(meta.heroes)) C[id] = { t: [], pos: [], hand: [], st: [], sp: [], gt: [], gp: [], gst: [], gsp: [], fret: [] };
const n0 = Math.round(from * rate), n1 = Math.round(to * rate); const t0w = Date.now();
for (let k = n0; k <= n1; k++) { const t = k / rate, surf = (k - n0) % SE === 0;
  await page.evaluate((tt) => window.ENGINE.render(tt), t); const g = await grab(t, surf);
  for (const [id, o] of Object.entries(g)) { const c = C[id]; c.t.push(+t.toFixed(5)); c.pos.push(o.pos); c.hand.push(o.hand); if (o.fret) c.fret.push(o.fret); if (surf) { c.st.push(+t.toFixed(5)); c.sp.push(o.surf); }
    if (o.g) { c.gt.push(+t.toFixed(5)); c.gp.push(o.g); if (surf) { c.gst.push(+t.toFixed(5)); c.gsp.push(o.gs); } }
    if (o.strap) { (c.str ||= { t: [], rows: o.strap.rows, pos: [], gap: [] }); c.str.t.push(+t.toFixed(5)); c.str.pos.push(o.strap.pos); c.str.gap.push(o.strap.gap); } }
  if ((k - n0) % 120 === 0) console.log('t', t.toFixed(3), ((Date.now() - t0w) / 1000).toFixed(0) + 's');
}
// guitar shapes in the guitar-local frame: same table as bakeoff/godot/scripts/dumper.gd GSHAPE (data copied, for guitar_qa)
const GSHAPE = { strat: { body: { cx: 0.0, a: 0.227, b: 0.165, z0: -0.0225, z1: 0.0285 }, neck: { x0: 0.11, x1: 0.70, zc: 0.017, r: 0.022 }, strum_zone: { x0: -0.11, x1: 0.09, y: 0.035 }, strings_z: 0.040, nut_x: 0.60 },
  acoustic: { body: { cx: 0.0, a: 0.25, b: 0.195, z0: -0.05, z1: 0.05 }, neck: { x0: 0.24, x1: 0.713, zc: 0.042, r: 0.024 }, strum_zone: { x0: -0.04, x1: 0.16, y: 0.04 }, strings_z: 0.062, nut_x: 0.62 } };
const doc = { format: 'bakeoff-pose-v1', source: 'vibesong three.js engine ?gltf=v1 (src/core/heromodels/cast_gltf.js: port of bakeoff/godot hero.gd)', config: A.config || 'engine_gltf',
  units: 'm', up: '+Y', handedness: 'right', time: 'song seconds', ground_y: 0.0, characters: {}, props: {} };
for (const id of ['jade', 'max', 'charlie']) { const h = meta.heroes[id], c = C[id]; if (!h) continue;
  doc.characters[id] = { joints: h.joints, parents: h.parents, t: c.t, pos: c.pos, height_m: h.height_m, surface: { labels: h.surface.labels, colors: h.surface.colors, t: c.st, pos: c.sp },
    extra: { hand: { names: h.hand_names, pos: c.hand } } };
  if (h.fret) doc.characters[id].extra.fret = { ...h.fret, pos: c.fret };   // (fret_hold) bakeoff/qa/fret_qa.py
  if (h.guitar) { const nm = h.guitar.names; const caps = [];
    if (nm.includes('body_top') && nm.includes('headstock_end')) caps.push({ name: 'neck', a: 'body_top', b: 'headstock_end', radius: 0.03 });
    if (nm.includes('body_bottom') && nm.includes('body_top')) caps.push({ name: 'body_core', a: 'body_bottom', b: 'body_top', radius: 0.06 });
    doc.props['guitar_' + id] = { kind: 'guitar', owner: id, t: c.gt, points: { names: nm, pos: c.gp }, capsules: caps, grips: { LeftHand: ['grip_neck'], RightHand: ['strum', 'grip_body'] }, grip_radius_m: 0.12,
      guitar_shape: GSHAPE[h.guitar.kind] || {}, fretting_hand: 'LeftHand', strumming_hand: 'RightHand', free_windows: id === 'charlie' && h.guitar.hat ? { RightHand: [h.guitar.hat] } : {},
      surface: { labels: h.guitar.surface.labels, colors: h.guitar.surface.colors, t: c.gst, pos: c.gsp } };
    if (c.str) doc.props['guitar_' + id].strap = c.str; } }   // (strap_fix) ribbon vertices (rows across) + engine signed gap per vertex
const js = JSON.stringify(doc); fs.writeFileSync(A.out, A.out.endsWith('.gz') ? zlib.gzipSync(js) : js);
await browser.close(); srv.kill(); console.log('dump done', n1 - n0 + 1, 'samples', ((Date.now() - t0w) / 1000).toFixed(0) + 's ->', A.out);
