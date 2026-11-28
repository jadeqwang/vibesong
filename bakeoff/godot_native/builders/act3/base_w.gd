extends RefCounted
## Act-3 world module "base": build.js + the prototype world (world.js) groups. Module contract (see act3_world.gd):
##   const GROUPS := [...]; static func build(group: String) -> Array of object dicts

const R = preload("res://addons/playthru/world/rng.gd")
const Geo = preload("res://addons/playthru/world/geo.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const Proto = preload("res://builders/act3/proto.gd")

const GROUPS := ["meadow", "tufts", "boulders", "ruins", "avenue", "mesas", "mesa_grass", "sea"]
const Mat = preload("res://builders/act3/mat.gd")
const VM = preload("res://addons/playthru/world/voxel_mesher.gd")
const MIRROR := [-1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0]

## build.js lush(): the post-flood full colour (more saturated, greener)
static func lush(c: Array) -> Array:
	var h := C3.get_hsl(c)
	if h[0] > 0.07 and h[0] < 0.22: h[0] += (0.24 - h[0]) * 0.45
	return C3.hsl(h[0], minf(1.0, h[1] * 1.45 + 0.05), minf(0.62, h[2] * 1.04))

static func lush_array(a: PackedFloat32Array) -> PackedFloat32Array:
	for i in a.size() / 3:
		var c := lush([a[i * 3], a[i * 3 + 1], a[i * 3 + 2]])
		a[i * 3] = c[0]; a[i * 3 + 1] = c[1]; a[i * 3 + 2] = c[2]
	return a

static func _obj(id: String, oracle: int, o: Dictionary, matrix: Array) -> Dictionary:
	o["id"] = id; o["oracle"] = oracle; o["matrix"] = matrix
	return o

static func build(group: String) -> Array:
	match group:
		"meadow":
			var o := Proto.meadow(-3600.0, 1600.0, -4200.0)
			o["geo"].col = lush_array(o["geo"].col)
			return [_obj("meadow", 2, o, MIRROR)]
		"tufts":
			var o := Proto.tufts(60000, -2000.0, 700.0)
			o["inst_col"] = lush_array(o["inst_col"])
			return [_obj("tufts", 3, o, MIRROR)]
		"boulders":
			var o := Proto.boulders()
			o["mat"]["tri"]["bump"] = minf(o["mat"]["tri"]["bump"], 0.55)   # build.js: soften the prototype's bump
			return [_obj("boulders", 4, o, MIRROR)]
		"ruins":
			var r := Proto.ruins()
			# build.js: marble texture, bump <= 0.55, colour lerped toward #fff4e0 by 0.4 (ruins + monument share mat / matD)
			var out := []
			for q in [["ruins_L", 5, "L", "#e6dac2"], ["ruins_LD", 6, "LD", "#cdbd9e"], ["monument_A", 7, "monA", "#e6dac2"], ["monument_B", 8, "monB", "#cdbd9e"]]:
				var m := Proto.stone_mat(q[3]); m["tri"]["tex"] = "marble"; m["tri"]["bump"] = minf(m["tri"]["bump"], 0.55)
				m["color"] = C3.lerp(m["color"], C3.hex("#fff4e0"), 0.4)
				out.append(_obj(q[0], q[1], {"kind": "mesh", "geo": r[q[2]], "mat": m, "cast": true, "recv": true}, MIRROR))
			return out
		"avenue": return avenue()
		"mesas": return mesas()
		"mesa_grass": return [mesa_grass()]
		"sea":
			# env.js makeSea(SEA_Y): 400000-unit plane, rotation.x = -PI/2 (the sky sphere is Godot's sky: nothing to build)
			var mat := {"type": "ShaderMaterial", "kind": "sea", "side": 0, "uniforms": {}}
			return [_obj("sea", 1, {"kind": "mesh", "geo": Geo.plane(400000, 400000), "mat": mat, "cast": false, "recv": false}, M4.trs(0, SEA_Y, 0, -PI / 2.0))]
	push_error("unknown group " + group)
	return []

# ------------------------------------------------------------------ build.js: cypress avenue + background clumps
const PLASTER3 := {"stone": 0xf4efe6, "clay": 0xe2d6c0, "meadow": 0xe6dcc8, "rock": 0xd9ccb4, "mesa": 0xeee5d4}
const MESA_A := {"x0": 560.0, "x1": 1000.0, "z0": 260.0, "z1": 540.0, "top": 10.0}
const MESA_B := {"x0": 1090.0, "x1": 1560.0, "z0": 240.0, "z1": 560.0, "top": 10.0}
const SEA_Y := -200.0

static func ground_y(x: float, z: float) -> float: return Proto.terrain_height(-x, z)

## detail.js voxelCypressGeo: flame-shaped voxel cypress, base at y = 0
static func voxel_cypress_geo(h: float, seed: int, v: float = 2.0) -> Geo:
	var rnd := R.new(seed); var r0 := h * (0.105 + 0.02 * rnd.next())
	var Rr := int(ceilf(r0 * 1.35 / v)) + 2; var nx := 2 * Rr + 1; var ny := int(ceilf(h * 1.04 / v)) + 1; var nz := nx
	var occ := PackedByteArray(); occ.resize(nx * ny * nz); var col := PackedByteArray(); col.resize(nx * ny * nz * 3)
	var tiers := 7 + int(floorf(rnd.next() * 4)); var ph := rnd.next() * 6.28; var trunkH := h * 0.06
	var nl := 6 + int(floorf(rnd.next() * 4)); var lobes := []
	for q in nl:
		var lt := 0.15 + 0.65 * rnd.next(); var la := rnd.next() * 6.28; var ls := 0.10 + 0.08 * rnd.next()
		lobes.append([lt, la, ls])
	var DARK := [0x2f, 0x5a, 0x2a]; var LIGHT := [0x5f, 0x8e, 0x3c]; var TRUNK := [0x6b, 0x52, 0x3a]
	# per-column geometry (independent of y)
	var cd := PackedFloat64Array(); cd.resize(nx * nz); var ca := PackedFloat64Array(); ca.resize(nx * nz)
	for k in nz:
		for i in nx:
			var x := (i - Rr) * v; var z := (k - Rr) * v
			cd[i + nx * k] = sqrt(x * x + z * z); ca[i + nx * k] = atan2(z, x)
	for j in ny:
		var y := (j + 0.5) * v; var t := y / h
		if t > 1.02: continue
		var prof := pow(sin(PI * minf(1.0, 0.08 + t * 0.95)), 0.55) * (1.0 - 0.62 * pow(t, 1.25))
		if t > 0.86: prof *= maxf(0.0, (1.02 - t) / 0.16)
		var tier := 0.86 + 0.14 * pow(0.5 + 0.5 * sin(t * tiers * PI * 2.0 + ph), 1.6)
		for k in nz:
			for i in nx:
				var x := (i - Rr) * v; var z := (k - Rr) * v; var d := cd[i + nx * k]; var a := ca[i + nx * k]
				var rr: float
				if y < trunkH: rr = maxf(v * 0.8, r0 * 0.18)
				else:
					rr = r0 * prof * tier * (0.92 + 0.16 * R.vnoise(cos(a) * 2.2 + seed, sin(a) * 2.2 + t * 9.0, seed))
					for L in lobes:
						var da := atan2(sin(a - L[1]), cos(a - L[1])); var dt: float = t - L[0]
						rr += r0 * L[2] * exp(-(da * da) / 0.35 - (dt * dt) / 0.004)
				if d > rr: continue
				var idx := i + nx * (j + ny * k); occ[idx] = 1
				if y < trunkH:
					col[idx * 3] = TRUNK[0]; col[idx * 3 + 1] = TRUNK[1]; col[idx * 3 + 2] = TRUNK[2]
				else:
					var outv := minf(1.0, d / maxf(1.0, rr)); var n := R.vnoise(x * 0.4 + seed, y * 0.35, z * 0.4)
					var w := minf(1.0, maxf(0.0, 0.15 + 0.55 * outv * (0.4 + 0.6 * t) + 0.35 * (n - 0.5)))
					for q in 3: col[idx * 3 + q] = int(DARK[q] + (LIGHT[q] - DARK[q]) * w) & 255
	return VM.mesh(nx, ny, nz, occ, col, {"s": v, "origin": [-(Rr + 0.5) * v, 0.0, -(Rr + 0.5) * v], "ao": 0.4})

static func avenue() -> Array:
	var rnd := R.new(77); var out := []
	for k in 9:
		var x := 262.0 + 74.0 * k + (rnd.next() - 0.5) * 8.0; var z := -47.0 + (rnd.next() - 0.5) * 4.0; var h := 125.0 + rnd.next() * 45.0
		var g := voxel_cypress_geo(h, 500 + k, 2.0)
		var ry := rnd.next() * 6.28
		var m := Mat.std({"vertexColors": true, "roughness": 0.95, "plaster": PLASTER3.clay})
		out.append(_obj("avenue_%d" % k, 9 + k, {"kind": "mesh", "geo": g, "mat": m, "cast": true, "recv": true}, M4.trs(x, ground_y(x, z) - 2.0, z, 0.0, ry, 0.0)))
	var spots := [[900, -520, 1.2], [180, -560, 1], [480, -470, 0.9], [1500, -420, 1.3], [1180, -470, 1.0], [1230, -500, 0.85], [2000, -380, 1.2], [2060, -420, 1.0],
		[760, -900, 1.4], [820, -940, 1.1], [300, -1200, 1.5], [1600, -1100, 1.6], [1700, -1150, 1.3], [2400, -900, 1.6], [-200, -800, 1.2], [-260, -840, 1.0], [-120, -300, 1.1], [-60, -380, 0.9]]
	var cg := []
	for i in spots.size():
		var sx: float = spots[i][0]; var sz: float = spots[i][1]; var ss: float = spots[i][2]
		var h := (140.0 + rnd.next() * 90.0) * ss; var g := voxel_cypress_geo(h, 900 + i, 2.5)
		g.rotate_y(rnd.next() * 6.28); g.translate(sx, ground_y(sx, sz) - 2.0, sz); cg.append(g)
	var cm := Mat.std({"vertexColors": true, "roughness": 0.95, "plaster": PLASTER3.clay})
	out.append(_obj("clumps", 18, {"kind": "mesh", "geo": Geo.merge(cg), "mat": cm, "cast": true, "recv": true}, M4.identity()))
	return out

# ------------------------------------------------------------------ build.js: mesas
static func make_mesa(M: Dictionary, seed: int, top_kind: String) -> Dictionary:
	var rnd := R.new(seed); var s := 6.0
	var x0: float = M.x0; var x1: float = M.x1; var z0: float = M.z0; var z1: float = M.z1; var top: float = M.top
	var grass := [C3.hex("#6d9e3c"), C3.hex("#7cad46"), C3.hex("#5c8e33"), C3.hex("#86b552")]
	var paver := C3.hex("#cdbd9e"); var rock := C3.hex("#b9a68a")
	var margin := func(x: float, z: float) -> float: return 4.0 + 16.0 * R.fbm(x * 0.02, z * 0.02, 3, seed)
	var inside := func(x: float, z: float) -> bool:
		var m: float = margin.call(x, z); return x > x0 + m and x < x1 - m and z > z0 + m and z < z1 - m
	var P := PackedFloat64Array(); var Cc := PackedFloat32Array()
	var x := x0
	while x < x1:
		var z := z0
		while z < z1:
			var cx := x + s / 2.0; var cz := z + s / 2.0
			if inside.call(cx, cz):
				var edge: bool = not inside.call(cx + s, cz) or not inside.call(cx - s, cz) or not inside.call(cx, cz + s) or not inside.call(cx, cz - s)
				var c: Array
				if top_kind == "grass": c = C3.mul(grass[int(floorf(R.fbm(cx * 0.05, cz * 0.05, 2, 3) * 4.0)) % 4], 0.92 + 0.12 * rnd.next())
				else:
					var px := floorf(cx / 18.0); var pz := floorf(cz / 18.0); c = C3.offset_hsl(paver, 0, 0, (R.vnoise(px * 1.3, pz * 1.7, seed) - 0.5) * 0.12)
				if edge: c = C3.lerp(c, rock, 0.4)
				P.append(cx); P.append(top - s / 2.0); P.append(cz); Cc.append(c[0]); Cc.append(c[1]); Cc.append(c[2])
			z += s
		x += s
	# sides: fine voxel cliff
	var v := 3.0; var yb := SEA_Y - 21.0; var yt := top - s; var pad := 12.0
	var gx0 := x0 - pad; var gz0 := z0 - pad; var nx := int(ceilf((x1 - x0 + 2 * pad) / v)); var nz := int(ceilf((z1 - z0 + 2 * pad) / v)); var ny := int(ceilf((yt - yb) / v))
	var occ := PackedByteArray(); occ.resize(nx * ny * nz); var col := PackedByteArray(); col.resize(nx * ny * nz * 3)
	var cm := PackedFloat64Array(); cm.resize(nx * nz); var c8 := PackedFloat64Array(); c8.resize(nx * nz)
	for k in nz:
		for i in nx:
			var xx := gx0 + (i + 0.5) * v; var zz := gz0 + (k + 0.5) * v
			cm[i + nx * k] = margin.call(xx, zz); c8[i + nx * k] = 3.0 if R.vnoise(xx * 0.2 + zz * 0.2, 0.5, seed + 8) > 0.82 else 0.0
	for j in ny:
		var y := yb + (j + 0.5) * v
		var b := floorf((yt - y) / 11.0); var off := 2.5 if b == 0 else (R.vnoise(b * 0.83, seed, 4) - 0.45) * 9.0
		off = off + (-6.0 if y < SEA_Y + 14.0 else 0.0)
		var bnd := floorf((yt - y) / 11.0); var tone := R.vnoise(bnd * 0.77, seed, 3); var pale := R.vnoise(bnd * 1.3, 7, seed) > 0.7
		for k in nz:
			for i in nx:
				var xx := gx0 + (i + 0.5) * v; var zz := gz0 + (k + 0.5) * v
				var m := cm[i + nx * k] + off + 3.0 * (R.vnoise(xx * 0.09 + zz * 0.09, y * 0.012, seed + 6) - 0.5) + c8[i + nx * k]
				if not (xx > x0 + m and xx < x1 - m and zz > z0 + m and zz < z1 - m): continue
				var idx := i + nx * (j + ny * k); occ[idx] = 1
				var streak := R.vnoise((xx + zz) * 0.05, y * 0.02, seed + 5)
				var tt := minf(1.0, maxf(0.0, 0.2 + 0.55 * tone + 0.4 * (streak - 0.5)))
				var r := 0xb9 + (0x8c - 0xb9) * tt; var g := 0xa6 + (0x7a - 0xa6) * tt; var bl := 0x8a + (0x64 - 0x8a) * tt
				if pale: r = r * 0.5 + 0xd8 * 0.5; g = g * 0.5 + 0xc4 * 0.5; bl = bl * 0.5 + 0x9a * 0.5
				if y < SEA_Y + 14.0: r = r * 0.5 + 0xd8 * 0.5; g = g * 0.5 + 0xc4 * 0.5; bl = bl * 0.5 + 0x9a * 0.5
				var sh := 0.9 + 0.15 * R.vnoise(xx * 0.5, y * 0.33, zz * 0.5)
				col[idx * 3] = int(minf(255.0, r * sh)) & 255; col[idx * 3 + 1] = int(minf(255.0, g * sh)) & 255; col[idx * 3 + 2] = int(minf(255.0, bl * sh)) & 255
	var sides := VM.mesh(nx, ny, nz, occ, col, {"s": v, "origin": [gx0, yb, gz0], "ao": 0.35})
	return {"sides": sides, "tops": Proto.boxes(P, Cc, s)}

static func mesas() -> Array:
	var out := []
	for q in [[MESA_A, 3, "grass", "mesaA", 19], [MESA_B, 5, "paver", "mesaB", 21]]:
		var r := make_mesa(q[0], q[1], q[2])
		var rm := Mat.std({"tri": {"tex": "rock", "scale": 0.02, "bump": 0.55, "roughVar": 0.25}, "roughness": 0.9, "vertexColors": true, "color": [1.3, 1.3, 1.3], "plaster": PLASTER3.rock})
		out.append(_obj(q[3] + "_sides", q[4], {"kind": "mesh", "geo": r["sides"], "mat": rm, "cast": true, "recv": true}, M4.identity()))
		var tm := Mat.std({"tri": {"tex": "stone", "scale": 0.03, "bump": 0.55, "roughVar": 0.25}, "roughness": 0.9, "plaster": PLASTER3.mesa})
		if q[2] == "paver": tm["tri"]["tex"] = "marble"; tm["color"] = C3.hex("#fff4e2")
		var t: Dictionary = r["tops"]; t["mat"] = tm; t["cast"] = true; t["recv"] = true
		out.append(_obj(q[3] + "_tops", q[4] + 1, t, M4.identity()))
	return out

static func mesa_grass() -> Dictionary:
	var r2 := R.new(31); var greens := [C3.hex("#6f9a36"), C3.hex("#86a744"), C3.hex("#9aaf4c"), C3.hex("#5d8530"), C3.hex("#78a03c")]
	var parts := []; var aa := [-0.5, 0.15, 0.75]
	for i in 3:
		var a: float = aa[i]; var b := Geo.box(0.42, 1, 0.42); b.translate(0, 0.5, 0); b.rotate_z(0.22 * cos(a * 4.0)); b.rotate_x(0.22 * sin(a * 4.0))
		b.translate(0.5 * cos(a * 4.0 + i), 0, 0.5 * sin(a * 4.0 + i)); b.uv = PackedFloat32Array(); parts.append(b)
	var blade := Geo.merge(parts)
	var xf := PackedFloat32Array(); var ic := PackedFloat32Array()
	for i in 60000:
		var x: float = MESA_A.x0 + 22.0 + r2.next() * (MESA_A.x1 - MESA_A.x0 - 44.0); var z: float = MESA_A.z0 + 22.0 + r2.next() * (MESA_A.z1 - MESA_A.z0 - 44.0)
		var dens := R.fbm(x * 0.02, z * 0.02, 2, 5)
		if r2.next() > 0.2 + 0.8 * dens:
			r2.next(); r2.next(); continue
		var h := 0.35 + 0.9 * r2.next() * (0.4 + dens)
		var m := M4.compose(x, MESA_A.top, z, M4.quat_from_euler(0.0, r2.next() * 6.28, 0.0), 0.9, h, 0.9)
		xf.append_array(PackedFloat32Array(m))
		var c := C3.mul(greens[int(floorf(r2.next() * 5.0))], 0.85 + 0.3 * dens); ic.append(c[0]); ic.append(c[1]); ic.append(c[2])
	var mat := Mat.std({"roughness": 0.9, "plaster": PLASTER3.meadow})
	return _obj("mesa_grass", 23, {"kind": "inst", "geo": blade, "inst_xf": xf, "inst_col": ic, "mat": mat, "cast": false, "recv": true}, M4.identity())
