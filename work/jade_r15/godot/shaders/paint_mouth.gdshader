shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque;
// r20 painted mouth parts (teeth, tongue), used when the look file gives the material {"shader": "paint_mouth"}: flat authored colour like the painted skin,
// a little form shading from the view-space normal (tooth gaps, tongue roundness) and a falloff into the dark cavity by UV.x = depth behind the part's front (0..1,
// written by tools/mouth20_bl.py). Unlit: the mouth must not react to the engine lights the painted face ignores.
uniform sampler2D albedo_tex : source_color;   // unused (set by the viewer for every material)
uniform vec4 base_tint : source_color = vec4(1.0);   // unused
uniform vec3 col : source_color = vec3(0.83, 0.75, 0.71);
uniform vec3 dark : source_color = vec3(0.17, 0.05, 0.03);
uniform float form = 0.25;        // darkening of surfaces turned away from the camera
uniform float form_pow = 1.5;
uniform float depth0 = 0.0;       // UV.x where the falloff starts / ends
uniform float depth1 = 1.0;
uniform float depth_amount = 1.0;
uniform float groove = 0.0;       // r21: darkening along the median line UV.y = 0.5 (tongue groove); 0 = off
uniform float groove_w = 0.07;
uniform float sheen = 0.0;        // r21: soft wet highlight on surfaces facing up-forward; 0 = off
uniform vec3 gum_col : source_color = vec3(0.80, 0.42, 0.40);
uniform float gum_amount = 0.0;   // r22: parts with UV.y > 0.75 (gums of the library teeth) take gum_col; 0 = off (m5 exactly)
uniform float sep_amount = 0.0;   // r23: darkening of each tooth's side edges (uv.y = 0.4 + 0.3 * s, s = -1..1 across the tooth, tools/sock24.py toothuv); 0 = off (n5 exactly)
uniform float sep_w = 0.55;       // |s| where the darkening starts (full at 1)
uniform float side_amount = 0.0;  // r24 mouth: 0 = OFF (default, q10b bit for bit). Fade into `dark` towards the part's sides (|UV.y - 0.5| from side_w to 0.5): the drawn tongue is lit in the middle and lost in shadow at the sides
uniform float side_w = 0.3;
void fragment() {
	float f = pow(clamp(abs(normalize(NORMAL).z), 0.0, 1.0), form_pow);
	vec3 c = mix(col, gum_col, gum_amount * step(0.75, UV.y)) * mix(1.0 - form, 1.0, f);
	float gy = (UV.y - 0.5) / groove_w; c *= 1.0 - groove * exp(-gy * gy);
	c += sheen * pow(clamp(normalize(NORMAL).y * 0.8 + normalize(NORMAL).z * 0.6, 0.0, 1.0), 6.0);
	if (sep_amount > 0.0 && UV.y < 0.75) c *= 1.0 - sep_amount * smoothstep(sep_w, 1.0, abs((UV.y - 0.4) / 0.3));
	if (side_amount > 0.0) c = mix(c, dark, side_amount * smoothstep(side_w, 0.5, abs(UV.y - 0.5)));
	ALBEDO = mix(c, dark, depth_amount * smoothstep(depth0, depth1, UV.x));
}
