// FBX (HY-Motion / SMPL-H) -> skeleton + animation GLB (walk_r11, 2026-11-25). No Blender on this box, so: three's FBXLoader
// (node, DOM stubbed, textures never fetched) evaluates the clip by name with an AnimationMixer; the 52 unique SMPL-H bones are
// sampled at 30 fps and written as a mesh-less glTF (nodes + one animation) that tools/motion/mocap_fk.mjs reads as data.
//   node tools/motion/fbx2glb.mjs <in.fbx> <out.glb> [clipName]
// FBXLoader duplicates the skeleton once per skinned sub-mesh (16x, nested); the copies have identity locals, so the world
// matrices of any copy are the same: we read the first skinned mesh's skeleton.
import fs from 'node:fs';
const fakeEl = () => ({ style: {}, addEventListener() {}, removeEventListener() {}, setAttribute() {}, getContext: () => null });
globalThis.self ??= globalThis; globalThis.window ??= globalThis; globalThis.document ??= { createElementNS: fakeEl, createElement: fakeEl };
const THREE = await import('three');
const { FBXLoader } = await import('three/examples/jsm/loaders/FBXLoader.js');
const [inp, out, clipName = 'hymo'] = process.argv.slice(2);
const buf = fs.readFileSync(inp);
const g = new FBXLoader().parse(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength), '');
let sk = null; g.traverse((o) => { if (!sk && o.isSkinnedMesh) sk = o; });
const B = sk.skeleton.bones; const names = B.map((b) => b.name);
const uniqParent = (b) => { let p = b.parent; while (p && p.isBone && p.name === b.name) p = p.parent; while (p && !(p.isBone && names.includes(p.name))) p = p.parent; return p ? names.indexOf(p.name) : -1; };
const par = B.map(uniqParent);
const clip = g.animations[0]; const mixer = new THREE.AnimationMixer(g); mixer.clipAction(clip).play();
const FPS = 30, N = Math.max(2, Math.round(clip.duration * FPS) + 1), S = 0.01;   // FBX centimetres -> metres
const sample = (t) => { mixer.setTime(t); g.updateMatrixWorld(true);
  return B.map((b, i) => { const Wm = b.matrixWorld.clone(); const L = par[i] >= 0 ? B[par[i]].matrixWorld.clone().invert().multiply(Wm) : Wm;
    const p = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3(); L.decompose(p, q, s); return { p: p.multiplyScalar(S), q }; }); };
// rest = the FBX bind pose (mixer at rest before playing): T-pose
const restMixer = new THREE.AnimationMixer(g); restMixer.stopAllAction(); mixer.stopAllAction();
g.updateMatrixWorld(true); const rest = B.map((b, i) => { const Wm = b.matrixWorld.clone(); const L = par[i] >= 0 ? B[par[i]].matrixWorld.clone().invert().multiply(Wm) : Wm;
  const p = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3(); L.decompose(p, q, s); return { p: p.multiplyScalar(S), q }; });
mixer.clipAction(clip).play();
const frames = []; for (let k = 0; k < N; k++) frames.push(sample(Math.min(clip.duration, k / FPS)));
// glTF
const bin = []; let off = 0; const views = [], accs = [];
const addAcc = (arr, type, minmax) => { const f = new Float32Array(arr); const bytes = Buffer.from(f.buffer); views.push({ buffer: 0, byteOffset: off, byteLength: bytes.length }); bin.push(bytes); off += bytes.length;
  const a = { bufferView: views.length - 1, componentType: 5126, count: f.length / { SCALAR: 1, VEC3: 3, VEC4: 4 }[type], type }; if (minmax) { a.min = [Math.min(...arr)]; a.max = [Math.max(...arr)]; } accs.push(a); return accs.length - 1; };
const tIdx = addAcc(frames.map((_, k) => Math.min(clip.duration, k / FPS)), 'SCALAR', true);
const nodes = B.map((b, i) => ({ name: b.name, translation: rest[i].p.toArray(), rotation: rest[i].q.toArray(), children: B.map((_, j) => j).filter((j) => par[j] === i) }));
nodes.forEach((n) => { if (!n.children.length) delete n.children; });
const channels = [], samplers = [];
B.forEach((b, i) => {
  const r = addAcc(frames.flatMap((F) => F[i].q.toArray()), 'VEC4'); samplers.push({ input: tIdx, output: r, interpolation: 'LINEAR' }); channels.push({ sampler: samplers.length - 1, target: { node: i, path: 'rotation' } });
  if (par[i] < 0) { const tr = addAcc(frames.flatMap((F) => F[i].p.toArray()), 'VEC3'); samplers.push({ input: tIdx, output: tr, interpolation: 'LINEAR' }); channels.push({ sampler: samplers.length - 1, target: { node: i, path: 'translation' } }); }
});
const roots = B.map((_, i) => i).filter((i) => par[i] < 0);
const json = { asset: { version: '2.0', generator: 'vibesong tools/motion/fbx2glb.mjs' }, scene: 0, scenes: [{ nodes: roots }], nodes, animations: [{ name: clipName, channels, samplers }], accessors: accs, bufferViews: views, buffers: [{ byteLength: off }] };
const pad = (b, c) => { const n = (4 - (b.length % 4)) % 4; return n ? Buffer.concat([b, Buffer.alloc(n, c)]) : b; };
const J = pad(Buffer.from(JSON.stringify(json)), 0x20), BIN = pad(Buffer.concat(bin), 0);
const hdr = Buffer.alloc(12); hdr.writeUInt32LE(0x46546c67, 0); hdr.writeUInt32LE(2, 4); hdr.writeUInt32LE(12 + 8 + J.length + 8 + BIN.length, 8);
const ch = (len, type) => { const h = Buffer.alloc(8); h.writeUInt32LE(len, 0); h.writeUInt32LE(type, 4); return h; };
fs.writeFileSync(out, Buffer.concat([hdr, ch(J.length, 0x4e4f534a), J, ch(BIN.length, 0x004e4942), BIN]));
console.log(`fbx2glb ${inp} -> ${out}: ${B.length} bones, roots ${roots.map((i) => names[i])}, ${N} frames @${FPS}, dur ${clip.duration.toFixed(2)}s; rest pelvis ${rest[0].p.toArray().map((v) => v.toFixed(3))}, frame0 pelvis ${frames[0][0].p.toArray().map((v) => v.toFixed(3))}`);
