// HUD/bar shatter plates (engine src/scenes/act3/turn_ui.js) -> canonical data for the native Godot port
// (bakeoff/godot_native/builders/act3/plates_bhv.gd): the shattering UI render target (the frozen build bar, read back raw
// = the exact texture the shards sample), the tile UV table, and per-frame shard state 81.40-82.40 (instance matrices,
// uOpacity, uCrack, visible) for the parity check.   node dump_turn_plates.mjs <outdir>
import { openEngine } from './eng_page.mjs'; import fs from 'node:fs';
const OUT = process.argv[2]; fs.mkdirSync(OUT, { recursive: true });
const fps = 30, from = 81.4, n = 31;
const E = await openEngine({ from, to: 82.45 });
await E.page.evaluate(() => { const r = window.ENGINE.renderer; const o = r.render.bind(r); window.__ov = [];
  r.render = (scene, cam) => { if (cam.isOrthographicCamera) window.__ov.push(scene); return o(scene, cam); };
  const st = r.setRenderTarget.bind(r); window.__rts = new Set(); r.setRenderTarget = (rt, ...a) => { if (rt) window.__rts.add(rt); return st(rt, ...a); }; });
const frames = []; let plate = null;
for (let k = 0; k < n; k++) {
  const t = Math.round(from * fps + k) / fps;
  await E.page.evaluate(() => { window.__ov = []; });
  await E.page.evaluate((tt) => window.ENGINE.render(tt), t);
  const res = await E.page.evaluate((wantPlate) => {
    let sh = null; for (const s of window.__ov) s.traverse((m) => { if (m.isInstancedMesh && m.material.uniforms && m.material.uniforms.uCrack) sh = m; });
    if (!sh) return null;
    const U = sh.material.uniforms; const out = { visible: sh.visible && sh.parent.visible, uOpacity: U.uOpacity.value, uCrack: U.uCrack.value, edge: [U.uEdge.value.x, U.uEdge.value.y],
      count: sh.count, m: Array.from(sh.instanceMatrix.array), renderOrder: sh.renderOrder };
    if (wantPlate) {
      const r = window.ENGINE.renderer; let rt = null; for (const x of window.__rts) if (x.texture === U.map.value) rt = x;
      if (!rt) return { ...out, err: 'no rt' };
      const W = rt.width, H = rt.height, px = new Uint8Array(W * H * 4); r.readRenderTargetPixels(rt, 0, 0, W, H, px);
      let s = ''; for (let i = 0; i < px.length; i += 0x8000) s += String.fromCharCode.apply(null, px.subarray(i, i + 0x8000));
      out.plate = { W, H, b64: btoa(s), colorSpace: rt.texture.colorSpace, aUV: Array.from(sh.geometry.attributes.aUV.array),
        blending: sh.material.blending, transparent: sh.material.transparent, premul: sh.material.premultipliedAlpha };
    }
    return out; }, !plate);
  if (res && res.plate) { plate = res.plate; delete res.plate; }
  frames.push({ k, t, ...(res || { none: true }) });
  console.log('t', t.toFixed(3), res ? `vis ${res.visible} op ${res.uOpacity.toFixed(3)} n ${res.count}` : 'no shards');
}
const { b64, ...pmeta } = plate;
const px = Buffer.from(b64, 'base64'); fs.writeFileSync(`${OUT}/plate_rt.rgba`, px);   // GL order: row 0 = bottom
const imp = await E.page.evaluate(() => null);
fs.writeFileSync(`${OUT}/engine_shards.json`, JSON.stringify({ src: 'engine/src/scenes/act3/turn_ui.js', from, fps, plate: pmeta, frames }));
await E.close(); console.log('plates done', pmeta.W, pmeta.H, 'tiles', pmeta.aUV.length / 4);
