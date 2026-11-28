// (v7, 2026-11-28) glTF cast presets: ?gltf=<preset> = a base cast version + implied flags (checkpoints/v7.md).
// Each implied flag can still be overridden in the URL; the value 'none' switches it off (e.g. ?gltf=v7&carriage=none = v6 + fret hold + strap v2).
// Data only: a new preset is a new row. Plain versions (v1..v6) are not presets and behave exactly as before.
export const PRESETS = {
  v7: { base: 'v6', strap: 'v2', carriage: 'vB2', fret: 'hold' },   // Jade 2026-11-28: carriage vB2 + held A5 fret chord = default
};
const Q = (() => { try { return new URLSearchParams(globalThis.location?.search || ''); } catch (e) { return new URLSearchParams(''); } })();
/** the ?gltf= value as given (a preset name or a plain version) */
export const GLTF_RAW = Q.get('gltf');
const P = PRESETS[GLTF_RAW] || null;
/** the cast version the code paths key on (preset -> its base) */
export const GLTF_BASE = P ? P.base : GLTF_RAW;
/** URL flag k, else the preset's implied value, else null; 'none' -> null */
export function castParam(k) {
  const v = Q.get(k) ?? (P && P[k] !== undefined ? P[k] : null);
  return v === 'none' ? null : v;
}
