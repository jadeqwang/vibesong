// Procedural pixel-art props, painted in code on the game-pixel grid (no generated images needed).
//   pencilCanvas({ kind:'graphite'|'rainbow', len })  vertical pencil, tip at the bottom.
//       CANON: yellow body; kind 'graphite' = PINK/ORANGE eraser cap + plain GRAPHITE core (FIXTURES, draws gray);
//              kind 'rainbow'  = BLUE eraser cap + RAINBOW multicolour core at the sharpened tip (FUNCTIONS, draws colour).
//   Pencil  (THREE.Group) anchored at the TIP: pencil.set({ x, y, angle (deg, 0 = pointing down), kind })
//   cartridgeCanvas(), consoleCanvas(), playSwitchCanvas(on), flowerCanvas(i), panelCanvas(w, h, style),
//   bubbleCanvas(w, h, tailX), bangCanvas(), iconCanvas(name), checkerCanvas(), crumbsFromStrip()
import * as THREE from 'three';
import { pixelCanvas, canvasTex, Quad } from './gfx.js';
import { PAL } from './palette.js';
import { textDens } from './text.js';
import { quietRandom } from './art2d.js';

const OUT = '#3a2a10';
export function pencilCanvas({ kind = 'graphite', len = 60 } = {}) {
  const W = 11, L = len;
  return pixelCanvas(W, L, (g, px) => {
    const cap = kind === 'rainbow' ? [PAL.capBlue, PAL.capBlueLo, '#9ec2ff'] : [PAL.capPink, PAL.capPinkLo, '#ffc0a0'];
    // outline silhouette first (1px), then fill
    const capH = 7, ferH = 5, coneH = 10, leadH = 4, bodyEnd = L - coneH - leadH;
    const row = (y, x0, x1, c) => px(x0, y, c, x1 - x0 + 1, 1);
    for (let y = 0; y < L; y++) {
      let x0 = 0, x1 = W - 1;
      if (y === 0) { x0 = 2; x1 = 8; }
      if (y >= bodyEnd) { const u = (y - bodyEnd) / (coneH + leadH); const half = Math.max(0.5, 5 * (1 - u)); x0 = Math.round(5 - half); x1 = Math.round(5 + half); }
      row(y, x0, x1, OUT);
    }
    for (let y = 1; y < capH; y++) { row(y, 1, 9, cap[0]); px(2, y, cap[2]); px(8, y, cap[1]); px(9, y, cap[1]); }
    row(1, 2, 8, cap[2]);
    for (let y = capH; y < capH + ferH; y++) { row(y, 1, 9, (y - capH) % 2 ? PAL.ferruleLo : PAL.ferrule); px(2, y, '#eef0f4'); }
    for (let y = capH + ferH; y < bodyEnd; y++) { row(y, 1, 9, PAL.pencilBody); row(y, 1, 2, PAL.pencilBodyHi); row(y, 7, 9, PAL.pencilBodyLo); px(5, y, PAL.pencilBodyLo); }
    for (let y = bodyEnd; y < L - leadH; y++) {
      const u = (y - bodyEnd) / (coneH + leadH); const half = Math.max(0.5, 5 * (1 - u)); const a = Math.round(5 - half) + 1, b = Math.round(5 + half) - 1;
      if (b >= a) { row(y, a, b, PAL.wood); px(b, y, PAL.woodLo); if (b - 1 > a) px(b - 1, y, PAL.woodLo); }
      if (y === bodyEnd) for (let x = 1; x <= 9; x += 2) px(x, y, PAL.pencilBodyLo); // scalloped paint edge
    }
    for (let y = L - leadH; y < L; y++) {
      const u = (y - bodyEnd) / (coneH + leadH); const half = Math.max(0.5, 5 * (1 - u)); const a = Math.round(5 - half), b = Math.round(5 + half);
      for (let x = a; x <= b; x++) px(x, y, kind === 'rainbow' ? PAL.rainbow[((x + y * 2) % 12 + 12) % 12] : (x === a ? PAL.g2 : PAL.g0));
    }
    if (kind === 'rainbow') { px(4, L - leadH - 1, PAL.rainbow[0]); px(5, L - leadH - 1, PAL.rainbow[4]); px(6, L - leadH - 1, PAL.rainbow[8]); }
  });
}

/** A pencil you can point anywhere; anchored at the tip. angle in degrees: 0 = tip down, +ve rotates CCW. */
export class Pencil extends THREE.Group {
  constructor({ kind = 'graphite', len = 60 } = {}) {
    super();
    this.kinds = {};
    for (const k of ['graphite', 'rainbow']) {
      const cv = pencilCanvas({ kind: k, len }); const q = new Quad(canvasTex(cv), cv.width, cv.height, { anchor: [5, 0] });
      if (textDens() > 1) quietRandom(() => q.material.setMap(canvasTex(pencilCanvasHi({ kind: k, len }))));   // half1_v3: 2x art under --art2d pl (same footprint: 11 x len units)
      q.place(0, 0, false); q.visible = k === kind; this.add(q); this.kinds[k] = q;
    }
    this.frustumCulled = false;
  }
  set({ x = this.position.x, y = this.position.y, angle = 0, kind, visible = true } = {}) {
    if (kind) for (const [k, q] of Object.entries(this.kinds)) q.visible = k === kind;
    this.visible = visible; this.position.set(x, y, 0); this.rotation.z = (angle * Math.PI) / 180; return this;
  }
}

export function cartridgeCanvas() {
  return pixelCanvas(34, 38, (g, px) => {
    px(0, 0, OUT, 34, 38);
    px(1, 1, '#b9b9c4', 32, 36); px(1, 1, '#d6d6de', 32, 2); px(31, 1, '#8c8c98', 2, 36);
    for (let x = 4; x < 30; x += 3) px(x, 3, '#9a9aa8', 1, 4);          // grip ridges
    px(4, 9, OUT, 26, 22); px(5, 10, PAL.paperHi, 24, 20);              // label
    for (let i = 0; i < 12; i++) px(5 + 2 * i, 10, PAL.rainbow[i], 2, 3);
    // mini 一笔一画 glyph marks (2-px strokes) on the label
    px(7, 18, PAL.ink, 4, 1); px(13, 15, PAL.ink, 1, 6); px(12, 17, PAL.ink, 4, 1); px(12, 20, PAL.ink, 4, 1);
    px(18, 18, PAL.ink, 4, 1); px(23, 15, PAL.ink, 4, 1); px(23, 16, PAL.ink, 1, 6); px(26, 16, PAL.ink, 1, 6); px(23, 21, PAL.ink, 4, 1); px(24, 18, PAL.ink, 2, 1);
    px(6, 24, PAL.g1, 22, 1); px(6, 26, PAL.g2, 16, 1);
    px(3, 33, '#7a7a86', 28, 3); for (let x = 5; x < 29; x += 2) px(x, 34, '#e0c060', 1, 2); // contacts
  });
}
export function consoleCanvas(on = false) {
  return pixelCanvas(80, 34, (g, px) => {
    px(2, 6, OUT, 76, 28); px(3, 7, '#c9c9d2', 74, 26); px(3, 7, '#e2e2ea', 74, 2); px(3, 30, '#9a9aa6', 74, 3);
    px(18, 2, OUT, 44, 8); px(19, 3, '#a8a8b4', 42, 6); px(22, 5, '#2a2a33', 36, 3);   // cartridge slot
    px(8, 14, '#7c5cff', 18, 3); px(8, 18, '#9a9aa6', 18, 2);                          // brand stripe
    px(56, 14, OUT, 8, 8); px(57, 15, '#9a9aa6', 6, 6); px(68, 14, OUT, 8, 8); px(69, 15, '#9a9aa6', 6, 6);
    px(10, 23, OUT, 5, 4); px(11, 24, on ? '#ff3a3a' : '#5a2a2a', 3, 2); if (on) px(11, 24, '#ffb0b0', 1, 1);
  });
}
export function playSwitchCanvas(on = false) {
  return pixelCanvas(44, 52, (g, px) => {
    // pedestal
    px(6, 34, OUT, 32, 18); px(7, 35, '#8a8a94', 30, 16); px(7, 35, '#a6a6b0', 30, 2); px(33, 35, '#6a6a74', 4, 16);
    // round button: red rim, green face
    const cx = 22, cy = 20, R = 18;
    for (let y = 0; y < 40; y++) for (let x = 0; x < 44; x++) {
      const d = Math.hypot(x + 0.5 - cx, y + 0.5 - cy);
      if (d < R + 1) px(x, y, OUT);
      if (d < R) px(x, y, d > R - 4 ? (y < cy ? '#ff5a5a' : '#c42a3a') : on ? (y < cy - 4 ? '#8cffb0' : '#3ad06a') : (y < cy - 4 ? '#5ad07a' : '#2a9a50'));
    }
    // play triangle
    for (let y = -8; y <= 8; y++) { const w = Math.round((8 - Math.abs(y)) * 1.2); px(cx - 5, cy + y, on ? '#ffffff' : '#1e6a3a', w + 1, 1); }
  });
}
export const FLOWER_COLORS = [PAL.rainbow[0], PAL.rainbow[2], PAL.rainbow[3], PAL.rainbow[8], PAL.rainbow[10], PAL.rainbow[11], '#ffffff'];
export function flowerCanvas(i = 0, stem = 4) {
  const c = FLOWER_COLORS[i % FLOWER_COLORS.length];
  return pixelCanvas(5, 4 + stem, (g, px) => {
    px(1, 0, c); px(3, 0, c); px(0, 1, c); px(4, 1, c); px(1, 2, c); px(3, 2, c); px(2, 1, PAL.yellow); px(2, 0, c); px(2, 2, c);
    for (let y = 3; y < 3 + stem; y++) px(2, y, '#3f8a3a'); px(3, 4, '#5cb04a');
  });
}
/** UI frame styles: 'hud' (slate bevel), 'gold' (navy + gold riveted), 'sub' (dark box), 'dialog' (navy + white), 'paper' */
export function panelCanvas(w, h, style = 'gold') {
  return pixelCanvas(w, h, (g, px) => {
    if (style === 'sub') { px(0, 0, '#0d1022', w, h); px(1, 0, '#0d1022', w - 2, 1); g.clearRect(0, 0, 1, 1); g.clearRect(w - 1, 0, 1, 1); g.clearRect(0, h - 1, 1, 1); g.clearRect(w - 1, h - 1, 1, 1); return; }
    if (style === 'hud') {
      px(0, 0, PAL.slateLo, w, h); px(1, 1, PAL.slate, w - 2, h - 2); px(1, 1, PAL.slateHi, w - 2, 1); px(1, 1, PAL.slateHi, 1, h - 2);
      px(1, h - 2, '#1a1c28', w - 2, 1); px(w - 2, 1, '#1a1c28', 1, h - 2);
      for (let y = 3; y < h - 3; y += 2) for (let x = 3 + (y % 4 ? 1 : 0); x < w - 3; x += 4) px(x, y, '#34394d');
      return;
    }
    if (style === 'well') { px(0, 0, '#11131d', w, h); px(1, 1, '#1d2030', w - 2, h - 2); px(1, h - 2, '#3a3f55', w - 2, 1); px(w - 2, 1, '#3a3f55', 1, h - 2); return; }
    if (style === 'dialog') { px(0, 0, PAL.white, w, h); px(1, 1, PAL.navy0, w - 2, h - 2); px(2, 2, PAL.navy2, w - 4, h - 4); px(3, 3, PAL.navy1, w - 6, h - 6); return; }
    if (style === 'paper') { px(0, 0, PAL.ink, w, h); px(1, 1, PAL.paperHi, w - 2, h - 2); return; }
    // gold
    px(0, 0, '#2a1c08', w, h); px(1, 1, PAL.goldLo, w - 2, h - 2); px(2, 2, PAL.gold, w - 4, h - 4); px(3, 3, PAL.goldLo, w - 6, h - 6);
    px(4, 4, PAL.navy0, w - 8, h - 8); px(5, 5, PAL.navy1, w - 10, h - 10);
    for (const [x, y] of [[2, 2], [w - 4, 2], [2, h - 4], [w - 4, h - 4]]) { px(x, y, PAL.goldHi, 2, 2); }
  });
}
/** speech bubble (white, ink outline) with a tail at tailX on the bottom edge */
export function bubbleCanvas(w, h, tailX = 8) {
  return pixelCanvas(w, h + 5, (g, px) => {
    px(1, 0, PAL.ink, w - 2, h); px(0, 1, PAL.ink, w, h - 2); px(2, 1, PAL.white, w - 4, h - 2); px(1, 2, PAL.white, w - 2, h - 4);
    for (let i = 0; i < 5; i++) { px(tailX - 1 + i, h - 1 + i, PAL.ink, 4 - i > 0 ? 4 - i : 1, 1); if (3 - i > 0) px(tailX + i, h - 1 + i, PAL.white, Math.max(1, 2 - i), 1); }
  });
}
export function bangCanvas() {
  if (textDens() > 1) return bangCanvasHi();   // half1_v3: 2x art for first-half stages under --art2d pl (callers size their quad 9 x 14 units themselves)
  return pixelCanvas(9, 14, (g, px) => {
    px(1, 0, PAL.ink, 7, 12); px(0, 1, PAL.ink, 9, 10); px(1, 1, PAL.white, 7, 10); px(3, 12, PAL.ink, 3, 2); px(4, 11, PAL.white, 1, 1);
    px(3, 2, PAL.red, 3, 5); px(4, 7, PAL.red, 1, 1); px(3, 8, PAL.red, 3, 2);
  });
}
export function checkerCanvas(cell = 4) {
  return pixelCanvas(cell * 2, cell * 2, (g, px) => { px(0, 0, PAL.missingA, cell, cell); px(cell, cell, PAL.missingA, cell, cell); px(cell, 0, PAL.missingB, cell, cell); px(0, cell, PAL.missingB, cell, cell); });
}
/** 14x14 item icons for HUD slots / select cards */
export function iconCanvas(name) {
  return pixelCanvas(14, 14, (g, px) => {
    if (name === 'pencil_graphite' || name === 'pencil_rainbow') {
      const cap = name === 'pencil_rainbow' ? PAL.capBlue : PAL.capPink;
      for (let i = 0; i < 10; i++) { px(2 + i, 11 - i, OUT, 2, 2); }
      for (let i = 1; i < 8; i++) px(2 + i, 11 - i, PAL.pencilBody);
      px(9, 3, PAL.ferrule); px(10, 2, cap); px(11, 1, cap); px(10, 1, cap);
      px(2, 11, name === 'pencil_rainbow' ? PAL.rainbow[0] : PAL.g0); px(3, 10, PAL.wood); px(1, 12, name === 'pencil_rainbow' ? PAL.rainbow[8] : PAL.g1);
      return;
    }
    if (name === 'guitar') {
      for (let i = 0; i < 7; i++) px(6 + i, 6 - i, '#6b4a2a', 1, 1);   // neck
      px(11, 0, '#3a2a1a', 2, 2);
      px(1, 7, OUT, 7, 6); px(2, 6, OUT, 5, 1); px(2, 8, '#d8b07a', 5, 4); px(3, 7, '#d8b07a', 3, 1); px(3, 9, '#f4f0e6', 3, 2); px(4, 10, OUT, 1, 1);
      return;
    }
    if (name === 'hat') {
      px(2, 6, OUT, 10, 6); px(1, 9, OUT, 12, 3); px(3, 6, '#d9b98a', 8, 4); px(2, 9, '#c9a46e', 10, 2); px(3, 7, '#ecd2a8', 4, 1); px(6, 5, OUT, 2, 1);
      return;
    }
    if (name === 'q') { px(4, 2, PAL.white, 6, 2); px(9, 4, PAL.white, 2, 3); px(6, 7, PAL.white, 3, 2); px(6, 11, PAL.white, 2, 2); return; }
  });
}
export function texOf(cv) { return canvasTex(cv); }

// ------------------------------------------------------------------ half1_v3 (core): 2x-density UI art for `--art2d pl`
// Same footprints / inner layout as the 1x versions above (w, h are still game px; the canvas is 2w x 2h texels, drawn at
// 0.5 units per texel), with what the 640x360 grid allows: rounded corners, half-unit bevels, a second tone in every band.
const ring = (px, i, W, H, tl, br = tl) => { px(i, i, tl, W - 2 * i, 1); px(i, i, tl, 1, H - 2 * i); px(i, H - 1 - i, br, W - 2 * i, 1); px(W - 1 - i, i, br, 1, H - 2 * i); };
const roundCorners = (g, W, H, r = 1) => { for (let k = 0; k < r; k++) for (let j = 0; j < r - k; j++) { g.clearRect(k, j, 1, 1); g.clearRect(W - 1 - k, j, 1, 1); g.clearRect(k, H - 1 - j, 1, 1); g.clearRect(W - 1 - k, H - 1 - j, 1, 1); } };
export function panelCanvasHi(w, h, style = 'gold') {
  const W = w * 2, H = h * 2;
  return pixelCanvas(W, H, (g, px) => {
    if (style === 'dialog') {
      px(0, 0, PAL.white, W, H); ring(px, 1, W, H, PAL.white, '#b9c0da');                    // white frame, shaded lower-right inner edge
      px(2, 2, '#05060d', W - 4, H - 4); ring(px, 3, W, H, PAL.navy0);                         // dark keyline
      px(4, 4, PAL.navy2, W - 8, H - 8); ring(px, 4, W, H, PAL.navy3, PAL.navy2); ring(px, 5, W, H, PAL.navy2, '#1b2145');   // bevel: lit top-left
      px(6, 6, PAL.navy1, W - 12, H - 12);
      for (let x = 6; x < W - 6; x += 2) px(x + (1 & (x >> 1)), 6, '#1b2145');                 // one stippled row under the bevel
      roundCorners(g, W, H, 2); px(2, 2, PAL.white); px(W - 3, 2, PAL.white); px(2, H - 3, '#b9c0da'); px(W - 3, H - 3, '#b9c0da');
      return;
    }
    if (style === 'gold') {
      px(0, 0, '#2a1c08', W, H); px(2, 2, PAL.goldLo, W - 4, H - 4); ring(px, 2, W, H, '#d9a436', '#8f6520'); ring(px, 3, W, H, PAL.goldHi, PAL.goldLo);
      px(4, 4, PAL.gold, W - 8, H - 8); ring(px, 5, W, H, PAL.gold, '#dba935');
      px(6, 6, PAL.goldLo, W - 12, H - 12); ring(px, 7, W, H, '#7a5518', '#d9a436');
      px(8, 8, PAL.navy0, W - 16, H - 16); ring(px, 9, W, H, '#080a16', PAL.navy2);
      px(10, 10, PAL.navy1, W - 20, H - 20); for (let x = 10; x < W - 10; x += 2) px(x + (1 & (x >> 1)), 10, '#1b2145');
      for (const [x, y] of [[4, 4], [W - 8, 4], [4, H - 8], [W - 8, H - 8]]) { px(x + 1, y, PAL.goldHi, 2, 1); px(x, y + 1, PAL.goldHi, 4, 2); px(x + 1, y + 3, '#d9a436', 2, 1); px(x + 1, y + 1, '#ffffff'); px(x + 3, y + 2, '#b8862a'); px(x + 2, y + 3, '#8f6520'); }
      roundCorners(g, W, H, 2);
      return;
    }
    if (style === 'well') {
      px(0, 0, '#0b0c13', W, H); ring(px, 1, W, H, '#11131d'); px(2, 2, '#1d2030', W - 4, H - 4); ring(px, 2, W, H, '#171925', '#2a2e42');
      px(2, H - 4, '#2a2e42', W - 4, 1); px(2, H - 3, '#3a3f55', W - 4, 1); px(W - 4, 2, '#2a2e42', 1, H - 4); px(W - 3, 2, '#3a3f55', 1, H - 4);
      roundCorners(g, W, H, 1);
      return;
    }
    if (style === 'paper') { px(0, 0, PAL.ink, W, H); px(2, 2, PAL.paperHi, W - 4, H - 4); ring(px, 1, W, H, '#3a3a44'); ring(px, 2, W, H, '#fffaf0', PAL.paperLo); roundCorners(g, W, H, 2); return; }
    g.drawImage(panelCanvas(w, h, style), 0, 0, W, H); if (style !== 'hud') roundCorners(g, W, H, 1);
  });
}
/** the lyric box: PAL.subBox with rounded corners and a one-texel lit top edge (drawn with the Subtitle's translucency) */
export function subBoxCanvasHi(w, h) {
  const W = Math.max(8, Math.round(w * 2)), H = Math.max(8, Math.round(h * 2));
  return pixelCanvas(W, H, (g, px) => { px(0, 0, PAL.subBox, W, H); px(3, 1, '#2a3160', W - 6, 1); px(1, 3, '#1a1f3e', 1, H - 6); px(W - 2, 3, '#05060d', 1, H - 6); px(3, H - 2, '#05060d', W - 6, 1); roundCorners(g, W, H, 3); });
}
/** speech bubble at 2x: same footprint as bubbleCanvas(w, h, tailX) (canvas 2w x 2(h + 5)); a one-texel ink line, rounded, shaded underside */
export function bubbleCanvasHi(w, h, tailX = 8) {
  const W = w * 2, H = h * 2;
  return pixelCanvas(W, H + 10, (g, px) => {
    px(0, 0, PAL.ink, W, H); px(2, 2, PAL.white, W - 4, H - 4); px(2, H - 4, '#d9d6cc', W - 4, 2); px(W - 4, 2, '#e9e6dc', 2, H - 4);
    for (const [cx, cy, sx, sy] of [[0, 0, 1, 1], [W - 1, 0, -1, 1], [0, H - 1, 1, -1], [W - 1, H - 1, -1, -1]]) {
      const c = (i, j, col) => { if (col) px(cx + i * sx, cy + j * sy, col); else g.clearRect(cx + i * sx, cy + j * sy, 1, 1); };
      c(0, 0); c(1, 0); c(0, 1); c(2, 0); c(0, 2); c(1, 1); c(3, 0); c(0, 3); c(2, 1, PAL.ink); c(1, 2, PAL.ink); c(3, 1, PAL.ink); c(1, 3, PAL.ink); c(2, 2, PAL.ink); c(4, 2, PAL.ink); c(2, 4, PAL.ink); c(3, 2, PAL.ink); c(2, 3, PAL.ink); c(3, 3, PAL.ink);
    }
    const tx = tailX * 2;
    for (let i = 0; i < 10; i++) { const wI = Math.max(2, 9 - i); px(tx - 2 + i, H - 2 + i, PAL.ink, wI, 1); if (wI > 4) px(tx + i, H - 2 + i, i < 2 ? '#d9d6cc' : PAL.white, wI - 4, 1); }
  });
}
/** "!" alert bubble at 2x (bangCanvas footprint 9 x 14 game px -> 18 x 28 texels) */
export function bangCanvasHi() {
  return pixelCanvas(18, 28, (g, px) => {
    px(2, 0, PAL.ink, 14, 24); px(0, 2, PAL.ink, 18, 20); px(1, 1, PAL.ink, 16, 22); px(2, 2, PAL.white, 14, 20); px(3, 1 + 1, PAL.white, 12, 1);
    px(2, 20, '#d9d6cc', 14, 2); px(14, 3, '#e9e6dc', 2, 17);
    px(6, 24, PAL.ink, 6, 2); px(7, 26, PAL.ink, 4, 1); px(8, 27, PAL.ink, 2, 1); px(8, 22, PAL.white, 2, 3); px(7, 22, PAL.white, 4, 1);
    px(6, 4, PAL.red, 6, 10); px(7, 14, PAL.red, 4, 1); px(7, 3, PAL.red, 4, 1); px(6, 4, '#ff7a8a', 2, 8); px(10, 6, PAL.redLo, 2, 8);
    px(7, 16, PAL.red, 4, 4); px(6, 17, PAL.red, 6, 2); px(7, 16, '#ff7a8a', 2, 1); px(10, 18, PAL.redLo, 2, 2);
  });
}

/** the pencil cursor at 2x (22 x 2 len texels for the 11 x len footprint of pencilCanvas): hex-barrel facets, a ridged ferrule, a rounded
 *  cap, scalloped paint over a shaded wood cone. CANON as above: graphite = PINK/ORANGE cap + graphite lead; rainbow = BLUE cap + rainbow lead. */
export function pencilCanvasHi({ kind = 'graphite', len = 60 } = {}) {
  const W = 22, L = len * 2;
  return pixelCanvas(W, L, (g, px) => {
    const cap = kind === 'rainbow' ? [PAL.capBlue, PAL.capBlueLo, '#9ec2ff', '#c8dcff', '#2247a8'] : [PAL.capPink, PAL.capPinkLo, '#ffc0a0', '#ffdcc8', '#b24a2a'];
    const capH = 14, ferH = 10, coneH = 20, leadH = 8, bodyEnd = L - coneH - leadH;
    const row = (y, x0, x1, c) => { if (x1 >= x0) px(x0, y, c, x1 - x0 + 1, 1); };
    const span = (y) => { if (y < 3) { const i = [4, 2, 1][y]; return [i, W - 1 - i]; } if (y < bodyEnd) return [0, W - 1];
      const u = (y - bodyEnd + 0.5) / (coneH + leadH), half = Math.max(1, 11 * (1 - u)); return [Math.round(11 - half), Math.round(11 + half) - 1]; };
    for (let y = 0; y < L; y++) { const [a, b] = span(y); row(y, a, b, OUT); }
    // eraser cap
    for (let y = 1; y < capH; y++) { const [a, b] = span(y); row(y, a + 1, b - 1, cap[0]); row(y, a + 1, a + 3, cap[2]); row(y, b - 5, b - 1, cap[1]); px(b - 1, y, cap[4]); if (y > 2) px(a + 2, y, cap[3]); }
    row(1, 6, 13, cap[3]); row(2, 4, 12, cap[2]); row(capH - 1, 1, 20, cap[4]);
    // ferrule: ridges every 2 rows
    for (let y = capH; y < capH + ferH; y++) { const k = (y - capH) % 4; row(y, 1, 20, k < 2 ? PAL.ferrule : PAL.ferruleLo); row(y, 2, 4, k < 2 ? '#f4f5f8' : '#c8c8d0'); row(y, 16, 20, k < 2 ? PAL.ferruleLo : '#6e6e78'); if (k === 3) row(y, 1, 20, '#7c7c86'); }
    row(capH + ferH - 1, 1, 20, '#5a5a64');
    // barrel: three facets
    for (let y = capH + ferH; y < bodyEnd; y++) {
      row(y, 1, 20, PAL.pencilBody); px(1, y, '#f7d048'); row(y, 2, 5, PAL.pencilBodyHi); px(3, y, '#fff3c0'); px(6, y, '#f7d048'); px(7, y, '#d9a920');
      px(14, y, '#e0ad22'); px(15, y, PAL.pencilBodyLo); row(y, 16, 20, PAL.pencilBodyLo); px(19, y, '#b3861a'); px(20, y, '#a97c12');
    }
    row(capH + ferH, 1, 20, '#b3861a');
    // wood cone (shaded right), then the paint's scalloped edge over it
    for (let y = bodyEnd; y < L - leadH; y++) { const [a, b] = span(y); const w = b - a - 1; row(y, a + 1, b - 1, PAL.wood); row(y, a + 1, a + Math.max(1, Math.round(w * 0.18)), '#f6d8a8'); row(y, b - Math.max(1, Math.round(w * 0.3)), b - 1, PAL.woodLo); if ((y - bodyEnd) % 5 === 3 && w > 6) px(a + Math.round(w * 0.45), y, '#d9ac74', 1, 1); }
    for (const [x0, x1, c, c2] of [[1, 6, PAL.pencilBodyHi, '#f7d048'], [8, 14, PAL.pencilBody, '#e0ad22'], [16, 20, PAL.pencilBodyLo, '#a97c12']])
      for (let j = 0; j < 4; j++) { const y = bodyEnd + j, [a, b] = span(y), i = [0, 0, 1, 2][j]; row(y, Math.max(a + 1, x0 + i), Math.min(b - 1, x1 - i), j === 3 ? c2 : c); }
    // lead
    for (let y = L - leadH; y < L; y++) { const [a, b] = span(y);
      for (let x = a; x <= b; x++) px(x, y, kind === 'rainbow' ? PAL.rainbow[(((x >> 1) + (y >> 1) * 2) % 12 + 12) % 12] : (x === a ? PAL.g2 : x === a + 1 && b - a > 2 ? PAL.g1 : PAL.g0)); }
    if (kind === 'rainbow') { const y = L - leadH - 1, [a, b] = span(y); for (let x = a + 1; x < b; x++) px(x, y, PAL.rainbow[((x - a) * 2) % 12]); }
  });
}
