// headless check of docs/pages/godot_look_local/index.html: videos load, X/Y + cam switching shows the expected clip, guess/reveal works, images load
import { createRequire } from 'node:module'; const require = createRequire('/home/jade/Documents/vibesong/engine/package.json'); const puppeteer = require('puppeteer-core');
const b = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', '--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'] });
const p = process.argv[2]; const pg = await b.newPage(); const errs = []; pg.on('pageerror', (e) => errs.push(e.message)); pg.on('requestfailed', (r) => errs.push('fail ' + r.url()));
await pg.setViewport({ width: 1100, height: 900 }); await pg.goto('file://' + p, { waitUntil: 'load' }); await new Promise((r) => setTimeout(r, 6000));
const r = await pg.evaluate(async () => { const sleep = (ms) => new Promise((r) => setTimeout(r, ms)); const v = [...document.querySelectorAll('video')];
  const shown = () => v.filter((x) => getComputedStyle(x).visibility !== 'hidden').map((x) => x.src.split('/').pop().split('?')[0]);
  const out = { videos: v.length, notReady: v.filter((x) => x.readyState < 2).map((x) => x.src.split('/').pop()), steps: [] };
  for (const id of ['by', 'ct', 'bx', 'cs']) { document.getElementById(id).click(); await sleep(1500); out.steps.push(id + ' -> ' + shown().join(',') + ' | ' + document.querySelector('.stage div').textContent); }
  document.getElementById('gx').click(); await sleep(200); out.reveal = document.getElementById('reveal').textContent; out.log = document.getElementById('log').textContent;
  out.brokenImgs = [...document.images].filter((i) => !i.naturalWidth).map((i) => i.src.split('/').pop()); out.ver = document.querySelector('.ver').textContent; return out; });
console.log(JSON.stringify(r, null, 1), 'errors', errs.slice(0, 5)); await pg.screenshot({ path: process.argv[3] || '/tmp/claude-1000/pagecheck.png' }); await b.close();
