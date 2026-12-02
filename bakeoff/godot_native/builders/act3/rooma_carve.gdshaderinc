// (rooma) engine src/scenes/act3/carved_slab.js CARVE_COMMON (M3) for Godot: the carved FIXTURES / FUNCTIONS stone's albedo /
// normal / roughness / metalness / raking-key / rainbow-spill model. Wired: world.gdshaderinc #ifdef CARVE (native_main _set_k8, --carve 1 default).
// The native objects rooma_carve_fixtures / rooma_carve_functions carry the uniform values in mat.carveU (texture uniforms = Tex
// names: uCvSD = rooma_carve_sd_<word> (data, linear, clamp), uCvHatch = rooma_hatch (sRGB, repeat)).
// Integration (engine order: MeshStandard color -> patchPaint -> carveAlbedo; then roughness / metalness / normal overrides; the key
// light + rainbow spill are ADDED to the outgoing light):
//   #define CARVE + #include "res://builders/act3/rooma_carve.gdshaderinc"  (after world.gdshaderinc's uniforms)
//   vertex():   vLP / vLN / vTx / vTy / vTz written inline (see below)
//   fragment(): after the paint:  dc = carveAlbedo(dc, gNL, gKeyVis, gEmit, gRough, gMetal) (out params: Godot has no mutable globals);
//               ROUGHNESS = gRough; METALLIC = gMetal; NORMAL = cv_normal(gNL);  EMISSION += dc * u_cv_key_col * u_cv_key * max(dot(gNL, u_cv_key_dir), 0.0) * gKeyVis + gEmit;
// (three: the key term is outgoingLight += ..., i.e. after tone-mapping-free lighting, before fog; EMISSION is the closest Godot slot.)
uniform sampler2D u_cv_sd : filter_linear, repeat_disable;
uniform sampler2D u_cv_hatch : source_color, filter_linear_mipmap, repeat_enable;
uniform vec2 u_cv_wh; uniform vec2 u_cv_hx;
uniform float u_cv_backk = 1.0; uniform float u_cv_depth = 4.5; uniform float u_cv_bev = 1.3; uniform float u_cv_key = 1.5;
uniform float u_cv_glow = 1.0; uniform float u_cv_gain = 1.8; uniform float u_cv_rain = 0.0; uniform float u_cv_vox = 1.2;
uniform float u_cv_sdr = 6.0; uniform float u_cv_hatchk = 0.55;
uniform vec3 u_cv_key_dir = vec3(-0.6227, 0.5223, 0.5826); uniform vec3 u_cv_key_col = vec3(1.0, 0.7605, 0.5520);
varying vec3 vLP; varying vec3 vLN; varying vec3 vTx; varying vec3 vTy; varying vec3 vTz;
// vertex(): Godot only lets vertex() itself write varyings, so world.gdshaderinc inlines this (CARVE):
//   vLP = VERTEX; vLN = NORMAL; vTx / vTy / vTz = normalize(MODELVIEW_MATRIX * local x / y / z axes)
vec3 cv_normal(vec3 gNL){ return normalize(gNL.x * vTx + gNL.y * vTy + gNL.z * vTz); }
float cH(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float cN(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(cH(i), cH(i + vec2(1.0, 0.0)), f.x), mix(cH(i + vec2(0.0, 1.0)), cH(i + vec2(1.0, 1.0)), f.x), f.y); }
vec2 cUV(vec2 p){ return vec2(p.x / u_cv_wh.x + 0.5, p.y / u_cv_wh.y); }
float cSD(vec2 p){ return (texture(u_cv_sd, cUV(p)).r - 0.5) * 2.0 * u_cv_sdr; }
float cOut(vec2 p){ return 1.0 - texture(u_cv_sd, cUV(p)).b; }
vec3 cHue(float h){ return clamp(abs(fract(h + vec3(0.0, 2.0/3.0, 1.0/3.0)) * 6.0 - 3.0) - 1.0, 0.0, 1.0); }
float cOn(float hx){ return 1.0 - smoothstep(u_cv_glow * 1.15 - 0.15, u_cv_glow * 1.15 - 0.1, hx); }
vec3 carveAlbedo(vec3 base, out vec3 gNL, out float gKeyVis, out vec3 gEmit, out float gRough, out float gMetal){
  vec2 p = vLP.xy; float z = vLP.z; vec3 n = normalize(vLN);
  gNL = n; gKeyVis = 1.0; gEmit = vec3(0.0); gRough = 0.82; gMetal = 0.0;
  float hx = clamp((p.x - u_cv_hx.x) / (u_cv_hx.y - u_cv_hx.x), 0.0, 1.0); vec3 rb = cHue(hx * 0.8) * u_cv_gain * cOn(hx) * u_cv_rain;
  float sd = cSD(p);
  vec2 q = abs(n.z) > 0.5 ? p : (abs(n.x) > 0.5 ? vec2(p.y, z) : vec2(p.x, z));
  vec2 vc = floor(q / u_cv_vox);
  float tone = cH(vc + 0.37), mott = cN(q * 0.045) * 0.6 + cN(q * 0.13 + 3.1) * 0.4;
  float cr = abs(cN(q * 0.032 + 7.0) - 0.5); float crack = (1.0 - smoothstep(0.004, 0.012, cr)) * step(0.62, cN(q * 0.017 + 11.0));
  vec3 col = base * (0.9 + 0.12 * tone) * (0.84 + 0.3 * mott) * (1.0 - 0.22 * crack);
  if (n.z > 0.5 && z > -0.5 * u_cv_depth) {                    // the face
    vec4 ht = texture(u_cv_hatch, p / 60.0); col = mix(col, ht.rgb * 0.95, ht.a * u_cv_hatchk);
    float e = 0.3; vec2 g = vec2(cSD(p + vec2(e, 0.0)) - cSD(p - vec2(e, 0.0)), cSD(p + vec2(0.0, e)) - cSD(p - vec2(0.0, e))) / (2.0 * e);
    float bw = u_cv_bev * (0.55 + 0.9 * cN(p * 0.31 + 5.0));
    float chf = 1.0 - smoothstep(0.0, bw, sd);
    vec3 nl = normalize(vec3(-g * chf * 1.25, 1.0));
    nl = normalize(nl + vec3((cH(vc + 1.3) - 0.5) * 0.09, (cH(vc + 2.9) - 0.5) * 0.09, 0.0) + crack * vec3(0.0, 0.25, 0.0));
    float chip = step(0.66, cN(p * 0.38 + 9.0)) * (1.0 - smoothstep(0.0, bw * 2.0, sd));
    vec2 cc = floor(p * 0.9); nl = normalize(nl + chip * vec3((cH(cc) - 0.5) * 0.6, (cH(cc + 4.0) - 0.5) * 0.6, 0.0));
    col *= 1.0 - 0.22 * chip - 0.12 * chf;
    gNL = nl; gRough = 0.93;
    gEmit = rb * chf * texture(u_cv_sd, cUV(p - g * 1.5)).g * 0.28;
  } else if (n.z > 0.5) {                                      // the groove floor (graphite)
    float inC = smoothstep(0.0, 2.2, -sd);
    col *= 0.6 * (0.6 + 0.4 * inC);
    vec2 dir = normalize(u_cv_key_dir.xy + vec2(1e-5)); float run = u_cv_depth * length(u_cv_key_dir.xy) / max(u_cv_key_dir.z, 0.2);
    float lit = 1.0; for (int k = 1; k <= 8; k++) lit = min(lit, 1.0 - smoothstep(-0.3, 0.3, cSD(p + dir * run * (float(k) - 0.5) / 8.0)));
    gKeyVis = lit; gRough = 0.97;
  } else if (n.z < -0.5) {                                     // the back
    col = mix(col, mix(vec3(dot(col, vec3(0.299, 0.587, 0.114))), col, 0.55) * 0.72, u_cv_backk); gRough = mix(gRough, 0.34, u_cv_backk); gMetal = 0.12 * u_cv_backk;
  } else {                                                     // walls (grooves + chipped outer sides)
    float outer = cOut(p + n.xy * 0.7);
    float dz = clamp((z + u_cv_depth) / u_cv_depth, 0.0, 1.0);
    col *= mix(mix(0.42, 0.92, dz), 0.95, outer);
    col = mix(col, mix(vec3(dot(col, vec3(0.299, 0.587, 0.114))), col, 0.55) * 0.76, outer * u_cv_backk);
    gNL = normalize(n + vec3(0.0, 0.0, (cH(vc + 5.1) - 0.5) * 0.12));
    gEmit = rb * (1.0 - outer) * (0.55 - 0.35 * dz);
    gRough = 0.92;
  }
  return col;
}
