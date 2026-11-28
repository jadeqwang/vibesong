shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, skip_vertex_transform, fog_disabled;
// Full-screen quad in the 3D pass (reads the opaque HDR buffer + depth): the engine's post chain before bloom
// (src/post.js): depth-of-field gather (32 taps, CoC from view depth) -> ATMOS (height fog / aerial perspective with sun
// in-scatter) -> screen-space god rays toward the sun. All distances in engine units.
#include "res://look/shaders/sky_common.gdshaderinc"
const float U = 44.375;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform float u_atmos = 0.5;
uniform float u_dist_offset = 650.0;
uniform float u_density = 0.00035;
uniform float u_height_fall = 0.004;
uniform float u_sea_y = -200.0;
uniform float u_rays = 0.35;
uniform float u_dof = 0.15;
uniform float u_focus = 216.0;
uniform float u_max_r = 10.0;
uniform bool u_on = true;
uniform float u_ao = 1.0;            // GTAOPass blendIntensity (params.ao)
uniform float u_ao_radius = 7.0;     // engine units (post.js setScene: radius 7, distanceExponent 1.6, thickness 4, scale 1.25, samples 16)
uniform float u_ao_dexp = 1.6;
uniform float u_ao_thick = 4.0;
uniform float u_ao_scale = 1.25;
uniform float u_ao_falloff = 1.0;
uniform float u_noise_seed = 0.0;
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
float h12(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
void fragment(){
  vec2 uv = SCREEN_UV; vec2 res = VIEWPORT_SIZE;
  vec3 c = sane(texture(screen_tex, uv).rgb);
  if (!u_on) { ALBEDO = c; } else {
  mat4 ip = INV_PROJECTION_MATRIX;
  float d0 = texture(depth_tex, uv).x; bool sky = d0 <= 0.0;
  // DOF (src/post.js makeDofMat: 32 taps, golden angle, sample counts if its own CoC reaches us)
  if (u_dof > 0.0) {
    float z0 = zdist(uv, ip); float r0 = clamp(u_dof * abs(z0 - u_focus) / z0, 0.0, 1.0) * u_max_r;
    vec3 acc = c; float wsum = 1.0; const float GA = 2.39996323;
    for (int i = 1; i < 32; i++) { float fi = float(i); float rr = sqrt(fi / 32.0); float th = fi * GA;
      vec2 suv = uv + vec2(cos(th), sin(th)) * rr * u_max_r / res;
      float zs = zdist(suv, ip); float rs = clamp(u_dof * abs(zs - u_focus) / zs, 0.0, 1.0) * u_max_r;
      float w = smoothstep(rr * u_max_r - 1.0, rr * u_max_r + 0.5, max(min(rs, r0 + 2.0), 0.0));
      acc += sane(texture(screen_tex, suv).rgb) * w; wsum += w; }
    c = acc / wsum;
  }
  // two noise rotations per pixel (the engine smooths its 16-sample GTAO with a Poisson denoise pass; here: 2 x 18 samples + the 8 sub-frames)
  if (!sky && u_ao > 0.0) c *= mix(1.0, 0.5 * (gtao(uv, d0, ip, PROJECTION_MATRIX, res, FRAGCOORD.xy) + gtao(uv, d0, ip, PROJECTION_MATRIX, res, FRAGCOORD.xy + vec2(37.0, 17.0))), u_ao);
  vec3 camp = CAMERA_POSITION_WORLD * U;
  if (!sky && u_atmos > 0.0) {
    vec3 wp = (INV_VIEW_MATRIX * vec4(view_at(uv, d0, ip), 1.0)).xyz * U; vec3 dv = wp - camp; float dist = length(dv); vec3 rd = dv / dist;
    float eff = max(dist - u_dist_offset, 0.0);
    float hAvg = max(mix(camp.y, wp.y, 0.6) - u_sea_y, 0.0);
    float dens = u_density * exp(-hAvg * u_height_fall);
    float f = 1.0 - exp(-eff * dens);
    float mu = max(dot(rd, g_sun_dir), 0.0);
    vec3 ins = skyBase(normalize(vec3(rd.x, max(rd.y, 0.0) * 0.25 + 0.015, rd.z)));
    ins += sunColor() * (pow(mu, 8.0) * 0.25 + pow(mu, 60.0) * 0.6);
    c = mix(c, ins, f * u_atmos);
  }
  // god rays: radial march toward the sun's screen position over the sky mask (72 steps, decay 0.975)
  if (u_rays > 0.0) {
    vec4 sc = PROJECTION_MATRIX * VIEW_MATRIX * vec4(CAMERA_POSITION_WORLD + g_sun_dir * 1e4 / U, 1.0);
    vec4 sv = VIEW_MATRIX * vec4(CAMERA_POSITION_WORLD + g_sun_dir * 1e4 / U, 1.0);
    if (sv.z < 0.0) {
      vec2 suv = sc.xy / sc.w * 0.5 + 0.5; suv.y = suv.y; float asp = res.x / res.y;
      vec2 dvv = suv - uv; float L = length(dvv * vec2(asp, 1.0)); dvv *= min(1.0, 0.9 / max(L, 1e-4));
      vec2 st = dvv / 72.0; vec2 q = uv + st * h12(FRAGCOORD.xy);
      float acc = 0.0, dec = 1.0;
      for (int i = 0; i < 72; i++) {
        vec2 qq = clamp(q, 0.0, 1.0); float dd = texture(depth_tex, qq).x; float m = 0.0;
        if (dd <= 0.0) { vec3 rd = normalize((INV_VIEW_MATRIX * vec4(view_at(qq, 0.5, ip), 0.0)).xyz); float mu = max(dot(rd, g_sun_dir), 0.0); m = pow(mu, 40.0) + 0.15 * pow(mu, 12.0); }
        acc += m * dec; dec *= 0.975; q += st; }
      c += sunColor() * vec3(1.6, 1.25, 1.0) * (acc / 72.0) * u_rays;
    }
  }
  ALBEDO = sane(c);
  }
}
