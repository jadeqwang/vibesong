shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque;
// (stfx) engine battle_cast.js checkerMat: the r5 "buggy" body material. Unlit magenta #b028c8 / near-black #120814 cells of uCell
// (2 voxels = CAST_S * 2 world units) in the part MESH's local space (vP = position: the pattern sticks to the body as it animates),
// toneMapped false. Not patched by paint.js (no hero flag): MASK = 0 (graded like the world, as the engine's checker floor).
uniform float uCell = 1.8;
varying vec3 vP;
void vertex(){ vP = VERTEX; }
void fragment(){
  vec3 c = floor((vP + 0.5 * uCell) / uCell); float k = mod(c.x + c.y + c.z, 2.0);
#ifdef MASK
  ALBEDO = vec3(0.0);
#else
  ALBEDO = mix(vec3(0.006049, 0.002428, 0.006995), vec3(0.434154, 0.021219, 0.57758), k);
#endif
}
