shader_type spatial;
render_mode unshaded, cull_disabled, world_vertex_coords;
// engine src/scenes/act3/world/props.js makeVoidWall (VOID_VS / VOID_FS), engine units; CUSTOM0 = (aC, aDelay), CUSTOM1 = aAxis, CUSTOM2 = aVel
const float U = 44.375;
uniform float uT = -1.0;
uniform vec3 uBg; uniform vec3 uMinor; uniform vec3 uMajor; uniform float uCrack = 0.0;
varying vec2 vG; varying float vS;
mat3 rotAxis(vec3 a, float ang){ float s = sin(ang), c = cos(ang), oc = 1.0 - c;
  return mat3(vec3(oc*a.x*a.x + c, oc*a.x*a.y + a.z*s, oc*a.z*a.x - a.y*s), vec3(oc*a.x*a.y - a.z*s, oc*a.y*a.y + c, oc*a.y*a.z + a.x*s), vec3(oc*a.z*a.x + a.y*s, oc*a.y*a.z - a.x*s, oc*a.z*a.z + c)); }
void vertex(){
  vec3 aC = CUSTOM0.xyz; float aDelay = CUSTOM0.w; vec3 aAxis = CUSTOM1.xyz; vec3 aVel = CUSTOM2.xyz;
  vec3 pos = VERTEX * U;   // world_vertex_coords: the root's 1/U scale is not applied; the mesh holds the plane in engine units / U
  vG = aC.xy + pos.xy;
  float s = max(0.0, uT - aDelay); vS = s;
  vec3 p = rotAxis(normalize(aAxis), s * length(aAxis)) * pos;
  vec3 w = aC + p + aVel * s + vec3(0.0, -260.0, 0.0) * s * s;
  VERTEX = w / U;
}
float line(float x, float st, float w){ float d = abs(mod(x + st * 0.5, st) - st * 0.5); return 1.0 - step(w, d); }
void fragment(){
  vec3 c = uBg;
  float mi = max(line(vG.x, 8.0, 0.5), line(vG.y, 8.0, 0.5));
  float ma = max(line(vG.x, 32.0, 0.75), line(vG.y, 32.0, 0.75));
  c = mix(c, uMinor, mi); c = mix(c, uMajor, ma);
  c += vec3(1.0, 0.75, 0.4) * ma * clamp(vS * 6.0, 0.0, 1.0) * 0.6;
#ifdef MASK
  ALBEDO = vec3(0.0);
#else
  ALBEDO = c;
#endif
}
