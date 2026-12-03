// (v2) engine-parity hero + room state for the native act-3 verse-2 port (engine/checkpoints/native_verse2_world.md, schema there):
// renders the engine at HZ (default 120, no motion blur) over [FROM, TO] and records, after each frame, from verse2_r5.js's dump hooks
// globalThis.__V2_R52 (room 2, t < 101) / __V2_R5B (room B): heroes (talos tracks .state(t)), the frame's camera, room state, bug / cap /
// glow / crosshair transforms, figure points (heads, hands, Charlie's cap joint). Matrices = three.js matrixWorld (column-major, 16).
// node tools/dump_v2.mjs <out.json> [FROM TO HZ]
import { openEngine } from './eng_page.mjs'; import fs from 'node:fs';
const OUT = process.argv[2]; const FROM = +(process.argv[3] || 94.2333), TO = +(process.argv[4] || 107.15), HZ = +(process.argv[5] || 120);
const E = await openEngine({ from: FROM, to: TO, mblur: 0 });
const ts = []; for (let i = 0; FROM + i / HZ <= TO + 1e-9; i++) ts.push(+(FROM + i / HZ).toFixed(6));
const res = { hz: HZ, from: FROM, t: [], room: [], heroes: { jade: [], charlie: [], max: [] }, cam: [], fig: [], s: [] };
const B = 30;
for (let i = 0; i < ts.length; i += B) {
  const part = await E.page.evaluate(async (tt) => {
    const r6 = (v) => Math.round(v * 1e6) / 1e6; const a3 = (v) => (v ? [r6(v.x), r6(v.y), r6(v.z)] : null);
    const wv = (o) => { for (let q = o; q; q = q.parent) if (!q.visible) return 0; return 1; };
    const M = (o) => { o.updateWorldMatrix(true, false); return o.matrixWorld.elements.map(r6); };
    const T = (o) => ({ v: wv(o), m: M(o) });
    const V = (o) => { const p = { x: 0, y: 0, z: 0 }; o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return [r6(e[12]), r6(e[13]), r6(e[14])]; };
    const out = [];
    for (const t of tt) {
      await window.ENGINE.render(t);
      const D = t >= 101.0 ? globalThis.__V2_R5B : globalThis.__V2_R52; if (!D || !D.last || Math.abs(D.last.t - t) > 1e-6) { out.push(null); continue; }
      const L = D.last; const room = t >= 101.0 ? 'B' : '2';
      const hs = {}; for (const n of ['jade', 'charlie', 'max']) { const s = L.st[n]; hs[n] = [r6(s.x), r6(s.y), r6(s.z), r6(s.h), s.air ? 1 : 0]; }
      // figure points (the engine's voxel figures: CAST uses them only as targets / fallbacks)
      const F = D.F; const chf = room === '2' ? L.ch : F.charlie; const fig = {};
      for (const [n, f] of [['jade', F.jade], ['charlie', chf], ['max', F.max]]) { f.group.updateWorldMatrix(true, true); const J = f.F.J;
        let hR = null, hL = null; try { hR = a3(f.hand("R")); hL = a3(f.hand("L")); } catch (e) { }
        fig[n] = { head: V(J.head), hR, hL }; if (J.cap) fig[n].cap = M(J.cap); }
      fig.charlieNH = room === '2' ? (L.ch === F.charlieNH ? 1 : 0) : 0;
      let cam, s;
      if (room === '2') {
        cam = { pos: a3(L.pos), tgt: a3(L.tgt), fov: r6(L.fov), focus: a3(L.focus), dof: L.dof ?? null };
        const X = D.X, Hd = X.housing.userData, PB = D.PB, Q = D.Q;
        s = { liftY: r6(X.lift.position.y), plateY: r6(X.lift.userData.plate.position.y), edge: X.lift.userData.edgeMat.color.toArray().map(r6),
          cogRy: r6(Hd.cog.rotation.y), skin: Hd.skin.visible ? 1 : 0, rings: Hd.rings.map((r) => [r.visible ? 1 : 0, r6(r.scale.x), r6(r.material.opacity)]), jx: r6(L.jx),
          cap: T(PB.cap), lb: T(Q.ladybug), beetle: T(PB.bugs.beetle), beetleU: { ringR: PB.bugs.beetle.userData.U?.ringR ?? null },
          ff: { ...T(PB.bugs.firefly), glow: r6(PB.bugs.firefly.userData.U?.glow ?? 0) }, hatOff: D.hatOff(t) ? 1 : 0,
          burst: { v: wv(D.P.burst) } };
      } else {
        const c = L.cam; cam = { pos: a3(c.pos), tgt: a3(c.tgt), fov: r6(c.fov), focus: a3(c.focus || c.tgt), dof: c.dof ?? null, fp: c.fp ? 1 : 0, r5: c.r5 ? JSON.parse(JSON.stringify(c.r5, (k, v) => (v && v.isVector3 ? [r6(v.x), r6(v.y), r6(v.z)] : typeof v === 'number' ? r6(v) : v))) : null };
        const X = D.X, R = D.R, PB = D.PB, Q = D.Q, P = D.P; const tp = X.tripod; const cr = tp.crystal, rc = X.recv.userData.crystal;
        const C = R.cross; const b0 = R.beams[0]; const segs = b0.segs.filter(([cc]) => cc.visible && wv(cc)).map(([cc]) => [...a3(cc.position), r6(cc.scale.x), r6(cc.scale.y), ...cc.quaternion.toArray().map(r6)]);
        s = { open: r6(L.open), lit: L.lit ? 1 : 0, held: L.held ? 1 : 0, ampOn: L.ampOn ? 1 : 0, stall: D.stall(t) ? 1 : 0, bridge: r6(D.bridgeAt(t)),
          bridgeCol: r6(Math.max(0, Math.min(1, (t - 105.85) / 0.9)) * 1.05), yi: T(P.yiBridge), yiS: P.yiBridge.scale.toArray().map(r6),
          lens: X.amp.userData.lensMat.color.toArray().map(r6), curtain: { v: X.curtain.visible ? 1 : 0, uT: r6(X.curtain.U.uT.value), uOpen: r6(X.curtain.U.uOpen.value), uFlash: r6(X.curtain.U.uFlash.value) },
          slabY: r6(X.plate.userData.slab.position.y), plateEdge: X.plate.userData.edgeMat.color.toArray().map(r6), ringOp: r6(X.socket.userData.ring.material.opacity),
          tp: T(tp), tpLegs: tp.legs.map(M), tpFeet: tp.feet.map(V), crys: a3(cr.centre()), crysE: r6(cr.mat.emissiveIntensity), crysGem: M(cr.gem),
          recvC: a3(D.recvC()), rcE: r6(rc.mat.emissiveIntensity), rcGlow: [rc.glow.visible ? 1 : 0, r6(rc.glow.scale.x), r6(rc.glow.material.opacity)], rcGem: M(rc.gem),
          rcRing: { v: rc.ring.visible ? 1 : 0, m: M(rc.ring), op: r6(rc.ring.material.opacity) },
          cap2: T(X.cap2), moth: T(PB.bugs.moth), lb: T(Q.ladybug),
          glows: R.glows.map((g) => [wv(g), ...a3(g.position), r6(g.scale.x), r6(g.material.opacity)]),
          beam: { v: wv(b0), segs }, cross: C ? { g: [r6(C.g.position.x), r6(C.g.position.y)], ringOp: r6(C.ring.material.opacity), ringS: [r6(C.ring.scale.x), r6(C.ring.scale.y)], dotOp: r6(C.dot.material.opacity) } : null,
          jadeHidden: F.jade.F.J.head.visible ? 0 : 1 };
      }
      out.push({ t, room, hs, cam, fig, s });
    }
    return out; }, ts.slice(i, i + B));
  for (const p of part) { if (!p) continue; res.t.push(p.t); res.room.push(p.room); for (const n in p.hs) res.heroes[n].push(p.hs[n]); res.cam.push(p.cam); res.fig.push(p.fig); res.s.push(p.s); }
  console.log('t', ts[Math.min(i + B, ts.length) - 1], 'n', res.t.length);
}
const sc = await E.page.evaluate(() => { const A = globalThis.__V2_R52, Bb = globalThis.__V2_R5B; const r6 = (v) => Math.round(v * 1e6) / 1e6; const a3 = (v) => [r6(v.x), r6(v.y), r6(v.z)];
  const segs = (TR) => { const o = {}; for (const n of ['jade', 'charlie', 'max']) o[n] = (TR[n].segs || []).map((s) => { const q = {}; for (const [k, v] of Object.entries(s)) if (['number', 'string', 'boolean'].includes(typeof v)) q[k] = v; else if (Array.isArray(v) && v.every((x) => typeof x === 'number')) q[k] = v; return q; }); return o; };
  const M = (o) => { o.updateWorldMatrix(true, false); return o.matrixWorld.elements.map(r6); };
  const PB = A.PB;
  return { room2: { segs: segs(A.TR), stompT: A.stompT, tTake: A.tTake, hopOffTouch: A.hopOff.touch, vaultTouch: A.vaultSeg.touch, treeC: a3(A.treeC), treeR: A.treeR,
      treeBox: [a3(A.treeBox.min), a3(A.treeBox.max)], capRest: a3(A.capRest), GX: A.GX, GZ: A.GZ, EH: A.EH, EW: A.EW, ED: A.ED, GAP: A.GAP, FFw: A.FFw, GLITCH: A.GLITCH,
      letters: { B: M(PB.letterB), E: M(PB.letterE), cause: M(PB.letterCause), crumbs: M(PB.crumbs) }, housing: M(A.X.housing), terrace: M(A.X.terrace), block: M(A.X.block) },
    roomB: { segs: segs(Bb.TR), tPick: Bb.tPick, tPlant: Bb.tPlant, tLit: Bb.tLit, lens0: a3(Bb.lens0), stackHit: a3(Bb.stackHit), PLATE_PT: a3(Bb.PLATE_PT), tReach: Bb.tReach, tPull: Bb.tPull,
      amp: M(Bb.X.amp), stack: M(Bb.X.stack), plate: M(Bb.X.plate), socket: M(Bb.X.socket), recv: M(Bb.X.recv), curtainG: M(Bb.X.curtainG) } }; });
Object.assign(res, sc);
fs.writeFileSync(OUT, JSON.stringify(res)); console.log('v2 tracks done', res.t.length, 'samples; tPlant', sc.roomB.tPlant, 'tLit', sc.roomB.tLit); await E.close();
