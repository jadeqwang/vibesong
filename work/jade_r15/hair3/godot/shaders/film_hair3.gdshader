shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, alpha_to_coverage;
// film_hair3 (hair3): alpha = comb texture sampled at (UV.x, COLOR.a): COLOR.a is the atlas v (1 = solid, lower = strands thin out); flow stays in COLOR.rgb -> tangents.
// based on film_hair_alpha (r17 hair2): film_hair + alpha read from albedo_tex.a through UV (scalp cap baked from the turnaround drawings, shell rim strand tips;
// the shell's strand UVs are shifted into an opaque band of the texture; UV2 is NOT used: it arrives garbled in this viewer). Alpha-to-coverage in the OPAQUE pass (MSAA): soft edges, depth written, no sorting. streak_tex is not used here.
// Film-look hair: very dark wrapped diffuse + Kajiya-Kay two-band sheen (primary: narrow, cool, shifted to the tip;
// secondary: wide, warm, shifted to the root), fine strand noise along the hair direction.
// Hair direction comes from screen-space derivatives of UV (v runs ALONG the hair, u across), so no tangents are
// needed; set uv_along_u = true if the new hair maps u along the strand. Falls back to "down the surface" without UVs.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable; // optional grey streak map
uniform vec3 base_color : source_color = vec3(0.028, 0.025, 0.025);
uniform bool uv_along_u = false;
uniform bool use_tangents = false;       // set by viewer when the mesh has tangents (smooth; else per-triangle derivatives)
uniform float wrap = 0.7;
uniform vec3 spec1_color = vec3(0.05, 0.05, 0.056);
uniform float spec1_gloss = 140.0;
uniform float spec1_shift = -0.10;
uniform vec3 spec2_color = vec3(0.008, 0.007, 0.0065);
uniform float spec2_gloss = 10.0;
uniform float spec2_shift = 0.12;
uniform float adapt_spm = 0.0;           // >0: strands per metre, octave chosen per pixel (for UVs that are not metric across the hair, e.g. hair_d)
uniform float strand_density = 180.0;    // strands per unit of the across-hair UV
uniform float strand_stretch = 1.5;      // noise frequency along the strand (per UV unit; viewer sets ~2.3 per metre)
uniform float strand_sharp = 2.5;        // >1: fewer, thinner bright strands
uniform float strand_shift = 0.10;       // per-strand jitter of the highlight position
uniform float strand_albedo = 0.7;      // per-strand brightness variation
uniform float strand_spec = 0.9;         // per-strand sheen break-up
uniform vec3 rim_color : source_color = vec3(0.30, 0.27, 0.26);
uniform float rim_amount = 0.05;
uniform float rim_power = 3.0;
uniform float shadow_amount = 0.5;
uniform float alpha_gain = 1.25;          // >1 thickens the baked strands
uniform float alpha_cut = 0.02;
uniform float alpha_edge = 0.45;
uniform float soft_fill = 0.85;        // r2: translucent fill between comb strands
uniform float soft_lo = 0.10;
uniform float cam_spec = 1.0;         // r4: 1 = the sheen is lit from a camera-following key (like the painted skin), 0 = world lights
uniform vec3 cam_dir = vec3(-0.078, 0.669, 0.739);   // view-space direction to that key (= the world key as seen by the front camera)
uniform float cap_dark = 0.55;        // r4: scalp cap / root gradient albedo factor (root shadow, no grey sheen)
uniform vec3 part_color : source_color = vec3(0.70, 0.53, 0.46);   // r4: skin-coloured part line (UV.x >= 2500)
uniform float ring_amount = 0.0;      // r5: broad soft highlight band (volume shading either side of the part): gaussian in dot(normal, cam_dir), broken up by the strand noise
uniform vec3 ring_color = vec3(0.06, 0.058, 0.062);
uniform float ring_c = 0.78;
uniform float ring_w = 0.14;
uniform float ring_strand = 0.3;      // strand break-up of the band (high values make overlapping locks flicker light/dark at the roots)
uniform float cap_pow = 1.25;         // r5: scalp cap root-gradient exponent (higher = longer faint tail on the skin: a soft root shadow)
uniform float cap_in = 0.0;           // r5: 1 = the solid interior of the scalp cap is shaded like hair (no flat black void where it shows under a hem, e.g. above the ear)
uniform float part_var = 0.0;         // r5: part line alpha irregularity along its length (0 = uniform)
uniform float ring_side = 0.0;        // r6: 0..1 weakens the ring band on the SIDES of the head (model-space normal x): the band covered the whole side dome in profile (hair V 46 vs drawing 38); 0 = round-5 behaviour
uniform float fine_aa = 0.0;         // r10: > 0 = strand noise built from metric octaves only, each faded by its own pixel footprint ACROSS the strand (1 = fade as a cell nears 1 px). 0 = round-9 behaviour (its 'mid' / 'clump' terms were 0.1 / 0.5 mm wide on the hair3 UVs: sub-pixel noise = the weave / moire in wide shots)
uniform float clump_amount = 0.0;    // r10: lock-scale tone (dark valleys between clumps, on albedo, rim AND sheen): smooth 2D noise in the strand UV (u assumed metric across, as on hair3 meshes). 0 = off
uniform float clump_f = 5.0;         // r10: clumps per UV unit across (hair3: 1 UV unit = 64 mm, so 5 = 13 mm clumps)
uniform float clump_len = 6.0;       // r10: clump changes per metre along the strand
uniform float clump_bias = 0.6;      // r10: 0..1, higher = darker on average
uniform float mid_gain = 1.0;        // r10: weight of the 3-strand-wide streaks (needs fine_aa > 0)
uniform float len_amount = 0.0;     // r11: broad soft strand sheen on the camera-facing lengths (gaussian in dot(normal, cam_dir) around len_c: upright surfaces facing the camera), strongly broken up by the strand noise. Needs smooth proxy normals (hair3 gen pn=1). 0 = off = round-10 behaviour
uniform vec3 ring_dir = vec3(0.0, 0.0, 0.0);   // r11: view-space key direction for the ring band only (zero = cam_dir): a higher key puts the band beside the part instead of on the hairline
uniform float len_c = 0.6;
uniform float len_w = 0.2;
uniform float len_strand = 1.0;
uniform float len_side = 0.0;       // r11: 0..1 weakens the length sheen on the SIDES of the head (model-space normal x), like ring_side: in profile the whole side mass faces the camera
uniform vec3 len_color = vec3(0.06, 0.058, 0.062);
uniform float root_amount = 0.0;    // r11: root shadow: sheen terms (band, length sheen, Kajiya-Kay) and rim fade towards the strand root (1 - UV.y = metres from the root on hair3 meshes: the glTF export flips v; flagged cards / cap / part excluded). 0 = off
uniform float root_len = 0.035;
uniform float strand_soft = 0.0;    // r11: 0 = hard strand cells (flat stripes with hard edges in zooms); > 0 blends each strand cell into its neighbour across the strand (1 = fully smooth). Only with fine_aa > 0
varying float rsv;
varying vec3 tv;
varying float cv;
varying float av;
varying float sn;
varying float spk;
varying float nxm;
float h1(float x) { return fract(sin(x * 127.1) * 43758.5453); }
float vn(vec2 p) { // value noise, cell = one strand across, smooth along
	float i = floor(p.x); float j = floor(p.y); float f = p.y - j; f = f * f * (3.0 - 2.0 * f);
	return mix(h1(i * 1.37 + j * 57.0), h1(i * 1.37 + (j + 1.0) * 57.0), f);
}
float vnl(float i, float y, float lvl) { // value noise along y for strand cell i of octave lvl
	float j = floor(y); float f = y - j; f = f * f * (3.0 - 2.0 * f); float k = i * 1.37 + lvl * 131.7;
	return mix(h1(k + j * 57.0), h1(k + (j + 1.0) * 57.0), f);
}
float nested(vec2 uv, float lvl) { // each strand inherits most of its parent strand's value: octave changes do not show as bands
	float i = floor(uv.x * exp2(lvl)); float y = uv.y * strand_stretch;
	return 0.5 * vnl(floor(i * 0.5), y, lvl - 1.0) + 0.3 * vnl(floor(i * 0.25), y, lvl - 2.0) + 0.2 * vnl(i, y, lvl);
}
float sm2(vec2 p) { // r10: smooth 2D value noise
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h1(i.x * 1.37 + i.y * 57.0), h1((i.x + 1.0) * 1.37 + i.y * 57.0), f.x), mix(h1(i.x * 1.37 + (i.y + 1.0) * 57.0), h1((i.x + 1.0) * 1.37 + (i.y + 1.0) * 57.0), f.x), f.y);
}
float octn(vec2 uv, float lt, float l, float st, float seed, float cpp) { // r10: one metric noise octave at level lt (cross-faded between integer levels), faded to 0.5 by its footprint (cpp = cells per pixel at level l)
	float a = floor(lt); float f = smoothstep(0.2, 0.8, lt - a); float y = uv.y * strand_stretch * st; float c0 = cpp * exp2(a - l);
	float v0 = mix(vnl(floor(uv.x * exp2(a)) + seed, y, a + seed), 0.5, smoothstep(0.35, 0.8, c0));
	float v1 = mix(vnl(floor(uv.x * exp2(a + 1.0)) + seed, y, a + 1.0 + seed), 0.5, smoothstep(0.35, 0.8, c0 * 2.0));
	return mix(v0, v1, f);
}
float vsoft(float x, float y, float lvl) { // r11: strand cell value blended across the strand
	float i = floor(x); float f = smoothstep(0.5 - 0.5 * strand_soft, 0.5 + 0.5 * strand_soft, x - i);
	return mix(vnl(i, y, lvl), vnl(i + 1.0, y, lvl), f);
}
float nested_soft(vec2 uv, float lvl, float c) {
	float x = uv.x * exp2(lvl); float y = uv.y * strand_stretch;
	return 0.5 * mix(vsoft(x * 0.5, y, lvl - 1.0), 0.5, smoothstep(0.35, 0.8, c * 0.5)) + 0.3 * mix(vsoft(x * 0.25, y, lvl - 2.0), 0.5, smoothstep(0.35, 0.8, c * 0.25)) + 0.2 * mix(vsoft(x, y, lvl), 0.5, smoothstep(0.35, 0.8, c));
}
float nested_aa(vec2 uv, float lvl, float c) { // r10: nested() with each generation faded by its own footprint (c = cells per pixel at lvl)
	float i = floor(uv.x * exp2(lvl)); float y = uv.y * strand_stretch;
	return 0.5 * mix(vnl(floor(i * 0.5), y, lvl - 1.0), 0.5, smoothstep(0.35, 0.8, c * 0.5)) + 0.3 * mix(vnl(floor(i * 0.25), y, lvl - 2.0), 0.5, smoothstep(0.35, 0.8, c * 0.25)) + 0.2 * mix(vnl(i, y, lvl), 0.5, smoothstep(0.35, 0.8, c));
}
float strands(vec2 uv, float dens, float fade) {
	float fine = vn(vec2(uv.x * dens, uv.y * strand_stretch));
	float mid = vn(vec2(uv.x * dens * 0.31 + 11.0, uv.y * strand_stretch * 0.6 + 3.0));
	float clump = vn(vec2(uv.x * dens * 0.07 + 5.0, uv.y * strand_stretch * 0.3 + 7.0));
	fine = mix(fine, 0.5, fade);          // fade the finest band when it would alias
	return clamp(pow(fine, strand_sharp) * 0.55 * (1.0 + strand_sharp) * 0.5 + mid * 0.27 + clump * 0.18, 0.0, 1.5);   // sharp = thin bright strands
}
void vertex() { av = COLOR.a; nxm = NORMAL.x; }
void fragment() {
	vec2 uv = uv_along_u ? UV.yx : UV;
	vec3 n = normalize(NORMAL);
	if (!FRONT_FACING) { n = -n; NORMAL = n; }   // single-layer shell seen from inside: without this the rim term is 1 on back faces (pale shards at the hair edge)
	vec3 v = normalize(VIEW);
	// direction of increasing v on the surface (view space)
	vec3 dpx = dFdx(VERTEX); vec3 dpy = dFdy(VERTEX);
	float dux = dFdx(uv.x); float duy = dFdy(uv.x);
	vec3 t = dpx * duy - dpy * dux;
	if (dot(t, t) < 1e-20) {
		vec3 upv = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
		t = upv - n * dot(upv, n);
	}
	if (use_tangents) t = uv_along_u ? TANGENT : BINORMAL;
	t = normalize(t - n * dot(t, n) + vec3(1e-6));
	// strand noise: fine + coarse clumps
	float s; float cvv = 1.0;
	if (adapt_spm > 0.0) {
		// r13d generated hair: the across-strand UV is not metric (strands fan out from the part), so pick the noise octave from the
		// local UV-per-metre and cross-fade between octaves: constant strands per metre, strands split as the hair fans out.
		float upm = length(vec2(dux / max(length(dpx), 1e-7), duy / max(length(dpy), 1e-7)));
		float l = log2(adapt_spm / max(upm, 1e-3)); float l0 = floor(l); float f = smoothstep(0.2, 0.8, l - l0);
		float pxm = 1.0 / max(sqrt(length(dpx) * length(dpy)), 1e-7);          // pixels per metre
		float fade = smoothstep(0.5, 1.4, adapt_spm / pxm);                     // strands narrower than ~1 px: fade the finest band
		float fine = mix(nested(uv, l0), nested(uv, l0 + 1.0), f);
		fine = mix(fine, 0.5, fade);
		float mid = vn(vec2(uv.x * adapt_spm * 0.31 + 11.0, uv.y * strand_stretch * 0.6 + 3.0));
		float clump = vn(vec2(uv.x * adapt_spm * 0.07 + 5.0, uv.y * strand_stretch * 0.3 + 7.0));
		s = clamp(pow(fine, strand_sharp) * 0.55 * (1.0 + strand_sharp) * 0.5 + mid * 0.27 + clump * 0.18, 0.0, 1.5);
		if (fine_aa > 0.0) {
			float cpp = fwidth(uv.x) * exp2(l) * fine_aa;
			if (strand_soft > 0.0) fine = mix(nested_soft(uv, l0, cpp * exp2(l0 - l)), nested_soft(uv, l0 + 1.0, cpp * exp2(l0 + 1.0 - l)), f);
			else fine = mix(nested_aa(uv, l0, cpp * exp2(l0 - l)), nested_aa(uv, l0 + 1.0, cpp * exp2(l0 + 1.0 - l)), f);
			mid = octn(uv, l - 1.7, l, 0.6, 11.0, cpp); clump = octn(uv, l - 3.8, l, 0.3, 5.0, cpp);
			s = clamp(pow(fine, strand_sharp) * 0.55 * (1.0 + strand_sharp) * 0.5 + (0.5 + (mid - 0.5) * mid_gain) * 0.27 + clump * 0.18, 0.0, 1.5);
		}
	} else {
		float fw = fwidth(uv.x) * strand_density;
		s = strands(uv, strand_density, smoothstep(0.6, 1.6, fw));
	}
	if (clump_amount > 0.0) cvv = max(1.0 + clump_amount * (smoothstep(0.2, 0.8, 0.65 * sm2(vec2(uv.x * clump_f + 31.0, uv.y * clump_len)) + 0.35 * sm2(vec2(uv.x * clump_f * 2.3 + 7.0, uv.y * clump_len * 1.7 + 3.0))) - clump_bias), 0.0);
	sn = s;
	tv = t;
	cv = cvv;
	float dd = cvv;
	rsv = (root_amount > 0.0 && UV.x < 500.0) ? mix(1.0 - root_amount, 1.0, smoothstep(0.0, root_len, 1.0 - UV.y)) : 1.0;
	if (root_amount > 0.0 && UV.x > 500.0 && UV.x < 1500.0) { rsv = 1.0 - root_amount; }   // r11: the scalp cap is all root: without this it showed as a grey bow-tie between the shadowed lock roots at the hairline centre
	ALBEDO = base_color * (1.0 + strand_albedo * (s - 0.5) * 2.0) * dd * mix(1.0, rsv, 0.7);
	ROUGHNESS = 0.9; SPECULAR = 0.05;
	float fres = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), rim_power);
	EMISSION = rim_color * rim_amount * fres * dd * rsv;
	vec2 auv = vec2(UV.x, 1.0 - clamp(av, 0.004, 0.996));
	// r2: comb strands (sharpened by hand) over a smooth translucent fill: alpha-to-coverage turns the fill into real partial coverage, so roots,
	// curtain edges and tips fade softly instead of ending in a razor edge. av 0.75+ = solid, lower = thinner fill and sparser strands.
	float comb = clamp(texture(albedo_tex, auv).a * alpha_gain, 0.0, 1.0);
	float comb_s = clamp((comb - alpha_edge) / max(fwidth(comb), 0.0001) + 0.5, 0.0, 1.0);
	float fill = soft_fill * smoothstep(soft_lo, 0.78, av);
	float dz = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)))) - 0.5;
	float al = max(comb_s * smoothstep(0.02, 0.30, av + comb * 0.2), fill);
	float A = av > 0.985 ? 1.0 : clamp(al + dz * 0.11 * step(0.02, al) * step(al, 0.98), 0.0, 1.0);
	// r3: scalp cap (flagged by UV.x >= 500): soft root gradient, unsharpened fine comb only modulates it (no comb teeth at the hairline)
	spk = 1.0;
	if (UV.x > 2500.0) { float pv = mix(1.0, 0.3 + 1.2 * vn(vec2(7.0, UV.y * 170.0)) * (0.6 + 0.8 * vn(vec2(3.0, UV.y * 37.0))), part_var); A = clamp(av * pv + dz * 0.08 * step(0.02, av), 0.0, 1.0); ALBEDO = part_color; EMISSION = vec3(0.0); spk = 0.0; }   // r4: part line, skin tint, no sheen
	else if (UV.x > 1500.0) { A = clamp(av + dz * 0.10 * step(0.02, av) * step(av, 0.97), 0.0, 1.0); spk = 0.35; }   // r4: fine hair cards (sideburn, flyaways): pure soft alpha, no comb
	else if (UV.x > 500.0) { float cin = cap_in * smoothstep(0.90, 0.985, av); spk = mix(0.15, 1.0, cin); ALBEDO *= mix(cap_dark, 1.0, cin); EMISSION = vec3(0.0); if (av <= 0.985) { float gcap = pow(smoothstep(0.0, 0.97, av), cap_pow); A = clamp(gcap * (0.93 + 0.14 * comb) + dz * 0.09 * step(0.02, gcap), 0.0, 1.0); } }
	// Godot only passes alpha through to coverage when ALPHA_ANTIALIASING_EDGE is written, and then sharpens it to (a - edge) / max(fwidth(a), 1e-4) + 0.5.
	// Feeding edge + (A - 0.5) * 1e-4 makes that expression return A itself: smooth partial coverage, no alpha blend, no sorting.
	if (A <= 0.004) discard;
	ALPHA = 0.5 + (pow(A, 0.6) - 0.5) * 0.0001;
	ALPHA_ANTIALIASING_EDGE = 0.5;
	ALPHA_SCISSOR_THRESHOLD = 0.0;   // must be 0: Godot adds it to the edge
}
float kk(vec3 t, vec3 h, float gloss) {
	float th = dot(t, h);
	return smoothstep(-1.0, 0.0, th) * pow(sqrt(max(1.0 - th * th, 0.0)), gloss);
}
void light() {
	float ndl = dot(NORMAL, LIGHT);
	float d = clamp((ndl + wrap) / (1.0 + wrap), 0.0, 1.0);
	float att = mix(1.0, ATTENUATION, shadow_amount);
	DIFFUSE_LIGHT += d * att * LIGHT_COLOR / PI;
	vec3 ls = normalize(mix(LIGHT, normalize(cam_dir), cam_spec));
	vec3 h = normalize(ls + VIEW);
	float j = (sn - 0.5) * 2.0 * strand_shift;
	vec3 t1 = normalize(tv + NORMAL * (spec1_shift + j));
	vec3 t2 = normalize(tv + NORMAL * (spec2_shift + j));
	float brk = 1.0 + strand_spec * (sn - 0.5) * 2.0;
	vec3 sp = spec1_color * kk(t1, h, spec1_gloss) * brk + spec2_color * kk(t2, h, spec2_gloss) * (0.5 + sn);
	float rd = (dot(NORMAL, normalize(dot(ring_dir, ring_dir) > 0.0001 ? ring_dir : cam_dir)) - ring_c) / ring_w;
	sp += ring_amount * (1.0 - ring_side * clamp(nxm * nxm, 0.0, 1.0)) * ring_color * exp(-rd * rd) * (1.0 + ring_strand * (sn - 0.5) * 2.0);
	if (len_amount > 0.0) { float rl = (dot(NORMAL, normalize(cam_dir)) - len_c) / len_w; sp += len_amount * (1.0 - len_side * clamp(nxm * nxm, 0.0, 1.0)) * len_color * exp(-rl * rl) * max(1.0 + len_strand * (sn - 0.5) * 2.0, 0.0); }
	SPECULAR_LIGHT += spk * cv * rsv * sp * smoothstep(-0.5, 0.4, mix(ndl, dot(NORMAL, ls), cam_spec)) * att * LIGHT_COLOR / PI;
}
