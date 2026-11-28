extends RefCounted
## Act-3 world module "detail": port of engine/src/scenes/act3/world/detail.js (buildDetail: the 'density' layer).
## Module contract (see act3_world.gd): const GROUPS := [...]; static func build(group: String) -> Array of object dicts.
## Also exports templeGeo / voxelCypressGeo / arcadeBay as static funcs for compose_w.gd.
##
## Oracle map (bakeoff/godot_look/world/manifest.json; group 'density', children in JS add order):
##   detail_cypress -> 101 (merged voxel cypresses)   detail_hill1 -> 102, detail_hill2 -> 103 (voxel hill strata)
##   detail_arch    -> 104 stone S, 105 dark D, 113 roof RF   (temples, terraces, aqueduct, stoa, arch, drums)
##   detail_stacks  -> 106..112 sea stacks 0..5 and 7 (stack 6 [3400, 1300] is fully culled in the oracle: not built)
## Exactness notes: Math.hypot = V8's scaled form (hypot() below), Float32Array stores via PackedFloat32Array,
## Uint8Array colour stores truncate (int()), ExtrudeGeometry caps triangulated by a faithful Earcut port (detail_earcut.gd).
## CHECKPOINT 2026-11-28: ALL groups ported + verified. geodiff ok for 101-113 (pos/nrm 0.0; colours = the JS bit for bit,
##   the ~0.002 geodiff col diff is the oracle export's quantisation); in-order vs a full node run of detail.js
##   (tools/detail_ref.py + tools/detail_cmp.py): every object bit-identical incl. index buffers, except 16 pediment caps in 104
##   whose single cap triangle starts at another vertex (proto.gd pediment_geo2 uses PlaythruShape's Godot triangulation; same
##   triangle). Build (--nocache, 24-core box, groups in parallel): cypress 15 s, hill1 29 s, hill2 21 s, arch 14 s, stacks 12 s.

const R = preload("res://addons/playthru/world/rng.gd")
const Geo = preload("res://addons/playthru/world/geo.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const VM = preload("res://addons/playthru/world/voxel_mesher.gd")
const Shape = preload("res://addons/playthru/world/shape.gd")
const Proto = preload("res://builders/act3/proto.gd")
const Mat = preload("res://builders/act3/mat.gd")
const Earcut = preload("res://builders/act3/detail_earcut.gd")

const GROUPS := ["detail_cypress", "detail_hill1", "detail_hill2", "detail_arch", "detail_stacks"]
const IDENT := [1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0]
const PL := {"stone": 0xf4efe6, "clay": 0xe2d6c0, "rock": 0xd9ccb4, "roof": 0xe9dcc6, "meadow": 0xe6dcc8}
const SEA_Y := -200.0

# ------------------------------------------------------------------ JS maths helpers
## V8 Math.hypot(a, b): max * sqrt((a/max)^2 + (b/max)^2) (differs from sqrt(a*a + b*b) in the last bit ~40% of the time)
static func hypot(a: float, b: float) -> float:
	a = absf(a); b = absf(b); var m := maxf(a, b)
	if m == 0.0: return 0.0
	var n0 := a / m; var n1 := b / m
	return sqrt(n0 * n0 + n1 * n1) * m

static func ground_y(x: float, z: float) -> float: return Proto.terrain_height(-x, z)

## build.js SUN_DIR = Vector3(0.97, 0.13, -0.2).normalize()
static func sun_dir() -> Array:
	var l := sqrt(0.97 * 0.97 + 0.13 * 0.13 + 0.2 * 0.2); var k := 1.0 / l
	return [0.97 * k, 0.13 * k, -0.2 * k]

static func sun_safe_h(x: float, z: float, sun: Array) -> float:
	if z > -24: return INF
	var hx: float = sun[0]; var hz: float = sun[2]; var hl := hypot(hx, hz); var tanE: float = sun[1] / hl
	var s := (-24.0 - z) / (-hz / hl)
	var xs := x - s * (hx / hl)
	if xs < -300 or xs > 1800: return INF
	return s * tanE

static func safe(x: float, z: float, want: float) -> float: return minf(want, sun_safe_h(x, z, sun_dir()))

## world.js columnGeo(...).top without building the geometry (same summation order)
static func col_top(h: float, r: float, plinth: bool = true) -> float:
	var y := 0.0
	if plinth: y = r * 0.55
	y += r * 0.32; y += r * 0.16; y += r * 0.18
	y += h; y += r * 0.3; y += r * 0.24; y += r * 0.46; y += r * 0.5
	return y

# ------------------------------------------------------------------ materials
static func stone_mat(color: String = "#efe3cc", plaster: int = PL.stone, bump: float = 0.5) -> Dictionary:
	return Mat.std({"tri": {"tex": "marble", "scale": 0.02, "bump": bump, "roughVar": 0.25}, "color": C3.hex(color), "roughness": 0.72, "plaster": plaster})

static func rock_mat(plaster: int = PL.rock) -> Dictionary:
	return Mat.std({"tri": {"tex": "rock", "scale": 0.025, "bump": 0.7, "roughVar": 0.25}, "vertexColors": true, "color": [1.45, 1.45, 1.45], "roughness": 0.92, "plaster": plaster})

static func hill_mat(plaster: int = PL.meadow) -> Dictionary:
	return Mat.std({"tri": {"tex": "grass", "scale": 0.03, "bump": 0.5, "roughVar": 0.25}, "vertexColors": true, "color": [1.22, 1.22, 1.22], "roughness": 0.95, "plaster": plaster})

static func cypress_mat() -> Dictionary:
	return Mat.std({"vertexColors": true, "roughness": 0.95, "plaster": PL.clay})

static func obj(id: String, oracle: int, geo: Geo, mat: Dictionary, cast: bool = true) -> Dictionary:
	return {"id": id, "oracle": oracle, "kind": "mesh", "geo": geo, "matrix": IDENT.duplicate(), "mat": mat, "cast": cast, "recv": true}

# ------------------------------------------------------------------ voxel cypress
const CYP_DARK := [0x2f, 0x5a, 0x2a]
const CYP_LIGHT := [0x5f, 0x8e, 0x3c]
const TRUNK := [0x6b, 0x52, 0x3a]

static func voxel_cypress_geo(h: float, seed: int, v: float = 2.0) -> Geo:
	var rnd := R.new(seed); var r0 := h * (0.105 + 0.02 * rnd.next())
	var RR := int(ceilf(r0 * 1.35 / v)) + 2; var nx := 2 * RR + 1; var ny := int(ceilf(h * 1.04 / v)) + 1; var nz := nx
	var occ := PackedByteArray(); occ.resize(nx * ny * nz)
	var col := PackedByteArray(); col.resize(nx * ny * nz * 3)
	var tiers := 7 + int(floorf(rnd.next() * 4.0)); var ph := rnd.next() * 6.28; var trunkH := h * 0.06
	var nl := 6 + int(floorf(rnd.next() * 4.0))
	var LT := PackedFloat64Array(); var LA := PackedFloat64Array(); var LS := PackedFloat64Array()
	for q in nl:
		LT.append(0.15 + 0.65 * rnd.next()); LA.append(rnd.next() * 6.28); LS.append(0.10 + 0.08 * rnd.next())
	# per-column precompute (identical values to the JS per-cell computation)
	var ncol := nx * nz
	var CD := PackedFloat64Array(); CD.resize(ncol)
	var CN1 := PackedFloat64Array(); CN1.resize(ncol)     # cos(a) * 2.2 + seed
	var CN2 := PackedFloat64Array(); CN2.resize(ncol)     # sin(a) * 2.2
	var CL := PackedFloat64Array(); CL.resize(ncol * nl)  # -(da * da) / 0.35 per lobe
	for k in nz:
		for i in nx:
			var x := (i - RR) * v; var z := (k - RR) * v; var c := i + nx * k
			var a := atan2(z, x)
			CD[c] = hypot(x, z); CN1[c] = cos(a) * 2.2 + seed; CN2[c] = sin(a) * 2.2
			for q in nl:
				var da := atan2(sin(a - LA[q]), cos(a - LA[q]))
				CL[c * nl + q] = -(da * da) / 0.35
	var rt := maxf(v * 0.8, r0 * 0.18)
	var LB := PackedFloat64Array(); LB.resize(nl)
	for j in ny:
		var y := (j + 0.5) * v; var t := y / h
		if t > 1.02: continue
		var prof := pow(sin(PI * minf(1.0, 0.08 + t * 0.95)), 0.55) * (1.0 - 0.62 * pow(t, 1.25))
		if t > 0.86: prof *= maxf(0.0, (1.02 - t) / 0.16)
		var tier := 0.86 + 0.14 * pow(0.5 + 0.5 * sin(t * tiers * PI * 2.0 + ph), 1.6)
		var trunk := y < trunkH
		var rbase := r0 * prof * tier; var t9 := t * 9.0
		for q in nl:
			var dt := t - LT[q]; LB[q] = (dt * dt) / 0.004
		for k in nz:
			for i in nx:
				var c := i + nx * k; var d := CD[c]
				var rr: float
				if trunk: rr = rt
				else:
					rr = rbase * (0.92 + 0.16 * R.vnoise(CN1[c], CN2[c] + t9, seed))
					for q in nl: rr += r0 * LS[q] * exp(CL[c * nl + q] - LB[q])
				if d > rr: continue
				var idx := i + nx * (j + ny * k); occ[idx] = 1
				if trunk:
					col[idx * 3] = TRUNK[0]; col[idx * 3 + 1] = TRUNK[1]; col[idx * 3 + 2] = TRUNK[2]
				else:
					var x := (i - RR) * v; var z := (k - RR) * v
					var o := minf(1.0, d / maxf(1.0, rr)); var n := R.vnoise(x * 0.4 + seed, y * 0.35, z * 0.4)
					var w := minf(1.0, maxf(0.0, 0.15 + 0.55 * o * (0.4 + 0.6 * t) + 0.35 * (n - 0.5)))
					for q in 3: col[idx * 3 + q] = int(CYP_DARK[q] + (CYP_LIGHT[q] - CYP_DARK[q]) * w)
	return VM.mesh(nx, ny, nz, occ, col, {"s": v, "origin": [-(RR + 0.5) * v, 0.0, -(RR + 0.5) * v], "ao": 0.4})

# ------------------------------------------------------------------ temple
## p: {x, z, y, nf = 6, ns = 11, sp = 34, h = 120, r = 7.5, rotY = 0, ruin = 0, seed = 1} -> {stone: [Geo], dark: [Geo], top}
static func temple_geo(p: Dictionary) -> Dictionary:
	var x: float = p.x; var z: float = p.z; var y: float = p.y
	var nf: int = p.get("nf", 6); var ns: int = p.get("ns", 11); var sp: float = p.get("sp", 34.0); var h: float = p.get("h", 120.0)
	var r: float = p.get("r", 7.5); var rotY: float = p.get("rotY", 0.0); var ruin: float = p.get("ruin", 0.0); var seed: int = p.get("seed", 1)
	var rnd := R.new(seed); var S := []; var D := []
	var W := (nf - 1) * sp; var Ln := (ns - 1) * sp; var pad := r * 3.0
	for k in 3:
		var g := Proto.ashlar_geo(Ln + pad * 2.0 + 24.0 - k * 8, 5.0, W + pad * 2.0 + 24.0 - k * 8, 26.0, 5.0, 0.5, seed + k, 0.0)
		g.rotate_y(PI / 2.0); g.rotate_y(-PI / 2.0); g.translate(0.0, k * 5.0, 0.0); D.append(g)
	var st := Proto.stair_geo(5, 3.0, 3.5, W * 0.55); st.translate(-(Ln / 2.0 + pad + 12.0) - 17.5, -1.0, 0.0); D.append(st)
	var base := 15.0; var top := col_top(h, r)
	for i in ns:
		for j in nf:
			if not (i == 0 or i == ns - 1 or j == 0 or j == nf - 1): continue
			var cx := -Ln / 2.0 + i * sp; var cz := -W / 2.0 + j * sp
			var gone := ruin > 0 and rnd.next() < ruin * 0.35 and i > 0 and i < ns - 1
			if gone: continue
			var broken := ruin > 0 and rnd.next() < ruin * 0.4 and i > 1 and i < ns - 2
			var cg := Proto.column_geo(h, r, 20, 1 if broken else 0, seed * 31 + i * 7 + j, false)
			cg["geo"].translate(cx, base, cz); S.append(cg["geo"])
	var cw := W - sp * 1.6; var cl := Ln - sp * 2.2; var ch := top - 2.0
	for sg in [-1, 1]:
		var g := Proto.ashlar_geo(cl, ch, 6.0, 24.0, 9.0, 0.7, seed + 10 + sg); g.translate(0.0, base, sg * cw / 2.0); S.append(g)
	var g2 := Proto.ashlar_geo(cw, ch, 6.0, 24.0, 9.0, 0.7, seed + 20); g2.rotate_y(PI / 2.0); g2.translate(cl / 2.0, base, 0.0); S.append(g2)
	for sg in [-1, 1]:
		var f := Proto.ashlar_geo(cw * 0.32, ch, 6.0, 22.0, 9.0, 0.7, seed + 21 + sg); f.rotate_y(PI / 2.0); f.translate(-cl / 2.0, base, sg * cw * 0.34); S.append(f)
	var lin := Geo.box(6.0, ch * 0.3, cw * 0.4); lin.translate(-cl / 2.0, base + ch * 0.85, 0.0); S.append(lin)
	var eh := Proto.roundf_js(h * 0.26); var ey := base + top
	var roof_intact := ruin < 0.5
	for sg in [-1, 1]:
		var e := Proto.entablature_geo(Ln + r * 3.0, r * 3.2, eh, sp / 2.0); e.translate(0.0, ey, sg * W / 2.0); S.append(e)
	for sg in [-1, 1]:
		if ruin >= 0.5 and sg < 0: continue
		var e := Proto.entablature_geo(W + r * 3.0, r * 3.2, eh, sp / 2.0); e.rotate_y(PI / 2.0); e.translate(sg * Ln / 2.0, ey, 0.0); S.append(e)
		var pd := Proto.pediment_geo2(W + r * 3.0 + 8.0, W * 0.2, r * 3.4); pd.rotate_y(PI / 2.0); pd.translate(sg * Ln / 2.0, ey + eh, 0.0); S.append(pd)
	if roof_intact:
		var rf := Proto.roof_geo(W + r * 3.0 + 12.0, Ln + 6.0, W * 0.2 + 2.0); rf.rotate_y(PI / 2.0); rf.translate(0.0, ey + eh + 1.0, 0.0); D.append(rf)
	for g in S: g.rotate_y(rotY); g.translate(x, y, z)
	for g in D: g.rotate_y(rotY); g.translate(x, y, z)
	return {"stone": S, "dark": D, "top": y + ey + eh + W * 0.2}

# ------------------------------------------------------------------ terrace
static func terrace_geo(x: float, z: float, y0: float, y1: float, L: float, dep: float = 60.0, rotY: float = 0.0, seed: int = 1, stair: bool = true) -> Array:
	var S := []; var H := y1 - y0
	var w := Proto.ashlar_geo(L, H, 8.0, 26.0, 8.0, 0.7, seed); w.translate(0.0, 0.0, dep / 2.0); S.append(w)
	for sg in [-1, 1]:
		var sw := Proto.ashlar_geo(dep, H, 8.0, 26.0, 8.0, 0.7, seed + sg); sw.rotate_y(PI / 2.0); sw.translate(sg * L / 2.0, 0.0, 0.0); S.append(sw)
	S.append(Proto.place(Geo.box(L + 6.0, 3.0, 12.0), 0.0, H + 1.5, dep / 2.0))
	S.append(Proto.place(Geo.box(L, H - 1.0, dep), 0.0, (H - 1.0) / 2.0, 0.0))
	if stair:
		var n := maxi(3, int(Proto.roundf_js(H / 4.0)))
		var st := Proto.stair_geo(n, H / n, 4.5, 26.0); st.rotate_y(PI / 2.0); st.translate(L * 0.18, 0.0, dep / 2.0 + 4.5 * n + 4.0); S.append(st)
		for sg in [-1, 1]: S.append(Proto.place(Geo.box(4.0, H * 0.6, 4.5 * n), L * 0.18 + sg * 15, H * 0.3, dep / 2.0 + 4.5 * n / 2.0 + 4.0, 0.0, atan2(H, 4.5 * n) * 0.0, 0.0))
	for g in S: g.rotate_y(rotY); g.translate(x, y0, z)
	return S

# ------------------------------------------------------------------ aqueduct
static func arcade_bay(P: float, H: float, Dp: float, archW: float, archH: float) -> Geo:
	var s := Shape.new(); s.move_to(-P / 2.0, 0.0); s.line_to(P / 2.0, 0.0); s.line_to(P / 2.0, H); s.line_to(-P / 2.0, H); s.close_path()
	var hole := Shape.new(); var r := archW / 2.0; var sh := archH - r
	hole.move_to(-r, 0.0); hole.line_to(-r, sh); hole.absarc(0.0, sh, r, PI, 0.0, true); hole.line_to(r, 0.0); hole.close_path()
	s.holes.append(hole)
	var g := Earcut.extrude([s], {"depth": Dp, "curveSegments": 14}); g.translate(0.0, 0.0, -Dp / 2.0)
	var ring := Shape.new(); ring.absarc(0.0, sh, r + 3.2, 0.0, PI, false); ring.line_to(-r, sh); ring.absarc(0.0, sh, r, PI, 0.0, true); ring.close_path()
	var rg := Earcut.extrude([ring], {"depth": Dp + 1.6, "curveSegments": 14}); rg.translate(0.0, 0.0, -(Dp + 1.6) / 2.0)
	var parts := [g, rg]
	for sg in [-1, 1]: parts.append(Proto.place(Geo.box(6.0, 2.5, Dp + 2.0), sg * (r + 1.0), sh - 1.25, 0.0))
	parts.append(Proto.place(Geo.box(P, 2.2, Dp + 2.5), 0.0, H - 1.1, 0.0))
	return Proto.bake(parts)

static func aqueduct_geo(x0: float, x1: float, z: float, yb: float, yt: float, P: float = 56.0) -> Array:
	var out := []; var H1 := (yt - yb) * 0.58; var H2 := (yt - yb) * 0.3; var H3 := (yt - yb) - H1 - H2
	var b1 := arcade_bay(P, H1, 16.0, P * 0.62, H1 * 0.78); var b2 := arcade_bay(P / 2.0, H2, 12.0, P * 0.3, H2 * 0.74)
	var x := x0 + P / 2.0
	while x < x1:
		out.append(Proto.place(b1, x, yb, z)); out.append(Proto.place(b2, x - P / 4.0, yb + H1, z)); out.append(Proto.place(b2, x + P / 4.0, yb + H1, z))
		out.append(Proto.place(Geo.box(P, H3 * 0.55, 14.0), x, yb + H1 + H2 + H3 * 0.275, z))
		for sg in [-1, 1]: out.append(Proto.place(Geo.box(P - 0.6, H3 * 0.45, 2.6), x, yb + H1 + H2 + H3 * 0.775, z + sg * 5.7))
		x += P
	return out

# ------------------------------------------------------------------ voxel strata
const SAND := [0xc9, 0xb3, 0x8c]
const ROCK := [0xb3, 0x9f, 0x80]
const ROCKD := [0x8a, 0x77, 0x60]
const GRASS := [0x5e, 0x9a, 0x2c]
const GRASS2 := [0x7f, 0xb8, 0x40]

static func mix3(a: Array, b: Array, t: float) -> Array:
	return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]

static func strata_col(x: float, y: float, z: float, seed: float, band: float = 7.0) -> Array:
	var b := floorf(y / band); var tone := R.vnoise(b * 0.77, seed, 3); var streak := R.vnoise(x * 0.05 + z * 0.05, y * 0.01, seed + 5)
	var c := mix3(ROCK, ROCKD, minf(1.0, maxf(0.0, 0.15 + 0.6 * tone + 0.35 * (streak - 0.5))))
	if R.vnoise(b * 1.3, 7, seed) > 0.72: c = mix3(c, SAND, 0.55)
	return c

static func _put(col: PackedByteArray, idx: int, c: Array) -> void:
	col[idx * 3] = int(c[0]); col[idx * 3 + 1] = int(c[1]); col[idx * 3 + 2] = int(c[2])

static func sea_stack_geo(x: float, z: float, r: float = 70.0, top: float = 60.0, base: float = -215.0, v: float = 4.0, seed: int = 1) -> Dictionary:
	var RR := int(ceilf(r * 1.5 / v)) + 1; var nx := 2 * RR + 1; var nz := nx; var ny := int(ceilf((top - base) / v)) + 2
	var occ := PackedByteArray(); occ.resize(nx * ny * nz)
	var col := PackedByteArray(); col.resize(nx * ny * nz * 3)
	var ncol := nx * nz
	var CD := PackedFloat64Array(); CD.resize(ncol); var CA := PackedFloat64Array(); CA.resize(ncol); var CB := PackedFloat64Array(); CB.resize(ncol)
	for k in nz:
		for i in nx:
			var lx := (i - RR) * v; var lz := (k - RR) * v; var a := atan2(lz, lx); var c := i + nx * k
			CD[c] = hypot(lx, lz); CA[c] = cos(a) * 1.6 + seed; CB[c] = sin(a) * 1.6
	var FB := PackedFloat64Array(); FB.resize(ncol); var fb_band := -1
	for j in ny:
		var y := base + (j + 0.5) * v
		if y > top: break
		var t := (y - base) / (top - base)
		var band := int(floorf((y - base) / (v * 3.0))); var ledge := 1.0 + 0.12 * (R.vnoise(band * 0.9, seed, 1) - 0.5) * 2.0
		var rj := r * ledge * (1.12 - 0.25 * t + 0.08 * sin(t * 3.0 + seed))
		if band != fb_band:
			fb_band = band
			for c in ncol: FB[c] = R.fbm(CA[c], CB[c] + band * 0.07, 3, seed)
		var grass := y > top - v * 1.5
		for k in nz:
			for i in nx:
				var c := i + nx * k
				var rr := rj * (0.78 + 0.34 * FB[c])
				if CD[c] > rr: continue
				var idx := i + nx * (j + ny * k); occ[idx] = 1
				var lx := (i - RR) * v; var lz := (k - RR) * v
				var cc: Array = mix3(GRASS, GRASS2, R.vnoise(lx * 0.08, lz * 0.08, seed)) if grass else strata_col(x + lx, y, z + lz, seed)
				if y < -192: cc = mix3(SAND, cc, 0.4)
				_put(col, idx, cc)
	var geo := VM.mesh(nx, ny, nz, occ, col, {"s": v, "origin": [x - (RR + 0.5) * v, base, z - (RR + 0.5) * v], "ao": 0.35})
	return {"geo": geo, "top": top}

static func hill_strata_geo(x0: float, x1: float, z0: float, z1: float, v: float = 5.0, step: float = 10.0, seed: int = 1) -> Geo:
	var nx := int(ceilf((x1 - x0) / v)); var nz := int(ceilf((z1 - z0) / v))
	var hs := PackedFloat32Array(); hs.resize(nx * nz); var hmax := -1e9; var hmin := 1e9
	for k in nz:
		for i in nx:
			var x := x0 + (i + 0.5) * v; var z := z0 + (k + 0.5) * v; var h := ground_y(x, z)
			hs[i + nx * k] = h; hmax = maxf(hmax, h); hmin = minf(hmin, h)
	var yb := floorf((hmin - 12.0) / v) * v; var ny := int(ceilf((hmax + step + 4.0 - yb) / v))
	var occ := PackedByteArray(); occ.resize(nx * ny * nz)
	var col := PackedByteArray(); col.resize(nx * ny * nz * 3)
	for k in nz:
		var z := z0 + (k + 0.5) * v
		var fade := minf(1.0, maxf(0.0, (-z - 430.0) / 120.0))
		if fade <= 0: continue
		for i in nx:
			var x := x0 + (i + 0.5) * v; var h: float = hs[i + nx * k]
			var hx: float = hs[mini(nx - 1, i + 1) + nx * k] - hs[maxi(0, i - 1) + nx * k]
			var hz: float = hs[i + nx * mini(nz - 1, k + 1)] - hs[i + nx * maxi(0, k - 1)]
			var slope := hypot(hx, hz) / (2.0 * v)
			var st := step * (0.8 + 0.5 * R.vnoise(x * 0.004, z * 0.004, seed))
			var q := ceilf((h + 2.0) / st) * st + 2.0 * (R.vnoise(x * 0.03, z * 0.03, seed + 2) - 0.5) * v
			var topY := minf(q, h + st * fade + 2.0)
			if topY <= h - v: continue
			var jt := int(floorf((topY - yb) / v))
			var jb := maxi(0, int(floorf((h - 10.0 - yb) / v)))
			var gcol = null
			var j := jb
			while j <= jt and j < ny:
				var y := yb + (j + 0.5) * v; var idx := i + nx * (j + ny * k); occ[idx] = 1
				var c := mix3(strata_col(x, y, z, seed, 6.0), SAND, 0.25)
				if (j == jt and slope < 1.6) or (j == jt - 1 and slope < 0.35):
					if gcol == null:
						var g := mix3(GRASS, GRASS2, R.vnoise(x * 0.02, z * 0.02, seed + 3)); var m := 0.85 + 0.2 * R.vnoise(x * 0.2, z * 0.2, 9)
						gcol = [g[0] * m, g[1] * m, g[2] * m]
					c = gcol
				_put(col, idx, c)
				j += 1
	return VM.mesh(nx, ny, nz, occ, col, {"s": v, "origin": [x0, yb, z0], "ao": 0.2})

# ------------------------------------------------------------------ the layer
const T_LIST := [
	{"x": 1500.0, "z": -760.0, "nf": 6, "ns": 13, "sp": 34.0, "h": 120.0, "rotY": 0.0, "ruin": 0.0, "seed": 11},
	{"x": 2350.0, "z": -640.0, "nf": 6, "ns": 11, "sp": 30.0, "h": 100.0, "rotY": 0.2, "ruin": 0.6, "seed": 12},
	{"x": 720.0, "z": -980.0, "nf": 8, "ns": 15, "sp": 32.0, "h": 115.0, "rotY": -0.15, "ruin": 0.0, "seed": 13},
	{"x": 3300.0, "z": -900.0, "nf": 6, "ns": 13, "sp": 34.0, "h": 120.0, "rotY": 0.1, "ruin": 0.0, "seed": 14},
	{"x": -150.0, "z": -820.0, "nf": 6, "ns": 9, "sp": 30.0, "h": 100.0, "rotY": -0.4, "ruin": 0.5, "seed": 15},
]
const ST_LIST := [[3960.0, 175.0, 70.0, -10.0], [2200.0, 880.0, 90.0, 40.0], [2900.0, 640.0, 60.0, 10.0], [1700.0, 1250.0, 110.0, 70.0],
	[-250.0, 760.0, 80.0, 20.0], [600.0, 1150.0, 95.0, 55.0], [3400.0, 1300.0, 120.0, 90.0], [1150.0, 1500.0, 70.0, 30.0]]
const STACK_ORACLE := [106, 107, 108, 109, 110, 111, -1, 112]

## S / D / RF of buildDetail (everything except the cypresses, hill strata and the stack voxels)
static func build_arch() -> Array:
	var S := []; var D := []; var RF := []
	for p in T_LIST:
		var y := ground_y(p.x, p.z) + 6.0
		var hMax := safe(p.x, p.z, 1e9) - y; var h := maxf(50.0, minf(p.h, hMax - 70.0))
		var q: Dictionary = p.duplicate(); q["y"] = y; q["h"] = h; q["r"] = h / 16.0
		var tg := temple_geo(q)
		S.append_array(tg.stone)
		var nd: int = tg.dark.size()
		for i in nd: (RF if (i >= nd - 1 and p.ruin < 0.5) else D).append(tg.dark[i])
		D.append_array(terrace_geo(p.x, p.z, y - 30.0, y, (p.ns + 1) * p.sp + 70.0, (p.nf + 1) * p.sp + 60.0, p.rotY + PI / 2.0 * 0.0, p.seed + 50, true))
	var TR := [[1100.0, -600.0, 260.0, 22.0], [1180.0, -660.0, 200.0, 18.0], [1950.0, -560.0, 300.0, 20.0], [2050.0, -620.0, 220.0, 24.0], [400.0, -700.0, 240.0, 20.0], [2800.0, -700.0, 260.0, 22.0], [3000.0, -760.0, 200.0, 26.0]]
	for i in TR.size():
		var x: float = TR[i][0]; var z: float = TR[i][1]; var L: float = TR[i][2]; var H: float = TR[i][3]
		var y := ground_y(x, z)
		D.append_array(terrace_geo(x, z, y - 4.0, y + minf(H, safe(x, z, 1e9) - y - 4.0), L, 70.0, 0.0, 200 + i))
	S.append_array(aqueduct_geo(1620.0, 3900.0, 175.0, SEA_Y - 8.0, -14.0, 58.0))
	for i in ST_LIST.size():
		var x: float = ST_LIST[i][0]; var z: float = ST_LIST[i][1]; var r: float = ST_LIST[i][2]; var top: float = ST_LIST[i][3]
		if i % 2 == 0:
			var tg := temple_geo({"x": x, "z": z, "y": top, "nf": 4, "ns": 6, "sp": r * 0.32, "h": r * 0.9, "r": r * 0.055, "rotY": i * 0.7, "ruin": 0.0 if i == 0 else 0.45, "seed": 400 + i})
			S.append_array(tg.stone); D.append_array(tg.dark)
		else:
			for k in 5:
				var a := k * 1.256 + i; var rr := r * 0.45
				var cg := Proto.column_geo(r * (0.6 + 0.3 * ((k * 7) % 3)), r * 0.06, 20, k % 2, 500 + i * 10 + k)
				cg["geo"].translate(x + cos(a) * rr, top, z + sin(a) * rr); S.append(cg["geo"])
	# stoa
	var z := -96.0; var rs := R.new(91); var run := []
	var flush := func() -> void:
		if run.size() > 1:
			var xa: float = run[0].x; var xb: float = run[run.size() - 1].x
			var e := Proto.entablature_geo(xb - xa + 30.0, 30.0, 30.0, 21.0); e.translate((xa + xb) / 2.0, run[0].y, z); S.append(e)
			var rf := Proto.roof_geo(70.0, xb - xa + 34.0, 16.0); rf.rotate_y(PI / 2.0); rf.translate((xa + xb) / 2.0, run[0].y + 30.0, z - 30.0); RF.append(rf)
		run.clear()
	var xk := 1660.0; var kk := 0
	while xk <= 2480.0:
		var rv := rs.next(); var y := ground_y(xk, z)
		if rv < 0.1:
			flush.call()
		else:
			var broken := rv < 0.3
			var cg := Proto.column_geo(150.0, 8.5, 20, 1 if broken else 0, 600 + kk); cg["geo"].translate(xk, y, z); S.append(cg["geo"])
			if broken: flush.call()
			else: run.append({"x": xk, "y": y + cg["top"]})
		xk += 42.0; kk += 1
	flush.call()
	var wall := Proto.ashlar_geo(840.0, 120.0, 10.0, 30.0, 12.0, 0.7, 95); wall.translate(2070.0, ground_y(2070.0, -160.0) - 2.0, -160.0); D.append(wall)
	for k in 3:
		var st := Proto.ashlar_geo(860.0 - k * 8, 4.0, 110.0 - k * 10, 40.0, 4.0, 0.5, 96 + k, 0.0); st.translate(2070.0, ground_y(2070.0, -120.0) - 9.0 + k * 4, -125.0); D.append(st)
	# low terrace + triumphal arch
	D.append_array(terrace_geo(780.0, -265.0, ground_y(780.0, -265.0) - 3.0, ground_y(780.0, -265.0) + 16.0, 900.0, 40.0, 0.0, 120))
	var ax := 1480.0; var az := -270.0; var ay := ground_y(ax, az) - 2.0
	var H := minf(150.0, safe(ax, az, 1e9) - ay - 2.0); var Wd := 120.0; var P := 26.0
	var sh := Shape.new(); sh.move_to(-Wd / 2.0, 0.0); sh.line_to(Wd / 2.0, 0.0); sh.line_to(Wd / 2.0, H); sh.line_to(-Wd / 2.0, H); sh.close_path()
	var r := Wd / 2.0 - P; var hole := Shape.new(); hole.move_to(-r, 0.0); hole.line_to(-r, H * 0.62 - r); hole.absarc(0.0, H * 0.62 - r, r, PI, 0.0, true); hole.line_to(r, 0.0); hole.close_path(); sh.holes.append(hole)
	var g := Earcut.extrude([sh], {"depth": 34.0, "curveSegments": 16}); g.translate(0.0, 0.0, -17.0)
	var attic := Geo.box(Wd + 8.0, 6.0, 40.0); attic.translate(0.0, H * 0.78, 0.0)
	var parts := [g, attic]
	for sx in [-1, 1]:
		var c: Geo = Proto.column_geo(H * 0.62, 4.5, 20, 0, 700 + sx, true)["geo"]; c.translate(sx * (Wd / 2.0 - 13.0), 0.0, 19.0); parts.append(c)
	var arch := Proto.bake(parts); arch.rotate_y(PI / 2.0 - 0.3); arch.translate(ax, ay, az); S.append(arch)
	for k in 4:
		var b := Geo.box(22.0 + 8 * k, 10.0, 14.0); b.rotate_y(k * 1.3); b.rotate_z(0.08 * k); b.translate(ax + 40.0 + 18 * k, ground_y(ax + 40.0, az + 20.0) + 3.0, az + 30.0 - 9 * k); D.append(b)
	# fallen drums / stumps
	var rr2 := R.new(131)
	for k in 26:
		var x := 1250.0 + rr2.next() * 1500.0; var zz := -60.0 - rr2.next() * 260.0
		if absf(x - 1480.0) < 90 and absf(zz + 270.0) < 70: continue
		if rr2.next() < 0.5:
			var hh := 20.0 + 40.0 * rr2.next(); var rad := 7.0 + 3.0 * rr2.next()
			var cg := Proto.column_geo(hh, rad, 20, 1, 800 + k); cg["geo"].translate(x, ground_y(x, zz) - 1.0, zz); S.append(cg["geo"])
		else:
			var d := Geo.cylinder(8.0, 8.0, 22.0, 20); d.rotate_z(PI / 2.0); d.rotate_y(rr2.next() * 3.0); d.translate(x, ground_y(x, zz) + 7.0, zz); D.append(d)
	return [obj("detail_stone", 104, Proto.bake(S), stone_mat("#efe3cc")), obj("detail_dark", 105, Proto.bake(D), stone_mat("#d8c7a6", PL.clay)),
		obj("detail_roof", 113, Proto.bake(RF), stone_mat("#c47a58", PL.roof, 0.3))]

static func build_cypress() -> Array:
	var CY := []; var rc := R.new(77)
	var tree := func(x: float, z: float, h: float) -> void:
		var y := ground_y(x, z); var hh := minf(h, safe(x, z, 1e9) - y - 2.0)
		if hh < 40: return
		var g := voxel_cypress_geo(hh, 1000 + CY.size(), 2.5 if hh > 150 else 2.0); g.rotate_y(rc.next() * 6.28); g.translate(x, y - 2.0, z); CY.append(g)
	var row := func(xa: float, za: float, xb: float, zb: float, n: int, h0: float, h1: float) -> void:
		for k in n:
			var u := float(k) / (n - 1) if n > 1 else 0.0
			var tx := xa + (xb - xa) * u + (rc.next() - 0.5) * 6.0; var tz := za + (zb - za) * u + (rc.next() - 0.5) * 6.0; var th := h0 + (h1 - h0) * rc.next()
			tree.call(tx, tz, th)
	row.call(1290.0, -300.0, 1380.0, -650.0, 8, 110.0, 150.0); row.call(1350.0, -290.0, 1440.0, -640.0, 8, 110.0, 150.0)
	row.call(1620.0, -430.0, 2650.0, -470.0, 13, 95.0, 140.0)
	row.call(560.0, -420.0, 980.0, -460.0, 7, 100.0, 140.0)
	for q in [[985.0, -335.0], [1115.0, -335.0]]: tree.call(q[0], q[1], 135.0)
	for t in T_LIST:
		for k in 6:
			var a := rc.next() * 6.28; var d: float = (t.ns * t.sp) * (0.6 + 0.25 * rc.next())
			var tx: float = t.x + cos(a) * d; var tz: float = t.z + sin(a) * d * 0.6; var th := 90.0 + 60.0 * rc.next()
			tree.call(tx, tz, th)
	row.call(2900.0, -560.0, 3600.0, -640.0, 9, 100.0, 150.0); row.call(-500.0, -520.0, 200.0, -560.0, 9, 100.0, 150.0)
	return [obj("detail_cypress", 101, Geo.merge(CY), cypress_mat())]

static func build(group: String) -> Array:
	match group:
		"detail_cypress": return build_cypress()
		"detail_hill1": return [obj("detail_hill1", 102, hill_strata_geo(-900.0, 4200.0, -1700.0, -430.0, 5.0, 11.0, 21), hill_mat())]
		"detail_hill2": return [obj("detail_hill2", 103, hill_strata_geo(-1500.0, 4800.0, -3600.0, -1690.0, 8.0, 20.0, 22), hill_mat())]
		"detail_arch": return build_arch()
		"detail_stacks":
			var out := []
			for i in ST_LIST.size():
				if STACK_ORACLE[i] < 0: continue
				var s := sea_stack_geo(ST_LIST[i][0], ST_LIST[i][1], ST_LIST[i][2], ST_LIST[i][3], SEA_Y - 15.0, 4.0, 300 + i)
				out.append(obj("detail_stack%d" % i, STACK_ORACLE[i], s.geo, rock_mat()))
			return out
	push_error("unknown group " + group)
	return []
