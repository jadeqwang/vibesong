// art2d: the 2D half's art source (engine/checkpoints/art2d_pl.md). OPT-IN: ?art2d=pl in the page URL (render.js --art2d pl)
// or globalThis.ART2D = 'pl'. Default 'old' = the sprites.json strips on the 320x180 grid, nothing below is used.
//
// 'pl': Stage2Ds of show entries that start before ART2D_END run at DENS x pixel density (same world units; the pixel grid is
// 640x360), and the three heroes are drawn from the PixelLab frames (assets/sprites/pixellab/, ~84 px tall) at 1 / DENS world
// units per texel: the same world footprint as the old ~41 px strips. Old strip name -> PixelLab frames: BUILTIN below, overridden /
// extended by assets/sprites/pixellab/anim_manifest.json. A strip with no PixelLab frames falls back to the old strip and is
// recorded (report(): printed by render.js at the end of a render).
import { imageTex, canvasTex, loadImage, Quad } from './gfx.js';
import { scale2x } from '../voxel.js';

const ART2D_RAW = (() => { try { const q = new URLSearchParams(globalThis.location?.search || '').get('art2d'); if (q) return q.replace(/ /g, '+'); } catch (e) { /* no location */ }
  return String(globalThis.ART2D || 'old'); })();
const OPTS = ART2D_RAW.split('+');
export const ART2D = OPTS[0] === 'pl' ? 'pl' : 'old';
export const ART2D_PL = ART2D === 'pl';
/** sub-options after '+' (e.g. pl+tiles2); see engine/checkpoints/art2d_pl.md */
export const art2dOpt = (name) => ART2D_PL && OPTS.includes(name);
/** jade_trans (engine/checkpoints/jade_trans.md): pixel Jade's sing -> stand in-between strips. OPT-IN: ?jadetrans=v1|v1b (render.js --jadetrans v1);
 *  needs --art2d pl. null = off (nothing extra is loaded: defaults stay bit-identical) */
export const JADETRANS = (() => { let v = null; try { v = new URLSearchParams(globalThis.location?.search || '').get('jadetrans'); } catch (e) { /* no location */ }
  v = v || globalThis.JADETRANS || null; return ART2D_PL && (v === 'v1' || v === 'v1b') ? v : null; })();
/** the 2D half ends where act3.turn hands to act3.drop; entries starting at / after this keep the old grid and art */
export const ART2D_END = 86.385;
/** pixel density of the 2D half under 'pl' (fine pixels per world unit) */
export const DENS = 2;
/** density for a show entry (1 unless the flag is on and the entry belongs to the 2D half) */
export const densFor = (entry) => (ART2D_PL && entry && entry.t0 < ART2D_END - 1e-6 ? DENS : 1);

const HERO = /^(jade|max|charlie|eraser)_/, NOT_HERO = /_prop_|_hat_boomerang$|^eraser_(chase|loom|redeemed)$/;   // tracked strips: the heroes + the Eraser (its 1x strips are unused)
export const isHeroStrip = (n) => HERO.test(n) && !NOT_HERO.test(n);

// ------------------------------------------------------------------ built-in map (what exists on disk today)
const F = { max: 'max_v2', charlie: 'charlie_v3' };
const anim = (hero, old_strip, a, dir, frames, fps, extra = {}) => ({ hero, old_strip, dir, pixellab_anim: a, src: `${F[hero]}/Idle/animations/${a}/${dir}`, frames, fps, loop: true, ...extra });
const BUILTIN = [
  // idle: old strips are 2 frames @ 3 fps (0.67 s); PixelLab idles are 4 frames -> 6 fps; scenes that pick old frame 0 / 1 get 0 / 2
  // (Jade: no built-ins. Her base is Jade v4, entirely from anim_manifest.json; jade_v2a is retired.)
  ...['max', 'charlie'].flatMap((h) => ['east', 'west'].map((d) => anim(h, h + '_idle', 'idle', d, 4, 6, { frame_map: [0, 2] }))),
  ...['max'].flatMap((h) => ['east', 'west'].map((d) => anim(h, h + '_run', 'run', d, 6, 12))),
  ...['east', 'west'].map((d) => anim('charlie', 'charlie_run', 'run_v3', d, 6, 12)),       // run_v3 = the pick (120 px canvas); template run / run_pmm are rejects
  anim('max', 'max_back', 'idle', 'north', 4, 6, { frame_map: [0, 2] }), anim('charlie', 'charlie_back', 'idle', 'north', 4, 6, { frame_map: [0, 2] }),
  anim('max', 'max_back_run', 'run', 'north', 6, 12), anim('charlie', 'charlie_back_run', 'run_v3', 'north', 6, 12),
];

// ------------------------------------------------------------------ fallback / usage log
const LOG = { used: new Map(), fell: new Map(), warn: [] };
const bump = (m, k, where) => { const e = m.get(k) || { n: 0, where: new Set() }; e.n++; if (where) e.where.add(where); m.set(k, e); };
/** a hero strip was drawn from PixelLab frames */
export function noteUse(strip, where) { bump(LOG.used, strip, where); }
/** a hero strip was asked for under 'pl' and drawn from the OLD strip */
export function noteFallback(strip, where) { if (ART2D_PL && isHeroStrip(strip)) bump(LOG.fell, strip, where); }
export function report() {
  const f = (m) => [...m.entries()].sort((a, b) => a[0] < b[0] ? -1 : 1).map(([k, e]) => ({ strip: k, draws: e.n, where: [...e.where].sort().join(',') }));
  return { art2d: ART2D, pixellab: f(LOG.used), fallbacks: f(LOG.fell), warnings: LOG.warn.slice() };
}
if (ART2D_PL) globalThis.__ART2D_REPORT = report;

// ------------------------------------------------------------------ loader
/** run fn with a private Math.random: three.js draws object uuids from Math.random, which main.js seeds ONCE for determinism (GTAO
 *  noise etc. are generated from the same stream later). Objects created only under the flag must not advance that stream, or the
 *  3D half's noise patterns shift. */
let prs = 0x1234567;
export function quietRandom(fn) {
  const keep = Math.random; Math.random = () => { prs = (Math.imul(prs, 1664525) + 1013904223) >>> 0; return prs / 4294967296; };
  try { return fn(); } finally { Math.random = keep; }
}
const stripOf = (imgs, entry) => quietRandom(() => stripOf_(imgs, entry));
function stripOf_(imgs, entry) {
  // imgs: one image per frame, or (entry.strip) ONE horizontal strip image holding entry.frames frames
  const one = !!entry.strip, N = one ? Math.max(1, (entry.frames | 0) || Math.round(imgs[0].width / (entry.frame_w || imgs[0].height))) : imgs.length;
  const w = one ? Math.round(imgs[0].width / N) : imgs[0].width, h = imgs[0].height;
  if (!one && imgs.some((i) => i.width !== w || i.height !== h)) throw new Error('frames differ in size');
  if (one && w * N !== imgs[0].width) throw new Error(`strip width ${imgs[0].width} is not ${N} equal frames`);
  const cv = document.createElement('canvas'); cv.width = w * N; cv.height = h;
  const g = cv.getContext('2d', { willReadFrequently: true }); g.imageSmoothingEnabled = false;
  if (one) g.drawImage(imgs[0], 0, 0); else imgs.forEach((im, i) => g.drawImage(im, i * w, 0));
  // hard alpha (the Quad shader discards < 0.5; PixelLab frames carry a few soft edge texels) + the feet row
  const id = g.getImageData(0, 0, cv.width, h), d = id.data; let bottom = -1;
  for (let y = 0; y < h; y++) for (let x = 0; x < cv.width; x++) { const i = (y * cv.width + x) * 4 + 3; if (d[i] >= 128) { d[i] = 255; if (y > bottom) bottom = y; } else d[i] = 0; }
  g.putImageData(id, 0, 0);
  const a = Array.isArray(entry.anchor) ? entry.anchor : [Math.floor(w / 2), bottom < 0 ? h - 1 : bottom];
  // per-frame opaque bbox [x0, y0, x1, y1] (inclusive texels) for consumers that must keep a frame inside a world limit (the Eraser's rub edge)
  const bb = [...Array(N)].map((_, f) => { let x0 = w, y0 = h, x1 = -1, y1 = -1; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (d[(y * cv.width + f * w + x) * 4 + 3]) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } return [x0, y0, x1, y1]; });
  return { img: cv, tex: imageTex(cv), w, h, n: N, ax: a[0], ay: a[1], data: id, bb };
}
async function loadEntry(base, e) {
  const files = e.strip ? [e.strip] : e.files ? e.files : [...Array(e.frames | 0)].map((_, i) => `${e.src}/frame_${String(i).padStart(3, '0')}.png`);
  if (!files.length) throw new Error('no frames (give "frames" with "src", or "files")');
  const imgs = await Promise.all(files.map((f) => loadImage(base + f + '?v=' + (e.v || 0)).catch(() => { throw new Error('cannot load ' + f); })));
  return stripOf(imgs, e);
}

export class PixelLabLib {
  constructor() { this.map = new Map(); }
  /** PixelLab record for an old strip name, or null: { k, n, fps, loop, map, east: { img, tex, w, h, n, ax, ay, data }, west | null } */
  get(name) { return this.map.get(name) || null; }
  has(name) { return this.map.has(name); }
  /** frame index for an explicit old-strip frame */
  frame(q, f) { f = Math.floor(f); if (q.map) { const m = q.map.length; f = q.map[((f % m) + m) % m]; } return ((f % q.n) + q.n) % q.n; }
  /** frame index for a time, the strip's own fps / loop */
  frameAt(q, t) { const k = Math.floor(Math.max(0, t) * q.fps + 1e-6); return q.loop ? k % q.n : Math.min(q.n - 1, k); }
  /** manifest attach point `key` of frame f in TEXELS (top-left origin), or null. `attach` = one object for every frame, or an array per frame */
  attach(q, key, f = 0) { const p = this.attachRaw(q, key, f); return p && typeof p[0] === 'number' && p.length >= 2 ? p : null; }
  /** raw value of `key` for frame f. Accepted shapes: attach = { key: [x, y] } | { key: [[x, y] per frame] } | [ { key: [x, y] } per frame ]; a value may also be a PAIR [[x, y], [x, y]] (boots, hands) */
  attachRaw(q, key, f = 0) { const a = q.attach; if (!a) return null; const o = Array.isArray(a) ? a[((f % a.length) + a.length) % a.length] : a; let p = o && o[key]; if (!Array.isArray(p) || !p.length) return null;
    const pairKey = key === 'boots' || key === 'hands';
    const perFrame = Array.isArray(p[0]) && (Array.isArray(p[0][0]) || !pairKey);   // a list of points (or of pairs) = one per frame
    if (perFrame) p = p[((f % p.length) + p.length) % p.length]; return Array.isArray(p) ? p : null; }
  /** a pair-valued attach (boots / hands: [[lx, ly], [rx, ry]]) as two WORLD offsets from the anchor, or null */
  attachPairWorld(q, key, f = 0) { const p = this.attachRaw(q, key, f); if (!p || !Array.isArray(p[0]) || p.length < 2) return null; return p.slice(0, 2).map(([x, y]) => [(x - q.east.ax) * q.k, (q.east.ay - y) * q.k]); }
  /** the same point as a WORLD offset from the anchor (x right, y up), or null */
  attachWorld(q, key, f = 0) { const p = this.attach(q, key, f); return p ? [(p[0] - q.east.ax) * q.k, (q.east.ay - p[1]) * q.k] : null; }
  /** one frame of a record as its own canvas (texel resolution) */
  frameCanvas(q, f = 0, west = false) { const d = west && q.west ? q.west : q.east; f = ((f % d.n) + d.n) % d.n; const cv = document.createElement('canvas'); cv.width = d.w; cv.height = d.h;
    const g = cv.getContext('2d', { willReadFrequently: true }); g.imageSmoothingEnabled = false; g.drawImage(d.img, f * d.w, 0, d.w, d.h, 0, 0, d.w, d.h); return cv; }
}

// the Eraser at 2x (assets/sprites/pixellab/eraser_trial/sprites_hi.json, sprites.json format): <key> -> the strip name the engine asks for
const ERASER_HI = { eraser_chase_hi: 'eraser_chase_x2', eraser_blink_hi: 'eraser_blink_x2', eraser_skid_hi: 'eraser_skid_x2', eraser_peer_hi: 'eraser_peer_x2', eraser_smear_hi: 'eraser_smear_x2',
  eraser_redeemed_hi: 'eraser_redeemed_x2', eraser_loom_hi: 'eraser_loom_x2', eraser_leap_hi: 'eraser_leap', eraser_crumbs_hi: 'eraser_crumbs', eraser_sparkle_hi: 'eraser_sparkle' };
// hi-res hero props + effects (assets/sprites/pixellab/props_hi/props_manifest.json): strips at exactly 2x the old frame / old crop,
// registered under the old strip name (props) or their fx_* name (effects; mapped from the hero strip in FX_HI below)
async function propEntries(base) {
  try { const r = await fetch(base + 'props_hi/props_manifest.json', { cache: 'no-store' }); if (!r.ok) return []; const j = await r.json();
    return (j.props || []).filter((p) => p && p.file && (p.old_strip || p.name)).map((p) => ({ hero: 'prop', old_strip: p.old_strip || p.name, dir: 'east', strip: 'props_hi/' + p.file, frames: p.frames, frame_w: p.frame_w,
      anchor: p.anchor, fps: p.fps, loop: p.loop, old_frames: p.old_frames, v: p.v || 0 })); }
  catch (e) { LOG.warn.push('props_hi/props_manifest.json: ' + e.message); return []; }
}
const FX_HI = { max_power_chord: 'fx_max_power_chord_flash', max_sustain: 'fx_max_sustain_arcs', jade_sing: 'fx_jade_sing_notes', jade_draw_rainbow: 'fx_jade_draw_rainbow',
  jade_draw_graphite: 'fx_jade_draw_graphite', charlie_hat_pull: 'fx_charlie_hat_pull_cap', charlie_parachute_carry: 'charlie_prop_parachute', charlie_hat_trampoline: 'fx_charlie_hat_pull_cap' };   // (the same cap on the ground; a dedicated fx_charlie_hat_trampoline_cap would need its own entry here)
/** a prop / effect drawn from old art under 'pl' (reported with the hero fallbacks) or from its hi-res strip */
export function noteProp(name, hi, where) { if (!ART2D_PL) return; bump(hi ? LOG.used : LOG.fell, name, where); }
/** hi-res texture for an old prop strip (same frame count, frames exactly 2x: the consumer keeps its world size, anchor and uv rects), or null = old texture */
export function propTex(lib, name, where = 'prop') {
  if (!lib || !lib.pl) return null; const q = lib.pl.get(name), old = lib.meta[name];
  const ok = q && (!old || (q.n === old.frames && q.east.w === old.frame_w * 2 && q.east.h === old.frame_h * 2));
  if (q && !ok) LOG.warn.push(`prop ${name}: hi strip is not 2x the old frames (old art kept)`);
  noteProp(name, !!ok, where); return ok ? q.east.tex : null;
}
/** hi-res prop record (east: { img, w, h, n, ax, ay } in texels, k) or null, logged like propTex */
export function propRec(lib, name, where = 'prop') { if (!lib || !lib.pl) return null; const q = lib.pl.get(name); noteProp(name, !!q, where); return q; }
async function eraserEntries(base) {
  // the pick = eraser_trial/v2/ (same filenames + its own sprites_hi.json); eraser_trial/ (v1) only if v2 is absent
  try { let dir = 'eraser_trial/v2/', r = await fetch(base + dir + 'sprites_hi.json', { cache: 'no-store' }); if (!r.ok) { dir = 'eraser_trial/'; r = await fetch(base + dir + 'sprites_hi.json', { cache: 'no-store' }); } if (!r.ok) return []; const j = await r.json(); const m = j.sprites || j;
    return Object.entries(m).filter(([k, v]) => ERASER_HI[k] && v && v.file).map(([k, v]) => ({ hero: 'eraser', old_strip: ERASER_HI[k], dir: 'east', strip: dir + v.file, frames: v.frames, frame_w: v.frame_w,
      anchor: v.anchor, fps: v.fps, loop: v.loop, skid_offset: v.skid_offset, attach: v.attach, v: v.colors || 0 })); }
  catch (e) { LOG.warn.push('eraser_trial/sprites_hi.json: ' + e.message); return []; }
}

/** load the PixelLab hero frames (BUILTIN + anim_manifest.json); never throws: a bad entry is a warning + old-strip fallback */
export async function loadPixelLab(lib, base = '/sprites/pixellab/') {
  const pl = new PixelLabLib(); pl.lib = lib;
  let extra = [];
  try { const r = await fetch(base + 'anim_manifest.json', { cache: 'no-store' }); if (r.ok) { const j = await r.json(); extra = Array.isArray(j) ? j : (j.entries || []); } }
  catch (e) { LOG.warn.push('anim_manifest.json: ' + e.message); }
  // DEV: ?art2d_manifest=<url> (render.js --art2d-manifest): one more manifest layered on top (synthetic entries for testing a path before the art exists)
  try { const u = new URLSearchParams(globalThis.location?.search || '').get('art2d_manifest'); if (u) { const j = await (await fetch(u, { cache: 'no-store' })).json(); extra = [...extra.filter((e) => !(Array.isArray(j) ? j : j.entries).some((s) => s.old_strip === (e && e.old_strip))), ...(Array.isArray(j) ? j : j.entries)]; LOG.warn.push('DEV manifest layered: ' + u); } }
  catch (e) { LOG.warn.push('art2d_manifest: ' + e.message); }
  if (JADETRANS) { try { const r = await fetch(base + 'jade_trans_manifest.json', { cache: 'no-store' }); if (r.ok) extra = [...extra, ...((await r.json()).entries || [])]; } catch (e) { LOG.warn.push('jade_trans_manifest.json: ' + e.message); } }
  const by = new Map();   // old_strip|dir -> entry. Layers: BUILTIN < eraser_trial/sprites_hi.json < anim_manifest.json; a later layer that names a strip replaces ALL earlier entries of that strip (so a manifest east is never paired with a built-in west)
  for (const layer of [BUILTIN, await eraserEntries(base), await propEntries(base), extra]) {
    const ok = layer.filter((e) => { if (e && e.old_strip && e.dir && (e.src || e.files || e.strip)) return true; if (e && !e._doc) LOG.warn.push('manifest entry skipped (needs old_strip, dir, src|files|strip): ' + JSON.stringify(e).slice(0, 120)); return false; });
    const names = new Set(ok.map((e) => e.old_strip)); for (const k of [...by.keys()]) if (names.has(k.split('|')[0])) by.delete(k);
    for (const e of ok) by.set(e.old_strip + '|' + e.dir, e);
  }
  const groups = new Map();
  for (const e of by.values()) { const g = groups.get(e.old_strip) || {}; g[e.dir] = e; groups.set(e.old_strip, g); }
  await Promise.all([...groups.entries()].map(async ([name, g]) => {
    const prim = g.east || g.north || g.south || Object.values(g).find((e) => e.dir !== 'west'); if (!prim) { LOG.warn.push(name + ': only a west entry (need east / north / south as the primary)'); return; }
    try {
      const east = await loadEntry(base, prim);
      let west = null; if (g.west && prim !== g.west) { try { west = await loadEntry(base, g.west); } catch (e) { LOG.warn.push(`${name} west: ${e.message} (mirroring east)`); } }
      const old = lib.meta[name] || {};
      const k = prim.scale > 0 ? +prim.scale : 1 / DENS;
      pl.map.set(name, { name, owner: pl, k, n: east.n, fps: prim.fps ?? old.fps ?? 8, loop: prim.loop ?? old.loop ?? true, map: Array.isArray(prim.frame_map) ? prim.frame_map : null, attach: prim.attach || null, east, west: west && west.n === east.n ? west : null, entry: prim });
      if (west && west.n !== east.n) LOG.warn.push(`${name}: west has ${west.n} frames, east ${east.n} (mirroring east)`);
    } catch (e) { LOG.warn.push(`${name}: ${e.message} (old strip)`); }
  }));
  console.log(`[engine] art2d=pl: ${pl.map.size} PixelLab strips (${[...pl.map.keys()].sort().join(' ')})` + (LOG.warn.length ? ` warnings: ${LOG.warn.join('; ')}` : ''));
  return pl;
}

// ------------------------------------------------------------------ set art (tiles_trial winners): floor columns + props
const SET = '/sprites/pixellab/tiles_trial/';
/** deterministic variant pick for a column index (so cracks don't repeat every 3 columns) */
export const colVariant = (col, n = 3) => { let h = Math.imul((col | 0) ^ 0x9e3779b9, 0x85ebca6b); h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16; return (h >>> 0) % n; };
/** Act I floor columns (candM_mix: 32 texels per 16-unit cell): { 60: [img, img, img], 84: [...], 90: [...] } keyed by WORLD height, or null */
export async function loadFloorHi(heights = [60, 84, 90]) {
  if (!ART2D_PL) return null;
  try { const out = {}; for (const F of heights) out[F] = await Promise.all([0, 1, 2].map((v) => loadImage(`${SET}candM_mix/floor${F * DENS}_${v}.png`))); return out; }
  catch (e) { LOG.warn.push('floor tiles (candM_mix) not loaded: procedural floor'); return null; }
}
/** 64 px props as records { tex, w, h (world units), anchor: [ax, ay] bottom-up world units, bottom-centre of the drawn pixels }; missing ones are skipped */
export async function loadProps(dir, names) {
  const out = {}; if (!ART2D_PL) return out;
  await Promise.all(names.map(async (n) => { try {
    const img = await loadImage(`${SET}${dir}/${n}.png`); const cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0); const id = g.getImageData(0, 0, cv.width, cv.height), d = id.data;
    let x0 = cv.width, x1 = -1, y1 = -1;
    for (let y = 0; y < cv.height; y++) for (let x = 0; x < cv.width; x++) { const i = (y * cv.width + x) * 4 + 3; if (d[i] >= 128) { d[i] = 255; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y > y1) y1 = y; } else d[i] = 0; }
    g.putImageData(id, 0, 0);
    out[n] = quietRandom(() => ({ tex: imageTex(cv), w: cv.width / DENS, h: cv.height / DENS, anchor: [Math.round((x0 + x1 + 1) / 2) / DENS, (cv.height - 1 - y1) / DENS] }));
  } catch (e) { LOG.warn.push(`prop ${dir}/${n} not loaded`); } }));
  return out;
}

// ------------------------------------------------------------------ Act II void dressing (assets/sprites/pixellab/void_objects/manifest.json)
// { "objects": { "<id>": { "file": "x.png", "frames": 1, "fps": 2, "anchor": [x, y] | null, "scale": 0.5 } },
//   "placements": [ { "object": "<id>", "x": -384, "y": null, "from": null, "to": null, "drift": [ax, ay, period_s], "parallax": 1 } ] }
// file = one PNG or a horizontal strip of `frames` equal frames; anchor = texel (top-left origin), default = bottom-centre of frame 0's
// opaque pixels. Placement: x = world x of the anchor; y null = standing on the ground top, a number = floating at that world y;
// from / to = song seconds (from null: a grounded object appears when the ground under it exists, a floating one is there from the start);
// drift = slow sinusoidal bob in world units; parallax < 1 = further back (scrolls slower). Returns null when there is no manifest.
/** The approved placement (assets/sprites/pixellab/void_objects/placement.md, coordinator 2026-11-24), used unless the folder ships
 *  `placements` / placement.json. Fields beyond the basic schema: screen [gx, gy] = top-left on the 640x360 grid of the shot at `from`
 *  (the piece is then pinned to the camera AT `from` and scrolls with `parallax`); vel [vx, vy] world units / s from `from`;
 *  bob = units of beat bob; fade [t0, t1] = dither out. Nothing after 67.78 s, nothing right of x = -150. */
const VOID_DEFAULT = [
  { object: 'terrain_slab3', from: 41.0, to: 44.6, screen: [508, 20], parallax: 0.5, vel: [-1.06, -1.06], drift: [0, 0.5, 4] },     // #1 the last Act I slabs, hanging over the edge they jumped from
  { object: 'terrain_column', from: 41.0, to: 44.6, screen: [14, 258], parallax: 0.5, vel: [0, -3] },                                // #2 a column that came off the map with them
  { object: 'terrain_bits_b', from: 41.0, to: 44.6, screen: [296, 22], parallax: 0.25 },                                             // #3 far debris
  { object: 'terrain_slab_missing', from: 44.9, to: 45.9, x: -834, y: 150 },   // (to 45.9, not 47.0: the prompt box frame arrives over this corner at ~46.0)                                                         // #4 a chunk whose middle tile never loaded ...
  { object: 'spinner', from: 44.9, to: 45.9, x: -834, y: 186 },                                                                      //    ... still spinning
  { object: 'terrain_ghost', from: 44.9, to: 45.9, x: -565, y: 172, fade: [45.5, 45.9], lift: 0.3 },   // very faint art: lifted 30 % toward white so it survives the grey grade                                            // #5 the last trace of Act I
  { object: 'bug_side', from: 46.4, to: 47.0, x: -655, y: 60, vel: [91.7, 0] },   // (lane moved 65 units left: at -590..-535 it ran entirely behind Max's TAB page)                                                      // #6 the only bug: scuttles off right
  { object: 'rubber_duck', from: 47.0, to: 55.9, x: -616, y: 60, bob: 0.5 },                                                         // #7 who they ask ("what is it that I need?")
  { object: 'brace_open_giant', from: 61.3, to: 62.9, x: -860, y: 136 },                                                             // #8 the block they opened and haven't closed
  { object: 'todo_sign', from: 63.9, to: 66.1, x: -300, y: 60 },                                                                     // option (approved): the sign is there first, Jade's ground lands under it
];
export async function loadVoidObjects(base = '/sprites/pixellab/void_objects/') {
  if (!ART2D_PL) return null;
  try { const u = new URLSearchParams(globalThis.location?.search || '').get('art2d_void'); if (u) base = u; } catch (e) { /* no location */ }   // DEV: --art2d-void <base url/>
  let man; try { const r = await fetch(base + 'manifest.json', { cache: 'no-store' }); if (!r.ok) return null; man = await r.json(); } catch (e) { LOG.warn.push('void_objects/manifest.json: ' + e.message); return null; }
  const objects = {};
  // objects: { id: {...} } or the art agent's list [{ name, file, strip (animated: the strip file), frames, fps, layer }]
  const olist = Array.isArray(man.objects) ? man.objects.map((o) => [o.name, o]) : Object.entries(man.objects || {});
  // placements: manifest.placements, else placement.json beside it, else the engine's sparse default set (VOID_DEFAULT)
  let places = man.placements;
  if (!places) { try { const r = await fetch(base + 'placement.json', { cache: 'no-store' }); if (r.ok) { const j = await r.json(); places = Array.isArray(j) ? j : j.placements; } } catch (e) { /* default */ } }
  if (!places) places = VOID_DEFAULT;
  const need = new Set(places.map((p) => p && p.object));
  await Promise.all(olist.filter(([id]) => need.has(id)).map(async ([id, o]) => { try {
    const img = await loadImage(base + (o.frames > 1 && o.strip ? o.strip : o.file)); const n = Math.max(1, o.frames | 0), w = Math.round(img.width / n), h = img.height; if (w * n !== img.width) throw new Error('strip width is not frames x frame_w');
    const cv = document.createElement('canvas'); cv.width = img.width; cv.height = h; const g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0);
    const id2 = g.getImageData(0, 0, cv.width, h), d = id2.data; let x0 = w, x1 = -1, y1 = -1;
    for (let y = 0; y < h; y++) for (let x = 0; x < cv.width; x++) { const i = (y * cv.width + x) * 4 + 3; if (d[i] >= 128) { d[i] = 255; if (x < w) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y > y1) y1 = y; } } else d[i] = 0; }
    g.putImageData(id2, 0, 0); const k = o.scale > 0 ? +o.scale : 1 / DENS; const a = Array.isArray(o.anchor) ? o.anchor : [Math.round((x0 + x1 + 1) / 2), y1 < 0 ? h - 1 : y1];
    objects[id] = quietRandom(() => ({ tex: imageTex(cv), n, fps: o.fps || 0, w: w * k, h: h * k, anchor: [a[0] * k, (h - 1 - a[1]) * k], layer: o.layer || 'back' }));
  } catch (e) { LOG.warn.push(`void object ${id}: ${e.message}`); } }));
  const placements = places.filter((p) => { if (!p || !objects[p.object] || (typeof p.x !== 'number' && !Array.isArray(p.screen))) { LOG.warn.push('void placement skipped: ' + JSON.stringify(p).slice(0, 80)); return false; } return true; });
  return { objects, placements };
}

// ------------------------------------------------------------------ engine-drawn effects the old strips had BAKED IN
// The PixelLab frames carry no rainbow / graphite line / muzzle flash / sound arcs / music notes, and charlie_parachute_carry has no
// canopy. Each is cut out of the OLD strip (Scale2x'd to the fine grid) and drawn as a second quad registered to the new frame:
// `at` = the manifest attach point the old point `old` (old-strip px) lands on; no `at` = registered feet-to-feet (anchor to anchor).
const FX = {
  max_power_chord: { from: 'max_power_chord', crop: [33, 0, 64, 44], frames: [null, 1], at: 'muzzle', old: [34, 27] },      // muzzle flash on the blast frame
  max_sustain: { from: 'max_sustain', key: (r, g, b) => b > 170 && g > 130 && r < 110, frames: [0, 1] },                       // cyan sound arcs
  jade_sing: { from: 'jade_sing', crop: [43, 0, 56, 22], frames: [0, 1] },                                                      // orange notes
  jade_draw_rainbow: { from: 'jade_draw_rainbow', crop: [41, 0, 72, 26], frames: [0], at: 'pencil_tip', old: [40, 11] },
  jade_draw_graphite: { from: 'jade_draw_graphite', crop: [47, 14, 72, 22], frames: [0], at: 'pencil_tip', old: [46, 18] },
  charlie_hat_pull: { from: 'charlie_hat_pull', crop: [18, 33, 40, 44], frames: [0, 1, 2] },                                                  // the cap on the ground he pulls caps out of
  charlie_hat_trampoline: { from: 'charlie_hat_trampoline', crop: [24, 30, 44, 44], frames: [0, 1] },                                          // the cap flipped on the ground at his hands
  charlie_parachute_carry: { from: 'charlie_prop_parachute', frames: 'cycle', at: 'hands', dy: -3 },                             // the hat canopy above his fists (old point = the prop's anchor)
};
PixelLabLib.prototype.fx = function (name) {
  const spec = FX[name]; if (!spec) return null; this._fx ||= new Map(); if (this._fx.has(name)) return this._fx.get(name);
  let rec = null;
  const hq = this.get(FX_HI[name]);   // the hi-res strip: frame i = old frame old_frames[i]; anchor = the registration point in its own texels
  if (hq) { const d = hq.east; rec = { spec, tex: d.tex, n: d.n, w: d.w / 2, h: d.h / 2, anchor: [d.ax / 2, (d.h - 1 - d.ay) / 2], oldFrames: hq.entry.old_frames || null }; noteProp('fx:' + name, true, 'fx'); this._fx.set(name, rec); return rec; }
  noteProp('fx:' + name, false, 'fx');
  try { const sp = this.lib.get(spec.from); rec = quietRandom(() => {
    const cv = document.createElement('canvas'); cv.width = sp.w * sp.n; cv.height = sp.h; const g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(sp.img, 0, 0);
    const out = document.createElement('canvas'); out.width = cv.width * 2; out.height = cv.height * 2; const og = out.getContext('2d');
    for (let f = 0; f < sp.n; f++) { const id = g.getImageData(f * sp.w, 0, sp.w, sp.h), d = id.data;
      for (let y = 0; y < sp.h; y++) for (let x = 0; x < sp.w; x++) { const i = (y * sp.w + x) * 4; let keep = d[i + 3] >= 128;
        if (keep && spec.crop) keep = x >= spec.crop[0] && y >= spec.crop[1] && x < spec.crop[2] && y < spec.crop[3];
        if (keep && spec.key) keep = spec.key(d[i], d[i + 1], d[i + 2]);
        d[i + 3] = keep ? 255 : 0; }
      const up = scale2x(d, sp.w, sp.h); og.putImageData(new ImageData(new Uint8ClampedArray(up.data), up.w, up.h), f * sp.w * 2, 0); }
    const old = spec.old || sp.meta.anchor;
    return { spec, tex: canvasTex(out), n: sp.n, w: sp.w, h: sp.h, anchor: [old[0], sp.h - 1 - old[1]] }; }); }
  catch (e) { LOG.warn.push(`fx ${name}: ${e.message}`); }
  this._fx.set(name, rec); return rec;
};
/** frame index INTO THE EFFECT'S OWN STRIP for hero frame f, or null = no effect on that frame */
PixelLabLib.prototype.fxFrame = function (fx, f) {
  if (fx.spec.frames === 'cycle') return ((f % fx.n) + fx.n) % fx.n;
  const of = fx.spec.frames[f]; if (of == null) return null; if (!fx.oldFrames) return of;
  const i = fx.oldFrames.indexOf(of); return i >= 0 ? i : Math.min(Math.max(0, f | 0), fx.n - 1);
};
/** world offset (from the host anchor, unmirrored) of an effect for frame f, or null when its attach point is missing */
PixelLabLib.prototype.fxOffset = function (q, fx, f) { const at = fx.spec.at;
  if (at === 'hands') { const p = this.attachPairWorld(q, 'hands', f); return p ? [(p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2] : [0, q.east.ay * q.k * 0.85]; }
  return at ? this.attachWorld(q, at, f) : [0, 0]; };
/** one effect frame as voxel-source pixels (Actor.voxel frameMesh format; fine grid, anchor = the effect's registration point) */
PixelLabLib.prototype.fxPixels = function (fx, of, distToEdge) {
  const cv = fx.tex.image, W = fx.w * 2, H = fx.h * 2, d = (fx._data ||= cv.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, cv.width, cv.height));
  const px = new Uint8ClampedArray(W * H * 4); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = (y * d.width + of * W + x) * 4, o = (y * W + x) * 4; px[o] = d.data[i]; px[o + 1] = d.data[i + 1]; px[o + 2] = d.data[i + 2]; px[o + 3] = d.data[i + 3]; }
  const mask = new Uint8Array(W * H); for (let i = 0; i < W * H; i++) mask[i] = px[i * 4 + 3] >= 128 ? 1 : 0;
  return { W, H, mask, px, dist: distToEdge(mask, W, H), ax: fx.anchor[0] * 2, ay: (fx.h - 1 - fx.anchor[1]) * 2 + 1 };
};
/** show / hide the baked-effect quad of `host` (an Actor or PoseQuad showing PixelLab strip `name`, frame f, feet / anchor at world x, y) */
PixelLabLib.prototype.fxShow = function (host, name, f, flip, x, y, on = true) {
  const fx = on && host.parent ? this.fx(name) : null, q = name && this.get(name);
  let of = null; if (fx && q) of = this.fxFrame(fx, f);
  if (of == null) { if (host._fxQ) host._fxQ.visible = false; return; }
  if (!host._fxHook) { host._fxHook = true; let v = host.visible;   // hiding the host hides its effect
    Object.defineProperty(host, 'visible', { get: () => v, set: (nv) => { v = nv; if (!nv && host._fxQ) host._fxQ.visible = false; }, configurable: true }); }
  const Q = host._fxQ ||= quietRandom(() => { const m = new Quad(null, 1, 1); m.userData.cs = 1; m.frustumCulled = false; return m; });
  if (Q.parent !== host.parent) host.parent.add(Q); Q.renderOrder = host.renderOrder + 0.01;
  if (Q.material.uniforms.map.value !== fx.tex) Q.material.setMap(fx.tex);
  Q.setRect(of / fx.n, 0, 1 / fx.n, 1); Q.w = fx.w; Q.h = fx.h; Q.anchor = fx.anchor;
  const off = this.fxOffset(q, fx, f); if (!off) { Q.visible = false; return; }
  Q.setFlip(!!flip); Q.place(x + (flip ? -off[0] : off[0]), y + off[1] + (fx.spec.dy || 0)); Q.visible = true;
};
