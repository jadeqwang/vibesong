shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque;
// r15 painted skin: albedo x 2nd-order spherical-harmonic light in VIEW space (light rig follows the camera, like the turnaround).
// Identical to the shading model of the differentiable fit (work/jade_r15/tools/fitlib.py Scene.render): linear albedo * SH(n_view), output through a linear tonemap.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 sh[9];
uniform float light_amount = 1.0;   // 0 = flat (SH DC only), 1 = fitted light
void fragment() {
	vec3 n = normalize(NORMAL);
	if (!FRONT_FACING) n = -n;
	vec3 a = texture(albedo_tex, UV).rgb;
	vec3 s = sh[0] + light_amount * (sh[1] * n.y + sh[2] * n.z + sh[3] * n.x + sh[4] * n.x * n.y + sh[5] * n.y * n.z + sh[6] * (3.0 * n.z * n.z - 1.0) + sh[7] * n.x * n.z + sh[8] * (n.x * n.x - n.y * n.y));
	ALBEDO = a * max(s, vec3(0.0));
}
