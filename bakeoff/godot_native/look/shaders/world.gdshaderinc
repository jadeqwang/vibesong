// "voxel look" world material: a port of the engine's MeshStandardMaterial + triplanar (src/materials.js) + act3 paint
// (src/scenes/act3/world/paint.js applyPaint, the plaster world) + r5 column cull + hero fill/rim. Positions in ENGINE UNITS
// (Godot metres x U) so every noise / paint function matches the engine bit for bit. (k8) + the k08b material model (applyPaintK8) and
// hero rim behind the global g_k8_on (t >= 86.385); off = the old path exactly. Variants are made by the loader with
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
uniform bool u_ink = false;          // (v2) props.js InkStroke (the 一 stroke bridge): INSTANCE_CUSTOM = (aP, aE, aS); grows with u_ink_prog, rainbow below u_ink_col
uniform float u_ink_prog = 1.0;
uniform float u_ink_col = 0.0;
uniform float u_grow = 0.06;
uniform bool u_r5cull = false;
uniform int u_r5n = 0;
uniform vec4 u_r5a[64];
uniform float u_r5h[64];
uniform float u_mask_val = 0.0;     // MASK pass output (1 = keep canon colour: heroes, csTag)
uniform float u_k8kind = 8.0;       // (k8) paint.js uK8Kind: 1 stone, 2 rock, 3 meadow, 4 clay, 5 paver, 6 roof, 7 ink, 8 generic, 9 strip grass, 10 voxel props
uniform float u_k8grow = 0.0;       // (k8) k08b.js growWithColour: 1 = an instanced grass / flower layer that grows with colour
uniform float u_k8stub = 0.2;       // (k8) uK8Stub: plaster stubble height factor (0 = flowers closed: the head shrinks to nothing)
uniform float u_mask_hero = 0.0;
// (st) blended FX volumes (stage spot cones / pools) draw AFTER the post3d_k8 quad (transpfix: the quad's screen texture is the opaque pass), so they
// skipped LookPass; the engine draws them into rtScene BEFORE it. u_fxlook applies look.js's colour terms (r5 pair grade + key/fill split tone)
// to their own colour (additive add / blended layer ~ graded separately). Per frame from post_k8 (native_main _fx_look). Default off.
uniform bool u_fxlook = false;
uniform sampler2D u_fx_mask : filter_nearest, repeat_disable;   // the mask pass (b = hero): the engine pair grade skips heroes (additive keeps rtScene alpha .5)
uniform float u_fx_pair_on = 0.0; uniform float u_fx_pair_amt = 0.0; uniform vec3 u_fx_pair_a = vec3(1.0, 0.8, 0.55); uniform vec3 u_fx_pair_b = vec3(0.3, 0.25, 0.5);
uniform float u_fx_prot_l = 2.0; uniform float u_fx_prot_sat = 2.2; uniform float u_fx_split = 0.0; uniform vec3 u_fx_key = vec3(1.0); uniform vec3 u_fx_fill = vec3(1.0);
float fxLum(vec3 c){ return dot(c, vec3(0.2126, 0.7152, 0.0722)); }
vec3 fxLook(vec3 c, float heroM){   // look.js pairGrade(c, 1) (not on heroes) + split tone (same code as post3d_k8.gdshader)
  if (u_fx_pair_on > 0.5 && heroM < 0.5) {
    float L = fxLum(c); vec3 ch = c - vec3(L); float m = length(ch);
    if (m >= 1e-5 && L >= 1e-5) {
      vec3 d = ch / m; vec3 ca = normalize(u_fx_pair_a - vec3(fxLum(u_fx_pair_a))), cb = normalize(u_fx_pair_b - vec3(fxLum(u_fx_pair_b)));
      float a = max(dot(d, ca), 0.0), b = max(dot(d, cb), 0.0); float al = max(a, b); al *= al;
      float keep = max(al, smoothstep(u_fx_prot_sat, u_fx_prot_sat * 1.5, m / L));
      float amt = u_fx_pair_amt * (1.0 - smoothstep(u_fx_prot_l, u_fx_prot_l * 1.6, L));
      vec3 d2 = normalize(mix(d, a >= b ? ca : cb, amt * 0.6 * (1.0 - keep)));
      c = max(vec3(L) + d2 * m * mix(1.0 - amt, 1.0, keep), 0.0); } }
  float L2 = fxLum(c); float lit = smoothstep(0.04, 0.55, L2 / (1.0 + L2));
  return c * mix(vec3(1.0), mix(u_fx_fill, u_fx_key, lit), u_fx_split);
}
uniform float u_mask_noao = 0.0;    // (k8) MASK pass green = 0.5 (t >= 86.385): engine userData.noAO (the k08b grass): GTAO skips it (post3d_k8)    // (k8) MASK pass blue channel (t >= 86.385): 1 = hero / creature (paint.js hero: the r5 pair grade skips it)
global uniform float g_flat;
global uniform float g_value_keep;
global uniform float g_accent;
global uniform float g_paint_r;
global uniform float g_paint_w;
global uniform vec3 g_paint_c;
global uniform float g_hero_fill;
global uniform float g_hero_rim;
global uniform vec3 g_rim_col;
global uniform float g_k8_on;       // (k8) paint.js K8M.uK8On: the k08b world material model (t >= 86.385)
global uniform float g_k8_rim;      // (k8) K8M.uK8Rim / uK8RimCol / uK8SkyRimCol: hero rim, warm on the sun side, cool sky on the other
global uniform vec3 g_k8_rimcol;
global uniform vec3 g_k8_skyrimcol;
global uniform vec3 g_sun_dir;

varying vec3 v_pw;
varying vec3 v_nw;
varying vec3 v_col;
#ifdef CARVE
#include "res://builders/act3/rooma_carve.gdshaderinc"   // (k8) the carved FIXTURES / FUNCTIONS stone (rooma agent: carved_slab.js CARVE_COMMON)
#endif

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

// ---------------------------------------------------------------- (k8) engine paint.js K8_PAINT_GLSL (applyPaintK8), engine units.
// K8M palette (sRGB hex -> linear, constants); uK8TealAmt = uK8Grain = 1; the colour-amount map (uK8ColOn) is off in Act III.
const vec3 K8_SAND = vec3(0.838799, 0.715694, 0.552011);
const vec3 K8_PAPER = vec3(0.863157, 0.783538, 0.658375);
const vec3 K8_STONE = vec3(0.854993, 0.571125, 0.323143);
const vec3 K8_TERRA = vec3(0.539479, 0.116971, 0.048172);
const vec3 K8_TEAL = vec3(0.042311, 0.391572, 0.341914);
const vec3 K8_MOSS = vec3(0.158961, 0.274677, 0.042311);
const vec3 K8_ROCK = vec3(0.693872, 0.502886, 0.313989);
const vec3 K8_ROCKF = vec3(0.644480, 0.323143, 0.138432);
float k8h(vec3 p){ return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
vec2 k8Ashlar(vec3 p, vec3 fn){
  if (abs(fn.y) > 0.7) {
    vec2 q = p.xz / 18.0; q.x += mod(floor(q.y), 2.0) * 0.5;
    vec2 fq = fract(q); float j = min(min(fq.x, 1.0 - fq.x), min(fq.y, 1.0 - fq.y)) * 18.0;
    return vec2(k8h(vec3(floor(q), 3.1)), j);
  }
  float cy = floor(p.y / 14.0); float ax = abs(fn.x) > abs(fn.z) ? p.z : p.x; float L = 34.0 + 14.0 * k8h(vec3(cy, 9.0, 1.0)); float u = (ax + k8h(vec3(cy, 3.0, 3.0)) * L) / L;
  float fx = fract(u), fy = fract(p.y / 14.0);
  return vec2(k8h(vec3(floor(u), cy, 7.0)), min(min(fx, 1.0 - fx) * L, min(fy, 1.0 - fy) * 14.0));
}
vec3 applyPaintK8(vec3 full, vec3 camw){
  // the facet normal from screen derivatives, turned to face the camera (WebGL's dFdy runs up, Vulkan's down: the sign is fixed here)
  vec3 fn = normalize(cross(dFdx(v_pw), dFdy(v_pw))); if (dot(fn, camw - v_pw) < 0.0) fn = -fn;
  float px = length(fwidth(v_pw));
  float grain = (k8h(floor(v_pw / 0.3 + 0.013)) - 0.5) * (1.0 - smoothstep(0.08, 0.26, px));
  float kind = u_k8kind;
  if (u_nopaint) {
    if (kind > 9.5) return full * (1.0 + 0.30 * grain);
    if (kind > 8.5) {
      vec3 g = vec3(full.r + full.g * 0.34, full.g * 0.97, full.b * 0.55);
      float pa = pN(v_pw * 0.11), pb = pN(v_pw * 0.37 + 7.0), dry = smoothstep(0.60, 0.72, pN(v_pw * 0.045 + 3.0));
      g *= (0.74 + 0.40 * pa) * (0.90 + 0.20 * pb);
      g = mix(g, vec3(0.42, 0.40, 0.08) * (0.8 + 0.4 * pb), dry * 0.55);
      return g * (1.0 + 0.30 * grain);
    }
    return full;
  }
  float lum = dot(full, vec3(0.299, 0.587, 0.114));
  vec2 ash = k8Ashlar(v_pw, fn); float tone = ash.x;
  float jl = (1.0 - smoothstep(0.0, 0.5 + 2.0 * px, ash.y)) * (1.0 - smoothstep(0.5, 1.5, px));
  float chip = (1.0 - smoothstep(0.0, 1.6, ash.y)) * step(0.72, pN(v_pw * 0.8)) * (1.0 - smoothstep(0.4, 1.2, px));
  float wx = pN(v_pw * 0.012);
  float keep = mix(1.0, 0.76 + 0.48 * lum, 0.5);
  float up = smoothstep(0.55, 0.9, fn.y);
  vec3 P, F;
  if (kind < 1.5 || (kind > 4.5 && kind < 5.5)) {
    float tt = k8h(vec3(tone * 91.0, 1.0, 2.0));
    vec3 s = K8_SAND * (0.91 + 0.15 * tone) * mix(vec3(1.0), vec3(1.05, 0.95, 0.90), step(0.72, tt));
    P = s * keep * (1.0 - 0.05 * jl - 0.08 * chip) * (0.93 + 0.14 * wx) * (1.0 + 0.10 * grain);
    vec3 st = K8_STONE * (0.86 + 0.26 * tone) * mix(vec3(1.0), vec3(1.06, 0.92, 0.86), step(0.7, tt));
    float terra = step(0.55, k8h(vec3(floor(v_pw.y / 6.0), 2.0, 5.0))) * (1.0 - smoothstep(14.0, 15.0, v_pw.y)) * step(-30.0, v_pw.y) * (1.0 - smoothstep(0.3, 0.6, abs(fn.y)));
    st = mix(st, K8_TERRA * (0.88 + 0.24 * tone), terra * (kind < 1.5 ? 1.0 : 0.0));
    float teal = up * step(kind > 4.5 ? 0.80 : 0.86, tone);
    st = mix(st, K8_TEAL * (0.86 + 0.28 * tt), teal);
    F = st * mix(1.0, 0.80 + 0.32 * lum, 0.5) * (1.0 - 0.09 * jl - 0.12 * chip) * (0.94 + 0.12 * wx) * (1.0 + 0.12 * grain);
    float moss = jl * step(0.42, pN(v_pw * 0.3)) * (0.35 + 0.65 * up) * (kind > 4.5 ? 1.0 : 0.6);
    F = mix(F, K8_MOSS * (0.75 + 0.5 * tt) * (1.0 + 0.4 * grain), moss);
    P = mix(P, P * vec3(0.92, 0.93, 0.90), moss);
  } else if (kind < 2.5) {
    float kr = mix(1.0, 0.55 + 0.75 * lum, 0.7);
    P = K8_ROCK * kr * (0.92 + 0.16 * wx) * (1.0 + 0.10 * grain);
    F = K8_ROCKF * kr * (0.90 + 0.2 * wx) * (1.0 + 0.12 * grain);
    float moss = up * smoothstep(0.45, 0.62, pN(v_pw * 0.06));
    F = mix(F, K8_MOSS * (0.8 + 0.4 * wx), moss * 0.85);
  } else if (kind < 3.5) {
    P = K8_PAPER * keep * (0.95 + 0.08 * wx) * (1.0 + 0.16 * grain);
    F = full * (1.0 + 0.30 * grain) * (0.94 + 0.12 * wx);
  } else if (kind < 4.5) {
    P = K8_PAPER * vec3(0.97, 0.95, 0.92) * keep * (1.0 + 0.10 * grain);
    F = full * (1.0 + 0.14 * grain);
  } else if (kind < 6.5) {
    P = mix(K8_SAND, K8_SAND * vec3(1.02, 0.88, 0.80), 0.6) * keep * (1.0 + 0.10 * grain);
    F = K8_TERRA * (0.85 + 0.3 * tone) * mix(1.0, 0.8 + 0.4 * lum, 0.5);
  } else {
    P = u_plaster * mix(1.0, 0.72 + 0.9 * lum, g_value_keep) * vec3(1.0, 0.93, 0.83);
    F = full;
  }
  float n = pN(v_pw * 0.035) - 0.5;
  float tg = paintG(n), tl = paintL(n), t = max(tg, tl);
  if (tl > tg) { F = clamp(mix(vec3(dot(F, vec3(0.299, 0.587, 0.114))), F, g_accent) * (0.9 + 0.1 * g_accent), 0.0, 1.0); }
  if (t <= 0.0) return P;
  if (t >= 1.0) return F;
  if (tg >= tl && tg < 0.09) return mix(P, pHue(dot(v_pw, vec3(0.0011, 0.0006, 0.0013)) + n * 0.3) * 1.25, smoothstep(0.0, 0.02, tg));
  float fq = tg >= tl ? 0.2 * clamp(90.0 / g_paint_w, 0.1, 1.0) : 0.2;
  float h1 = fract(dot(v_pw, normalize(vec3(1.0, 0.85, 0.35))) * fq + n * 0.6);
  float h2 = fract(dot(v_pw, normalize(vec3(-0.6, 1.0, 0.5))) * fq - n * 0.6);
  float cov = max(step(h1, t * 1.25 - 0.05), step(h2, t * 1.25 - 0.55));
  vec3 pencil = mix(F, pHue(dot(v_pw, vec3(0.002, 0.004, 0.003)) * (fq / 0.2) + n) * 1.15, 0.65 * (1.0 - t));
  return mix(P, pencil, cov);
}
vec4 triSample(){ vec3 w = pow(abs(normalize(v_nw)), vec3(4.0)); w /= (w.x + w.y + w.z);
  vec3 p = v_pw * u_tri_scale;
  return texture(u_tri_tex, p.zy) * w.x + texture(u_tri_tex, p.xz) * w.y + texture(u_tri_tex, p.xy) * w.z; }
vec3 triPerturb(vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float fd){
  vec3 sx = normalize(dFdx(surf_pos)), sy = normalize(dFdy(surf_pos)); vec3 R1 = cross(sy, surf_norm), R2 = cross(surf_norm, sx);
  float det = dot(sx, R1) * fd; vec3 g = sign(det) * (dHdxy.x * R1 + dHdxy.y * R2); return normalize(abs(det) * surf_norm - g); }

// (k8) k08b.js GROW_VS k8Cov: colour coverage at the instance origin (flood sphere, local spheres / capsule / wipe / all; colour map off)
float k8Cov(vec3 o){
  float t = g_paint_r > 0.0 ? clamp((g_paint_r - distance(o, g_paint_c)) / g_paint_w + 0.4, 0.0, 1.0) : 0.0;
  for (int i = 0; i < 8; i++) if (u_ls[i].w > 0.0) t = max(t, clamp((u_ls[i].w - distance(o, u_ls[i].xyz)) / u_lsw + 0.4, 0.0, 1.0));
  if (u_capa.w > 0.0) { vec3 ab = u_capb - u_capa.xyz; float h = clamp(dot(o - u_capa.xyz, ab) / max(dot(ab, ab), 1e-4), 0.0, 1.0);
    t = max(t, clamp((u_capa.w - distance(o, u_capa.xyz + ab * h)) / u_lsw + 0.4, 0.0, 1.0)); }
  if (u_ly.y > 0.0) t = max(t, clamp((o.y - u_ly.x) / u_ly.y + 0.4, 0.0, 1.0));
  return max(t, u_lall);
}
void vertex(){
  if (u_ink) { float k = clamp((u_ink_prog - INSTANCE_CUSTOM.r) / 0.04, 0.0, 1.0); VERTEX *= k * k * (3.0 - 2.0 * k); }   // (v2)
  if (u_hanzi) { float pr = 1.0; float k = clamp((pr - INSTANCE_CUSTOM.a) / u_grow, 0.0, 1.0); VERTEX *= k * k * (3.0 - 2.0 * k); }
  if (u_k8grow > 0.5 && g_k8_on > 0.5) { vec3 o = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz * U; float c = k8Cov(o); float g = mix(u_k8stub, 1.0, c * c * (3.0 - 2.0 * c));
    VERTEX.y *= g; VERTEX.xz *= mix(1.0, g, step(u_k8stub, 0.01)); }   // (k8) colour makes the grass grow
  v_pw = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz * U;
  v_nw = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
  v_col = vec3(1.0);
#ifdef CARVE
  vLP = VERTEX; vLN = NORMAL;   // (rooma_carve.gdshaderinc cv_vertex, inline: varyings are written in vertex() only)
  vTx = normalize((MODELVIEW_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xyz); vTy = normalize((MODELVIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz); vTz = normalize((MODELVIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz);
#endif
  if (u_vc) v_col *= COLOR.rgb;
  if (u_inst && !u_ink) v_col *= INSTANCE_CUSTOM.rgb;
  if (u_ink) { float vP = INSTANCE_CUSTOM.r, vE = INSTANCE_CUSTOM.g; float dry = clamp((vE - 1.0) / 3.0, 0.0, 1.0);   // (v2) InkStroke colour_fragment (per instance)
    vec3 ink = mix(vec3(0.17, 0.168, 0.165), vec3(0.02, 0.02, 0.025), dry);
    vec3 hh = fract(vP * 0.85 + 0.82 + vec3(0.0, 2.0 / 3.0, 1.0 / 3.0)); vec3 rb = mix(clamp(abs(hh * 6.0 - 3.0) - 1.0, 0.0, 1.0), vec3(1.0), 0.12) * mix(1.15, 0.85, dry);
    v_col = mix(rb, ink, smoothstep(u_ink_col - 0.03, u_ink_col, vP)); }
}

void fragment(){
  if (u_r5cull) { for (int i = 0; i < 64; i++) { if (i >= u_r5n) break; vec4 a = u_r5a[i];
    float dx = v_pw.x - a.x, dz = v_pw.z - a.z; if (v_pw.y > a.y - 0.5 && v_pw.y < a.y + u_r5h[i] && dx * dx + dz * dz < a.w * a.w) discard; } }
#ifdef MASK
  ALBEDO = vec3(u_mask_val, (g_k8_on > 0.5 && u_mask_noao > 0.5 && u_mask_val < 0.5) ? 0.5 : u_mask_val, g_k8_on > 0.5 ? u_mask_hero : u_mask_val);   // (k8) b = hero only once the half-2 look is on (the r5 pair-grade mask)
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
  if (u_fxlook) ALBEDO = fxLook(dc, texture(u_fx_mask, SCREEN_UV).b);   // (st)
  ALPHA = alpha;
#endif
#ifdef SCISSOR
  ALPHA = alpha; ALPHA_SCISSOR_THRESHOLD = 0.5;   // (turn_join --transpfix 1)
#endif
#else
  if (u_paint) dc = g_k8_on > 0.5 ? applyPaintK8(dc, CAMERA_POSITION_WORLD * U) : applyPaint(dc);   // (k8)
#ifdef CARVE
  vec3 gNL; float gKeyVis; vec3 gEmit; float gRough; float gMetal;   // (k8) Godot has no mutable shader globals: out params (the include must declare them so)
  dc = carveAlbedo(dc, gNL, gKeyVis, gEmit, gRough, gMetal);
#endif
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
#ifdef CARVE
  ROUGHNESS = gRough; METALLIC = gMetal; NORMAL = cv_normal(gNL);
  EMISSION += dc * u_cv_key_col * u_cv_key * max(dot(gNL, u_cv_key_dir), 0.0) * gKeyVis + gEmit;
#endif
#ifdef HERO
  { float nv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);   // (v2look) was max(.., 0): nv rounds to 1+eps where the surface faces the camera exactly -> pow(1 - nv, 3 / 2.6) of a negative = NaN = black dotted "crack" lines along folds
    EMISSION += dc * g_hero_fill * (0.35 + 0.65 * nv) + g_rim_col * g_hero_rim * pow(1.0 - nv, 3.0) * 0.6;
    if (g_k8_on > 0.5) { float fr = pow(1.0 - nv, 2.6); float ss = clamp(dot(NORMAL, normalize((VIEW_MATRIX * vec4(g_sun_dir, 0.0)).xyz)) * 0.5 + 0.5, 0.0, 1.0);   // (k8) paint.js hero rim
      EMISSION += (g_k8_rimcol * smoothstep(0.35, 0.95, ss) + g_k8_skyrimcol * 0.3 * (1.0 - ss)) * fr * g_k8_rim; } }
#endif
#endif
#endif
}
