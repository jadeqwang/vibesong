// (OVL, dance battle) the 2D game UI of the dance battle s100-s356 (DANCE_BRIEF.md "OVL"): the menu bookend (bar 67: FIGHT greyed,
// bonk, the cursor lands on DANCE, confirm flash), the SYNC meter (top centre), rating pops (OFF BEAT / LOOP / MISS / LAG / GLITCH /
// GOOD / PERFECT) anchored to the bugs / heroes, the ◀◀ REWIND badge. Drawn exactly like engine/src/show/battle_ui.js: ONE 384x216
// canvas, the engine's Fusion Pixel fonts (core/text.js raster), battle_ui's win() window style and palette; scaled x5 nearest later
// (tools/db_ovl_build.py). Pure function of the OUTPUT frame s (after the rewind edit; t = 107.1333 + s/30).
// Timing: tools/db_ovl_events.json. Anchors (optional; per-shot fallbacks in the events file until they exist):
//   --cams out/db/cams.json        W:  { "frames": { "<s>": { "pos": [x,y,z], "tgt": [x,y,z] | "basis": [[X],[Y],[Z]] (camera axes, looks
//                                       down -Z), "fov": vertical deg, "aspect": w/h } } }   (also accepted: a list of { "s": .., ... })
//   --anchors a.json,b.json        FXB bug heads / CAST hero heads: { "frames": { "<s>": { "firefly": [x,y,z], "jade": [x,y,z], .. } } }
//                                       (same world units as cams.json; the head TOP: the pop sits just above it)
//   --anchors-notrip c.json,..     the --db_notrip variant's anchors (used for the frames after the rewind; default: --anchors)
// No GPU needed (2D canvas only; no lock). Usage:
//   node tools/db_ui.mjs out/db/ui [--cams ..] [--anchors ..] [--s 100-356]     -> out/db/ui/u%04d.png (384x216 RGBA) + ui_meta.json
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path';
const ENG = '/home/jade/Documents/vibesong/engine';
const require = createRequire(ENG + '/package.json'); const puppeteer = require('puppeteer-core');
const HERE = path.dirname(new URL(import.meta.url).pathname);
const argv = process.argv.slice(2); const opt = {}; const pos = [];
for (let i = 0; i < argv.length; i++) { if (argv[i].startsWith('--')) { opt[argv[i].slice(2)] = argv[i + 1]; i++; } else pos.push(argv[i]); }
const OUT = pos[0] || path.join(HERE, '../out/db/ui'); fs.mkdirSync(OUT, { recursive: true });
const EV = JSON.parse(fs.readFileSync(opt.events || path.join(HERE, 'db_ovl_events.json'), 'utf8'));
const [S0, S1] = (opt.s || '100-356').split('-').map(Number);
const tOf = (s) => (3214 + s) / 30;

// ------------------------------------------------------------------ anchors: 3D -> normalized screen through the per-frame camera
const loadFrames = (f) => { if (!f || !fs.existsSync(f)) return null; const j = JSON.parse(fs.readFileSync(f, 'utf8')); const fr = j.frames ?? j;
  if (Array.isArray(fr)) return Object.fromEntries(fr.map((e) => [String(e.s), e])); return fr; };
const merge = (list) => { const out = {}; let any = false; for (const f of (list || '').split(',').filter(Boolean)) { const fr = loadFrames(f); if (!fr) { console.log('[db_ui] anchors missing:', f); continue; } any = true;
  for (const [s, a] of Object.entries(fr)) out[s] = { ...(out[s] || {}), ...a }; } return any ? out : null; };
const CAMS = loadFrames(opt.cams); const ANC = merge(opt.anchors); const ANC_NT = merge(opt['anchors-notrip']) || ANC;
if (opt.cams && !CAMS) console.log('[db_ui] cams missing:', opt.cams);
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], nrm = (a) => { const l = Math.hypot(...a) || 1; return a.map((x) => x / l); };
function project(cam, p) {
  let R, U, F;
  if (cam.basis) { R = cam.basis[0]; U = cam.basis[1]; F = cam.basis[2].map((x) => -x); }
  else { F = nrm(sub(cam.tgt, cam.pos)); R = nrm(cross(F, [0, 1, 0])); U = cross(R, F); }
  const d = sub(p, cam.pos); const z = dot(d, F); if (z <= 1e-6) return null;
  const th = Math.tan((cam.fov * Math.PI / 180) / 2), asp = cam.aspect || 16 / 9;
  return [(dot(d, R) / (z * th * asp) + 1) / 2, (1 - dot(d, U) / (z * th)) / 2];
}
const shotOf = (s) => { let k = EV.shots[0][1]; for (const [s0, n] of EV.shots) if (s >= s0) k = n; return k; };
const RW = EV.rewind;
function anchorUV(s, id) {
  const A = s > RW.s1 ? ANC_NT : ANC; const cam = CAMS && CAMS[String(s)]; const a = A && A[String(s)] && A[String(s)][id];
  if (cam && a) return { uv: project(cam, a), src: '3d' };
  return { uv: EV.fallback[shotOf(s)][id] || null, src: 'fallback' };
}

// ------------------------------------------------------------------ per-frame state (pure)
const frames = [];
for (let s = S0; s <= S1; s++) {
  const t = tOf(s); const rew = s >= RW.s0 && s <= RW.s1; const tRw0 = tOf(RW.s0), tRw1 = tOf(RW.s1);
  const pops = [];
  if (!rew) for (const [t0, text, target, kind] of EV.pops) {
    const life = kind === 'big' ? EV.bigLife : EV.popLife; const age = Math.round((t - t0) * 30) / 30;   // frame-quantised like T.since
    if (t < t0 - 1e-6 || age >= life) continue;
    if (s > RW.s1 && t0 < tRw0) continue;   // the rewind clears the board
    let uv = null, src = 'line';
    if (target === 'line') uv = [0.5, 0.24]; else ({ uv, src } = anchorUV(s, target));
    if (uv) pops.push({ text, kind, age, life, u: uv[0], v: uv[1], target, src, t0 });
  }
  frames.push({ s, t, rew, pops, rwK: rew ? (s - RW.s0 + 1) / (RW.s1 - RW.s0 + 1) : 0, tRw0, tRw1 });
}

// ------------------------------------------------------------------ draw in the engine page (fonts + raster from core/text.js)
const port = 9400 + Math.floor(Math.random() * 400);
const srv = spawn('node', ['render.js', '--serve', '--port', String(port)], { cwd: ENG, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
const browser = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', '--font-render-hinting=none'] });
try {
  const page = await browser.newPage(); page.on('pageerror', (e) => console.log('[pageerror]', e.message));
  page.on('console', (m) => { if (m.type() === 'error') console.log('[page]', m.text()); });
  await page.goto(`http://127.0.0.1:${port}/package.json`);
  await page.setContent(`<!doctype html><html><head><script type="importmap">{ "imports": { "three": "/node_modules/three/build/three.module.js", "three/addons/": "/node_modules/three/examples/jsm/" } }</script></head><body></body></html>`);
  await page.evaluate(async (EV) => {
    const { raster, loadFonts } = await import('/src/core/text.js'); await loadFonts(['fp12', 'fp10', 'fp8']);
    const LW = 384, LH = 216, BAND_B = LH - 3;
    const NAVY0 = '#0d1022', NAVY1 = '#161b38', SLATE_HI = '#5a6080', GOLD = '#f5c542', GOLD_HI = '#ffe58a', WHITE = '#ffffff', RED = '#ff4d6d', LIME = '#b6e84a';
    const SH = { dx: 1, dy: -1, color: NAVY0 };
    const RC = new Map(); const R = (spec) => { const k = JSON.stringify(spec); let r = RC.get(k); if (!r) { r = raster(JSON.parse(k)); RC.set(k, r); } return r; };
    const cv = document.createElement('canvas'); cv.width = LW; cv.height = LH; const g = cv.getContext('2d'); g.imageSmoothingEnabled = false;
    const fill = (x0, y0, x1, y1, c) => { g.fillStyle = c; g.fillRect(x0, y0, x1 - x0 + 1, y1 - y0 + 1); };
    const outline = (x0, y0, x1, y1, c) => { fill(x0, y0, x1, y0, c); fill(x0, y1, x1, y1, c); fill(x0, y0, x0, y1, c); fill(x1, y0, x1, y1, c); };
    const win = (x0, y0, x1, y1, { border = WHITE, bg = NAVY1, alpha = 0.92 } = {}) => {   // battle_ui.js win()
      g.globalAlpha = alpha; fill(x0, y0, x1, y1, bg); g.globalAlpha = 1;
      outline(x0, y0, x1, y1, NAVY0); outline(x0 + 1, y0 + 1, x1 - 1, y1 - 1, border); outline(x0 + 2, y0 + 2, x1 - 2, y1 - 2, SLATE_HI); };
    const txt = (x, y, text, font, color, o = {}) => { const r = R({ text, font, color, shadow: o.shadow === false ? undefined : SH, ...(o.spec || {}) }); g.drawImage(r.canvas, Math.round(x), Math.round(y)); return r; };
    const easeOut = (u) => 1 - Math.pow(1 - Math.min(1, Math.max(0, u)), 3);
    const F = (t) => Math.round(t * 30);   // frame number of a song time
    // SYNC value at output frame (eases 3 frames into each step; the rewind runs it back to syncBack; after it: syncBack + later steps)
    function syncAt(f) {
      if (f.rew) { const at = syncAt({ ...f, s: EV.rewind.s0 - 1, t: f.tRw0 - 1 / 30, rew: false }).v; return { v: at + (EV.rewind.syncBack - at) * f.rwK, drop: false }; }
      const list = f.s > EV.rewind.s1 ? [...EV.sync.filter(([te]) => te < f.tRw0), [f.tRw0, EV.rewind.syncBack], ...EV.sync.filter(([te]) => te > f.tRw1)] : EV.sync;
      let v = 0, prev = 0, tv = -1;
      for (const [te, val] of list) if (F(te) <= F(f.t)) { prev = v; v = val; tv = te; }
      const k = Math.min(1, (F(f.t) - F(tv) + 1) / 3);
      return { v: prev + (v - prev) * k, drop: v < prev && F(f.t) - F(tv) < 3 };
    }
    window.__drawUI = (f) => {
      g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, LW, LH);
      const M = EV.menu, t = f.t, fr = F(t);
      // ---- the menu bookend (bar 67)
      if (fr >= F(M.open) && fr < F(M.close)) {
        const x0 = 8, x1 = 78, y1 = BAND_B, y0full = y1 - 31; const op = fr - F(M.open);
        const y0 = op === 0 ? y1 - 12 : op === 1 ? y1 - 24 : y0full;
        const bonkF = fr - F(M.bonk); const shake = bonkF >= 0 && bonkF < 4 ? [1, -1, 1, 0][bonkF] : 0;
        const conf = fr >= F(M.confirm);
        g.save(); g.translate(shake, 0);
        win(x0, y0, x1, y1, { border: conf ? GOLD_HI : WHITE });
        if (op >= 2) {
          const rows = [['FIGHT', y0 + 6], ['DANCE', y0 + 17]];
          const cur = fr < F(M.cursorFight) ? null : fr < F(M.dance) ? 'FIGHT' : 'DANCE';
          for (const [it, y] of rows) {
            if (it === 'FIGHT') {
              const hit = bonkF >= 0 && bonkF < 3;
              const r = txt(x0 + 14, y, 'FIGHT', 'fp8', hit ? RED : '#6b6b72');
              if (bonkF >= 0) { fill(x0 + 13, y + 4, x0 + 14 + r.w - 1, y + 4, RED); }
              if (bonkF >= 0 && fr < F(M.dance)) txt(x0 + 16 + r.w, y, '✕', 'fp8', RED);
            } else {
              const flash = conf && (fr - F(M.confirm)) % 2 === 0;
              if (conf) fill(x0 + 12, y - 1, x1 - 5, y + 9, flash ? GOLD : NAVY0);
              txt(x0 + 14, y, 'DANCE', 'fp8', conf ? (flash ? NAVY0 : GOLD_HI) : cur === 'DANCE' ? GOLD_HI : WHITE, conf && flash ? { shadow: false } : {});
            }
            if (cur === it) txt(x0 + 5 - (bonkF >= 0 && bonkF < 2 && it === 'FIGHT' ? 2 : 0), y, '▶', 'fp8', GOLD);
          }
        }
        g.restore();
      }
      // ---- SYNC meter
      if (fr >= F(EV.meterIn)) {
        const { v, drop } = syncAt(f); const n = Math.round(v);
        const w = 104, x0 = Math.round(LW / 2 - w / 2), y0 = 4, x1 = x0 + w, y1 = y0 + 15;
        win(x0, y0, x1, y1);
        txt(x0 + 6, y0 + 4, 'SYNC', 'fp8', WHITE);
        const bx0 = x0 + 30, bx1 = x0 + 76, by0 = y0 + 5, by1 = y0 + 10;
        fill(bx0 - 1, by0 - 1, bx1 + 1, by1 + 1, NAVY0); fill(bx0, by0, bx1, by1, '#2a2f4a');
        const col = drop || f.rew ? (fr % 2 ? RED : WHITE) : n >= 99 ? (fr % 4 < 2 ? GOLD_HI : WHITE) : n < 30 ? RED : n < 70 ? GOLD : LIME;
        const fw = Math.round((bx1 - bx0 + 1) * Math.min(1, v / 100)); if (fw > 0) fill(bx0, by0, bx0 + fw - 1, by1, col);
        const r = R({ text: n + '%', font: 'fp8', color: n >= 99 ? GOLD_HI : WHITE, shadow: SH }); g.drawImage(r.canvas, x1 - 5 - r.w, y0 + 4);
      }
      // ---- rating pops (rhythm-game: white on the hit frame, rise 6 px, blink out)
      for (const p of f.pops) {
        const big = p.kind === 'big';
        const col = p.age < 1 / 60 ? WHITE : p.kind === 'bad' ? RED : p.kind === 'good' ? LIME : GOLD_HI;
        if (p.age > p.life - 0.15 && fr % 2) continue;
        const r = R({ text: p.text, font: 'fp12', size: big ? 24 : 12, color: col, outline: NAVY0, outline8: true });
        const rise = Math.round(6 * easeOut(p.age / 0.25));
        let x = Math.round(p.u * LW - r.w / 2), y = Math.round(p.v * LH - r.h - 4 - rise);
        x = Math.max(4, Math.min(LW - r.w - 4, x)); y = Math.max(22, Math.min(150 - r.h, y));
        g.drawImage(r.canvas, x, y);
      }
      // ---- ◀◀ REWIND badge
      if (f.rew) { const r = R({ text: EV.rewind.label, font: 'fp12', color: WHITE, outline: NAVY0, outline8: true }); g.drawImage(r.canvas, 10, 8); }
      return cv.toDataURL('image/png');
    };
  }, EV);
  const meta = [];
  for (const f of frames) {
    const url = await page.evaluate((ff) => window.__drawUI(ff), f);
    fs.writeFileSync(path.join(OUT, 'u' + String(f.s).padStart(4, '0') + '.png'), Buffer.from(url.split(',')[1], 'base64'));
    meta.push({ s: f.s, t: +f.t.toFixed(4), rew: f.rew, pops: f.pops.map((p) => ({ text: p.text, target: p.target, src: p.src, uv: [+p.u.toFixed(4), +p.v.toFixed(4)] })) });
  }
  fs.writeFileSync(path.join(OUT, 'ui_meta.json'), JSON.stringify({ cams: opt.cams || null, anchors: opt.anchors || null, frames: meta }, null, 1));
  const src = meta.flatMap((m) => m.pops.map((p) => p.src)); console.log(`[db_ui] ${meta.length} frames -> ${OUT} (pop-frames: ${src.filter((x) => x === '3d').length} 3d, ${src.filter((x) => x === 'fallback').length} fallback)`);
} finally { await browser.close(); srv.kill(); }
