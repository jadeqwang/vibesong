// (a2) engine-parity hero + Room A state for the native act3.drop port (engine/checkpoints/native_drop_a2_world.md): renders the engine at
// HZ (default 120) over [FROM, TO] (no motion blur) and records, after each frame() call, from drop_r5.js's dump hook globalThis.__DROP_R5:
//   heroes  jade / charlie / max  roomATracksR5 .state(t): x y z h air (+ the plan segments once: kind t0 t1 touch ...)
//   room    recvC() crysC() A.slab.tipPos() lens jack (amp) world points, firefly {v, p, glow (= fireflyAt's return)}, plateHeld, fall
//   cam     cameraA5(t, t, st, TR): pos tgt fov focus (springCam rigs included)
//   gtr     Max's voxel guitar strum point (the engine cable's start)
// + scalars tGate, tLip, tR, tJolt, plugT0.   node tools/dump_heroes.mjs <out.json> [FROM TO HZ]
import { openEngine } from './eng_page.mjs'; import fs from 'node:fs';
const OUT = process.argv[2]; const FROM = +(process.argv[3] || 86.385), TO = +(process.argv[4] || 94.3), HZ = +(process.argv[5] || 120);
const E = await openEngine({ from: FROM, to: TO, mblur: 0 });
const ts = []; for (let i = 0; FROM + i / HZ <= TO + 1e-9; i++) ts.push(+(FROM + i / HZ).toFixed(6));
const res = { hz: HZ, from: FROM, t: [], heroes: { jade: [], charlie: [], max: [] }, room: [], cam: [], gtr: [] };
const B = 40;
for (let i = 0; i < ts.length; i += B) {
  const part = await E.page.evaluate(async (tt) => {
    const r6 = (v) => Math.round(v * 1e6) / 1e6; const a3 = (v) => [r6(v.x), r6(v.y), r6(v.z)];
    const out = [];
    for (const t of tt) {
      window.ENGINE.render(t); const D = globalThis.__DROP_R5; if (!D) { out.push(null); continue; }
      const st = {}; for (const n of ['jade', 'charlie', 'max']) { const s = D.TR[n].state(t); st[n] = s; }
      const hs = {}; for (const n of ['jade', 'charlie', 'max']) { const s = st[n]; hs[n] = [r6(s.x), r6(s.y), r6(s.z), r6(s.h), s.air ? 1 : 0]; }
      const A = D.A; A.amp.updateMatrixWorld(true);
      const lens = A.amp.localToWorld(A.amp.userData.lens.clone()), jack = A.amp.localToWorld(A.amp.userData.jack.clone());
      const ff = D.PB.bugs.firefly; ff.updateMatrixWorld(true);
      const room = { recvC: a3(D.recvC()), crysC: a3(D.crysC()), tip: a3(A.slab.tipPos()), lens: a3(lens), jack: a3(jack),
        ff: { v: ff.visible ? 1 : 0, p: a3(ff.position), yaw: r6(ff.rotation.y), glow: r6(ff.userData.U?.glow ?? 0) },
        held: D.plateHeldA(st.charlie, t) ? 1 : 0, fall: r6(D.fallAt(t)), off: r6(D.beamOff(t)), lensK: r6(D.lensK(t)), recvY: r6(A.recv.position.y) };
      const c = D.cameraA5(t, t, st, D.TR);
      const cam = { pos: a3(c.pos), tgt: a3(c.tgt), fov: r6(c.fov), focus: c.focus?.isVector3 ? a3(c.focus) : null };
      const g = D.F.max.F.items.guitar; let gp = null; if (g) { g.updateWorldMatrix(true, false); gp = a3(g.localToWorld(g.userData.strum.clone())); }
      out.push({ t, hs, room, cam, gp });
    }
    return out; }, ts.slice(i, i + B));
  for (const p of part) { if (!p) continue; res.t.push(p.t); for (const n in p.hs) res.heroes[n].push(p.hs[n]); res.room.push(p.room); res.cam.push(p.cam); res.gtr.push(p.gp); }
  console.log('t', ts[Math.min(i + B, ts.length) - 1]);
}
const sc = await E.page.evaluate(() => { const D = globalThis.__DROP_R5; const segs = {};
  for (const n of ['jade', 'charlie', 'max']) segs[n] = (D.TR[n].segs || []).map((s) => { const o = {}; for (const [k, v] of Object.entries(s)) if (typeof v === 'number' || typeof v === 'string' || typeof v === 'boolean') o[k] = v; else if (Array.isArray(v) && v.every((x) => typeof x === 'number')) o[k] = v; return o; });
  return { tGate: D.tGate, tLip: D.tLip, tR: D.tR, tJolt: D.tJolt, plugT0: D.plugT0, segs }; });
Object.assign(res, sc);
fs.writeFileSync(OUT, JSON.stringify(res)); console.log('hero tracks done', res.t.length, 'samples; tGate', sc.tGate, 'tLip', sc.tLip); await E.close();
