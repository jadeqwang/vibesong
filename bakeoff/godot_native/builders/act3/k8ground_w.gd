extends RefCounted
## Act-3 world module "k8ground": port of the k08b GROUND layer (engine/src/scenes/act3/world/k08b.js buildK8: the half-2 voxel
## grass tufts / flowers on the causeway, mesa A, mesa B and the colonnade-side meadow), active for song time t >= 86.385.
## Module contract (see act3_world.gd): const GROUPS := [...]; static func build(group: String) -> Array of object dicts.
##
## One object per (layer, chunk, variant) = one engine InstancedMesh, in the engine's creation order (scatter(): Map insertion
## order of the chunk cells, then variant index). Object id "k8g_<layer>_<n>" (n = order within the layer).
## Extra object fields (beyond the act3_world.gd contract):
##   t_on         86.385: the layer only exists from the drop on (k8On(t)); hidden before (k8ground_bhv.gd / native_main)
##   k8           {layer, cx, cz, chunk, near, far}: chunk centre + the scatter's distance rule (k8ground_bhv.gd: pure fn of camera)
##   oracle       -1 (these objects do not exist in the first-half export bakeoff/godot_look/world)
##   oracle_drop  index in bakeoff/drop_oracle/world/manifest.json (-1 = not exported: never visible in 86.4-88.033)
##   oracle_uuid  that record's uuid: native_main uses oracle_drop only if the loaded export's record there has this uuid (the
##                first-half export bakeoff/godot_look/world ALSO lists (unused) k08b_ground records at overlapping indices)
##   oracle_path  "k08b_ground/<layer>/Mesh" (informative)
##   (oracle_drop comes from builders/act3/k8ground_oracle.json, written by tools/k8ground_map.py from the drop export)
## Materials: Mat.std (k8 world material) + key "|k8grow" on the paintable layers (colour makes the grass grow: GROW_VS),
##   "k8kind" (9 strip grass, 10 strip flowers, 3 meadow / mesa) and "k8stub" (uK8Stub: plaster stubble height factor).
## The art-directed sunbeam cone of k08b.js is not built here (off in 86.4-88.03; see engine/checkpoints/native_drop_a1.md).
## Exactness: mulberry32 / fbm = PlaythruRng, meshVoxelGrid = PlaythruVoxelMesher (+ toNonIndexed), Math.hypot = V8's scaled
## form, Math.round = JS round-half-up, Math.pow = pow (see tools/k8ground_geodiff.py for the parity numbers).

const R = preload("res://addons/playthru/world/rng.gd")
const Geo = preload("res://addons/playthru/world/geo.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const VM = preload("res://addons/playthru/world/voxel_mesher.gd")
const Proto = preload("res://builders/act3/proto.gd")
const Mat = preload("res://builders/act3/mat.gd")

const GROUPS := ["k8ground"]
const T_ON := 86.385
const VOX := 0.3
const MESA_A := {"x0": 560.0, "x1": 1000.0, "z0": 260.0, "z1": 540.0, "top": 10.0}
const MESA_B := {"x0": 1090.0, "x1": 1560.0, "z0": 240.0, "z1": 560.0, "top": 10.0}
const PL_MEADOW := 0xe6dcc8
const ORACLE_JSON := "res://builders/act3/k8ground_oracle.json"
## the layers in the engine's scene order (S.push order in buildK8)
const LAYERS := ["strip", "stripFar", "mesaA", "mesaB", "meadow", "meadowFar", "mesaAFar", "stripEdge", "stripFlowersBig", "stripFlowers", "meadowFlowers", "meadowFlowersFar"]

# ------------------------------------------------------------------ JS maths
static func js_round(x: float) -> float:
	var t := ceilf(x)
	if t - 0.5 > x: t -= 1.0
	return t

static func hypot(a: float, b: float) -> float:
	a = absf(a); b = absf(b); var m := maxf(a, b)
	if m == 0.0: return 0.0
	var n0 := a / m; var n1 := b / m
	return sqrt(n0 * n0 + n1 * n1) * m

static func sgn(x: float) -> float: return 1.0 if x > 0.0 else (-1.0 if x < 0.0 else 0.0)

static func ground_y(x: float, z: float) -> float: return Proto.terrain_height(-x, z)

# ------------------------------------------------------------------ voxel tuft / flower geometry (k08b.js gridGeo / tuftGeo / flowerGeo)
static func hexc(h: String) -> Array: return [h.substr(1, 2).hex_to_int(), h.substr(3, 2).hex_to_int(), h.substr(5, 2).hex_to_int()]
static func mixc(a: Array, b: Array, u: float) -> Array:
	return [js_round(a[0] + (b[0] - a[0]) * u), js_round(a[1] + (b[1] - a[1]) * u), js_round(a[2] + (b[2] - a[2]) * u)]

class Grid:
	var nx: int; var ny: int; var nz: int
	var occ := PackedByteArray(); var col := PackedByteArray()
	func _init(x: int, y: int, z: int) -> void:
		nx = x; ny = y; nz = z; occ.resize(nx * ny * nz); col.resize(nx * ny * nz * 3)
	func put(x: int, y: int, z: int, c: Array) -> void:
		if x < 0 or y < 0 or z < 0 or x >= nx or y >= ny or z >= nz: return
		var i := x + nx * (y + ny * z); occ[i] = 1
		col[i * 3] = int(c[0]) & 255; col[i * 3 + 1] = int(c[1]) & 255; col[i * 3 + 2] = int(c[2]) & 255
	func geo(s: float, ao: float = 0.38) -> Geo:
		var g := VM.mesh(nx, ny, nz, occ, col, {"s": s, "origin": [-nx * s / 2.0, 0.0, -nz * s / 2.0], "ao": ao})
		return g.to_non_indexed() if g.indexed else g

## a grass tuft: a low mound + 5..9 blades, taller in the middle, dark base -> light tip
static func tuft_geo(seed: int, s: float, pal: Array, w: int = 7, hMax: int = 10) -> Geo:
	var r := R.new(seed); var c := (w - 1) / 2.0
	var G := Grid.new(w, hMax + 1, w)
	var base := hexc(pal[0]); var mid := hexc(pal[1]); var tip := hexc(pal[2])
	for x in w:
		for z in w:
			var d := hypot(x - c, z - c)
			if d < c * 0.75 and r.next() < 0.8: G.put(x, 0, z, mixc(base, mid, r.next() * 0.4))
	var nb := 5 + int(floorf(r.next() * 5.0))
	for b in nb:
		var x := js_round(c + (r.next() - 0.5) * (w - 1)); var z := js_round(c + (r.next() - 0.5) * (w - 1)); var d := hypot(x - c, z - c) / (c + 0.5)
		var h := maxf(2.0, js_round((hMax * (0.45 + 0.55 * r.next())) * (1.0 - 0.55 * d)))
		var lx := x; var lz := z
		var lean: Array
		if r.next() < 0.5:
			var sx := sgn(x - c); lean = [sx if sx != 0.0 else 1.0, 0.0]
		else:
			var sz := sgn(z - c); lean = [0.0, sz if sz != 0.0 else 1.0]
		var y := 0
		while y < h:
			if y > h * 0.6 and r.next() < 0.35: lx += lean[0]; lz += lean[1]
			G.put(int(lx), y, int(lz), mixc(mixc(base, mid, minf(1.0, y / (h * 0.5))), tip, maxf(0.0, (y - h * 0.5) / (h * 0.5))))
			y += 1
	return G.geo(s)

## a voxel flower: stem + leaf + a plus-shaped head with a yellow eye
static func flower_geo(seed: int, s: float, petal: String, h: int = 9) -> Geo:
	var r := R.new(seed); var stem := hexc("#4f8a2c"); var leaf := hexc("#6aa83a"); var P := hexc(petal); var eye := hexc("#ffd23f")
	var G := Grid.new(5, h + 3, 5)
	var hh := h - int(floorf(r.next() * 3.0))
	for y in hh: G.put(2, y, 2, stem)
	G.put(1 if r.next() < 0.5 else 3, int(floorf(hh * 0.4)), 2, leaf)
	G.put(2, hh, 2, eye)
	for dd in [[1, 0], [-1, 0], [0, 1], [0, -1]]: G.put(2 + dd[0], hh, 2 + dd[1], P)
	G.put(2, hh + 1, 2, P)
	if r.next() < 0.5:
		for dd in [[1, 1], [-1, -1]]: G.put(2 + dd[0], hh, 2 + dd[1], mixc(P, [255, 255, 255], 0.25))
	return G.geo(s)

# ------------------------------------------------------------------ palettes + variant geometry sets (buildK8)
const PS := [["#2f7a2a", "#3f9a36", "#7fd05a"], ["#2f7a2a", "#4cae40", "#9ade62"], ["#3f9a36", "#5cc04a", "#b6e84a"]]
const PM := [["#3f6e22", "#5c8e33", "#a5c75a"], ["#466f25", "#6d9e3c", "#b9d46a"], ["#3a6420", "#7cad46", "#c8dc78"], ["#4c7528", "#86b552", "#d9e08a"]]
const PETALS := ["#f27aa6", "#ffd23f", "#fff4e6", "#a98bf0", "#e8463c", "#ff9a3c"]

static func tufts(pal: Array, n: int, s: float, w: int = 7, hMax: int = 10, seed: int = 0) -> Array:
	var out := []
	for i in n: out.append(tuft_geo(1000 + i * 17 + seed, s, pal[i % pal.size()], w, hMax))
	return out

static var _geos := {}
static func geos(name: String) -> Array:
	if _geos.has(name): return _geos[name]
	var g := []
	match name:
		"strip": g = tufts(PS, 6, VOX, 9, 16)
		"stripEdge": g = tufts(PS, 4, VOX, 11, 24, 300)
		"meadow": g = tufts(PM, 8, VOX)
		"far": g = tufts(PM, 4, VOX * 3.0, 5, 6, 400)
		"flowers":
			for i in PETALS.size():
				g.append(flower_geo(70 + i, VOX, PETALS[i], 9)); g.append(flower_geo(90 + i, VOX, PETALS[i], 13))
		"flowersBig":
			for i in PETALS.size(): g.append(flower_geo(150 + i, VOX * 1.6, PETALS[i], 12))
		"flowersFar":
			for i in PETALS.size(): g.append(flower_geo(130 + i, VOX * 2.5, PETALS[i], 7))
	_geos[name] = g
	return g

## materials: [k8kind, noPaint, stub]  (stripMat, meadowMat, mesaAMat, mesaBMat, stripFlowerMat, meadowFlowerMat)
const MATS := {"strip": [9, true, 0.2], "meadow": [3, false, 0.2], "mesaA": [3, false, 0.12], "mesaB": [3, false, 0.2],
	"stripFlower": [10, true, 0.2], "meadowFlower": [3, false, 0.0]}

static func mat(which: String) -> Dictionary:
	var q: Array = MATS[which]
	var m := Mat.std({"vertexColors": true, "roughness": 0.92, "plaster": PL_MEADOW, "noPaint": q[1]})
	if not q[1]: m["key"] = str(m["key"]) + "|k8grow"; m["k8stub"] = q[2]
	m["k8kind"] = q[0]; m["k8mat"] = which
	m["ud"] = {"plaster": PL_MEADOW, "k8kind": q[0]}
	if q[1]: m["ud"]["noPaint"] = true
	return m

# ------------------------------------------------------------------ regions (buildK8)
static func rim_a(x: float, z: float, seed: int) -> float: return 4.0 + 16.0 * R.fbm(x * 0.02, z * 0.02, 3, seed)
static func on_mesa(M: Dictionary, seed: int, x: float, z: float) -> bool:
	var s := 6.0; var cx: float = M.x0 + floorf((x - M.x0) / s) * s + s / 2.0; var cz: float = M.z0 + floorf((z - M.z0) / s) * s + s / 2.0
	var m := rim_a(cx, cz, seed)
	return cx > M.x0 + m and cx < M.x1 - m and cz > M.z0 + m and cz < M.z1 - m
static func in_a(x: float, z: float) -> bool: return on_mesa(MESA_A, 3, x, z)
static func in_b(x: float, z: float) -> bool: return on_mesa(MESA_B, 5, x, z)

## layer table: geos, mat, count, seed, chunk, near, far, snap
static func layer_cfg(name: String) -> Dictionary:
	var C := {"chunk": 96.0, "near": 0.0, "snap": VOX}
	match name:
		"strip": C.merge({"geos": "strip", "mat": "strip", "count": 32000, "seed": 11, "far": 420.0})
		"stripFar": C.merge({"geos": "strip", "mat": "strip", "count": 26000, "seed": 12, "far": 1500.0, "chunk": 160.0}, true)
		"mesaA": C.merge({"geos": "meadow", "mat": "mesaA", "count": 62000, "seed": 13, "far": 460.0})
		"mesaB": C.merge({"geos": "meadow", "mat": "mesaB", "count": 60000, "seed": 14, "far": 420.0})
		"meadow": C.merge({"geos": "meadow", "mat": "meadow", "count": 50000, "seed": 15, "far": 300.0})
		"meadowFar": C.merge({"geos": "far", "mat": "meadow", "count": 30000, "seed": 16, "far": 1600.0, "chunk": 200.0, "snap": VOX * 3.0}, true)
		"mesaAFar": C.merge({"geos": "far", "mat": "mesaA", "count": 9000, "seed": 17, "near": 460.0, "far": 2400.0, "chunk": 160.0, "snap": VOX * 3.0}, true)
		"stripEdge": C.merge({"geos": "stripEdge", "mat": "strip", "count": 5200, "seed": 21, "far": 900.0, "chunk": 128.0}, true)
		"stripFlowersBig": C.merge({"geos": "flowersBig", "mat": "stripFlower", "count": 5000, "seed": 22, "far": 900.0, "chunk": 128.0}, true)
		"stripFlowers": C.merge({"geos": "flowers", "mat": "stripFlower", "count": 2600, "seed": 18, "far": 420.0})
		"meadowFlowers": C.merge({"geos": "flowers", "mat": "meadowFlower", "count": 9000, "seed": 19, "far": 320.0})
		"meadowFlowersFar": C.merge({"geos": "flowersFar", "mat": "meadowFlower", "count": 8000, "seed": 20, "near": 300.0, "far": 1600.0, "chunk": 200.0, "snap": VOX * 2.5}, true)
	return C

## the layer's sample(rnd) -> [x, y, z, k] or [] (JS evaluation order, short-circuits kept: they decide the rng stream)
static func sample(name: String, r: R) -> Array:
	match name:
		"strip":
			var x := 120.0 + r.next() * 1500.0; var z := (r.next() * 2.0 - 1.0) * 24.4
			return [x, 0.0, z, 1.0]
		"stripFar":
			var x := -400.0 + r.next() * 4800.0; var z := (r.next() * 2.0 - 1.0) * 24.2
			return [x, 0.0, z, 1.6]
		"mesaA", "mesaAFar":
			var x: float = MESA_A.x0 + r.next() * (MESA_A.x1 - MESA_A.x0); var z: float = MESA_A.z0 + r.next() * (MESA_A.z1 - MESA_A.z0)
			return [x, MESA_A.top, z, 1.0] if in_a(x, z) else []
		"mesaB":
			var x: float = MESA_B.x0 + r.next() * (MESA_B.x1 - MESA_B.x0); var z: float = MESA_B.z0 + r.next() * (MESA_B.z1 - MESA_B.z0)
			if not in_b(x, z): return []
			var rim := not in_b(x + 9.0, z) or not in_b(x - 9.0, z) or not in_b(x, z + 9.0) or not in_b(x, z - 9.0)
			var qx := fmod(fmod(x / 18.0, 1.0) + 1.0, 1.0); var qz := fmod(fmod(z / 18.0 + fmod(floorf(x / 18.0), 2.0) * 0.5, 1.0) + 1.0, 1.0)
			var joint := minf(minf(qx, 1.0 - qx), minf(qz, 1.0 - qz)) * 18.0 < 0.9
			var stage := hypot(x - 1360.0, z - 450.0) < 120.0
			var ok := false
			if rim and r.next() < 0.8: ok = true
			elif joint and not stage and r.next() < 0.25: ok = true
			return [x, MESA_B.top, z, 1.0] if ok else []
		"meadow":
			var x := 160.0 + r.next() * 1400.0; var z := -26.0 - pow(r.next(), 1.6) * 360.0
			return [x, ground_y(x, z) - 0.3, z, 1.0]
		"meadowFar":
			var x := -200.0 + r.next() * 2800.0; var z := -30.0 - pow(r.next(), 1.3) * 1100.0
			return [x, ground_y(x, z) - 0.5, z, 1.0]
		"stripEdge":
			var x := 100.0 + r.next() * 1700.0; var sg := -1.0 if r.next() < 0.5 else 1.0; var z := sg * (22.2 + r.next() * 2.6)
			return [x, 0.0, z, 1.0]
		"stripFlowersBig":
			var x := 100.0 + r.next() * 1700.0; var z := (r.next() * 2.0 - 1.0) * 23.5
			return [x, 0.0, z, 1.0] if (absf(z) > 14.0 or r.next() < 0.3) else []
		"stripFlowers":
			var x := 120.0 + r.next() * 1500.0; var sg := -1.0 if r.next() < 0.5 else 1.0; var z := sg * (17.0 + r.next() * 7.2)
			return [x, 0.0, z, 1.0]
		"meadowFlowers":
			var x := 160.0 + r.next() * 1400.0; var z := -27.0 - pow(r.next(), 1.4) * 360.0
			return [x, ground_y(x, z) - 0.3, z, 1.0] if R.fbm(x * 0.012, z * 0.012, 2, 9) > 0.5 else []
		"meadowFlowersFar":
			var x := -200.0 + r.next() * 2800.0; var z := -30.0 - pow(r.next(), 1.3) * 1100.0
			return [x, ground_y(x, z) - 0.4, z, 1.0] if R.fbm(x * 0.012, z * 0.012, 2, 9) > 0.52 else []
	push_error("k8ground: unknown layer " + name)
	return []

# ------------------------------------------------------------------ chunked scatter (k08b.js scatter)
## -> Array of {cell: [cx, cz], vi, xf: PackedFloat32Array} in the engine's InstancedMesh creation order
static func scatter(name: String) -> Array:
	var C := layer_cfg(name); var G: Array = geos(C.geos); var nv := G.size()
	var rnd := R.new(C.seed); var chunk: float = C.chunk; var snap: float = C.snap
	var cells := {}; var order := []
	var Q := []   # yaw4 quaternions (euler (0, k * PI / 2, 0))
	for k in 4: Q.append(M4.quat_from_euler(0.0, k * PI / 2.0, 0.0))
	for i in int(C.count):
		var s := sample(name, rnd)
		if s.is_empty(): continue
		var x := js_round(s[0] / snap) * snap; var z := js_round(s[2] / snap) * snap
		var ix := int(floorf(x / chunk)); var iz := int(floorf(z / chunk)); var key := "%d,%d" % [ix, iz]
		var vi := int(floorf(rnd.next() * nv)) % nv
		var q: Array = Q[int(floorf(rnd.next() * 4.0))]
		var m := M4.compose(x, s[1], z, q, s[3], s[3], s[3])
		if not cells.has(key):
			var L := []
			for j in nv: L.append(PackedFloat32Array())
			cells[key] = {"cx": (ix + 0.5) * chunk, "cz": (iz + 0.5) * chunk, "lists": L}; order.append(key)
		cells[key]["lists"][vi].append_array(PackedFloat32Array(m))
	var out := []
	for key in order:
		var c: Dictionary = cells[key]
		for vi in nv:
			var L: PackedFloat32Array = c["lists"][vi]
			if L.is_empty(): continue
			out.append({"cx": c["cx"], "cz": c["cz"], "vi": vi, "xf": L})
	return out

static func build(group: String) -> Array:
	if group != "k8ground": push_error("unknown group " + group); return []
	var omap := {}
	if FileAccess.file_exists(ORACLE_JSON): omap = JSON.parse_string(FileAccess.get_file_as_string(ORACLE_JSON))
	var out := []; var mats := {}
	for name in LAYERS:
		var C := layer_cfg(name); var G: Array = geos(C.geos)
		if not mats.has(C.mat): mats[C.mat] = mat(C.mat)
		var n := 0
		for ch in scatter(name):
			var id := "k8g_%s_%d" % [name, n]; n += 1
			out.append({"id": id, "oracle": -1, "oracle_drop": int(omap[id][0]) if omap.has(id) else -1, "oracle_uuid": str(omap[id][1]) if omap.has(id) else "",
				"oracle_path": "k08b_ground/%s/Mesh" % name,
				"kind": "inst", "geo": G[ch["vi"]], "inst_xf": ch["xf"], "mat": mats[C.mat], "cast": false, "recv": true, "noAO": true,
				"matrix": M4.identity(), "t_on": T_ON,
				"k8": {"layer": name, "cx": ch["cx"], "cz": ch["cz"], "vi": ch["vi"], "chunk": C.chunk, "near": C.near, "far": C.far}})
	return out
