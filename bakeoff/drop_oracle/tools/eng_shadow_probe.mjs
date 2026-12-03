// (v2) probe: render t with the scene as is, then with the because-gate letters' castShadow off, then with the sun's castShadow off; + print the sun shadow setup
// node tools/eng_shadow_probe.mjs <outdir> <t>
import { openEngine } from '../../godot_look/tools/eng_page.mjs'; import fs from 'node:fs';
const [out, ts] = process.argv.slice(2); const t = +ts;
const E = await openEngine({ from: 94.2, to: 107.15, mblur: 0 });
const save = async (n) => { const png = await E.page.evaluate(() => window.ENGINE.capture()); fs.writeFileSync(`${out}/${n}.png`, Buffer.from(png, 'base64')); };
await E.page.evaluate((tt) => window.ENGINE.render(tt), t); await E.page.evaluate((tt) => window.ENGINE.render(tt), t); await save('a_asis');
const info = await E.page.evaluate(() => { const C = window.__calls; const sc = C[C.length - 1].scene; const out = {}; sc.traverse((o) => { if (o.isDirectionalLight) out[o.uuid] = { cast: o.castShadow, i: o.intensity, map: o.shadow.mapSize.x, cam: [o.shadow.camera.left, o.shadow.camera.right, o.shadow.camera.near, o.shadow.camera.far], bias: o.shadow.bias, nb: o.shadow.normalBias, int: o.shadow.intensity, pos: o.position.toArray(), tgt: o.target.position.toArray(), auto: window.ENGINE.renderer.shadowMap.autoUpdate, en: window.ENGINE.renderer.shadowMap.enabled }; });
  const PB = sc.getObjectByName('prebattle'); const L = []; PB.traverse((o) => { if (o.isMesh && o.parent && o.parent.parent === PB) L.push([o.name, o.castShadow, o.receiveShadow]); }); out.letters = L.slice(0, 8); return out; });
console.log(JSON.stringify(info));
await E.page.evaluate(() => { const C = window.__calls; const sc = C[C.length - 1].scene; sc.traverse((o) => { if (o.isDirectionalLight) o.castShadow = false; }); window.__noSun = true; });
await E.page.evaluate((tt) => window.ENGINE.render(tt), t); await save('b_nosunshadow');
await E.close();
