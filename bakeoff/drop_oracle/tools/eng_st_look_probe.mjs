// (st look) engine single-term A/B on the stage window: as is / spot cones off / pools off / colour script off / spot lights off.
//   node tools/eng_st_look_probe.mjs <outdir> <t1,t2,..>
import { openEngine } from '../../godot_look/tools/eng_page.mjs'; import fs from 'node:fs';
const [out, ts] = process.argv.slice(2); const TS = ts.split(',').map(Number); fs.mkdirSync(out, { recursive: true });
const E = await openEngine({ from: 109.55, to: 112.5, mblur: 0 });
const save = async (n) => { const png = await E.page.evaluate(() => window.ENGINE.capture()); fs.writeFileSync(`${out}/${n}.png`, Buffer.from(png, 'base64')); };
await E.page.evaluate(() => { const P = window.ENGINE.post, orig = P.render, csf = P._csFrame; window.__V = '';
  P._csFrame = function (scene) { csf.call(this, scene); if (window.__V.includes('nocs')) this.finalMat.uniforms.uCsOn.value = 0; };
  P.render = (scene, camera, target) => { const V = window.__V; const keep = [];
    scene.traverse((o) => { const n = o.name || '';
      if (V.includes('nocone') && n.startsWith('cs:stage_cone')) { keep.push([o.material, o.material.opacity]); o.material.opacity = 0; }
      if (V.includes('nopool') && n.startsWith('cs:stage_pool')) { keep.push([o.material, o.material.opacity]); o.material.opacity = 0; }
      if (V.includes('nospot') && o.isSpotLight) { keep.push([o, o.intensity, 1]); o.intensity = 0; } });
    const r = orig.call(P, scene, camera, target);
    for (const k of keep) { if (k[2]) k[0].intensity = k[1]; else k[0].opacity = k[1]; } return r; }; });
for (const t of TS) for (const v of ['asis', 'nocone', 'nopool', 'nocs', 'nocone_nocs', 'nospot']) {
  await E.page.evaluate((vv) => { window.__V = vv; }, v); await E.page.evaluate((tt) => window.ENGINE.render(tt), t);
  if (v === 'asis') await E.page.evaluate((tt) => window.ENGINE.render(tt), t);
  await save(`t${t.toFixed(4)}_${v}`); }
await E.close();
