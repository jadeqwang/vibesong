// (OVL, native_verse2) dump the engine's 2D overlays over act-3 verse 2 as an RGBA layer, by black/white difference matting.
// The engine page is opened with the v4.8b master flags (fig native, figscale 1.3, figres 2.5, look k08b+cs); post.render (the
// 3D world + post chain) is replaced by a clear to black (pass 1) and to white (pass 2). Everything the engine draws AFTER the
// world (act3/common.js SmoothSubs bar, type.zhan's canvas quad, runner flash/fade) then blends over a known background:
//   black: B = c*a,  white: Wt = c*a + (1-a)  ->  a = 1 - (Wt - B),  straight c = B / a.
// The FP crosshair (verse2_r5 cur.ui2d, an FX-unit item) is skipped by default (--ui2d 1 keeps it; --only-ui2d 1 dumps just it).
// Usage (GPU lock!):
//   flock /tmp/vibesong-gpu.lock node v2_ovl_dump.mjs dump  <outdir> [k0 k1]           frames o%04d.png, t = 94.2 + k/30, file index k+1
//   flock /tmp/vibesong-gpu.lock node v2_ovl_dump.mjs check <outdir> <t,t,..> [mblur]   full / no-overlay engine renders at t (for the parity check)
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process'; import fs from 'node:fs';
const ENG = '/home/jade/Documents/vibesong/engine';
const require = createRequire(ENG + '/package.json'); const puppeteer = require('puppeteer-core'); const { PNG } = require('pngjs');
const argv = process.argv.slice(2); const mode = argv[0], out = argv[1];
const opt = Object.fromEntries(argv.filter((a) => a.startsWith('--')).map((a, i, arr) => [a.slice(2), argv[argv.indexOf(a) + 1]]));
const pos = argv.filter((a, i) => !a.startsWith('--') && !(i > 0 && argv[i - 1].startsWith('--')));
fs.mkdirSync(out, { recursive: true });
const W = 1920, H = 1080, T0 = 94.2, FPS = 30;

const port = 9400 + Math.floor(Math.random() * 400);
const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', '--hide-scrollbars', `--window-size=${W},${H}`, '--font-render-hinting=none', '--use-angle=vulkan', '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu', '--disable-gpu-watchdog'], protocolTimeout: 3600000 });
try {
  const page = await browser.newPage(); await page.setViewport({ width: W, height: H });
  page.on('pageerror', (e) => console.log('[pageerror]', e.message));
  page.on('console', (m) => { const s = m.text(); if (m.type() === 'error' || s.includes('[ovl]')) console.log('[page]', s); });
  // the v4.8b master's flags (docs/RESUME.md 1080p master: --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --mblur 8 --shutter 0.33)
  await page.goto(`http://127.0.0.1:${port}/web/index.html?fig=native&figscale=1.3&figres=2.5`, { waitUntil: 'load' });
  await page.waitForFunction(() => !!window.ENGINE);
  const mb = +(pos[3] || 0); const ext = mode === 'check' && mb > 1 ? { mblur: mb, shutter: 0.33 } : {};
  await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: W, height: H, fps: FPS, from: T0, to: 107.2, look: 'k08b+cs', ...ext });
  await page.evaluate((keepUi2d) => {
    const E = window.ENGINE, P = E.post, r = E.renderer, R = E.runner;
    const uiScenes = new Set(R.entries.filter((e) => e.inst && e.inst.ui).map((e) => e.inst.ui));
    const v2 = R.entries.find((e) => e.id === 'act3.verse2').inst;
    window.__ovl = { bg: null, ui2d: keepUi2d, onlyUi2d: false, noSubs: false, ui2dSeen: false };
    const O = window.__ovl;
    const pr = P.render.bind(P);
    P.render = (scene, camera, target) => {
      if (O.bg == null) return pr(scene, camera, target);
      r.setRenderTarget(target ?? null); r.setClearColor(O.bg, 1); r.clear(true, true, true);
    };
    const rr = r.render.bind(r);
    r.render = (scene, camera) => {
      if (scene && scene.isScene && !uiScenes.has(scene) && O.bg != null) {   // a scene drawn after the world that is not the subtitle UI: verse2's ui2d (FP crosshair)
        O.ui2dSeen = true; if (!O.ui2d && !O.onlyUi2d) return;
      } else if (O.onlyUi2d && O.bg != null) return;
      return rr(scene, camera);
    };
    const ss = v2.smooth.set.bind(v2.smooth);
    v2.smooth.set = (c, p) => { if (O.noSubs) { v2.smooth.mesh.visible = false; return; } return ss(c, p); };
    window.__noType = (on) => { for (const e of R.entries) if (String(e.id).startsWith('type.zhan')) { if (on) { e._inst = e._inst || e.inst; e.inst = null; } else if (e._inst) e.inst = e._inst; } };
    window.__fx = (t) => { const act = R.entries.filter((e) => e.inst && t >= e.t0 - 1e-9 && t < e.t1).sort((a, b) => a.t0 - b.t0); const top = act[act.length - 1]; const fx = top && top.inst.stage && top.inst.stage.fx; return { top: top && top.id, flash: fx ? fx.flash : 0, fade: fx ? fx.fade : 0 }; };
    console.log('[ovl] hooks in; ui scenes', uiScenes.size);
  }, opt.ui2d === '1');
  if (opt['only-ui2d'] === '1') await page.evaluate(() => { window.__ovl.onlyUi2d = true; });

  const grab = async () => Buffer.from(await page.evaluate(() => window.ENGINE.readPixels()), 'base64');   // RGBA, bottom-up rows
  const savePng = (file, buf, flip = true) => { const p = new PNG({ width: W, height: H }); for (let y = 0; y < H; y++) buf.copy(p.data, y * W * 4, (flip ? H - 1 - y : y) * W * 4, ((flip ? H - 1 - y : y) + 1) * W * 4); fs.writeFileSync(file, PNG.sync.write(p)); };

  if (mode === 'dump') {
    const k0 = +(pos[2] ?? 0), k1 = +(pos[3] ?? 388); const meta = [];
    for (let k = k0; k <= k1; k++) {
      const t = T0 + k / FPS;
      await page.evaluate(() => { window.__ovl.ui2dSeen = false; });
      await page.evaluate((tt) => { window.__ovl.bg = 0x000000; return window.ENGINE.render(tt); }, t); const B = await grab();
      await page.evaluate((tt) => { window.__ovl.bg = 0xffffff; return window.ENGINE.render(tt); }, t); const Wt = await grab();
      const info = await page.evaluate((tt) => ({ ...window.__fx(tt), ui2d: window.__ovl.ui2dSeen }), t);
      const o = Buffer.alloc(W * H * 4); let n = 0, x0 = W, y0 = H, x1 = -1, y1 = -1, spread = 0;
      for (let i = 0, px = 0; i < o.length; i += 4, px++) {
        const d0 = Wt[i] - B[i], d1 = Wt[i + 1] - B[i + 1], d2 = Wt[i + 2] - B[i + 2];
        const a = 255 - Math.round((d0 + d1 + d2) / 3); spread = Math.max(spread, Math.max(d0, d1, d2) - Math.min(d0, d1, d2));
        if (a <= 0) continue;
        const s = 255 / a; o[i] = Math.min(255, Math.round(B[i] * s)); o[i + 1] = Math.min(255, Math.round(B[i + 1] * s)); o[i + 2] = Math.min(255, Math.round(B[i + 2] * s)); o[i + 3] = a;
        n++; const x = px % W, y = H - 1 - Math.floor(px / W); if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
      }
      const f = `${out}/o${String(k + 1).padStart(4, '0')}.png`; savePng(f, o);
      meta.push({ k, t: +t.toFixed(4), file: f.split('/').pop(), px: n, bbox: n ? [x0, y0, x1, y1] : null, chanSpread: spread, ...info });
      if (k % 10 === 0 || k === k1) { console.log(`k ${k} t ${t.toFixed(3)} px ${n} bbox ${n ? [x0, y0, x1, y1] : '-'} spread ${spread} ${JSON.stringify(info)}`); fs.writeFileSync(`${out}/meta_${k0}_${k1}.json`, JSON.stringify(meta, null, 1)); }
    }
  } else if (mode === 'check') {
    for (const t of pos[2].split(',').map(Number)) {
      await page.evaluate(() => { window.__ovl.bg = null; window.__ovl.noSubs = false; window.__noType(false); });
      await page.evaluate((tt) => window.ENGINE.render(tt), t); savePng(`${out}/full_t${t.toFixed(3)}.png`, await grab());
      await page.evaluate(() => { window.__ovl.noSubs = true; window.__noType(true); });
      await page.evaluate((tt) => window.ENGINE.render(tt), t); savePng(`${out}/noovl_t${t.toFixed(3)}.png`, await grab());
      await page.evaluate(() => { window.__ovl.noSubs = false; window.__noType(false); });
      console.log('check t', t);
    }
  }
} finally { await browser.close(); srv.kill(); }
