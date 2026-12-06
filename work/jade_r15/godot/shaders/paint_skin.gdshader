shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque;
// r15 painted skin: albedo x 2nd-order spherical-harmonic light in VIEW space (light rig follows the camera, like the turnaround).
// Identical to the shading model of the differentiable fit (work/jade_r15/tools/fitlib.py Scene.render): linear albedo * SH(n_view), output through a linear tonemap.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 sh[9];
uniform float light_amount = 1.0;   // 0 = flat (SH DC only), 1 = fitted light
// ---- r19 skin (tools/tonefix.py writes these into look["paint"]); every *_amount defaults to 0 = OFF = the r15-r18 shader, bit for bit.
// grain: paint grain / micro-variation, value-noise octaves in UV space (sticks to the skin, does not swim), each octave faded out before it aliases (far shots stay calm).
uniform float grain_amount = 0.0;   // relative luminance std of the grain (about 0.01)
uniform float grain_freq = 900.0;   // finest cells per unit u (900 = ~0.65 mm cells on the r15 spherical face UV)
uniform float grain_aspect = 0.576; // v cells per u cell (metres per unit v / metres per unit u of the face UV), keeps the cells round
uniform float grain_low = 0.5;      // weight of the coarser octaves (x2, x4, x8 cell size) relative to the finest: the brushy mottle
uniform float grain_aa = 1.2;       // cells per screen pixel at which an octave is fully faded out (fade starts at half): lower = calmer far shots, higher = keeps pixel-size grain
uniform float grain_iso = 0.0;      // r21: 1 = fade the grain where the UV map is stretched on screen (singular-value ratio of the UV Jacobian below 0.5 .. 0.25): the neck UV is stretched and turned the grain into vertical streaks. 0 = OFF (r19 behaviour)
uniform float grain_chroma = 0.0;   // hue mottle: share of the grain that shifts red against green-blue
// r23 skin2 pores: sparse small DARK dots (one candidate per cell, uv-anchored), monochrome and evenly spread (not freckles: no hue, no clusters). The drawing's fine band has negative skew /
// positive kurtosis (sparse dark dots) where the gaussian grain above has none; judges read that as 'no pore texture'.
uniform float pore_amount = 0.0;    // 0 = OFF (default, bit for bit the q4 shader); peak relative darkening of one pore (about 0.04)
uniform float pore_freq = 700.0;    // cells per unit u (700 = ~0.84 mm cells)
uniform float pore_density = 0.35;  // share of cells that hold a pore
uniform float pore_size = 0.30;     // pore radius in cells
// sheen: one soft view-space highlight lobe (the drawn sheen on nose bridge / tip, lower lip); direction = view-space normal that reflects it (x right, y up).
uniform float sheen_amount = 0.0;   // added linear light at the lobe centre (about 0.03)
uniform float sheen_power = 24.0;
uniform float sheen_x = 0.0;
uniform float sheen_y = 0.0;
uniform float sheen_vmin = 0.0;     // fit v (= 1 - UV.y) gates (soft): the lobe only acts between sheen_vmin and sheen_vmax (keep it off the forehead / chin if wanted); 0..1 = everywhere
uniform float sheen_vmax = 1.0;
// edge: side-of-face shade seen from the front half only. The front and 3/4 drawings shade the jaw / cheek sides (hair shadow), the profile drawings paint the same
// skin fully lit; so texels on the SIDE of the head (UV azimuth) darken as they turn away from the camera (view normal z) and are untouched seen square-on.
uniform float edge_amount = 0.0;    // log darkening at full effect (about 0.3)
uniform float edge_r = 1.0;         // per-channel weight of the darkening
uniform float edge_g = 1.0;
uniform float edge_b = 1.0;
uniform float edge_az0 = 0.10;      // |u - 0.5| where it starts / is full (turns: 0.10 = 36 deg from the face centre line)
uniform float edge_az1 = 0.14;
uniform float edge_nz0 = 0.55;      // view normal z: full effect below nz0, none above nz1
uniform float edge_nz1 = 0.85;
uniform float edge_out = 0.30;      // softness of the outward-turn gate (view normal x towards the texel's own side of the head)
uniform float edge_dn0 = 0.35;      // view normal -y where the effect starts to fade / is gone
uniform float edge_dn1 = 0.70;
uniform float edge_vmin = 0.17;     // fit v (= 1 - UV.y) where it starts (soft, +0.04): >= 0.17 keeps it off ear islands / swatches; ~0.38 = jaw line (neck excluded)
// r21 neck: view-gated under-chin / neck shadow. The front and 3/4 drawings draw the neck deep in shadow, the profiles draw it lit. Albedo carries the lit neck; this term
// darkens by the occlusion mask stored as (1 - alpha) of the skin texture, times a smooth gate on the camera yaw about the head (full in front, off towards profile).
uniform float neck_amount = 0.0;    // 0 = OFF (default, bit for bit the r20 shader); 1 = the authored amount (tools/skinclean.py neckgate=.. writes the look keys)
uniform float neck_r = 0.0;         // log darkening per channel at mask 1
uniform float neck_g = 0.0;
uniform float neck_b = 0.0;
uniform float neck_yaw0 = 35.0;     // camera yaw from the face axis (deg): full effect below yaw0, none above yaw1
uniform float neck_yaw1 = 65.0;
uniform float ear_amount = 0.0;     // r24 ear: 0 = OFF (default, q10b bit for bit). Ear islands (UV.y > ear_v): the view-gated neck mask darkens with ear_r/g/b instead of neck_r/g/b (front / 3/4 ear shadow; clean albedo in profile)
uniform float ear_v = 0.83;
uniform float ear_u0 = 0.0;         // r24 eyes addendum: uv column range of the ear islands (defaults = whole width = u3); the ear law must not apply to other islands that cross the row ear_v (alar discs, muzzle: pale dash beside the nose)
uniform float ear_u1 = 1.0;
uniform float ear_bias = 0.0;       // mask value that is neutral on the ear islands (below it the term LIGHTENS: the old front paint is lighter than the clean albedo on a third of the ear)
uniform float ear_r = 1.17;
uniform float ear_g = 1.81;
uniform float ear_b = 2.09;
uniform float pj_amount = 0.0;      // r23 lead3: 0 = OFF (default, q8 bit for bit). PROFILE-gated under-jaw / neck shadow (tools/pjtone26.py): signed mask = (1 - COLOR.a - 0.5) * 2, log darkening per channel pj_r/g/b at mask 1, off below pj_yaw0, full above pj_yaw1 (camera yaw from the face axis, deg)
uniform float pj_r = 1.0;
uniform float pj_g = 1.0;
uniform float pj_b = 1.0;
uniform float pj_yaw0 = 50.0;
uniform float pj_yaw1 = 78.0;
uniform float pj_mode = 0.0;        // r24 tone (tools/delight27.py): 0 = yaw gate (default, q10b bit for bit); 1 = VIEW-NORMAL gate, the same at every camera yaw: full where the skin turns away from the camera (view normal z below pj_nz0), none where it faces it (above pj_nz1)
uniform float pj_nz0 = 0.35;
uniform float pj_nz1 = 0.85;
uniform float o24_lipopen = 0.0;    // r23 open mouths: 0 = OFF (default, n5 bit for bit). Pose-driven upper-lip tone: the runtime sets it to the open-mouth key weight (viewer: look "_o24".lipopen_keys); mask = 1 - COLOR.r (Body colour attribute 'o24' from tools/sock24.py; meshes without colours read white = no effect)
uniform float o24_lip_r = 0.0;      // log gain per channel at mask 1, weight 1
uniform float o24_lip_g = 0.0;
uniform float o24_lip_b = 0.0;
uniform float o24_low_r = 0.0;      // same for the lower lip (mask = 1 - COLOR.g)
uniform float o24_low_g = 0.0;
uniform float o24_low_b = 0.0;
uniform float o26_rim = 0.0;        // r23 open3: 0 = OFF (default, q8 bit for bit). Pose-driven (x o24_lipopen) fade of the inner lip-rim texels (mask = 1 - COLOR.b, tools/open26.py) into the cavity colour: soft opening edge
uniform float o26_a0 = 0.15;
uniform float o26_a1 = 0.85;
uniform float o26_dr = 0.03;         // cavity colour (linear)
uniform float o26_dg = 0.005;
uniform float o26_db = 0.003;
uniform float o28_flank = 0.0;      // r25 mouth: 0 = OFF (default, u5A bit for bit). Pose-driven (x o24_lipopen) albedo of the lip-rim grid island's CORNER columns (uv rect u 0.197..0.338, lower band UV.y 0.907..0.973, upper band 0.827..0.893; tools/rimclean23.py layout): closed-mouth commissure texels (brown) stretch into a wide band down the sides of the open mouth; while open they take the ring profile of the nearest clean column (same UV.y, u clamped) mixed with a flat lip tone
uniform float o28_flat = 0.0;       // 0 = clean-column ring profile, 1 = drawn ring gradient: o28_ir/ig/ib at the parting ring H -> o28_r/g/b from ring fraction o28_k outwards (linear albedo)
uniform float o28_r = 0.713;
uniform float o28_g = 0.329;
uniform float o28_b = 0.212;
uniform float o28_ir = 0.40;
uniform float o28_ig = 0.127;
uniform float o28_ib = 0.076;
uniform float o28_k = 0.55;
uniform float o28_nofade = 0.0;     // share of the o26 rim fade removed on those corner columns (the drawn corner rings H..F are a soft lip shadow, not cavity colour)
uniform float o28_lo0 = 0.2381;     // clean u range, lower band (columns 16.5..21.5 of 13..25)
uniform float o28_lo1 = 0.2969;
uniform float o28_up0 = 0.2323;     // clean u range, upper band (columns 31.5..44.5 of 25..51)
uniform float o28_up1 = 0.3028;
uniform float o28_ramp = 0.012;     // u width of the ramp outside the clean range
uniform float o28_low = 1.0;        // band weights (lower / upper)
uniform float o28_up = 1.0;
uniform sampler2D o29_tex : filter_linear, repeat_disable;   // r26 mouth: OPEN-POSE GAIN LAYER (tools/open29.py; look paint.o29_tex = png path): rgb = 0.5 + log gain / 4, alpha = weight, Body uv layout
uniform float o29_amount = 0.0;     // 0 = OFF (default, r25d bit for bit). While open (x o24_lipopen) the layer's texels (mouth corners) take the drawn open-mouth tone: c *= exp(amount * open * alpha * log gain)
uniform float o29_mode = 0.0;       // 0 = gain layer, 1 = replacement layer (the texels take the layer colour)
uniform float o29_nofade = 1.0;     // share of the o26 rim fade removed where the layer has weight (the bake is made with this value)
uniform float m29_cav = 0.0;        // r29 mouth: 0 = OFF (default, r28h2 bit for bit). Cavity colour gradient: the o26 cavity colour becomes mix(m29_top, m29_bot, smoothstep(m29_n0, m29_n1, world normal y)) x m29_cav (drawing: dark red-brown roof, warmer towards the tongue)
uniform vec3 m29_top : source_color = vec3(0.188, 0.063, 0.035);   // sRGB (look json list)
uniform vec3 m29_bot : source_color = vec3(0.275, 0.102, 0.063);
uniform float m29_n0 = -0.4;
uniform float m29_n1 = 1.0;
uniform float m29b_amount = 0.0;     // r29 mouth2: 0 = OFF (default, r29bx bit for bit). Open-mouth inner cheek wall / cavity roof (Body UV2 from tmp/r29_mouth2/uv2wall.py: x = gate on the collapsed-uv wall verts, y = geodesic depth from the lip edge / 50 mm): c -> mix(m29b_edge, cavity colour, smoothstep(m29b_d0, m29b_d1, depth)) x amount x open x smoothstep(0, m29b_g1, gate); unlit like the o29 replacement
uniform vec3 m29b_edge : source_color = vec3(0.353, 0.149, 0.118);   // lip-shadow colour at the lip edge (sRGB 90,38,30)
uniform float m29b_d0 = 0.0;
uniform float m29b_d1 = 0.2;
uniform float m29b_g1 = 0.5;
uniform float m29b_lit = 0.0;       // share of the fitted light (luminance of the SH term) applied to the wall colour
uniform float c29_amount = 0.0;     // r26 chin: 0 = OFF (default, r25dA bit for bit). View-gated drawn tone of the lower chin / jaw underside / neck (tools/neck29.py): signed log gain textures (value 0.5 = neutral, x c29_scale): c29f = front drawings, c29ql / c29qr = 3/4 drawings per camera side; front -> 3/4 between yaw c29_f0..c29_f1, off towards profile c29_y0..c29_y1
uniform float e29_amount = 0.0;     // r29 ear fork: 0 = OFF (default, r28h2 bit for bit). Geometry-derived ear ambient occlusion (tmp/r29_ear/earao29.py, hemisphere rays on the ear mesh): c *= exp(-e29_amount * a * (1 - ao) * e29_rgb), rgb = ao, a = ear weight
uniform sampler2D e29ao_tex : hint_default_white, filter_linear_mipmap, repeat_disable;
uniform float e29_r = 1.67;
uniform float e29_g = 2.6;
uniform float e29_b = 2.99;
uniform float k30_amount = 0.0;     // r30 ear fork: 0 = OFF (default, r29bx bit for bit). YAW-GATED ear AO (tmp/r30_ear: earao29 png, R = ao, A = weight): c *= exp(-k30_amount * gate * side * a * (1 - ao) * k30_rgb); gate = smoothstep(k30_y0, k30_y1, camera yaw about the head) = profile-side only; side = k30_sL (uv u < .5 = L ear) / k30_sR
uniform sampler2D k30ao_tex : hint_default_white, filter_linear_mipmap, repeat_disable;
uniform float k30_y0 = 50.0;
uniform float k30_y1 = 75.0;
uniform float k30_sL = 1.0;
uniform float k30_sR = 1.0;
uniform float k30_r = 1.67;
uniform float k30_g = 2.6;
uniform float k30_b = 2.99;
uniform float p30_amount = 0.0;     // r30 profile fork: 0 = OFF (default, r30x3 bit for bit). YAW-GATED profile texel gain (tmp/r30_profile/p30solve.py: rgb = log gain + 0.5, a = weight): c *= exp(p30_amount * gate * a * (rgb - 0.5)), gate = smoothstep(p30_y0, p30_y1, camera yaw from the face axis)
uniform sampler2D p30_tex : hint_default_transparent, filter_linear_mipmap, repeat_disable;
uniform float p30_y0 = 50.0;
uniform float p30_y1 = 78.0;
uniform sampler2D c29f_tex : hint_default_transparent, filter_linear, repeat_enable;
uniform sampler2D c29ql_tex : hint_default_transparent, filter_linear, repeat_enable;
uniform sampler2D c29qr_tex : hint_default_transparent, filter_linear, repeat_enable;
uniform float c29_edge = 0.0;       // r26 chin: 0 = OFF. Soft jaw-over-neck contour: skin of the c29 zone (alpha of c29f_tex) that faces DOWN (model normal -y from c29_dn0..c29_dn1) darkens towards the neck shadow as it turns away from the camera (view normal z below c29_nz1, full at c29_nz0): the drawn chin turns under into a soft form shadow, the render had a crisp bright edge against the neck. Needs c29_amount > 0; same profile gate
uniform float c29_eq = 0.0;         // share of the soft contour kept in the 3/4 views (0 = front only: in 3/4 the under-jaw shelf is seen broadly at grazing angles and the term draws streaks on it)
uniform float c29_er = 0.94;
uniform float c29_eg = 1.27;
uniform float c29_eb = 1.64;
uniform float c29_nz0 = 0.0;
uniform float c29_nz1 = 0.55;
uniform float c29_dn0 = 0.0;
uniform float c29_dn1 = 0.35;
uniform float c29_scale = 1.4;
uniform float c29_f0 = 4.0;
uniform float c29_f1 = 13.0;
uniform float c29_y0 = 26.0;
uniform float c29_y1 = 50.0;
// r28 blink: 0 = OFF (default, r27oeB bit for bit). Half-blink lid: while x_blink (blink_w, set per shot by viewer.gd) rises, the upper-lid texels (lidn_tex.r = weight,
// per-vertex from the x_blink displacement) take a normal pointing out of the eyeball sphere (lid_cl / lid_cr = eye pivots, model space: the closing lid wraps the globe;
// the rest normals of the rolled-in lid face down / inwards and shaded grey) and the albedo of lidc_tex (clean lid skin, alpha = weight).
uniform float lid_amount = 0.0;
uniform float blink_w = 0.0;
// r30 eyes (e30_*): closed-lid tone. e30_amt 0 = OFF (r29bx bit for bit). Body texels get a gain field e30_tex (rgb = log(gain) / 2 + 0.5, a = weight; baked from the drawn front blink
// divided by the r29bx render, smoothed) on blink_w e30_b0..e30_b1 (the pale card patch / dark crease and the dark polygon under the closed lash). e30_dbg 1 / 2 = UV probe output (coarse / fract x32).
uniform float e30_amt = 0.0;
uniform sampler2D e30_tex : hint_default_transparent, filter_linear, repeat_enable;
uniform float e30_b0 = 0.85;
uniform float e30_b1 = 1.0;
uniform float e30_dbg = 0.0;
uniform sampler2D lidn_tex : hint_default_transparent, filter_linear, repeat_enable;
uniform sampler2D lidc_tex : source_color, hint_default_transparent, filter_linear, repeat_enable;
uniform vec3 lid_cl = vec3(0.0363, 1.4769, 0.0612);
uniform vec3 lid_cr = vec3(-0.0392, 1.4771, 0.0636);
uniform float lid_b0 = 0.0;
uniform float lid_b1 = 0.3;
uniform float lid_c0 = 0.0;
uniform float lid_c1 = 0.3;
uniform float lid_nk = 1.0;   // share of the globe normal at full weight (the rest normal keeps the rest)
uniform float j28_amount = 0.0;   // r28 skin: 0 = OFF (default, r28m1 bit for bit). 3/4 jaw-outline form shadow: skin of the c29 zone (alpha of c29f_tex) whose view normal z lies in the turning band j28_nz0..j28_nz1 (soft) and that faces down (model normal -y j28_dn0..j28_dn1) darkens; camera-yaw gate on j28_y0..j28_y1, off again j28_y2..j28_y3 (front and profile untouched)
uniform float j28_r = 0.9;
uniform float j28_g = 1.2;
uniform float j28_b = 1.5;
uniform float j28_nz0 = 0.15;
uniform float j28_nz1 = 0.6;
uniform float j28_dn0 = -0.2;
uniform float j28_dn1 = 0.3;
uniform float j28_y0 = 6.0;
uniform float j28_y1 = 14.0;
uniform float j28_y2 = 40.0;
uniform float j28_y3 = 60.0;
uniform float sl28_amount = 0.0;   // r28 skin: 0 = OFF. Eye-socket lining uv block (u sl28_u0..u1, v sl28_v0..v1 in texture rows) darkens towards sl28_r/g/b (linear gain) as the camera turns past sl28_y0..sl28_y1 deg from the face axis (profile sliver in front of the iris; untouched up to ~yaw 70)
uniform float sl28_u0 = 0.0703;
uniform float sl28_u1 = 0.1089;
uniform float sl28_v0 = 0.9302;
uniform float sl28_v1 = 0.9688;
uniform float sl28_r = 0.45;
uniform float sl28_g = 0.36;
uniform float sl28_b = 0.34;
uniform float sl28_y0 = 74.0;
uniform float sl28_y1 = 84.0;
uniform float lb28_amount = 0.0;   // r28 lining: 0 = OFF. Eye-socket lining uv block (sl28_u/v) darkens towards lb28_r/g/b (linear gain) as blink_w passes lb28_b0..b1 (same hand-over as the closed cards / paint_eye bk): white lining wedges at the corners mid-blink
uniform float lb28_r = 0.45;
uniform float lb28_g = 0.36;
uniform float lb28_b = 0.34;
uniform float lb28_b0 = 0.45;
uniform float lb28_b1 = 0.47;
uniform float f30_lw = 0.0;   // r30 eyes2: 0 = OFF (r30e bit for bit). Extra gain on the lb28-painted socket lining (half-blink, same blink hand-over) as the camera turns past f30_ly0..ly1 deg: the nasal-corner lining wedge at yaw 20-35 rendered ~30 % darker (linear) than the bk-painted eyeball beside it
uniform float f30_lr = 1.0;
uniform float f30_lg = 1.0;
uniform float f30_lb = 1.0;
uniform float f30_ly0 = 10.0;
uniform float f30_ly1 = 20.0;
varying vec3 lid_nv;
void vertex() {
	vec3 lc = VERTEX.x >= 0.0 ? lid_cl : lid_cr;
	lid_nv = (MODELVIEW_MATRIX * vec4(VERTEX - lc, 0.0)).xyz;
}
float gr_hash(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}
float gr_noise(vec2 p) {   // value noise, zero mean, about unit std
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	float a = mix(mix(gr_hash(i), gr_hash(i + vec2(1.0, 0.0)), f.x), mix(gr_hash(i + vec2(0.0, 1.0)), gr_hash(i + vec2(1.0, 1.0)), f.x), f.y);
	return (a - 0.5) * 4.6;
}
float gr_oct(vec2 p, vec2 fw) {   // one octave, faded to 0 as its cells approach grain_aa cells per screen pixel
	float px = max(fw.x, fw.y);   // cells per pixel
	return gr_noise(p) * (1.0 - smoothstep(0.5 * grain_aa, grain_aa, px));
}
void fragment() {
	vec3 n = normalize(NORMAL);
	if (!FRONT_FACING) n = -n;
	vec3 a = texture(albedo_tex, UV).rgb;
	if (lid_amount > 0.0 && blink_w > 0.0) {
		float lm = texture(lidn_tex, UV).r * lid_amount * lid_nk * smoothstep(lid_b0, lid_b1, blink_w);
		n = normalize(mix(n, normalize(lid_nv), lm));
		vec4 lcx = texture(lidc_tex, UV);
		a = mix(a, lcx.rgb, lcx.a * lid_amount * smoothstep(lid_c0, lid_c1, blink_w));
	}
	float w28f = 0.0;
	if (o28_flank > 0.0 && o24_lipopen > 0.0) {
		vec2 o28dx = dFdx(UV); vec2 o28dy = dFdy(UV);
		if (UV.x > 0.197 && UV.x < 0.338 && UV.y > 0.827 && UV.y < 0.973) {
			bool o28lowb = UV.y > 0.907; bool o28upb = UV.y < 0.893;
			if (o28lowb || o28upb) {
				float c0 = o28lowb ? o28_lo0 : o28_up0; float c1 = o28lowb ? o28_lo1 : o28_up1;
				float w28 = max(smoothstep(0.0, o28_ramp, c0 - UV.x), smoothstep(0.0, o28_ramp, UV.x - c1)) * (o28lowb ? o28_low : o28_up);
				float rf28 = o28lowb ? (0.973 - UV.y) / 0.066 : (0.893 - UV.y) / 0.066;   // 0 at the parting ring H, 1 at the outer ring Z
				vec3 g28 = mix(vec3(o28_ir, o28_ig, o28_ib), vec3(o28_r, o28_g, o28_b), smoothstep(0.0, o28_k, rf28));
				vec3 t28 = mix(textureGrad(albedo_tex, vec2(clamp(UV.x, c0, c1), UV.y), o28dx, o28dy).rgb, g28, o28_flat);
				w28f = clamp(o28_flank * o24_lipopen * w28, 0.0, 1.0);
				a = mix(a, t28, w28f);
			}
		}
	}
	vec3 s = sh[0] + light_amount * (sh[1] * n.y + sh[2] * n.z + sh[3] * n.x + sh[4] * n.x * n.y + sh[5] * n.y * n.z + sh[6] * (3.0 * n.z * n.z - 1.0) + sh[7] * n.x * n.z + sh[8] * (n.x * n.x - n.y * n.y));
	vec3 c = a * max(s, vec3(0.0));
	if (edge_amount > 0.0) {
		float e = smoothstep(edge_az0, edge_az1, abs(UV.x - 0.5)) * (1.0 - smoothstep(edge_nz0, edge_nz1, n.z)) * smoothstep(edge_vmin, edge_vmin + 0.04, 1.0 - UV.y);
		e *= 1.0 - smoothstep(edge_dn0, edge_dn1, -n.y);   // not on skin that faces down (jaw underside)
		e *= smoothstep(0.0, edge_out, n.x * sign(UV.x - 0.5));   // only where the skin turns away OUTWARDS (camera in front of it), not when the camera is further round than the texel (profile)
		c *= exp(-edge_amount * e * vec3(edge_r, edge_g, edge_b));
	}
	if (neck_amount > 0.0) {
		float nm = 1.0 - texture(albedo_tex, UV).a;
		vec3 cz = (inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz;   // towards the camera, in model space (face axis = +z)
		float gate = 1.0 - smoothstep(neck_yaw0, neck_yaw1, degrees(abs(atan(cz.x, cz.z))));
		if (ear_amount > 0.0 && UV.y > ear_v && UV.x >= ear_u0 && UV.x <= ear_u1) c *= exp(-ear_amount * gate * (nm - ear_bias) * vec3(ear_r, ear_g, ear_b));   // r24 ear: the ear uv islands (UV.y > ear_v) use their own shadow colour for the same view-gated mask (tools/earpaint27.py)
		else c *= exp(-neck_amount * gate * nm * vec3(neck_r, neck_g, neck_b));
	}
	if (k30_amount > 0.0) { vec4 k30t = texture(k30ao_tex, UV); vec3 k30z = (inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz; float k30g = smoothstep(k30_y0, k30_y1, degrees(abs(atan(k30z.x, k30z.z)))); c *= exp(-k30_amount * k30g * (UV.x < 0.5 ? k30_sL : k30_sR) * k30t.a * (1.0 - k30t.r) * vec3(k30_r, k30_g, k30_b)); }
	if (p30_amount > 0.0) { vec4 p30t = texture(p30_tex, UV); vec3 p30z = (inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz; float p30g = smoothstep(p30_y0, p30_y1, degrees(abs(atan(p30z.x, p30z.z)))); c *= exp(p30_amount * p30g * p30t.a * (p30t.rgb - 0.5)); }
	if (e29_amount > 0.0) { vec4 e29t = texture(e29ao_tex, UV); c *= exp(-e29_amount * e29t.a * (1.0 - e29t.r) * vec3(e29_r, e29_g, e29_b)); }
	if (c29_amount > 0.0) {
		vec3 c29z = (inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz;
		float c29yaw = degrees(abs(atan(c29z.x, c29z.z)));
		vec4 c29q = c29z.x < 0.0 ? texture(c29ql_tex, UV) : texture(c29qr_tex, UV);
		vec4 c29m = mix(texture(c29f_tex, UV), c29q, smoothstep(c29_f0, c29_f1, c29yaw));
		vec3 c29g = (c29m.rgb - 0.5) * c29_scale * step(0.002, c29m.a);   // alpha = zone weight: 0 outside the zone AND for an unbound sampler (default transparent) = exactly no gain
		c *= exp(c29_amount * (1.0 - smoothstep(c29_y0, c29_y1, c29yaw)) * c29g);
		if (c29_edge > 0.0) {
			vec3 c29n = normalize((inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(n, 0.0)).xyz);
			float c29e = (1.0 - smoothstep(c29_nz0, c29_nz1, n.z)) * smoothstep(c29_dn0, c29_dn1, -c29n.y) * texture(c29f_tex, UV).a;
			c *= exp(-c29_edge * mix(1.0, c29_eq, smoothstep(c29_f0, c29_f1, c29yaw)) * (1.0 - smoothstep(c29_y0, c29_y1, c29yaw)) * c29e * vec3(c29_er, c29_eg, c29_eb));
		}
	}
	if (j28_amount > 0.0) {
		vec3 jz = (inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz;
		float jyaw = degrees(abs(atan(jz.x, jz.z)));
		vec3 jn = normalize((inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(n, 0.0)).xyz);
		float jb = smoothstep(j28_nz0 - 0.15, j28_nz0, n.z) * (1.0 - smoothstep(j28_nz0, j28_nz1, n.z));
		float je = jb * smoothstep(j28_dn0, j28_dn1, -jn.y) * texture(c29f_tex, UV).a * smoothstep(j28_y0, j28_y1, jyaw) * (1.0 - smoothstep(j28_y2, j28_y3, jyaw));
		c *= exp(-j28_amount * je * vec3(j28_r, j28_g, j28_b));
	}
	if (sl28_amount > 0.0 && UV.x > sl28_u0 && UV.x < sl28_u1 && UV.y > sl28_v0 && UV.y < sl28_v1) {
		vec3 sz = (inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz;
		c *= mix(vec3(1.0), vec3(sl28_r, sl28_g, sl28_b), sl28_amount * smoothstep(sl28_y0, sl28_y1, degrees(abs(atan(sz.x, sz.z)))));
	}
	if (lb28_amount > 0.0 && blink_w > 0.0 && UV.x > sl28_u0 && UV.x < sl28_u1 && UV.y > sl28_v0 && UV.y < sl28_v1) {
		c *= mix(vec3(1.0), vec3(lb28_r, lb28_g, lb28_b), lb28_amount * smoothstep(lb28_b0, lb28_b1, blink_w));
		if (f30_lw > 0.0) { vec3 fz = (inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz; c *= mix(vec3(1.0), vec3(f30_lr, f30_lg, f30_lb), f30_lw * smoothstep(lb28_b0, lb28_b1, blink_w) * smoothstep(f30_ly0, f30_ly1, degrees(abs(atan(fz.x, fz.z))))); }
	}
	if (pj_amount > 0.0) {
		vec3 pz = (inverse(MODEL_MATRIX) * INV_VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz;
		float pm = 1.0 - COLOR.a;   // 0.5 = neutral, 1 = full darkening, ~0 = full lightening; exactly 0 (no vertex colour) = untouched
		float pgate = pj_mode > 0.5 ? 1.0 - smoothstep(pj_nz0, pj_nz1, n.z) : smoothstep(pj_yaw0, pj_yaw1, degrees(abs(atan(pz.x, pz.z))));
		if (pm > 0.002) c *= exp(-pj_amount * pgate * (pm - 0.5) * 2.0 * vec3(pj_r, pj_g, pj_b));
	}
	vec3 o26col = vec3(o26_dr, o26_dg, o26_db);
	if (m29_cav > 0.0) o26col = mix(o26col, mix(m29_top, m29_bot, smoothstep(m29_n0, m29_n1, (INV_VIEW_MATRIX * vec4(n, 0.0)).y)), m29_cav);
	if (o24_lipopen > 0.0) c *= exp(o24_lipopen * ((1.0 - COLOR.r) * vec3(o24_lip_r, o24_lip_g, o24_lip_b) + (1.0 - COLOR.g) * vec3(o24_low_r, o24_low_g, o24_low_b)));
	if (o29_amount > 0.0 && o24_lipopen > 0.0) {
		vec4 t29 = textureLod(o29_tex, UV, 0.0);
		if (o29_mode > 0.5) c = mix(c, pow(t29.rgb, vec3(2.2)), clamp(o29_amount * o24_lipopen * t29.a, 0.0, 1.0));   // replacement: rgb = albedo ^ (1 / 2.2)
		else c *= exp(o29_amount * o24_lipopen * t29.a * (t29.rgb - 0.5) * 4.0);
		if (o26_rim > 0.0) c = mix(c, o26col, (1.0 - o29_nofade * t29.a) * (1.0 - o28_nofade * w28f) * o26_rim * o24_lipopen * smoothstep(o26_a0, o26_a1, 1.0 - COLOR.b));   // the rim fade comes after the layer: o29_nofade < 1 keeps a soft cavity-edge shadow on the layer
	} else {
	if (w28f > 0.0) { if (o26_rim > 0.0) c = mix(c, o26col, (1.0 - o28_nofade * w28f) * o26_rim * o24_lipopen * smoothstep(o26_a0, o26_a1, 1.0 - COLOR.b)); }
	else if (o26_rim > 0.0 && o24_lipopen > 0.0) c = mix(c, o26col, o26_rim * o24_lipopen * smoothstep(o26_a0, o26_a1, 1.0 - COLOR.b));
	}
	if (m29b_amount > 0.0 && o24_lipopen > 0.0 && UV2.x > 0.0) {
		vec3 m29bt = mix(m29b_edge, o26col, smoothstep(m29b_d0, m29b_d1, UV2.y));
		m29bt *= mix(1.0, dot(max(s, vec3(0.0)), vec3(0.2126, 0.7152, 0.0722)), m29b_lit);
		c = mix(c, m29bt, clamp(m29b_amount * o24_lipopen * smoothstep(0.0, m29b_g1, UV2.x), 0.0, 1.0));
	}
	if (grain_amount > 0.0) {
		vec2 p = UV * vec2(grain_freq, grain_freq * grain_aspect);
		vec2 fw = fwidth(p);
		float g0 = gr_oct(p, fw);
		float g1 = gr_oct(p * 0.5 + 17.3, fw * 0.5);
		float g2 = gr_oct(p * 0.25 + 41.7, fw * 0.25);
		float g3 = gr_oct(p * 0.125 + 73.1, fw * 0.125);
		float g = g0 + grain_low * (g1 + 0.8 * g2 + 0.6 * g3);
		float h = gr_oct(p * 0.5 + 91.9, fw * 0.5) + grain_low * gr_oct(p * 0.2 + 7.7, fw * 0.2);
		float giso = 1.0;
		if (grain_iso > 0.0) {
			vec2 ja = dFdx(p); vec2 jb = dFdy(p); float tr = dot(ja, ja) + dot(jb, jb); float dt = abs(ja.x * jb.y - ja.y * jb.x);
			float s1 = 0.5 * (tr + sqrt(max(tr * tr - 4.0 * dt * dt, 0.0)));   // largest singular value squared; smallest = dt^2 / s1
			giso = mix(1.0, smoothstep(0.25, 0.5, dt / max(s1, 1e-12)), grain_iso);
		}
		c *= 1.0 + giso * grain_amount * (g + grain_chroma * h * vec3(1.0, -0.5, -0.8));
	}
	if (pore_amount > 0.0) {
		vec2 pp = UV * vec2(pore_freq, pore_freq * grain_aspect); vec2 pfw = fwidth(pp); vec2 pi = floor(pp); float pd = 0.0;
		for (int oy = -1; oy <= 1; oy++) { for (int ox = -1; ox <= 1; ox++) {
			vec2 cell = pi + vec2(float(ox), float(oy)); float h0 = gr_hash(cell + 13.7); float h1 = gr_hash(cell + 57.1); float h2 = gr_hash(cell + 101.3);
			if (h2 < pore_density) { float r = length(pp - (cell + vec2(h0, h1))) / (pore_size * (0.7 + 0.6 * gr_hash(cell + 151.9))); pd = max(pd, (1.0 - smoothstep(0.3, 1.0, r)) * (0.5 + 0.5 * h2 / pore_density)); }
		} }
		vec2 pja = dFdx(pp); vec2 pjb = dFdy(pp); float ptr = dot(pja, pja) + dot(pjb, pjb); float pdt = abs(pja.x * pjb.y - pja.y * pjb.x);
		float ps1 = 0.5 * (ptr + sqrt(max(ptr * ptr - 4.0 * pdt * pdt, 0.0)));
		float pfade = (1.0 - smoothstep(0.5 * grain_aa, grain_aa, max(pfw.x, pfw.y))) * smoothstep(0.25, 0.5, pdt / max(ps1, 1e-12));   // no pores where they would alias or where the uv is stretched (neck)
		c *= 1.0 - pore_amount * pfade * pd;
	}
	if (sheen_amount > 0.0) {
		vec3 d = vec3(sheen_x, sheen_y, sqrt(max(1.0 - sheen_x * sheen_x - sheen_y * sheen_y, 0.0)));
		float gate = smoothstep(sheen_vmin - 0.02, sheen_vmin + 0.02, 1.0 - UV.y) * (1.0 - smoothstep(sheen_vmax - 0.02, sheen_vmax + 0.02, 1.0 - UV.y));
		c += sheen_amount * gate * pow(max(dot(n, d), 0.0), sheen_power);
	}
	if (e30_amt > 0.0 && blink_w > 0.0) { vec4 eg = texture(e30_tex, UV); c *= mix(vec3(1.0), exp(eg.rgb * 2.0 - 1.0), eg.a * e30_amt * smoothstep(e30_b0, e30_b1, blink_w)); }
	if (e30_dbg > 0.5) c = pow(e30_dbg > 1.5 ? vec3(fract(UV * 32.0), 0.0) : vec3(UV, 0.0), vec3(2.2));
	ALBEDO = max(c, vec3(0.0));
}
