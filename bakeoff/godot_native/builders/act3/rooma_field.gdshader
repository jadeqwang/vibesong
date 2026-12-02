shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never;
// (rooma) engine src/scenes/act3/prebattle_props.js Field (the gate's force field): hex shimmer, scan, border, dissolve from the
// bottom up (uOpen), flash. Same maths as the engine fragment shader; UV = three's uv (PlaneGeometry, v up). MASK = colour-script
// mask pass (adds nothing).
uniform float uT = 0.0; uniform float uOpen = 0.0; uniform float uFlash = 0.0;
uniform vec3 uCol = vec3(0.1, 0.46, 1.0); uniform vec2 uSize = vec2(46.0, 84.0);
float h21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void fragment(){
  vec2 vUv = UV;
  vec2 p = vUv * uSize / 5.0; vec2 r = vec2(1.0, 1.732); vec2 h = r * 0.5;
  vec2 a = mod(p, r) - h, b = mod(p - h, r) - h; vec2 g = dot(a, a) < dot(b, b) ? a : b;
  float edge = smoothstep(0.36, 0.5, max(abs(g.x) * 0.866 + abs(g.y) * 0.5, abs(g.y)));
  vec2 cell = p - g; float n = h21(floor(cell * 3.0));
  float scan = 0.5 + 0.5 * sin(vUv.y * uSize.y * 0.9 - uT * 9.0);
  float border = 1.0 - smoothstep(0.0, 0.06, min(min(vUv.x, 1.0 - vUv.x), min(vUv.y, 1.0 - vUv.y)));
  float a0 = 0.10 + 0.55 * edge + 0.12 * scan + 0.7 * border + uFlash;
  float dis = vUv.y + 0.25 * n;
  float open = uOpen * 1.3; if (dis < open) discard;
  float rim = 1.0 - smoothstep(0.0, 0.08, dis - open);
#ifdef MASK
  ALBEDO = vec3(0.0);
#else
  ALBEDO = uCol * (a0 + 2.5 * rim * step(0.001, uOpen));
#endif
  ALPHA = 1.0;
}
