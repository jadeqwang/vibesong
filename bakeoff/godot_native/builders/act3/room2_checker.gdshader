shader_type spatial;
render_mode unshaded;
// (v2) engine src/scenes/act3/prebattle_props.js ensureR5 Q.checkerMat (the missing-texture checker, Act I's colours, world-space
// cells: the gear housing's flickering skin): diffuse = mod(floor(x/c) + floor(y/c) + floor(z/c), 2) > .5 ? uA : uB (MeshBasic,
// toneMapped false). Positions in ENGINE units (Godot metres x 44.375). MASK = colour-script mask pass (black).
uniform float uCell = 2.0;
uniform vec3 uA = vec3(0.4342, 0.0222, 0.5776);
uniform vec3 uB = vec3(0.0060, 0.0024, 0.0070);
varying vec3 vGW;
void vertex(){ vGW = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz * 44.375; }
void fragment(){
#ifdef MASK
  ALBEDO = vec3(0.0);
#else
  vec3 q = floor(vGW / uCell); ALBEDO = mod(q.x + q.y + q.z, 2.0) > 0.5 ? uA : uB;
#endif
}
