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
uniform float aj_back = 0.0;
#ifdef AH_LEFT_HANDOVER
uniform float ah_transfer = 0.0;
uniform float ah_owner = 0.0;
varying float ah_open;
#endif
varying vec2 aj_wipe;
varying float aj_near;
uniform float aj_hold = 0.0;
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
uniform float e32_amt = 0.0;   // r32 eye fork: 0 = OFF (r31b1 bit for bit). Past the 3/4 -> side-card hand-over (|yaw| e32_y0..e32_y1) the NEAR eyeball is painted as lid skin e32_r/g/b (the side card carries the drawn eye; the bare globe/lining showed as a pale block in front of the drawn iris)
uniform float e32_y0 = 83.9;
uniform float e32_y1 = 84.1;
uniform float e32_r = 0.80;
uniform float e32_g = 0.50;
uniform float e32_b = 0.38;
uniform float e32_q = 0.0;   // r32: 0 = off. Before the side card (|yaw| e32_q0..e32_q1 ramp up to e32_y0) only the NEAR eye's NASAL globe (-sign(cx) * dir.x past e32_n0..e32_n1) gets the lid-skin paint (bare sclera in front of the 3/4 card's iris at yaw 76-84)
uniform float e32_q0 = 74.0;
uniform float e32_q1 = 80.0;
uniform float e32_n0 = 0.35;
uniform float e32_n1 = 0.55;
varying float e32w;
// r34 eye fork (r34e*): yaw-gated (|yaw| s34_y0..s34_y1 in, s34_y2..s34_y3 out) head-space upper-lid contact shadow on the eyeball (flat painted almond, not a glossy ball). s34_up 0 = OFF (r34x1 bit for bit)
uniform float s34_up = 0.0;
uniform float s34_u0 = 0.0;
uniform float s34_u1 = 0.35;
uniform float s34_lo = 0.0;
uniform float s34_l0 = 0.2;
uniform float s34_l1 = 0.5;
uniform float s34_y0 = 34.0;
uniform float s34_y1 = 46.0;
uniform float s34_y2 = 76.0;
uniform float s34_y3 = 78.5;
uniform vec3 s34_col = vec3(0.80, 0.70, 0.68);

#ifdef AB_OBLIQUE_IRIS
uniform float ab_weight = 0.0;
uniform bool ab_left = true;
uniform float ab_lower = 0.14;
uniform float ab_shift = 0.36;
uniform float ab_brush = 0.85;
uniform float ab_width = 1.0;
uniform float ab_pair = 1.0;

// The cleaned r37 atlas is still the sole colour source. Peel the localized
// upper reflection from that eye's pigment using its unlit inferior sector.
vec3 ab_pigment(vec2 q, vec2 center, vec2 radius, vec2 glint, vec3 painted) {
    float d = length((q - glint) / vec2(1.07, 0.94));
    if (d >= 0.53) return painted;
    float luma = dot(painted, vec3(0.2126, 0.7152, 0.0722));
    float hot = smoothstep(0.008, 0.047, luma) * (1.0 - smoothstep(0.29, 0.45, d));
    float veil = (1.0 - smoothstep(0.26, 0.53, d)) * (1.0 - smoothstep(0.55, 0.72, length(q))) * smoothstep(0.01, 0.12, -q.y);
    vec3 under = texture(etex2_tex, center + vec2(q.x, -q.y) * radius).rgb;
    return mix(painted, under, max(hot, veil));
}

vec3 ab_iris(vec2 coords, vec3 painted) {
    bool first = coords.x < 0.5;
    vec2 center = first ? vec2(iris_lu, iris_lv) : vec2(iris_ru, iris_rv);
    vec2 radius = iris_rad * vec2(0.5, 1.0);
    vec2 q = (coords - center) / radius;
    if (length(q) > 1.37) return painted;

    // Only transport the inferior limbus. The upper edge and pupil stay put.
    bool near_eye = (ab_left == first);
    float travel = (near_eye ? 1.0 : 0.45) * ab_weight * ab_lower * smoothstep(0.10, 0.94, q.y) * smoothstep(0.57, 0.86, length(q));
    travel *= 1.0 - smoothstep(1.01, 1.07, length(q - vec2(0.0, travel)));
    if (travel > 0.0) {
        q.y -= travel;
        painted = texture(etex2_tex, center + radius * q).rgb;
    }
    vec2 glint = first ? vec2(-0.184, -0.424) : vec2(0.183, -0.465);
    float side = ab_left ? 1.0 : -1.0;
    float dx = near_eye ? ab_shift * (ab_left ? 0.88 : 1.31) : 0.15;
    vec2 shift = vec2(side * dx, ab_left ? (near_eye ? 0.13 : 0.045) : 0.005);
    vec2 offset = q - (glint + ab_weight * shift);
    vec3 pigment = ab_pigment(q, center, radius, glint, painted);
    if (length(offset) > 0.59) return pigment;
    // Move the original reflection continuously. Its softer edge resolves into
    // the painted mark at the SAME center; the transition has a single peak.
    vec2 source_q = glint + offset;
    vec3 donor = texture(etex2_tex, center + radius * source_q).rgb;
    vec3 reflection = donor - ab_pigment(source_q, center, radius, glint, donor);
    float footprint = ab_width * (near_eye ? (ab_left ? 1.14 : 1.0) : 1.24);
    float brush_distance = length(vec2(offset.x + 0.13 * offset.y, offset.y) / (vec2(0.164, 0.132) * footprint));
    float brush = 1.0 - smoothstep(0.72, 1.18, brush_distance);
    vec3 dab = mix(pigment, vec3(0.93, 0.91, 0.88), brush);
    return mix(pigment + reflection, dab, ab_weight * ab_brush);
}
#endif

void vertex() {
	mpos = VERTEX;
	vec3 cz = (inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz;   // towards the camera, in model space (face axis = +z)
	float yaw = degrees(atan(cz.x, cz.z));
	b29y = abs(yaw);
	if (e32_amt > 0.0) {
		vec3 c32 = VERTEX.x >= 0.0 ? vec3(eye_lx, eye_ly, eye_lz) : vec3(eye_rx, eye_ry, eye_rz); vec3 u32 = normalize(VERTEX - c32);
		float n32 = e32_q * smoothstep(e32_q0, e32_q1, abs(yaw)) * smoothstep(e32_n0, e32_n1, -sign(c32.x) * u32.x);
		e32w = e32_amt * max(smoothstep(e32_y0, e32_y1, abs(yaw)), n32) * step(0.0, yaw * VERTEX.x);
	} else { e32w = 0.0; }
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
		float g29 = w29_amt * smoothstep(w29_y0, w29_y1, abs(yaw)) * (1.0 - smoothstep(mix(w29_y2,84.05,near29*aj_hold*(1.0-smoothstep(.08,.44,blink_w))), w29_y3, abs(yaw))) * far29 * mix(w29_farw, 1.0, near29) * (1.0 - w29_up * smoothstep(0.2, 0.8, u29.y)) * smoothstep(w29_n0, w29_n1, -sign(c29.x) * u29.x);
		VERTEX += vec3(0.0, 0.0, g29);
	}
    vec3 aj_dir=normalize(transpose(MODEL_NORMAL_MATRIX)*INV_VIEW_MATRIX[2].xyz);
    float aj_a=abs(degrees(atan(aj_dir.x,aj_dir.z)));
    float transverse=dot(VERTEX-vec3(sign(aj_dir.x)*.040,1.477,.088),normalize(vec3(aj_dir.z,0.0,-aj_dir.x)))*sign(aj_dir.x);
    aj_wipe=vec2((aj_a-77.4)/3.6,clamp(.5+transverse/.038,0.0,1.0));
#ifdef AH_LEFT_HANDOVER
    ah_open=0.0;
    if(ah_transfer>0.0 && VERTEX.x>0.0 && aj_dir.x>0.0 && aj_a>74.0 && aj_a<92.0) {
        ah_open = ah_transfer*(1.0-smoothstep(.05,.40,blink_w));
        aj_wipe=vec2(ah_owner,.50);
    }
#endif
    aj_near=step(0.0,VERTEX.x*aj_dir.x);

}
void fragment() {
	vec2 uv = UV;
	if (warp_amount > 0.0) { vec4 w = (texture(warp_tex, UV) - 0.5) * 2.0 * warp_scale; vec2 o = w.rg * wa + w.ba * wb; uv += vec2(o.x, -o.y); }
	ALBEDO = texture(albedo_tex, uv).rgb;
	if (etex2_amount > 0.0) { ALBEDO = mix(ALBEDO, texture(etex2_tex, uv).rgb, etex2_amount); }
#ifdef AB_OBLIQUE_IRIS
	ALBEDO = ab_iris(uv, ALBEDO);
#endif
	if (skin_fill > 0.0) { vec3 a1 = ALBEDO; float sat1 = max(a1.r, max(a1.g, a1.b)) - min(a1.r, min(a1.g, a1.b)); ALBEDO = mix(a1, sclera_col * 0.97, skin_fill * smoothstep(0.12, 0.2, sat1) * step(a1.b, a1.g) * step(a1.g, a1.r) * smoothstep(0.45, 0.6, dot(a1, vec3(0.333)))); }
	if (sclera_lift > 0.0) { vec3 a0 = ALBEDO; float lm = dot(a0, vec3(0.333)); float sat = max(a0.r, max(a0.g, a0.b)) - min(a0.r, min(a0.g, a0.b)); ALBEDO = mix(a0, max(a0, sclera_col), sclera_lift * smoothstep(0.55, 0.68, lm) * (1.0 - smoothstep(0.10, 0.16, sat))); }
	if (iris_amt > 0.0) { vec2 ic = uv.x < 0.5 ? vec2(iris_lu, iris_lv) : vec2(iris_ru, iris_rv); float rn = length((uv - ic) * vec2(2.0, 1.0)) / iris_rad;
		float w = ig * smoothstep(iris_r0 - 0.08, iris_r0 + 0.08, rn) * (1.0 - smoothstep(iris_r1 - 0.06, iris_r1 + 0.04, rn)); ALBEDO *= mix(vec3(1.0), vec3(iris_gr, iris_gg, iris_gb), w); }
	if (ring_amt > 0.0) { vec2 ic2 = uv.x < 0.5 ? vec2(iris_lu, iris_lv) : vec2(iris_ru, iris_rv); float rr = length((uv - ic2) * vec2(2.0, 1.0)) / iris_rad;
		float wr = rg * smoothstep(ring_r0 - ring_soft, ring_r0 + ring_soft, rr) * (1.0 - smoothstep(ring_r1 - ring_soft, ring_r1 + ring_soft, rr));
		float wm = rg * smoothstep(ring_m0 - 0.08, ring_m0 + 0.08, rr) * (1.0 - smoothstep(ring_m1 - 0.08, ring_m1 + 0.08, rr));
		ALBEDO *= (1.0 - ring_k * wr) * (1.0 + ring_mid * wm); }
#ifdef AB_OBLIQUE_IRIS
	if (hl2_amount > 0.0) {
		float move = ab_weight * ab_pair;
		vec2 center = vec2(hl2_u, hl2_v) + move * iris_rad * vec2(0.160, 0.235);
		float radius = hl2_r * mix(1.0, 0.65, move);
		float distance_uv = length((uv - center) * vec2(2.0 / hl2_ax, 1.0));
		ALBEDO = mix(ALBEDO, vec3(1.0), hg * mix(1.0, 0.77, move) * (1.0-smoothstep(radius*0.55, radius, distance_uv)));
	}
#else
	if (hl2_amount > 0.0) { float d = length((uv - vec2(hl2_u, hl2_v)) * vec2(2.0 / hl2_ax, 1.0)); ALBEDO = mix(ALBEDO, vec3(1.0), hg * smoothstep(hl2_r, hl2_r * 0.55, d)); }
#endif
	if (bk_amt > 0.0) { ALBEDO = mix(ALBEDO, vec3(bk_r, bk_g, bk_b) * mix(vec3(1.0), b29_kd * vec3(b29_kr, b29_kg, b29_kb), smoothstep(b29_ky0, b29_ky1, b29y)), bk_amt * smoothstep(bk_b0, bk_b1, blink_w)); }
	if (lid_up + lid_lo + lid_side + lid_dbg > 0.0) {
		vec3 c = mpos.x >= 0.0 ? vec3(eye_lx, eye_ly, eye_lz) : vec3(eye_rx, eye_ry, eye_rz); vec3 d = normalize(mpos - c); float sd = abs(d.x);
		float sh = 1.0 - lid_up * smoothstep(lid_u0, lid_u1, d.y) - lid_lo * smoothstep(lid_l0, lid_l1, -d.y) - lid_side * smoothstep(lid_s0, lid_s1, sd);
		ALBEDO *= max(sh, 0.0);
		if (lid_dbg > 0.5) { ALBEDO = d * 0.5 + 0.5; } if (lid_dbg > 1.5) { ALBEDO = fract(mpos * 10.0); } if (lid_dbg > 2.5) { ALBEDO = fract(mpos); } if (lid_dbg > 3.5) { ALBEDO = abs(mpos) * 0.1; }
	}
	if (s34_up + s34_lo > 0.0) {
		vec3 c34 = mpos.x >= 0.0 ? vec3(eye_lx, eye_ly, eye_lz) : vec3(eye_rx, eye_ry, eye_rz); vec3 d34 = normalize(mpos - c34);
		float g34 = smoothstep(s34_y0, s34_y1, b29y) * (1.0 - smoothstep(s34_y2, s34_y3, b29y));
		float w34 = g34 * clamp(s34_up * smoothstep(s34_u0, s34_u1, d34.y) + s34_lo * smoothstep(s34_l0, s34_l1, -d34.y), 0.0, 1.0);
		ALBEDO *= mix(vec3(1.0), s34_col, w34);
	}
	if (e32_amt > 0.0) { ALBEDO = mix(ALBEDO, vec3(e32_r, e32_g, e32_b), e32w); }
if (aj_back>0.0) {
        float reveal=smoothstep(aj_wipe.y-.055,aj_wipe.y+.055,aj_wipe.x);
#ifdef AH_LEFT_HANDOVER
        float back=smoothstep(.65,1.0,reveal);
        if(ah_open>0.0) back=mix(back,smoothstep(.993,1.0,reveal),ah_open);
        ALBEDO=mix(ALBEDO,vec3(.87,.426,.275),aj_back*aj_near*back*(1.0-smoothstep(.38,.455,blink_w)));
#else
        ALBEDO=mix(ALBEDO,vec3(.87,.426,.275),aj_back*aj_near*smoothstep(.65,1.0,reveal)*(1.0-smoothstep(.38,.455,blink_w)));
#endif
    }
}
