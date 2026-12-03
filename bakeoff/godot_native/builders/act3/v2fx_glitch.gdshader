shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque;
// (v2fx) engine src/scenes/act3/prebattle_props.js PB.glitch: the Act-I missing-texture checker (magenta / near-black cells of uCell
// world units) on the tree's own geometry, only inside a ragged vertical streak around uC (radius uR; narrow across, tall along the
// trunk), drawn over the tree (polygonOffset -2 / -4 -> a small depth pull toward the camera). World positions in ENGINE units
// (the native world root is scaled 1 / 44.375). MASK = colour-script mask pass: noAO (g .5), not hero.
uniform vec3 uC = vec3(0.0); uniform float uR = 0.0; uniform float uCell = 2.2;
const float U = 44.375;
varying vec3 vGW;
void vertex(){
  vGW = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz * U;
  POSITION = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
  POSITION.z += 0.00004 * POSITION.w;   // reverse-Z: toward the camera (polygonOffset)
}
void fragment(){
  vec3 dv = vGW - uC; float ragged = fract(sin(dot(floor(vGW / uCell), vec3(12.9898, 78.233, 37.719))) * 43758.5453);
  float m = length(vec2(length(dv.xz) / 0.5, dv.y / 1.6)) / max(uR, 1e-4);
  if (m > 0.7 + 0.45 * ragged) discard;
  vec3 q = floor(vGW / uCell); float ch = mod(q.x + q.y + q.z, 2.0);
#ifdef MASK
  ALBEDO = vec3(0.0, 0.5, 0.0);
#else
  ALBEDO = ch > 0.5 ? vec3(1.0, 0.0, 1.0) : vec3(0.02, 0.0, 0.03);
#endif
}
