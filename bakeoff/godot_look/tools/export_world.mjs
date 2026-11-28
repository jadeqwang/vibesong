// Export the engine's act3-turn world for the look port (Godot): one engine session renders the shot frame by frame (show cam,
// --mblur 8 --shutter 0.33 like the reference clips) recording every sub-frame camera + per-frame dynamic state, then writes
// every world mesh that was visible in any frame (heroes / guitars / straps excluded: Godot draws its own cast), triangles
// culled to the union of the show + trio camera frustums (+ the sun-shadow caster sweep), with materials, textures, shader
// sources and lights.  Output: <out>/manifest.json, <out>/frames.json, <out>/bin/*.bin, <out>/tex/*.rgba (+ .json), <out>/shaders/
// node export_world.mjs --out DIR [--trio frames_trio.json] [--from 81.4 --to 86.4]
import { openEngine } from './eng_page.mjs'; import fs from 'node:fs'; import http from 'node:http'; import path from 'node:path';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]); return a; }, []));
const OUT = path.resolve(A.out); for (const d of ['bin', 'tex', 'shaders']) fs.mkdirSync(path.join(OUT, d), { recursive: true });
const fps = 30, from = +(A.from || 81.4), to = +(A.to || 86.4);
// receiver for big binary blobs (POST /<name>)
const rport = 9500 + Math.floor(Math.random() * 300);
const rs = http.createServer((req, res) => { const ch = []; req.on('data', (c) => ch.push(c)); req.on('end', () => { if (req.method === 'POST') fs.writeFileSync(path.join(OUT, decodeURIComponent(req.url.slice(1))), Buffer.concat(ch)); res.writeHead(200, { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*' }); res.end('ok'); }); });
await new Promise((r) => rs.listen(rport, '127.0.0.1', r));
const E = await openEngine({ from, to, mblur: 8, shutter: 0.33 });
const P = E.page;
await P.evaluate(async (rp) => { window.__env = await import('/src/env.js'); window.__util = await import('/src/util.js'); window.__paint = await import('/src/scenes/act3/world/paint.js'); window.__RP = rp; }, rport);
const dumpSrc = fs.readFileSync(new URL('./dump_frames.mjs', import.meta.url), 'utf8');
// reuse the logger + snapshot code from dump_frames.mjs (the block between the two markers)
const hook = dumpSrc.slice(dumpSrc.indexOf('await E.page.evaluate(() => {\n  const P = window.ENGINE.post; window.__log'), dumpSrc.indexOf('const out = { cam'));
await (new Function('E', 'return (async () => {' + hook + '})()'))(E);
await P.evaluate(() => { const o = window.__snap; window.__snap = () => { const s = o(); if (!s) return s; const K = window.__paint.K8M;
  s.glob.r5 = { n: K.uR5CullN.value, a: K.uR5CullA.value.slice(0, K.uR5CullN.value).map((v) => v.toArray()), h: Array.from(K.uR5CullH.value).slice(0, K.uR5CullN.value) }; return s; }; });
const frames = { cam: 'show', fps, from, to, calls: [], frames: [] }; let base = null; const everVis = new Set();
for (let f = Math.round(from * fps); f <= Math.round(to * fps); f++) {
  const t = f / fps;
  await P.evaluate(() => { window.__log = []; });
  await P.evaluate((tt) => window.ENGINE.render(tt), t);
  const { log, snap } = await P.evaluate(() => ({ log: window.__log, snap: window.__snap() }));
  for (const [u, r] of Object.entries(snap.st)) if (r.v) everVis.add(u);
  frames.calls.push({ t, log });
  if (!base) { base = snap; frames.base = snap; frames.frames.push({ t, d: {}, glob: snap.glob }); }
  else { const d = {}; for (const [u, r] of Object.entries(snap.st)) { const b = base.st[u]; if (!b) { d[u] = r; continue; } const x = {}; for (const k of Object.keys(r)) if (JSON.stringify(r[k]) !== JSON.stringify(b[k])) x[k] = r[k]; if (Object.keys(x).length) d[u] = x; }
    frames.frames.push({ t, d, glob: snap.glob }); }
  if (f % 30 === 0) console.log('t', t.toFixed(3));
}
fs.writeFileSync(path.join(OUT, 'frames.json'), JSON.stringify(frames));
// camera list for culling: show sub-frames + trio sub-frames
const cams = [];
const addCams = (fr) => fr.calls.forEach((c, i) => { if (i % 3 && i !== fr.calls.length - 1) return; for (const x of c.log) if (x.k === 'sub' && x.cam.persp) { cams.push(x.cam); break; } });
addCams(frames); if (A.trio) addCams(JSON.parse(fs.readFileSync(A.trio, 'utf8')));
console.log('cull cams', cams.length, 'ever-visible objects', everVis.size);
// ---- export (in page). Objects: ever visible, Mesh / InstancedMesh, not heroes' glTF cast.
const man = await P.evaluate(async (everVisArr, cams) => {
  const THREE = await import('three'); const everVis = new Set(everVisArr); const scene = window.__lastScene; scene.updateMatrixWorld(true);
  const post = async (name, buf) => { await fetch(`http://127.0.0.1:${window.__RP}/${encodeURIComponent(name)}`, { method: 'POST', body: buf }); };
  // culling grid: 40 u cells, marked if inside any camera frustum (expanded) or on the sun-ward sweep (shadow casters) of a near cell
  const CS = 40, X0 = -3000, Y0 = -400, Z0 = -5000, NX = 400, NY = 50, NZ = 300; const grid = new Uint8Array(NX * NY * NZ);
  const frs = cams.map((c) => { const cam = new THREE.PerspectiveCamera(c.fov * 1.12, 16 / 9 * 1.04, c.near, Math.min(c.far, 20000)); cam.position.fromArray(c.p); cam.quaternion.fromArray(c.q); cam.updateMatrixWorld(true);
    const fr = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); return { fr, p: new THREE.Vector3().fromArray(c.p) }; });
  const sun = window.__env.envUniforms.uSunDir.value.clone().normalize(); const v = new THREE.Vector3(); const sph = new THREE.Sphere(new THREE.Vector3(), CS * 0.87);
  let nmark = 0;
  for (let iz = 0; iz < NZ; iz++) for (let iy = 0; iy < NY; iy++) for (let ix = 0; ix < NX; ix++) {
    sph.center.set(X0 + (ix + 0.5) * CS, Y0 + (iy + 0.5) * CS, Z0 + (iz + 0.5) * CS);
    for (const F of frs) if (F.fr.intersectsSphere(sph)) { const i = ix + NX * (iy + NY * iz); grid[i] = (F.p.distanceTo(sph.center) < 1600) ? 2 : 1; nmark++; break; }
  }
  // shadow casters: from each near visible cell walk toward the sun 1000 u
  const g2 = grid.slice();
  for (let iz = 0; iz < NZ; iz++) for (let iy = 0; iy < NY; iy++) for (let ix = 0; ix < NX; ix++) { if (grid[ix + NX * (iy + NY * iz)] !== 2) continue;
    for (let s = CS * 0.5; s < 1000; s += CS * 0.5) { const x = Math.floor(ix + 0.5 + sun.x * s / CS), y = Math.floor(iy + 0.5 + sun.y * s / CS), z = Math.floor(iz + 0.5 + sun.z * s / CS);
      if (x < 0 || y < 0 || z < 0 || x >= NX || y >= NY || z >= NZ) break; g2[x + NX * (y + NY * z)] |= 4; } }
  const inG = (x, y, z) => { const ix = Math.floor((x - X0) / CS), iy = Math.floor((y - Y0) / CS), iz = Math.floor((z - Z0) / CS);
    if (ix < 0 || iy < 0 || iz < 0 || ix >= NX || iy >= NY || iz >= NZ) { for (const F of frs) if (F.fr.containsPoint(v.set(x, y, z))) return true; return false; } return g2[ix + NX * (iy + NY * iz)] !== 0; };
  // textures
  const texIds = new Map(); const texList = [];
  const texOut = async (t) => {
    if (!t) return null; if (texIds.has(t)) return texIds.get(t);
    const id = 'tex' + texList.length; texIds.set(t, id); const img = t.image; let w, h, data;
    if (t.isDataTexture) { w = img.width; h = img.height; data = new Uint8Array(img.data.buffer.slice(0)); }
    else if (img) { w = img.width; h = img.height; const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const g = cv.getContext('2d'); g.drawImage(img, 0, 0); data = new Uint8Array(g.getImageData(0, 0, w, h).data.buffer); }
    else return null;
    await post('tex/' + id + '.rgba', data);
    const rec = { id, w, h, srgb: t.colorSpace === THREE.SRGBColorSpace, flipY: t.flipY, data: !!t.isDataTexture, wrapS: t.wrapS === THREE.RepeatWrapping ? 'repeat' : t.wrapS === THREE.MirroredRepeatWrapping ? 'mirror' : 'clamp', wrapT: t.wrapT === THREE.RepeatWrapping ? 'repeat' : t.wrapT === THREE.MirroredRepeatWrapping ? 'mirror' : 'clamp',
      mag: t.magFilter === THREE.NearestFilter ? 'nearest' : 'linear', min: [THREE.NearestFilter, THREE.NearestMipmapNearestFilter, THREE.NearestMipmapLinearFilter].includes(t.minFilter) ? 'nearest' : 'linear', mip: t.generateMipmaps !== false && t.minFilter !== THREE.LinearFilter && t.minFilter !== THREE.NearestFilter,
      repeat: t.repeat.toArray(), offset: t.offset.toArray(), rotation: t.rotation, center: t.center.toArray(), matrix: (t.updateMatrix(), t.matrix.elements.slice()) };
    texList.push(rec); return id;
  };
  const shaderIds = new Map(); let nsh = 0;
  const matRec = async (m) => {
    const r = { type: m.type, name: m.name, side: m.side, transparent: m.transparent, opacity: m.opacity, depthWrite: m.depthWrite, depthTest: m.depthTest, blending: m.blending, alphaTest: m.alphaTest,
      vertexColors: !!m.vertexColors, flatShading: !!m.flatShading, toneMapped: m.toneMapped, fog: m.fog, key: m.customProgramCacheKey ? m.customProgramCacheKey().slice(0, 200) : null, ud: {} };
    for (const k of ['color', 'emissive']) if (m[k]) r[k] = m[k].toArray();
    for (const k of ['roughness', 'metalness', 'envMapIntensity', 'emissiveIntensity']) if (m[k] !== undefined) r[k] = m[k];
    if (m.map) r.map = await texOut(m.map); if (m.alphaMap) r.alphaMap = await texOut(m.alphaMap); if (m.emissiveMap) r.emissiveMap = await texOut(m.emissiveMap);
    if (m.normalMap || m.roughnessMap || m.bumpMap || m.aoMap) r.otherMaps = ['normalMap', 'roughnessMap', 'bumpMap', 'aoMap'].filter((k) => m[k]);
    const tri = m.userData.tri; if (tri) r.tri = { tex: await texOut(tri.tTri.value), scale: tri.uTriScale.value, bump: tri.uBump.value, roughVar: tri.uRoughVar.value };
    const lp = m.userData.lp; if (lp) { r.paint = {}; for (const [k, x] of Object.entries(lp.U)) { const val = x.value; r.paint[k] = typeof val === 'number' ? val : val.toArray ? val.toArray() : val.map((q) => q.toArray()); } }
    for (const k of ['noPaint', 'plaster', 'csTag', 'k8kind', 'cs', 'noAO']) if (m.userData[k] !== undefined) r.ud[k] = m.userData[k];
    if (m.userData.k8u) r.k8kind = m.userData.k8u.uK8Kind.value;
    if (m.isShaderMaterial || m.isRawShaderMaterial || /blockhanzi|drawnstrip/.test(r.key || '') ) {
      const src = (m.vertexShader || '') + '\n//----FRAGMENT----\n' + (m.fragmentShader || '') + '\n//----OBC----\n' + (m.onBeforeCompile ? m.onBeforeCompile.toString() : '');
      if (!shaderIds.has(src)) { const id = 'sh' + nsh++; shaderIds.set(src, id); await post('shaders/' + id + '.glsl', new TextEncoder().encode(src)); }
      r.shader = shaderIds.get(src);
      if (m.uniforms) { r.uniforms = {}; for (const [k, x] of Object.entries(m.uniforms)) { const val = x.value; if (typeof val === 'number' || typeof val === 'boolean') r.uniforms[k] = val; else if (val && val.toArray && !val.isTexture) r.uniforms[k] = val.toArray(); else if (val && val.isTexture) r.uniforms[k] = { tex: await texOut(val) }; } }
    }
    return r;
  };
  const isHero = (o) => { let s = ''; for (let p = o; p; p = p.parent) s = (p.name || '') + '/' + s; return /gltf_|tf_guitar|tf_node|Armature/.test(s) || o.isSkinnedMesh; };
  const objs = []; const matIds = new Map(); const mats = []; let nb = 0, totV = 0, totT = 0, totI = 0;
  const all = []; scene.traverse((o) => all.push(o));
  for (const o of all) {
    if (!(o.isMesh) || !everVis.has(o.uuid) || isHero(o)) continue;
    const g = o.geometry; if (!g || !g.attributes.position) continue;
    let path = []; for (let p = o; p && p !== scene; p = p.parent) path.unshift(p.name || p.type);
    const ms = Array.isArray(o.material) ? o.material : [o.material]; const mids = [];
    for (const m of ms) { if (!matIds.has(m)) { matIds.set(m, mats.length); mats.push(await matRec(m)); } mids.push(matIds.get(m)); }
    const rec = { uuid: o.uuid, name: o.name, path: path.join('/'), kind: o.isInstancedMesh ? 'inst' : 'mesh', mats: mids, groups: g.groups.map((q) => [q.start, q.count, q.materialIndex]),
      castShadow: o.castShadow, receiveShadow: o.receiveShadow, renderOrder: o.renderOrder, frustumCulled: o.frustumCulled, noAO: !!o.userData.noAO, matrix: o.matrixWorld.elements.slice(), visible0: (() => { let vv = true; for (let p = o; p; p = p.parent) vv &&= p.visible; return vv; })(), followsCam: !!o.onBeforeRender && o.onBeforeRender.toString().includes('cam.position') };
    const sky = o.material.isShaderMaterial && (o.material.uniforms?.uVirtFov);
    const mw = o.matrixWorld; const pos = g.attributes.position; const idxA = g.index ? g.index.array : null; const nTri = (idxA ? idxA.length : pos.count) / 3;
    let keepTri = null;
    if (!o.isInstancedMesh && !sky && pos.count > 64 && !rec.followsCam && o.frustumCulled !== false) {
      const vk = new Uint8Array(pos.count); for (let i = 0; i < pos.count; i++) { v.fromBufferAttribute(pos, i).applyMatrix4(mw); vk[i] = inG(v.x, v.y, v.z) ? 1 : 0; }
      keepTri = new Uint8Array(nTri); for (let k = 0; k < nTri; k++) { const a = idxA ? idxA[3 * k] : 3 * k, b = idxA ? idxA[3 * k + 1] : 3 * k + 1, c = idxA ? idxA[3 * k + 2] : 3 * k + 2; keepTri[k] = vk[a] | vk[b] | vk[c]; }
    }
    // build compact arrays
    const remap = new Int32Array(pos.count).fill(-1); const outIdx = []; let nv = 0;
    for (let k = 0; k < nTri; k++) { if (keepTri && !keepTri[k]) continue; for (let j = 0; j < 3; j++) { const a = idxA ? idxA[3 * k + j] : 3 * k + j; if (remap[a] < 0) remap[a] = nv++; outIdx.push(remap[a]); } }
    if (!outIdx.length) continue;
    rec.attrs = {}; const blobs = [];
    const order = new Int32Array(nv); for (let i = 0; i < pos.count; i++) if (remap[i] >= 0) order[remap[i]] = i;
    for (const [name, at] of Object.entries(g.attributes)) {
      const n = at.itemSize; const f = new Float32Array(nv * n);
      for (let i = 0; i < nv; i++) for (let c = 0; c < n; c++) f[i * n + c] = at.getComponent ? at.getComponent(order[i], c) : at.array[order[i] * n + c];
      rec.attrs[name] = { n, off: blobs.reduce((s, b) => s + b.byteLength, 0), instanced: !!at.isInstancedBufferAttribute }; blobs.push(f);
    }
    // instanced buffer attributes are per instance (not per vertex): re-export them raw
    for (const [name, at] of Object.entries(g.attributes)) if (at.isInstancedBufferAttribute) { const f = new Float32Array(at.array); rec.attrs[name] = { n: at.itemSize, off: blobs.reduce((s, b) => s + b.byteLength, 0), instanced: true }; blobs.push(f); }
    const I = new Uint32Array(outIdx); rec.idx = { off: blobs.reduce((s, b) => s + b.byteLength, 0), n: I.length }; blobs.push(I);
    if (o.isInstancedMesh) {
      const n = o.count; const keep = []; const m4 = new THREE.Matrix4(); g.computeBoundingSphere(); const bc = g.boundingSphere.center;
      for (let i = 0; i < n; i++) { o.getMatrixAt(i, m4); v.copy(bc).applyMatrix4(m4).applyMatrix4(mw); if (o.frustumCulled === false || inG(v.x, v.y, v.z)) keep.push(i); }
      const IM = new Float32Array(keep.length * 16); keep.forEach((i, k) => IM.set(o.instanceMatrix.array.subarray(i * 16, i * 16 + 16), k * 16));
      rec.inst = { n: keep.length, total: n, off: blobs.reduce((s, b) => s + b.byteLength, 0), keep: keep.length === n ? null : keep }; blobs.push(IM);
      if (o.instanceColor) { const IC = new Float32Array(keep.length * 3); keep.forEach((i, k) => IC.set(o.instanceColor.array.subarray(i * 3, i * 3 + 3), k * 3)); rec.inst.colOff = blobs.reduce((s, b) => s + b.byteLength, 0); blobs.push(IC); }
      // per-instance attributes subset to kept instances
      for (const [name, at] of Object.entries(g.attributes)) if (at.isInstancedBufferAttribute && keep.length !== n) { const f = new Float32Array(keep.length * at.itemSize); keep.forEach((i, k) => { for (let c = 0; c < at.itemSize; c++) f[k * at.itemSize + c] = at.array[i * at.itemSize + c]; }); rec.attrs[name] = { n: at.itemSize, off: blobs.reduce((s, b) => s + b.byteLength, 0), instanced: true }; blobs.push(f); }
      totI += keep.length;
    }
    const total = blobs.reduce((s, b) => s + b.byteLength, 0); const buf = new Uint8Array(total); let off = 0; for (const b of blobs) { buf.set(new Uint8Array(b.buffer, b.byteOffset, b.byteLength), off); off += b.byteLength; }
    rec.bin = 'bin/m' + (nb++) + '.bin'; rec.nv = nv; rec.ntri = I.length / 3; rec.ntri0 = nTri; totV += nv; totT += I.length / 3;
    await post(rec.bin, buf); objs.push(rec);
  }
  // lights
  const lights = []; scene.traverse((o) => { if (!o.isLight) return; let vv = true; for (let p = o; p; p = p.parent) vv &&= p.visible;
    lights.push({ uuid: o.uuid, type: o.type, visible: vv, color: o.color.toArray(), intensity: o.intensity, ground: o.groundColor?.toArray(), pos: o.getWorldPosition(new THREE.Vector3()).toArray(), target: o.target ? o.target.getWorldPosition(new THREE.Vector3()).toArray() : null,
      castShadow: o.castShadow, angle: o.angle, penumbra: o.penumbra, distance: o.distance, decay: o.decay,
      shadow: o.shadow ? { mapSize: o.shadow.mapSize.toArray(), bias: o.shadow.bias, normalBias: o.shadow.normalBias, radius: o.shadow.radius, blur: o.shadow.blurSamples, cam: o.shadow.camera.isOrthographicCamera ? [o.shadow.camera.left, o.shadow.camera.right, o.shadow.camera.top, o.shadow.camera.bottom, o.shadow.camera.near, o.shadow.camera.far] : null } : null }); });
  const r = window.ENGINE.renderer;
  return { objs, mats, textures: texList, lights, stats: { objs: objs.length, verts: totV, tris: totT, inst: totI, marked: nmark }, envIntensity: scene.environmentIntensity, envRotation: scene.environmentRotation?.toArray(), shadowType: r.shadowMap.type, units_per_m: 44.375 };
}, [...everVis], cams);
fs.writeFileSync(path.join(OUT, 'manifest.json'), JSON.stringify(man, null, 0));
console.log('export done', JSON.stringify(man.stats), 'mats', man.mats.length, 'tex', man.textures.length);
await E.close(); rs.close();
