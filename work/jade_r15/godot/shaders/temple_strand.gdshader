shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque;
// r24 temple fork: temple strand / side-bang hair card (mesh 'TempleStrand', material JadeTempleStrand; look {"JadeTempleStrand": {"shader": "temple_strand"}}).
// RGBA cut from the front drawing; alpha scissor + alpha-to-coverage (no plain alpha blend), hair-dark, a little brighter where the card faces the camera so it sits with film_hair3.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform float gain = 1.0;
uniform float face_lift = 0.15;
uniform float cut = 0.5;
void fragment() {
	vec4 t = texture(albedo_tex, UV);
	float nv = abs(dot(normalize(NORMAL), normalize(VIEW)));
	ALBEDO = t.rgb * gain * (1.0 + face_lift * nv);
	ALPHA = t.a; ALPHA_SCISSOR_THRESHOLD = cut; ALPHA_ANTIALIASING_EDGE = 0.4; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(albedo_tex, 0));
}
