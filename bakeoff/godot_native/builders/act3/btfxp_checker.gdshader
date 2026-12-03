shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;
// (bt fxp) double-sided variant of stfx_checker.gdshader for battle_fx F.loopRings (RingGeometry, checkerTex([16, 1]), polygonOffset -4:
// u_poff 1) and F.wave (PlaneGeometry(120, 34), checkerTex([20, 34 / 6]), no polygon offset: u_poff 0). Original header:
// engine battle_fx.js F.checker:
// polygonOffset -4}) on PlaneGeometry(90, 84). checkerTex = a 2 x 2 px canvas (px (0,0) + (1,1) = #b028c8, (1,0) + (0,1) = #120814),
// NearestFilter, RepeatWrapping, sRGB, CanvasTexture flipY: three's uv v = 0 reads the canvas BOTTOM row. UV here = three's uv.
// MASK: not hero, noAO (green .5 once the half-2 look is on, like the world shader's u_mask_noao).
uniform float u_opacity = 1.0;
uniform vec2 uRep = vec2(16.0, 1.0);
uniform float u_poff = 1.0;
global uniform float g_k8_on;
// polygonOffset(factor -4, units 0): slope-scaled toward the camera (reverse-Z: larger = nearer), so the decal survives grazing views
void vertex(){}
void fragment(){
  float dz = max(abs(dFdx(FRAGCOORD.z)), abs(dFdy(FRAGCOORD.z)));
  DEPTH = FRAGCOORD.z + u_poff * (4.0 * dz + 2e-7);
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
