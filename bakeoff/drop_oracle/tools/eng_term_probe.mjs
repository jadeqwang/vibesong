// (v2look) single-light-term A/B in the engine at t: renders as is, then with only one lighting term on (env IBL / hemi / sun +-shadow / fill),
// post look/atmos/AO/DOF off in the term variants ("bare") so they compare to Godot --mode <x>0 stills.   node tools/eng_term_probe.mjs <outdir> <t>
import { openEngine } from '../../godot_look/tools/eng_page.mjs'; import fs from 'node:fs';
const [out, ts] = process.argv.slice(2); const t = +ts; fs.mkdirSync(out, { recursive: true });
const E = await openEngine({ from: 94.2, to: 107.15, mblur: 0 });
const save = async (n) => { const png = await E.page.evaluate(() => window.ENGINE.capture()); fs.writeFileSync(`${out}/${n}.png`, Buffer.from(png, 'base64')); };
await E.page.evaluate(() => { const P = window.ENGINE.post, orig = P.render; window.__V = null; window.__info = null;
  P.render = (scene, camera, target) => { const V = window.__V; const L = []; scene.traverse((o) => { if (o.isLight) L.push(o); });
    window.__info = { envInt: scene.environmentIntensity, env: !!scene.environment, lights: L.map((l) => ({ type: l.type, name: l.name, i: l.intensity, c: l.color.toArray(), g: l.groundColor ? l.groundColor.toArray() : null, cast: l.castShadow, vis: l.visible,
      pos: l.position.toArray(), tg: l.target ? l.target.position.toArray() : null, sh: l.shadow ? { bias: l.shadow.bias, nb: l.shadow.normalBias, r: l.shadow.radius } : null })), params: { ...P.params } };
    if (V) { const sun = L.find((l) => l.isDirectionalLight && l.castShadow); const tog = { env: V.includes('env'), hemi: V.includes('hemi'), sun: V.includes('sun'), fill: V.includes('fill') };
      const keep = []; if (!tog.env) { keep.push(['env', scene.environmentIntensity]); scene.environmentIntensity = 0; }
      for (const l of L) { const k = l.isHemisphereLight ? 'hemi' : l === sun ? 'sun' : l.isDirectionalLight ? 'fill' : 'other';
        if (!tog[k]) { keep.push([l, l.intensity]); l.intensity = 0; } }
      let sc = null; if (V.includes('noshadow') && sun) { sc = sun.castShadow; sun.castShadow = false; }
      if (V.includes('bare')) { P.params.atmos = 0; P.params.rays = 0; P.params.bloom = 0; P.params.dof = 0; P.params.ao = 0; if (P.look) { const lb = P.look.begin; P.look.begin = (...a) => { const r = lb.apply(P.look, a); P.look.on = false; return r; }; window.__lb = lb; } }
      const r = orig.call(P, scene, camera, target);
      for (const [o, v] of keep) { if (o === 'env') scene.environmentIntensity = v; else o.intensity = v; } if (sc != null) sun.castShadow = sc; if (window.__lb) { P.look.begin = window.__lb; window.__lb = null; }
      return r; }
    return orig.call(P, scene, camera, target); }; });
const R = async (v, n) => { await E.page.evaluate((vv) => { window.__V = vv; }, v); await E.page.evaluate((tt) => window.ENGINE.render(tt), t); await save(n); };
await R(null, 'a_asis'); await R(null, 'a_asis');
console.log(await E.page.evaluate(() => JSON.stringify(window.__info, null, 0)));
for (const v of ['bare env hemi sun fill', 'bare env', 'bare hemi', 'bare sun', 'bare sun noshadow', 'bare fill', 'bare env hemi', 'bare']) await R(v, 'v_' + v.replace(/ /g, '_'));
await E.close();
