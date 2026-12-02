shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, skip_vertex_transform, fog_disabled;
// (k8) the half-2 post chain (t >= 86.385): engine src/post.js _chain under --look k08b+cs --r5 = GTAO -> god rays -> ATMOS (k08b sky)
// -> LookPass (src/look.js: warm re-tint, r5 two-colour pair grade with the hero mask, key/fill split tone, volumetric height fog +
// sun shafts ray-marched through the sun shadow map, anamorphic streaks) -> DOF (post.js makeDofMat r5 variant: 64 taps, tilt-shift
// screen band, HDR emissives above protectL kept sharp) -> (bloom + final outside). Full-screen quad in the 3D pass like post3d.gdshader
// (which stays the t < 86.385 shader, untouched). One pass: the DOF gathers the raw scene first (as post3d does), then the per-pixel
// stages run at the centre pixel (the fog is low-frequency; the grade is per pixel). All distances in engine units.
#include "res://look/shaders/sky_common.gdshaderinc"
const float U = 44.375;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform float u_atmos = 0.5;
uniform float u_dist_offset = 650.0;
uniform float u_density = 0.00035;
uniform float u_height_fall = 0.004;
uniform float u_sea_y = -200.0;
uniform float u_rays = 0.45;
uniform float u_dof = 0.22;          // post.params.dof (aperture) / focus (distance) / uMaxR (px at this output height)
uniform float u_focus = 216.0;
uniform float u_max_r = 4.0;
uniform float u_tilt = 0.4;          // r5 tilt-shift band: uTilt, uTiltY (0..1 from the bottom, GL convention), uProtL
uniform float u_tilt_y = 0.5;
uniform float u_dof_prot_l = 2.0;
uniform bool u_on = true;
uniform float u_ao = 1.0;
uniform float u_ao_radius = 7.0;
uniform float u_ao_dexp = 1.6;
uniform float u_ao_thick = 4.0;
uniform float u_ao_scale = 1.25;
uniform float u_ao_falloff = 1.0;
uniform float u_noise_seed = 0.0;
// LookPass uniforms (look.js)
uniform bool u_look_on = true;
uniform float u_warm = 0.45;
uniform float u_split = 0.22;
uniform vec3 u_sand = vec3(1.5, 0.9, 0.52);
uniform vec3 u_key = vec3(1.06, 1.01, 0.90);
uniform vec3 u_fill = vec3(0.90, 0.96, 1.10);
uniform float u_volmax = 2600.0;
uniform float u_fog_start = 500.0;
uniform float u_fog_dens = 0.0016;
uniform float u_fog_fall = 0.011;
uniform float u_fog_base = -200.0;
uniform float u_haze = 0.000016;
uniform float u_shaft = 0.5;
uniform float u_fog_amb = 0.55;
uniform vec3 u_fog_col = vec3(0.95, 0.88, 0.82);
uniform vec3 u_sun_c = vec3(2.2, 1.54, 0.88);
uniform float u_streak = 0.1;
uniform float u_streak_thr = 3.2;
uniform float u_pair_on = 1.0;
uniform float u_pair_amt = 0.7;
uniform vec3 u_pair_a = vec3(0.871367, 0.62396, 0.323143);
uniform vec3 u_pair_b = vec3(0.254152, 0.212231, 0.47932);
uniform float u_prot_l = 2.0;
uniform float u_prot_sat = 2.2;
uniform float u_sky_gain = 1.0;
uniform float u_shadow_on = 0.0;     // sun shafts: the world's sun shadow map (u_shadow_tex: linear light-space depth in engine units, see look_k8_shadow)
uniform mat4 u_shadow_m = mat4(1.0); // world (engine units) -> shadow texture uv (x, y) + light-space depth (z, engine units)
uniform sampler2D u_shadow_tex : filter_nearest, repeat_disable;
uniform sampler2D u_mask_tex : filter_nearest, repeat_disable;   // the mask pass: b = hero / creature (the pair grade skips it)
// three/examples/jsm/shaders/GTAOShader.js (normals from depth: NORMAL_VECTOR_TYPE 0), per-pixel rotation noise instead of the
// 64x64 noise texture + Poisson denoise: the 8 motion-blur sub-frames use different noise and average it out.
vec3 vpos(vec2 uv, float d, mat4 ip){ vec4 v = ip * vec4(uv * 2.0 - 1.0, d, 1.0); return v.xyz / v.w; }
float gtao(vec2 uv, float depth, mat4 ip, mat4 pm, vec2 res, vec2 fc){
  vec3 viewPos = vpos(uv, depth, ip);
  // normal from depth (GTAOShader computeNormalFromDepth)
  vec2 px = 1.0 / res;
  float c0 = depth;
  float l1 = texture(depth_tex, uv - vec2(px.x, 0)).x, l2 = texture(depth_tex, uv - vec2(2.0 * px.x, 0)).x;
  float r1 = texture(depth_tex, uv + vec2(px.x, 0)).x, r2 = texture(depth_tex, uv + vec2(2.0 * px.x, 0)).x;
  float b1 = texture(depth_tex, uv - vec2(0, px.y)).x, b2 = texture(depth_tex, uv - vec2(0, 2.0 * px.y)).x;
  float t1 = texture(depth_tex, uv + vec2(0, px.y)).x, t2 = texture(depth_tex, uv + vec2(0, 2.0 * px.y)).x;
  float dl = abs((2.0 * l1 - l2) - c0), dr = abs((2.0 * r1 - r2) - c0), db = abs((2.0 * b1 - b2) - c0), dt = abs((2.0 * t1 - t2) - c0);
  vec3 dpdx = (dl < dr) ? viewPos - vpos(uv - vec2(px.x, 0), l1, ip) : -viewPos + vpos(uv + vec2(px.x, 0), r1, ip);
  vec3 dpdy = (db < dt) ? viewPos - vpos(uv - vec2(0, px.y), b1, ip) : -viewPos + vpos(uv + vec2(0, px.y), t1, ip);
  vec3 viewNormal = normalize(cross(dpdx, dpdy));
  if (dot(viewNormal, viewPos) > 0.0) viewNormal = -viewNormal;
  float radius = u_ao_radius / U, thickness = u_ao_thick / U;
  float nz = fract(52.9829189 * fract(dot(fc + u_noise_seed * vec2(17.0, 31.0), vec2(0.06711056, 0.00583715))));
  float nw = fract(nz * 7.31 + u_noise_seed * 0.618);
  float a0 = nz * 6.2831853; vec3 tangent = normalize(vec3(cos(a0), sin(a0), 0.0)); vec3 bitangent = vec3(-tangent.y, tangent.x, 0.0);
  mat3 K = mat3(tangent, bitangent, vec3(0.0, 0.0, 1.0));
  const int DIRS = 3; const int STEPS = 6;
  float ao = 0.0;
  for (int i = 0; i < DIRS; ++i) {
    float angle = float(i) / float(DIRS) * PI;
    vec4 sd = vec4(cos(angle), sin(angle), 0.0, 0.5 + 0.5 * nw); sd.xyz = normalize(K * sd.xyz);
    vec3 viewDir = normalize(-viewPos);
    vec3 sliceB = normalize(cross(sd.xyz, viewDir)); vec3 sliceT = cross(sliceB, viewDir);
    vec3 nIn = normalize(viewNormal - sliceB * dot(viewNormal, sliceB)); vec3 tN = cross(nIn, sliceB);
    vec2 cosH = vec2(dot(viewDir, tN), dot(viewDir, -tN));
    for (int j = 0; j < STEPS; ++j) {
      vec3 off = sd.xyz * radius * sd.w * pow(float(j + 1) / float(STEPS), u_ao_dexp);
      for (int s = 0; s < 2; s++) {
        vec3 sp = viewPos + (s == 0 ? off : -off);
        vec4 cp = pm * vec4(sp, 1.0); vec2 suv = cp.xy / cp.w * 0.5 + 0.5;
        float smg = texture(u_mask_tex, suv).g; if (smg > 0.3 && smg < 0.9) continue;   // noAO meshes (grass) are hidden from the engine's GTAO: no occluders either
        float sdp = texture(depth_tex, suv).x; vec3 svp = vpos(suv, sdp, ip); vec3 dlt = svp - viewPos;
        if (abs(dlt.z) < thickness) { float ch = dot(viewDir, normalize(dlt));
          if (s == 0) cosH.x += max(0.0, (ch - cosH.x) * mix(1.0, 2.0 / float(j + 2), u_ao_falloff));
          else cosH.y += max(0.0, (ch - cosH.y) * mix(1.0, 2.0 / float(j + 2), u_ao_falloff)); }
      }
    }
    cosH = clamp(cosH, -1.0, 1.0); vec2 sinH = sqrt(max(1.0 - cosH * cosH, 0.0));
    float nx = dot(nIn, sliceT), ny = dot(nIn, viewDir);
    float nxb = 0.5 * (acos(cosH.y) - acos(cosH.x) + sinH.x * cosH.x - sinH.y * cosH.y);
    float nyb = 0.5 * (2.0 - cosH.x * cosH.x - cosH.y * cosH.y);
    ao += nx * nxb + ny * nyb;
  }
  ao = clamp(ao / float(DIRS), 0.0, 1.0);
  return pow(ao, u_ao_scale);
}
void vertex(){ POSITION = vec4(VERTEX.xy * 2.0, 0.0, 1.0); }
vec3 view_at(vec2 uv, float d, mat4 ip){ vec4 v = ip * vec4(uv * 2.0 - 1.0, d, 1.0); return v.xyz / v.w; }
float zdist(vec2 uv, mat4 ip){ float d = texture(depth_tex, uv).x; if (d <= 0.0) return 1e7; return -view_at(uv, d, ip).z * U; }
vec3 sane(vec3 c){ return (any(isnan(c)) || any(isinf(c))) ? vec3(0.0) : min(max(c, 0.0), vec3(64.0)); }
vec3 safe(vec3 c){ return (any(isnan(c)) || any(isinf(c))) ? vec3(0.0) : c; }
float h12(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
float lum(vec3 c){ return dot(c, vec3(0.2126, 0.7152, 0.0722)); }
// r5 DOF circle of confusion (post.js makeDofMat, tilt variant); uv.y flipped to the GL convention for the tilt band
float coc(vec2 uv, mat4 ip){ float z = zdist(uv, ip);
  return clamp(u_dof * abs(z - u_focus) / z + u_tilt * smoothstep(0.10, 0.45, abs((1.0 - uv.y) - u_tilt_y)), 0.0, 1.0) * u_max_r
    * (1.0 - smoothstep(u_dof_prot_l, u_dof_prot_l * 1.6, lum(texture(screen_tex, uv).rgb))); }
float sunLit(vec3 p){
  if (u_shadow_on < 0.5) return 1.0;
  vec4 sc = u_shadow_m * vec4(p, 1.0); sc.xyz /= sc.w;
  if (sc.x < 0.0 || sc.x > 1.0 || sc.y < 0.0 || sc.y > 1.0) return 1.0;
  float d = texture(u_shadow_tex, sc.xy).r; if (d <= 0.0) return 1.0;   // nothing rendered there (cleared to 0)
  return step(sc.z - 2.4, d);   // look.js: sc.z - 0.0004 in [0,1] depth over a 5990-unit range = 2.4 units
}
vec3 pairGrade(vec3 c, float skyK){
  float L = lum(c); vec3 ch = c - vec3(L); float m = length(ch); if (m < 1e-5 || L < 1e-5) return c;
  vec3 d = ch / m;
  vec3 ca = normalize(u_pair_a - vec3(lum(u_pair_a))), cb = normalize(u_pair_b - vec3(lum(u_pair_b)));
  float a = max(dot(d, ca), 0.0), b = max(dot(d, cb), 0.0);
  float al = max(a, b); al *= al;
  float keep = max(al, smoothstep(u_prot_sat, u_prot_sat * 1.5, m / L));
  float amt = u_pair_amt * skyK * (1.0 - smoothstep(u_prot_l, u_prot_l * 1.6, L));
  vec3 tgt = a >= b ? ca : cb;
  vec3 d2 = normalize(mix(d, tgt, amt * 0.6 * (1.0 - keep)));
  return max(vec3(L) + d2 * m * mix(1.0 - amt, 1.0, keep), 0.0);
}
void fragment(){
  vec2 uv = SCREEN_UV; vec2 res = VIEWPORT_SIZE;
  vec3 c = sane(texture(screen_tex, uv).rgb);
  if (!u_on) { ALBEDO = c; } else {
  mat4 ip = INV_PROJECTION_MATRIX;
  float d0 = texture(depth_tex, uv).x; bool sky = d0 <= 0.0;
  // DOF (r5: 64 taps, golden angle; a sample counts if its own CoC reaches us)
  if (u_dof > 0.0) {   // (post.js: uAperture <= 0 -> no blur at all, tilt included)
    float r0 = coc(uv, ip);
    vec3 acc = c; float wsum = 1.0; const float GA = 2.39996323;
    for (int i = 1; i < 64; i++) { float fi = float(i); float rr = sqrt(fi / 64.0); float th = fi * GA;
      vec2 suv = uv + vec2(cos(th), sin(th)) * rr * u_max_r / res;
      float rs = coc(suv, ip);
      float w = smoothstep(rr * u_max_r - 1.0, rr * u_max_r + 0.5, max(min(rs, r0 + 2.0), 0.0));
      acc += sane(texture(screen_tex, suv).rgb) * w; wsum += w; }
    c = acc / wsum;
  }
  // engine post.js GTAO overrideVisibility hides userData.noAO meshes (the k08b grass chunks): no AO on them (mask g ~ 0.5; heroes g = 1)
  float mg = texture(u_mask_tex, uv).g; bool noao = mg > 0.3 && mg < 0.9;
  if (!sky && !noao && u_ao > 0.0) c *= mix(1.0, 0.5 * (gtao(uv, d0, ip, PROJECTION_MATRIX, res, FRAGCOORD.xy) + gtao(uv, d0, ip, PROJECTION_MATRIX, res, FRAGCOORD.xy + vec2(37.0, 17.0))), u_ao);
  vec3 camp = CAMERA_POSITION_WORLD * U;
  vec3 wp; float dist; vec3 rd;
  if (sky) { rd = normalize((INV_VIEW_MATRIX * vec4(view_at(uv, 0.5, ip), 0.0)).xyz); dist = 1e7; wp = camp + rd * 1e5; }
  else { wp = (INV_VIEW_MATRIX * vec4(view_at(uv, d0, ip), 1.0)).xyz * U; vec3 dv = wp - camp; dist = length(dv); rd = dv / dist; }
  // ATMOS (post.js atmosMat, k08b sky)
  if (!sky && u_atmos > 0.0) {
    float eff = max(dist - u_dist_offset, 0.0);
    float hAvg = max(mix(camp.y, wp.y, 0.6) - u_sea_y, 0.0);
    float dens = u_density * exp(-hAvg * u_height_fall);
    float f = 1.0 - exp(-eff * dens);
    float mu = max(dot(rd, g_sun_dir), 0.0);
    vec3 ins = skyBase(normalize(vec3(rd.x, max(rd.y, 0.0) * 0.25 + 0.015, rd.z)));
    ins += sunColor() * (pow(mu, 8.0) * 0.25 + pow(mu, 60.0) * 0.6);
    c = mix(c, ins, f * u_atmos);
  }
  // god rays (screen-space radial march over the sky mask)
  if (u_rays > 0.0) {
    vec4 sc = PROJECTION_MATRIX * VIEW_MATRIX * vec4(CAMERA_POSITION_WORLD + g_sun_dir * 1e4 / U, 1.0);
    vec4 sv = VIEW_MATRIX * vec4(CAMERA_POSITION_WORLD + g_sun_dir * 1e4 / U, 1.0);
    if (sv.z < 0.0) {
      vec2 suv = sc.xy / sc.w * 0.5 + 0.5; float asp = res.x / res.y;
      vec2 dvv = suv - uv; float L = length(dvv * vec2(asp, 1.0)); dvv *= min(1.0, 0.9 / max(L, 1e-4));
      vec2 st = dvv / 72.0; vec2 q = uv + st * h12(FRAGCOORD.xy);
      float acc = 0.0, dec = 1.0;
      for (int i = 0; i < 72; i++) {
        vec2 qq = clamp(q, 0.0, 1.0); float dd = texture(depth_tex, qq).x; float m = 0.0;
        if (dd <= 0.0) { vec3 rq = normalize((INV_VIEW_MATRIX * vec4(view_at(qq, 0.5, ip), 0.0)).xyz); float mu = max(dot(rq, g_sun_dir), 0.0); m = pow(mu, 40.0) + 0.15 * pow(mu, 12.0); }
        acc += m * dec; dec *= 0.975; q += st; }
      c += sunColor() * vec3(1.6, 1.25, 1.0) * (acc / 72.0) * u_rays;
    }
  }
  if (u_look_on) {
    // LookPass (look.js FS)
    float L = lum(c);
    if (!sky) {
      float mx = max(c.r, max(c.g, c.b)), mn = min(c.r, min(c.g, c.b)); float sat = (mx - mn) / max(mx, 1e-4);
      float water = 1.0 - smoothstep(u_fog_base + 2.0, u_fog_base + 12.0, wp.y);
      c = mix(c, L * u_sand, u_warm * (1.0 - smoothstep(0.10, 0.45, sat)) * (1.0 - water));
      if (u_pair_on > 0.5) { float heroM = texture(u_mask_tex, uv).b; c = mix(pairGrade(c, 1.0), c, heroM); }
      float lit = smoothstep(0.04, 0.55, L / (1.0 + L));
      c *= mix(vec3(1.0), mix(u_fill, u_key, lit), u_split);
    } else { if (u_pair_on > 0.5) c = pairGrade(c, 0.5); c *= u_sky_gain; }
    float mu = dot(rd, g_sun_dir);
    float g = 0.55; float hg = (1.0 - g * g) / pow(1.0 + g * g - 2.0 * g * mu, 1.5) * 0.06;
    float Lm = min(dist, u_volmax); const int N = 40;
    vec2 gfc = vec2(FRAGCOORD.x, res.y - FRAGCOORD.y);   // GL frag coords (y up): the engine's jitter pattern
    float jit = fract(52.9829189 * fract(dot(gfc, vec2(0.06711056, 0.00583715))));
    float ds = Lm / float(N); float tr = 1.0; vec3 ins = vec3(0.0);
    vec3 amb = mix(skyBase(normalize(vec3(rd.x, max(rd.y, 0.0) * 0.25 + 0.015, rd.z))), u_fog_col, 0.25) * u_fog_amb; vec3 sunS = u_sun_c * u_shaft * hg;
    for (int i = 0; i < N; i++) {
      float s = (float(i) + jit) * ds; vec3 p = camp + rd * s; float hb = max(p.y - u_fog_base, 0.0);
      float dens = (u_fog_dens * exp(-hb * u_fog_fall) + u_haze + u_fog_dens * 1.2 * exp(-hb * 0.06)) * smoothstep(u_fog_start * 0.5, u_fog_start * 3.0, s);
      float od = dens * ds; float sl = sunLit(p);
      ins += tr * od * (amb + sunS * sl);
      tr *= exp(-od);
    }
    if (sky) { c = c * mix(1.0, tr, 0.5) + ins * 0.7; } else c = c * tr + ins;
    if (u_streak > 0.0) {
      vec3 stc = vec3(0.0); float px = 5.0 / res.x * (res.y / 1080.0) * (res.x / res.y) / 1.7778;
      for (int k = -12; k <= 12; k++) { if (k == 0) continue; float fk = float(k);
        vec3 s = safe(texture(screen_tex, uv + vec2(fk * px, 0.0)).rgb); float l = lum(s);
        stc += s / max(l, 1e-4) * max(l - u_streak_thr, 0.0) * exp(-abs(fk) * 0.22); }
      c += stc * u_streak * vec3(0.95, 0.9, 1.1);
    }
  }
  ALBEDO = sane(c);
  }
}
