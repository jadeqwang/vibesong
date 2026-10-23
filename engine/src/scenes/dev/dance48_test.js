// (v48_walk, DANCE_V48) Dev demo of core/motion/dance48.js at real song time (the cart ride window 161.73-168.08, where Charlie and
// Ricky both play): Jade dances the ready-made routine (groove / twostep phrases, K-pop points on accents, a spin into the finish)
// between the two guitarists, who strum on the 8ths. Render: --show dev --from 161.5 --to 168.2 --audio.
import * as THREE from 'three';
import * as T from '../../show/timing.js';
import { Actor } from '../../core/sprites.js';
import { poseDance, routine } from '../../core/motion/dance48.js';

const figOf = (g) => { for (const o of g.children[0]?.children || []) if (o.visible && o.userData.F) return o.userData.F; return null; };
const snapB = (x) => T.beat(Math.round(T.beatAt(x)));
const ACC = [snapB(163.4), snapB(164.2), snapB(166.0), snapB(166.4)];
const SPEC = routine(161.73, 168.08, { accents: ACC, finishAt: snapB(167.45) });

export async function setup(ctx) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#2a2236');
  scene.add(new THREE.HemisphereLight(0xffe8d0, 0x302040, 0.9));
  const key = new THREE.DirectionalLight(0xffe2c0, 2.0); key.position.set(160, 220, 120); scene.add(key);
  const rim = new THREE.DirectionalLight(0x8fb0ff, 1.1); rim.position.set(-120, 120, -160); scene.add(rim);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(150, 64), new THREE.MeshStandardMaterial({ color: '#d9c6a3', roughness: 0.8 })); floor.rotation.x = -Math.PI / 2; scene.add(floor);
  const H = { jade: new Actor(ctx.lib, 'jade', { name: 'jade' }).voxel({}), charlie: new Actor(ctx.lib, 'charlie', { name: 'charlie' }).voxel({}), ricky: new Actor(ctx.lib, 'ricky', { name: 'ricky' }).voxel({}) };
  for (const g of Object.values(H)) scene.add(g);
  const cam = new THREE.PerspectiveCamera(30, ctx.width / ctx.height, 1, 4000);
  console.log(`[engine] [dance48] routine: ${SPEC.map((s) => s.move + '@' + (s.at ?? s.t0).toFixed(2)).join(' ')}`);
  return {
    stage: { kind: '3d', fx: { flash: 0, fade: 0 } },
    update(t) {
      const b = T.beatAt(t), e8 = Math.floor(b * 2);
      // guitarists: strum on the 8ths, facing a little in toward Jade; Jade between them facing the camera (+z = camera side)
      const place = (g, x, z, rotY) => { g.position.set(x, 0, z); g.rotation.y = rotY; };
      H.charlie.set({ anim: 'chord', frame: e8 % 2, pencil: false, hat: true, facing: 1 }); place(H.charlie, -46, -10, -Math.PI / 2 + 0.5);
      H.ricky.set({ anim: 'chord', frame: (e8 + 1) % 2, pencil: false, facing: 1 }); place(H.ricky, 46, -10, -Math.PI / 2 - 0.5);
      H.jade.set({ anim: 'sing', frame: 0, pencil: true, facing: 1 }); place(H.jade, 0, 10, -Math.PI / 2);
      poseDance(figOf(H.jade), t, SPEC);
      for (const g of Object.values(H)) g.updateMatrixWorld(true);
      // camera: a slow push-in from a low front 3/4, the trio in frame
      const u = (t - 161.5) / 6.7; const az = (-16 + 22 * u) * Math.PI / 180, dist = 205 - 45 * u;
      cam.position.set(Math.sin(az) * dist, 40 - 6 * u, Math.cos(az) * dist); cam.lookAt(0, 36, 0);
    },
    render(t, target) { ctx.renderer.setRenderTarget(target); ctx.renderer.render(scene, cam); },
  };
}
