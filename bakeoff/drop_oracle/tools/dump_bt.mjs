// (bt) engine-parity state for the native act-3 BATTLE port (112.4667-119.0: RAP_FIRE, SENT_CUT, RAP_MOTH, RAP_LOOP, T5, TRIPLE TECH, the
// k09 hero shot, the ring front; engine/checkpoints/native_battle_world.md, schema there). Shared by W / FXB / FXP / CAST. Renders the
// engine at HZ (default 120, no motion blur) over [FROM, TO] and records after each frame from battle.js's dump hook globalThis.__ST_BTL
// (+ its per-frame in-frame captures `last.bt`): camera (incl. shake + the shot's look), heroesAt(tw) + figure points, bugsAt(tw) + group
// matrices, the three stage spots (cone, pool, light: in-frame values), the books, the FX group (20 pieces: in-frame visibility / opacity +
// matrices, instanced updraft / waveBits matrices while visible), the giant pencil + the k09 tip / Jade motion figure, particle counts.
// Matrices = three.js matrixWorld (column-major 16), engine units.
// node tools/dump_bt.mjs <out.json> [FROM TO HZ]
import { openEngine } from './eng_page.mjs'; import fs from 'node:fs';
const OUT = process.argv[2]; const FROM = +(process.argv[3] || 112.4), TO = +(process.argv[4] || 119.05), HZ = +(process.argv[5] || 120);
const E = await openEngine({ from: FROM, to: TO, mblur: 0 });
const ts = []; for (let i = 0; FROM + i / HZ <= TO + 1e-9; i++) ts.push(+(FROM + i / HZ).toFixed(6));
const res = { hz: HZ, from: FROM, t: [], tw: [], cam: [], heroes: { jade: [], charlie: [], max: [] }, fig: [], bugs: [], spots: [], books: [], checker: [], dark: [],
  fx: [], pencil: [], k9: [], parts: [], flash: [] };
const B = 30;
for (let i = 0; i < ts.length; i += B) {
  const part = await E.page.evaluate(async (tt) => {
    const r6 = (v) => Math.round(v * 1e6) / 1e6; const a3 = (v) => (v ? [r6(v.x), r6(v.y), r6(v.z)] : null);
    const wv = (o) => { for (let q = o; q; q = q.parent) if (!q.visible) return 0; return 1; };
    const M = (o) => { o.updateWorldMatrix(true, false); return o.matrixWorld.elements.map(r6); };
    const T = (o) => ({ v: wv(o), m: M(o) });
    const J = (o) => JSON.parse(JSON.stringify(o, (k, v) => (v && v.isVector3 ? [r6(v.x), r6(v.y), r6(v.z)] : v && v.isColor ? '#' + v.getHexString() : typeof v === 'number' ? r6(v) : v)));
    const out = [];
    for (const t of tt) {
      await window.ENGINE.render(t);
      const D = globalThis.__ST_BTL; if (!D || !D.last || Math.abs(D.last.t - t) > 1e-6 || !D.last.bt) { out.push(null); continue; }
      const L = D.last, sh = L.sh, W = D.W, P = D.P, cast = D.cast, bt = L.bt;
      const cam = { pos: a3(L.pos), tgt: a3(sh.tgt), fov: r6(sh.fov), focus: a3(sh.focus || sh.tgt), look: J(sh.look || null), ext: L.shadowExtent };
      const hs = {}; const fig = {};
      for (const n of ['jade', 'charlie', 'max']) { const s = L.H[n] || {};
        hs[n] = J({ x: s.x, y: s.y, z: s.z, anim: s.anim, frame: s.frame ?? null, t: s.t ?? null, facing: s.facing ?? null, rotY: s.rotY ?? 0, hat: s.hat ?? null, pencil: !!s.pencil, visible: s.visible !== false });
        const g = W.heroes[n]; let hR = null, hL = null; try { if (g.hand) { hR = a3(g.hand('R', g.position.clone())); hL = a3(g.hand('L', g.position.clone())); } } catch (e) { }
        fig[n] = { g: { v: bt.heroV[n], m: M(g) }, hR, hL }; }
      const bugs = {}; for (const b of Object.keys(cast.C)) { const c = cast.C[b]; bugs[b] = { s: J(L.S[b] || null), g: { v: bt.bugV[b], m: M(c.g) }, anchor: a3(cast.anchor(b, c.g.position.clone())) }; }
      const spots = P.spots.map((sp, i) => { const q = L.spotsIn[i]; return { cone: { v: q[3], m: M(sp.cone), op: r6(q[1]), col: sp.cone.material.color.toArray().map(r6) },
        pool: { v: q[4], m: M(sp.pool), op: r6(q[2]), col: sp.pool.material.color.toArray().map(r6) },
        light: { i: r6(q[0]), col: sp.light.color.toArray().map(r6), pos: a3(sp.light.position), tgt: a3(sp.tgt.position), angle: r6(sp.light.angle), pen: r6(sp.light.penumbra), dist: r6(sp.light.distance), decay: r6(sp.light.decay) } }; });
      const books = P.books.map((b, i) => ({ v: bt.bookV[i], m: bt.bookM[i].map(r6) }));   // in-frame (the drawn YXZ rotation, before render()'s finally resets the order)
      const ci = L.checkerIn; const checker = { v: ci[0], op: r6(ci[1]), p: ci.slice(2, 5).map(r6), sc: [r6(ci[5]), r6(ci[6])] };
      const fx = {}; bt.fx.forEach(([name, v, op], k) => { const o = bt.fxObj[k]; const r = { v, op: r6(op), m: M(o) };
        if (v && o.isInstancedMesh) { const e = o.instanceMatrix.array; r.inst = Array.from(e.subarray(0, o.count * 16), r6); }
        fx[name] = r; });
      const pencil = { v: bt.pencil[0], m: bt.pencil.slice(1).map(r6) };
      const k9 = bt.k9 ? { root: bt.k9[0], tip: { v: bt.k9[1], m: bt.k9tipM.map(r6) }, fig: { v: bt.k9[2], m: bt.k9figM.map(r6) } } : null;
      out.push({ t, tw: L.tw, cam, hs, fig, bugs, spots, books, checker, dark: r6(L.dark), fx, pencil, k9, parts: bt.parts, flash: bt.flash });
    }
    return out; }, ts.slice(i, i + B));
  for (const p of part) { if (!p) continue; res.t.push(p.t); res.tw.push(p.tw); res.cam.push(p.cam); for (const n in p.hs) res.heroes[n].push(p.hs[n]); res.fig.push(p.fig);
    res.bugs.push(p.bugs); res.spots.push(p.spots); res.books.push(p.books); res.checker.push(p.checker); res.dark.push(p.dark);
    res.fx.push(p.fx); res.pencil.push(p.pencil); res.k9.push(p.k9); res.parts.push(p.parts); res.flash.push(p.flash); }
  console.log('t', ts[Math.min(i + B, ts.length) - 1], 'n', res.t.length);
}
const sc = await E.page.evaluate(() => { const D = globalThis.__ST_BTL; const r6 = (v) => Math.round(v * 1e6) / 1e6; const a3 = (v) => [r6(v.x), r6(v.y), r6(v.z)];
  const o3 = (O) => Object.fromEntries(Object.entries(O).map(([k, v]) => [k, a3(v)]));
  const C = D.BT || {};
  return { PARTY: o3(D.PARTY), STAGEB: o3(D.STAGEB), BUGB: o3(D.BUGB), BOOK_A: D.BOOK_A, FALL: D.FALL, BAND_T: D.BAND_T, BAND_CUT: D.BAND_CUT, T1_CUT: D.T1_CUT,
    bookDims: D.P.books.map((b) => b.userData.h), shots: (D.SHOTS || []).map(([t0]) => t0),
    BT: Object.fromEntries(Object.entries(C).map(([k, v]) => [k, v && v.isVector3 ? a3(v) : v && typeof v === 'object' && !Array.isArray(v) ? o3(v) : v])) }; });
Object.assign(res, sc);
fs.writeFileSync(OUT, JSON.stringify(res)); console.log('bt tracks done', res.t.length, 'samples'); await E.close();
