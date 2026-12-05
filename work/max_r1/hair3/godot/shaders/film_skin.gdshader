shader_type spatial;
render_mode cull_back, ambient_light_disabled, depth_draw_opaque;
// Film-look skin: wrapped diffuse with per-channel scatter (red wraps furthest -> warm terminator and warm
// shadow penumbra), soft broad specular, own hemisphere ambient (so light_contrast can flatten ALL lighting),
// optional Godot screen-space SSS. Works with any albedo texture; no vertex colours needed.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 base_tint : source_color = vec4(1.0);   // set by viewer: the glb material colour when it has no texture
uniform vec4 tint : source_color = vec4(1.0);        // look-file multiplier
uniform float saturation = 1.0;          // albedo saturation (1 = as authored)
// 1 = full film lighting; 0 = lighting flat (texture shown as painted, x flat_level). Use ~0.3-0.5 with a
// projected concept texture that already contains painted shading.
uniform float light_contrast : hint_range(0.0, 1.0) = 1.0;
uniform float flat_level = 1.08;         // lighting value used when light_contrast = 0
uniform float wrap = 0.40;               // diffuse wrap (0 = Lambert)
uniform vec3 scatter = vec3(1.0, 0.45, 0.30);   // per-channel share of the wrap: red bleeds furthest
uniform float scatter_amount = 0.28;      // extra wrap added for the scatter channels
uniform vec3 terminator_tint : source_color = vec3(1.0, 0.55, 0.42);
uniform float terminator_amount = 0.22;  // warm saturation boost on the terminator band
uniform float shadow_amount = 1.0;       // 0 = ignore cast shadows
uniform float shadow_warmth = 0.35;       // warm (red-leaning) cast-shadow penumbra
uniform float spec_amount = 0.03;
uniform float spec_gloss = 18.0;         // Blinn exponent of the broad soft sheen
uniform vec3 ambient_sky : source_color = vec3(0.8);
uniform vec3 ambient_ground : source_color = vec3(0.5, 0.42, 0.38);
uniform float ambient_energy = 1.0;
uniform vec3 edge_tint : source_color = vec3(0.86, 0.50, 0.38); // warm tint toward grazing angles (fake scatter at silhouettes)
uniform float edge_amount = 0.12;
uniform float edge_power = 2.2;
uniform float sss_strength = 0.0;        // Godot screen-space SSS (0 = off)
varying float lc;
void fragment() {
	vec4 t = texture(albedo_tex, UV) * base_tint * tint;
	float g = dot(t.rgb, vec3(0.299, 0.587, 0.114));
	vec3 a = max(mix(vec3(g), t.rgb, saturation), vec3(0.0));
	vec3 n = normalize(NORMAL);
	float fr = pow(1.0 - clamp(dot(n, normalize(VIEW)), 0.0, 1.0), edge_power);
	a *= mix(vec3(1.0), edge_tint, edge_amount * fr * light_contrast);
	ALBEDO = a;
	ROUGHNESS = 0.6; SPECULAR = 0.3;
	SSS_STRENGTH = sss_strength;
	vec3 nw = normalize((INV_VIEW_MATRIX * vec4(n, 0.0)).xyz);
	vec3 hemi = mix(ambient_ground, ambient_sky, nw.y * 0.5 + 0.5);
	vec3 amb_flat = mix(ambient_ground, ambient_sky, 0.6);
	EMISSION = a * ambient_energy * mix(amb_flat, hemi, light_contrast);
	lc = light_contrast;
}
void light() {
	float ndl = dot(NORMAL, LIGHT);
	vec3 w = vec3(wrap) + scatter * scatter_amount;
	vec3 d = clamp((vec3(ndl) + w) / (vec3(1.0) + w), 0.0, 1.0);
	d = d * d * (3.0 - 2.0 * d) * 0.5 + d * 0.5;       // slightly softened shoulder
	float att = mix(1.0, ATTENUATION, shadow_amount);
	vec3 sh = pow(vec3(att), vec3(1.0) + (vec3(1.0) - scatter) * shadow_warmth * 2.0);
	vec3 lit = d * sh;
	float band = 1.0 - abs(clamp((ndl + wrap) / (1.0 + wrap), 0.0, 1.0) * 2.0 - 1.0);
	lit *= mix(vec3(1.0), terminator_tint * 1.35, terminator_amount * band * band);
	// flat term: what a surface facing a light of the same colour would get, scaled so all lights sum to scene_light
	vec3 flat_l = vec3(flat_level * 0.62);
	DIFFUSE_LIGHT += mix(flat_l, lit, lc) * LIGHT_COLOR / PI;
	vec3 h = normalize(LIGHT + VIEW);
	float s = pow(max(dot(NORMAL, h), 0.0), spec_gloss) * max(ndl, 0.0);
	SPECULAR_LIGHT += s * spec_amount * lc * att * LIGHT_COLOR;
}
