extends RefCounted
## Act-3 world module "room2": ROOM 2 of act3.verse2 (talos round 5, 94.204-101.0), port of engine/src/scenes/act3/verse2_r5.js
## buildRoom2() (terrace, vault block, Max's lift + plate + edges, the gear housing: cage, cog, checker skin, glitch rings: ensureR5
## makeHousing / checkerMat), prebattle_props.js ensurePB letterMesh / crumbs (the because gate b | e | cause, placed by makeRoom2's
## frame) and world/props.js FlowerField (P.flowers on mesa A, growing from CUE.v2). Layout: talos_plan.js R2 / R2_5.
## engine/checkpoints/native_verse2_world.md. Module contract: act3_world.gd; conventions as roomb_w.gd (ids "room2_*", oracle -1,
## t_on 94.204, pivot + local; exports mapped by tools/v2_map.py). The letter pixel masks are the engine's fp12 canvas raster, read back
## once from the export (data/room2/letters.json, tools/v2_letters.py): canonical data, not redrawn.
const Geo = preload("res://addons/playthru/world/geo.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const RA = preload("res://builders/act3/rooma_w.gd")
const Rng = preload("res://addons/playthru/world/rng.gd")

const GROUPS := ["room2", "room2_letters", "room2_flowers"]
const T0 := 94.204
# talos_plan.js R2 / R2_5
const TOP := 10.0
const TER := {"x0": 652.0, "x1": 905.0, "z0": 300.0, "z1": 422.0, "y": 44.0}
const BLOCK := [634.0, 348.0]
const LIFT := [624.0, 314.0]
const HOUSING := [668.0, 44.0, 329.0]; const HOUSING_W := 22.0
const GATE_X := 862.0; const GZ := 348.0
# world/build.js MESA_A + props.js flowers
const MESA_A := {"x0": 560.0, "x1": 1000.0, "z0": 260.0, "z1": 540.0, "top": 10.0}
const FLOWER_COLS := ["#ff4d6d", "#ffb02e", "#ffe14d", "#e858d0", "#a35cff", "#ffffff", "#ff7a3d", "#2bb4e8"]
const LETTERS := "res://data/room2/letters.json"

static func _obj(out: Array, id: String, geo: Geo, node: Dictionary, mat: Dictionary, pivot: String, piv_w: Array, cast: bool = true, recv: bool = true, kind: String = "mesh") -> Dictionary:
	var o := {"id": "room2_" + id, "oracle": -1, "kind": kind, "geo": geo, "matrix": node["w"], "mat": mat, "cast": cast, "recv": recv,
		"t_on": T0, "pivot": pivot, "local": M4.mul(RA._inv_rigid(piv_w), node["w"])}
	out.append(o); return o

static func letters_data() -> Dictionary: return JSON.parse_string(FileAccess.get_file_as_string(LETTERS))

static func _graph() -> Dictionary:
	var G := {}
	G["world"] = {"w": M4.identity(), "parent": "", "anim": "static"}
	G["lift"] = RA._node(null, LIFT[0], TOP, LIFT[1]); G["lift"]["parent"] = "world"; G["lift"]["anim"] = "position.y = TOP + liftY(t)"
	G["housing"] = RA._node(null, HOUSING[0], HOUSING[1], HOUSING[2]); G["housing"]["parent"] = "world"; G["housing"]["anim"] = "static"
	G["cog"] = RA._node(G["housing"], 0.0, HOUSING_W * 0.7 + 1.6, 0.0); G["cog"]["parent"] = "housing"; G["cog"]["anim"] = "rotation.y = liftY(t) * 0.3"
	# the because gate (makeRoom2 frame: constant placement)
	var L := letters_data(); var hs: float = L["hs"]; var wB: float = L["w"]["b"]; var wC: float = L["w"]["cause"]; var wE: float = L["w"]["e"]
	var EH := float(L["masks"]["e"].size()) * float(L["CH"]); var ED: float = L["DEPTH"]; var GAP := wE / 2.0 + 8.0 * hs
	G["letterB"] = RA._node(null, GATE_X, TER.y, GZ - GAP - wB / 2.0, 0.0, -PI / 2, 0.0); G["letterB"]["parent"] = "world"; G["letterB"]["anim"] = "static (shown t < 101)"
	G["letterCause"] = RA._node(null, GATE_X, TER.y, GZ + GAP + wC / 2.0, 0.0, -PI / 2, 0.0); G["letterCause"]["parent"] = "world"; G["letterCause"]["anim"] = "static"
	# letterE.quaternion from makeBasis(x -> (0,0,1), y -> (1,0,0), z -> (0,1,0)); the toppled e lies flat in the gap (the doorstep)
	var bE := [0.0, 0.0, 1.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, GATE_X - EH / 2.0, TER.y + ED / 2.0, GZ, 1.0]
	G["letterE"] = {"w": bE, "parent": "world", "anim": "static"}
	var bite_x := wB / 2.0 - 0.05 * wB
	G["crumbs"] = RA._node(null, GATE_X - ED / 2.0 - 16.0 * hs, TER.y, GZ - GAP - wB / 2.0 + bite_x); G["crumbs"]["parent"] = "world"; G["crumbs"]["anim"] = "static"
	for k in G.keys(): G[k]["name"] = k
	return G

static func pivots() -> Dictionary:
	var G := _graph(); var out := {}
	for k in G.keys(): out[k] = {"w": G[k]["w"], "parent": G[k].get("parent", ""), "anim": G[k].get("anim", "")}
	return out

static func build(group: String) -> Array:
	var out := []
	match group:
		"room2": _build(out)
		"room2_letters": _build_letters(out)
		"room2_flowers": _build_flowers(out)
		_: push_error("unknown group " + group)
	return out

static func _build(out: Array) -> void:
	var G := _graph(); var W0: Array = M4.identity()
	var stone := RA.stone_mat("#efe3cc")
	# ---- the terrace (its own r4Stone: Jade's paint capsule along her lane) + the vault block
	var ter := RA.stone_mat("#efe3cc")
	var to := _obj(out, "terrace", Geo.box(TER.x1 - TER.x0, TER.y - TOP, TER.z1 - TER.z0), RA._node(null, (TER.x0 + TER.x1) / 2.0, (TER.y + TOP) / 2.0, (TER.z0 + TER.z1) / 2.0), ter, "world", W0)
	to["anim"] = "paint capsule (uCapA/uCapB): lp.capsule((x0, y, lane.jade), (min(GX + 40, jade.x) + 8, y, lane), 22).edge(16) once jade.x > x0"
	_obj(out, "block", Geo.box(14, 22, 24), RA._node(null, BLOCK[0], TOP + 11.0, BLOCK[1]), stone, "world", W0)
	# ---- Max's lift: the shaft + plate + four edge strips (edgeMat '#ffd27a'; per frame '#5a5048' x1 / pressed '#ffe7a8' x3)
	if true:
		var g: Dictionary = G["lift"]
		_obj(out, "lift_shaft", Geo.box(32, 200, 32), RA._node(g, 0, -100, 0), stone, "lift", g["w"])
		var po := _obj(out, "lift_plate", Geo.box(22, 1.6, 22), RA._node(g, 0, 0.8, 0), stone, "lift", g["w"]); po["anim"] = "position.y = pressed ? 0.3 : 0.8"
		var edge := RA.basic_mat(C3.hex("#ffd27a"), {"toneMapped": false})
		var k := 0
		for e in [[0, 12, 25, 1], [0, -12, 25, 1], [12, 0, 1, 25], [-12, 0, 1, 25]]:
			var eo := _obj(out, "lift_edge%d" % k, Geo.box(e[2], 0.7, e[3]), RA._node(g, e[0], 0.5, e[1]), edge, "lift", g["w"], false, false); k += 1
			eo["anim"] = "shared edgeMat colour: pressed ? #ffe7a8 x3 : #5a5048"
	# ---- the gear housing (makeHousing 22): an open cage, its cog, the checker skin, two glitch rings
	if true:
		var g: Dictionary = G["housing"]; var w := HOUSING_W
		var dark := RA.graphite("#4a4a52", 0x4a4a52)
		_obj(out, "hs_base", Geo.box(w, 1.2, w), RA._node(g, 0, 0.6, 0), dark, "housing", g["w"])
		_obj(out, "hs_top", Geo.box(w, 1.6, w), RA._node(g, 0, w * 0.7, 0), dark, "housing", g["w"])
		var k := 0
		for c in [[-1, -1], [1, -1], [-1, 1], [1, 1]]:
			_obj(out, "hs_post%d" % k, Geo.box(1.6, w * 0.7, 1.6), RA._node(g, c[0] * (w / 2 - 0.8), w * 0.35, c[1] * (w / 2 - 0.8)), dark, "housing", g["w"]); k += 1
		k = 0
		for kk in range(-2, 3):
			for sd in [-1, 1]:
				_obj(out, "hs_bar%d" % k, Geo.box(0.6, w * 0.7, 0.6), RA._node(g, kk * w / 6.0, w * 0.35, sd * (w / 2 - 0.3)), dark, "housing", g["w"]); k += 1
				_obj(out, "hs_bar%d" % k, Geo.box(0.6, w * 0.7, 0.6), RA._node(g, sd * (w / 2 - 0.3), w * 0.35, kk * w / 6.0), dark, "housing", g["w"]); k += 1
		var gc: Dictionary = G["cog"]
		var co := _obj(out, "hs_cog", Geo.cylinder(w * 0.3, w * 0.3, 1.6, 12), RA._node(gc, 0, 0, 0), dark, "cog", gc["w"], true, false); co["anim"] = "rotation.y = liftY(t) * 0.3"
		var sm := {"type": "ShaderMaterial", "side": 0, "transparent": false, "opacity": 1.0, "depthWrite": true, "blending": 1, "alphaTest": 0.0, "vertexColors": false,
			"toneMapped": false, "key": "r5-checker", "shader": "room2_checker", "shader_src": "res://builders/act3/room2_checker.gdshader",
			"uniforms": {"uCell": 2.0, "uA": C3.hex("#b028c8"), "uB": C3.hex("#120814")}}
		var so := _obj(out, "hs_skin", Geo.box(w + 0.6, w * 0.7 + 2.4, w + 0.6).translate(0, w * 0.35 + 0.6, 0), RA._node(g, 0, 0, 0), sm, "housing", g["w"], false, false)
		so["hidden"] = true; so["noAO"] = true; so["anim"] = "visible = glitchSkin(t) > 0 (floor(18t) % 3 == 0 or % 7 == 0, LIFT5.t0 + .02 <= t < LIFT5.free)"
		for r in 2:
			var rm := RA.basic_mat(C3.hex("#ff5fd2"), {"transparent": true, "opacity": 1.0, "blending": 2, "depthWrite": false, "toneMapped": false, "side": 2})
			var ro := _obj(out, "hs_ring%d" % r, RA.ring_geo(0.82, 1.0, 40), RA._node(g, 0, w * 0.35, 0, -PI / 2, 0, 0), rm, "housing", g["w"], false, false)
			ro["hidden"] = true; ro["noAO"] = true; ro["anim"] = "on each lift jerk: scale w (.5 + 2.2u), opacity (1-u)^2 over .42 s (ring k delayed .09 k)"

## letterMesh(text, bite): one merged mesh of CW x CH x DEPTH boxes per raster pixel (gMat graphite '#7c7c86'); the bitten b: 4 x 8
## sub-boxes per pixel, carved by the bite circle, the ones within r + 3 of it in a second mesh (smudgeMat '#e9e3d6', depth x1.02)
static func letter_geo(L: Dictionary, name: String, bite = null) -> Array:
	var mask: Array = L["masks"][name]; var CW: float = L["CW"]; var CH: float = L["CH"]; var D: float = L["DEPTH"]
	var ny := mask.size(); var nx := str(mask[0]).length(); var w := nx * CW
	var A := []; var Bm := []
	for row in ny:
		for x in nx:
			if str(mask[row])[x] != "#": continue
			var gx := (x + 0.5) * CW - w / 2.0; var gy := (ny - 1 - row + 0.5) * CH
			if bite != null:
				var sx := 4; var sy := 8
				for a in sx:
					for b in sy:
						var cx := gx - CW / 2.0 + (a + 0.5) * CW / sx; var cy := gy - CH / 2.0 + (b + 0.5) * CH / sy
						var dd := Vector2(cx - bite.x, cy - bite.y).length()
						if dd < bite.r: continue
						var near: bool = dd < bite.r + 3.0
						(Bm if near else A).append(Geo.box(CW / sx, CH / sy, D * (1.02 if near else 1.0)).translate(cx, cy, 0))
				continue
			A.append(Geo.box(CW, CH, D).translate(gx, gy, 0))
	var out := [_merge(A)]
	if not Bm.is_empty(): out.append(_merge(Bm))
	return out

static func _merge(list: Array) -> Geo:
	for g in list: g.uv = PackedFloat32Array()
	return Geo.merge(list)

static func _build_letters(out: Array) -> void:
	var G := _graph(); var L := letters_data()
	var gm := RA.std_mat("#7c7c86", 0.42, 0.25, 0xe9e3d6, true)
	var sm := RA.std_mat("#e9e3d6", 0.9, 0.0, 0xe9e3d6, true)
	var wB: float = L["w"]["b"]; var top := float(L["masks"]["b"].size()) * float(L["CH"])
	var bite := {"x": wB / 2.0 - 0.05 * wB, "y": 0.7 * top, "r": 0.62 * wB}
	var gb := letter_geo(L, "b", bite)
	_obj(out, "letterB", gb[0], {"w": G["letterB"]["w"]}, gm, "letterB", G["letterB"]["w"])
	_obj(out, "letterB_smudge", gb[1], {"w": G["letterB"]["w"]}, sm, "letterB", G["letterB"]["w"])
	_obj(out, "letterE", letter_geo(L, "e")[0], {"w": G["letterE"]["w"]}, gm, "letterE", G["letterE"]["w"])
	_obj(out, "letterCause", letter_geo(L, "cause")[0], {"w": G["letterCause"]["w"]}, gm, "letterCause", G["letterCause"]["w"])
	# eraser crumbs under the bite: 70 instances, Park-Miller seed 7
	var hs: float = L["hs"]; var sd := [7]
	var rnd := func() -> float:
		sd[0] = (sd[0] * 16807) % 2147483647; return float(sd[0]) / 2147483647.0
	var xf := PackedFloat32Array()
	for i in 70:
		var a: float = rnd.call() * 6.28; var rr: float = pow(rnd.call(), 0.7) * 22.0 * hs / 1.3; var sc: float = (0.6 + rnd.call() * 0.9) * hs / 1.3
		var ex: float = rnd.call(); var ey: float = rnd.call() * 3.0; var ez: float = rnd.call()
		xf.append_array(PackedFloat32Array(M4.compose(cos(a) * rr * 1.4, 0.7 * sc, sin(a) * rr, M4.quat_from_euler(ex, ey, ez), sc, sc, sc)))
	var co := _obj(out, "crumbs", Geo.box(2.4, 1.4, 1.8), {"w": G["crumbs"]["w"]}, RA.std_mat("#d9a3a8", 0.9, 0.0, 0xe9e3d6, true), "crumbs", G["crumbs"]["w"], true, true, "inst")
	co["inst_xf"] = xf

## props.js FlowerField({x0: A.x0 + 30, x1: A.x1 - 40, z0: A.z0 + 30, z1: A.z1 - 30, y: A.top, n: 2800, avoid: x > 905}), seed 9: items + the
## two instanced meshes (stems, blossom heads). Per frame: flower_xf(items, t) (update(growFn, t) with makeRoom2's growFn).
static func flower_items() -> Array:
	var rnd := Rng.new(9); var items := []
	var x0: float = MESA_A.x0 + 30.0; var x1: float = MESA_A.x1 - 40.0; var z0: float = MESA_A.z0 + 30.0; var z1: float = MESA_A.z1 - 30.0
	for i in 2800:
		var x := x0 + rnd.next() * (x1 - x0); var z := z0 + rnd.next() * (z1 - z0)
		if x > 905.0: continue
		var h := 3 + int(floor(rnd.next() * 4)); var col: String = FLOWER_COLS[int(floor(rnd.next() * FLOWER_COLS.size()))]
		items.append({"x": x, "z": z, "h": h, "col": col, "rot": rnd.next() * 6.28, "ph": rnd.next()})
	return items

static func flower_grow(it: Dictionary, t: float) -> float:   # makeRoom2: clamp01((t - (CUE.v2 + .05 + max(0, x - 588) / 62 + |z - 348| / 170)) / .45)
	return clampf((t - (94.204 + 0.05 + maxf(0.0, it.x - 588.0) / 62.0 + absf(it.z - 348.0) / 170.0)) / 0.45, 0.0, 1.0)

## FlowerField.update(growFn, t) -> [stems xf, heads xf] (PackedFloat32Array, 16 floats per instance, column-major)
static func flower_xf(items: Array, t: float) -> Array:
	var st := PackedFloat32Array(); var hd := PackedFloat32Array(); var y: float = MESA_A.top
	for it in items:
		var g := flower_grow(it, t)
		var s := 0.0001 if g <= 0.0 else minf(1.15, g / 0.7 * 1.15 if g < 0.7 else 1.15 - (g - 0.7) / 0.3 * 0.15)
		var q := M4.quat_from_euler(0.08 * sin(t * 2.0 + it.ph * 6.0), it.rot, 0.0)
		st.append_array(PackedFloat32Array(M4.compose(it.x, y, it.z, q, 1.0, it.h * s, 1.0)))
		hd.append_array(PackedFloat32Array(M4.compose(it.x, y + it.h * s + 0.3, it.z, q, s, s, s)))
	return [st, hd]

static func flower_cols(items: Array, stem: bool) -> PackedFloat32Array:
	var c := PackedFloat32Array(); var sc := C3.hex("#5c8e33")
	for it in items:
		var k: Array = sc if stem else C3.hex(it.col)
		c.append(k[0]); c.append(k[1]); c.append(k[2])
	return c

static func _build_flowers(out: Array) -> void:
	var items := flower_items(); var I := M4.identity()
	var xf := flower_xf(items, 94.204)
	var stem_m := RA.std_mat("#ffffff", 0.9, 0.0, 0xe6dcc8, false)
	var head_m := RA.std_mat("#ffffff", 0.7, 0.0, 0xf6f0e4, false)
	var so := _obj(out, "flower_stems", Geo.box(0.45, 1, 0.45).translate(0, 0.5, 0), {"w": I}, stem_m, "world", I, true, true, "inst")
	so["inst_xf"] = xf[0]; so["inst_col"] = flower_cols(items, true); so["hidden"] = true
	so["anim"] = "FlowerField.update(growFn, t): room2_w.flower_xf(items, t)[0] (visible t < 101)"
	var parts := []
	for k in 5:
		var a := k / 5.0 * PI * 2.0
		parts.append(Geo.box(1.1, 0.35, 0.8).translate(0.75, 0, 0).rotate_z(0.35).rotate_y(a))
	parts.append(Geo.box(0.7, 0.7, 0.7).translate(0, 0.25, 0))
	var ho := _obj(out, "flower_heads", _merge(parts), {"w": I}, head_m, "world", I, true, true, "inst")
	ho["inst_xf"] = xf[1]; ho["inst_col"] = flower_cols(items, false); ho["hidden"] = true
	ho["anim"] = "FlowerField.update(growFn, t): room2_w.flower_xf(items, t)[1]"
