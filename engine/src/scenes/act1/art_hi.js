// ACT I art at double pixel density (`--art2d pl`, docs/half1_v3_brief.md unit act1). Everything here is flag-only: the loaders return
// null without the flag, and every THREE object is created under quietRandom() (core/art2d.js: the 3D half must stay bit-identical).
//   loadHi(names)            images from assets/sprites/pixellab/act1_hi/ (built by tools/sprites/act1_hi/*.py from PixelLab art)
//   PaperHiBG                cream paper on the 640x360 grid: fine tooth, fibres, a soft dithered rubbed-out edge (PaperBG's uniforms)
//   ParallaxLayer            a tileable strip drawn at 0.5 units per texel, scrolling at a fraction of the camera, rubbed out by the Eraser
//                            with the SAME ragged, dithered edge as the paper (no hard vertical step)
import * as THREE from 'three';
import { ART2D_PL, quietRandom } from '../../core/art2d.js';
import { loadImage, imageTex } from '../../core/gfx.js';
import { PAL } from '../../core/palette.js';

const BASE = '/sprites/pixellab/act1_hi/';
/** { name: HTMLImageElement } for the names that load; null without the flag. Missing files are skipped (the scene keeps its old art). */
export async function loadHi(names) {
  if (!ART2D_PL) return null;
  const out = {};
  await Promise.all(names.map(async (n) => { try { out[n] = await loadImage(`${BASE}${n}.png`); } catch (e) { console.warn(`[act1_hi] ${n}.png not loaded`); } }));
  return out;
}
export async function loadHiJson(name) { if (!ART2D_PL) return null; try { const r = await fetch(`${BASE}${name}`); return r.ok ? await r.json() : null; } catch (e) { return null; } }
/** image -> canvas (for atlases / pixel surgery) */
export function toCanvas(img, x = 0, y = 0, w = img.width, h = img.height) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const g = cv.getContext('2d', { willReadFrequently: true }); g.imageSmoothingEnabled = false; g.drawImage(img, x, y, w, h, 0, 0, w, h); return cv;
}
export const hiTex = (img) => quietRandom(() => imageTex(img));

// ------------------------------------------------------------------ shared GLSL: the rubbed-out edge, in TEXELS (2 per world unit)
const COMMON = /* glsl */`
  float h21(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
  float bayer4(vec2 p){ ivec2 q = ivec2(mod(p, 4.0)); int i = q.x + q.y*4;
    float m[16] = float[16](0.,8.,2.,10.,12.,4.,14.,6.,3.,11.,1.,9.,15.,7.,13.,5.); return (m[i] + 0.5) / 16.0; }
  // signed distance (texels) from the ragged rubbing edge: < 0 = rubbed out. Same low-frequency wobble as PaperBG (+- 5 units) plus a fine tooth.
  float rubD(vec2 q, float blankX){ return q.x - (blankX * 2.0 + (vn(vec2(q.y * 0.125, 3.0)) - 0.5) * 20.0 + (vn(vec2(q.y * 0.55, 9.0)) - 0.5) * 5.0); }
`;
const VS = 'varying vec2 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xy; gl_Position = projectionMatrix * viewMatrix * w; }';
const col = (h) => ({ value: new THREE.Color(h) });
const PLANE = () => new THREE.PlaneGeometry(1, 1).translate(0.5, 0.5, 0);

const PAPER_FS = /* glsl */`
  uniform vec3 uPaper, uHi, uLo, uSpeck, uBlank, uMissA, uMissB; uniform float uBlankX, uMissing, uMissCell, uSoft;
  varying vec2 vW;
  ${COMMON}
  void main(){
    vec2 q = floor(vW * 2.0);
    float b = bayer4(q);
    // tooth: the old grain at twice the resolution + a slow cloudy wash + short horizontal fibres
    float n = vn(q * 0.055) * 0.5 + vn(q * 0.19) * 0.3 + h21(q) * 0.2;
    vec3 c = uPaper;
    if (n > 0.64 && b > 0.70) c = uLo; else if (n < 0.31 && b > 0.62) c = uHi;
    float wash = vn(q * 0.009 + 7.0) * 0.65 + vn(q * 0.031 + 2.0) * 0.35;
    if (wash > 0.60 && b < (wash - 0.60) * 1.6) c = uLo;
    if (wash < 0.36 && b < (0.36 - wash) * 1.8) c = uHi;
    vec2 fb = vec2(floor((q.x + floor(q.y * 0.5) * 7.0) / 7.0), q.y);
    if (h21(fb) > 0.986) c = h21(fb + 3.1) > 0.5 ? uLo : uHi;
    if (h21(q + 0.37) > 0.9985) c = uSpeck;
    // rubbed out: blank paper left of the edge, with the ghost of the rubbing (long faint strokes) and a dithered, smudged border
    float d = rubD(q, uBlankX);
    if (d < 0.0) {
      c = uBlank;
      vec2 st = vec2(floor((q.x + h21(vec2(floor(q.y / 3.0), 1.0)) * 90.0) / 46.0), floor(q.y / 3.0));
      float fall = clamp(1.0 + d / 520.0, 0.0, 1.0);
      if (h21(st) > 0.62 && mod(q.y, 3.0) < 1.0 + step(0.9, h21(st + 5.0)) && b < 0.55 * fall) c = uHi;
      if (h21(st + 11.0) > 0.93 && b < 0.3 * fall) c = uPaper;
      if (d > -7.0 && b > -d / 7.0) c = uHi;
    } else if (uSoft > 0.5) {
      if (d < 9.0 && b > d / 9.0) c = uBlank;
      else if (d < 20.0 && b > 0.35 + (d - 9.0) / 17.0) c = uLo;        // graphite pushed up against the edge
    }
    if (uMissing > 0.0) {
      vec2 p = floor(vW); vec2 cell = floor(p / 16.0);
      float m = vn(cell * 0.45 + 2.0) * 0.7 + h21(cell) * 0.3;
      if (m < uMissing) { vec2 k = floor(p / uMissCell); c = mod(k.x + k.y, 2.0) < 1.0 ? uMissA : uMissB; }
    }
    gl_FragColor = vec4(c, 1.0);
    #include <colorspace_fragment>
  }`;
export class PaperHiBG extends THREE.Mesh {
  constructor() {
    const u = { uPaper: col(PAL.paper), uHi: col(PAL.paperHi), uLo: col(PAL.paperLo), uSpeck: col(PAL.paperSpeck), uBlank: col(PAL.blank),
      uMissA: col(PAL.missingA), uMissB: col(PAL.missingB), uBlankX: { value: -1e9 }, uMissing: { value: 0 }, uMissCell: { value: 4 }, uSoft: { value: 1 } };
    super(PLANE(), new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: PAPER_FS, depthTest: false, depthWrite: false }));
    this.u = u; this.frustumCulled = false;
  }
  cover(cam, m = 16) { this.position.set(cam.left - m, cam.bottom - m, 0); this.scale.set(cam.vw + 2 * m, cam.vh + 2 * m, 1); return this; }
}
export const makePaperHi = () => quietRandom(() => new PaperHiBG());

const LAYER_FS = /* glsl */`
  uniform sampler2D map; uniform vec2 uTex; uniform float uOrigin, uBaseY, uClipX, uClipR, uRepeat;
  varying vec2 vW;
  ${COMMON}
  void main(){
    vec2 q = floor(vW * 2.0);
    if (vW.x > uClipR) discard;
    float lx = q.x - uOrigin * 2.0, ly = q.y - uBaseY * 2.0;
    if (ly < 0.0 || ly >= uTex.y) discard;
    if (uRepeat > 0.5) lx = mod(lx, uTex.x); else if (lx < 0.0 || lx >= uTex.x) discard;
    vec4 c = texture2D(map, (vec2(lx, ly) + 0.5) / uTex);
    if (c.a < 0.5) discard;
    float d = rubD(q, uClipX);
    if (d < 0.0) discard;
    if (d < 12.0 && bayer4(q) > d / 12.0) discard;       // half-rubbed at the edge
    gl_FragColor = vec4(c.rgb, 1.0);
    #include <colorspace_fragment>
  }`;
/** A strip (image) drawn at 0.5 units / texel with its bottom row at world y = baseY. k = parallax factor (1 = world-locked).
 *  repeat: tile horizontally. update(cam, clipX, clipR, drift) every frame. */
export class ParallaxLayer extends THREE.Mesh {
  constructor(img, { k = 0.5, baseY = 0, repeat = true, x0 = 0 } = {}) {
    const tex = imageTex(img);
    const u = { map: { value: tex }, uTex: { value: new THREE.Vector2(img.width, img.height) }, uOrigin: { value: 0 }, uBaseY: { value: baseY }, uClipX: { value: -1e9 }, uClipR: { value: 1e9 }, uRepeat: { value: repeat ? 1 : 0 } };
    super(PLANE(), new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: LAYER_FS, transparent: true, depthTest: false, depthWrite: false }));
    this.u = u; this.k = k; this.baseY = baseY; this.x0 = x0; this.wU = img.width / 2; this.hU = img.height / 2; this.frustumCulled = false;
  }
  update(cam, clipX = -1e9, clipR = 1e9, drift = 0) {
    const L = cam.left, snap = (v) => Math.round(v * 2) / 2;
    this.u.uOrigin.value = snap(this.x0 + L * (1 - this.k) + drift);
    this.u.uClipX.value = clipX; this.u.uClipR.value = clipR;
    this.position.set(L - 2, this.baseY, 0); this.scale.set(cam.vw + 4, this.hU, 1);
    this.visible = this.baseY < cam.bottom + cam.vh + 2 && this.baseY + this.hU > cam.bottom - 2 && L < clipR;
    return this;
  }
}
export const makeLayer = (img, o) => quietRandom(() => new ParallaxLayer(img, o));

// ------------------------------------------------------------------ 2x canvases painted in code (same footprints as the 1x originals)
import { pixelCanvas } from '../../core/gfx.js';
import { raster } from '../../core/text.js';
import { mulberry32 } from '../../util.js';
import { BRIDGE_GLYPHS } from './level.js';

/** EPX / Scale2x: doubles a pixel-art canvas, rounding the stair-steps (same shapes, finer edge) */
export function scale2x(src) {
  const W = src.width, H = src.height, sd = new Uint32Array(src.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, W, H).data.buffer);
  const at = (x, y) => sd[Math.max(0, Math.min(H - 1, y)) * W + Math.max(0, Math.min(W - 1, x))];
  return pixelCanvas(W * 2, H * 2, (g) => {
    const im = g.createImageData(W * 2, H * 2), o = new Uint32Array(im.data.buffer);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const P = at(x, y), A = at(x, y - 1), B = at(x + 1, y), C = at(x - 1, y), D = at(x, y + 1), i = (y * 2) * W * 2 + x * 2;
      o[i] = C === A && C !== D && A !== B ? A : P; o[i + 1] = A === B && A !== C && B !== D ? B : P;
      o[i + W * 2] = D === C && D !== B && C !== A ? C : P; o[i + W * 2 + 1] = B === D && B !== A && D !== C ? D : P;
    }
    g.putImageData(im, 0, 0);
  });
}
const maskOf = (cv) => { const d = cv.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, cv.width, cv.height).data, W = cv.width, H = cv.height; return (x, y) => x >= 0 && y >= 0 && x < W && y < H && d[(y * W + x) * 4 + 3] > 127; };
const h2 = (a, b) => { const x = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return x - Math.floor(x); };

/** lyric floor tile (9 x 10 units -> 18 x 20 texels): a pencil-ruled paper tile, the letter EPX-doubled from the same pixel font */
export function letterTileHi(ch) {
  // the letter: the hi-density pixel font (core/text.js, baked 2x atlas) when it is there, else the 1x glyph EPX-doubled
  let L = null, lw = 0, lh = 0;
  if (ch !== ' ') { const r2 = raster({ text: ch, font: 'fp12', color: PAL.ink, dens: 2 });
    if (r2 && r2.dens === 2) { L = r2.canvas; } else { const r = raster({ text: ch, font: 'px', color: PAL.ink }); L = scale2x(r.canvas); }
    lw = L.width; lh = L.height; }
  return pixelCanvas(18, 20, (g, px) => {
    px(0, 0, PAL.g0, 18, 1); px(0, 1, PAL.g2, 18, 1); px(0, 2, PAL.paperHi, 18, 18);
    for (let x = 0; x < 18; x++) if (h2(x, ch.charCodeAt(0)) > 0.55) px(x, 1, PAL.g1);                    // the ruled line breathes (pencil pressure)
    px(0, 2, PAL.g5, 1, 18); for (let y = 4; y < 20; y += 3) px(0, y, PAL.g4);                            // faint cell divider
    px(1, 19, PAL.paperLo, 17, 1); for (let x = 2; x < 18; x += 2) px(x, 18, PAL.paperLo);                // shaded foot
    if (L) { const lx = Math.round((18 - lw - 1) / 2), ly = 2 + Math.round((18 - lh) / 2); g.drawImage(L, lx, ly); g.drawImage(L, lx + 1, ly); }   // half1_v4: faux-bold (1-texel double strike): the 2x letters read thin next to the heroes
  });
}
/** small particle set at 2x for the Act I atlas (same names as core addParticleSprites; registered FIRST with k = 0.5) */
export function addParticlesHi(atlas) {
  const tone = (w, h, m, c = { hi: '#ffffff', base: '#e9e4d8', sh: '#b4afa4', line: PAL.g1 }) => pixelCanvas(w, h, (g, px) => {
    const M = (x, y) => x >= 0 && y >= 0 && x < w && y < h && m(x + 0.5, y + 0.5);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { if (M(x, y)) px(x, y, !M(x - 1, y - 1) ? c.hi : !M(x + 1, y + 1) ? c.sh : c.base); else if (M(x - 1, y) || M(x + 1, y) || M(x, y - 1) || M(x, y + 1)) px(x, y, c.line); }
  });
  for (let r = 1; r <= 5; r++) { const R = 2 * r; atlas.add('puff' + r, tone(2 * R + 3, 2 * R + 3, (x, y) => Math.hypot(x - R - 1.5, y - R - 1.5) <= R && !(r > 2 && h2(Math.floor(x / 2) + r * 9, Math.floor(y / 2)) < 0.12), { hi: '#ffffff', base: '#f1ece0', sh: PAL.g5, line: PAL.g3 }), [R + 1.5, R + 1.5], 0.5); }
  atlas.add('px1', pixelCanvas(2, 2, (g, px) => { px(0, 0, PAL.white, 2, 2); }), [0, 0], 0.5);
  atlas.add('px2', pixelCanvas(4, 4, (g, px) => { px(1, 0, PAL.white, 2, 4); px(0, 1, PAL.white, 4, 2); }), [2, 2], 0.5);
  atlas.add('spark', pixelCanvas(11, 11, (g, px) => { px(5, 0, PAL.white, 1, 11); px(0, 5, PAL.white, 11, 1); px(4, 3, PAL.white, 3, 5); px(3, 4, PAL.white, 5, 3); }), [5, 5], 0.5);
  const cr = (w, h, seed) => tone(w, h, (x, y) => { const dx = (x - w / 2) / (w / 2), dy = (y - h / 2) / (h / 2); return dx * dx + dy * dy < 0.85 + 0.3 * h2(Math.floor(Math.atan2(dy, dx) * 2), seed); }, { hi: PAL.g4, base: PAL.g2, sh: PAL.g1, line: PAL.g0 });
  atlas.add('crumb0', cr(8, 8, 1), [4, 4], 0.5); atlas.add('crumb1', cr(6, 6, 2), [3, 3], 0.5); atlas.add('crumb2', cr(10, 8, 3), [5, 4], 0.5);
  return atlas;
}
/** speed line at 2x: L units long, tapered, one texel thin at the tail (anchor = the head, right end) */
export const speedLineHi = (L) => pixelCanvas(L * 2, 2, (g, px) => { px(0, 1, PAL.g3, L * 2, 1); px(Math.round(L * 0.9), 0, PAL.g2, L * 2 - Math.round(L * 0.9), 1); px(0, 1, PAL.g4, Math.round(L * 0.5), 1); });

// ---- the "blossoms" bridge at 2x: the same branch geometry as kaizo.js blossomLetter (EPX-rounded), bark shading, layered 5-petal blossoms
const BLC = { pl: '#fde8ee', pm: '#f6bccd', po: '#d9879f', pc: '#a3456a', white: '#ffffff', bud: '#e9a3b8', st: '#ffe9a8' };
export function blossomLetterHi(ch, idx, open, M) {
  const gl = BRIDGE_GLYPHS[ch], c = 4, wc = gl[0].length, W = wc * c + 2 * M, H = 7 * c + 2 * M;
  const r = mulberry32(977 + idx * 53);
  const on = (x, y) => y >= 0 && y < 7 && x >= 0 && x < wc && gl[y][x] === '#';
  const nodes = []; for (let y = 0; y < 7; y++) for (let x = 0; x < wc; x++) if (on(x, y)) nodes.push([x, y]);
  const deg = (x, y) => { let n = 0; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) if ((a || b) && on(x + a, y + b)) n++; return n; };
  const br1 = pixelCanvas(W, H, (g, px) => {
    const seg = (x0, y0, x1, y1) => { for (let i = 0; i <= 8; i++) { const X = Math.round(M + (x0 + (x1 - x0) * i / 8) * c), Y = Math.round(M + (y0 + (y1 - y0) * i / 8) * c) - 1; px(X, Y, '#000', 3, 3); } };
    for (const [x, y] of nodes) { seg(x, y, x, y); for (const [dx, dy] of [[1, 0], [0, 1]]) if (on(x + dx, y + dy)) seg(x, y, x + dx, y + dy);
      for (const [dx, dy] of [[1, 1], [1, -1]]) if (on(x + dx, y + dy) && !on(x + dx, y) && !on(x, y + dy)) seg(x, y, x + dx, y + dy); }
  });
  const m = maskOf(scale2x(br1));
  return pixelCanvas(W * 2, H * 2, (g, px) => {
    for (let y = 0; y < H * 2; y++) for (let x = 0; x < W * 2; x++) if (m(x, y)) {
      const top = !m(x, y - 1), top2 = !m(x, y - 2), bot = !m(x, y + 1), side = !m(x - 1, y) || !m(x + 1, y);
      px(x, y, top ? PAL.g2 : top2 ? PAL.g1 : bot || side ? PAL.ink : h2(Math.floor(x / 3) + idx, y) < 0.16 ? PAL.g1 : PAL.g0);
    }
    for (let y = 0; y < H * 2; y++) for (let x = 0; x < W * 2; x++) if (m(x, y) && !m(x, y + 1) && r() < 0.06) { px(x, y + 1, PAL.g0); if (r() < 0.5) px(x + 1, y + 1, PAL.g0); }   // knots under the branch
    for (const [x, y] of nodes) if (deg(x, y) === 1 && r() < 0.6) {    // twigs off the free ends, each with a bud
      const sx = (M + x * c + 1) * 2, sy = (M + y * c) * 2, dx = r() < 0.5 ? -1 : 1, dy = y >= 4 ? 1 : -1, n = 5 + Math.floor(r() * 4);
      for (let k = 1; k <= n; k++) px(sx + dx * (k + 2), sy + dy * Math.round(k * 0.8), k < 3 ? PAL.g0 : PAL.g1);
      const bx = sx + dx * (n + 3), by = sy + dy * Math.round(n * 0.8) + dy; px(bx, by, BLC.po, 2, 3); px(bx, by, BLC.bud, 2, 2); px(bx, by, BLC.pl);
    }
    if (!open) {
      for (const [x, y] of nodes) if (r() < 0.6) { const bx = (M + x * c + 1) * 2 + Math.floor(r() * 5) - 2, by = (M + y * c) * 2 + Math.floor(r() * 5) - 2; px(bx, by, BLC.po, 3, 4); px(bx, by, BLC.bud, 2, 3); px(bx, by, BLC.pl, 1, 1); px(bx + 1, by + 4, PAL.g1); }
      return;
    }
    const topOf = (x) => { for (let y = 0; y < 7; y++) if (on(x, y)) return y; return 9; };
    const blossom = (fx, fy, size, rot, white) => {
      if (size === 3) { for (const [a, b] of [[0, -2], [-2, 0], [2, 0], [0, 2]]) { px(fx + a - 1, fy + b - 1, BLC.po, 3, 3); } for (const [a, b] of [[0, -2], [-2, 0], [2, 0], [0, 2]]) px(fx + a, fy + b, white ? BLC.pl : BLC.pm, 1, 1); px(fx - 1, fy - 1, BLC.pm, 3, 3); px(fx, fy, BLC.pc); return; }
      const d = size === 5 ? 2.7 : 3.9, pr = size === 5 ? 2.5 : 3.3, R = Math.ceil(d + pr) + 1, cells = new Map();
      for (let y = -R; y <= R; y++) for (let x = -R; x <= R; x++) { let best = null;
        for (let k = 0; k < 5; k++) { const a = rot + k * 2 * Math.PI / 5, px0 = d * Math.cos(a), py0 = d * Math.sin(a), dd = Math.hypot(x - px0, y - py0); if (dd < pr && (!best || dd < best.dd)) best = { dd, k, edge: pr - dd }; }
        if (best) { const rc = Math.hypot(x, y); cells.set(x + ',' + y, rc < d * 0.55 ? 'in' : best.edge < 1.0 ? 'rim' : best.k % 2 ? 'a' : 'b'); } }
      for (const k of cells.keys()) { const [a, b] = k.split(',').map(Number); for (const [u, v] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (!cells.has((a + u) + ',' + (b + v))) px(fx + a + u, fy + b + v, BLC.po); }
      for (const [k, t] of cells) { const [a, b] = k.split(',').map(Number); px(fx + a, fy + b, t === 'in' ? BLC.pm : t === 'rim' ? (white ? BLC.pl : BLC.pm) : white ? BLC.white : t === 'a' ? BLC.pl : BLC.white); }
      px(fx - 1, fy - 1, BLC.pc, 2, 2); px(fx, fy - 1, BLC.st); if (size === 7) { px(fx + 1, fy, BLC.pc); px(fx - 2, fy, BLC.st); px(fx, fy + 1, BLC.st); }
    };
    for (const [x, y] of nodes) {
      const dg = deg(x, y), p = dg === 1 ? 0.9 : dg >= 3 ? 0.7 : 0.45; if (r() >= p) continue;
      const size = dg === 1 && r() < 0.6 ? 7 : dg !== 2 || r() < 0.3 ? 5 : 3;
      blossom((M + x * c + 1) * 2 + Math.floor(r() * 5) - 2, (M + y * c) * 2 + Math.floor(r() * 5) + (y === topOf(x) ? 3 : 0), size, r() * 6.283, r() < 0.3);
    }
    for (const [x, y] of nodes) if (y === 6 && r() < 0.35) { const X = (M + x * c) * 2 + Math.floor(r() * 8), Y = (M + 7 * c) * 2 + 4 + Math.floor(r() * 6); px(X, Y, BLC.pm, 2, 1); px(X + 1, Y + 1, BLC.po); }
  });
}
/** pixel petals at 2x (atlas pt0..pt3: face-on / edge-on, white / pink) */
export const petalCanvasesHi = () => [
  pixelCanvas(6, 4, (g, px) => { px(1, 2, BLC.pl, 4, 2); px(2, 0, BLC.white, 3, 2); px(1, 1, BLC.white, 4, 1); px(5, 2, BLC.po, 1, 1); px(4, 3, BLC.po, 2, 1); }),
  pixelCanvas(6, 2, (g, px) => { px(0, 0, BLC.pl, 5, 1); px(1, 1, BLC.pm, 4, 1); px(5, 0, BLC.po, 1, 2); }),
  pixelCanvas(6, 4, (g, px) => { px(1, 2, BLC.pm, 4, 2); px(2, 0, BLC.pl, 3, 2); px(1, 1, BLC.pm, 4, 1); px(5, 2, BLC.po, 1, 1); px(4, 3, BLC.po, 2, 1); }),
  pixelCanvas(6, 2, (g, px) => { px(0, 0, BLC.pm, 5, 1); px(1, 1, BLC.po, 4, 1); px(5, 0, BLC.po, 1, 2); }),
];

/** VOID word block at 2x: the fp12 glyph EPX-doubled, then 3 texels per half-pixel (6 texels per font pixel = the old x3 quad), with a
 *  banded extrusion, a thin dark outline and a bevelled white face. Canvas = 6x the 1x extrudedChar canvas: setMap() on the same quad. */
export function extrudedCharHi(ch, { face = '#ffffff', shade = '#d5def7', ex = ['#7aa2ff', '#4f78e8', '#2f4fb8'], outline = '#0a1030' } = {}) {
  const r = raster({ text: ch, font: 'fp12', color: '#ffffff' }); const m2 = maskOf(scale2x(r.canvas));
  const D = 2, K = 6, W = (r.w + D + 2) * K, H = (r.h + D + 2) * K;
  const on = (x, y) => m2(Math.floor((x - K) / 3), Math.floor((y - K) / 3)) && x >= K && y >= K;
  return pixelCanvas(W, H, (g, px) => {
    const near = (x, y, R) => { for (let b = -R; b <= R; b++) for (let a = -R; a <= R; a++) if (on(x + a, y + b)) return true; return false; };
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      if (on(x, y)) { px(x, y, !on(x + 2, y + 2) || !on(x + 1, y + 1) ? shade : face); continue; }
      let k = 0; for (let j = 1; j <= D * K; j++) if (on(x - j, y - j)) { k = j; break; }
      if (k) { px(x, y, k <= 1 ? outline : ex[Math.min(2, Math.floor((k - 1) / 4))]); continue; }
      if (near(x, y, 1)) px(x, y, outline);
      else { for (let j = 1; j <= D * K + 1; j++) if (near(x - j, y - j, 1) && j <= D * K) { px(x, y, outline); break; } }
    }
  });
}
/** wireframe cube gizmo at 2x: one-texel lines (kaizo_art.cubeCanvas geometry, doubled) */
export function cubeCanvasHi(s = 18, c = PAL.gizmoBlue, dashed = false) {
  const o = Math.round(s * 0.45), S = 2;
  return pixelCanvas((s + o + 1) * S, (s + o + 1) * S, (g, px) => {
    const line = (x0, y0, x1, y1, col = c) => { const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)); for (let i = 0; i <= n; i++) { if (dashed && (i >> 2) % 2) continue; px(Math.round(x0 + (x1 - x0) * i / n), Math.round(y0 + (y1 - y0) * i / n), col); } };
    const F = [[0, o], [s, o], [s, o + s], [0, o + s]].map(([x, y]) => [x * S, y * S]), B = F.map(([x, y]) => [x + o * S, y - o * S]);
    for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; line(...B[i], ...B[j], '#2a57b8'); line(...F[i], ...B[i]); }
    for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; line(...F[i], ...F[j]); }
    for (const [x, y] of [...F, ...B]) px(x - (x > 0 ? 1 : 0), y - (y > 0 ? 1 : 0), '#9ec2ff', 2, 2);     // vertex handles
  });
}
/** the backlit 'life' marquee at 2x (a_art.lifeSignBacklit layout, doubled): round bulbs with a hot core, a stippled inner glow */
export function lifeSignHi(W = 204, X0 = 22) {
  const H = 60, S = 2;
  return pixelCanvas(W * S, H * S, (g, px) => {
    px(0, 0, '#3a2f10', W * S, H * S); px(2, 2, '#5a4718', W * S - 4, H * S - 4); px(4, 4, '#fff1c4', W * S - 8, H * S - 8); px(8, 8, '#fff8e2', W * S - 16, H * S - 16);
    for (let x = 8; x < W * S - 8; x++) for (const y of [8, 9, H * S - 10, H * S - 9]) if ((x + y) % 2 === 0) px(x, y, '#fff1c4');
    for (let x = 4; x < W - 4; x += 6) for (const y of [1, H * S - 5]) { px(x * S, y, '#ffd23f', 4, 4); px(x * S + 1, y + 1, '#fff6c8', 2, 2); px(x * S, y + 3, '#c98f1a', 4, 1); }
    const G = { l: ['11000', '01000', '01000', '01000', '01000', '01000', '11100'], i: ['01000', '00000', '11000', '01000', '01000', '01000', '11100'],
      f: ['00110', '01000', '11110', '01000', '01000', '01000', '01000'], e: ['00000', '00000', '01110', '10001', '11111', '10000', '01111'] };
    let X = X0;
    for (const ch of 'life') { const gl = G[ch]; for (let rr = 0; rr < 7; rr++) for (let cc = 0; cc < 5; cc++) if (gl[rr][cc] === '1') {
      const bx = (X + cc * 6) * S, by = (8 + rr * 6) * S;
      for (let y = 0; y < 10; y++) for (let x = 0; x < 10; x++) { const d = Math.hypot(x - 4.5, y - 4.5); if (d < 5.2) px(bx + x, by + y, d > 4.2 ? '#b85f0c' : x + y > 12 ? '#e07f12' : x + y < 6 ? '#ffd23f' : '#ff9a1a'); }
      px(bx + 2, by + 2, '#fff6c8', 2, 2); px(bx + 4, by + 2, '#ffe07a'); px(bx + 2, by + 4, '#ffe07a');
    } X += ch === 'l' || ch === 'i' ? 26 : 40; }
  });
}
/** axis gizmo at 2x (kaizo_art.axisGizmoCanvas layout, doubled): one-unit shafts with a lit edge, arrow heads */
export function axisGizmoHi() {
  return pixelCanvas(56, 56, (g, px) => {
    const shaft = (x, y, w, h, c, hi2, lo) => { px(x, y, c, w, h); if (h > w) { px(x, y, hi2, 1, h); px(x + w - 1, y, lo, 1, h); } else { px(x, y, hi2, w, 1); px(x, y + h - 1, lo, w, 1); } };
    shaft(12, 12, 4, 34, '#3ad06a', '#8cffb0', '#1e8a43'); for (let i = 0; i < 6; i++) px(14 - i, 4 + i * 2, i < 1 ? '#8cffb0' : '#3ad06a', 2 * i || 1, 2);          // y (green, up)
    shaft(12, 42, 34, 4, '#e8344a', '#ff8a96', '#9e1f30'); for (let i = 0; i < 6; i++) px(52 - i * 2, 44 - i, '#e8344a', 2, 2 * i || 1);                               // x (red, right)
    for (let i = 0; i < 12; i++) { px(12 - i, 44 + Math.floor(i * 0.7), '#3d7bff', 3, 2); px(12 - i, 44 + Math.floor(i * 0.7), '#9ec2ff', 1, 1); }                    // z (blue)
    px(11, 41, '#f4f1ea', 6, 6); px(12, 42, '#c8cce0', 4, 4);
  });
}

// ---------------------------------------------------------------- half1_v4: the rainbow streaming from Jade's pencil
import { canvasTex as _canvasTex } from '../../core/gfx.js';
/** an 8-frame shaded rainbow loop (act1_hi/rainbow_v4.png, tools/sprites/act1_hi/build_v4.py; same canvas + registration as the core fx
 *  strip props_hi/fx_jade_draw_rainbow.png). Returns apply(hosts, t): for each host (Actor / PoseQuad) whose baked-effect quad (core
 *  art2d fxShow -> host._fxQ) currently shows the draw_rainbow fx, swap in this texture at frame floor(t * 12) % 8. Call after the host
 *  was set for the frame. null without the flag / the image (scene keeps core's effect). Core and other scenes are untouched. */
export async function rainbowStream(lib) {
  if (!ART2D_PL || !lib || !lib.pl) return null;
  let img; try { img = await loadImage(`${BASE}rainbow_v4.png`); } catch (e) { return null; }
  const old = quietRandom(() => lib.pl.fx('jade_draw_rainbow')); if (!old) return null;
  const tex = quietRandom(() => _canvasTex(toCanvas(img))), N = 8;
  return (hosts, t) => { for (const o of hosts) { const Q = o && o._fxQ; if (Q && Q.visible && Q.material.uniforms.map.value === old.tex) { Q.material.setMap(tex); Q.setRect((Math.floor(t * 12) % N) / N, 0, 1 / N, 1); } } };
}
