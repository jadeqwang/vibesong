// ACT II at double pixel density (art2d 'pl', half1_v3): 2x redraws of the procedural Act II art (act2/art.js, act2/b_art.js,
// launch_set.js, core flowers / particles / cubes). SAME designs and hexes, authored at 0.5 world units per texel with the heroes'
// level of shading: 1-texel dark outline, top-left highlight, core shadow, paper tooth, pencil hatch. No smooth gradients.
// Everything here is only called under ART2D_PL. Canvases only (no THREE objects): callers wrap texture creation in quietRandom.
//   registerParticlesHi(atlas)   before core addParticleSprites (Atlas.add keeps the first entry of a name)
//   registerAtlasHi(atlas)       before the procedural atlas.add calls in chorus.js; entries carry k = 0.5 (notes 0.25)
//   *Hi(...) canvas functions    for Quads: keep the flag-off texture object, q.material.setMap(canvasTex(hi)) under quietRandom
import { pixelCanvas } from '../../core/gfx.js';
import { PAL } from '../../core/palette.js';
import { FONTS, loadFonts, blockText, raster } from '../../core/text.js';
import { FLOWER_COLORS } from '../../core/props.js';
import { mulberry32 } from '../../util.js';

const OUT = '#14121c';
const K = 0.5;

// ------------------------------------------------------------------ kit
const rgb = (h) => { const v = parseInt(h.slice(1, 7), 16); return [(v >> 16) & 255, (v >> 8) & 255, v & 255]; };
const hex = (r, g, b) => '#' + [r, g, b].map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('');
export const mix = (a, b, k) => { const A = rgb(a), B = rgb(b); return hex(A[0] + (B[0] - A[0]) * k, A[1] + (B[1] - A[1]) * k, A[2] + (B[2] - A[2]) * k); };
/** k < 0 darker, k > 0 lighter */
export const sh = (c, k) => (k < 0 ? mix(c, '#000000', -k) : mix(c, '#ffffff', k));
const hash = (x, y, s = 0) => { let h = (Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul(s | 0, 1274126177)) | 0; h = Math.imul(h ^ (h >>> 13), 1103515245); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
/** paper tooth: sparse darker / lighter texels over a flat area of colour c */
function tooth(px, x0, y0, w, h, c, seed = 1, amt = 0.07, dens = 0.14) {
  const d = sh(c, -amt), l = sh(c, amt * 0.8);
  for (let y = y0; y < y0 + h; y++) for (let x = x0; x < x0 + w; x++) { const r = hash(x, y, seed); if (r < dens) px(x, y, d); else if (r > 1 - dens * 0.6) px(x, y, l); }
}
/** horizontal 2-tone dither row (checker phase by x + y) */
const ditherRow = (px, x0, y, w, c) => { for (let x = x0; x < x0 + w; x++) if ((x + y) & 1) px(x, y, c); };
const ditherCol = (px, x, y0, h, c) => { for (let y = y0; y < y0 + h; y++) if ((x + y) & 1) px(x, y, c); };
/** bevelled slab: 1-texel outline, top-left highlight, bottom-right core shadow with a dither step, tooth on the face */
function slab(g, px, x, y, w, h, c, { out = OUT, hi = sh(c, 0.3), lo = sh(c, -0.22), seed = 1, round = true, bw = 2, tk = 0.06 } = {}) {
  px(x, y, out, w, h); px(x + 1, y + 1, c, w - 2, h - 2);
  if (tk) tooth(px, x + 1, y + 1, w - 2, h - 2, c, seed, tk);
  px(x + 1, y + 1, sh(hi, 0.35), w - 2, 1); if (bw > 1) px(x + 1, y + 2, hi, w - 2, bw - 1); px(x + 1, y + 1, hi, 1, h - 2);
  px(x + 1, y + h - 1 - bw, lo, w - 2, bw); px(x + 1, y + h - 2, sh(lo, -0.22), w - 2, 1); px(x + w - 1 - bw, y + 2, lo, bw, h - 3); px(x + w - 2, y + 2, sh(lo, -0.22), 1, h - 3);
  if (h > 10) ditherRow(px, x + 2, y + h - 2 - bw, w - 3 - bw, lo);
  if (round) { g.clearRect(x, y, 1, 1); g.clearRect(x + w - 1, y, 1, 1); g.clearRect(x, y + h - 1, 1, 1); g.clearRect(x + w - 1, y + h - 1, 1, 1); }
}
const line = (px, x0, y0, x1, y1, c, w = 1, skip = null) => { const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)) || 1; for (let i = 0; i <= n; i++) { if (skip && skip(i)) continue; px(Math.round(x0 + (x1 - x0) * i / n), Math.round(y0 + (y1 - y0) * i / n), c, w, w); } };

// ------------------------------------------------------------------ text at texel scale
let fontsReady = false;
/** load the smooth Kai face for the copybook page (thresholded to 1-bit texels) */
export async function readyHi() { if (!fontsReady) { try { await loadFonts(['kai']); } catch (e) { console.warn('art_hi: kai font', e); } fontsReady = true; } }
/** 1-bit text stamped with the INK bbox's top-left at (x, y); returns { w, h } of the ink */
function stamp(g, s, x, y, { font = 'fp12', size, color = '#000000', bold = 0, thr = 120, shadow = null } = {}) {
  const f = FONTS[font], sz = size || f.size;
  const m = document.createElement('canvas'); m.width = Math.ceil(sz * ([...s].length + 2) * 1.2); m.height = sz * 2 + 4;
  const c = m.getContext('2d', { willReadFrequently: true }); c.font = `${sz}px "${f.family}"`; c.textBaseline = 'alphabetic'; c.fillStyle = '#ffffff'; c.fillText(s, 2, Math.round(sz * 1.5));
  const d = c.getImageData(0, 0, m.width, m.height).data; let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1; const on = [];
  for (let yy = 0; yy < m.height; yy++) for (let xx = 0; xx < m.width; xx++) if (d[(yy * m.width + xx) * 4 + 3] >= thr) { on.push([xx, yy]); x0 = Math.min(x0, xx); y0 = Math.min(y0, yy); x1 = Math.max(x1, xx); y1 = Math.max(y1, yy); }
  if (!on.length) return { w: 0, h: 0 };
  const put = (c2, ox, oy) => { g.fillStyle = c2; for (const [xx, yy] of on) g.fillRect(x + xx - x0 + ox, y + yy - y0 + oy, 1 + bold, 1); };
  if (shadow) put(shadow, 1, 1); put(color, 0, 0);
  return { w: x1 - x0 + 1 + bold, h: y1 - y0 + 1 };
}
/** a line of "handwriting": word chunks 2 texels tall with stray ascenders / descenders */
function scribble(px, x, y, w, c, seed, { h = 2, gap = 2 } = {}) {
  let cx = x, i = 0; const end = x + w;
  while (cx < end - 2) { const L = Math.min(end - cx, 3 + Math.floor(hash(i, y, seed) * 8)); px(cx, y, c, L, h);
    for (let k = 0; k < L; k++) { const r = hash(cx + k, y, seed + 9); if (r < 0.2) px(cx + k, y - 1, c); else if (r > 0.9) px(cx + k, y + h, c); }
    cx += L + gap; i++; }
}

// ------------------------------------------------------------------ terrain tiles (32 x 32 = one 16-unit cell)
export function fixtureHi(v = 0) {
  return pixelCanvas(32, 32, (g, px) => {
    px(0, 0, PAL.g1, 32, 32); px(1, 1, PAL.g4, 30, 30); tooth(px, 3, 3, 26, 25, PAL.g4, 11 + v, 0.05);
    px(1, 1, '#ececf0', 30, 1); px(1, 2, PAL.g5, 30, 2); px(1, 1, '#ececf0', 1, 30); px(2, 2, PAL.g5, 1, 29);              // highlight
    px(28, 4, PAL.g3, 2, 26); px(4, 28, PAL.g3, 26, 2); px(30, 3, PAL.g2, 1, 28); px(3, 30, PAL.g2, 28, 1);                 // core shadow
    ditherRow(px, 4, 27, 24, PAL.g3); ditherCol(px, 27, 5, 22, PAL.g3);
    for (let i = 0; i < 6; i++) {                                                                                             // the six pencil ticks, as strokes
      const x = 2 * (3 + i * 2 + (v % 2)), y = 2 * (4 + (i % 3)), L = 8 + Math.floor(hash(i, v, 5) * 3);
      for (let k = 0; k < L; k++) { const xx = x + (k > L * 0.55 ? 0 : 1); px(xx, y + k, k >= L - 2 ? PAL.g2 : PAL.g3); if (k > 1 && k < L - 3 && hash(i, k, 7 + v) < 0.3) px(xx + 1, y + k, sh(PAL.g4, -0.08)); }
    }
  });
}
function soil(px, r, y0, v) {
  px(0, y0, '#8a5428', 32, 32 - y0); tooth(px, 0, y0, 32, 32 - y0, '#8a5428', 31 + v, 0.08, 0.12);
  for (let i = 0; i < 7; i++) {                                       // pebbles: light top, hi texel, shadow under
    const x = Math.floor(r() * 27) + 1, y = y0 + 2 + Math.floor(r() * (27 - y0)), w = 3 + (i % 2);
    px(x, y, '#a8703a', w, 2); px(x, y, '#c08a50', 2, 1); px(x + 1, y + 2, '#6e4220', w, 1);
  }
  for (let i = 0; i < 9; i++) { const x = Math.floor(r() * 29) + 1, y = y0 + 1 + Math.floor(r() * (29 - y0)); px(x, y, '#6e4220', 1 + (i % 3), 1); if (i % 4 === 0) px(x + 1, y + 1, '#5a3418'); }
}
export function grassHi(v = 0) {
  const r = mulberry32(v * 7 + 3);
  return pixelCanvas(32, 32, (g, px) => {
    soil(px, r, 10, v); px(0, 10, '#6e4220', 32, 2); ditherRow(px, 0, 12, 32, '#6e4220');                                     // shade under the turf
    px(0, 31, '#5a3418', 32, 1); for (let x = 0; x < 32; x++) if (hash(x, v, 3) < 0.55) px(x, 30, '#5a3418');                 // broken seam line
    px(0, 6, '#2f7a2a', 32, 4); px(0, 4, '#3f9a36', 32, 2); px(0, 1, '#5cc04a', 32, 2); px(0, 3, '#5cc04a', 32, 1); ditherRow(px, 0, 3, 32, '#3f9a36');
    for (let x = 0; x < 32; x++) {
      const a = hash(x, v, 1), L = (x + v) % 6 === 0 ? 4 : Math.floor(a * 3.2);                                               // ragged blade fringe
      if (L) { px(x, 10, '#2f7a2a', 1, L); if (L > 2) px(x, 10 + L - 1, '#236022'); }
      if (a > 0.72) px(x, 1, '#8ade6a'); if (hash(x, v, 2) < 0.22) px(x, 5 + Math.floor(a * 3), '#236022', 1, 3); else if (hash(x, v, 4) < 0.18) px(x, 3, '#5cc04a', 1, 3);
    }
    px(0, 0, OUT, 32, 1);
  });
}
export function dirtHi(v = 0) { const r = mulberry32(v * 5 + 11); return pixelCanvas(32, 32, (g, px) => { soil(px, r, 0, v + 3); }); }
export function brickHi() {
  return pixelCanvas(32, 32, (g, px) => {
    px(0, 0, OUT, 32, 32); px(1, 1, '#b85a20', 30, 30);
    const brick = (x, y, w, h, s) => { px(x, y, '#e88a3a', w, h); tooth(px, x, y + 2, w, h - 3, '#e88a3a', s, 0.07, 0.1); px(x, y, '#ffc27a', w, 1); px(x, y + 1, '#f4a85a', w, 1); px(x, y, '#ffc27a', 1, h - 1); px(x, y + h - 1, '#c8702a', w, 1); px(x + w - 1, y + 1, '#c8702a', 1, h - 1); };
    brick(2, 2, 14, 12, 1); brick(18, 2, 12, 12, 2); brick(2, 16, 6, 14, 3); brick(10, 16, 14, 14, 4); brick(26, 16, 4, 14, 5);
    px(1, 1, '#7a3410', 30, 1); px(1, 1, '#7a3410', 1, 30); px(30, 1, '#7a3410', 1, 30); px(1, 30, '#7a3410', 30, 1);
  });
}
export function cblkHi(h) {
  return pixelCanvas(32, 32, (g, px) => {
    px(0, 0, OUT, 32, 32); px(1, 1, sh(h, -0.45), 30, 30); px(2, 2, h, 28, 28);
    px(2, 2, '#ffffff', 28, 1); px(2, 3, mix(h, '#ffffff', 0.6), 28, 2); ditherRow(px, 2, 5, 28, mix(h, '#ffffff', 0.6)); px(2, 3, mix(h, '#ffffff', 0.6), 1, 24);
    px(2, 26, sh(h, -0.33), 28, 4); ditherRow(px, 2, 25, 28, sh(h, -0.33)); px(28, 6, sh(h, -0.2), 2, 20); px(5, 8, '#ffffff', 3, 2); px(5, 10, '#ffffff', 1, 2);
  });
}
/** tile pop: f 0 = the white outline (the scene's `spawn`), 1 / 2 = corner brackets settling (for the motion pass) */
export function spawnHi(f = 0) {
  return pixelCanvas(32, 32, (g, px) => {
    const W = '#ffffff', L = PAL.g4;
    if (f === 0) { px(0, 0, W, 32, 1); px(0, 31, W, 32, 1); px(0, 0, W, 1, 32); px(31, 0, W, 1, 32); px(1, 1, L, 30, 1); px(1, 30, L, 30, 1); px(1, 1, L, 1, 30); px(30, 1, L, 1, 30); }
    const n = f === 0 ? 5 : f === 1 ? 9 : 5, o = f === 2 ? 3 : 0;
    for (const [cx, cy, dx, dy] of [[o, o, 1, 1], [31 - o, o, -1, 1], [o, 31 - o, 1, -1], [31 - o, 31 - o, -1, -1]]) for (let k = 0; k < n; k++) { px(cx + dx * k, cy, W); px(cx, cy + dy * k, W); px(cx + dx * k, cy + dy, f ? L : W); px(cx + dx, cy + dy * k, f ? L : W); }
    if (f === 0) for (let y = 4; y < 28; y += 2) for (let x = 4 + (y & 2); x < 28; x += 4) px(x, y, '#5c5c63');
  });
}
/** blueprint ghost: dashed 1-texel selection outline, solid corner brackets, centre cross, faint fill */
export function bpHi(lit = false) {
  return pixelCanvas(32, 32, (g, px) => {
    if (lit) {
      px(0, 0, '#9ec2ff', 32, 32); px(1, 1, '#4f8bff', 30, 30); px(2, 2, '#14306a', 28, 28);
      for (let y = 2; y < 30; y++) for (let x = 2; x < 30; x++) if ((x + y) % 6 === 0 && hash(x, y, 2) > 0.2) px(x, y, '#1f478f');
      for (const [x, y] of [[0, 0], [29, 0], [0, 29], [29, 29]]) px(x, y, '#ffffff', 3, 3);
      px(14, 15, '#9ec2ff', 4, 2); px(15, 14, '#9ec2ff', 2, 4);
      return;
    }
    const c = PAL.gizmoBlue, d = '#1f3d7a';
    for (let y = 3; y < 29; y += 2) for (let x = 3 + (y % 4 === 1 ? 2 : 0); x < 29; x += 4) px(x, y, '#0c1a3c');
    for (let i = 0; i < 32; i++) { const onD = i % 6 < 4; if (onD) { px(i, 0, c); px(i, 31, c); px(0, i, c); px(31, i, c); } else if (i % 6 === 4) { px(i, 0, d); px(i, 31, d); px(0, i, d); px(31, i, d); } }
    for (const [cx, cy, dx, dy] of [[0, 0, 1, 1], [31, 0, -1, 1], [0, 31, 1, -1], [31, 31, -1, -1]]) for (let k = 0; k < 5; k++) { px(cx + dx * k, cy, '#9ec2ff'); px(cx, cy + dy * k, '#9ec2ff'); px(cx + dx * k, cy + dy, k ? c : '#9ec2ff'); px(cx + dx, cy + dy * k, k ? c : '#9ec2ff'); }
    px(13, 15, d, 6, 2); px(15, 13, d, 2, 6); px(15, 15, c, 2, 2);
  });
}
export const dashHi = () => pixelCanvas(8, 2, (g, px) => { px(0, 0, '#9ec2ff', 1, 1); px(1, 0, PAL.gizmoBlue, 3, 1); px(0, 1, '#1f3d7a', 4, 1); });

// ------------------------------------------------------------------ props
export function bangHi() {
  return pixelCanvas(18, 28, (g, px) => {
    px(2, 0, PAL.ink, 14, 24); px(0, 2, PAL.ink, 18, 20); px(1, 1, PAL.ink, 16, 22);
    px(2, 2, PAL.white, 14, 20); px(3, 1, PAL.white, 12, 22); px(1, 3, PAL.white, 16, 18);
    px(3, 21, PAL.g4, 12, 2); px(15, 4, PAL.g4, 2, 17); px(14, 20, PAL.g4, 2, 2); px(2, 2, PAL.white, 2, 2);
    px(7, 24, PAL.ink, 5, 2); px(8, 26, PAL.ink, 3, 1); px(9, 27, PAL.ink, 1, 1); px(8, 23, PAL.white, 3, 2); px(9, 25, PAL.white, 1, 1);    // tail
    px(6, 4, PAL.red, 6, 3); px(7, 7, PAL.red, 4, 4); px(8, 11, PAL.red, 2, 3); px(6, 4, '#ff8a8a', 2, 2); px(11, 5, PAL.redLo, 1, 5); px(10, 10, PAL.redLo, 1, 3);
    px(7, 16, PAL.red, 4, 4); px(7, 16, '#ff8a8a', 2, 1); px(10, 17, PAL.redLo, 1, 3); px(8, 19, PAL.redLo, 3, 1);
  });
}
export function springHi(state = 0, alive = true) {
  const h = state ? 44 : 24;
  return pixelCanvas(28, 48, (g, px) => {
    const top = 48 - h, base = alive ? '#c42a3a' : PAL.g1, cap = alive ? '#e8344a' : PAL.g2, capHi = alive ? '#ff8a8a' : PAL.g4, wire = alive ? '#dcdce4' : PAL.g3, wireLo = alive ? '#9a9aa8' : PAL.g2, dk = alive ? '#5a1420' : PAL.g0;
    const n = 4, y0 = top + 6, y1 = 42, seg = (y1 - y0) / n;
    for (let i = 0; i < n; i++) { const ya = Math.round(y0 + i * seg), yb = Math.round(y0 + (i + 1) * seg); if (yb - ya > 4) { line(px, 21, ya + 2, 5, yb - 1, dk, 2); line(px, 21, ya + 1, 5, yb - 2, wireLo, 2); } }   // back strands (only seen when extended)
    for (let i = 0; i < n; i++) { const ya = Math.round(y0 + i * seg);                                                              // front coils: lit bars
      px(3, ya, dk, 22, 4); px(4, ya, wire, 20, 2); px(4, ya, alive ? '#ffffff' : PAL.g4, 14, 1); px(4, ya + 2, wireLo, 20, 1); px(i % 2 ? 3 : 21, ya, wireLo, 4, 3); }
    px(1, 42, dk, 26, 6); px(0, 43, dk, 28, 5); px(1, 43, base, 26, 4); px(2, 43, sh(base, 0.25), 24, 1); px(1, 46, sh(base, -0.25), 26, 1);
    px(1, top, dk, 26, 6); px(0, top + 1, dk, 28, 4); px(1, top + 1, cap, 26, 4); px(2, top + 1, capHi, 24, 1); px(2, top + 2, sh(cap, 0.15), 6, 1); px(1, top + 4, sh(cap, -0.25), 26, 1);
  });
}
/** open: 0 closed .. 1 open (the scene's door0 / door1 / door2); alive false = the gray fixture door */
export function doorHi(open = 0, alive = true) {
  return pixelCanvas(40, 60, (g, px) => {
    const leaf = alive ? '#a86a2a' : PAL.g3, leafHi = alive ? '#c88a4a' : PAL.g4, leafLo = alive ? '#7a4a1a' : PAL.g2, knob = alive ? PAL.yellow : PAL.g1;
    px(0, 0, OUT, 40, 60);
    if (alive) {
      px(2, 2, '#0d1430', 36, 58);
      for (let y = 8; y < 60; y += 10) { const x = 6 + ((y / 2) % 3) * 2; px(x, y, '#2b4a9a', 24, 1); px(x + 2, y + 2, '#1a2f66', 14, 1); px(x, y, '#5a7ad0', 3, 1); }
      px(1, 1, '#ffd23f', 38, 3); px(1, 1, '#ffd23f', 3, 59); px(36, 1, '#ffd23f', 3, 59); px(1, 1, '#fff0a0', 38, 1); px(1, 1, '#fff0a0', 1, 59); px(3, 4, '#c89a1a', 1, 56); px(38, 2, '#c89a1a', 1, 58); px(4, 3, '#c89a1a', 32, 1);
    } else { px(1, 1, PAL.g5, 38, 59); px(1, 1, '#ececf0', 38, 1); px(38, 2, PAL.g3, 1, 58); }
    const x0 = alive ? 4 : 2, y0 = alive ? 4 : 2, W = alive ? 32 : 36, w = Math.round(W * (1 - open));
    if (w > 0) {
      px(x0, y0, leaf, w, 60 - y0); tooth(px, x0, y0 + 3, w, 57 - y0, leaf, 5, 0.06, 0.1);
      for (let x = x0 + 3; x < x0 + w - 1; x += 5) for (let y = y0 + 4; y < 60; y++) if (hash(x, y >> 3, 8) < 0.5) px(x + (hash(x, y >> 4, 3) < 0.5 ? 0 : 1), y, sh(leaf, -0.1));   // grain
      px(x0, y0, leafHi, w, 3); px(x0, y0, sh(leafHi, 0.25), w, 1); px(x0, y0, leafHi, 1, 60 - y0); px(x0 + w - 1, y0, leafLo, 1, 60 - y0); if (open > 0) px(x0 + w - 2, y0, leafLo, 1, 60 - y0);
      if (w > 18) for (const [py, ph] of [[y0 + 7, 17], [y0 + 30, 20]]) { const pw = w - 10; px(x0 + 5, py, leafLo, pw, ph); px(x0 + 6, py + 1, sh(leaf, -0.08), pw - 1, ph - 1); px(x0 + 6, py + ph - 1, leafHi, pw - 1, 1); px(x0 + 5 + pw - 1, py + 1, leafHi, 1, ph - 1); }
      if (w > 12) { const kx = x0 + w - 7, ky = 30; px(kx, ky, OUT, 5, 5); px(kx + 1, ky, knob, 3, 5); px(kx, ky + 1, knob, 5, 3); px(kx + 1, ky + 1, alive ? '#ffffff' : PAL.g3, 1, 1); px(kx + 1, ky + 5, leafLo, 4, 1); }
    }
  });
}
export function liftHi(alive = true) {
  const c = alive ? '#2bb4e8' : PAL.g4, hi = alive ? '#9ee6ff' : PAL.g5, lo = alive ? '#1a6a9a' : PAL.g3, stud = alive ? '#ffffff' : PAL.g3;
  return pixelCanvas(64, 16, (g, px) => {
    slab(g, px, 0, 0, 64, 16, c, { hi, lo, seed: 4, tk: alive ? 0.04 : 0.06 });
    for (let x = 8; x < 60; x += 12) { px(x, 6, stud, 4, 4); px(x, 6, alive ? '#ffffff' : PAL.g4, 2, 1); px(x + 1, 10, sh(c, -0.35), 4, 1); px(x + 4, 7, sh(c, -0.35), 1, 3); if (!alive) px(x + 1, 7, PAL.g2, 2, 2); }
  });
}
const DIG5 = { 1: ['00100', '01100', '10100', '00100', '00100', '00100', '00100', '11111'], 2: ['01110', '10001', '00001', '00010', '00100', '01000', '10000', '11111'], 3: ['11110', '00001', '00001', '01110', '00001', '00001', '10001', '01110'] };
/** the play-button switch block. state: 'off' | 'on' | 'hit' | 'gray' (n ignored for gray) */
export function switchHi(n, state) {
  return pixelCanvas(36, 36, (g, px) => {
    const F = state === 'on' ? ['#3ad06a', '#8cffb0', '#1e8a43'] : state === 'hit' ? ['#ffffff', '#ffffff', '#ffe14d'] : state === 'gray' ? [PAL.g4, PAL.g5, PAL.g3] : ['#c42a3a', '#ff6a7a', '#7a1020'];
    const tri = state === 'hit' ? '#ff7a1a' : state === 'gray' ? PAL.g2 : '#ffffff', triLo = state === 'gray' ? PAL.g3 : state === 'hit' ? '#ffe14d' : F[2];
    px(0, 0, OUT, 36, 36); px(1, 1, F[0], 34, 34); if (state !== 'hit') tooth(px, 4, 5, 27, 26, F[0], 3 + n, 0.05, 0.1);
    px(1, 1, sh(F[1], 0.3), 34, 1); px(1, 2, F[1], 34, 3); px(1, 1, F[1], 2, 33); ditherRow(px, 3, 5, 30, F[1]);
    px(1, 31, F[2], 34, 3); px(1, 34, sh(F[2], -0.3), 34, 1); px(31, 3, F[2], 3, 31); px(34, 2, sh(F[2], -0.3), 1, 33); ditherRow(px, 3, 30, 28, F[2]);
    for (const [x, y] of [[0, 0], [35, 0], [0, 35], [35, 35]]) g.clearRect(x, y, 1, 1);
    const row = (yy) => Math.round((9 - Math.abs(yy + 0.5)) * 1.3) + 1;
    for (let yy = -9; yy < 9; yy++) px(15, 19 + yy, triLo, row(yy), 1);                    // drop shadow
    for (let yy = -9; yy < 9; yy++) { px(14, 18 + yy, tri, row(yy), 1); if (state !== 'gray' && state !== 'hit' && yy > 2) px(14 + row(yy) - 1, 18 + yy, PAL.g5); }
    if (state === 'gray') for (let yy = -9; yy < 9; yy++) px(14, 18 + yy, PAL.g1);        // pencil edge on the gray one
    if (state !== 'gray' && DIG5[n]) { const dc = state === 'hit' ? '#7a4a00' : '#ffffff'; DIG5[n].forEach((r, j) => [...r].forEach((b, i) => { if (b === '1') { px(5 + i, 7 + j, F[2]); } })); DIG5[n].forEach((r, j) => [...r].forEach((b, i) => { if (b === '1') px(4 + i, 6 + j, dc); })); }
  });
}
export const wireDotHi = (c) => pixelCanvas(4, 4, (g, px) => { px(1, 0, c, 2, 4); px(0, 1, c, 4, 2); px(1, 1, sh(c, 0.45), 1, 1); px(2, 3, sh(c, -0.3), 1, 1); px(3, 2, sh(c, -0.3), 1, 1); });
export function arrowUpHi(c = '#9ee6ff') {
  return pixelCanvas(14, 16, (g, px) => { for (let y = 0; y < 8; y++) px(6 - y, y, c, 2 + 2 * y, 1); px(5, 8, c, 4, 8); px(6, 1, '#ffffff', 2, 14); for (let y = 2; y < 8; y++) px(6 - y, y, sh(c, -0.25), 1, 1); px(5, 15, sh(c, -0.25), 4, 1); });
}
export function impactHi(r = 14) {
  const R = 2 * r, S = 2 * R + 2;
  return pixelCanvas(S, S, (g, px) => {
    for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4 + 0.2, c = k % 2 ? '#ffe14d' : '#ffffff';
      for (let d = R * 0.4; d < R; d += 0.5) { const w = d < R * 0.62 ? 2 : 1, x = Math.round(R + Math.cos(a) * d), y = Math.round(R + Math.sin(a) * d); if (d > R * 0.88 && (Math.round(d * 2) & 1)) continue; px(x, y, c, w, w); } }
  });
}
export function flowerHi(i = 0, stem = 4) {
  const c = FLOWER_COLORS[i % FLOWER_COLORS.length], hi = mix(c, '#ffffff', 0.45), lo = sh(c, -0.3);
  return pixelCanvas(10, 8 + 2 * stem, (g, px) => {
    for (let y = 6; y < 6 + 2 * stem + 2 && y < 8 + 2 * stem; y++) px(y > 9 && (y & 2) ? 5 : 4, y, '#3f8a3a', 1, 1);                 // a thin, slightly bent stem
    if (stem >= 2) { px(5, 9, '#5cb04a', 3, 1); px(6, 8, '#5cb04a', 2, 1); px(7, 9, '#3f8a3a', 1, 1); } if (stem >= 4) { px(1, 12, '#5cb04a', 3, 1); px(1, 11, '#5cb04a', 2, 1); }
    px(3, 0, c, 4, 2); px(3, 5, c, 4, 2); px(0, 2, c, 3, 3); px(7, 2, c, 3, 3); px(4, 0, hi, 2, 1); px(0, 2, hi, 2, 1); px(8, 2, hi, 1, 1);     // four petals
    px(3, 6, lo, 4, 1); px(9, 4, lo, 1, 1); px(0, 4, lo, 2, 1); px(3, 2, PAL.yellow, 4, 3); px(3, 2, '#fff2a0', 2, 1); px(6, 4, '#c89a1a', 1, 1);
    g.clearRect(0, 2, 1, 1); g.clearRect(9, 2, 1, 1); g.clearRect(3, 0, 1, 1); g.clearRect(6, 0, 1, 1);
  });
}

// ------------------------------------------------------------------ pages that stream past like clouds (tinted by the scene)
export function pageHi(kind, seed = 1) {
  const r = mulberry32(seed);
  if (kind === 'manual') return pixelCanvas(60, 76, (g, px) => {
    px(0, 0, OUT, 60, 76); px(1, 1, '#2f5fd0', 58, 74); tooth(px, 12, 4, 46, 62, '#2f5fd0', seed, 0.06, 0.1);
    px(1, 1, '#5a88ff', 58, 3); px(1, 1, '#8aaaff', 58, 1); px(6, 1, '#1a3fa8', 4, 74); px(10, 1, '#4a78f0', 1, 74); px(5, 1, '#10307a', 1, 74);
    px(57, 2, '#1a3fa8', 2, 72); px(11, 68, '#ffffff', 47, 5); px(11, 69, '#b8b8c4', 47, 1); px(11, 71, '#b8b8c4', 47, 1); px(11, 67, '#1a3fa8', 47, 1);     // page block
    px(16, 16, '#ffe9a0', 36, 7); px(16, 16, '#fff6d0', 36, 1); px(16, 22, '#c8a850', 36, 1); scribble(px, 19, 19, 30, '#7a5a10', seed, { h: 1, gap: 2 });
    scribble(px, 16, 29, 28, '#cfe0ff', seed + 1); scribble(px, 16, 37, 20, '#cfe0ff', seed + 2); px(52, 62, '#ffffff', 3, 3); px(52, 62, '#cfe0ff', 1, 1);
    px(24, 46, '#1a3fa8', 20, 14); px(25, 47, '#5a88ff', 18, 12); px(28, 50, '#cfe0ff', 12, 6);                                               // emblem
  });
  if (kind === 'forum') return pixelCanvas(104, 60, (g, px) => {
    px(0, 0, OUT, 104, 60); px(1, 1, '#f4f1ea', 102, 58); tooth(px, 2, 2, 100, 56, '#f4f1ea', seed, 0.04, 0.08); px(101, 2, '#d6d2c6', 2, 57); px(2, 57, '#d6d2c6', 100, 2);
    for (let k = 0; k < 3; k++) { const y = 5 + k * 18, c = ['#ff7a3d', '#3ad06a', '#a35cff'][k];
      px(5, y, OUT, 12, 12); px(6, y + 1, c, 10, 10); px(6, y + 1, mix(c, '#ffffff', 0.5), 10, 1); px(6, y + 10, sh(c, -0.3), 10, 1); px(9, y + 4, '#ffffff', 4, 3); px(8, y + 8, '#ffffff', 6, 3);   // avatar
      scribble(px, 21, y + 1, 16 + Math.floor(r() * 20), '#6b6b72', seed + k); scribble(px, 21, y + 6, 40 + Math.floor(r() * 36), '#b8b8c0', seed + k + 5); scribble(px, 21, y + 11, 24 + Math.floor(r() * 40), '#b8b8c0', seed + k + 9);
      if (k < 2) for (let x = 5; x < 99; x += 2) px(x, y + 15, '#d6d2c6'); }
  });
  if (kind === 'code') return pixelCanvas(88, 68, (g, px) => {
    px(0, 0, OUT, 88, 68); px(1, 1, '#1d2236', 86, 66); px(1, 1, '#323a5c', 86, 9); px(1, 1, '#4a5480', 86, 1); px(1, 9, '#141828', 86, 1);
    [['#e8344a', 5], ['#ffd23f', 12], ['#3ad06a', 19]].forEach(([c, x]) => { px(x + 1, 3, c, 2, 4); px(x, 4, c, 4, 2); px(x + 1, 4, mix(c, '#ffffff', 0.6), 1, 1); });
    px(1, 10, '#171b2c', 9, 57); px(83, 12, '#323a5c', 2, 20);                                                                                    // gutter, scrollbar
    for (let k = 0; k < 11; k++) { const y = 14 + k * 5, ind = [0, 6, 6, 12, 12, 6, 0, 0, 6, 6, 0][k]; px(4, y, '#4a5480', 3, 1);
      if (k === 6) continue; let x = 13 + ind; const n = 2 + Math.floor(r() * 3);
      for (let j = 0; j < n && x < 78; j++) { const w = 4 + Math.floor(r() * 10), c = j === 0 ? ['#ff7ac8', '#7cc4ff', '#ffd23f', '#9cf0a0'][k % 4] : '#c8cce0'; px(x, y, c, Math.min(w, 80 - x), 2); x += w + 2; }
      if (ind) for (let yy = y - 2; yy < y + 3; yy += 2) px(13, yy, '#2a3150'); }
  });
  return pixelCanvas(68, 84, (g, px) => {                                                           // plain page (docs / README)
    px(0, 0, OUT, 68, 84); px(1, 1, '#ffffff', 66, 82); tooth(px, 2, 2, 64, 80, '#ffffff', seed, 0.05, 0.08); px(65, 14, '#d8d8e0', 2, 69); px(2, 81, '#d8d8e0', 64, 2);
    for (let k = 0; k < 15; k++) { g.clearRect(53 + k, 0, 15 - k, k + 1); px(53 + k, k + 1, OUT, 1, 1); px(52, k, OUT, 1, 1); }                     // dog ear
    for (let k = 0; k < 14; k++) { px(53, 1 + k, '#d8d8e0', k + 1, 1); } px(53, 15, '#9a9aa2', 15, 1); px(52, 15, OUT, 1, 1); px(53, 16, '#e6e6ec', 13, 1); px(53, 1, '#ececf0', 1, 14);
    scribble(px, 8, 10, 30, '#2b2b33', seed, { h: 3, gap: 3 });
    for (let k = 0; k < 7; k++) scribble(px, 8, 23 + k * 8, 36 + Math.floor(r() * 18), '#9a9aa2', seed + k + 1);
  });
}
/** flat page used as a platform: a small stack of sheets, top sheet lit */
export function platformPageHi(w = 48, seed = 1) {
  const W = 2 * w;
  return pixelCanvas(W, 20, (g, px) => {
    px(0, 0, OUT, W, 20); px(1, 1, '#ffffff', W - 2, 12); tooth(px, 2, 3, W - 4, 9, '#ffffff', seed, 0.05, 0.07); px(1, 11, '#e4e6f0', W - 2, 2);
    for (let k = 0; k < 3; k++) scribble(px, 8 + 2 * ((seed * 7 + k * 5) % 6), 3 + k * 3, W - 28 - 2 * ((seed + k * 3) % 8), '#b8b8c4', seed + k, { h: 1, gap: 2 });
    px(1, 13, '#8a90a8', W - 2, 1); px(1, 14, '#c8ccdc', W - 2, 2); px(1, 16, '#8a90a8', W - 2, 1); px(1, 17, '#c8ccdc', W - 2, 2);                     // sheet edges
    for (let x = 3; x < W - 3; x++) { if (hash(x, seed, 1) < 0.12) px(x, 15, '#a8acc0'); if (hash(x, seed, 2) < 0.12) px(x, 18, '#a8acc0'); }
    px(W - 3, 2, '#c8ccdc', 2, 17); g.clearRect(0, 0, 1, 1); g.clearRect(W - 1, 0, 1, 1); g.clearRect(0, 19, 1, 1); g.clearRect(W - 1, 19, 1, 1);
  });
}

// ------------------------------------------------------------------ the three pages they read (2x of b_art's B4 pages)
export function copybookPageHi() {
  return pixelCanvas(92, 100, (g, px) => {
    px(0, 0, OUT, 92, 100); px(1, 1, '#fbf3df', 90, 98); tooth(px, 2, 2, 88, 96, '#fbf3df', 3, 0.04, 0.1); px(1, 1, '#f0e2c0', 90, 2); px(89, 3, '#e6d8b4', 2, 96); px(2, 97, '#e6d8b4', 88, 2);
    stamp(g, '字帖', 6, 5, { font: 'kai', size: 21, color: '#c8202a', thr: 105 });
    const C = 26, X0 = 6, Y0 = 28, red = '#e0484a', lite = '#f2a6a6';
    [['画', '画', '画'], ['笔', '笔', '']].forEach((row, j) => row.forEach((ch, i) => {
      const x = X0 + i * C, y = Y0 + j * C;
      for (let k = 2; k < C; k += 3) { px(x + k, y + 13, lite, 2, 1); px(x + 13, y + k, lite, 1, 2); }
      for (let k = 2; k < C - 1; k += 4) { px(x + k, y + k, '#f6c8c4'); px(x + C - k, y + k, '#f6c8c4'); }                                    // faint 米字格 diagonals
      px(x, y, red, C + 1, 1); px(x, y + C, red, C + 1, 1); px(x, y, red, 1, C + 1); px(x + C, y, red, 1, C + 1);
      if (ch) { const m = stamp(document.createElement('canvas').getContext('2d'), ch, 0, 0, { font: 'kai', size: 22 }); stamp(g, ch, x + 1 + Math.floor((C - m.w) / 2), y + 1 + Math.floor((C - m.h) / 2), { font: 'kai', size: 22, color: i === 0 ? '#1b1b22' : '#c9c2b4', thr: i === 0 ? 100 : 130 }); }
    }));
    px(X0 - 1, Y0 - 1, red, 3 * C + 3, 1); px(X0 - 1, Y0 - 1, red, 1, 2 * C + 3);
    const so = ['一', '丨', '𠃍', '一', '一'];                                                                                                // stroke-order strip (笔顺)
    for (let k = 0; k < 5; k++) { const x = 8 + k * 16; px(x, 89, '#9a9aa2', 10, 1); px(x + 1, 88, '#9a9aa2', 8, 1); if (k > 0) px(x + 4, 84, '#9a9aa2', 2, 8); if (k > 1) px(x + 9, 88, '#9a9aa2', 1, 5); if (k > 3) px(x, 93, '#9a9aa2', 10, 1); } void so;
    px(80, 82, red, 7, 7); px(81, 83, '#fbf3df', 5, 5); px(82, 84, red, 3, 3);                                                                  // seal
  });
}
export function tabPageHi() {
  return pixelCanvas(100, 92, (g, px) => {
    px(0, 0, OUT, 100, 92); px(1, 1, '#ffffff', 98, 90); tooth(px, 2, 3, 96, 87, '#ffffff', 5, 0.04, 0.08); px(1, 1, '#e4e8f0', 98, 2); px(97, 3, '#d8dce8', 2, 88); px(2, 89, '#d8dce8', 96, 2);
    stamp(g, 'TAB', 6, 6, { font: 'fp12', size: 24, color: '#1b1b22', thr: 100, bold: 1 });
    stamp(g, 'riff', 58, 9, { font: 'fp12', color: '#8a8a96', bold: 1 });
    const y0 = 30, dy = 10;
    for (let s = 0; s < 6; s++) { px(6, y0 + s * dy, '#6b6b72', 88, 1); px(6, y0 + s * dy + 1, '#c4c8d4', 88, 1); }
    px(6, y0, '#1b1b22', 2, 5 * dy + 2); px(92, y0, '#1b1b22', 2, 5 * dy + 2); px(9, y0, '#1b1b22', 1, 5 * dy + 2); px(50, y0, '#9a9aa2', 1, 5 * dy + 2);
    const cols = [[7, { 5: 5, 4: 7, 3: 7 }], [13, { 5: 5, 4: 7, 3: 7 }], [19, { 5: 3, 4: 5, 3: 5 }], [29, { 5: 0, 4: 2, 3: 2 }], [35, { 5: 0, 4: 2, 3: 2 }], [41, { 2: 9, 1: 1 }]];
    for (const [x, m] of cols) for (const [s, n] of Object.entries(m)) { const X = 2 * x - 1, Y = y0 + s * dy - 4; px(X - 1, Y, '#ffffff', 8, 10); stamp(g, String(n), X, Y + 1, { font: 'fp8', color: '#1b1b22', bold: 1 }); }
    px(6, 86, '#e8344a', 20, 1); px(6, 87, '#f2a6a6', 14, 1);
  });
}
export function specPageHi() {
  return pixelCanvas(92, 100, (g, px) => {
    px(0, 0, OUT, 92, 100); px(1, 1, '#ffffff', 90, 98); tooth(px, 2, 24, 88, 74, '#ffffff', 7, 0.04, 0.08); px(89, 24, '#d8dce8', 2, 75); px(2, 97, '#d8dce8', 88, 2);
    px(1, 1, '#2f5fd0', 90, 22); px(1, 1, '#5a88ff', 90, 2); px(1, 21, '#1a3fa8', 90, 2); tooth(px, 2, 4, 88, 16, '#2f5fd0', 9, 0.06, 0.08);
    stamp(g, 'SPEC', 7, 6, { font: 'fp12', size: 24, color: '#ffffff', thr: 100, shadow: '#1a3fa8', bold: 1 }); stamp(g, 'v2', 68, 12, { font: 'fp12', color: '#cfe0ff', bold: 1 });
    [[30, 1], [24, 1], [34, 0], [20, 1], [28, 0], [16, 0]].forEach(([w, done], k) => {
      const y = 32 + k * 10;
      px(6, y, '#6b6b72', 8, 8); px(7, y + 1, '#ffffff', 6, 6); px(7, y + 7, '#9a9aa2', 6, 0);
      if (done) { px(8, y + 4, '#3ad06a', 1, 2); px(9, y + 5, '#3ad06a', 1, 2); px(10, y + 4, '#3ad06a', 1, 2); px(11, y + 3, '#3ad06a', 1, 2); px(12, y + 2, '#3ad06a', 1, 2); px(9, y + 6, '#1e8a43', 2, 1); }
      scribble(px, 18, y + 2, 2 * w, k === 0 ? '#1b1b22' : '#9a9aa2', 20 + k, { h: k === 0 ? 3 : 2, gap: 3 });
    });
    px(6, 92, '#ffb02e', 36, 1); px(6, 93, '#ffd88a', 24, 1);
  });
}

// ------------------------------------------------------------------ launch set
export function plateHi(on, w = 26) {
  const W = 2 * w;
  return pixelCanvas(W, 12, (g, px) => {
    px(0, 4, OUT, W, 8); px(1, 6, '#6b6b72', W - 2, 6); px(1, 6, '#9a9aa2', W - 2, 1); px(1, 5, '#c4c4ca', W - 2, 1); px(1, 10, '#4a4a50', W - 2, 2);     // frame
    for (let x = 4; x < W - 4; x += 8) { px(x, 8, '#4a4a50', 2, 1); px(x, 9, '#9a9aa2', 2, 1); }                                                    // rivets
    if (on) { px(6, 4, '#ffe14d', W - 12, 3); px(6, 4, '#fff6b0', W - 12, 1); px(8, 4, '#ffffff', 8, 1); px(6, 7, '#c89a1a', W - 12, 1); px(5, 5, OUT, 1, 3); px(W - 6, 5, OUT, 1, 3); }
    else { px(4, 0, OUT, W - 8, 6); px(5, 1, OUT, W - 10, 1); g.clearRect(4, 0, 1, 1); g.clearRect(W - 5, 0, 1, 1);
      px(6, 1, '#ff8a8a', W - 12, 1); px(6, 2, '#e8344a', W - 12, 3); px(8, 2, '#ffb0b0', 6, 1); px(6, 5, '#9e1f30', W - 12, 1); px(5, 2, '#9e1f30', 1, 4); px(W - 6, 2, '#9e1f30', 1, 4); }
  });
}
export function lampHi(lit, green) {
  return pixelCanvas(32, 68, (g, px) => {
    px(13, 48, OUT, 6, 20); px(14, 48, PAL.g2, 4, 20); px(14, 48, PAL.g3, 1, 20); px(17, 48, PAL.g1, 1, 20); px(10, 65, OUT, 12, 3); px(11, 65, PAL.g2, 10, 2); px(11, 65, PAL.g3, 10, 1);   // pole + foot
    px(0, 0, OUT, 32, 52); px(1, 1, '#2a2d3a', 30, 50); tooth(px, 2, 2, 28, 48, '#2a2d3a', 2, 0.1, 0.1); px(1, 1, '#454a60', 30, 1); px(1, 1, '#3a3e50', 1, 50); px(30, 2, '#1a1c26', 1, 49); px(2, 50, '#1a1c26', 29, 1);
    for (const [x, y] of [[0, 0], [31, 0], [0, 51], [31, 51]]) g.clearRect(x, y, 1, 1);
    for (const [x, y] of [[3, 3], [28, 3], [3, 48], [28, 48]]) { px(x, y, '#5a6080'); }
    for (let k = 0; k < 3; k++) {
      const y = 4 + k * 16, onK = green ? true : k < lit, c = green ? '#3ad06a' : '#e8344a', off = '#3a1a20';
      px(6, y, OUT, 20, 12); px(7, y - 1, OUT, 18, 1); px(5, y, '#454a60', 1, 3); px(26, y, '#1a1c26', 1, 3);                                     // hood
      px(8, y + 2, onK ? c : off, 16, 8); px(9, y + 1, onK ? c : off, 14, 10);
      if (onK) { px(10, y + 3, mix(c, '#ffffff', 0.4), 10, 5); px(11, y + 4, mix(c, '#ffffff', 0.75), 5, 2); px(10, y + 2, '#ffffff', 3, 2); px(9, y + 9, sh(c, -0.35), 14, 2); px(22, y + 4, sh(c, -0.3), 2, 5); for (let x = 9; x < 23; x += 2) px(x, y + 7, sh(c, -0.12)); }
      else { px(10, y + 2, '#5a2a32', 3, 1); px(9, y + 9, '#28121a', 14, 2); for (let yy = y + 3; yy < y + 9; yy += 2) for (let x = 10 + (yy & 2); x < 23; x += 4) px(x, yy, '#4a222a'); }
    }
  });
}
/** dotted wire strip (launch_set: w world units long, 1 unit tall): 2 of every 3 units on */
export function wireStripHi(w, on) {
  const c = on ? '#ffe14d' : '#4a4a58', n = Math.max(1, Math.floor(w / 3));
  return pixelCanvas(Math.max(1, 2 * w), 2, (g, px) => { for (let i = 0; i < n; i++) { px(i * 6, 0, c, 4, 1); px(i * 6, 0, sh(c, on ? 0.6 : 0.3), 1, 1); px(i * 6, 1, sh(c, -0.35), 4, 1); } });
}
/** wireframe cube: 1-texel lines, front face bright with vertex dots, depth edges mid, back face dim and broken */
export function cubeHi(s = 18, c = PAL.gizmoBlue, dashed = false) {
  const o = Math.round(s * 0.45), S = 2 * s, O = 2 * o, W = 2 * (s + o + 1);
  return pixelCanvas(W, W, (g, px) => {
    const F = [[0, O + 1], [S, O + 1], [S, O + 1 + S], [0, O + 1 + S]], B = F.map(([x, y]) => [x + O, y - O]);
    const far = sh(c, -0.55), mid = sh(c, -0.25), near = dashed ? mid : c, vtx = mix(c, '#ffffff', 0.6);
    for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; line(px, ...B[i], ...B[j], far, 1, (k) => (dashed ? (k >> 1) % 2 : k % 6 > 3)); }
    for (let i = 0; i < 4; i++) line(px, ...F[i], ...B[i], dashed ? far : mid, 1, dashed ? (k) => (k >> 1) % 2 : null);
    for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; line(px, ...F[i], ...F[j], near, 1, dashed ? (k) => (k >> 2) % 2 : null); }
    if (!dashed) { for (const [x, y] of F) { px(x - (x ? 1 : 0), y - (y > O + 1 ? 1 : 0), vtx, 2, 2); } for (const [x, y] of B) px(x, y, mid); }
  });
}

// ------------------------------------------------------------------ hatching, notes, waves
/** one 16-unit cell of pencil hatching (the v48 fixtures sweep / functions wave). weight 0 = light, 1 = the fresh front */
export function hatchHi(col, weight = 0, seed = 1, n = 4) {
  const dim = sh(col, -0.45), lit = sh(col, 0.5), sp = 32 / n;
  return pixelCanvas(32, 32, (g, px) => {
    for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) {
      const d = (((x - y) % 32) + 32) % 32, ln = Math.floor(d / sp), off = d - ln * sp, a = (x + y) % 32, sgm = Math.floor(a / 5);
      const pres = hash(ln, sgm, seed);                                   // pencil pressure along the stroke
      if (off === 0) { if (pres < (weight ? 0.04 : 0.13)) continue; px(x, y, pres > 0.8 || weight ? (pres > 0.6 ? lit : col) : pres < 0.3 ? dim : col); }
      else if (off === 1 && (weight ? pres > 0.25 : pres > 0.72)) px(x, y, weight && pres > 0.7 ? col : dim);
      else if (off === Math.floor(sp / 2) && n < 4 && hash(ln + 9, sgm, seed) > 0.9) px(x, y, dim);
    }
  });
}
function noteHi(kind) {     // 4x of the 8 x 10 / 11 x 10 pixel notes (drawn by the scene at s: 2 -> k 0.25): white fill, ink outline, round heads
  const I = PAL.ink, Wc = '#ffffff', L = '#d8d8e0';
  const head = (px, x, y) => { px(x + 2, y, I, 9, 12); px(x, y + 2, I, 13, 8); px(x + 1, y + 1, I, 11, 10); px(x + 3, y + 1, Wc, 7, 10); px(x + 1, y + 3, Wc, 11, 6); px(x + 2, y + 2, Wc, 9, 8); px(x + 4, y + 9, L, 6, 1); px(x + 9, y + 7, L, 2, 2); };
  if (kind === 8) return pixelCanvas(32, 40, (g, px) => {
    px(12, 0, I, 5, 28); px(13, 1, Wc, 3, 26); px(15, 2, L, 1, 24);                                              // stem
    for (let k = 0; k < 10; k++) { px(16 + k, 1 + k, I, 5, 7); } for (let k = 0; k < 10; k++) px(16 + k, 3 + k, Wc, 3, 3); px(26, 12, I, 4, 6); px(27, 13, Wc, 2, 3);      // flag
    head(px, 1, 26);
  });
  return pixelCanvas(44, 40, (g, px) => {
    px(9, 0, I, 5, 28); px(10, 1, Wc, 3, 26); px(12, 2, L, 1, 24); px(34, 0, I, 5, 28); px(35, 1, Wc, 3, 26); px(37, 2, L, 1, 24);
    px(9, 0, I, 30, 9); px(10, 1, Wc, 28, 6); px(11, 6, L, 26, 1); px(10, 1, '#ffffff', 28, 1);
    head(px, 0, 26); head(px, 25, 26);
  });
}
export function waveUpHi(r, c1 = '#c8fbff', c2 = '#2ee6ff') {
  const R = 2 * r, W = 2 * R + 6, H = R + 6;
  return pixelCanvas(W, H, (g, px) => {
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const dx = x + 0.5 - W / 2, dy = (H - 0.5) - y, d = Math.hypot(dx, dy), ang = Math.abs(Math.atan2(dx, dy)); if (ang > 0.95) continue;
      const tp = ang > 0.78 ? 1 : 0, e = Math.abs(d - R);                 // tapered ends
      if (e < 1.6 - tp) px(x, y, c1); else if (e < 3.2 - tp * 1.4) px(x, y, d > R ? c2 : sh(c2, -0.25)); else if (e < 4.2 && !tp && d > R && (x + y) % 2 === 0) px(x, y, sh(c2, -0.45));
    }
  });
}
export const speedHi = (L, c = '#9ec2ff') => pixelCanvas(2 * L, 2, (g, px) => { px(L, 0, c, L, 1); for (let x = 0; x < L; x += 2) px(x, 0, c); px(2 * L - 3, 0, '#ffffff', 3, 1); px(Math.floor(L * 1.2), 1, sh(c, -0.4), Math.ceil(L * 0.8), 1); });

// ------------------------------------------------------------------ particles (same names as core addParticleSprites)
export function registerParticlesHi(atlas) {
  for (let r = 1; r <= 5; r++) { const R = 2 * r, S = 2 * R + 2; atlas.add('puff' + r, pixelCanvas(S, S, (g, px) => {
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const dx = x + 0.5 - S / 2, dy = y + 0.5 - S / 2, d = Math.hypot(dx, dy); if (d > R + 0.4) continue;
      const edge = d > R - 0.9, low = dy > R * 0.25 && d > R * 0.45; px(x, y, edge ? PAL.g3 : low ? ((x + y) & 1 ? PAL.g4 : PAL.g5) : dx < -R * 0.2 && dy < -R * 0.2 && d < R * 0.75 ? PAL.white : '#f0f0f4'); }
  }), [S / 2, S / 2], K); }
  atlas.add('px2', pixelCanvas(4, 4, (g, px) => { px(1, 0, PAL.white, 2, 4); px(0, 1, PAL.white, 4, 2); }), [2, 2], K);   // the scenes' 2-unit dot (rings, shots, trails): rounded
  atlas.add('spark', pixelCanvas(10, 10, (g, px) => { px(4, 0, PAL.white, 2, 10); px(0, 4, PAL.white, 10, 2); px(3, 3, PAL.white, 4, 4); g.clearRect(4, 0, 1, 1); g.clearRect(5, 9, 1, 1); g.clearRect(0, 5, 1, 1); g.clearRect(9, 4, 1, 1); }), [5, 5], K);
  atlas.add('crumb0', pixelCanvas(6, 6, (g, px) => { px(1, 0, PAL.g1, 4, 6); px(0, 1, PAL.g1, 6, 4); px(1, 1, PAL.g3, 3, 2); px(1, 1, PAL.g4, 1, 1); px(3, 4, PAL.g0, 2, 1); }), [3, 3], K);
  atlas.add('crumb1', pixelCanvas(4, 4, (g, px) => { px(0, 0, PAL.g2, 4, 4); px(0, 0, PAL.g3, 2, 1); px(2, 3, PAL.g1, 2, 1); g.clearRect(3, 0, 1, 1); }), [2, 2], K);
  atlas.add('crumb2', pixelCanvas(8, 6, (g, px) => { px(1, 0, PAL.g1, 6, 6); px(0, 1, PAL.g1, 8, 4); px(2, 1, PAL.g4, 4, 1); px(1, 2, PAL.g3, 3, 1); px(4, 4, PAL.g0, 3, 1); }), [4, 3], K);
  return atlas;
}

// ------------------------------------------------------------------ atlas registration (chorus.js)
export function registerAtlasHi(atlas, { hud48 = true } = {}) {
  const add = (n, cv, a = [0, 0], k = K) => atlas.add(n, cv, a, k);
  FLOWER_COLORS.forEach((c, i) => { for (let s = 0; s <= 4; s++) add(`flower${i}_${s}`, flowerHi(i, s), [4, 0]); });
  [6, 10, 14].forEach((L) => add('speed' + L, speedHi(L), [2 * L, 0]));
  add('note8', noteHi(8), [8, 4], 0.25); add('note16', noteHi(16), [8, 4], 0.25);
  [6, 10, 14, 18, 22, 26].forEach((r) => add('wup' + r, waveUpHi(r), [2 * r + 3, 0]));
  add('fix', fixtureHi(0)); add('fix1', fixtureHi(1));
  [0, 1, 2].forEach((v) => add('grass' + v, grassHi(v))); [0, 1].forEach((v) => add('dirt' + v, dirtHi(v)));
  add('brick', brickHi());
  PAL.rainbow.forEach((h, i) => add('cblk' + i, cblkHi(h)));
  add('spawn', spawnHi(0)); add('spawn1', spawnHi(1)); add('spawn2', spawnHi(2));
  add('bp', bpHi(false)); add('bpHi', bpHi(true)); add('dash', dashHi());
  add('bang', bangHi(), [9, 0]);
  add('spring0', springHi(0, false), [14, 0]); add('spring0a', springHi(0, true), [14, 0]); add('spring1a', springHi(1, true), [14, 0]);
  [0, 0.5, 1].forEach((o, i) => add('door' + i, doorHi(o, true), [20, 0])); add('doorG', doorHi(0, false), [20, 0]);
  add('liftA', liftHi(true)); add('liftG', liftHi(false));
  [1, 2, 3].forEach((n) => ['off', 'on', 'hit'].forEach((s) => add(`sw${n}${s}`, switchHi(n, s), [18, 18]))); add('swG', switchHi(0, 'gray'), [18, 18]);
  ['wireG', 'wireOn', 'wireHit'].forEach((k, i) => add(k, wireDotHi(['#4a4a58', '#3ad06a', '#ffe14d'][i]), [2, 2]));
  add('arrowUp', arrowUpHi(), [6, 0]);
  add('impact', impactHi(14), [29, 29]); add('impactS', impactHi(9), [19, 19]);
  const PAGES = ['page', 'manual', 'forum', 'code'];
  for (let i = 0; i < 12; i++) add('pg' + i, pageHi(PAGES[i % 4], i + 1));
  [14, 18, 24].forEach((s) => { add('cube' + s, cubeHi(s, PAL.gizmoBlue, false)); add('cubeD' + s, cubeHi(s, PAL.gizmoBlue, true)); });
  if (hud48) {
    // half1_v4: the residue behind the sweep front (g0) and the held rainbow wash (r*_1) are calm (hatchCalmHi: half the strokes, dim);
    // the moving fronts (g1, r*_2) keep the v3 weight. v3: add('h48g0', hatchHi('#c8c8d0', 0, 1, 4)) / add(`h48r${i}_1`, hatchHi(h, 0, 3 + i, 4))
    add('h48g0', hatchCalmHi('#c8c8d0', 1, 0.6)); add('h48g1', hatchHi('#d8d8e0', 1, 2, 4));
    PAL.rainbow.forEach((h, i) => { add(`h48r${i}_0`, pixelCanvas(32, 32)); add(`h48r${i}_1`, hatchCalmHi(h, 3 + i, 0.5)); add(`h48r${i}_2`, hatchHi(h, 1, 5 + i, 4)); });
    // half1_v4b: feathered edges between the fresh front and the calm wash (no hard cell-aligned boxes): _f{k} = calm wash + a fraction of
    // the front's strokes, dropped whole stroke-segments at a time (keep 0.8 .. 0.2, k 0..3); _p{k} = the front's strokes only, sparse,
    // drawn OVER the graphite residue just ahead of the wave (keep 0.45 .. 0.1)
    PAL.rainbow.forEach((h, i) => { [0.8, 0.6, 0.4, 0.2].forEach((kp, k) => add(`h48r${i}_f${k}`, hatchFadeHi(h, 5 + i, kp, hatchCalmHi(h, 3 + i, 0.5))));
      [0.45, 0.3, 0.18, 0.08].forEach((kp, k) => add(`h48r${i}_p${k}`, hatchFadeHi(h, 5 + i, kp, null))); });
  }
  if (ACT2FIX) {   // act2fix v1 (engine/checkpoints/act2_fix.md): the clicked switches in their own hue + a pencil-rainbow bevel, coloured wire dots
    SW_HUES.forEach((c, i) => { add(`swC${i + 1}`, switchColHi(i + 1, c), [18, 18]); add(`wC${i}`, wireDotHi(c), [2, 2]); });
  }
  return atlas;
}

// ------------------------------------------------------------------ act2fix v1 (flag --act2fix v1; null / '' = off, frames unchanged)
export const ACT2FIX = (() => { try { return String(globalThis.__ACT2FIX || new URLSearchParams(globalThis.location?.search || '').get('act2fix') || ''); } catch (e) { return ''; } })();
/** switch i (0 spring / 1 lift / 2 door) = the colour of the function it powers (the sparkle colours, from the pencil rainbow) */
export const SW_HUES = [PAL.rainbow[5], PAL.rainbow[7], PAL.rainbow[1]];
/** a lit switch: face in its hue, the top bevel a 12-hue pencil-rainbow band, white play triangle + digit (layout = switchHi 'on') */
export function switchColHi(n, c) {
  const F = [c, mix(c, '#ffffff', 0.5), sh(c, -0.4)];
  return pixelCanvas(36, 36, (g, px) => {
    px(0, 0, OUT, 36, 36); px(1, 1, F[0], 34, 34); tooth(px, 4, 5, 27, 26, F[0], 3 + n, 0.05, 0.1);
    for (let k = 0; k < 12; k++) { const x = 1 + Math.round(k * 34 / 12), w = 1 + Math.round((k + 1) * 34 / 12) - x; px(x, 1, sh(PAL.rainbow[k], 0.35), w, 1); px(x, 2, PAL.rainbow[k], w, 3); }
    px(1, 5, F[1], 2, 29); ditherRow(px, 3, 5, 30, F[1]);
    px(1, 31, F[2], 34, 3); px(1, 34, sh(F[2], -0.3), 34, 1); px(31, 5, F[2], 3, 29); px(34, 2, sh(F[2], -0.3), 1, 33); ditherRow(px, 3, 30, 28, F[2]);
    for (const [x, y] of [[0, 0], [35, 0], [0, 35], [35, 35]]) g.clearRect(x, y, 1, 1);
    const row = (yy) => Math.round((9 - Math.abs(yy + 0.5)) * 1.3) + 1;
    for (let yy = -9; yy < 9; yy++) px(15, 19 + yy, F[2], row(yy), 1);
    for (let yy = -9; yy < 9; yy++) { px(14, 18 + yy, '#ffffff', row(yy), 1); if (yy > 2) px(14 + row(yy) - 1, 18 + yy, PAL.g5); }
    if (DIG5[n]) { DIG5[n].forEach((r, j) => [...r].forEach((b, i) => { if (b === '1') px(5 + i, 7 + j, F[2]); })); DIG5[n].forEach((r, j) => [...r].forEach((b, i) => { if (b === '1') px(4 + i, 6 + j, '#ffffff'); })); }
  });
}

// ------------------------------------------------------------------ block letters (FIXTURES / FUNCTIONS carved in the ground face)
/** 2x of blockText(text, { cell: 2 }): every glyph pixel a 4 x 4 bevelled block. Returns { canvas (exactly 2x the cell-2 canvas), letters[i].draw(colors) } */
export function blockTextHi(text, colors) {
  const lo = blockText(text, { font: 'px', cell: 2, ...colors }), hi = blockText(text, { font: 'px', cell: 4, ...colors });
  const pad = (cv, w, h) => pixelCanvas(2 * w, 2 * h, (g) => g.drawImage(cv, 0, 2 * h - cv.height));
  return { canvas: pad(hi.canvas, lo.w, lo.h), letters: hi.letters.map((L, i) => ({ draw: (c) => pad(L.draw(c), lo.letters[i].w, lo.letters[i].h) })) };
}

// ================================================================== half1_v4 (act2 unit, docs/half1_v4_brief.md): more 2x / 4x redraws
// Same rules as above: canvases only, only called under ART2D_PL, callers wrap textures in quietRandom.

/** FIXTURES / FUNCTIONS as SOLID bevelled letters at 2x (was: every font pixel a 4 x 4 bevelled cell = the 1x block look).
 *  Same glyph shapes (the 'px' font), same footprint: canvas exactly 2x blockText(text, { cell: 2 }), letters bottom-aligned. */
export function blockTextSolidHi(text, colors, { gloss = false } = {}) {
  const lo = blockText(text, { font: 'px', cell: 2, ...colors });
  const r = raster({ text, font: 'px', color: '#ffffff' });
  const src = r.canvas.getContext('2d').getImageData(0, 0, r.w, r.h).data;
  const on = (x, y) => x >= 0 && y >= 0 && x < r.w && y < r.h && src[(y * r.w + x) * 4 + 3] > 0;
  const draw = (gx0, gx1, W, H, c) => pixelCanvas(W, H, (g, px) => {
    const oy = H - (r.h * 4 + 2), S0 = new Uint8Array(W * H);
    for (let gy = 0; gy < r.h; gy++) for (let gx = gx0; gx < gx1; gx++) if (on(gx, gy))
      for (let y = 0; y < 6; y++) for (let x = 0; x < 6; x++) { const X = (gx - gx0) * 4 + x, Y = oy + gy * 4 + y; if (X < W && Y >= 0 && Y < H) S0[Y * W + X] = 1; }
    const in0 = (x, y) => x >= 0 && y >= 0 && x < W && y < H && S0[y * W + x];
    const S = S0.slice(); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (S0[y * W + x]) {   // round the outer corners by one texel
      if ((!in0(x - 1, y) && !in0(x, y - 1)) || (!in0(x + 1, y) && !in0(x, y - 1)) || (!in0(x - 1, y) && !in0(x, y + 1)) || (!in0(x + 1, y) && !in0(x, y + 1))) S[y * W + x] = 0; }
    const inS = (x, y) => x >= 0 && y >= 0 && x < W && y < H && S[y * W + x];
    const face = c.face, edge = c.edge, hi = c.hi, lo = c.lo === c.edge ? mix(c.face, c.edge, 0.55) : c.lo;
    const hiL = mix(hi, '#ffffff', 0.35), loD = mix(lo, edge, 0.4), faceD = mix(face, lo, 0.35), faceL = mix(face, hi, 0.3);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      if (!inS(x, y)) continue;
      const o = (dx, dy) => !inS(x + dx, y + dy);
      let col;
      if (o(-1, 0) || o(1, 0) || o(0, -1) || o(0, 1) || o(-1, -1) || o(1, -1) || o(-1, 1) || o(1, 1)) col = edge;
      else if (o(0, 2) || o(2, 0)) col = loD;
      else if (o(0, -2) || o(-2, 0)) col = hiL;
      else if (o(0, 3) || o(3, 0)) col = lo;
      else if (o(0, -3) || o(-3, 0)) col = hi;
      else if (o(0, 4) && (x + y) & 1) col = lo;
      else {
        col = face; const hsh = hash(x, y, 7);
        if (gloss) { if (o(-4, -4) && hsh > 0.5) col = hiL; else if (hsh < 0.06) col = faceL; }
        else { const d = (x + y) % 5; if (d === 0 && hash(Math.floor((x - y) / 5), x + y, 3) > 0.35) col = faceD; else if (hsh > 0.93) col = faceL; }   // graphite: broken 45 deg hatch + tooth
      }
      px(x, y, col);
    }
  });
  const chars = r.chars.filter((ch) => ch.ch !== ' ');
  return {
    canvas: draw(0, r.w, 2 * lo.w, 2 * lo.h, { face: PAL.g3, hi: PAL.g5, lo: PAL.g1, edge: PAL.g0, ...colors }),
    letters: chars.map((ch, i) => ({ draw: (c) => draw(ch.x, ch.x + ch.w, 2 * lo.letters[i].w, 2 * lo.letters[i].h, c) })),
  };
}

/** the attachment chip (b_art chipCanvas) at 2x: rounded bevelled tag, a shaded paperclip, the label in fp10@2 */
export function chipHi(label) {
  const r = raster({ text: label, font: 'fp10', color: '#ffffff', dens: 2 });
  const w = r.w + 14, h = 13, W = 2 * w, H = 2 * h;
  return pixelCanvas(W, H, (g, px) => {
    const rim = '#9ec2ff', rimD = '#6f93d8', body = '#2a3672';
    px(2, 0, rim, W - 4, H); px(0, 2, rim, W, H - 4); px(1, 1, rim, W - 2, H - 2);
    px(2, 2, body, W - 4, H - 4); px(2, 2, '#3c4c94', W - 4, 2); px(2, H - 4, '#1e2858', W - 4, 2); ditherRow(px, 3, H - 5, W - 6, '#1e2858');
    px(2, H - 2, rimD, W - 4, 1); px(W - 2, 2, rimD, 1, H - 4); px(1, 2, '#cfe0ff', 1, H - 5); px(2, 1, '#cfe0ff', W - 5, 1);
    // paperclip (10 x 20 at (5, 3)): wire loop, light side, dark inner wire
    const c = '#dfe4f0', l = '#ffffff', d = '#8a90a8';
    px(7, 3, c, 6, 2); px(6, 4, c, 2, 2); px(12, 4, c, 2, 2); px(5, 5, c, 2, 15); px(13, 5, c, 2, 13); px(6, 19, c, 6, 2); px(11, 18, c, 2, 2);
    px(5, 6, l, 1, 12); px(8, 3, l, 4, 1); px(9, 7, d, 2, 11); px(9, 6, c, 2, 1); px(14, 6, d, 1, 11); px(6, 20, d, 5, 1);
    g.imageSmoothingEnabled = false; g.drawImage(r.canvas, 20, Math.floor((H - r.canvas.height) / 2), r.canvas.width * (r.dens ? 1 : 2), r.canvas.height * (r.dens ? 1 : 2));
  });
}

/** the return-key glyph (b_art enterKey, 15 x 13) at 4x (it is drawn at s 2): keycap with a lit side, the ⏎ arrow with bevel */
export function enterKeyHi(pressed) {
  const W = 60, H = 52, y0 = pressed ? 4 : 0;
  return pixelCanvas(W, H, (g, px) => {
    const cap = pressed ? '#58f08a' : '#2a6a40', c = pressed ? '#d8ffe4' : '#7ad09a';
    px(2, y0, cap, W - 4, 48); px(0, y0 + 2, cap, W, 44); px(1, y0 + 1, cap, W - 2, 46);                       // cap (rounded)
    px(2, y0 + 1, sh(cap, 0.35), W - 4, 2); px(1, y0 + 2, sh(cap, 0.2), 2, 42);                                // lit top / left
    px(2, y0 + 41, sh(cap, -0.35), W - 4, 6); px(W - 3, y0 + 3, sh(cap, -0.25), 2, 42); ditherRow(px, 3, y0 + 40, W - 6, sh(cap, -0.35));   // key side
    px(5, y0 + 5, '#0d1022', W - 10, 34); px(6, y0 + 4, '#0d1022', W - 12, 36); px(6, y0 + 5, '#1a2040', W - 12, 2);                     // face (inset)
    const yy = y0 + 4;
    const bar = (x, y, w, h) => { px(x, y, c, w, h); px(x, y, sh(c, 0.5), w, 1); px(x, y + h - 1, sh(c, -0.35), w, 1); };
    bar(40, yy + 4, 8, 20); px(47, yy + 5, sh(c, -0.35), 1, 19); px(40, yy + 5, sh(c, 0.5), 1, 19);              // down stroke
    bar(16, yy + 20, 32, 8);                                                                                        // return stroke
    for (let k = 0; k < 9; k++) { const x = 6 + k, hh = 2 + k * 2; px(x, yy + 24 - hh / 2, c, 1, hh); px(x, yy + 24 - hh / 2, sh(c, 0.5), 1, 1); px(x, yy + 23 + hh / 2, sh(c, -0.35), 1, 1); }   // arrow head
  });
}

/** the ✓ (b_art checkGlyph, 8 x 7) at 4x: thick tick with a light top edge and a dark under edge */
export function checkHi(c = PAL.yellow) {
  const W = 32, H = 28, P = [[2, 15], [11, 24], [30, 3]], R = 3.4;
  const segD = (x, y, a, b) => { const vx = b[0] - a[0], vy = b[1] - a[1], k = Math.max(0, Math.min(1, ((x - a[0]) * vx + (y - a[1]) * vy) / (vx * vx + vy * vy))); return Math.hypot(x - a[0] - k * vx, y - a[1] - k * vy); };
  const d = (x, y) => Math.min(segD(x, y, P[0], P[1]), segD(x, y, P[1], P[2]));
  return pixelCanvas(W, H, (g, px) => {
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const v = d(x + 0.5, y + 0.5); if (v > R) continue;
      const up = d(x + 0.5, y - 1.5) > R, dn = d(x + 0.5, y + 2.5) > R;
      px(x, y, up ? sh(c, 0.55) : dn ? sh(c, -0.35) : c);
    }
  });
}

/** v4 calm hatch (the residue the fixtures sweep / functions wave leave over the void, 55.7-61): half the strokes, dim, long gaps */
export function hatchCalmHi(col, seed = 1, dim = 0.62) {
  const c = sh(col, -dim), c2 = sh(col, -Math.min(0.9, dim + 0.18));
  return pixelCanvas(32, 32, (g, px) => {
    for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) {
      const d = (((x - y) % 32) + 32) % 32; if (d % 16) continue;
      const ln = d / 16, sg = Math.floor(((x + y) % 32) / 6), pres = hash(ln, sg, seed);
      if (pres < 0.3) continue; px(x, y, pres > 0.75 ? c : c2);
    }
  });
}

/** v4 ground depth: dirt rows get darker and stratified with depth (row 1 = just under the turf .. 3+ = deep), so the
 *  Act II ground reads as a solid mass with tonal structure instead of one flat field. Same soil, same 32 x 32 cell. */
export function dirtDeepHi(v = 0, depth = 1) {
  const r = mulberry32(v * 5 + 11 + depth * 17);
  const k = Math.min(3, depth) - 1;                                    // 0, 1, 2
  const base = ['#8a5428', '#7a4822', '#6a3d1c'][k], dark = ['#6e4220', '#5e381a', '#4e2e14'][k], peb = ['#a8703a', '#94622f', '#7e5428'][k];
  return pixelCanvas(32, 32, (g, px) => {
    px(0, 0, base, 32, 32); tooth(px, 0, 0, 32, 32, base, 41 + v + depth * 3, 0.08, 0.12);
    if (k > 0) { ditherRow(px, 0, 0, 32, ['#8a5428', '#7a4822'][k - 1]); ditherRow(px, 0, 2, 32, ['#8a5428', '#7a4822'][k - 1]); }   // dithered hand-over from the row above
    const sy = 9 + Math.floor(r() * 14);                                                                                              // one stratum line, wavy, broken
    for (let x = 0; x < 32; x++) { const yy = sy + Math.round(1.4 * Math.sin((x + v * 11 + depth * 7) * 0.35)); if (hash(x, depth, v + 5) < 0.6) { px(x, yy, dark); if (hash(x, yy, 9) < 0.3) px(x, yy + 1, dark); } }
    for (let i = 0; i < 4 + k; i++) { const x = Math.floor(r() * 27) + 1, y = 2 + Math.floor(r() * 26), w = 3 + (i % 3);      // pebbles / stones (bigger deeper)
      px(x, y, peb, w, 2 + (k > 1 && i % 2 ? 1 : 0)); px(x, y, sh(peb, 0.2), 2, 1); px(x + 1, y + 2 + (k > 1 && i % 2 ? 1 : 0), sh(dark, -0.2), w, 1); }
    for (let i = 0; i < 8; i++) { const x = Math.floor(r() * 29) + 1, y = 1 + Math.floor(r() * 29); px(x, y, dark, 1 + (i % 3), 1); }
  });
}

/** v4b: the fresh-front hatch (hatchHi(col, 1, seed)) thinned to `keep`, a whole stroke segment at a time (irregular, stroke-like),
 *  over `base` (a canvas, e.g. the calm wash) or over nothing */
export function hatchFadeHi(col, seed, keep, base) {
  const fr = hatchHi(col, 1, seed, 4), d = fr.getContext('2d').getImageData(0, 0, 32, 32).data;
  return pixelCanvas(32, 32, (g, px) => {
    if (base) g.drawImage(base, 0, 0);
    for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) {
      const i = (y * 32 + x) * 4; if (d[i + 3] < 128) continue;
      const dd = (((x - y) % 32) + 32) % 32, ln = Math.floor(dd / 8), sg = Math.floor((((x + y) % 32) + ln * 3) / 5);
      if (hash(ln, sg, seed + 77) >= keep) continue;
      px(x, y, hex(d[i], d[i + 1], d[i + 2]));
    }
  });
}
