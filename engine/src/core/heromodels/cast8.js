// models r8 cast (2026-11-24): grafted generated heads for MAX and CHARLIE on their r6 bodies, plus Charlie's modelled flat cap.
// Only with FIGDESIGN 'r7' AND FACEDESIGN 'G8' (= Jade's G face + the r8 cast heads; facegen.js); every other mode leaves Max and
// Charlie exactly as r6. Heads come from tools/sprites/graft_head.py (faces/gen_<tag>.js, r7 head space: chin 76.2, face front
// 7.6) and are lifted 0.4 (one fine row) onto the r6 chin (76.6); face states from genface_states.py (faces/genstates_<tag>.js).
import { superEllipsoid, roundBox, clip, P } from './sdf.js';
import { liftPrim } from './r7kit.js';
import { genHeadPrim, genPalette, genFaceRig, CAST8 } from './facegen.js';
import MAXH from './faces/gen_max_cute.js';
import CHAH from './faces/gen_charlie_cute.js';
import ST_MAX from './faces/genstates_max_cute.js';
import ST_CHA from './faces/genstates_charlie_cute.js';

const LIFT8 = 0.4;
/** swap the head of an r6 Max / Charlie model (M) for the grafted one; no-op unless the r8 cast switch is on */
export function castHead8(M, vname) {
  if (!CAST8 || !(vname === 'max' || vname.startsWith('charlie'))) return;
  const D = vname === 'max' ? MAXH : CHAH, S = vname === 'max' ? ST_MAX : ST_CHA;
  M.prims = M.prims.filter((p) => p.part !== 'head' || p.keep8); M.decals = (M.decals || []).filter((d) => !(d.parts && d.parts.length === 1 && d.parts[0] === 'head'));
  M.cuts = (M.cuts || []).filter((c) => !(c.parts && c.parts.includes('head')));
  M.palette = { ...M.palette, ...genPalette(D, S), cap8: '#d8c9a8', capBand8: '#b9a77f', capShade8: '#c4b38e' };
  M.prims.push(P(roundBox([0.4, 75.25, 0], [3.0, 4.75, 3.0], 1.6), 'head', 'skin'));                                   // neck (r6 headBase: 70.5 .. 80)
  const GH = genHeadPrim(D); M.prims.push(liftPrim(P(GH, 'head', GH.mat, { prio: 3 }), LIFT8));
  if (vname === 'charlie') for (const p of flatCap8(D)) M.prims.push(liftPrim(p, LIFT8));
  M.partLook = { head: { ao: 0.12, edge: 0.06, jitter: 0.015, inset: 0.15, edgeAttr: true } };
  M.faceRig = (m, palette) => genFaceRig(m, palette, Math.round(LIFT8 * 2.5), S);
}
/**
 * Charlie's beige flat (newsboy) cap, modelled: a soft eight-panel crown pulled forward over the brim, a darker band, a short stiff
 * brim, a button on top. Fitted to the grafted head's hair box (D.hairbox = [xmin, xmax, |z|max] above the brows, D.top).
 */
function flatCap8(D) {
  const [x0, x1, zm] = D.hairbox || [-9, 8, 9], top = D.top, cx = (x0 + x1) / 2 + 0.8, rx = (x1 - x0) / 2 + 1.1, rz = zm + 0.9, yb = top - 4.6;
  const crown = superEllipsoid([cx + 0.6, yb + 1.6, 0], [rx + 0.4, 4.0, rz], 2.3);
  const panel = (x, y, z) => { const a = Math.atan2(z, x - cx); return Math.abs(Math.sin(4 * a)) < 0.1 ? 0.25 : 0; };   // eight panel seams
  const out = [];
  out.push(P({ f: (x, y, z) => Math.max(crown.f(x, y, z) + panel(x, y, z), yb - y), bb: crown.bb }, 'head', (x, y, z) => panel(x, y, z) > 0 ? 'capShade8' : 'cap8', { prio: 6 }));
  out.push(P(clip(superEllipsoid([cx, yb + 0.1, 0], [rx, 0.9, rz - 0.3], 2.2), () => true), 'head', 'capBand8', { prio: 6 }));
  out.push(P(roundBox([x1 + 2.0, yb - 0.2, 0], [2.6, 0.45, rz * 0.62], 0.4), 'head', 'capBand8', { prio: 6 }));   // brim
  out.push(P(superEllipsoid([cx + 0.6, yb + 5.5, 0], [0.8, 0.5, 0.8], 2), 'head', 'capBand8', { prio: 7 }));       // button
  return out;
}
