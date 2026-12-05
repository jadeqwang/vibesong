shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, alpha_to_coverage;
// Max hair2 (12-05): SUPERSET of film_hair_alpha. Meshes with UV.x < 500 (round-1 hair, Jade's hair2) render exactly as before.
// New path, flagged by UV.x: [1000,2000) inner mass (opaque, crevice black), [2000,3000) scalp cap (UV.y = alpha: soft root gradient),
// >= 3000 lock: UV.x = 3000 + 2*lock_id + across(0..1), UV.y = t along the lock (0 root .. 1 tip). The new path is lit by a CAMERA-RELATIVE key
// (like the drawing: every view lit from the viewer side) and output as emission (albedo 0, light() adds nothing): per-lock root occlusion,
// ridge/edge darkening, fine strands, Kajiya-Kay sheen along the flow tangent, soft alpha tips (alpha-to-coverage, no blend).
// film_hair_alpha (r17 hair2): film_hair + alpha read from albedo_tex.a through UV (scalp cap baked from the turnaround drawings, shell rim strand tips;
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
uniform float alpha_gain = 1.6;          // >1 thickens the baked strands
uniform float alpha_cut = 0.02;
uniform float alpha_edge = 0.45;

uniform vec3 mx_crevice : source_color = vec3(0.05, 0.043, 0.036);   // deep black between locks (sRGB-ish, linear tonemap)
uniform vec3 mx_body : source_color = vec3(0.16, 0.145, 0.13);       // lit lock body
uniform vec3 mx_sheen : source_color = vec3(0.26, 0.25, 0.25);       // sheen colour (neutral-cool)
uniform vec3 mx_key = vec3(-0.25, 0.75, 0.6);                        // view-space direction to the camera-relative key
uniform float mx_wrap = 0.5;
uniform float mx_gloss = 30.0;
uniform float mx_shift = -0.05;
uniform float mx_sheen_amt = 1.0;
uniform float mx_root = 0.30;        // root occlusion length (fraction of the lock)
uniform float mx_root_dark = 0.15;   // brightness at the root (x body)
uniform float mx_edge = 0.35;        // across-lock edge darkening width
uniform float mx_edge_dark = 0.35;
uniform float mx_strands = 9.0;      // strands across one lock
uniform float mx_strand_amt = 0.45;
uniform float mx_var = 0.25;         // per-lock brightness variation
uniform float mx_tip0 = 0.80;        // alpha fade starts at this t
uniform float mx_tip_a = 0.15;
uniform float mx_feather = 0.25;   // across-lock alpha feather near the tip (ridge units)       // alpha at the very tip
uniform float mx_mass = 0.35;        // inner mass brightness (x body)
uniform float mx_cap_pow = 1.6;
uniform float mx_cap_b = 0.5;        // cap brightness (x crevice..body)
varying float newp;
varying vec3 tv;
varying float sn;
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
float strands(vec2 uv, float dens, float fade) {
	float fine = vn(vec2(uv.x * dens, uv.y * strand_stretch));
	float mid = vn(vec2(uv.x * dens * 0.31 + 11.0, uv.y * strand_stretch * 0.6 + 3.0));
	float clump = vn(vec2(uv.x * dens * 0.07 + 5.0, uv.y * strand_stretch * 0.3 + 7.0));
	fine = mix(fine, 0.5, fade);          // fade the finest band when it would alias
	return clamp(pow(fine, strand_sharp) * 0.55 * (1.0 + strand_sharp) * 0.5 + mid * 0.27 + clump * 0.18, 0.0, 1.5);   // sharp = thin bright strands
}

float mxh(float x) { return fract(sin(x * 91.345 + 3.7) * 47453.5453); }
void mx_path(vec2 uv0, vec3 n, vec3 v, vec3 t, inout vec3 col, inout float A) {
	vec3 L = normalize(mx_key);
	float dif = clamp((dot(n, L) + mx_wrap) / (1.0 + mx_wrap), 0.0, 1.0);
	vec3 h = normalize(L + v);
	if (uv0.x >= 3000.0) {
		float q = uv0.x - 3000.0; float id = floor(q * 0.5); float a = clamp(q - id * 2.0, 0.0, 1.0); float tt = clamp(uv0.y, 0.0, 1.0);
		float ridge = 1.0 - abs(a * 2.0 - 1.0);
		float var_ = 1.0 + mx_var * (mxh(id) - 0.5) * 2.0;
		float occ = mix(mx_root_dark, 1.0, smoothstep(0.0, mx_root, tt));
		float edg = mix(mx_edge_dark, 1.0, smoothstep(0.0, mx_edge, ridge));
		float st = vn(vec2(a * mx_strands + id * 13.0, tt * 2.5 + id)) ;
		float st2 = vn(vec2(a * mx_strands * 2.7 + id * 5.0 + 3.0, tt * 4.0));
		float sv = 1.0 + mx_strand_amt * ((st * 0.65 + st2 * 0.35) - 0.5) * 2.0;
		float b = occ * edg * var_ * sv;
		vec3 base = mix(mx_crevice, mx_body, clamp(b * dif, 0.0, 1.5));
		float th = dot(normalize(t + n * (mx_shift + (st - 0.5) * 0.12)), h);
		float kk_ = pow(sqrt(max(1.0 - th * th, 0.0)), mx_gloss);
		col = base + mx_sheen * mx_sheen_amt * kk_ * occ * edg * (0.6 + 0.8 * st) * smoothstep(-0.2, 0.4, dot(n, L));
		A = mix(1.0, mx_tip_a, smoothstep(mx_tip0, 1.0, tt));
		A *= mix(1.0, smoothstep(0.0, mx_feather, ridge), smoothstep(mx_tip0 - 0.1, 1.0, tt));
	} else if (uv0.x >= 2000.0) {
		col = mix(mx_crevice, mx_body, mx_cap_b * dif);
		A = pow(clamp(uv0.y, 0.0, 1.0), mx_cap_pow);
	} else {
		float st = vn(vec2(uv0.x * 300.0, uv0.y * 60.0));
		col = mix(mx_crevice, mx_body, mx_mass * dif * (0.7 + 0.6 * st));
		A = 1.0;
	}
}
void fragment() {
	newp = UV.x >= 999.0 ? 1.0 : 0.0;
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
	float s;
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
	} else {
		float fw = fwidth(uv.x) * strand_density;
		s = strands(uv, strand_density, smoothstep(0.6, 1.6, fw));
	}
	sn = s;
	tv = t;
	float dd = 1.0;
	ALBEDO = base_color * (1.0 + strand_albedo * (s - 0.5) * 2.0) * dd;
	ROUGHNESS = 0.9; SPECULAR = 0.05;
	float fres = pow(1.0 - clamp(dot(n, v), 0.0, 1.0), rim_power);
	EMISSION = rim_color * rim_amount * fres * dd;
	if (newp > 0.5) {
		vec3 col; float A;
		mx_path(vec2(UV.x, 1.0 - UV.y), n, v, t, col, A);   // glTF export flips v: undo, so uv0.y = Blender v (t along the lock / cap alpha)
		ALBEDO = vec3(0.0); SPECULAR = 0.0; ROUGHNESS = 1.0; EMISSION = col;
		float dz = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)))) - 0.5;
		A = clamp(A + dz * 0.08 * step(0.02, A) * step(A, 0.98), 0.0, 1.0);
		if (A <= 0.004) discard;
		ALPHA = 0.5 + (A - 0.5) * 0.0001;   // hair3 trick: Godot sharpens (a - edge)/fwidth + .5 -> returns A: smooth partial coverage, no blend
		ALPHA_ANTIALIASING_EDGE = 0.5;
		ALPHA_SCISSOR_THRESHOLD = 0.0;
	} else {
	ALPHA = clamp(texture(albedo_tex, UV).a * alpha_gain, 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = alpha_cut;
	ALPHA_ANTIALIASING_EDGE = alpha_edge;
	ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(albedo_tex, 0));
	}
}
float kk(vec3 t, vec3 h, float gloss) {
	float th = dot(t, h);
	return smoothstep(-1.0, 0.0, th) * pow(sqrt(max(1.0 - th * th, 0.0)), gloss);
}
void light() {
	if (newp < 0.5) {
	float ndl = dot(NORMAL, LIGHT);
	float d = clamp((ndl + wrap) / (1.0 + wrap), 0.0, 1.0);
	float att = mix(1.0, ATTENUATION, shadow_amount);
	DIFFUSE_LIGHT += d * att * LIGHT_COLOR / PI;
	vec3 h = normalize(LIGHT + VIEW);
	float j = (sn - 0.5) * 2.0 * strand_shift;
	vec3 t1 = normalize(tv + NORMAL * (spec1_shift + j));
	vec3 t2 = normalize(tv + NORMAL * (spec2_shift + j));
	float brk = 1.0 + strand_spec * (sn - 0.5) * 2.0;
	vec3 sp = spec1_color * kk(t1, h, spec1_gloss) * brk + spec2_color * kk(t2, h, spec2_gloss) * (0.5 + sn);
	SPECULAR_LIGHT += sp * smoothstep(-0.5, 0.4, ndl) * att * LIGHT_COLOR / PI;
	}
}
