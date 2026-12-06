shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;
// r17 authored eye cards: RGBA cut from the turnaround, unlit, alpha-blended over skin and eye.
// Each card's vertex normal is the direction it was drawn from. floor(UV.x) = card kind:
//   0 front card (r17: fades out as the camera goes side-on), 1 side-eye card (drawn profile eye, shows only within ~30 deg of pure profile),
//   2 per-view 3/4 card and 3 front card in per-view mode (r2): tent weight on the HORIZONTAL angle between camera and drawing direction,
//   full at the drawing's own angle, zero tent_deg away, so neighbouring drawings cross-fade and each scored view shows its own drawing.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_disable;
// Jade r20: winner-takes-all hand-over instead of a tent (two half-shown drawings ghost: the cards reach over the iris top). Front card (kind 3) is full within
// swap_deg - swap_blend of the front and gone by swap_deg + swap_blend; a 3/4 card (kind 2) stores a normal pushed out to q34_axis_deg (40) and is full within
// q34_half_deg - swap_blend of it (= camera yaw ~13..67 deg on its side), so the hand-over happens once, half-way between the drawings (20.7 deg / 2).
uniform float swap_deg = 10.35;
uniform float swap_blend = 2.5;
uniform float q34_half_deg = 29.65;
// r20: the eyeball pokes through the open-eye cards when the gaze turns (expressions): pale flake over the outer upper lashes. Per-view cards are depth-tested as if
// depth_pull_m nearer the camera (screen position unchanged).
uniform float depth_pull_m = 0.0025;
// r27 (Opus, Jade "weirdness in the eyes in some views"): defaults = r26 behaviour. side_mode 1 = ONE hand-over per pair of card sets on the head-relative camera
// yaw (signed, model space, follows head turns): front -> 3/4 at swap_deg (blend swap_blend), 3/4 -> side card at side_yaw_deg (blend side_blend), so the 3/4 and
// profile cards never overlap (r26: 3/4 cards held to yaw 72 while the side card, gated on the 3D dot, came in from yaw ~53 = doubled iris at yaw 55-70).
// only_kind >= 0 renders one card kind alone (debug). k0_lo / k0_hi: kind-0 fade on the 3D dot (r26 0.30 / 0.50).
uniform float side_mode = 0.0;
uniform float side_yaw_deg = 72.0;
uniform float side_blend = 2.5;
uniform float side_yaw_r = 93.0;
uniform float side_yaw_l = 86.2;
uniform float k0_lo = 0.30;
uniform float k0_hi = 0.50;
uniform float only_kind = -1.0;
// r27: x_blink weight of the shot (viewer.gd). bw_on 1: blink cards (kind 0) only from bw_c0..bw_c1 (half-risen they poked through the lid as skin fragments),
// open-eye cards fade bw_o0..bw_o1.
uniform float blink_w = 0.0;
uniform float bw_on = 0.0;
uniform float bw_c0 = 0.80;
uniform float bw_c1 = 0.95;
uniform float bw_o0 = 0.55;
uniform float bw_o1 = 0.75;
uniform float bw_ap0 = 0.03;   // bw_on: open cards' eye opening (aperture mask) cleared from bw_ap0..bw_ap1 of blink (the cards ride down with the lid rim; their drawn white / iris slid over the lid)
uniform float bw_ap1 = 0.15;
// r28 blink (bw_on only; bw_lk1 <= bw_lk0 = off, the r27oeB look): while blinking, open cards (kinds 1-3) keep only their LASH texels (dark: luminance below
// bw_l0..bw_l1); their drawn skin is cleared from bw_lk0..bw_lk1 of blink_w so the lid skin (paint_skin lid term) shows instead of torn card skin.
uniform float bw_lk0 = 0.0;
uniform float bw_lk1 = -1.0;
uniform float bw_l0 = 0.18;
uniform float bw_l1 = 0.32;
uniform float bw_ks0 = 2.0;   // r28: closed cards (kind 0) keep only their lash texels below bw_ks0..bw_ks1 of blink_w (default 2 = off)
uniform float bw_ks1 = 3.0;
// r29 blink: closed cards (kind 0) fade in on blink_w from bw_c0..bw_c1 near the front but from b29_pc0..b29_pc1 at head-relative camera yaw past b29_py0..b29_py1
// (profile: the early lid-riding closed lash hangs in front of the face). b29_pc1 <= b29_pc0 = off (r28h2).
uniform float b29_pc0 = 0.0;
uniform float b29_pc1 = -1.0;
uniform float b29_py0 = 66.0;
uniform float b29_py1 = 72.0;
uniform float b29_po0 = 0.46;   // r29: open cards fade out at b29_po0..b29_po1 in the profile window (r28h2 timing)
uniform float b29_po1 = 0.47;
varying float lkw;
// r27: kind 0 = the closed-lid (blink) cards, the ONLY closed-lid paint: r26 faded them out by yaw ~60-72 (3D dot 0.30-0.50) so a profile blink showed the bare grey
// lid mesh. side_mode 1: near eye keeps its blink card to k0_near1 deg of head yaw; the far eye (behind the nose) fades k0_far0..k0_far1 (its card stuck out past the nose).
// r27 silhouette fade: a card vertex whose head-ellipsoid normal (centre sil_c, radii sil_r, model space) turns away from the camera fades out (sil_lo..sil_hi of the
// dot): the far eye's cards were seen past the cheek / temple silhouette as a striped strip. sil_amt 0 = off.
uniform float sil_amt = 0.0;
uniform vec3 sil_c = vec3(0.0, 1.48, 0.03);
uniform vec3 sil_r = vec3(0.08, 0.11, 0.105);
uniform float sil_lo = 0.02;
uniform float sil_hi = 0.16;
uniform float k0_near0 = 100.0;
uniform float k0_near1 = 110.0;
uniform float k0_far0 = 42.0;
uniform float k0_far1 = 52.0;
uniform float fade_gain = 1.0;
// r27: aperture clear. ap_tex (atlas-sized mask, white = the drawn eye opening: sclera + drawn iris ring, from Astra's trace) is cut out of the 3/4 cards as the
// camera yaw goes from ap_y0 to ap_y1 (the drawn white / iris ring stop matching the 3D eyeball past ~45 deg: white streaks, second iris outline), so the 3D
// eyeball shows through and the card keeps only lashes, lid rim and skin. ap_amt 0 = off (r26).
uniform sampler2D ap_tex : filter_linear, repeat_disable;
uniform float ap_amt = 0.0;
// r27: the gaze-error clear uses its own (eroded) mask ap_gz_tex so the card keeps its drawn white rim along the lids (the eyeball's sclera band ends in a hard step there)
uniform sampler2D ap_gz_tex : filter_linear, repeat_disable;
uniform float ap_g_own = 0.0;
varying float apg;
uniform float ap_y0 = 40.0;
uniform float ap_y1 = 52.0;
uniform float ap_in0 = -100.0;
uniform float ap_in1 = -99.0;
uniform float front_extra = 0.0;   // r27: front card held this many deg past swap_deg so the front -> 3/4 hand-over never leaves a gap (r26 at yaw 10: both half gone = muted lashes)
uniform float gaze_deg = 0.0;   // set per shot by viewer.gd from the LeftEye pose (deg)
uniform vec2 gaze_vec = vec2(0.0);   // r27: LeftEye pose (deg), set per shot by viewer.gd
// drawn gaze of each card set (the fit's solved gaze of its turnaround view): front (0, 0); 3/4 card with normal +x = head_q34_l, -x = head_q34_r
uniform vec2 gaze_q34_px = vec2(0.19, -9.585);
uniform vec2 gaze_q34_nx = vec2(0.993, 6.502);
uniform float ap_g0 = 2.0;
uniform float ap_g1 = 6.0;
uniform float ap_k1 = 0.0;
uniform float ap_k1_y0 = 74.0;
uniform float ap_k1_y1 = 80.0;
varying float apc;
varying float fade;
// r30 eyes (e30_*): closed-card (kind 0) lash thinning off the front: the closed lash drawn from the front reads as a thick bushy strip at head yaw 55-90.
// alpha -> mix(a, smoothstep(e30_kt, 1, a), e30_ka * smoothstep(e30_ky0, e30_ky1, |head yaw|)). e30_ka 0 = OFF (r29bx bit for bit).
uniform float e30_ka = 0.0;
uniform float e30_kt = 0.5;
uniform float e30_ky0 = 45.0;
uniform float e30_ky1 = 65.0;
varying float e30k;
varying flat float kind;
void vertex() {
	e30k = 0.0;
	if (e30_ka > 0.0 && floor(UV.x) < 0.5) { vec3 c30 = normalize(INV_VIEW_MATRIX[2].xyz); vec3 cm30 = normalize(transpose(MODEL_NORMAL_MATRIX) * c30); e30k = e30_ka * smoothstep(e30_ky0, e30_ky1, abs(degrees(atan(cm30.x, cm30.z)))); }
	vec3 n = normalize(MODEL_NORMAL_MATRIX * NORMAL); vec3 c = normalize(INV_VIEW_MATRIX[2].xyz);   // camera +z = towards the viewer (CAMERA_DIRECTION_WORLD has the opposite sign with this ortho camera)
	float d = dot(n, c);
	kind = floor(UV.x);
	apc = 0.0; apg = 0.0;
	vec2 nh = normalize(n.xz + vec2(1e-6)); vec2 ch = normalize(c.xz + vec2(1e-6));
	float ang = degrees(acos(clamp(dot(nh, ch), -1.0, 1.0)));
	float tent = kind > 2.5 ? 1.0 - smoothstep(swap_deg - swap_blend, swap_deg + swap_blend, ang) : 1.0 - smoothstep(q34_half_deg - swap_blend, q34_half_deg + swap_blend, ang);
	{ vec4 pv = MODELVIEW_MATRIX * vec4(VERTEX, 1.0); vec4 p0 = PROJECTION_MATRIX * pv; vec4 p1 = PROJECTION_MATRIX * (pv + vec4(0.0, 0.0, kind > 1.5 ? depth_pull_m : 0.0, 0.0)); POSITION = vec4(p0.xy, p1.z / p1.w * p0.w, p0.w); }   // POSITION must be written for every vertex once it is written at all
	fade = kind < 0.5 ? smoothstep(k0_lo, k0_hi, d) : (kind < 1.5 ? smoothstep(0.80, 0.93, d) : tent);
	if (side_mode > 0.5 && kind > 0.5 && kind < 2.5) {
		// signed head-relative camera yaw on this card's side: positive = camera further out than the card's own drawing direction
		vec3 nm = normalize(NORMAL); vec3 cm = normalize(transpose(MODEL_NORMAL_MATRIX) * c);
		float side = nm.x >= 0.0 ? 1.0 : -1.0;
		float a_n = degrees(atan(nm.x, nm.z)); float a_c = degrees(atan(cm.x, cm.z));
		float da = a_c - a_n; da = da - 360.0 * floor((da + 180.0) / 360.0);
		float s_ang = da * side;
		if (kind < 1.5) {
			float yaw_abs = (side > 0.0 ? side_yaw_r : side_yaw_l) + s_ang;   // camera yaw on this side, 0 = front, 90 = profile
			fade = smoothstep(side_yaw_deg - side_blend, side_yaw_deg + side_blend, yaw_abs) * (1.0 - smoothstep(125.0, 135.0, yaw_abs));
			apc = ap_k1 * (1.0 - smoothstep(ap_k1_y0, ap_k1_y1, yaw_abs));
		} else {
			float yaw_abs = abs(a_n) + s_ang;
			apc = ap_amt * max(smoothstep(ap_y0, ap_y1, yaw_abs), 1.0 - smoothstep(ap_in0, ap_in1, yaw_abs));
			fade = (1.0 - smoothstep(q34_half_deg - swap_blend, q34_half_deg + swap_blend, -s_ang)) * (1.0 - smoothstep(side_yaw_deg - side_blend, side_yaw_deg + side_blend, yaw_abs));
		}
	}
	if (side_mode > 0.5 && kind < 0.5) {
		vec3 cm0 = normalize(transpose(MODEL_NORMAL_MATRIX) * c); float yc = degrees(atan(cm0.x, cm0.z));
		bool far_eye = VERTEX.x * yc < 0.0;
		fade = far_eye ? 1.0 - smoothstep(k0_far0, k0_far1, abs(yc)) : 1.0 - smoothstep(k0_near0, k0_near1, abs(yc));
	}
	if (side_mode > 0.5 && kind > 2.5) fade = 1.0 - smoothstep(swap_deg + front_extra - swap_blend, swap_deg + front_extra + swap_blend, ang);
	if (kind > 1.5) {   // gaze error vs the gaze the card was drawn with: the drawn white / iris ring only fit the 3D iris there
		vec2 gd = kind > 2.5 ? vec2(0.0) : (NORMAL.x >= 0.0 ? gaze_q34_px : gaze_q34_nx);
		float gcl = ap_amt * smoothstep(ap_g0, ap_g1, length(gaze_vec - gd));
		if (ap_g_own > 0.5) apg = gcl; else apc = max(apc, gcl);
	}
	if (sil_amt > 0.0 && kind < 0.5) {   // blink cards only (on the open-eye cards it thinned the far eye's lashes at the scored 3/4 view)
		vec3 en = normalize(MODEL_NORMAL_MATRIX * ((VERTEX - sil_c) / (sil_r * sil_r)));
		fade *= 1.0 - sil_amt * (1.0 - smoothstep(sil_lo, sil_hi, dot(en, c)));
	}
	if (bw_on > 0.5 && kind > 0.5) apc = max(apc, ap_amt * smoothstep(bw_ap0, bw_ap1, blink_w));
	lkw = (bw_on > 0.5 && kind > 0.5 && bw_lk1 > bw_lk0) ? smoothstep(bw_lk0, bw_lk1, blink_w) : 0.0;
	if (bw_on > 0.5 && kind < 0.5 && bw_ks0 < 1.5) lkw = 1.0 - smoothstep(bw_ks0, bw_ks1, blink_w);
	if (bw_on > 0.5) { float c0e = bw_c0, c1e = bw_c1;
		float o0e = bw_o0, o1e = bw_o1;
		if (b29_pc1 > b29_pc0) { vec3 cmb = normalize(transpose(MODEL_NORMAL_MATRIX) * c); float pw = smoothstep(b29_py0, b29_py1, abs(degrees(atan(cmb.x, cmb.z)))); c0e = mix(bw_c0, b29_pc0, pw); c1e = mix(bw_c1, b29_pc1, pw); o0e = mix(bw_o0, b29_po0, pw); o1e = mix(bw_o1, b29_po1, pw); }
		fade *= kind < 0.5 ? smoothstep(c0e, c1e, blink_w) : 1.0 - smoothstep(o0e, o1e, blink_w); }
	if (only_kind > -0.5 && abs(kind - only_kind) > 0.5) fade = 0.0;
	fade = clamp(fade * fade_gain, 0.0, 1.0);
}
// r28 aperture fork: the gaze-error clear keeps the drawn white rim (ap_tex minus the eroded ap_gz_tex) along the lids; the drawn white is greyer than the
// lifted 3D sclera, so the rim read as a grey crescent band at yaw 15-30 gaze 0. rim_gain lifts light rim texels (lum > rim_l0..rim_l1) toward the 3D white,
// rim_fade lets the 3D sclera show through the rim. Both 0 / 1 = r28c3 look.
uniform float rim_gain = 1.0;
uniform float rim_fade = 0.0;
uniform float rim_l0 = 0.45;
uniform float rim_l1 = 0.6;
void fragment() { vec4 t = texture(albedo_tex, vec2(UV.x - kind, UV.y)); if (apg > 0.0 && (rim_gain != 1.0 || rim_fade > 0.0)) { vec2 uq = vec2(UV.x - kind, UV.y); float rim = apg * clamp(texture(ap_tex, uq).r - texture(ap_gz_tex, uq).r, 0.0, 1.0); float lw = smoothstep(rim_l0, rim_l1, dot(t.rgb, vec3(0.299, 0.587, 0.114))); t.rgb = mix(t.rgb, min(t.rgb * rim_gain, vec3(1.0)), rim * lw); t.a *= 1.0 - rim_fade * rim * lw; } if (apc > 0.0) t.a *= 1.0 - apc * texture(ap_tex, vec2(UV.x - kind, UV.y)).r; if (apg > 0.0) t.a *= 1.0 - apg * texture(ap_gz_tex, vec2(UV.x - kind, UV.y)).r; if (lkw > 0.0) t.a *= 1.0 - lkw * smoothstep(bw_l0, bw_l1, dot(t.rgb, vec3(0.299, 0.587, 0.114))); if (e30k > 0.0) t.a = mix(t.a, smoothstep(e30_kt, 1.0, t.a), e30k); ALBEDO = t.rgb; ALPHA = t.a * fade; }
