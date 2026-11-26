// Dev bench for core/motion2d.js: every contact effect on paper and on black, a runFrame run, a jumpArc jump, follow camera + trauma shake.
//   node render.js --show dev --from 3700 --to 3704 --art2d pl --res 1280x720 --mp4 out/dev/half1_v3/core/motion2d_bench.mp4
import { Stage2D, Z } from '../../core/stage2d.js';
import { PAL } from '../../core/palette.js';
import { rect } from '../../core/gfx.js';
import { Actor } from '../../core/sprites.js';
import { TextSprite } from '../../core/text.js';
import * as M from '../../core/motion2d.js';

export async function setup(ctx) {
  const st = new Stage2D(ctx, { bg: PAL.paper, dither: 0 }); st.dens = 2; st.cam.dens = 2;
  const blk = st.add(rect(400, 200, '#000000'), Z.BG2); blk.place(160, -10);
  const fl = st.add(rect(900, 2, PAL.g2), Z.PLATFORM); fl.place(-300, 28);
  const cfx = new M.ContactFX(st);
  const labels = M.FX_KINDS.map((k, i) => { const q = st.add(new TextSprite({ text: k, font: 'px', color: '#888888' }), Z.TEXT); q.place(8 + (i % 4) * 38, 168 - Math.floor(i / 4) * 44); return q; });
  const heroes = ['jade', 'max', 'charlie'].map((n) => st.add(new Actor(ctx.lib, n, { name: n }), Z.ACTOR));
  const T0 = ctx.entry.t0, J0 = 1.6, J1 = 2.3;
  const hx = (t) => 20 + 90 * Math.min(t, J0) + (t > J0 ? 70 * M.remap(t, J0, J1) + 30 * M.easeOutCubic(M.remap(t, J1, J1 + 0.5)) : 0);
  const follow = M.makeFollow((t) => hx(t), { t0: 0, omega: 5, lookAhead: 0.35 });
  return { stage: st, update(T) {
    const t = T - T0, loop = t % 1;
    const sh = M.traumaShake(t, [J1], { amp: 3 });
    st.cam.set({ x: Math.max(160, follow(t) + 40), y: 90, zoom: 1, shake: sh });
    cfx.begin(t);
    M.FX_KINDS.forEach((k, i) => { const x = 22 + (i % 4) * 38, y = 150 - Math.floor(i / 4) * 44; for (const ox of [0, 160]) for (let n = 0; n < 5; n++) cfx.emit(x + ox, y, n, k, { dir: 1, n: 3 }); });
    heroes.forEach((h, i) => {
      const tt = t - M.stagger(i, 3, 0.24, 0.5), x = hx(tt) - i * 4;
      const j = M.jumpArc(tt, { t0: J0, t1: J1, h: 34 + i * 4, hang: 0.4 });
      const air = j.phase === 'rise' || j.phase === 'apex' || j.phase === 'fall';
      h.set({ x: M.snap(x), y: 30 + M.snap(j.y) - (j.phase === 'crouch' ? 1 : j.phase === 'land' ? 1 : 0), anim: air ? 'jump' : tt > J1 + 0.5 ? 'idle' : 'run', frame: air ? M.jumpFrame(j.phase, { rise: 0, fall: 1 }) : tt > J1 + 0.5 ? null : M.runFrame(x, M.STRIDE.run, 6), t: tt, facing: 1 });
      cfx.emit(hx(J0) - i * 4, 30, J0 + M.stagger(i, 3, 0.24, 0.5), 'dust', { dir: -1 });
      cfx.emit(hx(J1) - i * 4, 30, J1 + M.stagger(i, 3, 0.24, 0.5), 'land');
      cfx.emit(hx(J1 + 0.1) - i * 4 + 8, 30, J1 + 0.1 + M.stagger(i, 3, 0.24, 0.5), 'skid', { dir: 1 });
    });
    void loop; void labels; cfx.end();
  } };
}
