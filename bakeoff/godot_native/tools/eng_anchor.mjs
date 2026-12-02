// Reference dump (NOT used at runtime) for look_bhv.gd's camera anchor port: opens the engine page like
// bakeoff/godot_look/tools/eng_page.mjs, but serves act3/turn.js with one injected line that exposes the turn's setup-time
// motion objects (MO, rig, ...) on globalThis, then reads the constants (figure units, M, landing ends, walkMix view info)
// and samples every hero track's root state x/z. No frame is rendered.  node eng_anchor.mjs --out file.json
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process'; import fs from 'node:fs';
const ENG = '/home/jade/Documents/vibesong/engine';
const require = createRequire(ENG + '/package.json'); const puppeteer = require('puppeteer-core');
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]); return a; }, []));
const port = 9400 + Math.floor(Math.random() * 400);
const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', '--window-size=960,540'], protocolTimeout: 1800000 });
try {
  const page = await browser.newPage(); await page.setViewport({ width: 960, height: 540 });
  page.on('pageerror', (e) => console.log('[pageerror]', e.message));
  page.on('console', (m) => { const s = m.text(); if (m.type() === 'error' || /v44 walk|walk mix|ANCHOR/.test(s)) console.log('[page]', s.slice(0, 400)); });
  await page.setRequestInterception(true);
  page.on('request', async (req) => {
    const u = req.url();
    if (/\/src\/scenes\/act3\/turn\.js(\?|$)/.test(u)) {
      let src = fs.readFileSync(ENG + '/src/scenes/act3/turn.js', 'utf8');
      const hook = 'const hatOff = (t) =>';
      if (!src.includes(hook)) throw new Error('hook not found');
      src = src.replace(hook, 'globalThis.__TURN = { MO, rig, chuteAt, W_LAND, V44, ZOF, aspect, pix2D, endPose: null };\n  ' + hook);
      return req.respond({ status: 200, contentType: 'application/javascript', body: src });
    }
    req.continue();
  });
  const q = 'fig=native&figscale=1.3&figres=2.5&cast=r10&pants=v1&walk=mix&phys=r15&gltf=v7&art2d=pl';
  await page.goto(`http://127.0.0.1:${port}/web/index.html?${q}`, { waitUntil: 'load' });
  await page.waitForFunction(() => !!window.ENGINE);
  await page.evaluate((o) => window.ENGINE.init(o), { show: 'main', width: 960, height: 540, fps: 30, from: 82.3, to: 82.34, look: 'k08b+cs' });
  const ok = await page.evaluate(() => !!globalThis.__TURN);
  console.log('turn exposed:', ok);
  const res = await page.evaluate(() => {
    const X = globalThis.__TURN, MO = X.MO, H = ['jade', 'charlie', 'max'];
    const out = { units: {}, dpm: MO.R.clips.meta?.designPerMetre ?? null, base: {}, view: {}, samples: {} };
    for (const n of H) {
      const v = MO.tr[n], b = Object.getPrototypeOf(v);
      out.units[n] = MO.F[n].unit;
      out.base[n] = { t0: b.t0, t1: b.t1, segs: b.segs.map((s) => ({ kind: s.kind, t0: s.t0, t1: s.t1 })), nS: b.S.length, S0: [b.S[0].t, b.S[0].x, b.S[0].z], go: MO.paths[n].go };
      const mb = v.mb; out.view[n] = { tA: mb.tA, th: mb.th, tauEnd: mb.tauEnd, travel: mb.travel, pathLen: mb.pathLen, r15: mb.r15, warp: mb.warp, phys: mb.phys, t1: v.t1 };
      const ts = []; for (let t = 81.3; t <= 86.6 + 1e-9; t += 1 / 480) ts.push(+t.toFixed(9));
      out.samples[n] = ts.map((t) => { const s = v.state(t), sb = b.state(t); return [t, s.x, s.z, sb.x, sb.z]; });
    }
    out.charlieNHunit = MO.F.charlieNH?.unit ?? null;
    return out;
  });
  fs.writeFileSync(A.out || 'eng_anchor.json', JSON.stringify(res));
  console.log('units', JSON.stringify(res.units), 'dpm', res.dpm, 'base', JSON.stringify(Object.fromEntries(Object.entries(res.base).map(([k, v]) => [k, { t0: v.t0, t1: v.t1, segs: v.segs }]))));
  console.log('view', JSON.stringify(Object.fromEntries(Object.entries(res.view).map(([k, v]) => [k, { tA: v.tA, th: v.th, r15: v.r15 && { S: v.r15.S, th2: v.r15.th2 } }]))));
} finally { await browser.close(); srv.kill(); }
