// engine src/env.js SKY_GLSL (default, non-k08b path: the turn renders before H2_T0), engine units irrelevant (directions only)
global uniform vec3 g_sun_dir;
global uniform float g_time;
float h21(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
float vnoise(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
  return mix(mix(h21(i),h21(i+vec2(1,0)),f.x), mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x), f.y); }
float fbm(vec2 p){ float a=0.5, s=0.0; for(int i=0;i<5;i++){ s+=a*vnoise(p); p=p*2.03+vec2(1.7,9.2); a*=0.5; } return s; }
vec3 sunColor(){ return vec3(1.0, 0.62, 0.30); }
vec3 skyBase(vec3 dir){
  float h = dir.y;
  float mu = max(dot(dir, g_sun_dir), 0.0);
  vec2 dh = normalize(dir.xz + 1e-5), sh = normalize(g_sun_dir.xz + 1e-5);
  float side = pow(dot(dh, sh) * 0.5 + 0.5, 2.0);
  vec3 zenith  = vec3(0.075, 0.17, 0.40);
  vec3 midAway = vec3(0.32, 0.42, 0.66), midSun = vec3(0.78, 0.62, 0.55);
  vec3 hzAway  = vec3(0.82, 0.58, 0.58), hzSun  = vec3(1.45, 0.72, 0.32);
  vec3 hz = mix(hzAway, hzSun, side), md = mix(midAway, midSun, side * 0.75);
  float hh = max(h, 0.0);
  vec3 c = mix(hz, md, smoothstep(0.0, 0.16, hh));
  c = mix(c, zenith, smoothstep(0.10, 0.65, hh));
  c += vec3(1.3, 0.55, 0.18) * pow(mu, 10.0) * 0.38;
  c += vec3(1.6, 0.95, 0.45) * pow(mu, 120.0) * 1.6;
  if (h < 0.0) c = mix(hz * 0.9, vec3(0.30, 0.26, 0.30), smoothstep(0.0, -0.25, h));
  return c;
}
vec4 clouds(vec3 dir){
  if (dir.y <= 0.0) return vec4(0.0);
  vec2 uv = dir.xz / (dir.y + 0.06) * 1.3 + vec2(g_time * 0.012, g_time * 0.004);
  float n = fbm(uv * 1.1) * 0.65 + fbm(uv * 3.7 + 4.0) * 0.35;
  float cov = smoothstep(0.50, 0.78, n);
  cov *= smoothstep(0.015, 0.10, dir.y) * (1.0 - smoothstep(0.35, 0.8, dir.y));
  float mu = max(dot(dir, g_sun_dir), 0.0);
  float thick = smoothstep(0.55, 0.95, n);
  vec3 lit = vec3(1.7, 1.0, 0.55) * (0.6 + 1.6 * pow(mu, 6.0));
  vec3 shade = vec3(0.50, 0.40, 0.48);
  vec3 col = mix(lit, shade, thick * 0.75);
  col += vec3(1.8, 1.0, 0.45) * pow(mu, 30.0) * (1.0 - thick) * 2.0;
  return vec4(col, cov * 0.85);
}
vec3 skyColor(vec3 dir, bool withSun){
  vec3 c = skyBase(dir);
  vec4 cl = clouds(dir);
  c = mix(c, cl.rgb, cl.a);
  if (withSun) c += vec3(40.0, 26.0, 13.0) * smoothstep(0.99986, 0.99993, dot(dir, g_sun_dir)) * (1.0 - cl.a);
  return c;
}
