shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque;
// r15 painted eye: texture as fitted (iris, sclera, lid shadow and catchlights are in the texture)
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
void fragment() { ALBEDO = texture(albedo_tex, UV).rgb; }
