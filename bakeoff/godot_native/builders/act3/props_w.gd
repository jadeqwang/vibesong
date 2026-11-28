extends RefCounted
## Act-3 world module "props": port of engine/src/scenes/act3/world/props.js buildProps (makeDrawnStrip is ported by the
## causeway module, not here). Module contract: see act3_world.gd. Oracle = bakeoff/godot_look/world/manifest.json objs[24..100].
##
## CHECKPOINT 2026-11-28: every group below is geodiff-exact (positions / normals / colours / instances 0.0 or <3e-13) and its
## material spec matches the oracle record (except where the scene swaps it later; replayed by the mat tracks).
##   props_gate2     24, 25   rainbow 出 / 发 gate (rainbowHanzi: hanzi voxels, bold 2, hue per stroke; csTag from turn.js setup)
##   props_lamp      26       start lamp (lampCanvas(3, true) via props_canvas.gd -> voxelizeFrame)
##   props_chant     28-31    一 笔 一 画 BlockHanzi (cells 52, dilate 1, depth 7; aS/aP in inst_attrs)   [dyn]
##   props_actors    32-35    Actor.voxel frames: tramp rest frame 0, boomer spin frames 1, 2, 0             [dyn]
##   props_beams     36-39    Beam segment 0 core + glow of beam / beam2 (built lazily by Beam.set)        [dyn; beam2 mat swapped by scene]
##   props_switches  40-53    two far switches: makeColumn(h 60, r 7) + orb (orb colour set by P.reset: mat0 track)
##   props_mesa      54-98    mesa-B ruins (4 makeColumn), stage disc, seats, stage arch
##   (PENDING_GROUPS: exact too, but native_main can't take them yet; built only by builders/act3/props_dump.gd)
##   props_voidwall  27       VOID wall: plane + inst_attrs aC/aDelay/aAxis/aVel (incl. turn.js setup re-break) -> voidwall_arrays()
##   props_bursts    99, 100  Burst 'burst' / 'sparks' (0 instances) -> native_main must register them as burst nodes
## "dyn" objects: the engine positions them per frame (scene code); build-time matrix = identity/group state, the renderer
## replays the recorded tracks. tools/props_geodiff.py compares them with the oracle matrix substituted.
## Cache note: native_world hashes only this file; props_hanzi.gd / props_canvas.gd / props_hanzi.json edits need --nocache.
## Verify:  godot --headless --path . -s builders/act3/props_dump.gd -- --groups all --dump out/geo/props_all
##          ../../.venv/bin/python tools/props_geodiff.py out/geo/props_all

const R = preload("res://addons/playthru/world/rng.gd")
const Geo = preload("res://addons/playthru/world/geo.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const Shape = preload("res://addons/playthru/world/shape.gd")
const Mat = preload("res://builders/act3/mat.gd")
const Proto = preload("res://builders/act3/proto.gd")
const Hz = preload("res://builders/act3/props_hanzi.gd")
const Cv = preload("res://builders/act3/props_canvas.gd")

const GROUPS := ["props_gate2", "props_lamp", "props_chant", "props_actors", "props_beams", "props_switches", "props_mesa", "props_voidwall", "props_bursts"]  # (coordinator 13:45: pending groups enabled, native_main takes them)
const PENDING_GROUPS := ["props_voidwall", "props_bursts"]

# build.js constants
const PLASTER_STONE := 0xf4efe6
const MESA_B := {"x0": 1090.0, "x1": 1560.0, "z0": 240.0, "z1": 560.0, "top": 10.0}
const IDENT := [1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0]

static func GX(gx: float) -> float: return gx - 200.0
static func GY(gy: float) -> float: return gy - 60.0
static func ground_y(x: float, z: float) -> float: return Proto.terrain_height(-x, z)

static func _obj(id: String, oracle: int, kind: String, geo: Geo, matrix: Array, mat: Dictionary, cast: bool = true, recv: bool = true) -> Dictionary:
	return {"id": id, "oracle": oracle, "kind": kind, "geo": geo, "matrix": matrix, "mat": mat, "cast": cast, "recv": recv}

## props.js stoneMat(color = '#efe3cc', plaster = PLASTER.stone): triplanar marble
static func stone_mat(color: String = "#efe3cc", plaster: int = PLASTER_STONE) -> Dictionary:
	var m := Mat.std({"tri": {"tex": "marble", "scale": 0.02, "bump": 0.5, "roughVar": 0.25}, "color": C3.hex(color), "roughness": 0.7, "plaster": plaster})
	m["ud"] = {"plaster": plaster}
	return m

## instanced unit boxes at translations (boxesToMesh / makeTranslation instances)
static func _inst(xyz: PackedFloat64Array, col: PackedFloat32Array, s: float = 1.0) -> Dictionary:
	var o := Proto.boxes(xyz, col, s)
	return o

static func build(group: String) -> Array:
	match group:
		"props_gate2": return gate2()
		"props_lamp": return [lamp()]
		"props_chant": return chant()
		"props_actors": return actors()
		"props_beams": return beams()
		"props_switches": return switches()
		"props_mesa": return mesa()
		"props_voidwall": return [void_wall()]
		"props_bursts": return bursts()
	push_error("unknown group " + group)
	return []

# ------------------------------------------------------------------ rainbow 出 / 发 gate
static func rainbow_hanzi(ch: String, size: int = 96, bold: int = 2, depth: int = 10, hue_shift: float = 0.05) -> Dictionary:
	var vox := Hz.voxelize(Hz.load_hanzi(ch), size)
	var V: Array = vox["voxels"]
	for b in bold:
		var occ := {}
		for v in V: occ[v.gy * size + v.gx] = true
		var addv := []
		for v in V:
			for dd in [[1, 0], [-1, 0], [0, 1], [0, -1]]:
				var x: int = v.gx + dd[0]; var y: int = v.gy + dd[1]
				if x < 0 or y < 0 or x >= size or y >= size: continue
				var k := y * size + x
				if occ.has(k): continue
				var nv := {"gx": x, "gy": y, "stroke": v.stroke, "param": v.param, "edge": 0.0}; occ[k] = true; addv.append(nv)
		for v in V: v.edge += 1.0
		for v in addv: v.edge = 1.0
		V.append_array(addv)
	var xyz := PackedFloat64Array(); var col := PackedFloat32Array()
	for v in V:
		var h := fmod(fmod(v.param * 0.55 + v.stroke * 0.137 + hue_shift, 1.0) + 1.0, 1.0)
		var c := [_cl(absf(_fr(h) * 6.0 - 3.0) - 1.0), _cl(absf(_fr(h + 2.0 / 3.0) * 6.0 - 3.0) - 1.0), _cl(absf(_fr(h + 1.0 / 3.0) * 6.0 - 3.0) - 1.0)]
		if v.edge <= 1.0:
			for i in 3: c[i] = c[i] * 0.65 + 0.35
		elif v.edge > 2.5:
			for i in 3: c[i] *= 0.92
		var lc := [C3.srgb_to_linear(c[0]), C3.srgb_to_linear(c[1]), C3.srgb_to_linear(c[2])]
		for z in depth:
			xyz.append(v.gx + 0.5); xyz.append(v.gy + 0.5); xyz.append(z - depth / 2.0 + 0.5)
			col.append(lc[0]); col.append(lc[1]); col.append(lc[2])
	var o := _inst(xyz, col, 1.0)
	var m := Mat.std({"roughness": 0.55, "noPaint": true})
	m["key"] += "|csTag"; m["ud"] = {"noPaint": true, "csTag": true}   # colour-script tag (csTag) set on the gate material in the engine
	o["mat"] = m; o["cast"] = true; o["recv"] = true
	return o

static func _fr(x: float) -> float: return x - floorf(x)
static func _cl(x: float) -> float: return maxf(0.0, minf(1.0, x))

static func gate2() -> Array:
	var out := []
	for q in [["出", 180.0, 24], ["发", 262.0, 25]]:
		var o := rainbow_hanzi(q[0])
		o["id"] = "gate2_" + q[0]; o["oracle"] = q[2]; o["matrix"] = M4.translation(GX(q[1]), GY(60), -9.0)
		out.append(o)
	return out

# ------------------------------------------------------------------ lamp (act2/art.js lampCanvas + voxel.js voxelizeFrame)
const PAL_G2 := "#6b6b72"
const OUT_C := "#14121c"
static func lamp_canvas(lit: int, green: bool) -> Cv:
	var cv := Cv.new(16, 34)
	cv.fill_rect(7, 24, 2, 10, PAL_G2)
	cv.fill_rect(0, 0, 16, 26, OUT_C); cv.fill_rect(1, 1, 14, 24, "#2a2d3a")
	for k in 3:
		var y := 2 + k * 8; var on := true if green else k < lit; var c := "#3ad06a" if green else "#e8344a"
		cv.fill_rect(4, y, 8, 6, OUT_C); cv.fill_rect(5, y + 1, 6, 4, c if on else "#3a1a20")
		if on: cv.fill_rect(5, y + 1, 2, 1, "#ffffff")
	return cv

## voxel.js distToEdge (4-neighbour chamfer, two passes)
static func dist_to_edge(mask: PackedByteArray, w: int, h: int) -> PackedFloat32Array:
	var D := PackedFloat32Array(); D.resize(w * h); D.fill(1e6)
	for y in h:
		for x in w:
			if not mask[y * w + x]: D[y * w + x] = 0.0
	for pass_ in 2:
		var ys := range(h - 1, -1, -1) if pass_ else range(h)
		var xs := range(w - 1, -1, -1) if pass_ else range(w)
		for y in ys:
			for x in xs:
				var i: int = y * w + x
				if D[i] == 0.0: continue
				var nb := [[x + 1, y], [x, y + 1]] if pass_ else [[x - 1, y], [x, y - 1]]
				for q in nb:
					var nx: int = q[0]; var ny: int = q[1]
					var v := 0.0 if (nx < 0 or ny < 0 or nx >= w or ny >= h) else D[ny * w + nx]
					D[i] = minf(D[i], v + 1.0)
	return D

## voxelizeFrame(imgData, meta, f, {scale}) -> instanced boxes
static func voxelize_frame(data: PackedByteArray, img_w: int, W: int, H: int, f: int, vox: Dictionary, scale: float = 1.0) -> Dictionary:
	var ox := f * W
	var base: float = vox.get("baseDepth", 2); var dpp: float = vox.get("depthPerPixel", 2); var maxd: float = vox.get("maxDepth", 10)
	var mask := PackedByteArray(); mask.resize(W * H)
	for y in H:
		for x in W: mask[y * W + x] = 1 if data[((y * img_w) + ox + x) * 4 + 3] >= 128 else 0
	var D := dist_to_edge(mask, W, H)
	var xyz := PackedFloat64Array(); var col := PackedFloat32Array()
	for y in H:
		for x in W:
			if not mask[y * W + x]: continue
			var i := ((y * img_w) + ox + x) * 4
			var c := [C3.srgb_to_linear(data[i] / 255.0), C3.srgb_to_linear(data[i + 1] / 255.0), C3.srgb_to_linear(data[i + 2] / 255.0)]
			var depth := maxf(1.0, minf(maxd, Proto.roundf_js(base + dpp * (D[y * W + x] - 1.0))))
			for z in int(depth):
				var zz := z - (depth - 1.0) / 2.0
				xyz.append((x - W / 2.0 + 0.5) * scale); xyz.append((H - 1 - y + 0.5) * scale); xyz.append(zz * scale)
				col.append(c[0]); col.append(c[1]); col.append(c[2])
	return _inst(xyz, col, scale)

static func lamp() -> Dictionary:
	var cv := lamp_canvas(3, true)
	var o := voxelize_frame(cv.get_image_data(), cv.w, cv.w, cv.h, 0, {"baseDepth": 2, "depthPerPixel": 1, "maxDepth": 4})
	o["id"] = "lamp"; o["oracle"] = 26; o["matrix"] = M4.translation(GX(158), 0.0, -3.0)
	o["mat"] = Mat.std({"roughness": 0.6, "noPaint": true}); o["cast"] = true; o["recv"] = true
	return o

# ------------------------------------------------------------------ chant characters (dilateHanzi + BlockHanzi)
static func dilate_hanzi(vx: Dictionary, bold: int, cells: int) -> Dictionary:
	var V: Array = vx["voxels"]
	for b in bold:
		var occ := {}
		for v in V: occ[v.gy * cells + v.gx] = true
		var add := []
		for v in V:
			for dd in [[1, 0], [-1, 0], [0, 1], [0, -1]]:
				var x: int = v.gx + dd[0]; var y: int = v.gy + dd[1]
				if x < 0 or y < 0 or x >= cells or y >= cells: continue
				var k := y * cells + x
				if occ.has(k): continue
				var nv := {"gx": x, "gy": y, "stroke": v.stroke, "param": v.param, "edge": 0.0}; occ[k] = true; add.append(nv)
		V.append_array(add)
	var minx := 1e9; var miny := 1e9; var maxx := -1e9; var maxy := -1e9
	for v in V: minx = minf(minx, v.gx); maxx = maxf(maxx, v.gx); miny = minf(miny, v.gy); maxy = maxf(maxy, v.gy)
	vx["bounds"] = {"minx": int(minx), "miny": int(miny), "maxx": int(maxx), "maxy": int(maxy)}
	return vx

## BlockHanzi(vx, {voxel, depth, face, side}) -> instanced boxes (+ aS / aP per instance in "inst_attrs")
static func block_hanzi(vx: Dictionary, voxel: float = 1.0, depth: int = 6, face: String = "#f4efe6", side: String = "#3d7bff") -> Dictionary:
	var minx: int = vx.bounds.minx; var miny: int = vx.bounds.miny
	var cf := C3.hex(face); var cs := C3.hex(side)
	var xyz := PackedFloat64Array(); var col := PackedFloat32Array(); var aS := PackedFloat32Array(); var aP := PackedFloat32Array()
	for v in vx.voxels:
		for z in depth:
			xyz.append((v.gx - minx + 0.5) * voxel); xyz.append((v.gy - miny + 0.5) * voxel); xyz.append((z - depth + 0.5) * voxel)
			var c: Array = cf if z == depth - 1 else cs
			col.append(c[0]); col.append(c[1]); col.append(c[2]); aS.append(v.stroke); aP.append(v.param)
	var o := _inst(xyz, col, voxel)
	o["mat"] = Mat.std({"key": "blockhanzi", "roughness": 0.6, "noPaint": true}); o["mat"]["ud"] = {"noPaint": true}
	o["inst_attrs"] = {"aS": Marshalls.raw_to_base64(aS.to_byte_array()), "aP": Marshalls.raw_to_base64(aP.to_byte_array())}
	o["cast"] = true; o["recv"] = true
	return o

static func chant() -> Array:
	var out := []; var k := 28
	for ch in ["一", "笔", "一", "画"]:
		var hz := dilate_hanzi(Hz.voxelize(Hz.load_hanzi(ch), 52), 1, 52)
		var o := block_hanzi(hz, 1.0, 7)
		o["id"] = "chant_%d" % (k - 28); o["oracle"] = k; o["matrix"] = IDENT.duplicate(); o["dyn"] = true
		out.append(o); k += 1
	return out

# ------------------------------------------------------------------ beams (segment 0 of beam / beam2; built lazily by Beam.set)
static func beams() -> Array:
	var out := []
	for q in [["beam", "#fff0d0", 7.0, 36], ["beam2", "#ff5fd2", 6.0, 38]]:
		var c := C3.hex(q[1])
		var core := Mat.basic({"color": C3.mul(c, q[2])}); core["toneMapped"] = false
		var glow := Mat.basic({"color": C3.mul(c, 1.2), "transparent": true, "opacity": 0.35, "blending": 2}); glow["depthWrite"] = false
		var oc := _obj(q[0] + "_seg0_core", q[3], "mesh", Geo.cylinder(1, 1, 1, 10, 1, true), IDENT.duplicate(), core, false, false); oc["dyn"] = true
		var og := _obj(q[0] + "_seg0_glow", q[3] + 1, "mesh", Geo.cylinder(1, 1, 1, 14, 1, true), IDENT.duplicate(), glow, false, false); og["dyn"] = true
		out.append(oc); out.append(og)
	return out

# ------------------------------------------------------------------ makeColumn (world.js): one mesh per part
## -> {parts: [[geo, local_matrix]], top}
static func make_column(h: float = 160.0, r: float = 10.0, broken: int = 0, seed: int = 1) -> Dictionary:
	var rnd := R.new(seed); var parts := []
	parts.append([Geo.box(r * 3, 6, r * 3), M4.translation(0, 3, 0)])
	parts.append([Geo.cylinder(r * 1.2, r * 1.32, 5, 32), M4.translation(0, 8.5, 0)])
	var sh := h * (0.3 + 0.5 * rnd.next()) if broken else h
	var drums := maxi(1, int(Proto.roundf_js(sh / 28.0))); var y := 11.0
	for d in drums:
		var dh := sh / drums - 0.6
		var py := y + dh / 2.0; var ry := rnd.next() * 6.28; var rx := 0.0; var rz := 0.0
		y += dh + 0.6
		if broken and d == drums - 1: rz = (rnd.next() - 0.5) * 0.12; rx = (rnd.next() - 0.5) * 0.12
		parts.append([Proto.flute_column(dh, r), M4.trs(0, py, 0, rx, ry, rz)])
	if not broken:
		parts.append([Geo.cylinder(r * 1.45, r * 0.95, 6, 32), M4.translation(0, y + 3, 0)])
		parts.append([Geo.box(r * 3.1, 6, r * 3.1), M4.translation(0, y + 9, 0)])
	return {"parts": parts, "top": y + (0.0 if broken else 12.0)}

static func _column_objs(id: String, oracle0: int, col: Dictionary, parent: Array, mat: Dictionary) -> Array:
	var out := []; var k := 0
	for p in col.parts:
		out.append(_obj("%s_%d" % [id, k], oracle0 + k, "mesh", p[0], M4.mul(parent, p[1]), mat)); k += 1
	return out

static func switches() -> Array:
	var out := []; var k := 40
	for xz in [[1180.0, -330.0], [1250.0, -78.0]]:
		var col := make_column(60, 7)
		var g := M4.translation(xz[0], ground_y(xz[0], xz[1]), xz[1])
		var objs := _column_objs("switch%d_col" % (k / 47), k, col, g, stone_mat())
		out.append_array(objs); k += objs.size()
		var orb_mat := Mat.basic({"color": C3.hex("#fff2d0")}); orb_mat["toneMapped"] = false
		out.append(_obj("switch_orb_%d" % k, k, "mesh", Geo.icosahedron(6, 1), M4.mul(g, M4.translation(0, col.top + 8.0, 0)), orb_mat, false, false)); k += 1
	return out

# ------------------------------------------------------------------ mesa B: ruins, stage disc, seats, arch
static func mesa() -> Array:
	var out := []; var B := MESA_B; var col_mat := stone_mat(); var k := 54
	for q in [[1130.0, 290.0, 150.0, 0], [1160.0, 382.0, 150.0, 0], [1112.0, 432.0, 120.0, 1], [1545.0, 520.0, 110.0, 1]]:
		var c := make_column(q[2], 9, q[3], int(q[0] + q[1]))
		var objs := _column_objs("mesaruin_%d" % int(q[0]), k, c, M4.translation(q[0], B.top, q[1]), col_mat)
		out.append_array(objs); k += objs.size()
	var S := [1360.0, B.top, 450.0]
	var seat_mat := stone_mat("#e0d2b6"); var stage_mat := stone_mat("#efe4cf", 0xf2ebdd)
	out.append(_obj("stage_disc", 80, "mesh", Geo.cylinder(46, 48, 6, 64), M4.translation(S[0], B.top + 3.0, S[2]), stage_mat))
	var seats := []
	for s in 7:
		var r_in := 70.0 + s * 13.0; var r_out := r_in + 13.0; var hgt := 4.0 + s * 4.5
		var sh := Shape.new(); var a0 := PI * 0.74; var a1 := PI * 1.26
		sh.absarc(0, 0, r_out, a0, a1, false); sh.absarc(0, 0, r_in, a1, a0, true)
		var g := Shape.extrude([sh], {"depth": hgt, "curveSegments": 48}); g.rotate_x(-PI / 2.0)
		seats.append(g)
	out.append(_obj("stage_seats", 81, "mesh", Geo.merge(seats), M4.translation(S[0], B.top, S[2]), seat_mat))
	var arch := M4.trs(S[0] + 95.0, B.top, S[2] - 20.0, 0.0, PI / 2.0, 0.0)
	k = 82
	for dx in [-38.0, 38.0]:
		var c := make_column(110, 7)
		var objs := _column_objs("arch_col_%d" % int(dx), k, c, M4.mul(arch, M4.translation(dx, 0, 0)), col_mat)
		out.append_array(objs); k += objs.size()
	out.append(_obj("arch_lintel", 98, "mesh", Geo.box(100, 12, 16), M4.mul(arch, M4.translation(0, 136, 0)), col_mat))
	return out

# ------------------------------------------------------------------ VOID wall (pending native_main support)
static func void_wall(x0: float = -520, x1: float = 640, y0: float = -96, y1: float = 320, z: float = -25.5, tile: float = 32) -> Dictionary:
	var nx := int(Proto.roundf_js((x1 - x0) / tile)); var ny := int(Proto.roundf_js((y1 - y0) / tile)); var n := nx * ny
	var base := Geo.plane(tile, tile); base.nrm = PackedFloat32Array()   # InstancedBufferGeometry: index + position + uv only
	var aC := PackedFloat32Array(); var aDelay := PackedFloat32Array(); var aAxis := PackedFloat32Array(); var aVel := PackedFloat32Array()
	aC.resize(n * 3); aDelay.resize(n); aAxis.resize(n * 3); aVel.resize(n * 3)
	var rnd := R.new(42); var i := 0
	for ix in nx:
		for iy in ny:
			aC[i * 3] = x0 + (ix + 0.5) * tile; aC[i * 3 + 1] = y0 + (iy + 0.5) * tile; aC[i * 3 + 2] = z
			aAxis[i * 3] = (rnd.next() - 0.5) * 8; aAxis[i * 3 + 1] = (rnd.next() - 0.5) * 8; aAxis[i * 3 + 2] = (rnd.next() - 0.5) * 3
			aVel[i * 3] = (rnd.next() - 0.5) * 160; aVel[i * 3 + 1] = 40 + rnd.next() * 160; aVel[i * 3 + 2] = -(120 + rnd.next() * 380)
			i += 1
	# props.js: setBreak(140, 60) at build; then turn.js setup (one-off, not a per-frame track) re-breaks from Jade's apex:
	# P.voidWall.userData.setBreak(APEX.jade[0], APEX.jade[1], 1500) with APEX.jade = [100, 76]. The renderer has no track for
	# instance attributes, so the native object carries the post-setup state (matches the oracle bit for bit).
	for br in [[140.0, 60.0, 1400.0], [100.0, 76.0, 1500.0]]:
		for k in n:
			var dx: float = aC[k * 3] - br[0]; var dy: float = aC[k * 3 + 1] - br[1]
			aDelay[k] = Hz.hypot(dx, dy) / br[2] + (R.vnoise(k * 0.37, 1, 3) * 0.05)
	var mat := {"type": "ShaderMaterial", "shader": "sh2", "kind": "voidwall", "side": 2, "transparent": false, "opacity": 1.0, "alphaTest": 0.0, "blending": 1,
		"vertexColors": false, "key": "obc", "uniforms": {"uT": -1, "uBg": C3.hex("#05060d"), "uMinor": C3.hex("#0c1530"), "uMajor": C3.hex("#13234a"), "uCrack": 0}}
	var o := _obj("void_wall", 27, "mesh", base, IDENT.duplicate(), mat, false, false)
	o["voidwall"] = n
	o["inst_attrs"] = {"aC": Marshalls.raw_to_base64(aC.to_byte_array()), "aDelay": Marshalls.raw_to_base64(aDelay.to_byte_array()),
		"aAxis": Marshalls.raw_to_base64(aAxis.to_byte_array()), "aVel": Marshalls.raw_to_base64(aVel.to_byte_array())}
	return o

static func attr(o: Dictionary, name: String) -> PackedFloat32Array:
	return Marshalls.base64_to_raw(o["inst_attrs"][name]).to_float32_array()

## Godot surface arrays + format flags for the VOID wall in the layout native_main / voidwall.gdshader expect (same as
## prep_godot.py: every instance expanded to its own quad; CUSTOM0 = (aC, aDelay), CUSTOM1 = (aAxis, 0), CUSTOM2 = (aVel, 0),
## normal (0, 0, 1)). -> [arrays, flags]
static func voidwall_arrays(o: Dictionary) -> Array:
	var g: Geo = o["geo"]; var nb := g.count(); var ni: int = o["voidwall"]
	var aC := attr(o, "aC"); var aD := attr(o, "aDelay"); var aA := attr(o, "aAxis"); var aV := attr(o, "aVel")
	var P := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var c0 := PackedFloat32Array(); var c1 := PackedFloat32Array(); var c2 := PackedFloat32Array(); var I := PackedInt32Array()
	for k in ni:
		for v in nb:
			P.append(Vector3(g.pos[v * 3], g.pos[v * 3 + 1], g.pos[v * 3 + 2])); N.append(Vector3(0, 0, 1)); U.append(Vector2(g.uv[v * 2], g.uv[v * 2 + 1]))
			c0.append_array([aC[k * 3], aC[k * 3 + 1], aC[k * 3 + 2], aD[k]]); c1.append_array([aA[k * 3], aA[k * 3 + 1], aA[k * 3 + 2], 0.0]); c2.append_array([aV[k * 3], aV[k * 3 + 1], aV[k * 3 + 2], 0.0])
		for t in range(0, g.idx.size(), 3): I.append_array([g.idx[t] + k * nb, g.idx[t + 2] + k * nb, g.idx[t + 1] + k * nb])   # CCW -> CW
	var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = P; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_CUSTOM0] = c0; a[Mesh.ARRAY_CUSTOM1] = c1; a[Mesh.ARRAY_CUSTOM2] = c2; a[Mesh.ARRAY_INDEX] = I
	var flags := (Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT) | (Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT)
	return [a, flags]

# ------------------------------------------------------------------ bursts (pending native_main burst registration)
static func bursts() -> Array:
	var out := []
	for q in [["burst", 99, 2.2, "#e8dcc6", 0.0], ["sparks", 100, 1.2, "#ffffff", 2.5]]:
		var m := Mat.std({"roughness": 0.9, "noPaint": true, "emissive": C3.hex(q[3])}); m["emissiveIntensity"] = q[4]
		var o := _obj("burst_" + q[0], q[1], "inst", Geo.box(q[2], q[2], q[2]), IDENT.duplicate(), m, true, false)
		o["inst_xf"] = PackedFloat32Array(); o["inst_col"] = PackedFloat32Array(); o["burst"] = q[0]
		out.append(o)
	return out

# ------------------------------------------------------------------ Actor.voxel frames (core/sprites.js, extruded-sprite path)
# tramp = Actor(lib, {rest: 'charlie_prop_trampoline'}).voxel({material: tm}), boomer = Actor(lib, {spin: 'charlie_hat_boomerang'})
# .voxel({material: mm, scale: 1.4}). density 2 (scale >= 0.5), no `_hi` strips for these -> deOutline + Scale2x of the 1x strip,
# distToEdge8 pillow (baseDepth 2, depthPerPixel 2, maxDepth 16), meshVoxelGrid (PlaythruVoxelMesher) with ao 0.32. Frames are
# built lazily by the scene (W.put -> g.set); the oracle exported the ones visible in the window: which frame each one is was
# read once from the export (vertex counts) and is fixed below. Group matrix = scene-driven (dyn).
const VoxM = preload("res://addons/playthru/world/voxel_mesher.gd")
const SPRITES := "res://../../assets/sprites/"
static var _sprites = null

static func _sprite(name: String) -> Dictionary:
	if _sprites == null: _sprites = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path(SPRITES + "sprites.json")))["sprites"]
	var m: Dictionary = _sprites[name]
	var im := Image.load_from_file(ProjectSettings.globalize_path(SPRITES + m["file"])); im.convert(Image.FORMAT_RGBA8)
	return {"meta": m, "data": im.get_data(), "iw": im.get_width(), "w": int(m["frame_w"]), "h": int(m["frame_h"]), "n": int(m["frames"])}

static func _lum(p: PackedByteArray, i: int) -> float:
	return (0.299 * p[i * 4] + 0.587 * p[i * 4 + 1] + 0.114 * p[i * 4 + 2]) / 255.0

## sprites.js deOutline (in place)
static func de_outline(px: PackedByteArray, W: int, H: int) -> void:
	var src := px.duplicate()
	var op := func(x: int, y: int) -> bool: return x >= 0 and y >= 0 and x < W and y < H and px[(y * W + x) * 4 + 3] >= 128
	for y in H:
		for x in W:
			var i := y * W + x
			if not op.call(x, y) or _lum(px, i) > 0.16: continue
			if op.call(x + 1, y) and op.call(x - 1, y) and op.call(x, y + 1) and op.call(x, y - 1): continue
			var best := -1; var bl := 0.22
			for r in range(1, 3):
				if best >= 0: break
				for dy in range(-r, r + 1):
					for dx in range(-r, r + 1):
						if not op.call(x + dx, y + dy): continue
						var j := (y + dy) * W + x + dx; var l := _lum(src, j)
						if l > bl: bl = l; best = j
			if best < 0: continue
			for c in 3: px[i * 4 + c] = int(floorf(src[best * 4 + c] * 0.72 + 0.5))

## voxel.js scale2x (EPX) -> {w, h, data}
static func scale2x(data: PackedByteArray, w: int, h: int) -> Dictionary:
	var px := PackedInt64Array(); px.resize(w * h)
	for i in w * h: px[i] = 0 if data[i * 4 + 3] < 128 else ((data[i * 4] << 16) | (data[i * 4 + 1] << 8) | data[i * 4 + 2] | 0x1000000)
	var P := func(x: int, y: int) -> int: return px[clampi(y, 0, h - 1) * w + clampi(x, 0, w - 1)]
	var W2 := w * 2; var out := PackedByteArray(); out.resize(W2 * h * 2 * 4); out.fill(0)
	var put := func(x: int, y: int, c: int) -> void:
		if c == 0: return
		var i := (y * W2 + x) * 4; out[i] = (c >> 16) & 255; out[i + 1] = (c >> 8) & 255; out[i + 2] = c & 255; out[i + 3] = 255
	for y in h:
		for x in w:
			var E: int = P.call(x, y); var A: int = P.call(x, y - 1); var B: int = P.call(x + 1, y); var C: int = P.call(x - 1, y); var Dd: int = P.call(x, y + 1)
			var e0 := E; var e1 := E; var e2 := E; var e3 := E
			if A != Dd and C != B:
				e0 = A if C == A else E; e1 = B if A == B else E; e2 = C if C == Dd else E; e3 = B if Dd == B else E
			put.call(2 * x, 2 * y, e0); put.call(2 * x + 1, 2 * y, e1); put.call(2 * x, 2 * y + 1, e2); put.call(2 * x + 1, 2 * y + 1, e3)
	return {"w": W2, "h": h * 2, "data": out}

## voxel.js distToEdge8 (Float32Array storage)
static func dist_to_edge8(mask: PackedByteArray, w: int, h: int) -> PackedFloat32Array:
	var D := PackedFloat32Array(); D.resize(w * h); var S := 1.4142135623730951
	for i in w * h: D[i] = 1e6 if mask[i] else 0.0
	var g := func(x: int, y: int) -> float: return 0.0 if (x < 0 or y < 0 or x >= w or y >= h) else D[y * w + x]
	for y in h:
		for x in w:
			var i := y * w + x
			if D[i] == 0.0: continue
			D[i] = minf(minf(minf(D[i], g.call(x - 1, y) + 1.0), minf(g.call(x, y - 1) + 1.0, g.call(x - 1, y - 1) + S)), g.call(x + 1, y - 1) + S)
	for y in range(h - 1, -1, -1):
		for x in range(w - 1, -1, -1):
			var i := y * w + x
			if D[i] == 0.0: continue
			D[i] = minf(minf(minf(D[i], g.call(x + 1, y) + 1.0), minf(g.call(x, y + 1) + 1.0, g.call(x + 1, y + 1) + S)), g.call(x - 1, y + 1) + S)
	return D

## Actor.voxel frameMesh(strip, f) geometry (no back strip, no PixelLab), density 2, deoutline on
static func actor_frame(strip: String, f: int, scale: float = 1.0) -> Geo:
	var DEN := 2; var Dp := {"baseDepth": 2.0, "depthPerPixel": 2.0, "maxDepth": 16.0}
	var sp := _sprite(strip); var n: int = sp.n; f = ((f % n) + n) % n
	var W: int = sp.w; var H: int = sp.h; var iw: int = sp.iw; var data: PackedByteArray = sp.data
	var px := PackedByteArray(); px.resize(W * H * 4)
	for y in H:
		for x in W:
			var i := (y * iw + f * W + x) * 4; var o := (y * W + x) * 4
			for c in 4: px[o + c] = data[i + c]
	var ax: int = int(sp.meta.anchor[0]); var ay: int = int(sp.meta.anchor[1])
	de_outline(px, W, H)
	var up := scale2x(px, W, H); W = up.w; H = up.h; px = up.data; ax = 2 * ax; ay = 2 * ay + 1
	var mask := PackedByteArray(); mask.resize(W * H)
	for i in W * H: mask[i] = 1 if px[i * 4 + 3] >= 128 else 0
	var dist := dist_to_edge8(mask, W, H)
	var pillow := func(dpx: float) -> float:
		var lin: float = Dp.baseDepth + Dp.depthPerPixel * (dpx - 1.0); var m: float = Dp.maxDepth
		return maxf(1.0, lin if lin < m - 2.0 else m - 2.0 * exp(-(lin - m + 2.0) / 2.0))
	var cells := []   # [rx, ry, halfN, i]
	var x0 := 1000000000; var x1 := -1000000000; var y0 := 1000000000; var y1 := -1000000000; var zmax := 1
	for y in H:
		for x in W:
			var i := y * W + x
			if not mask[i]: continue
			var hn := maxi(1, int(ceilf(pillow.call((dist[i] + DEN - 1) / DEN) * DEN / 2.0)))
			var rx := x - ax; var ry := ay - y
			cells.append([rx, ry, hn, i]); x0 = mini(x0, rx); x1 = maxi(x1, rx); y0 = mini(y0, ry); y1 = maxi(y1, ry); zmax = maxi(zmax, hn)
	var nx := x1 - x0 + 1; var ny := y1 - y0 + 1; var nz := 2 * zmax
	var occ := PackedByteArray(); occ.resize(nx * ny * nz); occ.fill(0); var col := PackedByteArray(); col.resize(nx * ny * nz * 3); col.fill(0)
	for c in cells:
		var gx: int = c[0] - x0; var gy: int = c[1] - y0; var i4: int = c[3] * 4
		for z in c[2]:
			for zz in [zmax + z, zmax - 1 - z]:
				var j: int = gx + nx * (gy + ny * zz); occ[j] = 1; col[j * 3] = px[i4]; col[j * 3 + 1] = px[i4 + 1]; col[j * 3 + 2] = px[i4 + 2]
	var s := scale / DEN
	return VoxM.mesh(nx, ny, nz, occ, col, {"s": s, "origin": [x0 * s, y0 * s, -zmax * s], "ao": 0.32})

static func _hero_prop_mat() -> Dictionary:
	var m := Mat.std({"roughness": 0.7, "noPaint": true, "hero": true, "vertexColors": true})
	m["key"] += "|r5hero"; m["ud"] = {"noPaint": true}   # paint.js --r5 hero mask tag
	return m

## [strip, frame, scale, oracle]: frames as exported (tramp rest frame 0; boomer spin frames in creation order)
const ACTOR_FRAMES := [["tramp", "charlie_prop_trampoline", 0, 1.0, 32], ["boomer", "charlie_hat_boomerang", 1, 1.4, 33], ["boomer", "charlie_hat_boomerang", 2, 1.4, 34], ["boomer", "charlie_hat_boomerang", 0, 1.4, 35]]
static func actors() -> Array:
	var out := []; var mats := {"tramp": _hero_prop_mat(), "boomer": _hero_prop_mat()}
	for q in ACTOR_FRAMES:
		var o := _obj("%s_f%d" % [q[0], q[2]], q[4], "mesh", actor_frame(q[1], q[2], q[3]), IDENT.duplicate(), mats[q[0]])
		o["dyn"] = true; out.append(o)
	return out
