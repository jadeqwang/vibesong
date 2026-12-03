// (OVL, native_battle) bt_ovl_dump.mjs = st_ovl_dump.mjs (native_stage, unchanged) + for the battle window s160-s356:
//   * the runner's full-frame FLASH quad (core/show.js overlay, e.g. GUARD 117.23 = s303) is a post-world 2D draw: it is in the
//     layer (the matte captures it); check-mode noovl now skips it too (kind 'flash').
//   * meta per frame: the BUG -> FEATURE tag drawn (battle_ui drawV4 -> drawTags(t,'feature'), TAG_V48 'one': the oldest live
//     CONVERT tag, life 1.1 s, t < 119.0), its target bug and the bug's 3D anchor (battle_cast cast.anchor, ENGINE units, read
//     from battle.js's __ST_BTL hook after the frame) + the tag's bbox in the layer (px, y < 760) and the subtitle bbox (y >= 760),
//     so the tag can be re-projected through a different (Godot) camera if it ever diverges from the engine's.
// (db) --only subs: keep only the SmoothSubs bar (dance battle: no typing box, no BUG -> FEATURE tags, no GUARD flash):
//   flock /tmp/vibesong-gpu.lock node bt_ovl_dump.mjs dump out/db/subs 100-356 --only subs
// Usage as st_ovl_dump.mjs (GPU lock!):  flock /tmp/vibesong-gpu.lock node bt_ovl_dump.mjs dump out/bt/ovl 160-356
// (OVL, native_stage) dump the engine's 2D overlays over a window of act 3 as an RGBA layer, by black/white difference matting
// (the generalised successor of v2_ovl_dump.mjs; same method). The engine page is opened with the v4.8b master flags
// (bakeoff/drop_oracle/tools/eng_page.mjs query, look k08b+cs). post.render (the 3D world + post chain) is replaced by a clear to
// black (pass 1) and to white (pass 2); everything the engine draws AFTER the world then blends over a known background:
//   make3D's SmoothSubs bar + cur.ui2d (battle_ui.js canvas: typing box, windows, tags), type/overlay.js canvas quads (舞台),
//   runner flash / fade overlays.     black: B = c*a,  white: Wt = c*a + (1-a)  ->  a = 1 - (Wt - B),  straight c = B / a.
// verse 2's FP crosshair (verse2 cur.ui2d, an FX-unit item) is skipped: before --v2end (107.15+3/30) any post-world scene
// render other than the subtitle mesh's is dropped (--ui2d 1 keeps it).
// Frame index: file o%04d = s, t = (F0 + s)/30 (F0 = round(t0*30), default t0 107.1333 -> F0 3214, the native_stage index).
// Usage (GPU lock!):
//   flock /tmp/vibesong-gpu.lock node st_ovl_dump.mjs dump  <outdir> <s0> <s1> | '1-2,75-159' [--t0 107.1333]
//   flock /tmp/vibesong-gpu.lock node st_ovl_dump.mjs check <outdir> <s,s,..> [mblur]   full_s%04d / noovl_s%04d engine renders
//     (noovl = the overlay draws after the world's post.render are skipped: subtitle mesh scene, battle_ui scene, type canvas quad)
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process'; import fs from 'node:fs';
const ENG = '/home/jade/Documents/vibesong/engine';
const require = createRequire(ENG + '/package.json'); const puppeteer = require('puppeteer-core'); const { PNG } = require('pngjs');
const argv = process.argv.slice(2);
const opt = {}; const pos = [];
for (let i = 0; i < argv.length; i++) { if (argv[i].startsWith('--')) { opt[argv[i].slice(2)] = argv[i + 1]; i++; } else pos.push(argv[i]); }
const mode = pos[0], out = pos[1];
fs.mkdirSync(out, { recursive: true });
const W = 1920, H = 1080, FPS = 30;
const F0 = Math.round(+(opt.t0 ?? 107.1333) * FPS);
const tOf = (s) => (F0 + s) / FPS;
const V2END = +(opt.v2end ?? 107.2);

const port = 9400 + Math.floor(Math.random() * 400);
const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', '--hide-scrollbars', `--window-size=${W},${H}`, '--font-render-hinting=none', '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu', '--disable-gpu-watchdog'], protocolTimeout: 3600000 });
try {
  const page = await browser.newPage(); await page.setViewport({ width: W, height: H });
  page.on('pageerror', (e) => console.log('[pageerror]', e.message));
  page.on('console', (m) => { const s = m.text(); if (m.type() === 'error' || s.includes('[ovl]')) console.log('[page]', s); });
  const q = 'fig=native&figscale=1.3&figres=2.5&cast=r10&pants=v1&walk=mix&phys=r15&gltf=v7&art2d=pl';   // eng_page.mjs (v4.8b master)
  await page.goto(`http://127.0.0.1:${port}/web/index.html?${q}`, { waitUntil: 'load' });
  await page.waitForFunction(() => !!window.ENGINE);
  const mb = mode === 'check' ? +(pos[3] || 0) : 0; const ext = mode === 'check' && mb > 1 ? { mblur: mb, shutter: 0.33 } : {};
  // dump: <s0> <s1>  or  a range list '1-2,75-159';  check: 's,s,..'
const rng = (a) => a.split(',').flatMap((r) => { const [x, y] = r.split('-').map(Number); return Array.from({ length: (y ?? x) - x + 1 }, (_, i) => x + i); });
const sList = mode === 'check' ? pos[2].split(',').map(Number) : pos[3] != null && !pos[2].includes('-') ? rng(`${pos[2]}-${pos[3]}`) : rng(pos[2]);
  const from = tOf(Math.min(...sList)) - 0.05, to = tOf(Math.max(...sList)) + 0.05;
  await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: W, height: H, fps: FPS, from, to, look: 'k08b+cs', ...ext });
  await page.evaluate((keepUi2d, v2end, ONLY) => {
    const E = window.ENGINE, P = E.post, r = E.renderer;
    window.__ovl = { bg: null, noOvl: false, t: 0, inPost: false, afterPost: false, calls: [] };
    const O = window.__ovl;
    const pr = P.render.bind(P);
    O.trace = [];
    P.render = (scene, camera, target) => {
      if (O.traceOn) O.trace.push('POST>' + (target ? target.width + 'x' + target.height + '#' + (target.__id ??= Math.random().toString(36).slice(2, 6)) : 'canvas') + (P._acc ? ':' + P._acc.mode : ''));
      O.inPost = true;
      try {
        if (O.bg == null) return pr(scene, camera, target);
        r.setRenderTarget(target ?? null); r.setClearColor(O.bg, 1); r.clear(true, true, true);
      } finally { O.inPost = false; O.afterPost = true; }
    };
    const rr = r.render.bind(r);
    r.render = (scene, camera) => {
      if (!O.inPost && O.afterPost) {
        const isSubs = !!(scene && scene.children && scene.children.some((c) => c.isMesh && c.geometry && c.geometry.parameters && c.geometry.parameters.width === 1920 && c.geometry.parameters.height === 216));
        const isBui = !!(scene && scene.isScene && scene.children.some((c) => c.isMesh && c.geometry && c.geometry.parameters && c.geometry.parameters.width === 384 && c.geometry.parameters.height === 216));
        const isTypeQuad = !!(scene && scene.isMesh && scene.material && scene.material.uniforms && scene.material.uniforms.map && scene.material.uniforms.map.value && scene.material.uniforms.map.value.isCanvasTexture);
        const isFlash = !!(scene && scene.isMesh && scene.material && scene.material.uniforms && scene.material.uniforms.uC && scene.material.uniforms.uA);   // (bt) runner flash / fade quad
        const kind = isSubs ? 'subs' : isBui ? 'bui' : isTypeQuad ? 'type' : isFlash ? 'flash' : 'other';
        if (O.calls.length < 400) O.calls.push((scene && (scene.name || scene.type)) + ':' + kind);
        if (O.traceOn) { const rt = r.getRenderTarget(); O.trace.push(kind + (kind === 'other' ? '(' + (scene.name || scene.type) + ')' : '') + '>' + (rt ? rt.width + 'x' + rt.height + '#' + (rt.__id ??= Math.random().toString(36).slice(2, 6)) : 'canvas')); }
        if (O.noOvl && kind !== 'other') return;
        if (O.onlySubs && O.bg != null && kind !== 'subs' && kind !== 'other') return;   // (db) --only subs: the SmoothSubs bar alone (no battle_ui typing box / tags, no flash)   // (noovl) only the known overlay draws are skipped (other post-world draws: mblur accumulation etc.)
        if (!keepUi2d && O.bg != null && O.t < v2end && scene && scene.isScene && !isSubs) return;   // verse 2's FP crosshair
      }
      return rr(scene, camera);
    };
    const rd = E.render.bind(E);
    E.render = (t) => { O.t = t; O.afterPost = false; O.calls = []; O.trace = []; return rd(t); };
    window.__fx = (t) => { const R = E.runner; const act = R.entries.filter((e) => e.inst && t >= e.t0 - 1e-9 && t < e.t1).sort((a, b) => a.t0 - b.t0); const top = act[act.length - 1]; const fx = top && top.inst.stage && top.inst.stage.fx; return { entries: act.map((e) => e.id), flash: fx ? fx.flash : 0, fade: fx ? fx.fade : 0 }; };
    O.onlySubs = ONLY === 'subs';
    console.log('[ovl] hooks in');
  }, opt.ui2d === '1', V2END, opt.only || '');

  const grab = async () => Buffer.from(await page.evaluate(() => window.ENGINE.readPixels()), 'base64');   // RGBA, bottom-up rows
  const savePng = (file, buf, flip = true) => { const p = new PNG({ width: W, height: H }); for (let y = 0; y < H; y++) buf.copy(p.data, y * W * 4, (flip ? H - 1 - y : y) * W * 4, ((flip ? H - 1 - y : y) + 1) * W * 4); fs.writeFileSync(file, PNG.sync.write(p)); };
  const tag = (s) => 's' + String(s).padStart(4, '0');

  if (mode === 'dump') {
    const s0 = sList[0], s1 = sList[sList.length - 1]; const meta = [];
    for (const s of sList) {
      const t = tOf(s);
      await page.evaluate((tt) => { window.__ovl.bg = 0x000000; return window.ENGINE.render(tt); }, t); const B = await grab();
      await page.evaluate((tt) => { window.__ovl.bg = 0xffffff; return window.ENGINE.render(tt); }, t); const Wt = await grab();
      const info = await page.evaluate((tt) => {
        const r4 = (v) => Math.round(v * 1e4) / 1e4;
        const CONV = [[113.28, 'firefly'], [114.95, 'moth'], [116.51, 'beetle'], [118.469, 'caterpillar'], [118.659, 'ladybug']];   // battle_ui CONVERT
        const f = Math.round(tt * 30); const live = CONV.filter(([e]) => { const a = (f - Math.round(e * 30)) / 30; return a >= 0 && a < 1.1; });   // since(): frame-quantised age
        let tag = null; const D = globalThis.__ST_BTL;
        if (live.length && tt < 119.0) { const [e, b] = live[0]; let a3 = null; try { const c = D.cast; const p = c.anchor(b, c.C[b].g.position.clone()); a3 = [r4(p.x), r4(p.y), r4(p.z)]; } catch (err) { }
          tag = { target: b, t0: e, anchor3: a3, tw: D && D.last ? r4(D.last.tw) : null }; }
        return { ...window.__fx(tt), calls: window.__ovl.calls, tag }; }, t);
      const tb = [W, H, -1, -1], sb = [W, H, -1, -1]; const o = Buffer.alloc(W * H * 4); let n = 0, x0 = W, y0 = H, x1 = -1, y1 = -1, spread = 0;
      for (let i = 0, px = 0; i < o.length; i += 4, px++) {
        const d0 = Wt[i] - B[i], d1 = Wt[i + 1] - B[i + 1], d2 = Wt[i + 2] - B[i + 2];
        const a = 255 - Math.round((d0 + d1 + d2) / 3); spread = Math.max(spread, Math.max(d0, d1, d2) - Math.min(d0, d1, d2));
        if (a <= 0) continue;
        const k = 255 / a; o[i] = Math.min(255, Math.round(B[i] * k)); o[i + 1] = Math.min(255, Math.round(B[i + 1] * k)); o[i + 2] = Math.min(255, Math.round(B[i + 2] * k)); o[i + 3] = a;
        n++; const x = px % W, y = H - 1 - Math.floor(px / W); if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
        const q = y < 760 ? tb : sb; if (x < q[0]) q[0] = x; if (y < q[1]) q[1] = y; if (x > q[2]) q[2] = x; if (y > q[3]) q[3] = y;
      }
      const f = `${out}/o${String(s).padStart(4, '0')}.png`; savePng(f, o);
      meta.push({ s, t: +t.toFixed(4), file: f.split('/').pop(), px: n, bbox: n ? [x0, y0, x1, y1] : null, tagBox: tb[2] >= 0 ? tb : null, subBox: sb[2] >= 0 ? sb : null, chanSpread: spread, ...info });
      console.log(`s ${s} t ${t.toFixed(3)} px ${n} bbox ${n ? [x0, y0, x1, y1] : '-'} spread ${spread} ${JSON.stringify(info)}`);
      fs.writeFileSync(`${out}/meta_${s0}_${s1}.json`, JSON.stringify(meta, null, 1));
    }
  } else if (mode === 'check') {
    for (const s of sList) {
      const t = tOf(s);
      await page.evaluate(() => { window.__ovl.bg = null; window.__ovl.noOvl = false; });
      await page.evaluate((tt) => window.ENGINE.render(tt), t); savePng(`${out}/full_${tag(s)}.png`, await grab());
      const c1 = await page.evaluate(() => window.__ovl.calls);
      if (opt.trace === '1') { await page.evaluate(() => { window.__ovl.traceOn = true; }); await page.evaluate((tt) => window.ENGINE.render(tt), t);
        const tr = await page.evaluate(() => { window.__ovl.traceOn = false; return window.__ovl.trace; }); fs.writeFileSync(`${out}/trace_${tag(s)}.txt`, tr.join('\n')); }
      await page.evaluate(() => { window.__ovl.noOvl = true; });
      await page.evaluate((tt) => window.ENGINE.render(tt), t); savePng(`${out}/noovl_${tag(s)}.png`, await grab());
      await page.evaluate(() => { window.__ovl.noOvl = false; });
      console.log('check s', s, 't', t.toFixed(4), 'post-world renders', JSON.stringify(Object.entries(c1.reduce((a, c) => (a[c] = (a[c] || 0) + 1, a), {}))));
    }
  }
} finally { await browser.close(); srv.kill(); }
