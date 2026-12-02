shader_type spatial;
render_mode unshaded, cull_back;
// (rooma) engine src/scenes/act3/carved_slab.js FLOOR_VS / FLOOR_FS: the FUNCTIONS grooves' unlit HDR rainbow (red -> violet across
// the word, pencil grain, brighter stroke cores, uGlow = the left-to-right sweep front). The engine writes alpha 0.5 = exempt from
// the colour script (H11): MASK pass writes the keep-canon-colour mask like csTag objects.
uniform float uGlow = 1.0; uniform float uGain = 1.8; uniform float uSDR = 6.0;
uniform vec2 uHX; uniform vec2 uWH; uniform sampler2D uSD : filter_linear, repeat_disable;
varying vec3 vLP;
vec3 hue(float h){ return clamp(abs(fract(h + vec3(0.0, 2.0/3.0, 1.0/3.0)) * 6.0 - 3.0) - 1.0, 0.0, 1.0); }
float h21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void vertex(){ vLP = VERTEX; }
void fragment(){
#ifdef MASK
  ALBEDO = vec3(1.0, 1.0, 0.0);
#else
  float hx = clamp((vLP.x - uHX.x) / (uHX.y - uHX.x), 0.0, 1.0);
  vec3 c = hue(hx * 0.8);
  c *= 0.84 + 0.16 * h21(floor(vLP.xy * vec2(2.2, 0.6)));
  float sd = (texture(uSD, vec2(vLP.x / uWH.x + 0.5, vLP.y / uWH.y)).r - 0.5) * 2.0 * uSDR;
  c *= 0.62 + 0.5 * smoothstep(0.0, 1.8, -sd);
  float on = 1.0 - smoothstep(uGlow * 1.15 - 0.15, uGlow * 1.15 - 0.1, hx);
  ALBEDO = mix(vec3(0.05, 0.05, 0.06), c * uGain, on);
#endif
}
