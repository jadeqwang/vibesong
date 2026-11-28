# Full (unculled) JS reference dump of buildDetail + buildCompose for tools/detail_cmp.py (runs the engine modules in node with a
# stubbed DOM canvas; CPU only, ~10 s). usage: .venv/bin/python tools/detail_ref.py <outdir>   -> <outdir>/m_<i>.pos/.nrm/.col/.idx
import os, subprocess, sys
out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
STUB = r"""const anyf = () => new Proxy(function(){}, { get: (t,k) => k===Symbol.toPrimitive ? (()=>0) : (k==='data'? new Uint8ClampedArray(4*4096*4096>1e9?4:16) : anyf()), apply: () => anyf(), set: () => true });
const ctx = new Proxy({}, { get: (t,k) => (k==='measureText') ? (()=>({width:10, actualBoundingBoxAscent:5, actualBoundingBoxDescent:2})) : (k==='getImageData'||k==='createImageData') ? ((a,b,w,h)=>({data:new Uint8ClampedArray(4*(w||a?.width||1)*(h||a?.height||1)), width:w, height:h})) : (typeof k==='string' ? (t[k] ?? (()=>anyf())) : undefined), set: (t,k,v)=>{t[k]=v; return true;} });
globalThis.document = { createElement: () => ({ width: 1, height: 1, getContext: () => ctx, style: {} }) };
globalThis.window = globalThis; globalThis.performance = globalThis.performance;
"""
REF = r"""await import('./stub.mjs');
const THREE = await import('/home/jade/Documents/vibesong/engine/node_modules/three/build/three.module.js');
const D = await import('/home/jade/Documents/vibesong/engine/src/scenes/act3/world/detail.js');
const C = await import('/home/jade/Documents/vibesong/engine/src/scenes/act3/world/compose.js');
const fs = await import('fs');
const SUN = new THREE.Vector3(0.97, 0.13, -0.2).normalize();
const scene = new THREE.Scene();
const what = process.argv[2] || 'all';
let t = performance.now();
if (what !== 'compose') { D.buildDetail({ scene, sun: SUN, SEA_Y: -200 }); console.log('detail ms', performance.now() - t); }
t = performance.now();
if (what !== 'detail') { C.buildCompose({ scene, sun: SUN, SEA_Y: -200, islandsOld: null }); console.log('compose ms', performance.now() - t); }
let i = 0; const out = [];
scene.updateMatrixWorld(true);
scene.traverse((o) => { if (!o.isMesh) return; const g = o.geometry; const p = g.attributes.position;
  const nt = g.index ? g.index.count / 3 : p.count / 3;
  console.log(i, o.parent.name || o.parent.parent?.name, p.count, nt, g.index ? 'idx' : 'nonidx', Object.keys(g.attributes).join(','), o.matrixWorld.elements.slice(12, 15).map((v) => +v.toFixed(3)).join(','));
  if (process.argv[3]) { const f = `${process.argv[3]}_${i}`; fs.writeFileSync(f + '.pos', Buffer.from(p.array.buffer, p.array.byteOffset, p.array.byteLength));
    if (g.attributes.color) { const c = g.attributes.color.array; fs.writeFileSync(f + '.col', Buffer.from(c.buffer, c.byteOffset, c.byteLength)); }
    const n = g.attributes.normal.array; fs.writeFileSync(f + '.nrm', Buffer.from(new Float32Array(n).buffer));
    if (g.index) fs.writeFileSync(f + '.idx', Buffer.from(new Uint32Array(g.index.array).buffer)); }
  i++; });
"""
open(os.path.join(out, 'stub.mjs'), 'w').write(STUB)
open(os.path.join(out, 'ref.mjs'), 'w').write(REF.replace("'ref/js_'", "'ref/js_'"))
subprocess.run(['node', '--max-old-space-size=16000', 'ref.mjs', 'all', os.path.join(out, 'm')], cwd=out, check=True)
