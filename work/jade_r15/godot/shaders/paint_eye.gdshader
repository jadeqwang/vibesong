shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque;
// r15 painted eye: texture as fitted (iris, sclera, lid shadow and catchlights are in the texture)
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
// r22 eyes (Jade; tools/iriswarp23.py): view-dependent iris warp. warp_tex RG / BA = uv offset (du, dv up) that makes the eyeball show the ROUND drawn iris of the 3/4 drawing
// at camera yaw warp_yaw_a / warp_yaw_b (deg from the face axis, model space); scaled linearly from 0 at the front to 1 at that yaw, held beyond. warp_amount 0 = r21 shader.
uniform sampler2D warp_tex : filter_linear, repeat_disable;
uniform float warp_amount = 0.0;
uniform float warp_scale = 0.1;
uniform float warp_yaw_a = 20.0;
uniform float warp_yaw_b = -20.0;
// r25 eyes: second, smaller catchlight that the right-3/4 drawing shows beside the main one on her right eye only (front / left 3/4 have one): a soft disc at texture uv
// (hl2_u, hl2_v), radius hl2_r (in v units; u is scaled by the 2:1 texture), faded in with camera yaw between 35 % and 90 % of hl2_yaw (deg). hl2_amount 0 = r24 shader.
// r27 (Opus): sclera_lift > 0 pulls the painted sclera (light, unsaturated texels) towards sclera_col: the eye cards' drawn white covers it in the drawn views, but where
// r27's paint_lash aperture clear shows the eyeball (oblique yaw, gaze away from the drawn gaze) its baked lid-shadow grey read dirty. 0 = r26.
uniform float sclera_lift = 0.0;
uniform vec3 sclera_col = vec3(0.88, 0.85, 0.83);
uniform float skin_fill = 0.0;   // r27: > 0 paints the eyeball's skin-coloured outer ring (normally under the lids) as sclera: it showed as a pale seam at yaw 65-70 / strong gaze
uniform float hl2_amount = 0.0;
uniform float hl2_u = 0.5;
uniform float hl2_v = 0.5;
uniform float hl2_r = 0.01;
uniform float hl2_yaw = -20.0;
uniform float hl2_ax = 1.0;   // u stretch of the disc (the 3/4 warp squeezes u)
varying float hg;
varying float wa;
varying float wb;
void vertex() {
	vec3 cz = (inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz;   // towards the camera, in model space (face axis = +z)
	float yaw = degrees(atan(cz.x, cz.z));
	wa = warp_amount * clamp(yaw / warp_yaw_a, 0.0, 1.0); wb = warp_amount * clamp(yaw / warp_yaw_b, 0.0, 1.0);
	hg = hl2_amount * smoothstep(0.35, 0.9, yaw / hl2_yaw);   // nothing within ~7 deg of the front (the front drawing has one catchlight), full from ~18 deg
}
void fragment() {
	vec2 uv = UV;
	if (warp_amount > 0.0) { vec4 w = (texture(warp_tex, UV) - 0.5) * 2.0 * warp_scale; vec2 o = w.rg * wa + w.ba * wb; uv += vec2(o.x, -o.y); }
	ALBEDO = texture(albedo_tex, uv).rgb;
	if (skin_fill > 0.0) { vec3 a1 = ALBEDO; float sat1 = max(a1.r, max(a1.g, a1.b)) - min(a1.r, min(a1.g, a1.b)); ALBEDO = mix(a1, sclera_col * 0.97, skin_fill * smoothstep(0.12, 0.2, sat1) * step(a1.b, a1.g) * step(a1.g, a1.r) * smoothstep(0.45, 0.6, dot(a1, vec3(0.333)))); }
	if (sclera_lift > 0.0) { vec3 a0 = ALBEDO; float lm = dot(a0, vec3(0.333)); float sat = max(a0.r, max(a0.g, a0.b)) - min(a0.r, min(a0.g, a0.b)); ALBEDO = mix(a0, max(a0, sclera_col), sclera_lift * smoothstep(0.55, 0.68, lm) * (1.0 - smoothstep(0.10, 0.16, sat))); }
	if (hl2_amount > 0.0) { float d = length((uv - vec2(hl2_u, hl2_v)) * vec2(2.0 / hl2_ax, 1.0)); ALBEDO = mix(ALBEDO, vec3(1.0), hg * smoothstep(hl2_r, hl2_r * 0.55, d)); }
}
