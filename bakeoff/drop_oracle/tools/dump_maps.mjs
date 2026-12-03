// texture-swap timelines (switch faces off/hit/on, hi-res ground faces): per output frame, the map texture of every mesh;
// writes world/maps.json { t: [...], objs: { uuid: [texKey per frame] }, tex: { texKey: {w,h,srgb,flipY,mag,...} } } + world/tex2/<key>.rgba
import { openEngine } from './eng_page.mjs'; import fs from 'node:fs'; import path from 'node:path';
const W = path.resolve(process.argv[2]); fs.mkdirSync(W + '/tex2', { recursive: true });
const fps = 30, from = +(process.env.FROM || 81.4), to = +(process.env.TO || 86.367);   // (turn_join) FROM / TO env
const E = await openEngine({ from, to: to + 0.05 });
const res = { t: [], objs: {}, tex: {} }; const seen = new Set();
for (let f = Math.round(from * fps); f <= Math.round(to * fps); f++) {
  const t = f / fps; res.t.push(t);
  await E.page.evaluate((tt) => { window.__calls = []; return window.ENGINE.render(tt); }, t);
  const r = await E.page.evaluate(() => { const C = window.__calls; if (!C.length) return {}; const { scene } = C[C.length - 1]; window.__lastSceneM = scene; const out = {};   // (a2) frames with no 3D pass (the dance video insert) are skipped
    scene.traverse((o) => { if (!o.isMesh) return; const m = Array.isArray(o.material) ? o.material[0] : o.material; if (m && m.map) out[o.uuid] = m.map.uuid; }); return out; });
  for (const [u, k] of Object.entries(r)) { (res.objs[u] ||= []).push(k); seen.add(k); }
}
const nF = res.t.length; for (const u of Object.keys(res.objs)) { const a = res.objs[u]; if (a.length < nF) res.objs[u] = Array(nF - a.length).fill(null).concat(a); if (new Set(res.objs[u]).size <= 1) delete res.objs[u]; }
const need = new Set(Object.values(res.objs).flat().filter(Boolean));
const texs = await E.page.evaluate(async (keys) => { const THREE = await import('three'); const scene = window.__lastSceneM; const found = {};
  // textures may not be on any material at the last frame: search materials' userData caches too (switch faces are held in closures: re-render frames)
  return keys; }, [...need]);
// collect texture images by re-rendering frames where each key is in use
for (const key of need) {
  let fi = -1; for (const [u, a] of Object.entries(res.objs)) { const j = a.indexOf(key); if (j >= 0) { fi = j; break; } }
  await E.page.evaluate((tt) => { window.__calls = []; return window.ENGINE.render(tt); }, res.t[fi]);
  const rec = await E.page.evaluate(async (key) => { const THREE = await import('three'); const C = window.__calls; const { scene } = C[C.length - 1]; let tex = null;
    scene.traverse((o) => { if (tex || !o.isMesh) return; const m = Array.isArray(o.material) ? o.material[0] : o.material; if (m && m.map && m.map.uuid === key) tex = m.map; });
    if (!tex) return null; const img = tex.image; let w = img.width, h = img.height, data;
    if (tex.isDataTexture) data = Array.from(img.data); else { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const g = cv.getContext('2d'); g.drawImage(img, 0, 0); data = Array.from(g.getImageData(0, 0, w, h).data); }
    tex.updateMatrix();
    return { w, h, data, srgb: tex.colorSpace === THREE.SRGBColorSpace, flipY: tex.flipY, isData: !!tex.isDataTexture, mag: tex.magFilter === THREE.NearestFilter ? 'nearest' : 'linear', matrix: tex.matrix.elements.slice() }; }, key);
  if (!rec) { console.log('missing tex', key); continue; }
  fs.writeFileSync(`${W}/tex2/${key}.rgba`, Buffer.from(rec.data)); delete rec.data; res.tex[key] = rec;
}
fs.writeFileSync(W + '/maps.json', JSON.stringify(res)); await E.close(); console.log('maps done', Object.keys(res.objs).length, 'objects,', Object.keys(res.tex).length, 'textures');
