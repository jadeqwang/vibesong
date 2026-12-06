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
// r28 eyeball fork: etex2_tex = clean eyeball texture (tmp/r28_eyeball/etex28.py: sclera continues smoothly over the old skin ring, no baked lid shadow), mixed in by etex2_amount.
// lid_* = head-space lid shading: the eyeball fragment's direction from its eye centre (eye_lx.. / eye_rx.., model space, picked by x sign) darkens towards the upper lid
// (lid_up, between lid_u0..lid_u1 of the up component), the lower lid (lid_lo, lid_l0..lid_l1 of the down component) and sideways into the socket (lid_side, lid_s0..lid_s1 of
// the sideways component), so the shading stays with the head while the eye turns (the old texture baked it at gaze 0). All 0 = r27 shader.
uniform sampler2D etex2_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float etex2_amount = 0.0;
uniform float eye_lx = 0.036;   // eye centres as floats (the viewer turns 3-arrays into Colors)
uniform float eye_ly = 1.4768;
uniform float eye_lz = 0.0605;
uniform float eye_rx = -0.0382;
uniform float eye_ry = 1.477;
uniform float eye_rz = 0.0626;
uniform float lid_up = 0.0;
uniform float lid_u0 = 0.25;
uniform float lid_u1 = 0.6;
uniform float lid_lo = 0.0;
uniform float lid_l0 = 0.3;
uniform float lid_l1 = 0.6;
uniform float lid_side = 0.0;
uniform float lid_s0 = 0.5;
uniform float lid_s1 = 0.9;
uniform float lid_dbg = 0.0;
// r28: yaw-gated iris lift: the 3/4 drawings' iris is lighter / warmer than the front one the eyeball texture was made from (mid-iris annulus rn in iris_r0..iris_r1 of the
// iris radius iris_rad (v units; u counts double) around (iris_lu, iris_lv) / (iris_ru, iris_rv)), multiplied by (iris_gr, iris_gg, iris_gb) from |yaw| iris_y0..iris_y1 deg.
// iris_amt 0 = r27.
uniform float iris_amt = 0.0;
uniform float iris_lu = 0.2391;
uniform float iris_lv = 0.5145;
uniform float iris_ru = 0.7503;
uniform float iris_rv = 0.5126;
uniform float iris_rad = 0.135;
uniform float iris_r0 = 0.45;
uniform float iris_r1 = 0.97;
uniform float iris_gr = 1.35;
uniform float iris_gg = 1.22;
uniform float iris_gb = 1.12;
uniform float iris_y0 = 6.0;
uniform float iris_y1 = 14.0;
// r28 ring fork: the 3/4 cards carry the drawn limbal ring but only at their drawn gaze (paint_lash clears their aperture with gaze error); there the eyeball's own
// iris edge shows (soft, light). ring_amt > 0 darkens an annulus rn in ring_r0..ring_r1 of the iris radius by ring_k (and lifts the mid iris by ring_mid) with weight =
// gaze error vs the card's drawn gaze (smoothstep ring_g0..ring_g1, same rule as paint_lash ap_g0/ap_g1; viewer passes gaze_vec) x yaw gate ring_y0..ring_y1 (fade out
// ring_y2..ring_y3). The scored views use the drawn gazes: unchanged. ring_amt 0 = r28wm.
uniform float ring_amt = 0.0;
uniform vec2 gaze_vec = vec2(0.0);
uniform vec2 gaze_q34_px = vec2(0.19, -9.585);
uniform vec2 gaze_q34_nx = vec2(0.993, 6.502);
uniform float ring_g0 = 2.0;
uniform float ring_g1 = 6.0;
uniform float ring_y0 = 6.0;
uniform float ring_y1 = 12.0;
uniform float ring_y2 = 45.0;
uniform float ring_y3 = 60.0;
uniform float ring_r0 = 0.84;
uniform float ring_r1 = 1.0;
uniform float ring_soft = 0.06;
uniform float ring_k = 0.45;
uniform float ring_mid = 0.0;
uniform float ring_m0 = 0.4;
uniform float ring_m1 = 0.8;
varying float rg;
varying float ig;
varying vec3 mpos;
uniform float hl2_u = 0.5;
uniform float hl2_v = 0.5;
uniform float hl2_r = 0.01;
uniform float hl2_yaw = -20.0;
uniform float blink_w = 0.0;   // r28 corner: per-shot blink weight from the viewer
// r29 blink: the painted eyeball (bk) is unshaded but the lid skin around it darkens at oblique yaw: bk colour x mix(1, b29_kd * (b29_kr, b29_kg, b29_kb), smoothstep(b29_ky0, b29_ky1, |yaw|)). b29_kd 1 = off (r28h2).
varying float b29y;
uniform float b29_kd = 1.0;
uniform float b29_kr = 1.0;   // per-channel tint with b29_kd (oblique lid skin is more saturated)
uniform float b29_kg = 1.0;
uniform float b29_kb = 1.0;
uniform float b29_ky0 = 20.0;
uniform float b29_ky1 = 55.0;
uniform float bk_amt = 0.0;    // r28 corner: > 0 paints the eyeball as shadowed lid skin once the closed-lid cards take over (eyeball seen past the half-closed lid mesh read as white slivers under the closed lash line)
uniform float bk_b0 = 0.44;
uniform float bk_b1 = 0.48;
uniform float bk_r = 0.55;
uniform float bk_g = 0.38;
uniform float bk_b = 0.31;
uniform float hl2_ax = 1.0;   // u stretch of the disc (the 3/4 warp squeezes u)
varying float hg;
varying float wa;
varying float wb;
uniform float w29_amt = 0.0;   // r29 eyeball fork: 0 = OFF (= r28h2). Forward push (m, head +z) of the globe's far side at oblique yaw (fills the lid opening)
uniform float w29_y0 = 40.0;
uniform float w29_y1 = 58.0;
uniform float w29_y2 = 78.0;
uniform float w29_y3 = 85.0;
uniform float w29_f0 = 0.0;
uniform float w29_f1 = 0.8;
uniform float w29_farw = 0.0;   // weight on the eye away from the camera
uniform float w29_up = 0.0;
uniform float w29_n0 = -0.35;   // nasal gate on the eye's own x (-sign(cx)*u.x): keeps the temporal side (thin lid corner) unpushed
uniform float w29_n1 = 0.15;
void vertex() {
	mpos = VERTEX;
	vec3 cz = (inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz;   // towards the camera, in model space (face axis = +z)
	float yaw = degrees(atan(cz.x, cz.z));
	b29y = abs(yaw);
	wa = warp_amount * clamp(yaw / warp_yaw_a, 0.0, 1.0); wb = warp_amount * clamp(yaw / warp_yaw_b, 0.0, 1.0);
	ig = iris_amt * smoothstep(iris_y0, iris_y1, abs(yaw));
	vec2 gdr = abs(yaw) < 10.35 ? vec2(0.0) : (yaw > 0.0 ? gaze_q34_px : gaze_q34_nx);
	rg = ring_amt * smoothstep(ring_g0, ring_g1, length(gaze_vec - gdr)) * smoothstep(ring_y0, ring_y1, abs(yaw)) * (1.0 - smoothstep(ring_y2, ring_y3, abs(yaw)));
	hg = hl2_amount * smoothstep(0.35, 0.9, yaw / hl2_yaw);   // nothing within ~7 deg of the front (the front drawing has one catchlight), full from ~18 deg
	if (w29_amt > 0.0) {   // r29 eyeball fork: at yaw w29_y0..w29_y3 the globe's FAR side (away from the camera; nasal on the near eye) is pushed forward (+z head) so it fills the lid opening (no socket lining past the globe)
		vec3 c29 = VERTEX.x >= 0.0 ? vec3(eye_lx, eye_ly, eye_lz) : vec3(eye_rx, eye_ry, eye_rz); vec3 u29 = normalize(VERTEX - c29);
		vec2 h29 = normalize(vec2(cz.x, cz.z) + vec2(1e-6, 0.0)); vec3 e29 = vec3(h29.y * sign(h29.x), 0.0, -abs(h29.x));   // image-horizontal, towards the back of the head
		float far29 = smoothstep(w29_f0, w29_f1, -dot(u29, e29));
		float near29 = step(0.0, yaw * c29.x);   // 1 = this eye is on the camera side
		float g29 = w29_amt * smoothstep(w29_y0, w29_y1, abs(yaw)) * (1.0 - smoothstep(w29_y2, w29_y3, abs(yaw))) * far29 * mix(w29_farw, 1.0, near29) * (1.0 - w29_up * smoothstep(0.2, 0.8, u29.y)) * smoothstep(w29_n0, w29_n1, -sign(c29.x) * u29.x);
		VERTEX += vec3(0.0, 0.0, g29);
	}
}
void fragment() {
	vec2 uv = UV;
	if (warp_amount > 0.0) { vec4 w = (texture(warp_tex, UV) - 0.5) * 2.0 * warp_scale; vec2 o = w.rg * wa + w.ba * wb; uv += vec2(o.x, -o.y); }
	ALBEDO = texture(albedo_tex, uv).rgb;
	if (etex2_amount > 0.0) { ALBEDO = mix(ALBEDO, texture(etex2_tex, uv).rgb, etex2_amount); }
	if (skin_fill > 0.0) { vec3 a1 = ALBEDO; float sat1 = max(a1.r, max(a1.g, a1.b)) - min(a1.r, min(a1.g, a1.b)); ALBEDO = mix(a1, sclera_col * 0.97, skin_fill * smoothstep(0.12, 0.2, sat1) * step(a1.b, a1.g) * step(a1.g, a1.r) * smoothstep(0.45, 0.6, dot(a1, vec3(0.333)))); }
	if (sclera_lift > 0.0) { vec3 a0 = ALBEDO; float lm = dot(a0, vec3(0.333)); float sat = max(a0.r, max(a0.g, a0.b)) - min(a0.r, min(a0.g, a0.b)); ALBEDO = mix(a0, max(a0, sclera_col), sclera_lift * smoothstep(0.55, 0.68, lm) * (1.0 - smoothstep(0.10, 0.16, sat))); }
	if (iris_amt > 0.0) { vec2 ic = uv.x < 0.5 ? vec2(iris_lu, iris_lv) : vec2(iris_ru, iris_rv); float rn = length((uv - ic) * vec2(2.0, 1.0)) / iris_rad;
		float w = ig * smoothstep(iris_r0 - 0.08, iris_r0 + 0.08, rn) * (1.0 - smoothstep(iris_r1 - 0.06, iris_r1 + 0.04, rn)); ALBEDO *= mix(vec3(1.0), vec3(iris_gr, iris_gg, iris_gb), w); }
	if (ring_amt > 0.0) { vec2 ic2 = uv.x < 0.5 ? vec2(iris_lu, iris_lv) : vec2(iris_ru, iris_rv); float rr = length((uv - ic2) * vec2(2.0, 1.0)) / iris_rad;
		float wr = rg * smoothstep(ring_r0 - ring_soft, ring_r0 + ring_soft, rr) * (1.0 - smoothstep(ring_r1 - ring_soft, ring_r1 + ring_soft, rr));
		float wm = rg * smoothstep(ring_m0 - 0.08, ring_m0 + 0.08, rr) * (1.0 - smoothstep(ring_m1 - 0.08, ring_m1 + 0.08, rr));
		ALBEDO *= (1.0 - ring_k * wr) * (1.0 + ring_mid * wm); }
	if (hl2_amount > 0.0) { float d = length((uv - vec2(hl2_u, hl2_v)) * vec2(2.0 / hl2_ax, 1.0)); ALBEDO = mix(ALBEDO, vec3(1.0), hg * smoothstep(hl2_r, hl2_r * 0.55, d)); }
	if (bk_amt > 0.0) { ALBEDO = mix(ALBEDO, vec3(bk_r, bk_g, bk_b) * mix(vec3(1.0), b29_kd * vec3(b29_kr, b29_kg, b29_kb), smoothstep(b29_ky0, b29_ky1, b29y)), bk_amt * smoothstep(bk_b0, bk_b1, blink_w)); }
	if (lid_up + lid_lo + lid_side + lid_dbg > 0.0) {
		vec3 c = mpos.x >= 0.0 ? vec3(eye_lx, eye_ly, eye_lz) : vec3(eye_rx, eye_ry, eye_rz); vec3 d = normalize(mpos - c); float sd = abs(d.x);
		float sh = 1.0 - lid_up * smoothstep(lid_u0, lid_u1, d.y) - lid_lo * smoothstep(lid_l0, lid_l1, -d.y) - lid_side * smoothstep(lid_s0, lid_s1, sd);
		ALBEDO *= max(sh, 0.0);
		if (lid_dbg > 0.5) { ALBEDO = d * 0.5 + 0.5; } if (lid_dbg > 1.5) { ALBEDO = fract(mpos * 10.0); } if (lid_dbg > 2.5) { ALBEDO = fract(mpos); } if (lid_dbg > 3.5) { ALBEDO = abs(mpos) * 0.1; }
	}
}
