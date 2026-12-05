shader_type spatial;
render_mode cull_disabled, unshaded, depth_draw_opaque;
// flat dark line (lash line)
uniform vec4 tint : source_color = vec4(0.012, 0.008, 0.008, 1.0);
void fragment() { ALBEDO = tint.rgb; }
