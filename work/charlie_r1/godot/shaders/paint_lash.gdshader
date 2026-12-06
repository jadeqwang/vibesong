shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;
// r17 authored eye cards: RGBA cut from the turnaround, unlit, alpha-blended over skin and eye.
// Each card's vertex normal is the direction it was drawn from. floor(UV.x) = card kind:
//   0 front card (r17: fades out as the camera goes side-on), 1 side-eye card (drawn profile eye, shows only within ~30 deg of pure profile),
//   2 per-view 3/4 card and 3 front card in per-view mode (r2): tent weight on the HORIZONTAL angle between camera and drawing direction,
//   full at the drawing's own angle, zero tent_deg away, so neighbouring drawings cross-fade and each scored view shows its own drawing.
// Opus cover 10 (p10e): fade_mode 1 = pitch-aware PLATEAU + NORMALISED cross-fade for kinds 2/3. Each card works out the camera's
//   yaw/pitch in the head frame from its own (skinned) normal and its known drawing direction (card_yaw/card_pitch: front, q34_r, q34_l),
//   weights w_j = 1 - smoothstep(plateau.x, plateau.y, dist_j), dist_j = sqrt(dyaw^2 + (pitch_w*dpitch)^2), then
//   norm_mode 1: w_self / sum(w)   2: w_self / max(w) (the dominant drawing is always fully opaque -> the eyeball iris never shows through).
//   fade_mode 0 (default) = the old tent, unchanged.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform float tent_deg = 26.0;
uniform float fade_mode = 0.0;   // float, not int: look-json numbers arrive as floats
uniform float norm_mode = 2.0;
uniform vec3 card_yaw = vec3(0.2, -29.8, 25.5);
uniform vec3 card_pitch = vec3(-3.1, -2.9, -1.1);
uniform vec2 plateau = vec2(8.0, 18.0);
uniform float pitch_w = 0.5;
uniform vec4 kind_gain = vec4(1.0);
uniform float card_push = 0.0;
uniform float card_push_hi = 0.0;     // push used when the camera pitch is far from the card's own pitch (fade_mode 1)
uniform vec2 push_fade = vec2(1000.0, 2000.0);   // |camera pitch - card pitch| (deg) range blending card_push -> card_push_hi; default = never   // metres along the card's own drawing direction for kinds 2/3 (invisible at the card's own angle; changes parallax elsewhere)   // per-kind fade multiplier (debug / tuning), default = unchanged
varying float fade;
varying flat float kind;
float wrap180(float a) { return mod(a + 180.0, 360.0) - 180.0; }
void vertex() {
	vec3 n = normalize(MODEL_NORMAL_MATRIX * NORMAL); vec3 c = normalize(INV_VIEW_MATRIX[2].xyz);   // camera +z = towards the viewer (CAMERA_DIRECTION_WORLD has the opposite sign with this ortho camera)
	float d = dot(n, c);
	kind = floor(UV.x);
	float push = card_push;
	vec2 nh = normalize(n.xz + vec2(1e-6)); vec2 ch = normalize(c.xz + vec2(1e-6));
	float ang = degrees(acos(clamp(dot(nh, ch), -1.0, 1.0)));
	float tent = clamp(1.0 - ang / tent_deg, 0.0, 1.0);
	if (fade_mode > 0.5 && kind > 1.5) {
		float ny = degrees(atan(n.x, n.z)); float cy = degrees(atan(c.x, c.z));
		float np = degrees(asin(clamp(n.y, -1.0, 1.0))); float cp = degrees(asin(clamp(c.y, -1.0, 1.0)));
		int self_i = kind > 2.5 ? 0 : (ny < 0.0 ? 1 : 2);
		float sy = card_yaw[self_i]; float sp = card_pitch[self_i];
		float camy = sy + wrap180(cy - ny); float camp = sp + (cp - np);   // camera direction in the head frame
		push = mix(card_push, card_push_hi, smoothstep(push_fade.x, push_fade.y, abs(cp - np)));
		vec3 dist;
		for (int j = 0; j < 3; j++) {
			float dy = wrap180(camy - card_yaw[j]); float dp = (camp - card_pitch[j]) * pitch_w;
			dist[j] = sqrt(dy * dy + dp * dp);
		}
		// pitch only ranks the cards: shift so the nearest card sits at its horizontal-only distance (cards never all vanish at steep pitch);
		// far side-on (horizontal angle > keep_deg from every card) the per-view cards fade out as before and the side-eye card takes over
		float dmin = min(dist.x, min(dist.y, dist.z));
		float dminh = min(abs(wrap180(camy - card_yaw.x)), min(abs(wrap180(camy - card_yaw.y)), abs(wrap180(camy - card_yaw.z))));
		dist -= vec3(max(dmin - dminh, 0.0));
		vec3 w = vec3(1.0) - smoothstep(vec3(plateau.x), vec3(plateau.y), dist);
		float den = norm_mode < 1.5 ? (w.x + w.y + w.z) : (norm_mode < 2.5 ? max(w.x, max(w.y, w.z)) : 1.0);
		tent = den > 1e-4 ? w[self_i] / den : 0.0;
	}
	if (kind > 1.5) VERTEX -= normalize(NORMAL) * push;
	fade = kind < 0.5 ? smoothstep(0.30, 0.50, d) : (kind < 1.5 ? smoothstep(0.80, 0.93, d) : tent);
	fade *= kind_gain[int(clamp(kind, 0.0, 3.0))];
}
void fragment() { vec4 t = texture(albedo_tex, vec2(UV.x - kind, UV.y)); ALBEDO = t.rgb; ALPHA = t.a * fade; }
