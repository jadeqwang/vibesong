// engine stills for debugging the port: node eng_still.mjs <outdir> <frame,frame,..> [cam show|trio] [mode,mode..]
// modes: full | noatmos (atmos+rays off) | noao | nopost (atmos, rays, dof, bloom, ao off) | nocs (colour script off)
import { openEngine } from './eng_page.mjs'; import fs from 'node:fs';
const [out, fl, camName = 'show', ml = 'full'] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const frames = fl.split(',').map(Number), modes = ml.split(',');
const E = await openEngine({ from: 81.4, to: 86.4 });
// trio: the exact recorded trio camera (out/frames_trio.json, first sub-frame of the frame) replaces the show camera
const TRIO = camName === 'trio' ? JSON.parse(fs.readFileSync(new URL('../out/frames_trio.json', import.meta.url), 'utf8')) : null;
if (TRIO) await E.page.evaluate(() => { const P = window.ENGINE.post, orig = P.render.bind(P);
  P.render = (scene, camera, target) => { const c0 = window.__trioCam; if (!c0 || !camera.isPerspectiveCamera) return orig(scene, camera, target);
    const c = camera.clone(); c.position.fromArray(c0.p); c.quaternion.fromArray(c0.q); c.fov = c0.fov; c.near = c0.near; c.far = c0.far; c.updateProjectionMatrix(); c.updateMatrixWorld(true); return orig(scene, c, target); }; });
for (const f of frames) for (const mode of modes) {
  const t = (2442 + f) / 30;
  if (TRIO) { const sub = TRIO.calls[f].log.find((x) => x.k === 'sub' && x.mode === 'sub') || TRIO.calls[f].log.find((x) => x.k === 'final'); await E.page.evaluate((c) => { window.__trioCam = c; }, sub.cam); }
  await E.page.evaluate((m) => { const P = window.ENGINE.post; const o = P.__orig ||= P._chain.bind(P);
    P._chain = (s, c) => { const save = { ...P.params }; const F = P.finalMat.uniforms; const cs = F.uCsOn ? F.uCsOn.value : 0;
      if (m === 'noatmos' || m === 'nopost') { P.params.atmos = 0; P.params.rays = 0; }
      if (m === 'noao' || m === 'nopost') P.params.ao = 0;
      if (m === 'nopost') { P.params.dof = 0; P.params.bloom = 0; }
      const lsave = []; if (m.includes('sun0') || m.includes('amb0') || m.includes('fill0')) s.traverse((L) => { if (!L.isLight) return;
        const sunL = L.isDirectionalLight && L.castShadow, fillL = L.isDirectionalLight && !L.castShadow, amb = L.isHemisphereLight;
        if ((m.includes('sun0') && sunL) || (m.includes('amb0') && amb) || (m.includes('fill0') && fillL)) { lsave.push([L, L.intensity]); L.intensity = 0; } });
      const eI = s.environmentIntensity; if (m.includes('amb0')) s.environmentIntensity = 0;
      if (m.includes('sun0') || m.includes('amb0') || m.includes('fill0')) { P.params.atmos = 0; P.params.rays = 0; P.params.ao = 0; P.params.dof = 0; P.params.bloom = 0; }
      const r = o(s, c); Object.assign(P.params, save); for (const [L, i] of lsave) L.intensity = i; s.environmentIntensity = eI; return r; };
    const fin = P.__fin ||= P._render.bind(P); P._render = (s, c, tg) => { const F = P.finalMat.uniforms; if (m === 'nocs' && F.uCsOn) { const oo = P._csFrame.bind(P); P._csFrame = () => { F.uCsOn.value = 0; }; const r = fin(s, c, tg); P._csFrame = oo; return r; } return fin(s, c, tg); };
  }, mode);
  await E.page.evaluate((tt) => window.ENGINE.render(tt), t);
  const png = await E.page.evaluate(() => window.ENGINE.capture()); fs.writeFileSync(`${out}/${camName}_f${String(f).padStart(4, '0')}_${mode}.png`, Buffer.from(png, 'base64'));
}
await E.close(); console.log('stills done');
