// half1_v3 (art2d 'pl'): the Act II VOID as an empty EDITOR CANVAS with depth, drawn on the 640x360 grid.
// Story rule (Jade): the void holds nothing but the editor canvas itself, so this is only grids, ticks, coordinate
// glyphs, guides and a dithered tonal falloff. No scenery.
//
// It patches an EXISTING material in place (no new THREE objects, so the seeded RNG / the 3D half are untouched):
//   upgradeVoid(bg.material)                      BlueprintBG (core/fx.js): chorus, launch set
//   voidUpdate(bg.material, st.cam, st.dens)      every frame, after bg.cover(cam)
//   upgradeVoidWall(mat) / voidWallUpdate(...)    the turn's 3D void wall (act3/world/props.js makeVoidWall), 2D phase only:
//                                                 each tile fades back to the old look as it breaks loose (vS > 0)
//
// Every value is computed per OUTPUT BLOCK (the pixel post samples one point per block: block origin = the camera's
// snapped bottom-left, block size = 1 / (dens * zoom) world units), so a line is exactly one block wide at any zoom and
// never drops out while the camera zooms or pans (no shimmer).
//   layer 3 (parallax 0.25)  sparse registration crosses
//   layer 2 (parallax 0.5)   coarse dotted grid, 48 units
//   layer 1 (world-locked)   8-unit dots, 32-unit lines, 128-unit lines with crosses + tile coordinates ("x:y" in 16-unit
//                            tiles, 3x5 texel digits), two dashed guides
//   base                     three near-black tones, Bayer-dithered falloff from the centre of the view
import * as THREE from 'three';
import { ART2D_PL } from '../../core/art2d.js';

export const VOID_GLSL = /* glsl */`
  uniform vec2 uVCam, uVOrg; uniform float uVPx, uVOn, uVGrey;
  float vdH(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  float vdBayer(vec2 p){ ivec2 q = ivec2(mod(p, 4.0)); int i = q.x + q.y * 4;
    float m[16] = float[16](0.,8.,2.,10.,12.,4.,14.,6.,3.,11.,1.,9.,15.,7.,13.,5.); return (m[i] + 0.5) / 16.0; }
  // 1 when the block [a, a + px) holds a multiple of st
  float vdLine(float a, float px, float st){ return step(ceil(a / st - 1e-4) * st, a + px - 1e-3); }
  // nearest multiple of st at or below the block's far edge (the line this block may belong to)
  float vdAt(float a, float px, float st){ return floor((a + px - 1e-3) / st) * st; }
  int vdGlyph(int d){   // 3x5 bitmaps, row 0 = top = the high bits
    if (d == 0) return 31599; if (d == 1) return 11415; if (d == 2) return 29671; if (d == 3) return 29391; if (d == 4) return 23497;
    if (d == 5) return 31183; if (d == 6) return 31215; if (d == 7) return 29330; if (d == 8) return 31727; if (d == 9) return 31695;
    if (d == 10) return 448; if (d == 11) return 1040; return 0; }   // 10 = minus, 11 = colon
  float vdChar(int d, vec2 g){ if (g.x < 0.0 || g.x > 2.5 || g.y < 0.0 || g.y > 4.5) return 0.0; int bit = int(g.y) * 3 + (2 - int(g.x)); return float((vdGlyph(d) >> bit) & 1); }
  // a signed integer (|n| < 100) at texel g (origin bottom-left); returns ink, advances pen (texels)
  float vdNum(float n, vec2 g, inout float pen){ float ink = 0.0; float a = abs(n);
    if (n < 0.0) { ink += vdChar(10, g - vec2(pen, 0.0)); pen += 4.0; }
    if (a >= 10.0) { ink += vdChar(int(floor(a / 10.0)), g - vec2(pen, 0.0)); pen += 4.0; }
    ink += vdChar(int(mod(a, 10.0)), g - vec2(pen, 0.0)); pen += 4.0; return ink; }
  vec3 voidCanvas(vec2 w){
    float px = uVPx; vec2 q = floor((w - uVOrg) / px + 1e-3); vec2 a = uVOrg + q * px; vec2 wc = a + 0.5 * px;   // block index / origin / centre
    // ---- base: dithered falloff, locked to the view (static on screen)
    vec2 s = (wc - uVCam) / (vec2(160.0, 90.0) * 2.0 * px);
    float f = 1.0 - smoothstep(0.25, 1.25, length(s * vec2(1.0, 0.85)));
    float lv = uVGrey > 0.5 ? 0.0 : floor(f * 2.0 + vdBayer(q));   // (the turn's look quantises to its own palette: the lighter tones would land on its dark blue, so the wall keeps the flat base)
    vec3 c = lv < 0.5 ? vec3(0.020, 0.024, 0.051) : lv < 1.5 ? vec3(0.034, 0.041, 0.080) : vec3(0.050, 0.060, 0.112);
    // ---- layer 3: registration crosses, parallax 0.25
    { vec2 o = uVCam * 0.75; vec2 b = a - o; vec2 cc = wc - o; float st = 80.0;
      vec2 n = floor(cc / st + 0.5) * st; vec2 d = abs(cc - n);
      float on = (vdLine(b.x, px, st) * step(d.y, 2.5) + vdLine(b.y, px, st) * step(d.x, 2.5)) * step(0.5, vdH(n / st + 3.0));
      if (on > 0.5) c = vec3(0.075, 0.105, 0.205); }
    // ---- layer 2: coarse dotted grid, parallax 0.5
    { vec2 o = uVCam * 0.5; vec2 b = a - o; vec2 cc = wc - o; float st = 48.0;
      float on = vdLine(b.x, px, st) * step(mod(cc.y, 2.0), 1.0) + vdLine(b.y, px, st) * step(mod(cc.x, 2.0), 1.0);
      if (on > 0.5) c = vec3(0.062, 0.090, 0.180); }
    // ---- layer 1: the canvas grid the tiles sit on (world-locked)
    float m8 = vdLine(a.x, px, 8.0) * vdLine(a.y, px, 2.0) + vdLine(a.y, px, 8.0) * vdLine(a.x, px, 2.0);
    if (m8 > 0.5) c = vec3(0.075, 0.125, 0.270);
    float m32 = max(vdLine(a.x, px, 32.0), vdLine(a.y, px, 32.0));
    if (m32 > 0.5) c = vec3(0.085, 0.150, 0.315);
    float lx = vdLine(a.x, px, 128.0), ly = vdLine(a.y, px, 128.0);
    if (max(lx, ly) > 0.5) c = vec3(0.130, 0.235, 0.480);
    vec2 n1 = floor(wc / 128.0 + 0.5) * 128.0; vec2 d1 = abs(wc - n1);
    if (lx * step(d1.y, 4.0) + ly * step(d1.x, 4.0) > 0.5) c = vec3(0.260, 0.450, 0.850);   // crosses on the 128 intersections
    // guides (dashed): one vertical, one horizontal, repeating far apart
    { float gx = vdLine(a.x - 88.0, px, 768.0) * step(mod(wc.y, 6.0), 4.0), gy = vdLine(a.y - 148.0, px, 512.0) * step(mod(wc.x, 6.0), 4.0);
      if (gx + gy > 0.5) c = vec3(0.120, 0.270, 0.460); }
    // tile coordinates beside every other 128 intersection (only at zoom >= 1: the 0.5-unit texels need >= 1 block each)
    if (px < 0.51) { vec2 cell = floor(wc / 128.0); vec2 org = cell * 128.0 + vec2(2.5, 2.5);
      if (mod(cell.x + cell.y * 3.0, 2.0) < 0.5) { vec2 g = floor((wc - org) * 2.0); float pen = 0.0;
        float ink = vdNum(cell.x * 8.0, g, pen); ink += vdChar(11, g - vec2(pen, 0.0)); pen += 4.0; ink += vdNum(cell.y * 8.0, g, pen);
        if (ink > 0.5) c = vec3(0.130, 0.235, 0.480); } }
    vec3 lin = mix(pow((c + 0.055) / 1.055, vec3(2.4)), c / 12.92, vec3(lessThanEqual(c, vec3(0.04045))));
    // the turn's 3D pipeline has no 2D colour-script grade: carry luminance on the void's own hue so both sides of the 77.757 seam read the same grey
    if (uVGrey > 0.5) lin = vec3(0.001518, 0.001821, 0.00403) * (dot(lin, vec3(0.2126, 0.7152, 0.0722)) / 0.001916);
    return lin;   // constants above are sRGB; the material encodes linear -> sRGB
  }`;

const U = () => ({ uVCam: { value: new THREE.Vector2() }, uVOrg: { value: new THREE.Vector2() }, uVPx: { value: 0.5 }, uVOn: { value: 1 }, uVGrey: { value: 0 } });

/** BlueprintBG (core/fx.js GRID_FS) -> the editor canvas. In place; a no-op without the flag. */
export function upgradeVoid(mat) {
  if (!ART2D_PL || mat.userData.voidHi) return mat;
  mat.userData.voidHi = true; Object.assign(mat.uniforms, U());
  mat.fragmentShader = mat.fragmentShader
    .replace('float h21(vec2 p)', VOID_GLSL + '\n  float h21(vec2 p)')
    .replace('vec2 p = floor(vW); vec3 c = uBg;', 'vec2 p = floor(vW); vec3 c = uBg; if (uVOn > 0.5) { c = voidCanvas(vW); } else {')
    .replace('if (uGlitch > 0.0', '} if (uGlitch > 0.0');
  if (!mat.fragmentShader.includes('voidCanvas(vW)')) console.warn('[void_bg] BlueprintBG shader changed: upgrade not applied');
  mat.needsUpdate = true; return mat;
}
/** per frame, after bg.cover(cam). cam = Stage2D PixelCamera */
export function voidUpdate(mat, cam, dens = 2) {
  if (!mat.userData.voidHi) return;
  const u = mat.uniforms, l = cam.left, b = cam.bottom;
  u.uVOrg.value.set(l, b); u.uVCam.value.set(l + cam.vw / 2, b + cam.vh / 2); u.uVPx.value = 1 / (dens * cam.zoom);
}

/** the turn's void wall (world coords = stage - (200, 60)). In place; a no-op without the flag. */
export function upgradeVoidWall(mat) {
  if (!ART2D_PL || mat.userData.voidHi) return mat;
  mat.userData.voidHi = true; Object.assign(mat.uniforms, U()); mat.uniforms.uVGrey.value = 1;
  mat.fragmentShader = mat.fragmentShader
    .replace('float line(float x', VOID_GLSL + '\n  float line(float x')
    .replace('gl_FragColor = vec4(c, 1.0);', 'if (uVOn > 0.5 && vS < 0.25) { vec3 nv = voidCanvas(vG + vec2(200.0, 60.0)); c = vS <= 0.0 ? nv : mix(nv, c, vS / 0.25); }\n    gl_FragColor = vec4(c, 1.0);');
  if (!mat.fragmentShader.includes('voidCanvas(vG')) console.warn('[void_bg] void wall shader changed: upgrade not applied');
  mat.needsUpdate = true; return mat;
}
/** 2D phase: left / bottom = the ortho camera's snapped bottom-left in TURN world units, zoom = the cut's zoom */
export function voidWallUpdate(mat, left, bottom, zoom, dens = 2) {
  if (!mat.userData.voidHi) return;
  const u = mat.uniforms, px = 1 / (dens * zoom);
  u.uVOrg.value.set(left + 200, bottom + 60); u.uVCam.value.set(left + 200 + 160 / zoom, bottom + 60 + 90 / zoom); u.uVPx.value = px;
}
