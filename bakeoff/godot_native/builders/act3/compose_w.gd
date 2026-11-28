extends RefCounted
## Act-3 world module "compose": port of engine/src/scenes/act3/world/compose.js (buildCompose: shot composition layer).
## Module contract (see act3_world.gd). templeGeo / voxelCypressGeo / arcadeBay come from detail_w.gd (like the JS imports).
## NOTE: the group cache hash covers this file only; after editing detail_w.gd / detail_earcut.gd rebuild with --nocache.
##
## Oracle map (bakeoff/godot_look/world/manifest.json):
##   compose_arcade  -> 114 ruined sea arcade (root 'compose')
##   compose_ink     -> 115..122 floating ink strokes (pie: main 115, tail 116, debris 117; dian: 118; mirrored pie: 119, 120,
##                      121; heng: main 122 — the heng debris mesh is fully culled in the oracle: not built)
##   compose_islands -> 123..129 voxel islands 1..7 (island 0 [5200, 2600] is culled: its mesh is not built, only its peak)
##   compose_isl_temples -> 130 (island temples, stone), compose_isl_cypress -> 131 (island cypress groves)
## Not ported: parapets (WIDE-shot only, never visible in the oracle shot), shot_s88 / s101 / s108 framing groups (time-gated,
## not in the oracle). compose.update(t, camera) visibility is scene behaviour (oracle tracks).
## CHECKPOINT 2026-11-28: ALL groups ported + verified: geodiff ok for 114-131; in-order vs node compose.js bit-identical
##   (except 42 pediment-cap vertices in 130, see detail_w.gd). Build: arcade 0.1 s, ink 1.8 s, islands 5.3 s, isl_temples 9.8 s,
##   isl_cypress 4.7 s.

const R = preload("res://addons/playthru/world/rng.gd")
const Geo = preload("res://addons/playthru/world/geo.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const VM = preload("res://addons/playthru/world/voxel_mesher.gd")
const Proto = preload("res://builders/act3/proto.gd")
const Mat = preload("res://builders/act3/mat.gd")
const DW = preload("res://builders/act3/detail_w.gd")

const GROUPS := ["compose_arcade", "compose_ink", "compose_islands", "compose_isl_temples", "compose_isl_cypress"]
const PL := {"stone": 0xf4efe6, "ink": 0xece4d4, "rock": 0xd9ccb4, "meadow": 0xe6dcc8, "clay": 0xe2d6c0}
const SEA_Y := -200.0

static func ink_mat() -> Dictionary:
	return Mat.std({"vertexColors": true, "roughness": 0.55, "metalness": 0.05, "plaster": PL.ink})

static func isl_rock_mat() -> Dictionary:
	return Mat.std({"tri": {"tex": "rock", "scale": 0.006, "bump": 0.5, "roughVar": 0.25}, "vertexColors": true, "color": [1.35, 1.35, 1.35], "roughness": 0.95, "plaster": PL.rock})

static func obj(id: String, oracle: int, geo: Geo, mat: Dictionary, matrix: Array = DW.IDENT, cast: bool = true) -> Dictionary:
	return {"id": id, "oracle": oracle, "kind": "mesh", "geo": geo, "matrix": matrix.duplicate(), "mat": mat, "cast": cast, "recv": true}

# ------------------------------------------------------------------ voxel.js distToEdge8 (Float32Array)
static func _g(D: PackedFloat32Array, w: int, h: int, x: int, y: int) -> float:
	return 0.0 if (x < 0 or y < 0 or x >= w or y >= h) else D[y * w + x]

static func dist_to_edge8(mask: PackedByteArray, w: int, h: int) -> PackedFloat32Array:
	var D := PackedFloat32Array(); D.resize(w * h); var S := sqrt(2.0)
	for i in w * h: D[i] = 1e6 if mask[i] else 0.0
	for y in h:
		for x in w:
			var i := y * w + x
			if D[i] == 0.0: continue
			D[i] = minf(minf(minf(minf(D[i], _g(D, w, h, x - 1, y) + 1.0), _g(D, w, h, x, y - 1) + 1.0), _g(D, w, h, x - 1, y - 1) + S), _g(D, w, h, x + 1, y - 1) + S)
	for y in range(h - 1, -1, -1):
		for x in range(w - 1, -1, -1):
			var i := y * w + x
			if D[i] == 0.0: continue
			D[i] = minf(minf(minf(minf(D[i], _g(D, w, h, x + 1, y) + 1.0), _g(D, w, h, x, y + 1) + 1.0), _g(D, w, h, x + 1, y + 1) + S), _g(D, w, h, x - 1, y + 1) + S)
	return D

# ------------------------------------------------------------------ ink strokes
## -> {parts: [Geo, (tail Geo)], cutAt: [x, y], tailDir: [x, y]}
static func stroke_geos(kind: String, v: float, seed: int) -> Dictionary:
	var rnd := R.new(seed)
	var PX := PackedFloat64Array(); var PY := PackedFloat64Array(); var PW := PackedFloat64Array(); var PT := PackedFloat64Array()
	var N := 220
	for i in N + 1:
		var t := float(i) / N; var x: float; var y: float; var w: float
		if kind == "pie":
			var u := 1.0 - t
			x = u * u * 86.0 + 2.0 * t * u * 60.0 + t * t * 0.0; y = u * u * 104.0 + 2.0 * t * u * 46.0 + t * t * 0.0
			w = 23.0 * (1.0 - 0.9 * pow(t, 1.25)) + (7.0 * (1.0 - t / 0.1) if t < 0.1 else 0.0)
		elif kind == "heng":
			x = 136.0 * t; y = 7.0 * sin(PI * t) - 3.0 * t
			w = 15.0 + (7.0 * (1.0 - t / 0.1) if t < 0.1 else 0.0) + (12.0 * sin(PI * (t - 0.85) / 0.15) if t > 0.85 else 0.0)
			if t > 0.93:
				y -= (t - 0.93) / 0.07 * 9.0; x -= (t - 0.93) / 0.07 * 3.0
		else:
			x = 14.0 * t + 2.0 * sin(t * 3.0); y = 34.0 * (1.0 - t); w = 3.0 + 15.0 * pow(t, 0.7) * ((1.0 - (t - 0.85) * 2.5) if t > 0.85 else 1.0)
		PX.append(x); PY.append(y); PW.append(w); PT.append(t)
	var np := PX.size()
	var x0 := 1e9; var x1 := -1e9; var y0 := 1e9; var y1 := -1e9
	for i in np:
		x0 = minf(x0, PX[i] - PW[i]); x1 = maxf(x1, PX[i] + PW[i]); y0 = minf(y0, PY[i] - PW[i]); y1 = maxf(y1, PY[i] + PW[i])
	var pad := 2; var W := int(ceilf(x1 - x0)) + 2 * pad; var H := int(ceilf(y1 - y0)) + 2 * pad
	var mask := PackedByteArray(); mask.resize(W * H)
	var T := PackedFloat32Array(); T.resize(W * H); T.fill(-1.0)
	var Dd := PackedFloat32Array(); Dd.resize(W * H); Dd.fill(1e9)
	var Sg := PackedFloat32Array(); Sg.resize(W * H)
	for i in np:
		var x := PX[i]; var y := PY[i]; var w := PW[i]; var t := PT[i]
		var nx := (PX[i + 1] - x) if i < np - 1 else (x - PX[i - 1])
		var ny := (PY[i + 1] - y) if i < np - 1 else (y - PY[i - 1])
		var nl := DW.hypot(nx, ny)
		if nl == 0.0: nl = 1.0
		var r := w / 2.0 + 1.5
		for gy in range(int(floorf(y - r - y0 + pad)), int(ceilf(y + r - y0 + pad)) + 1):
			for gx in range(int(floorf(x - r - x0 + pad)), int(ceilf(x + r - x0 + pad)) + 1):
				if gx < 0 or gy < 0 or gx >= W or gy >= H: continue
				var px := gx + 0.5 + x0 - pad; var py := gy + 0.5 + y0 - pad; var dx := px - x; var dy := py - y; var d := DW.hypot(dx, dy)
				var ang := atan2(dy, dx); var rr := (w / 2.0) * (0.9 + 0.2 * R.vnoise(cos(ang) * 2.0 + i * 0.03, sin(ang) * 2.0, seed))
				if d > rr: continue
				var k := gy * W + gx; mask[k] = 1
				if d < Dd[k]:
					Dd[k] = d; T[k] = t; Sg[k] = (dx * -ny + dy * nx) / nl / maxf(1.0, w / 2.0)
	var dry_from := 0.62 if kind == "pie" else (0.9 if kind == "heng" else 2.0)
	for k in W * H:
		if not mask[k] or T[k] < dry_from: continue
		var a: float = (T[k] - dry_from) / (1.0 - dry_from)
		var st := fmod(Sg[k] * 4.2 + 0.25 * R.vnoise(T[k] * 40.0, Sg[k] * 3.0, seed), 1.0)
		if absf(st) < a * 0.55 or (a > 0.7 and rnd.next() < (a - 0.7) * 0.8): mask[k] = 0
	var dist := dist_to_edge8(mask, W, H)
	var max_half := 6 if kind == "dian" else 5
	var NZ := 2 * max_half + 2
	var half := PackedInt32Array(); half.resize(W * H)
	for k in W * H:
		if not mask[k]: continue
		var nz := 1 if R.vnoise((k % W) * 0.21, floorf(float(k) / W) * 0.21, seed) > 0.72 else 0
		half[k] = maxi(1, mini(max_half, int(Proto.roundf_js(max_half * minf(1.0, 0.35 + dist[k] / 3.2) - nz))))
	var cutv := PackedFloat64Array(); cutv.resize(W * H)
	for k in W * H: cutv[k] = (0.83 + 0.04 * sin(Sg[k] * 5.0 + seed)) if kind == "pie" else 9.0
	var build := func(tail: bool):
		var occ := PackedByteArray(); occ.resize(W * H * NZ)
		var col := PackedByteArray(); col.resize(W * H * NZ * 3); var any := false
		for gy in H:
			for gx in W:
				var k := gy * W + gx
				if not mask[k]: continue
				if tail != (T[k] > cutv[k]): continue
				var h := half[k]
				var rim := minf(1.0, maxf(0.0, 1.0 - dist[k] / 5.0)); var dry := 0.4 if T[k] > dry_from else 0.0
				for z in range(max_half + 1 - h, max_half + 1 + h):
					var n := gx + W * (gy + H * z); occ[n] = 1; any = true
					var g := 40.0 + 34.0 * rim + 60.0 * dry + 14.0 * R.vnoise(gx * 0.3, gy * 0.3, z * 0.5 + seed)
					col[n * 3] = int(g); col[n * 3 + 1] = int(g); col[n * 3 + 2] = int(g + 8.0)
		if not any: return null
		return VM.mesh(W, H, NZ, occ, col, {"s": v, "origin": [-W * v / 2.0, -H * v / 2.0, -(max_half + 1) * v], "ao": 0.3})
	var parts := [build.call(false)]; var tail = build.call(true)
	if tail != null: parts.append(tail)
	var ci := np - 1
	for i in np:
		if PT[i] >= 0.83: ci = i; break
	return {"parts": parts, "cutAt": [(PX[ci] - x0 + pad - W / 2.0) * v, (PY[ci] - y0 + pad - H / 2.0) * v], "tailDir": [-0.74, -0.67]}

const STROKES := [
	{"kind": "pie", "v": 6.0, "pos": [2317.0, 367.0, -354.0], "rotY": -1.36, "rotZ": 0.04, "seed": 31, "mirror": false, "oracle": [115, 116, 117]},
	{"kind": "dian", "v": 6.8, "pos": [2646.0, 342.0, -245.0], "rotY": -1.42, "rotZ": 0.1, "seed": 32, "mirror": false, "oracle": [118, -1, -1]},
	{"kind": "pie", "v": 6.0, "pos": [3154.0, 362.0, -1116.0], "rotY": -0.98, "rotZ": -0.04, "seed": 34, "mirror": true, "oracle": [119, 120, 121]},
	{"kind": "heng", "v": 6.4, "pos": [2804.0, 345.0, 911.0], "rotY": -1.84, "rotZ": 0.05, "seed": 33, "mirror": false, "oracle": [122, -1, -1]},
]

static func build_ink() -> Array:
	var out := []; var mat := ink_mat()
	for S in STROKES:
		var v: float = S.v
		var sg := stroke_geos(S.kind, v, S.seed)
		var gm := M4.trs(S.pos[0], S.pos[1], S.pos[2], 0.0, S.rotY, S.rotZ, -1.0 if S.mirror else 1.0, 1.0, 1.0)
		var parts: Array = sg.parts
		var orc: Array = S.oracle
		for i in parts.size():
			var m: Array = gm
			if i == 1: m = M4.mul(gm, M4.trs(sg.tailDir[0] * 6.0 * v, sg.tailDir[1] * 6.0 * v, 0.0, 0.0, 0.0, -0.05))
			if orc[i] >= 0: out.append(obj("ink_%d_%d" % [S.seed, i], orc[i], parts[i], mat, m))
		# floating debris (box bits): the RNG runs for every stroke; the dian gets no debris mesh
		var rr := R.new(S.seed + 9); var bits := []
		var cut: Array = sg.cutAt; var td: Array = sg.tailDir
		for k in 7:
			var bw := v * (1.0 + rr.next() * 2.0); var bh := v * (1.0 + rr.next() * 1.5); var bd := v * (1.0 + rr.next() * 1.5)
			var b := Geo.box(bw, bh, bd); b.rotate_x(rr.next() * 3.0); b.rotate_y(rr.next() * 3.0)
			var tx: float = cut[0] + td[0] * v * (8.0 + rr.next() * 30.0) + (rr.next() - 0.5) * 40.0
			var ty: float = cut[1] + td[1] * v * (8.0 + rr.next() * 30.0) + (rr.next() - 0.5) * 40.0
			var tz := (rr.next() - 0.5) * 30.0
			b.translate(tx, ty, tz)
			b.uv = PackedFloat32Array(); b.col = PackedFloat32Array(); b.col.resize(b.count() * 3); b.col.fill(0.05)
			bits.append(b)
		if S.kind != "dian" and orc[2] >= 0: out.append(obj("ink_%d_bits" % S.seed, orc[2], Geo.merge(bits), mat, gm))
	return out

# ------------------------------------------------------------------ sea arcade
static func build_arcade() -> Array:
	var S := []; var rnd := R.new(51); var P := 50.0; var z := 118.0; var yb := SEA_Y - 8.0; var yt := -4.0
	var H1 := (yt - yb) * 0.62; var H2 := (yt - yb) - H1
	var b1 := DW.arcade_bay(P, H1, 14.0, P * 0.6, H1 * 0.8); var b2 := DW.arcade_bay(P / 2.0, H2, 11.0, P * 0.3, H2 * 0.72)
	var x := 140.0 + P / 2.0
	while x < 1040.0:
		var r := rnd.next()
		if r >= 0.12:
			S.append(Proto.place(b1, x, yb, z))
			if r > 0.3:
				S.append(Proto.place(b2, x - P / 4.0, yb + H1, z))
				if r > 0.45: S.append(Proto.place(b2, x + P / 4.0, yb + H1, z))
		x += P
	return [obj("compose_arcade", 114, Proto.bake(S), DW.stone_mat("#d8c7a6", PL.clay))]

# ------------------------------------------------------------------ voxel islands
const SAND := [0xd2, 0xbc, 0x92]
const ROCK := [0xae, 0x9a, 0x7c]
const ROCKD := [0x86, 0x74, 0x5e]
const GRASS := [0x5e, 0x9a, 0x2c]
const GRASS2 := [0x7f, 0xb8, 0x40]
const SPOTS := [[5200.0, 2600.0, 900.0], [7600.0, 600.0, 1400.0], [3800.0, 4800.0, 700.0], [9000.0, -2200.0, 1800.0], [2600.0, 6400.0, 500.0], [12000.0, 3000.0, 2600.0], [4300.0, 1500.0, 420.0], [6200.0, -900.0, 650.0]]
const ISL_ORACLE := [-1, 123, 124, 125, 126, 127, 128, 129]

## islandGeo -> {geo (null when peak_only), peak: {h, x, z}}
static func island_geo(x: float, z: float, Rr: float, H: float, v: float, seed: int, seaY: float, peak_only: bool = false) -> Dictionary:
	var n := int(ceilf(Rr * 1.25 / v)); var nx := 2 * n + 1; var nz := nx; var base := seaY - 30.0; var ny := int(ceilf((H + 40.0) / v)) + 2
	var occ := PackedByteArray(); var col := PackedByteArray()
	if not peak_only:
		occ.resize(nx * ny * nz); col.resize(nx * ny * nz * 3)
	var step := maxf(2.0, Proto.roundf_js(H / v / 9.0))
	var peak := {"h": -1e9, "x": 0.0, "z": 0.0}
	# per-row terms (depend on j only)
	var RA := PackedFloat64Array(); var RB := PackedByteArray(); RA.resize(ny); RB.resize(ny)
	for j in ny:
		var y := base + (j + 0.5) * v; var bed := floorf(y / (v * 1.5))
		RA[j] = R.vnoise(bed * 0.7, seed, 2); RB[j] = 1 if R.vnoise(bed * 1.3, 4, seed) > 0.7 else 0
	for k in nz:
		for i in nx:
			var lx := (i - n) * v; var lz := (k - n) * v; var r := DW.hypot(lx, lz) / Rr; var a := atan2(lz, lx)
			var edge := 1.0 + 0.28 * (R.fbm(cos(a) * 1.4 + seed, sin(a) * 1.4, 3, seed) - 0.5) * 2.0; var rr := r / edge
			if rr > 1: continue
			var h := H * pow(1.0 - rr * rr, 0.7) * (0.65 + 0.55 * R.fbm(lx / Rr * 1.6 + seed, lz / Rr * 1.6, 4, seed + 3))
			if rr > 0.86: h = minf(h, H * 0.18 * (1.0 - (rr - 0.86) / 0.14) + 6.0)
			var hv := Proto.roundf_js(h / v)
			var q := maxf(1.0, floorf(hv / step) * step + (step if fmod(hv, step) > step * 0.6 else 0.0))
			var top := int(Proto.roundf_js((seaY - base) / v) + q)
			if seaY + q * v > peak.h and rr < 0.5: peak = {"h": seaY + q * v, "x": x + lx, "z": z + lz}
			if peak_only: continue
			for j in mini(ny - 1, top) + 1:
				var y := base + (j + 0.5) * v; var idx := i + nx * (j + ny * k); occ[idx] = 1
				var c := DW.mix3(ROCK, ROCKD, minf(1.0, maxf(0.0, 0.2 + 0.6 * RA[j] + 0.3 * (R.vnoise(lx * 0.02, y * 0.02, seed) - 0.5))))
				if RB[j]: c = DW.mix3(c, SAND, 0.5)
				if j == top and rr < 0.92: c = DW.mix3(GRASS, GRASS2, R.vnoise(lx * 0.01, lz * 0.01, seed + 5))
				if y < seaY + 10: c = DW.mix3(SAND, c, 0.3)
				col[idx * 3] = int(c[0]); col[idx * 3 + 1] = int(c[1]); col[idx * 3 + 2] = int(c[2])
	var geo = null
	if not peak_only: geo = VM.mesh(nx, ny, nz, occ, col, {"s": v, "origin": [x - (n + 0.5) * v, base, z - (n + 0.5) * v], "ao": 0.25})
	return {"geo": geo, "peak": peak}

static func _isl(i: int, peak_only: bool) -> Dictionary:
	var s: float = SPOTS[i][2]
	return island_geo(SPOTS[i][0], SPOTS[i][1], s * 0.85, s * 0.3, maxf(10.0, Proto.roundf_js(s / 60.0)), 70 + i, SEA_Y, peak_only)

static func build_islands(what: String) -> Array:
	var out := []; var T := []; var C := []
	for i in SPOTS.size():
		var x: float = SPOTS[i][0]; var z: float = SPOTS[i][1]; var s: float = SPOTS[i][2]
		var want_geo: bool = what == "islands" and ISL_ORACLE[i] >= 0
		if what == "islands" and not want_geo: continue
		var ig := _isl(i, not want_geo)
		if want_geo:
			var o := obj("island%d" % i, ISL_ORACLE[i], ig.geo, isl_rock_mat(), DW.IDENT, false); o["noAO"] = true; out.append(o)
			continue
		var peak: Dictionary = ig.peak
		if what == "temples" and i % 2 == 0:
			var k := s / 500.0
			var tg := DW.temple_geo({"x": peak.x, "z": peak.z, "y": peak.h, "nf": 6, "ns": 10, "sp": 34.0 * k, "h": 110.0 * k, "r": 7.0 * k, "rotY": i * 0.8, "ruin": 0.5 if i == 4 else 0.0, "seed": 90 + i})
			T.append_array(tg.stone); T.append_array(tg.dark)
		if what == "cypress":
			var rc := R.new(80 + i)
			for k in 7:
				var a := rc.next() * 6.28; var d := s * (0.15 + 0.3 * rc.next()); var h := s * (0.13 + 0.06 * rc.next())
				var g := DW.voxel_cypress_geo(h, 2000 + i * 10 + k, maxf(3.0, h / 45.0)); g.translate(x + cos(a) * d, peak.h - 4.0, z + sin(a) * d); C.append(g)
	if what == "temples":
		var o := obj("isl_temples", 130, Proto.bake(T), DW.stone_mat("#efe3cc"), DW.IDENT, false); o["noAO"] = true; out.append(o)
	if what == "cypress":
		var o := obj("isl_cypress", 131, Geo.merge(C), DW.cypress_mat(), DW.IDENT, false); o["noAO"] = true; out.append(o)
	return out

static func build(group: String) -> Array:
	match group:
		"compose_arcade": return build_arcade()
		"compose_ink": return build_ink()
		"compose_islands": return build_islands("islands")
		"compose_isl_temples": return build_islands("temples")
		"compose_isl_cypress": return build_islands("cypress")
	push_error("unknown group " + group)
	return []
