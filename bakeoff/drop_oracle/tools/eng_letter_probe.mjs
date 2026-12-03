// (v2) probe: does the because gate (PB.letterB / E / cause) shadow the terrace in the engine at t? renders as is, then with the letters' castShadow off;
// prints the sun shadow camera + the letters' world boxes in shadow-camera NDC.   node tools/eng_letter_probe.mjs <outdir> <t>
import { openEngine } from '../../godot_look/tools/eng_page.mjs'; import fs from 'node:fs';
const [out, ts] = process.argv.slice(2); const t = +ts; fs.mkdirSync(out, { recursive: true });
const E = await openEngine({ from: 94.2, to: 107.15, mblur: 0 });
const save = async (n) => { const png = await E.page.evaluate(() => window.ENGINE.capture()); fs.writeFileSync(`${out}/${n}.png`, Buffer.from(png, 'base64')); };
await E.page.evaluate((tt) => window.ENGINE.render(tt), t); await E.page.evaluate((tt) => window.ENGINE.render(tt), t); await save('a_asis');
console.log(await E.page.evaluate(async () => { const THREE = await import('three'); const D = globalThis.__V2_R52; const PB = D.PB; const C = window.__calls; const sc = C[C.length - 1].scene;
  let sun = null; sc.traverse((o) => { if (o.isDirectionalLight && o.castShadow) sun = o; });
  const cam = sun.shadow.camera; cam.updateMatrixWorld(); const out = { sunPos: sun.position.toArray(), tgt: sun.target.position.toArray(), camPos: cam.getWorldPosition(new THREE.Vector3()).toArray(), l: [cam.left, cam.right, cam.top, cam.bottom, cam.near, cam.far] };
  const pv = new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
  for (const [n, o] of [['b', PB.letterB], ['e', PB.letterE], ['cause', PB.letterCause]]) { const b = new THREE.Box3().setFromObject(o); const v = [b.min, b.max].map((p) => p.clone().applyMatrix4(pv).toArray().map((x) => +x.toFixed(3)));
    let cast = []; o.traverse((m) => { if (m.isMesh) cast.push(m.castShadow, m.visible); }); out[n] = { box: [b.min.toArray(), b.max.toArray()], ndc: v, cast, vis: o.visible, parentVis: o.parent.visible }; }
  return JSON.stringify(out); }));
await E.page.evaluate(() => { const PB = globalThis.__V2_R52.PB; for (const o of [PB.letterB, PB.letterE, PB.letterCause]) o.traverse((m) => { if (m.isMesh) m.castShadow = false; }); });
await E.page.evaluate((tt) => window.ENGINE.render(tt), t); await save('b_nolettercast');
await E.close();
