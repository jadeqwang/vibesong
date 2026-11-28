// "voxel look" world material: a port of the engine's MeshStandardMaterial + triplanar (src/materials.js) + act3 paint
// (src/scenes/act3/world/paint.js applyPaint, the plaster world) + r5 column cull + hero fill/rim. Positions in ENGINE UNITS
// (Godot metres x U) so every noise / paint function matches the engine bit for bit. Variants are made by the loader with
// render_mode + defines: UNLIT (MeshBasic), HERO (hero fill/rim), MASK (colour-script mask pass: white for heroes/csTag, else black).
const float U = 44.375;
uniform vec3 u_color = vec3(1.0);
uniform float u_opacity = 1.0;
uniform float u_rough = 0.9;
uniform float u_metal = 0.0;
uniform vec3 u_emissive = vec3(0.0);
uniform bool u_vc = false;          // per-vertex colour (linear)
uniform bool u_inst = false;        // multimesh: INSTANCE_CUSTOM.rgb = instance colour
uniform bool u_use_map = false;
uniform sampler2D u_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool u_map_nearest = false;
uniform sampler2D u_map_n : source_color, filter_nearest_mipmap, repeat_enable;
uniform mat3 u_uvx = mat3(1.0);
uniform bool u_tri = false;
uniform sampler2D u_tri_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float u_tri_scale = 0.02;
uniform float u_bump = 1.0;
uniform float u_rough_var = 0.25;
uniform bool u_paint = false;       // act3 paint patch present
uniform bool u_nopaint = false;
uniform vec3 u_plaster = vec3(0.8);
uniform vec4 u_ls[8];
uniform float u_lsw = 30.0;
uniform vec2 u_ly = vec2(0.0);
uniform float u_lall = 0.0;
uniform vec4 u_capa = vec4(0.0, 0.0, 0.0, -1.0);
uniform vec3 u_capb = vec3(0.0);
uniform float u_glow = 0.0;
uniform vec3 u_glowc = vec3(1.0);
uniform bool u_strip = false;       // drawn strip: desaturate by u_strip_sat
uniform float u_strip_sat = 1.0;
uniform bool u_hanzi = false;
uniform float u_grow = 0.06;
uniform bool u_r5cull = false;
uniform int u_r5n = 0;
uniform vec4 u_r5a[64];
uniform float u_r5h[64];
uniform float u_mask_val = 0.0;     // MASK pass output (1 = keep canon colour: heroes, csTag)
global uniform float g_flat;
global uniform float g_value_keep;
global uniform float g_accent;
global uniform float g_paint_r;
global uniform float g_paint_w;
global uniform vec3 g_paint_c;
global uniform float g_hero_fill;
global uniform float g_hero_rim;
global uniform vec3 g_rim_col;

varying vec3 v_pw;
varying vec3 v_nw;
varying vec3 v_col;

float pH(vec3 p){ return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
float pN(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(mix(pH(i), pH(i+vec3(1,0,0)), f.x), mix(pH(i+vec3(0,1,0)), pH(i+vec3(1,1,0)), f.x), f.y),
             mix(mix(pH(i+vec3(0,0,1)), pH(i+vec3(1,0,1)), f.x), mix(pH(i+vec3(0,1,1)), pH(i+vec3(1,1,1)), f.x), f.y), f.z); }
vec3 pHue(float h){ return clamp(abs(fract(h + vec3(0.0, 2.0/3.0, 1.0/3.0)) * 6.0 - 3.0) - 1.0, 0.0, 1.0); }
float paintG(float n){ return g_paint_r > 0.0 ? clamp((g_paint_r - distance(v_pw, g_paint_c) + n * g_paint_w * 0.8) / g_paint_w, 0.0, 1.0) : 0.0; }
float paintL(float n){
  float t = 0.0;
  for (int i = 0; i < 8; i++) if (u_ls[i].w > 0.0) t = max(t, clamp((u_ls[i].w - distance(v_pw, u_ls[i].xyz) + n * u_lsw * 0.8) / u_lsw, 0.0, 1.0));
  if (u_capa.w > 0.0) { vec3 ab = u_capb - u_capa.xyz; float h = clamp(dot(v_pw - u_capa.xyz, ab) / max(dot(ab, ab), 1e-4), 0.0, 1.0);
    t = max(t, clamp((u_capa.w - distance(v_pw, u_capa.xyz + ab * h) + n * u_lsw * 0.8) / u_lsw, 0.0, 1.0)); }
  if (u_ly.y > 0.0) t = max(t, clamp((v_pw.y - u_ly.x + n * u_ly.y * 0.8) / u_ly.y, 0.0, 1.0));
  return max(t, u_lall);
}
vec3 applyPaint(vec3 full){
  if (u_nopaint) return full;
  float lum = dot(full, vec3(0.299, 0.587, 0.114));
  vec3 plaster = u_plaster * mix(1.0, 0.72 + 0.9 * lum, g_value_keep) * mix(1.0, 0.84, g_flat);
  float n = pN(v_pw * 0.035) - 0.5;
  float tg = paintG(n), tl = paintL(n), t = max(tg, tl);
  if (tl > tg) { full = clamp(mix(vec3(lum), full, g_accent) * (0.9 + 0.1 * g_accent), 0.0, 1.0); }
  if (t <= 0.0) return plaster;
  if (t >= 1.0) return full;
  if (tg >= tl && tg < 0.09) return mix(plaster, pHue(dot(v_pw, vec3(0.0011, 0.0006, 0.0013)) + n * 0.3) * 1.25, smoothstep(0.0, 0.02, tg));
  float fq = tg >= tl ? 0.2 * clamp(90.0 / g_paint_w, 0.1, 1.0) : 0.2;
  float h1 = fract(dot(v_pw, normalize(vec3(1.0, 0.85, 0.35))) * fq + n * 0.6);
  float h2 = fract(dot(v_pw, normalize(vec3(-0.6, 1.0, 0.5))) * fq - n * 0.6);
  float cov = max(step(h1, t * 1.25 - 0.05), step(h2, t * 1.25 - 0.55));
  vec3 pencil = mix(full, pHue(dot(v_pw, vec3(0.002, 0.004, 0.003)) * (fq / 0.2) + n) * 1.15, 0.65 * (1.0 - t));
  return mix(plaster, pencil, cov);
}
vec4 triSample(){ vec3 w = pow(abs(normalize(v_nw)), vec3(4.0)); w /= (w.x + w.y + w.z);
  vec3 p = v_pw * u_tri_scale;
  return texture(u_tri_tex, p.zy) * w.x + texture(u_tri_tex, p.xz) * w.y + texture(u_tri_tex, p.xy) * w.z; }
vec3 triPerturb(vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float fd){
  vec3 sx = normalize(dFdx(surf_pos)), sy = normalize(dFdy(surf_pos)); vec3 R1 = cross(sy, surf_norm), R2 = cross(surf_norm, sx);
  float det = dot(sx, R1) * fd; vec3 g = sign(det) * (dHdxy.x * R1 + dHdxy.y * R2); return normalize(abs(det) * surf_norm - g); }

void vertex(){
  if (u_hanzi) { float pr = 1.0; float k = clamp((pr - INSTANCE_CUSTOM.a) / u_grow, 0.0, 1.0); VERTEX *= k * k * (3.0 - 2.0 * k); }
  v_pw = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz * U;
  v_nw = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
  v_col = vec3(1.0);
  if (u_vc) v_col *= COLOR.rgb;
  if (u_inst) v_col *= INSTANCE_CUSTOM.rgb;
}

void fragment(){
  if (u_r5cull) { for (int i = 0; i < 64; i++) { if (i >= u_r5n) break; vec4 a = u_r5a[i];
    float dx = v_pw.x - a.x, dz = v_pw.z - a.z; if (v_pw.y > a.y - 0.5 && v_pw.y < a.y + u_r5h[i] && dx * dx + dz * dz < a.w * a.w) discard; } }
#ifdef MASK
  ALBEDO = vec3(u_mask_val);
#else
  vec3 dc = u_color; float alpha = u_opacity;
  vec2 uv = (u_uvx * vec3(UV, 1.0)).xy;
  if (u_use_map) { vec4 mc = u_map_nearest ? texture(u_map_n, uv) : texture(u_map, uv); dc *= mc.rgb; alpha *= mc.a; }
  vec4 triT = vec4(1.0, 1.0, 1.0, 0.5);
  if (u_tri) { triT = triSample(); dc *= triT.rgb; }
  if (u_strip) { float l = dot(dc, vec3(0.299, 0.587, 0.114)); dc = mix(vec3(l) * vec3(1.04, 1.0, 0.94), dc, u_strip_sat); }
  dc *= v_col;
#ifdef UNLIT
  ALBEDO = dc;
#ifdef TRANSP
  ALPHA = alpha;
#endif
#ifdef SCISSOR
  ALPHA = alpha; ALPHA_SCISSOR_THRESHOLD = 0.5;   // (turn_join --transpfix 1)
#endif
#else
  if (u_paint) dc = applyPaint(dc);
  vec3 em = u_emissive + u_glowc * u_glow;
  float fl = u_paint ? g_flat : 0.0;
  // engine: outgoing = mix(lit, albedo * fs + emissive, uFlat)  ==  lit(albedo * (1 - flat)) + flat * (albedo * fs + emissive)
  vec3 nwv = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
  float fs = 0.86 + 0.14 * clamp(dot(nwv, normalize(vec3(-0.35, 0.55, 0.75))), 0.0, 1.0);
  ALBEDO = dc * (1.0 - fl);
  ROUGHNESS = u_tri ? clamp(u_rough * (1.0 + u_rough_var * (0.5 - triT.a) * 2.0), 0.04, 1.0) : u_rough;
  METALLIC = u_metal;
  SPECULAR = 0.5;
  if (u_tri && u_bump > 0.0) NORMAL = triPerturb(VERTEX, NORMAL, vec2(dFdx(triT.a), dFdy(triT.a)) * u_bump, FRONT_FACING ? 1.0 : -1.0);
  EMISSION = em * (1.0 - fl) + fl * (dc * fs + em);
#ifdef HERO
  { float nv = max(dot(NORMAL, VIEW), 0.0);
    EMISSION += dc * g_hero_fill * (0.35 + 0.65 * nv) + g_rim_col * g_hero_rim * pow(1.0 - nv, 3.0) * 0.6; }
#endif
#endif
#endif
}
