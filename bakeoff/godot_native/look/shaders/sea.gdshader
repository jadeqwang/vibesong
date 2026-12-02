shader_type spatial;
render_mode unshaded, cull_disabled, world_vertex_coords;
// engine src/env.js makeSea (default path + (k8) the K8SEA branch, on with g_k8_sky), engine units
#include "res://look/shaders/sky_common.gdshaderinc"
const float U = 44.375;
varying vec3 v_w;
void vertex(){ v_w = VERTEX * U; }
vec2 wave(vec2 p, vec2 d, float f, float a, float s){ float ph = dot(p,d)*f + g_time*s; return d * (a*f*cos(ph)); }
void fragment(){
  vec3 V = v_w - CAMERA_POSITION_WORLD * U; float dist = length(V); V /= dist;
  vec2 p = v_w.xz;
  float near = 1.0 / (1.0 + dist*0.0004);
  vec2 g = vec2(0.0);
  g += wave(p, normalize(vec2(1.0,0.3)), 0.010, 1.6, 0.8);
  g += wave(p, normalize(vec2(0.6,-1.0)), 0.019, 0.9, 1.2);
  g += wave(p, normalize(vec2(-0.8,0.5)), 0.041, 0.5, 1.8);
  g += wave(p, normalize(vec2(0.2,1.0)), 0.083, 0.28, 2.5) * near;
  vec2 q = p*0.02 + vec2(g_time*0.05, -g_time*0.03);
  g += (vec2(vnoise(q*3.1), vnoise(q*3.1+7.3)) - 0.5) * 0.18;
  g += (vec2(vnoise(q*9.7), vnoise(q*9.7+3.1)) - 0.5) * 0.30 * near;
  g += (vec2(vnoise(q*31.0), vnoise(q*31.0+5.7)) - 0.5) * 0.25 * near * near;
  vec3 N = normalize(vec3(-g.x, 1.0, -g.y));
  vec3 R = reflect(V, N); R.y = abs(R.y) + 0.003;
  float cosT = max(dot(-V, N), 0.0);
  float fr = 0.02 + 0.98 * pow(1.0 - cosT, 5.0);
  vec3 deep = vec3(0.004, 0.026, 0.075), shallow = vec3(0.008, 0.070, 0.095);
  vec3 body = mix(deep, shallow, pow(max(dot(N, g_sun_dir),0.0), 2.0) * 0.6) * (0.6 + 0.6*max(g_sun_dir.y,0.0)*4.0);
  float k8near = 1.0 - smoothstep(500.0, 3500.0, dist);   // (k8) env.js K8SEA
  if (g_k8_sky > 0.5) body = mix(body * 2.6 + vec3(0.030, 0.035, 0.060), vec3(0.011, 0.056, 0.078) + vec3(0.02, 0.08, 0.07) * pow(max(dot(N, g_sun_dir), 0.0), 2.0), k8near);
  vec3 col = mix(body, skyColor(R, false), fr);
  float far = clamp(dist / 6000.0, 0.0, 1.0);
  float spec = max(dot(R, g_sun_dir), 0.0);
  float lobe = pow(spec, mix(3000.0, 700.0, far)) * mix(90.0, 12.0, far);
  float sparkle = step(0.86, vnoise(p * 0.9 + g_time * 3.0)) * pow(spec, 500.0) * 40.0 * near;
  if (g_k8_sky > 0.5) { lobe = mix(min(lobe * 0.05, 1.5), min(lobe * 0.5, 9.0), k8near); sparkle *= mix(0.08, 0.6, k8near); }   // (k8)
  col += vec3(1.7, 1.05, 0.55) * (lobe + sparkle);
#ifdef MASK
  ALBEDO = vec3(0.0);
#else
  ALBEDO = col;
#endif
}
