shader_type spatial;
render_mode cull_disabled, depth_draw_opaque;
// Film-look generic surface (cloth, plastic, mouth parts): wrapped diffuse, engine ambient (sky + SSAO), soft
// Blinn sheen, optional fuzz rim for cloth.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 base_tint : source_color = vec4(1.0);   // set by viewer: the glb material colour when it has no texture
uniform vec4 tint : source_color = vec4(1.0);        // look-file multiplier
uniform float wrap = 0.25;
uniform float shadow_amount = 1.0;
uniform float roughness = 0.8;
uniform float spec_amount = 0.05;
uniform float spec_gloss = 24.0;
uniform vec3 fuzz_color : source_color = vec3(1.0);
uniform float fuzz_amount = 0.0;
uniform float fuzz_power = 3.0;
uniform float env_specular = 0.2;        // engine specular (sky reflection) amount
uniform float ambient_gain = 1.0;        // scales engine ambient via AO channel (<=1)
void fragment() {
	vec4 t = texture(albedo_tex, UV) * base_tint * tint;
	ALBEDO = t.rgb;
	ROUGHNESS = roughness; SPECULAR = env_specular;
	AO = ambient_gain;
	float fr = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), fuzz_power);
	EMISSION = t.rgb * fuzz_color * fuzz_amount * fr;
}
void light() {
	float ndl = dot(NORMAL, LIGHT);
	float d = clamp((ndl + wrap) / (1.0 + wrap), 0.0, 1.0);
	float att = mix(1.0, ATTENUATION, shadow_amount);
	DIFFUSE_LIGHT += d * att * LIGHT_COLOR / PI;
	float s = pow(max(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0), spec_gloss) * max(ndl, 0.0);
	SPECULAR_LIGHT += s * spec_amount * att * LIGHT_COLOR;
}
