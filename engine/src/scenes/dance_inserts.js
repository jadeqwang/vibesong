// DANCE INSERTS (v4.8, unit v48_dance; Jade 10-22 on the 3D dance demo: "the spin part at the end was good, the earlier moves are a
// little generic / uninspired. would probably look better in the anime art style and base it on how kpop and other popular music
// videos do real dance moves"). Full-body paper-style band shots (Seedance 2.5, tools/cutscenes/pb_specs48_dance.py) cut in OVER the scene
// beneath, like the paper cards (show/main.js `paper` block; the scene underneath keeps running and takes the frame back on t1).
//   dance.s1  1:32.566 -> 1:34.233  "hey hey hey" (drop 1): replaces the end of the beam shot + the red-carpet run, ends on the verse-2 cut
//   dance.s2  3:01.913 -> 3:03.300  drop-2 whistle answer: after 0.78 s of the graphite terrace view, ends on the FUNCTIONS slab cut + strum
// Each clip is slot-exact: media/cutscenes/dance_<slot>/dance_<slot>_<take>.mp4, 24 fps, its frame 0 = the entry's t0 (the take's window and
// beat shift are baked in when the slot is cut; checkpoint engine/checkpoints/v48_dance.md). No subtitles: the heys are an ad-lib.
import * as THREE from 'three';
import { VideoClip } from '../core/video.js';

const CUT = '/media/cutscenes/';
const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }';
const FS = 'uniform sampler2D map; varying vec2 vUv; void main(){ gl_FragColor = vec4(texture2D(map, vUv).rgb, 1.0); }';

export async function setup(ctx) {
  const { width: W, height: H } = ctx; const { t0, take } = ctx.entry; const slot = ctx.entry.id.split('.')[1];
  const src = CUT + `dance_${slot}/dance_${slot}_${take}.mp4`;
  let clip = null;
  try { clip = await VideoClip.load(src); clip.texture.colorSpace = THREE.NoColorSpace; } catch (e) { console.warn('[dance] clip missing:', src, e.message); }
  let map = clip ? clip.texture : null;
  if (!map) { map = new THREE.DataTexture(new Uint8Array([247, 241, 228, 255]), 1, 1); map.needsUpdate = true; }   // never throw (cream card)
  const scene = new THREE.Scene(); const cam = new THREE.OrthographicCamera(0, W, H, 0, -10, 10);
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(W, H).translate(W / 2, H / 2, 0),
    new THREE.ShaderMaterial({ uniforms: { map: { value: map } }, vertexShader: VS, fragmentShader: FS, depthTest: false }));
  scene.add(quad); scene.userData.csSkip = true;   // approved full-colour paper: no grade
  console.log(`[dance] ${ctx.entry.id} ${clip ? src : 'MISSING ' + src}`);
  return {
    stage: { kind: '3d', fx: { flash: 0, fade: 0, flashColor: '#ffffff', fadeColor: '#000000' } },
    update(t) { if (clip) quad.material.uniforms.map.value = clip.textureAt(t - t0); },
    render(t, target) { const r = ctx.renderer; r.setRenderTarget(target); r.setClearColor(0x000000, 1); r.clear(); r.render(scene, cam); },
  };
}
