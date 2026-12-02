// (rooma) Oracle for the carved FIXTURES / FUNCTIONS leaf faces (carved_slab.js makeCarvedFace), which the world export misses
// (never in its visibility snapshot). Renders the engine at --t, finds the 'carved_*' groups, writes per mesh: matrixWorld, raw
// geometry (position / normal / uv / index / groups), the material's carve uniforms (+ the SD DataTexture as raw RGBA, the hatch
// and outline canvases as RGBA), the rainbow floor's uniforms.  node dump_carve.mjs --out DIR [--t 87.5]
import { openEngine } from '../../godot_look/tools/eng_page.mjs'; import fs from 'node:fs'; import path from 'node:path';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]); return a; }, []));
const OUT = path.resolve(A.out); fs.mkdirSync(OUT, { recursive: true }); const t = +(A.t || 87.5);
const E = await openEngine({ from: 86.385, to: 88.05, mblur: 0 });
await E.page.evaluate((tt) => window.ENGINE.render(tt), t);
const res = await E.page.evaluate(async () => {
  const calls = window.__calls; const scene = calls[calls.length - 1].scene; scene.updateMatrixWorld(true);
  const b64 = (u8) => { let s = ''; for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000)); return btoa(s); };
  const texRGBA = (tx) => { if (!tx) return null; const img = tx.image; if (tx.isDataTexture) return { w: img.width, h: img.height, data: b64(new Uint8Array(img.data.buffer.slice(0))), repeat: tx.repeat.toArray(), offset: tx.offset.toArray() };
    const cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height; const g = cv.getContext('2d'); g.drawImage(img, 0, 0);
    return { w: img.width, h: img.height, data: b64(new Uint8Array(g.getImageData(0, 0, img.width, img.height).data.buffer)), repeat: tx.repeat.toArray(), offset: tx.offset.toArray(), flipY: tx.flipY }; };
  const val = (v) => (v == null ? null : typeof v === 'number' ? v : v.isTexture ? { tex: texRGBA(v) } : v.toArray ? v.toArray() : v);
  const out = []; const groups = []; scene.traverse((o) => { if (/^carved_/.test(o.name)) groups.push(o); });
  for (const g of groups) {
    let vis = true; for (let p = g; p; p = p.parent) vis &&= p.visible;
    const rec = { name: g.name, visible: vis, matrix: g.matrixWorld.elements.slice(), meshes: [] };
    for (const m of g.children) { if (!m.isMesh) continue; const geo = m.geometry; const A2 = {};
      for (const [k, a] of Object.entries(geo.attributes)) A2[k] = { n: a.itemSize, data: b64(new Uint8Array(new Float32Array(a.array).buffer)) };
      const mats = (Array.isArray(m.material) ? m.material : [m.material]).map((mm) => { const r = { type: mm.type, color: mm.color ? mm.color.toArray() : null, roughness: mm.roughness, metalness: mm.metalness, key: mm.customProgramCacheKey ? mm.customProgramCacheKey() : null, toneMapped: mm.toneMapped, transparent: mm.transparent, side: mm.side, ud: {} };
        for (const k of ['noPaint', 'plaster', 'csTag', 'flatPatched']) if (mm.userData[k] !== undefined) r.ud[k] = mm.userData[k];
        if (mm.userData.k8u) r.k8kind = mm.userData.k8u.uK8Kind.value;
        const cu = mm.userData.carveU; if (cu) { r.carveU = {}; for (const [k, x] of Object.entries(cu)) r.carveU[k] = val(x.value); }
        const lp = mm.userData.lp; if (lp) { r.paint = {}; for (const [k, x] of Object.entries(lp.U)) { const v = x.value; r.paint[k] = typeof v === 'number' ? v : v.toArray ? v.toArray() : v.map((q) => q.toArray()); } }
        if (mm.uniforms) { r.uniforms = {}; for (const [k, x] of Object.entries(mm.uniforms)) r.uniforms[k] = val(x.value); }
        return r; });
      rec.meshes.push({ matrix: m.matrixWorld.elements.slice(), cast: m.castShadow, recv: m.receiveShadow, attrs: A2, index: geo.index ? b64(new Uint8Array(new Uint32Array(geo.index.array).buffer)) : null, groups: geo.groups, mats }); }
    out.push(rec);
  }
  // the hatch-back overlay's alphaMap (= fx.outlineTex(true)) for reference
  return out;
});
fs.writeFileSync(path.join(OUT, 'carve.json'), JSON.stringify({ t, groups: res }));
console.log('carved groups', res.map((g) => `${g.name} vis ${g.visible} meshes ${g.meshes.length} nv ${g.meshes.map((m) => Object.values(m.attrs)[0].data.length)}`).join(' | '));
await E.close();
