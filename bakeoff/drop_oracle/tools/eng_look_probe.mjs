// (v2) probe: engine at t as is, then with the LookPass off (post.look.on = false), then with GTAO off: node tools/eng_look_probe.mjs <outdir> <t>
import { openEngine } from '../../godot_look/tools/eng_page.mjs'; import fs from 'node:fs';
const [out, ts] = process.argv.slice(2); const t = +ts; fs.mkdirSync(out, { recursive: true });
const E = await openEngine({ from: 94.2, to: 107.15, mblur: 0 });
const save = async (n) => { const png = await E.page.evaluate(() => window.ENGINE.capture()); fs.writeFileSync(`${out}/${n}.png`, Buffer.from(png, 'base64')); };
await E.page.evaluate((tt) => window.ENGINE.render(tt), t); await E.page.evaluate((tt) => window.ENGINE.render(tt), t); await save('a_asis');
console.log(await E.page.evaluate(() => { const P = window.ENGINE.post; return JSON.stringify({ keys: Object.keys(P), look: P.look ? Object.keys(P.look) : null, gtao: !!P.gtao }); }));
await E.page.evaluate(() => { const L = window.ENGINE.post.look; const o = L.begin.bind(L); L.begin = (...a) => { const r = o(...a); L.on = false; return r; }; });
await E.page.evaluate((tt) => window.ENGINE.render(tt), t); await save('b_nolook');
await E.page.evaluate(() => { const P = window.ENGINE.post; if (P.gtao) { P.gtao.enabled = false; } });
await E.page.evaluate((tt) => window.ENGINE.render(tt), t); await save('c_nolook_noao');
await E.close();
