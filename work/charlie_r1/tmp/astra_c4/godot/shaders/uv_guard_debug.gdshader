shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque;
uniform float value = 0.0;
void fragment() { ALBEDO = vec3(value); }
