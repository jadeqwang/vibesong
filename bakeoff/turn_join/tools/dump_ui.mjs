// 2D overlay plates (turn_ui.js HUD/bar shatter + subtitles: drawn by act3 make3D AFTER the post chain, once per frame at t):
// re-render the frame's orthographic overlay passes over black and over white -> premultiplied colour + alpha per pixel.
// node dump_ui.mjs <outdir>  -> <outdir>/u%04d.rgba (B over black, rgb premultiplied) + <outdir>/a%04d.u8 (alpha) for non-empty frames, index.json
import { openEngine } from './eng_page.mjs'; import fs from 'node:fs';
const OUT = process.argv[2]; fs.mkdirSync(OUT, { recursive: true });
const fps = 30, from = +(process.env.FROM || 81.4), n = +(process.env.N || 150);   // (turn_join) FROM / N env
const E = await openEngine({ from, to: from + n / fps + 0.05 });
await E.page.evaluate(() => { const r = window.ENGINE.renderer; const o = r.render.bind(r); window.__ov = [];
  r.render = (scene, cam) => { if (window.__capUI && window.__afterPost && cam.isOrthographicCamera) window.__ov.push([scene, cam]); return o(scene, cam); }; window.__rr = o;
  // only passes AFTER the 3D post chain count (FullScreenQuad post passes use ortho cameras too)
  const P = window.ENGINE.post, pr = P.render.bind(P); P.render = (a, b, c) => { window.__afterPost = false; const x = pr(a, b, c); window.__afterPost = true; return x; }; });
const idx = { frames: {} };
for (let k = 0; k < n; k++) {
  const t = Math.round(from * fps + k) / fps;
  await E.page.evaluate(() => { window.__ov = []; window.__capUI = true; window.__afterPost = false; });
  await E.page.evaluate((tt) => window.ENGINE.render(tt), t);
  const res = await E.page.evaluate(() => { window.__capUI = false; const r = window.ENGINE.renderer; const gl = r.getContext(); const W = r.domElement.width, H = r.domElement.height;
    if (!window.__ov.length) return null;
    const grab = (c) => { r.setRenderTarget(null); r.setClearColor(c, 1); r.clear(); r.autoClear = false; for (const [s, cm] of window.__ov) window.__rr(s, cm); r.autoClear = true;
      const px = new Uint8Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px); return px; };
    const B = grab(0x000000), Wt = grab(0xffffff); r.setClearColor(0x000000, 1);
    const out = new Uint8Array(W * H * 4); let any = 0;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = ((H - 1 - y) * W + x) * 4, o = (y * W + x) * 4;
      const a = 255 - ((Wt[i] - B[i]) + (Wt[i + 1] - B[i + 1]) + (Wt[i + 2] - B[i + 2])) / 3; out[o] = B[i]; out[o + 1] = B[i + 1]; out[o + 2] = B[i + 2]; out[o + 3] = Math.max(0, Math.min(255, Math.round(a))); if (a > 2) any++; }
    if (!any) return { empty: true, n: window.__ov.length };
    let s = ''; for (let i = 0; i < out.length; i += 0x8000) s += String.fromCharCode.apply(null, out.subarray(i, i + 0x8000)); return { b64: btoa(s), n: window.__ov.length, any }; });
  if (res && res.b64) { fs.writeFileSync(`${OUT}/u${String(k).padStart(4, '0')}.rgba`, Buffer.from(res.b64, 'base64')); idx.frames[k] = res.any; }
  if (k % 30 === 0) console.log('t', t.toFixed(3), res ? (res.empty ? 'empty' : res.any + ' px') : 'no overlay');
}
fs.writeFileSync(`${OUT}/index.json`, JSON.stringify(idx)); await E.close(); console.log('ui done', Object.keys(idx.frames).length, 'frames with overlay');
