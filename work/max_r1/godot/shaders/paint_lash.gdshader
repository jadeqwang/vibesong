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
}
void fragment() { vec4 t = texture(albedo_tex, vec2(UV.x - kind, UV.y)); ALBEDO = t.rgb; ALPHA = t.a * fade; }
