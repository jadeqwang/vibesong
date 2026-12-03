shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never;
// (a2) engine src/scenes/act3/world/k08b.js sunbeam: additive open cone, fresnel core pow(|N.V|, 2.2), faded at both ends along uv.y,
// streaked across uv.x. Same maths as the engine fragment shader. MASK = colour-script mask pass (adds nothing).
uniform vec3 uCol = vec3(1.0, 0.9, 0.76); uniform float uAmt = 0.0;
float h(float x){ return fract(sin(x * 91.7) * 43758.5); }
void fragment(){
  float f = abs(dot(normalize(NORMAL), normalize(VIEW))); float core = pow(f, 2.2);
  float along = smoothstep(0.0, 0.25, UV.y) * (1.0 - smoothstep(0.82, 1.0, UV.y));
  float st = 0.7 + 0.3 * sin(UV.x * 37.7 + 3.0 * h(floor(UV.x * 12.0))) * sin(UV.x * 11.3 + 1.7);
#ifdef MASK
  ALBEDO = vec3(0.0);
#else
  ALBEDO = uCol * uAmt * core * along * st;
#endif
  ALPHA = 1.0;
}
