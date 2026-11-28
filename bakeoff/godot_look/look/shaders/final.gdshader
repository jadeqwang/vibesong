shader_type canvas_item;
render_mode unshaded, blend_disabled;
// engine src/post.js finalMat (3D settings of this shot: tone ACES, no pixelate / outline / palette) + the v4 colour script
// (src/core/colorscript.js csGrade; mask = heroes + csTag from the mask pass) + vignette + grain. Output sRGB.
uniform sampler2D u_hdr : filter_nearest;
uniform sampler2D u_mask : filter_nearest;
uniform float uTone = 1.0; uniform float uExposure = 0.6; uniform float uFlatGain = 1.0;
uniform float uVignette = 0.38; uniform float uGrain = 0.016; uniform float uTime = 0.0;
uniform float uGrade = 1.0; uniform float uSat = 1.12; uniform float uContrast = 1.13; uniform float uK8Lift = 0.0;
uniform float uCsOn = 1.0; uniform float uCsSat = 0.3; uniform float uCsTintAmt = 0.75; uniform float uCsKeepAmt = 1.0; uniform vec3 uCsTint = vec3(1.0);
uniform float uCsProtL = 2.0; uniform float uCsProtSat = 0.8;
uniform sampler2D u_ui : filter_nearest;   // the engine's 2D overlay plate (tools/dump_ui.mjs): rgb premultiplied, a = coverage
uniform bool u_ui_on = false;
vec3 RRTAndODTFit(vec3 v){ vec3 a = v*(v+0.0245786)-0.000090537; vec3 b = v*(0.983729*v+0.4329510)+0.238081; return a/b; }
vec3 aces(vec3 color){
  const mat3 ACESInputMat = mat3(vec3(0.59719,0.07600,0.02840), vec3(0.35458,0.90834,0.13383), vec3(0.04823,0.01566,0.83777));
  const mat3 ACESOutputMat = mat3(vec3(1.60475,-0.10208,-0.00327), vec3(-0.53108,1.10813,-0.07276), vec3(-0.07367,-0.00605,1.07602));
  color *= uExposure / 0.6; color = ACESInputMat*color; color = RRTAndODTFit(color); color = ACESOutputMat*color; return clamp(color,0.0,1.0); }
vec3 toSRGB(vec3 c){ c = max(c, 0.0); return mix(c*12.92, 1.055*pow(c, vec3(1.0/2.4))-0.055, step(0.0031308, c)); }
float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)) + uTime*3.17) * 43758.5453); }
vec3 csGrade(vec3 c, float keep){
  float L = dot(c, vec3(0.2126, 0.7152, 0.0722));
  vec3 base = mix(vec3(L), L * uCsTint, uCsTintAmt);
  vec3 g = uCsSat <= 1.0 ? mix(base, c, uCsSat) : vec3(L) + (c - vec3(L)) * uCsSat;
  return max(mix(g, c, clamp(keep * uCsKeepAmt, 0.0, 1.0)), 0.0); }
void fragment(){
  vec2 uv = UV; vec2 frag = vec2(UV.x, 1.0 - UV.y) * vec2(960.0, 540.0);   // GL frag coords (y up) like the engine: same grain pattern
  vec3 hdr = texture(u_hdr, uv).rgb; if (any(isnan(hdr)) || any(isinf(hdr))) hdr = vec3(0.0);
  vec3 flatc = clamp(hdr * uFlatGain, 0.0, 1.0);
  vec3 lin = mix(flatc, aces(hdr), uTone);
  vec3 s = toSRGB(lin);
  float l = dot(s, vec3(0.299,0.587,0.114));
  vec3 g = mix(vec3(l), s, uSat);
  g = (g - 0.5) * uContrast + 0.5;
  g += uGrade * (vec3(0.035, 0.012, -0.03) * smoothstep(0.4, 1.0, l) + vec3(-0.02, 0.0, 0.03) * (1.0 - smoothstep(0.0, 0.4, l)));
  vec3 col = clamp(g, 0.0, 1.0);
  if (uCsOn > 0.5) {
    float hero = texture(u_mask, uv).r;
    float hl = dot(hdr, vec3(0.2126, 0.7152, 0.0722));
    float prot = smoothstep(uCsProtL, uCsProtL * 1.6, hl);
    float mx = max(col.r, max(col.g, col.b)), mn = min(col.r, min(col.g, col.b)); float hs = (mx - mn) / max(mx, 1e-4);
    if (uCsProtSat > 0.0) prot = max(prot, smoothstep(uCsProtSat, uCsProtSat + 0.15, hs) * smoothstep(0.2, 0.35, mx));
    col = csGrade(col, max(hero, prot));
  }
  vec2 vv = uv - 0.5; vv.x *= 960.0 / 540.0;
  col += uK8Lift * vec3(1.0, 1.08, 1.3) * (1.0 - col);
  col *= 1.0 - uVignette * smoothstep(0.35, 1.05, length(vv));
  col += (hash(frag) - 0.5) * uGrain;
  if (u_ui_on) { vec4 ui = texture(u_ui, uv); col = ui.rgb + col * (1.0 - ui.a); }   // drawn after the post chain, like make3D
  COLOR = vec4(col, 1.0);
}
