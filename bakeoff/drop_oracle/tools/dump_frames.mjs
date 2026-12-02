// Per-frame engine state for the look port: every post.render call (cameras of every motion-blur sub-frame, exactly as the
// reference clips: --mblur 8 --shutter 0.33) + at each output frame the dynamic state (object matrices / visibility / material
// uniforms / attribute versions as diffs vs the first frame) + globals (lights, post params, final-pass uniforms, colour script).
// node dump_frames.mjs --cam show|trio --out file.json [--from 81.4 --to 86.4 --fps 30 --mblur 8]
import { openEngine } from './eng_page.mjs'; import fs from 'node:fs';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1]]); return a; }, []));
const cam = A.cam || 'show', fps = +(A.fps || 30), from = +(A.from || 81.4), to = +(A.to || 86.4), mblur = +(A.mblur || 8);
const E = await openEngine({ from, to, mblur, shutter: 0.33 });
await E.page.evaluate(async () => { window.__env = await import('/src/env.js'); window.__util = await import('/src/util.js'); window.__paint = await import('/src/scenes/act3/world/paint.js'); });
if (cam === 'trio') {   // == engine/tools/gltf_cast/trio.mjs (dist 210) installed BEFORE our logger, so the logger sees the trio camera
  await E.page.evaluate((d) => { window.__dist = d; const P = window.ENGINE.post, orig = P.render.bind(P);
    P.render = (scene, camera, target) => { const hs = []; scene.traverse((o) => { const F = o.userData?.F; const vn = F?.model?.r10?.vname || ''; if (F && /^(jade|charlie|max)/.test(vn)) { let v = true; for (let p = o; p; p = p.parent) v &&= p.visible; if (v) hs.push(F); } });
      if (hs.length < 3) return orig(scene, camera, target);
      scene.updateMatrixWorld(true); const c = camera.clone(); const tg = camera.position.clone().set(0, 0, 0);
      for (const F of hs) { const p = F.J.legs.getWorldPosition(camera.position.clone()); tg.add(p.setY(0)); } tg.multiplyScalar(1 / hs.length);
      const s = window.__sm; if (s) tg.lerp(s, 0.85); window.__sm = tg.clone(); tg.y = 34;
      const dir = camera.position.clone().set(0.42, 0.08, 0.9).normalize(); c.fov = 30; c.near = 1; c.position.copy(tg).addScaledVector(dir, +window.__dist); c.lookAt(tg); c.updateProjectionMatrix(); c.updateMatrixWorld(true);
      return orig(scene, c, target); }; }, 210);
}
// logger: wraps post._render / _renderAccum entry (after any camera override) by hooking _chain + final
await E.page.evaluate(() => {
  const P = window.ENGINE.post; window.__log = []; window.__first = null;
  const r6 = (x) => Math.round(x * 1e6) / 1e6;
  const camRec = (camera) => { camera.updateMatrixWorld(); return { p: camera.position.toArray().map(r6), q: camera.quaternion.toArray().map(r6), fov: camera.fov, near: camera.near, far: camera.far, persp: !!camera.isPerspectiveCamera }; };
  const oChain = P._chain.bind(P);
  P._chain = (scene, camera) => { window.__log.push({ k: 'sub', t: window.__env.envUniforms.uTime.value, mode: P._acc ? P._acc.mode : 'plain', cam: camRec(camera) }); window.__lastScene = scene; return oChain(scene, camera); };
  const oFin = P._renderAccum.bind(P);
  P._renderAccum = (M, scene, camera, target) => { if (M.mode === 'final') window.__log.push({ k: 'final', t: window.__env.envUniforms.uTime.value, cam: camRec(camera) }); return oFin(M, scene, camera, target); };
  const oR = P._render.bind(P);
  P._render = (scene, camera, target) => { if (!P._acc) window.__log.push({ k: 'final', t: window.__env.envUniforms.uTime.value, cam: camRec(camera), plain: 1 }); return oR(scene, camera, target); };
  // (k8) the half-2 look IN EFFECT (look.js LookPass.begin nudges post params / final uniforms / the r5 DOF and restores them after
  // post.render, so a snapshot after the frame only sees the restored values): captured INSIDE the chain. glob.k8 = at the LAST
  // LookPass.render of the frame (= the last motion-blur sub-frame): LookPass uniforms, post.params, the active DOF material's
  // r5 uniforms, K8U (sky), K8M (world material / rim), the resolved r5 frame (look.r5); glob.fin8 = the final pass's uniforms as drawn.
  const k8num = (v) => (typeof v === 'number' || typeof v === 'boolean' ? (typeof v === 'number' ? Math.round(v * 1e6) / 1e6 : v) : v && v.isTexture ? undefined : v && v.toArray ? v.toArray().map((x) => Math.round(x * 1e6) / 1e6) : undefined);
  const k8U = (U, skip = []) => { const o = {}; for (const [k, x] of Object.entries(U)) { if (skip.includes(k)) continue; const n = k8num(x.value); if (n !== undefined) o[k] = n; } return o; };
  window.__k8last = null; window.__fin8 = null;
  if (P.look) {
    const oLR = P.look.render.bind(P.look);
    P.look.render = (post, src, dst, camera, scene) => { const r = oLR(post, src, dst, camera, scene); const L = P.look;
      const r5 = L.r5 ? JSON.parse(JSON.stringify(L.r5, (k, v) => (v && v.isVector3 ? { v3: v.toArray() } : v))) : null;
      window.__k8last = { t: window.__env.envUniforms.uTime.value, on: L.on ? 1 : 0, tod: L.tod ? L.tod.key : null, look: k8U(L.mat.uniforms, ['uTime', 'uSunDir', 'uSkyWarm']), params: { ...post.params },
        dof: k8U(post.dofMat.uniforms), dofR5: post.dofMat === post.dofMatR5 ? 1 : 0, K8U: k8U(window.__env.K8U), K8M: k8U(window.__paint.K8M, ['uR5CullA', 'uR5CullH', 'uK8ColMap']),
        r5, sun: { i: post.k8Sun ? post.k8Sun.intensity : null }, cam: camRec(camera) };
      return r; };
  }
  const oFQ = P.finalQuad.render.bind(P.finalQuad);
  P.finalQuad.render = (r) => { window.__fin8 = k8U(P.finalMat.uniforms, ['tLut', 'tCsScene']); return oFQ(r); };
  // dynamic state snapshot (diffs vs the first snapshot)
  window.__snap = () => {
    const scene = window.__lastScene; if (!scene) return null; scene.updateMatrixWorld(true);
    const st = {}; const num = (v) => (typeof v === 'number' ? r6(v) : v && v.toArray ? v.toArray().map(r6) : Array.isArray(v) ? v.map((x) => (typeof x === 'number' ? r6(x) : x && x.toArray ? x.toArray().map(r6) : null)) : null);
    scene.traverse((o) => {
      let vis = true; for (let p = o; p; p = p.parent) vis &&= p.visible;
      const rec = { v: vis ? 1 : 0 };
      if (o.isMesh || o.isLight || o.isPoints || o.isLine) {
        rec.m = o.matrixWorld.elements.map((x) => Math.round(x * 1e4) / 1e4).join(',');
        if (o.isMesh) { const g = o.geometry; rec.av = Object.entries(g.attributes).map(([k, a]) => k + ':' + a.version).join(';') + (o.isInstancedMesh ? '|im' + o.instanceMatrix.version + '|ic' + (o.instanceColor ? o.instanceColor.version : -1) + '|n' + o.count : '');
          const ms = Array.isArray(o.material) ? o.material : [o.material]; rec.mat = ms.map((m) => { const u = {}; const lp = m.userData?.lp; if (lp) for (const [k, x] of Object.entries(lp.U)) u[k] = num(x.value);
            if (m.uniforms) for (const [k, x] of Object.entries(m.uniforms)) { const n = num(x.value); if (n !== null) u[k] = n; }
            if (m.color) u.color = num(m.color); if (m.emissive) u.emissive = num(m.emissive); u.opacity = m.opacity; return JSON.stringify(u); }); }
        if (o.isLight) rec.l = JSON.stringify({ c: num(o.color), i: o.intensity, g: o.groundColor ? num(o.groundColor) : null, tg: o.target ? o.target.getWorldPosition(o.position.clone()).toArray().map(r6) : null });
      }
      st[o.uuid] = rec;
    });
    const F = P.finalMat.uniforms, fin = {}; for (const k of Object.keys(F)) { const n = num(F[k].value); if (n !== null && !(F[k].value && F[k].value.isTexture)) fin[k] = n; }
    const glob = { G: Object.fromEntries(Object.entries(window.__util.G).map(([k, x]) => [k, num(x.value)])), PAINT_U: Object.fromEntries(Object.entries(window.__paint.PAINT_U).map(([k, x]) => [k, num(x.value)])),
      HERO_U: Object.fromEntries(Object.entries(window.__paint.HERO_U).map(([k, x]) => [k, num(x.value)])), K8M_on: window.__paint.K8M.uK8On.value, R5cull: window.__paint.K8M.uR5CullN.value,
      env: Object.fromEntries(Object.entries(window.__env.envUniforms).map(([k, x]) => [k, num(x.value)])), K8U: window.__env.K8U.uK8.value,
      params: { ...P.params }, fin, bloom: { s: P.bloom.strength, r: P.bloom.radius, th: P.bloom.threshold }, envInt: scene.environmentIntensity, bgInt: scene.backgroundIntensity,
      atmos: Object.fromEntries(['uDensity', 'uHeightFall', 'uSeaY', 'uDistOffset'].map((k) => [k, P.atmosMat.uniforms[k].value])) };
    glob.k8 = window.__k8last; glob.fin8 = window.__fin8;   // (k8) see above
    return { st, glob };
  };
});
const out = { cam, fps, from, to, mblur, calls: [], frames: [] }; let base = null;
for (let f = Math.round(from * fps); f <= Math.round(to * fps); f++) {
  const t = f / fps;
  await E.page.evaluate(() => { window.__log = []; });
  await E.page.evaluate((tt) => window.ENGINE.render(tt), t);
  const { log, snap } = await E.page.evaluate(() => ({ log: window.__log, snap: window.__snap() }));
  out.calls.push({ t, log });
  if (!base) { base = snap; out.base = snap; out.frames.push({ t, d: {}, glob: snap.glob }); }
  else { const d = {}; for (const [u, r] of Object.entries(snap.st)) { const b = base.st[u]; if (!b) { d[u] = r; continue; } const x = {}; for (const k of Object.keys(r)) if (JSON.stringify(r[k]) !== JSON.stringify(b[k])) x[k] = r[k]; if (Object.keys(x).length) d[u] = x; }
    out.frames.push({ t, d, glob: snap.glob }); }
  if (f % 30 === 0) console.log('t', t.toFixed(3), 'changed', Object.keys(out.frames[out.frames.length - 1].d).length);
}
fs.writeFileSync(A.out, JSON.stringify(out)); await E.close(); console.log('dump done', out.frames.length);
