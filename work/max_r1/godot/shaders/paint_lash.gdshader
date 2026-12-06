shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;
// r17 authored eye cards: RGBA cut from the turnaround, unlit, alpha-blended over skin and eye.
// Each card's vertex normal is the direction it was drawn from. floor(UV.x) = card kind:
//   0 front card (r17: fades out as the camera goes side-on), 1 side-eye card (drawn profile eye, shows only within ~30 deg of pure profile),
//   2 per-view 3/4 card and 3 front card in per-view mode (r2): tent weight on the HORIZONTAL angle between camera and drawing direction,
//   full at the drawing's own angle, zero tent_deg away, so neighbouring drawings cross-fade and each scored view shows its own drawing.
// r6 (Max lead): hand_mid > 0 replaces the tent by a hand-over: full weight up to hand_mid - hand_w, zero beyond hand_mid + hand_w
//   (drawings hand over once half-way, no two-drawing ghost); side_lo/side_hi = profile card fade on dot(normal, camera). Defaults = old look.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform float tent_deg = 26.0;
uniform float hand_mid = -1.0;
uniform float hand_w = 3.0;
uniform float hand_mid_out = -1.0;   // r6: hand-over angle on the side away from the front (camera further round than the card's drawing); <0 = hand_mid
uniform float side_lo = 0.80;
uniform float side_hi = 0.93;
uniform float side_h = 0.0;   // r6: 1 = profile card fade on the horizontal angle only (pitched cameras kept hiding it)
// r7e (Max, pitch-aware front/3/4 cards, kinds 0/2/3; profile kind 1 untouched). Defaults = r6 look exactly.
uniform float pitch_d = 0.0;        // metres: card slides as if pivoting about a point pitch_d behind it, following the camera's elevation (drawn opening stays on the eyeball centre)
uniform float pitch_k = 1.0;        // fraction of the camera-vs-drawing elevation difference followed by the slide
uniform float pitch_fade_lo = -1.0; // deg of |camera - drawing elevation|: card fades out from lo to hi (<0 = off)
uniform float pitch_fade_hi = -1.0;
uniform float pitch_fade_dn = 1.0;  // weight of the elevation difference when the camera is BELOW the drawing (0 = fade only from above)
uniform float pitch_sy = 0.0;       // vertical de-foreshortening: card height x (1 + pitch_sy * (1/cos(k*delta) - 1)) about world height pitch_c (anime eyes keep their height)
uniform float pitch_c = 1.486;      // world height (m) the de-foreshortening scales about (eye line)
uniform int pitch_kinds = 13;       // bit k: pitch slide/fade/stretch act on card kind k (default 13 = kinds 0, 2, 3; kind 1 profile never)
uniform float pitch_k_up = -1.0;    // slide fraction when the camera is ABOVE the drawing (<0 = pitch_k)
uniform float yaw_d = 0.0;          // r7e3: metres: card slides as if pivoting about a point yaw_d behind it, following the camera's azimuth (drawn iris tracks the turn between drawings)
uniform float yaw_k = 1.0;          // fraction of the camera-vs-drawing azimuth difference followed (camera on the FRONT side of the drawing)
uniform float yaw_k_out = 0.0;      // same, camera further round than the drawing (towards profile)
uniform int yaw_kinds = 4;          // bit k: yaw slide acts on card kind k (default kind 2, the 3/4 cards); only when yaw_d != 0
uniform int kind_hide = 0;          // debug: bit k hides card kind k (0 = show all)
varying float fade;
varying flat float kind;
void vertex() {
	vec3 n = normalize(MODEL_NORMAL_MATRIX * NORMAL); vec3 c = normalize(INV_VIEW_MATRIX[2].xyz);   // camera +z = towards the viewer (CAMERA_DIRECTION_WORLD has the opposite sign with this ortho camera)
	float d = dot(n, c);
	kind = floor(UV.x);
	vec2 nh = normalize(n.xz + vec2(1e-6)); vec2 ch = normalize(c.xz + vec2(1e-6));
	float ang = degrees(acos(clamp(dot(nh, ch), -1.0, 1.0)));
	float hm = (hand_mid_out > 0.0 && ch.x * nh.x > 0.0 && abs(atan(ch.x, ch.y)) > abs(atan(nh.x, nh.y))) ? hand_mid_out : hand_mid;
	float tent = hand_mid > 0.0 ? 1.0 - smoothstep(hm - hand_w, hm + hand_w, ang) : clamp(1.0 - ang / tent_deg, 0.0, 1.0);
	fade = kind < 0.5 ? smoothstep(0.30, 0.50, d) : (kind < 1.5 ? smoothstep(side_lo, side_hi, side_h > 0.5 ? dot(nh, ch) : d) : tent);
	if (abs(kind - 1.0) > 0.5 && ((pitch_kinds >> int(kind)) & 1) == 1 && (pitch_d != 0.0 || pitch_fade_lo >= 0.0 || pitch_sy != 0.0)) {
		float en = asin(clamp(n.y, -1.0, 1.0)); float ec = asin(clamp(c.y, -1.0, 1.0)); float dl = ec - en;
		if (pitch_fade_lo >= 0.0) fade *= 1.0 - smoothstep(pitch_fade_lo, max(pitch_fade_hi, pitch_fade_lo + 1e-3), abs(degrees(dl)) * (dl < 0.0 ? pitch_fade_dn : 1.0));
		float pk = (dl > 0.0 && pitch_k_up >= 0.0) ? pitch_k_up : pitch_k; float e2 = en + pk * dl;
		vec3 n2 = vec3(nh.x * cos(e2), sin(e2), nh.y * cos(e2)); vec3 n1 = vec3(nh.x * cos(en), sin(en), nh.y * cos(en));
		vec3 off = pitch_d * (n2 - n1);
		if (pitch_sy != 0.0) {
			vec3 wv = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
			float sy = 1.0 + pitch_sy * (1.0 / max(cos(pk * dl), 0.3) - 1.0);
			off.y += (wv.y - pitch_c) * (sy - 1.0);
		}
		VERTEX += (inverse(MODEL_MATRIX) * vec4(off, 0.0)).xyz;
	}
	if (yaw_d != 0.0 && abs(kind - 1.0) > 0.5 && ((yaw_kinds >> int(kind)) & 1) == 1) {
		float an = atan(nh.x, nh.y); float ac = atan(ch.x, ch.y); float da = ac - an;
		bool outw = an * ac > 0.0 && abs(ac) > abs(an);
		float a2 = an + (outw ? yaw_k_out : yaw_k) * da;
		float ce = sqrt(max(1.0 - n.y * n.y, 0.0));
		vec3 offy = yaw_d * ce * vec3(sin(a2) - sin(an), 0.0, cos(a2) - cos(an));
		VERTEX += (inverse(MODEL_MATRIX) * vec4(offy, 0.0)).xyz;
	}
	if (kind_hide != 0 && ((kind_hide >> int(kind)) & 1) == 1) fade = 0.0;
}
void fragment() { vec4 t = texture(albedo_tex, vec2(UV.x - kind, UV.y)); ALBEDO = t.rgb; ALPHA = t.a * fade; }
