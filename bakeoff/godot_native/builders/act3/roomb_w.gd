extends RefCounted
## Act-3 world module "roomb": ROOM B of act3.verse2 (talos round 5, 101.0-107.15), port of engine/src/scenes/act3/verse2_r5.js
## buildRoomB() + the prebattle_props.js builders it calls (ensureR4 makeAmp / makeReceiver / Crystal / Tripod / Field, R.box) and the
## world props yiBridge (props.js InkStroke of 一, moved over the chasm for this room). Layout: talos_plan.js RB5 (RB).
## engine/checkpoints/native_verse2_world.md. Module contract: act3_world.gd. Objects: ids "roomb_*" / "v2yi", "oracle": -1, "t_on":
## 94.204 (hidden in exports that lack them unless a behaviour shows them); the verse-2 exports (bakeoff/drop_oracle/world_v2a / _v2b)
## are mapped by tools/v2_map.py -> out/native_map_world_v2*.json (--native_map). "pivot" + "local" like rooma_w.gd (world(t) =
## pivot_world(t) * local); the tripod's legs / feet are re-posed per frame by Tripod.set(splay) (tripod_set()).
## Not built here (FX unit / CAST): beams, glow sprites, crystal glow sprites, the moth, the ladybug, the spare cap (cap2), the crosshair.
const Geo = preload("res://addons/playthru/world/geo.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const RA = preload("res://builders/act3/rooma_w.gd")
const Hz = preload("res://builders/act3/props_hanzi.gd")
const Rng = preload("res://addons/playthru/world/rng.gd")

const GROUPS := ["roomb", "v2yi"]
const T0 := 94.204
# talos_plan.js RB / RB5
const TOP := 10.0
const AMP := [962.0, 420.0]
const STACK := {"c": [1046.0, 406.0], "w": 22.0, "d": 18.0, "h": 40.0}
const PLATE := [936.0, 510.0]
const TRIPOD0 := [990.0, 524.0]
const SOCKET := [990.0, 468.0]
const RECV := [1118.0, 392.0]
const CURTAIN := {"x": 1101.0, "z": 402.0, "w": 40.0, "h": 64.0}
const BRIDGE := {"x0": 980.0, "x1": 1110.0, "z": 500.0, "tilt": -0.1113, "dy": 12.35, "sz": 1.4, "half": 6.0}
const TRIPOD_H := 40.0; const TRIPOD_R := 12.0
const RECV_H := 30.0
# world/build.js MESA_A / CHASM (yiBridge build position)
const MESA_TOP := 10.0; const CHASM_X0 := 1000.0; const CHASM_X1 := 1090.0

static func _obj(out: Array, id: String, geo: Geo, node: Dictionary, mat: Dictionary, pivot: String, piv_w: Array, cast: bool = true, recv: bool = true, kind: String = "mesh") -> Dictionary:
	var o := {"id": "roomb_" + id, "oracle": -1, "kind": kind, "geo": geo, "matrix": node["w"], "mat": mat, "cast": cast, "recv": recv,
		"t_on": T0, "pivot": pivot, "local": M4.mul(RA._inv_rigid(piv_w), node["w"])}
	out.append(o); return o

static func amp_ry() -> float: return -atan2(RECV[1] - AMP[1], RECV[0] - AMP[0])
static func curtain_ry() -> float: return atan2(RECV[0] - SOCKET[0], RECV[1] - SOCKET[1])

## rest scene graph (pivots): world / amp / stack / plate / socket / recv / recv_crystal / curtain / tripod (+ tripod_head, tripod_crystal)
static func _graph() -> Dictionary:
	var G := {}
	G["world"] = {"w": M4.identity(), "parent": "", "anim": "static"}
	G["amp"] = RA._node(null, AMP[0], TOP, AMP[1], 0.0, amp_ry(), 0.0); G["amp"]["parent"] = "world"; G["amp"]["anim"] = "static (lensglass colour: ampOn ? #ff5fd2 x3 : x.25)"
	G["stack"] = RA._node(null, STACK.c[0], 0.0, STACK.c[1]); G["stack"]["parent"] = "world"; G["stack"]["anim"] = "static"
	G["plate"] = RA._node(null, PLATE[0], TOP, PLATE[1]); G["plate"]["parent"] = "world"; G["plate"]["anim"] = "static (slab y .6 held / 1.5; edge colour)"
	G["socket"] = RA._node(null, SOCKET[0], TOP + 0.3, SOCKET[1]); G["socket"]["parent"] = "world"; G["socket"]["anim"] = "static (ring opacity: t < tPlant ? .5 + .4 sin(8t)^2 : .25)"
	G["recv"] = RA._node(null, RECV[0], TOP, RECV[1]); G["recv"]["parent"] = "world"; G["recv"]["anim"] = "static"
	G["recv_crystal"] = RA._node(G["recv"], 0.0, 4.0 + RECV_H + 10.0, 0.0); G["recv_crystal"]["parent"] = "recv"; G["recv_crystal"]["anim"] = "Crystal (gem spin, emissive: FX)"
	G["recv_gem"] = RA._node(G["recv_crystal"], 0.0, 0.0, 0.0); G["recv_gem"]["parent"] = "recv_crystal"; G["recv_gem"]["anim"] = "gem.rotation.y = t * 1.6 * k (lit)"
	G["recv_aim"] = RA._node(G["recv_crystal"], 0.0, 0.0, 0.0); G["recv_aim"]["parent"] = "recv_crystal"; G["recv_aim"]["anim"] = "static (never aimed in room B)"
	G["curtain"] = RA._node(null, CURTAIN.x, TOP, CURTAIN.z, 0.0, curtain_ry(), 0.0); G["curtain"]["parent"] = "world"; G["curtain"]["anim"] = "static (Field uniforms)"
	G["tripod"] = {"w": M4.identity(), "parent": "world", "anim": "tripodAt(t): position / rotation.y; Tripod.set(splay)"}
	G["tripod_head"] = RA._node(G["tripod"], 0.0, TRIPOD_H + 1.2, 0.0); G["tripod_head"]["parent"] = "tripod"; G["tripod_head"]["anim"] = "static in the tripod"
	G["tripod_crystal"] = RA._node(G["tripod"], 0.0, TRIPOD_H + 1.2 + 3.1 + 2.0, 0.0); G["tripod_crystal"]["parent"] = "tripod"; G["tripod_crystal"]["anim"] = "static in the tripod"
	G["tripod_gem"] = RA._node(G["tripod_crystal"], 0.0, 0.0, 0.0); G["tripod_gem"]["parent"] = "tripod_crystal"; G["tripod_gem"]["anim"] = "gem.rotation.y = t * 1.6 * k (lit)"
	for k in G.keys(): G[k]["name"] = k
	return G

static func pivots() -> Dictionary:
	var G := _graph(); var out := {}
	for k in G.keys(): out[k] = {"w": G[k]["w"], "parent": G[k].get("parent", ""), "anim": G[k].get("anim", "")}
	return out

static func build(group: String) -> Array:
	var out := []
	match group:
		"roomb": _build(out)
		"v2yi": _build_yi(out)
		_: push_error("unknown group " + group)
	return out

static func _crystal(out: Array, G: Dictionary, who: String, r: float, color: String, fin: float, faceted: bool, col: String = "#eef3ff", opacity: float = 0.92, emik: float = 1.0) -> void:
	var gm := RA.std_mat(col, 0.06, 0.15, 0xe9e3d6, true, {"emissive": C3.hex(color), "emissiveIntensity": 0.0, "transparent": true, "opacity": opacity})
	var gg: Dictionary = G[who + "_gem"]
	var geo := Geo.icosahedron(r, 0) if faceted else Geo.octahedron(r, 0)
	var go := _obj(out, who + "_gem", geo, RA._node(gg, 0, 0, 0, 0, 0, 0, [1.0, 1.15 if faceted else 1.35, 1.0]), gm, who + "_gem", gg["w"], true, false)
	go["anim"] = "Crystal.lit(k): emissiveIntensity 3.5 k emiK (emiK %s); gem.rotation.y = 1.6 t k" % emik
	var gc: Dictionary = G[who + "_crystal"]
	if fin > 0.0:
		var f := maxf(fin, 0.1)
		var fm := RA.std_mat("#ffc24a", 0.3, 0.6, 0xe9e3d6, true, {"emissive": C3.hex("#ff9a20"), "emissiveIntensity": 0.35})
		var fg := Geo.cone(r * 0.32 * f, r * 1.5 * f, 6).rotate_z(-PI / 2).translate(r * (0.9 + 0.75 * fin), 0, 0)
		var ga: Dictionary = G[who + "_aim"]
		_obj(out, who + "_fin", fg, RA._node(ga, 0, 0, 0), fm, who + "_aim", ga["w"], true, false)
	var rm := RA.basic_mat(C3.hex(color), {"transparent": true, "opacity": 1.0, "blending": 2, "depthWrite": false, "toneMapped": false, "side": 2})
	var ro := _obj(out, who + "_pulse", RA.ring_geo(0.82, 1.0, 48), RA._node(gc, 0, 0, 0), rm, who + "_crystal", gc["w"], false, false)
	ro["hidden"] = true; ro["anim"] = "Crystal.pulse(age, axis, dur, size): scale r*size*(1.4+5u), opacity (1-u)^2, lookAt(centre + axis) (FX)"

static func _build(out: Array) -> void:
	var G := _graph(); var W0: Array = M4.identity()
	var stone := RA.stone_mat("#efe3cc")
	var rock := RA.stone_mat("#d9ccb4", 0xd9ccb4)
	# ---- the amp (makeAmp) at the terrace top, aimed at receiver 2
	if true:
		var g: Dictionary = G["amp"]
		var dark := RA.std_mat("#2b2a30", 0.6, 0.0, 0xe9e3d6, true)
		var grille := RA.std_mat("#6b5a4a", 0.9, 0.0, 0xe9e3d6, true)
		var brass := RA.std_mat("#d6a950", 0.25, 0.85, 0xe9e3d6, true)
		var orange := RA.std_mat("#ff8a2a", 0.5, 0.0, 0xe9e3d6, true, {"emissive": C3.hex("#ff6a00"), "emissiveIntensity": 0.0})
		_obj(out, "amp_base", Geo.box(22, 16, 20), RA._node(g, 0, 8, 0), stone, "amp", g["w"])
		_obj(out, "amp_cab", Geo.box(18, 15, 16), RA._node(g, 0, 23.5, 0), dark, "amp", g["w"])
		_obj(out, "amp_grille", Geo.box(0.6, 11, 12), RA._node(g, 9.1, 23.5, 0), grille, "amp", g["w"])
		_obj(out, "amp_stripe", Geo.box(0.8, 1.6, 16.4), RA._node(g, 9.2, 30, 0), orange, "amp", g["w"])
		_obj(out, "amp_lens", Geo.cylinder(3.2, 4.4, 6, 16), RA._node(g, 12.5, 23.5, 0, 0, 0, PI / 2), brass, "amp", g["w"])
		var lg := _obj(out, "amp_lensglass", Geo.circle(3, 20), RA._node(g, 15.6, 23.5, 0, 0, PI / 2, 0), RA.basic_mat(RA._mul(C3.hex("#ff5fd2"), 0.25), {"toneMapped": false}), "amp", g["w"])
		lg["anim"] = "colour #ff5fd2 x (ampOn ? 3 : 0.25)"
		_obj(out, "amp_knob", Geo.cylinder(0.9, 0.9, 1.4, 8), RA._node(g, -9.4, 26, 4, 0, 0, PI / 2), brass, "amp", g["w"])
	# ---- the ruined sea stack in the chasm
	if true:
		var g: Dictionary = G["stack"]; var w: float = STACK.w; var h: float = STACK.h; var d: float = STACK.d
		_obj(out, "stack_body", Geo.box(w, h + 214.0, d), RA._node(g, 0, (h - 214.0) / 2.0, 0), rock, "stack", g["w"])
		_obj(out, "stack_foot", Geo.box(w + 16.0, 80.0, d + 14.0), RA._node(g, 0, -170.0, 0), rock, "stack", g["w"])
		var k := 0
		for c in [[-5, -4, 12, 10], [6, 3, 9, 16], [-2, 6, 7, 6]]:
			_obj(out, "stack_ruin%d" % k, Geo.box(c[2], c[3], c[2]), RA._node(g, c[0], h + c[3] / 2.0, c[1]), stone, "stack", g["w"]); k += 1
	# ---- the pressure plate (Charlie)
	if true:
		var g: Dictionary = G["plate"]
		var edge := RA.basic_mat(C3.hex("#ffd27a"), {"toneMapped": false})
		_obj(out, "plate_base", Geo.box(34, 1.2, 34), RA._node(g, 0, 0.6, 0), stone, "plate", g["w"])
		var sl := _obj(out, "plate_slab", Geo.box(26, 3, 26), RA._node(g, 0, 1.5, 0), stone, "plate", g["w"]); sl["anim"] = "position.y = held ? 0.6 : 1.5"
		var k := 0
		for e in [[0, 15.5, 31, 1.2], [0, -15.5, 31, 1.2], [15.5, 0, 1.2, 31], [-15.5, 0, 1.2, 31]]:
			var eo := _obj(out, "plate_edge%d" % k, Geo.box(e[2], 0.8, e[3]), RA._node(g, e[0], 1.3, e[1]), edge, "plate", g["w"], false, false); k += 1
			eo["anim"] = "shared edgeMat colour: held ? #ffe7a8 x3 : #5a5048"
	# ---- the tripod (Tripod {H 40, r 12}): legs / feet re-posed by set(splay); the head + crystal fixed in the tripod
	if true:
		var wood := RA.std_mat("#d7c09a", 0.7, 0.0, 0xe9e3d6, true)
		var dark := RA.std_mat("#5a5048", 0.38, 0.55, 0xe9e3d6, true)
		var gt: Dictionary = G["tripod"]; var S := tripod_set(1.0, 0.0)
		for k in 3:
			var lo := _obj(out, "tp_leg%d" % k, Geo.cylinder(0.62, 0.8, 1, 7).translate(0, -0.5, 0), {"w": S["legs"][k]}, wood, "tripod", gt["w"], true, false)
			lo["anim"] = "Tripod.set(splay): leg matrix (local) = tripod_set(splay)[legs][k]"
		for k in 3:
			var fo := _obj(out, "tp_foot%d" % k, Geo.cylinder(0.9, 1.1, 1.6, 8), {"w": S["feet"][k]}, dark, "tripod", gt["w"], false, false)
			fo["anim"] = "Tripod.set(splay): foot position"
		var gh: Dictionary = G["tripod_head"]
		_obj(out, "tp_hub", Geo.cylinder(1.9, 2.3, 2.6, 12), RA._node(gh, 0, 0, 0), dark, "tripod_head", gh["w"])
		_obj(out, "tp_cup", Geo.cylinder(2.0, 1.2, 1.8, 12), RA._node(gh, 0, 2.2, 0), dark, "tripod_head", gh["w"])
		_obj(out, "tp_ring", Geo.torus(2.1, 0.3, 6, 18), RA._node(gh, 0, 3.1, 0, PI / 2, 0, 0), dark, "tripod_head", gh["w"], false, false)
		var G2 := {"tp_crystal": G["tripod_crystal"], "tp_gem": G["tripod_gem"]}
		_crystal(out, G2, "tp", 1.9, "#ff5fd2", 0.0, true, "#f4f8ff", 0.85, 0.12)
	# ---- the socket on the cliff edge
	if true:
		var g: Dictionary = G["socket"]
		var ring := RA.basic_mat(RA._mul(C3.hex("#ff9ae6"), 1.6), {"toneMapped": false, "transparent": true, "opacity": 0.9, "side": 2})
		var ro := _obj(out, "socket_ring", RA.ring_geo(13, 15.5, 40), RA._node(g, 0, 0, 0, -PI / 2, 0, 0), ring, "socket", g["w"], false, false)
		ro["anim"] = "opacity = t < tPlant ? .5 + .4 sin(8t)^2 : .25"
		_obj(out, "socket_box", Geo.box(30, 0.6, 30), RA._node(g, 0, 0, 0), RA.graphite("#77777f"), "socket", g["w"])
	# ---- receiver 2 (makeReceiver h 30)
	if true:
		var g: Dictionary = G["recv"]
		_obj(out, "recv_base", Geo.box(14, 4, 14), RA._node(g, 0, 2, 0), stone, "recv", g["w"])
		_obj(out, "recv_post", Geo.cylinder(4.6, 5.4, RECV_H, 14), RA._node(g, 0, 4 + RECV_H / 2.0, 0), stone, "recv", g["w"])
		_obj(out, "recv_ring", Geo.torus(8, 1.5, 8, 28), RA._node(g, 0, 4 + RECV_H + 10, 0), stone, "recv", g["w"], true, false)
		_crystal(out, G, "recv", 4.6, "#ff5fd2", 1.0, false)
	# ---- the field curtain in front of receiver 2 (two posts, a lintel, the Field)
	if true:
		var g: Dictionary = G["curtain"]; var w: float = CURTAIN.w; var h: float = CURTAIN.h
		_obj(out, "curtain_postL", Geo.box(7, h + 6, 7), RA._node(g, -w / 2 - 3.5, (h + 6) / 2, 0), stone, "curtain", g["w"])
		_obj(out, "curtain_postR", Geo.box(7, h + 6, 7), RA._node(g, w / 2 + 3.5, (h + 6) / 2, 0), stone, "curtain", g["w"])
		_obj(out, "curtain_lintel", Geo.box(w + 16, 6, 9), RA._node(g, 0, h + 6, 0), stone, "curtain", g["w"])
		var fm := {"type": "ShaderMaterial", "side": 2, "transparent": true, "opacity": 1.0, "depthWrite": false, "blending": 2, "alphaTest": 0.0, "vertexColors": false,
			"toneMapped": false, "key": "obc", "shader": "rooma_field", "shader_src": "res://builders/act3/rooma_field.gdshader",
			"uniforms": {"uT": 0.0, "uOpen": 0.0, "uCol": C3.hex("#5ab4ff"), "uSize": [w, h], "uFlash": 0.0}}
		var fo := _obj(out, "curtain_field", Geo.plane(w, h).translate(0, h / 2, 0), RA._node(g, 0, 0, 0), fm, "curtain", g["w"], false, false)
		fo["renderOrder"] = 2; fo["noAO"] = true; fo["anim"] = "Field.set(t, smooth(.2, .8, open), lit ? 0 : .2 pulse(t, [TB.plate], .2)); visible open < .999"

## Tripod.set(splay, yaw): local matrices (in the tripod group) of the three legs + three feet
static func tripod_set(splay: float, yaw: float = 0.0) -> Dictionary:
	var H := TRIPOD_H; var r := 1.6 + (TRIPOD_R - 1.6) * splay
	var legs := []; var feet := []
	for k in 3:
		var a := yaw + k * 2.0944
		var foot := [cos(a) * r, (1.0 - splay) * 4.0, sin(a) * r]
		var d := [foot[0], foot[1] - H, foot[2]]; var L := sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
		var q := RA.quat_unit([0.0, -1.0, 0.0], [d[0] / L, d[1] / L, d[2] / L])
		legs.append(M4.compose(0.0, H, 0.0, q, 1.0, L, 1.0))
		feet.append(M4.translation(foot[0], foot[1], foot[2]))
	return {"legs": legs, "feet": feet}

## the 一 stroke bridge (world/props.js: voxelizeHanzi(一, cells 96) -> InkStroke {voxel, depth round(20 / vox), seed 5, dryBrush .45}),
## group at (CHASM.x0 - 20, A.top - heightWorld + 1.5, 410) at build; room B moves it (z 500, y + dy, rotation.z tilt, scale.z 1.4).
## Instances: translation per voxel column cell; inst_col = [aP, aE, aS] (the ink shader reads them: u_ink); setProgress(0, p) = u_ink_prog.
static func _build_yi(out: Array) -> void:
	var vx := Hz.voxelize(Hz.load_hanzi("一"), 96)
	var minx: int = vx.bounds.minx; var miny: int = vx.bounds.miny
	var vox := (CHASM_X1 - CHASM_X0 + 40.0) / float(vx.bounds.maxx - minx + 1)
	var depth := int(round(20.0 / vox)); var dry := 0.45
	var rnd := Rng.new(5)
	var cols := []
	for v in vx.voxels:
		var streak := sin(float(v.param) * 37.0 + float(v.stroke) * 3.1) * 0.5 + 0.5
		if float(v.edge) <= 1.5 and rnd.next() < dry * (0.4 + 0.6 * streak) * (0.4 + 0.6 * float(v.param)): continue
		var e := minf(float(v.param), 1.0 - float(v.param))
		var d := maxi(2, int(round(depth * minf(1.0, sqrt(minf(1.0, (float(v.edge) - 0.5) / 3.5))) * (0.45 + 0.55 * minf(1.0, e * 5.0)))))
		cols.append([v, d])
	var xf := PackedFloat32Array(); var ic := PackedFloat32Array()
	for c in cols:
		var v = c[0]; var d: int = c[1]
		for z in d:
			xf.append_array(PackedFloat32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, (v.gx - minx + 0.5) * vox, (v.gy - miny + 0.5) * vox, (z - d / 2.0 + 0.5) * vox, 1]))
			ic.append(float(v.param)); ic.append(float(v.edge)); ic.append(float(v.stroke))
	var hh := float(vx.bounds.maxy - miny + 1) * vox
	var m := RA.std_mat("#ffffff", 0.4, 0.2, 0xe9e3d6, true); m["key"] = "inkstroke|act3paint|k8|csTag"; m["ud"] = {"noPaint": true, "csTag": true}   # (verse2_r5 setup: csTagObject(P.yiBridge): keeps its colour under the colour script)
	var o := {"id": "v2yi", "oracle": -1, "kind": "inst", "geo": Geo.box(vox, vox, vox), "inst_xf": xf, "inst_col": ic, "matrix": M4.translation(CHASM_X0 - 20.0, MESA_TOP - hh + 1.5, 410.0),
		"mat": m, "cast": true, "recv": true, "t_on": T0, "pivot": "world", "hidden": true,
		"yi": {"vox": vox, "depth": depth, "heightWorld": hh, "n": xf.size() / 16},
		"anim": "room B: position (x, y0 + 12.35, 500), rotation.z -0.1113, scale.z 1.4; uProg[0] = bridgeAt(t) (u_ink_prog), uCol = clamp01((t - 105.85) / .9) * 1.05 (u_ink_col)"}
	o["local"] = o["matrix"]
	out.append(o)
