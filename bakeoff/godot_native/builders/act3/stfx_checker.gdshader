shader_type spatial;
render_mode unshaded, cull_back, blend_mix, depth_draw_never;
// (stfx) engine battle_fx.js F.checker: MeshBasicMaterial({map: checkerTex([90 / 14, 84 / 14]), transparent, depthWrite false,
// polygonOffset -4}) on PlaneGeometry(90, 84). checkerTex = a 2 x 2 px canvas (px (0,0) + (1,1) = #b028c8, (1,0) + (0,1) = #120814),
// NearestFilter, RepeatWrapping, sRGB, CanvasTexture flipY: three's uv v = 0 reads the canvas BOTTOM row. UV here = three's uv.
// MASK: not hero, noAO (green .5 once the half-2 look is on, like the world shader's u_mask_noao).
uniform float u_opacity = 1.0;
uniform vec2 uRep = vec2(6.428571, 6.0);
global uniform float g_k8_on;
// polygonOffset(factor -4, units 0): slope-scaled toward the camera (reverse-Z: larger = nearer), so the decal survives grazing views
void vertex(){}
void fragment(){
  float dz = max(abs(dFdx(FRAGCOORD.z)), abs(dFdy(FRAGCOORD.z)));
  DEPTH = FRAGCOORD.z + 4.0 * dz + 2e-7;
  vec2 f = fract(UV * uRep); float px = floor(f.x * 2.0); float py = floor((1.0 - f.y) * 2.0);
  float a = mod(px + py, 2.0) < 0.5 ? 1.0 : 0.0;
#ifdef MASK
  ALBEDO = vec3(0.0, g_k8_on > 0.5 ? 0.5 : 0.0, 0.0);
  ALPHA = u_opacity;
#else
  ALBEDO = mix(vec3(0.006049, 0.002428, 0.006995), vec3(0.434154, 0.021219, 0.57758), a);
  ALPHA = u_opacity;
#endif
}
