// (walk_r11, 2026-11-25) HY-Motion text-to-motion clips (assets/mocap/hymo/hymo_rig.json, built by
// `node tools/motion/mocap_extract.mjs --src hymo` from fal-ai/hunyuan-motion FBX via tools/motion/fbx2glb.mjs), merged into an
// already-loaded motion library under their own names (hy_*). OPT-IN: ?walk=hymo... (render.js --walk); nothing imports this otherwise.
import { JOINTS, EXN } from './clips.js';
const ROW = JOINTS.length * 4 + 3 + 2 + 2;
export const WALK_R11 = (() => { try { return new URLSearchParams(globalThis.location?.search || '').get('walk'); } catch (e) { return null; } })();
/** fetch the HY clip set once and add its clips to lib.clips (new names only; existing clips are never touched) */
export async function addHymoClips(lib, url = '/assets/mocap/hymo/hymo_rig.json') {
  if (lib._hymo) return lib;
  const json = await (await fetch(url, { cache: 'no-store' })).json();
  for (const [name, c] of Object.entries(json.clips)) {
    if (lib.clips[name]) continue;
    const data = new Float32Array(c.frames.length * ROW); c.frames.forEach((r, i) => data.set(r, i * ROW));
    let exData = null; if (c.ex && c.ex.length === c.frames.length) { exData = new Float32Array(c.ex.length * EXN); c.ex.forEach((r, i) => exData.set(r, i * EXN)); }
    lib.clips[name] = { ...c, name, frames: undefined, ex: undefined, data, exData };
  }
  lib._hymo = true; console.log(`[engine] [walk r11] HY-Motion clips: ${Object.keys(json.clips).join(', ')}`);
  return lib;
}
