shader_type spatial;
render_mode cull_back, ambient_light_disabled, depth_draw_opaque;
// Film-look eyeball: iris/sclera texture (no painted highlights), softly lit sclera (low contrast), lid shadow,
// glossy cornea catchlight. The catchlight is placed in IRIS UV SPACE (crisp core + soft halo + faint broad
// window reflection), because MakeHuman-style eyeballs have a concave iris dish whose normals put a real
// specular highlight on the wrong side. It is emitted in HDR and scaled by catch_energy, so it reads as gloss.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 tint : source_color = vec3(1.0);
uniform float light_contrast = 0.45;     // how much the scene light shapes the eyeball (0 = flat)
uniform float wrap = 0.6;
uniform float shadow_amount = 0.5;
uniform float lid_shadow = 0.5;          // fake upper-lid shadow (surface tilting up, view space)
uniform vec3 lid_shadow_color : source_color = vec3(0.60, 0.48, 0.50);
uniform float edge_shade = 0.35;         // darkening toward the eyeball silhouette
uniform vec3 ambient : source_color = vec3(0.7);
// iris layout of the eye texture (MakeHuman eyeball UVs): two iris centres + radius, in UV
uniform vec2 iris_a = vec2(0.2965, 0.6972);
uniform vec2 iris_b = vec2(0.7089, 0.2969);
uniform float iris_radius = 0.183;
uniform vec2 catch_offset = vec2(0.07, -0.27);   // catchlight centre, in iris radii (x = screen right, y = screen down)
uniform float catch_radius = 0.135;              // in iris radii
uniform float catch_soft = 0.05;
uniform float catch_energy = 2.2;
uniform float halo_radius = 0.38;                // soft glow around the catchlight
uniform float halo_energy = 0.035;
uniform vec2 catch2_offset = vec2(-0.30, 0.34);  // small secondary catchlight (bounce), 0 energy = off
uniform float catch2_radius = 0.05;
uniform float catch2_energy = 0.35;
uniform float window_energy = 0.012;              // faint broad sky reflection over the upper iris
uniform float limbal = 0.0;                      // extra shader-side limbal darkening (texture already has a ring)
void fragment() {
	vec3 c = texture(albedo_tex, UV).rgb * tint;
	vec3 n = normalize(NORMAL);
	vec3 v = normalize(VIEW);
	vec2 da = (UV - iris_a) / iris_radius; vec2 db = (UV - iris_b) / iris_radius;
	vec2 d = dot(da, da) < dot(db, db) ? da : db;
	float r = length(d);
	c *= 1.0 - limbal * smoothstep(0.6, 1.0, r) * (1.0 - smoothstep(1.0, 1.08, r));
	float up = clamp(n.y * 1.6 - 0.05, 0.0, 1.0);
	c *= mix(vec3(1.0), lid_shadow_color, clamp(lid_shadow * 4.0 * up * up, 0.0, 1.0));
	c *= 1.0 - edge_shade * pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 2.0);
	ALBEDO = c;
	ROUGHNESS = 0.3; SPECULAR = 0.0;
	float k1 = length(d - catch_offset);
	float core = 1.0 - smoothstep(catch_radius - catch_soft, catch_radius + catch_soft, k1);
	float halo = halo_energy * exp(-k1 * k1 / (halo_radius * halo_radius));
	float k2 = length(d - catch2_offset);
	float c2 = catch2_energy * (1.0 - smoothstep(catch2_radius * 0.5, catch2_radius * 1.5, k2));
	float win = window_energy * smoothstep(0.3, -0.9, d.y) * (1.0 - smoothstep(0.85, 1.0, r));
	float inside = 1.0 - smoothstep(0.98, 1.05, r);
	EMISSION = c * ambient + vec3(catch_energy) * (core + (halo + c2 + win) * inside);
}
void light() {
	float ndl = dot(NORMAL, LIGHT);
	float d = clamp((ndl + wrap) / (1.0 + wrap), 0.0, 1.0);
	float att = mix(1.0, ATTENUATION, shadow_amount);
	DIFFUSE_LIGHT += mix(0.62, d * att, light_contrast) * LIGHT_COLOR / PI;
}
