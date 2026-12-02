extends RefCounted
## Act-3 world module "rooma": ROOM A of act3.drop (talos round 5, 86.385-94.204), port of engine/src/scenes/act3/drop_r5.js
## buildRoomA5() + the prebattle_props.js builders it calls (ensureR4: r4Stone / r4Graphite / r4GraphiteDark, box / cyl, makeAmp,
## makeReceiver, makeGate + Field, Crystal, Dashes, hatchOverlay; ensureR5: makeStub (eraser bite + lip + crumbs), makeStele,
## makePlate, makeSocket, makeStrut) + carved_slab.js makeCarvedFace (builders/act3/rooma_carve.gd). Layout: talos_plan.js RA5.
## Module contract: act3_world.gd. Oracle = bakeoff/drop_oracle/world (export 86.4-88.033) objs 2255-2308: each object carries
## "oracle": -1 (not in the first-half export) and "oracle_drop": <index in bakeoff/drop_oracle/world/manifest.json>.
##
## Objects are at their BUILD-TIME (rest) transforms: drop_r5.js frame() moves / shows them per frame (the coordinator's
## behaviour). Every object also carries "pivot" (the scene-graph node it hangs under, see pivots()) and "local" (its matrix
## relative to that pivot), so the behaviour can pose a pivot and get world = pivot_world(t) * local. "t_on": 86.385 = the
## objects exist from act3.drop on (native_main hides them in exports that lack them; k8ground convention, + oracle_uuid).
## Canonical engine textures (never redrawn): data/rooma/*.png = the export's canvas textures (stele text, pencil hatch) and
## the carved words' letter masks (engine canvas text raster, from bakeoff/drop_oracle/world_carve: tools/dump_carve.mjs).
## Verify: godot --headless --path . -s tools/build_world.gd -- --groups rooma,rooma_carve --dump out/geo/rooma
##         ../../.venv/bin/python tools/rooma_geodiff.py out/geo/rooma

const Geo = preload("res://addons/playthru/world/geo.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const Shape = preload("res://addons/playthru/world/shape.gd")
const Earcut = preload("res://builders/act3/detail_earcut.gd")
const Mat = preload("res://builders/act3/mat.gd")
const Tex = preload("res://builders/act3/tex.gd")
const Carve = preload("res://builders/act3/rooma_carve.gd")

const GROUPS := ["rooma", "rooma_carve"]
const T0 := 86.385
## uuids of the drop export's records (native_main uses oracle_drop only if the loaded export has this uuid there: k8ground convention)
const ORACLE_UUID := {2255: "bfa4ffb2-a374-4eb8-88e6-553d7f271118", 2256: "841a3ac0-aba2-4660-a9bc-9b39f8600a1c", 2257: "4549a11b-105b-47e4-8a90-41d610e0ae20", 2258: "63961857-2007-4c4d-8563-8033a28089bc", 2259: "f6dba360-33f6-4602-be36-64020d4f49b4", 2260: "47b31ae6-71d1-4d1c-a901-743dee1698a7", 2261: "3cabbb19-20ca-472d-a8ab-0f31eec5e677", 2262: "1cb5b11c-ec2a-49c9-b2a1-d85413c5b9fe", 2263: "dfe81072-c339-4621-836c-0cbacec770a5", 2264: "165dae97-e613-469b-ab4c-0c14baae779c", 2265: "8a222bc0-e8ed-424d-bd07-433ba70260a4", 2266: "df17917b-86a4-4fec-bebc-90edc0db8046", 2267: "aeb5bb1e-16e5-4251-b8b7-19983360566b", 2268: "522eaa74-f598-4ef8-b692-14ef609ca908", 2269: "c04a3445-c682-474a-8706-a6e72c355e80", 2270: "947aaf5a-f288-4563-b239-b952714404f7", 2271: "fc271e89-12c3-464c-aa1d-fca61f96f048", 2272: "6e5b2184-de5b-49f0-b910-f7f1c7757155", 2273: "7479bb9c-8312-42c4-962a-f23701eb3299", 2274: "2207441c-170b-4a31-8b77-aef561c67489", 2275: "f856753b-4cbb-4bbe-a768-43fe9740c8b8", 2276: "6194b00f-922d-48e1-9ca1-8b6586ab3cb2", 2277: "1d61737f-eb86-47c4-844d-859a836bde9a", 2278: "92f40b42-317e-43b4-8b8f-6b238fc264b5", 2279: "19fea2a2-b12a-4d8e-a9d1-15f993d0087a", 2280: "5207a489-9589-4950-b0bb-8f0f0e7d8812", 2281: "e81727b8-608e-4b03-a432-ed01d9c31526", 2282: "49f41f1d-fd60-4ee8-b76c-dc02005dcdf9", 2283: "d07d20dc-8e1f-48c1-b8d3-aa6e84f5349d", 2284: "86cb5dfb-85b4-4ef0-b525-a945259bafa1", 2285: "fe559739-bd0d-43e7-a51f-309c638fbed2", 2286: "77e3ef36-d7ef-4531-b46f-754c14b46d3e", 2287: "7e671b56-a4fa-4767-98da-3da4ca74c7d1", 2288: "919053bb-68b5-40c0-ba0e-576b1546c9eb", 2289: "3077a20b-2f7b-461a-98ae-ffdc1c922aca", 2290: "a7aaab3a-7536-4e0c-9fb3-15c8f9ea462f", 2291: "801b2a87-6fe5-4e69-ae22-045473ea8454", 2292: "89080c65-6625-4c7b-8016-959b4528f53b", 2293: "d8215dcd-b035-4268-96f8-232562bfe003", 2294: "8ab989f1-6813-40e3-9464-bc890832685f", 2295: "63398e06-880f-4879-8db4-794c2de4fa31", 2296: "bb537223-ad39-4647-bf3f-4da6a1aba021", 2297: "ec3ce8bf-d1ed-4887-afbd-db600228c91a", 2298: "bf7cce41-733f-4a94-835a-6fa0606bf61c", 2299: "6fea07fc-f056-4eab-af68-e5d74b5f1e19", 2300: "2039ceb6-7f4c-4e66-bee6-6eeaeab08423", 2301: "e79b52c2-85b2-4add-a924-93279e409dd6", 2302: "30821b4e-db76-4a32-82d0-75fc18170856", 2303: "390af5ae-713d-4ead-a581-a2185fc110c3", 2304: "9c09bacc-035b-470f-a510-5d3211db6ce5", 2305: "49248697-9685-4b79-9329-9bf04511ac66", 2306: "d8a66f3c-a9a2-4453-8b33-407f74d7c675", 2307: "2b4ab1a2-bb44-4000-90f7-9129527edcbc", 2308: "a421cebc-0bb9-4b92-89f8-4b39f082db6a"}

# ---------------------------------------------------------------- talos_plan.js RA5 + drop_r5.js constants
const AMP := [670.0, 18.0]; const AMP_Y := 16.0
const STUB := {"x0": 740.0, "x1": 820.0, "z0": 24.0, "z1": 76.0, "bite": {"x": 780.0, "z": 96.0, "r": 36.0}}
const BASE := [812.0, 250.0]; const BY := 10.0; const FOOT := [800.0, 72.0]; const HINGE := [812.0, 252.0]
const LAND := [806.0, 64.0]; const LY := 10.0
const SOCKET := [750.0, 316.0]; const PLATE := [784.0, 316.0]; const RECV_H := 26.0
const GATE := [770.0, 362.0]
const WALL := {"c": [683.0, 262.0], "dir": [1.0, 0.0], "len": 126.0, "top": 92.0, "thick": 18.0}
const STELE := [830.0, -56.0]; const STELE_YAW := 0.12; const STELE_H := 38.0; const STELE_LEAN := 0.42
const STRUT := {"len": 42.0, "out": 30.0, "anchorY": 88.0}
const LEAF_W := 196.0; const LEAF_Z0 := -23.0
const CARVE_D := 3.0            # drop_r5 CARVE.d (the M1/M2 leaf split, still shapes the hidden leaf box)
const PLASTER_STONE := 0xf4efe6
const K8_KIND := {0xf4efe6: 1, 0xf7f2e8: 1, 0xd9ccb4: 2, 0xe6dcc8: 3, 0xe2d6c0: 4, 0xeee5d4: 5, 0xe9dcc6: 6, 0xece4d4: 7}

static func heading_to(a: Array, b: Array) -> float: return atan2(b[1] - a[1], b[0] - a[0])
static func L2(a: Array, b: Array) -> float: return sqrt((b[0] - a[0]) * (b[0] - a[0]) + (b[1] - a[1]) * (b[1] - a[1]))
static func LEN() -> float: return L2(BASE, LAND) - 3.0          # the plank reaches the lip when it lies down (183.097)
static func RISE_H() -> float: return 4.0 + RECV_H + 10.0 + 8.0      # the receiver starts this far down inside the mesa (48)

# ---------------------------------------------------------------- materials (oracle record format, see mat.gd)
static func _k8(m: Dictionary, plaster: int, no_paint: bool) -> Dictionary:
	m["k8kind"] = K8_KIND.get(plaster, 8) if not no_paint or K8_KIND.has(plaster) else 8
	m["toneMapped"] = true; m["depthWrite"] = true
	return m

## r4Stone(color, plaster): the world's triplanar marble + plaster tag
static func stone_mat(color: String = "#efe3cc", plaster: int = PLASTER_STONE) -> Dictionary:
	var m := Mat.std({"tri": {"tex": "marble", "scale": 0.02, "bump": 0.5, "roughVar": 0.25}, "color": C3.hex(color), "roughness": 0.7, "plaster": plaster})
	m["ud"] = {"plaster": plaster}; return _k8(m, plaster, false)

## MeshStandardMaterial + patchPaint (plaster default 0xe9e3d6)
static func std_mat(color: String, rough: float, metal: float = 0.0, plaster: int = 0xe9e3d6, no_paint: bool = false, extra: Dictionary = {}) -> Dictionary:
	var o := {"color": C3.hex(color), "roughness": rough, "metalness": metal, "plaster": plaster, "noPaint": no_paint}; o.merge(extra, true)
	var m := Mat.std(o)
	if extra.has("emissiveIntensity"): m["emissiveIntensity"] = extra["emissiveIntensity"]
	return _k8(m, plaster, no_paint)

static func graphite(hue: String = "#9a9aa2", plaster: int = 0x9a9aa2) -> Dictionary: return std_mat(hue, 0.36, 0.28, plaster)
static func graphite_dark(hue: String) -> Dictionary: return std_mat(hue, 0.34, 0.12, 0x6e6e78)

## MeshBasicMaterial (unlit, no paint)
static func basic_mat(color: Array, o: Dictionary = {}) -> Dictionary:
	var m := Mat.basic({"color": color, "transparent": o.get("transparent", false), "opacity": o.get("opacity", 1.0), "side": o.get("side", 0), "blending": o.get("blending", 1)})
	m["toneMapped"] = o.get("toneMapped", true); m["depthWrite"] = o.get("depthWrite", true)
	if o.has("map"): m["map"] = o["map"]
	if o.has("alphaMap"): m["alphaMap"] = o["alphaMap"]
	if o.has("polygonOffset"): m["polygonOffset"] = o["polygonOffset"]
	return m

static func _mul(c: Array, k: float) -> Array: return [c[0] * k, c[1] * k, c[2] * k]

# ---------------------------------------------------------------- canonical textures (data/rooma: the engine's own canvases)
static func _ctex(name: String, file: String, rec: Dictionary) -> String:
	var im := Image.load_from_file(ProjectSettings.globalize_path("res://data/rooma/" + file))
	Tex.put(name, im, rec); return name

# ---------------------------------------------------------------- tiny scene graph (three.js Object3D matrices)
## node: {w: world matrix}; child(parent, pos, euler, scale) -> world = parent.w * compose(pos, quat(euler XYZ), scale)
static func _node(parent, px: float, py: float, pz: float, rx: float = 0.0, ry: float = 0.0, rz: float = 0.0, s: Array = [1.0, 1.0, 1.0], q = null) -> Dictionary:
	var loc := M4.compose(px, py, pz, q if q != null else M4.quat_from_euler(rx, ry, rz), s[0], s[1], s[2])
	var w := loc if parent == null else M4.mul(parent["w"], loc)
	return {"w": w, "loc": loc, "name": "" if parent == null else parent.get("name", "")}

## Quaternion.setFromUnitVectors(a, b) (normalised)
static func quat_unit(a: Array, b: Array) -> Array:
	var r: float = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + 1.0
	var q: Array
	if r < 1e-8:
		r = 0.0
		if absf(a[0]) > absf(a[2]): q = [-a[1], a[0], 0.0, r]
		else: q = [0.0, -a[2], a[1], r]
	else:
		q = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0], r]
	var l := sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2] + q[3] * q[3])
	if l == 0.0: return [0.0, 0.0, 0.0, 1.0]
	return [q[0] / l, q[1] / l, q[2] / l, q[3] / l]

static func _inv_rigid(m: Array) -> Array:   # inverse of a rotation(+uniform scale)+translation matrix (pivot locals)
	var t := Transform3D(Basis(Vector3(m[0], m[1], m[2]), Vector3(m[4], m[5], m[6]), Vector3(m[8], m[9], m[10])), Vector3(m[12], m[13], m[14])).affine_inverse()
	var b := t.basis
	return [b.x.x, b.x.y, b.x.z, 0.0, b.y.x, b.y.y, b.y.z, 0.0, b.z.x, b.z.y, b.z.z, 0.0, t.origin.x, t.origin.y, t.origin.z, 1.0]

# ---------------------------------------------------------------- objects
static func _obj(out: Array, id: String, odrop: int, geo: Geo, node: Dictionary, mat: Dictionary, pivot: String, piv_w: Array, cast: bool = true, recv: bool = true, kind: String = "mesh") -> Dictionary:
	var o := {"id": "rooma_" + id, "oracle": -1, "oracle_drop": odrop, "kind": kind, "geo": geo, "matrix": node["w"], "mat": mat, "cast": cast, "recv": recv,
		"t_on": T0, "oracle_uuid": ORACLE_UUID.get(odrop, ""), "pivot": pivot, "local": M4.mul(_inv_rigid(piv_w), node["w"])}
	out.append(o); return o

## pivots: name -> {parent, rest world matrix, what drop_r5.js frame() does to it}. Documented in the checkpoint.
static func pivots() -> Dictionary:
	var P := _graph()
	var out := {}
	for k in P.keys():
		if k.begins_with("_"): continue
		out[k] = {"w": P[k]["w"], "parent": P[k].get("parent", ""), "anim": P[k].get("anim", "")}
	return out

## the Room A scene graph (rest state) shared by build() and pivots()
static func _graph() -> Dictionary:
	var G := {}
	G["world"] = {"w": M4.identity(), "parent": "", "anim": "static"}
	var amp_ry := -heading_to(AMP, SOCKET)
	G["wall"] = _node(null, WALL.c[0], 0.0, WALL.c[1], 0.0, atan2(-WALL.dir[1], WALL.dir[0]), 0.0); G["wall"]["parent"] = "world"; G["wall"]["anim"] = "static"
	G["amp"] = _node(null, AMP[0], AMP_Y, AMP[1], 0.0, amp_ry, 0.0); G["amp"]["parent"] = "world"; G["amp"]["anim"] = "static (lensglass colour, stripe emissive per frame)"
	G["stele"] = _node(null, STELE[0], 0.0, STELE[1], STELE_LEAN, STELE_YAW, 0.0); G["stele"]["parent"] = "world"; G["stele"]["anim"] = "static"
	G["plate"] = _node(null, PLATE[0], LY, PLATE[1]); G["plate"]["parent"] = "world"; G["plate"]["anim"] = "static (plate_slab y 1.5 / 0.6 held; edge colour)"
	G["socket"] = _node(null, SOCKET[0], LY, SOCKET[1]); G["socket"]["parent"] = "world"; G["socket"]["anim"] = "static (ring opacity breathes)"
	G["recv"] = _node(null, SOCKET[0], LY - RISE_H(), SOCKET[1]); G["recv"]["parent"] = "world"
	G["recv"]["anim"] = "position.y = LY - RISE_H + RISE_H * smooth(RISE_R, RISE_R + .24, t) + overshoot (rest = sunk, y -38)"
	G["recv_crystal"] = _node(G["recv"], 0.0, 4.0 + RECV_H + 10.0, 0.0); G["recv_crystal"]["parent"] = "recv"; G["recv_crystal"]["anim"] = "Crystal: gem spin y, emissive, aim (child recv_aim)"
	G["recv_aim"] = _node(G["recv_crystal"], 0.0, 0.0, 0.0); G["recv_aim"]["parent"] = "recv_crystal"; G["recv_aim"]["anim"] = "aim.rotation (0, yaw, pitch) order YZX"
	G["gate"] = _node(null, GATE[0], LY, GATE[1], 0.0, PI, 0.0); G["gate"]["parent"] = "world"; G["gate"]["anim"] = "static (lamps emissive, field uniforms)"
	# the slab: group at BASE facing the landing; pierG (一), leafPivot (丨), strut (丿) + its crystal
	var d := 9.0; var pivY := BY - d
	G["slab"] = _node(null, BASE[0], 0.0, BASE[1], 0.0, -heading_to(BASE, LAND), 0.0); G["slab"]["parent"] = "world"; G["slab"]["anim"] = "static"
	G["slab_pier"] = _node(G["slab"], 0.0, 0.0, 0.0); G["slab_pier"]["parent"] = "slab"; G["slab_pier"]["anim"] = "pierG.position.y = -(1 - max(0, e1)) * (LEN + 240); visible e1 >= 0 (SLASH[0] + .04)"
	G["slab_leaf"] = _node(G["slab"], d / 2.0 + 2.0, pivY, 0.0); G["slab_leaf"]["parent"] = "slab"
	G["slab_leaf"]["anim"] = "leafPivot.position.y = pivY - (1 - max(0, e2)) * (LEN + 240); rotation.z = -flat * fall; visible e2 >= 0"
	G["slab_strut"] = _node(G["slab_leaf"], -d / 2.0, STRUT.anchorY, LEAF_Z0 + LEAF_W); G["slab_strut"]["parent"] = "slab_leaf"
	G["slab_strut"]["anim"] = "strut.position.y = STRUT.anchorY - (1 - max(0, e3)) * (LEN + 240); visible e3 >= 0"
	G["strut_crystal"] = _node(G["slab_strut"], 0.0, -STRUT.len, STRUT.out); G["strut_crystal"]["parent"] = "slab_strut"; G["strut_crystal"]["anim"] = "crystal.rotation.z = flat * fall (rides the plank upright)"
	var r := 6.5; var cy := r * 0.8 + r * 1.25
	G["strut_aim"] = _node(G["strut_crystal"], 0.0, cy, 0.0); G["strut_aim"]["parent"] = "strut_crystal"; G["strut_aim"]["anim"] = "aim.rotation (0, yaw, pitch) order YZX (aimYaw wrongYaw 2.3 / pitch .45, then aimAt receiver)"
	G["strut_gem"] = _node(G["strut_crystal"], 0.0, cy, 0.0); G["strut_gem"]["parent"] = "strut_crystal"; G["strut_gem"]["anim"] = "gem.rotation.y = t * 1.6 * lit (scale.y 1.35 is in the object's local)"
	G["recv_gem"] = _node(G["recv_crystal"], 0.0, 0.0, 0.0); G["recv_gem"]["parent"] = "recv_crystal"; G["recv_gem"]["anim"] = "gem.rotation.y = t * 1.6 * lit"
	for k in G.keys(): G[k]["name"] = k
	return G

static func build(group: String) -> Array:
	var out := []
	match group:
		"rooma": _build_props(out)
		"rooma_carve": _build_carve(out)
		_: push_error("unknown group " + group)
	return out

static func _build_props(out: Array) -> void:
	var G := _graph()
	var W0: Array = M4.identity()
	var stone := stone_mat("#efe3cc")
	# ---- conduit dashes (R.dashes[3], Dashes(260, {color '#ff8fe0', size 1.2})): the A1 state set by frame(): conduit_xf(0, 0.6)
	if true:
		var size := 1.2
		var m := basic_mat(C3.hex("#5a4a55"), {"transparent": true, "opacity": 0.95, "toneMapped": false})
		var o := _obj(out, "conduit", 2255, Geo.box(size, size * 0.6, size * 0.6), {"w": W0}, m, "world", W0, false, false, "inst")
		o["inst_xf"] = conduit_xf(0.0, 0.6); o["cast"] = false
		o["anim"] = "Dashes.set([[cp0, cp1, 1]], {gap 4, phase recvLit > 0 ? t * 40 : 0, scale recvLit > 0 ? 1 : 0.6}); colour #5a4a55 x1 / #ff9ae6 x2.2 (rooma_w.conduit_xf)"
	# ---- the wall (2256-2263)
	if true:
		var g: Dictionary = G["wall"]; var top: float = WALL.top; var th: float = WALL.thick; var q: float = WALL.len / 120.0
		_obj(out, "wall_body", 2256, Geo.box(WALL.len, top + 214.0, th), _node(g, 0.0, (top - 214.0) / 2.0, 0.0), stone, "wall", g["w"])
		var k := 2257
		for c in [[-46, 22, 12], [-22, 26, 20], [6, 30, 8], [32, 24, 16], [50, 18, 7]]:
			_obj(out, "wall_cren%d" % (k - 2257), k, Geo.box(c[1] * q, c[2], th + 2.0), _node(g, c[0] * q, top + c[2] / 2.0, 0.0), stone, "wall", g["w"]); k += 1
		for c in [[-42, 30, 8], [22, 38, 6]]:
			_obj(out, "wall_ledge%d" % (k - 2262), k, Geo.box(c[1] * q, c[2], th + 6.0), _node(g, c[0] * q, top - 40.0 - c[2], 0.0), stone, "wall", g["w"]); k += 1
	# ---- the amp (makeAmp, 2264-2270) + plinth (2271)
	if true:
		var g: Dictionary = G["amp"]
		var dark := std_mat("#2b2a30", 0.6, 0.0, 0xe9e3d6, true)
		var grille := std_mat("#6b5a4a", 0.9, 0.0, 0xe9e3d6, true)
		var brass := std_mat("#d6a950", 0.25, 0.85, 0xe9e3d6, true)
		var orange := std_mat("#ff8a2a", 0.5, 0.0, 0xe9e3d6, true, {"emissive": C3.hex("#ff6a00"), "emissiveIntensity": 0.0})
		_obj(out, "amp_base", 2264, Geo.box(22, 16, 20), _node(g, 0, 8, 0), stone, "amp", g["w"])
		_obj(out, "amp_cab", 2265, Geo.box(18, 15, 16), _node(g, 0, 23.5, 0), dark, "amp", g["w"])
		_obj(out, "amp_grille", 2266, Geo.box(0.6, 11, 12), _node(g, 9.1, 23.5, 0), grille, "amp", g["w"])
		var so := _obj(out, "amp_stripe", 2267, Geo.box(0.8, 1.6, 16.4), _node(g, 9.2, 30, 0), orange, "amp", g["w"]); so["anim"] = "emissiveIntensity = t >= LZ.plug ? 1.4 + 2.5 * pulse(t, LZ_HITS, .12) : 0"
		_obj(out, "amp_lens", 2268, Geo.cylinder(3.2, 4.4, 6, 16), _node(g, 12.5, 23.5, 0, 0, 0, PI / 2), brass, "amp", g["w"])
		var lg := _obj(out, "amp_lensglass", 2269, Geo.circle(3, 20), _node(g, 15.6, 23.5, 0, 0, PI / 2, 0), basic_mat(_mul(C3.hex("#ff5fd2"), 0.25), {"toneMapped": false}), "amp", g["w"])
		lg["anim"] = "colour #ff5fd2 x lensK(t) (A1 state x0.25)"
		_obj(out, "amp_knob", 2270, Geo.cylinder(0.9, 0.9, 1.4, 8), _node(g, -9.4, 26, 4, 0, 0, PI / 2), brass, "amp", g["w"])
		_obj(out, "plinth", 2271, Geo.box(26, AMP_Y, 24), _node(null, AMP[0], AMP_Y / 2.0, AMP[1], 0, -heading_to(AMP, SOCKET), 0), stone, "world", W0)
	# ---- the stub with the eraser bite, its lip, the crumb pile (makeStub, 2272-2274)
	_build_stub(out, stone)
	# ---- the stele (makeStele, 2275-2278)
	if true:
		var g: Dictionary = G["stele"]; var w := 24.0; var h := STELE_H; var d := 5.0
		_obj(out, "stele_body", 2275, Geo.box(w, h, d), _node(g, 0, h / 2.0, 0), stone, "stele", g["w"])
		_obj(out, "stele_break", 2276, Geo.box(w * 0.5, 9, d + 0.3), _node(g, -w * 0.24, h + 2.5, 0, 0, 0, 0.22), stone, "stele", g["w"])
		_obj(out, "stele_cap", 2277, Geo.box(w * 0.66, 11, d), _node(g, w * 0.95, 5.2, 7, 0.18, 0.55, 1.18), stone, "stele", g["w"])
		var tn := _ctex("rooma_stele_text", "stele_text.png", {"mag": "linear", "mip": true, "wrap": "clamp", "matrix": [1, 0, 0, 0, 1, 0, 0, 0, 1]})
		var tm := basic_mat([1.0, 1.0, 1.0], {"map": tn, "transparent": true, "depthWrite": false, "polygonOffset": [-2, -2]})
		_obj(out, "stele_text", 2278, Geo.plane(w * 0.94, w * 0.94 * 340.0 / 1024.0), _node(g, 0, h * 0.72, -d / 2.0 - 0.45, 0, PI, 0), tm, "stele", g["w"], false, false)
	# ---- the plate (makePlate, 2279-2284)
	if true:
		var g: Dictionary = G["plate"]
		var edge := basic_mat(C3.hex("#5a5048"), {"toneMapped": false})   # A1 state: edgeMat '#5a5048' x1 (held: '#ffe7a8' x3)
		_obj(out, "plate_base", 2279, Geo.box(34, 1.2, 34), _node(g, 0, 0.6, 0), stone, "plate", g["w"])
		var sl := _obj(out, "plate_slab", 2280, Geo.box(26, 3, 26), _node(g, 0, 1.5, 0), stone, "plate", g["w"]); sl["anim"] = "position.y = held ? 0.6 : 1.5"
		var k := 2281
		for e in [[0, 15.5, 31, 1.2], [0, -15.5, 31, 1.2], [15.5, 0, 1.2, 31], [-15.5, 0, 1.2, 31]]:
			var eo := _obj(out, "plate_edge%d" % (k - 2281), k, Geo.box(e[2], 0.8, e[3]), _node(g, e[0], 1.3, e[1]), edge, "plate", g["w"], false, false); k += 1
			eo["anim"] = "shared edgeMat colour: held ? #ffe7a8 x3 : #5a5048"
	# ---- the socket (makeSocket, 2285-2287)
	if true:
		var g: Dictionary = G["socket"]
		var ring := basic_mat(_mul(C3.hex("#ff9ae6"), 1.6), {"toneMapped": false, "transparent": true, "opacity": 0.9, "side": 2})
		var ro := _obj(out, "socket_ring", 2285, ring_geo(13, 15.5, 40), _node(g, 0, 0.45, 0, -PI / 2, 0, 0), ring, "socket", g["w"], false, false)
		ro["anim"] = "opacity = t < RISE_R ? .45 + .4 sin(8t)^2 : .3"
		_obj(out, "socket_box", 2286, Geo.box(30, 0.6, 30), _node(g, 0, 0, 0), graphite("#77777f"), "socket", g["w"])
		_obj(out, "socket_hole", 2287, Geo.circle(9.5, 28), _node(g, 0, 0.4, 0, -PI / 2, 0, 0), basic_mat(C3.hex("#0b0a10"), {"toneMapped": false}), "socket", g["w"], false, false)
	# ---- the receiver (makeReceiver h 26, sunk at LY - RISE_H; 2288-2292 + the crystal's pulse ring)
	if true:
		var g: Dictionary = G["recv"]
		_obj(out, "recv_base", 2288, Geo.box(14, 4, 14), _node(g, 0, 2, 0), stone, "recv", g["w"])
		_obj(out, "recv_post", 2289, Geo.cylinder(4.6, 5.4, RECV_H, 14), _node(g, 0, 4 + RECV_H / 2.0, 0), stone, "recv", g["w"])
		_obj(out, "recv_ring", 2290, Geo.torus(8, 1.5, 8, 28), _node(g, 0, 4 + RECV_H + 10, 0), stone, "recv", g["w"], true, false)
		_crystal(out, G, "recv", 4.6, "#ff5fd2", false, 1.0, 2291)
	# ---- the gate (makeGate w 46 h 84, rotated PI: the lamps face the bridge; 2293-2299)
	if true:
		var g: Dictionary = G["gate"]; var w := 46.0; var h := 84.0; var P := 10.0
		_obj(out, "gate_postL", 2293, Geo.box(P, h + 6, P + 2), _node(g, -w / 2 - P / 2, (h + 6) / 2, 0), stone, "gate", g["w"])
		_obj(out, "gate_postR", 2294, Geo.box(P, h + 6, P + 2), _node(g, w / 2 + P / 2, (h + 6) / 2, 0), stone, "gate", g["w"])
		_obj(out, "gate_lintel", 2295, Geo.box(w + 2 * P + 8, 10, P + 6), _node(g, 0, h + 11, 0), stone, "gate", g["w"])
		var k := 2296
		for kk in [-1, 0, 1]:
			var lm := std_mat("#3a3540", 0.2, 0.0, 0xe9e3d6, true, {"emissive": C3.hex("#ffd27a"), "emissiveIntensity": 0.0})
			var lo := _obj(out, "gate_lamp%d" % (kk + 1), k, Geo.sphere(3, 14, 10), _node(g, kk * 15, h + 11, P / 2 + 3.2), lm, "gate", g["w"], false, false); k += 1
			lo["anim"] = "emissiveIntensity = 4 * smooth(LAMPS[k], LAMPS[k] + .03, t) * flick"
		var fm := {"type": "ShaderMaterial", "side": 2, "transparent": true, "opacity": 1.0, "depthWrite": false, "blending": 2, "alphaTest": 0.0, "vertexColors": false,
			"toneMapped": false, "key": "obc", "shader": "rooma_field", "shader_src": "res://builders/act3/rooma_field.gdshader",
			"uniforms": {"uT": 0.0, "uOpen": 0.0, "uCol": C3.hex("#5ab4ff"), "uSize": [w, h], "uFlash": 0.0}}
		var fo := _obj(out, "gate_field", 2299, Geo.plane(w, h).translate(0, h / 2, 0), _node(g, 0, 0, 0), fm, "gate", g["w"], false, false)
		fo["renderOrder"] = 2; fo["anim"] = "Field.set(t, open = smooth(tGate - .3, tGate + .04, t), flash .6 * pulse(t, LAMPS, .1)); visible open < .999"
	# ---- the pads (2300, 2301): shown from SLASH[0] + .04 + RISE
	if true:
		var p1 := _obj(out, "pad", 2300, Geo.cylinder(28, 30, 3, 28), _node(null, FOOT[0], -1.5, FOOT[1]), graphite_dark("#3a3a42"), "world", W0)
		var p2 := _obj(out, "pad2", 2301, Geo.cylinder(22, 24, 3, 28), _node(null, HINGE[0], LY - 1.5, HINGE[1]), graphite_dark("#3a3a42"), "world", W0)
		for p in [p1, p2]: p["anim"] = "visible t >= SLASH[0] + .04 + RISE (86.83)"
	# ---- the one slab: pierG (一), leafPivot (丨: hidden leaf box + back hatch; the carved face = group rooma_carve), strut (丿) + crystal
	if true:
		var w := 46.0; var d := 9.0; var pivY := BY - d; var length := LEN()
		var mat := graphite_dark("#ff5a4e"); mat["key"] = str(mat["key"]) + "|csTag"; mat["ud"] = {"csTag": true}
		var pier := graphite_dark("#3a3a42")
		var gp: Dictionary = G["slab_pier"]
		_obj(out, "slab_pier", 2302, Geo.box(w + 10, 240, d + 30), _node(gp, 0, pivY - 120, 0), pier, "slab_pier", gp["w"])
		var bo := _obj(out, "slab_beam", 2303, Geo.box(w + 16, 8, 18), _node(gp, d / 2 + 2, pivY + 4, 0), mat, "slab_pier", gp["w"])
		bo["anim"] = "material = t >= RUN - .05 ? pier (rooma_slab_pier's) : slab (Jade's paint)"
		var gl: Dictionary = G["slab_leaf"]; var zc := LEAF_Z0 + LEAF_W / 2.0
		var lf := _obj(out, "slab_leaf", -1, Geo.box(d - CARVE_D, length, LEAF_W), _node(gl, -(d + CARVE_D) / 2.0, length / 2.0, zc), mat, "slab_leaf", gl["w"])
		lf["hidden"] = true; lf["anim"] = "S.leaf.visible = false (setup: the carved face is the leaf); kept for completeness"
		var hn := _ctex("rooma_hatch_%dx%d" % [int(LEAF_W), int(length)], "hatch.png", {"mag": "linear", "mip": true, "wrap": "repeat", "matrix": [LEAF_W / 60.0, 0, 0, 0, length / 60.0, 0, 0, 0, 1]})
		var on := Carve.outline_tex("FIXTURES", true)
		var hm := basic_mat([1.0, 1.0, 1.0], {"map": hn, "alphaMap": on, "transparent": true, "depthWrite": false, "polygonOffset": [-2, -2]})
		var ho := _obj(out, "slab_hatchback", 2304, Geo.plane(LEAF_W, length), _node(gl, -d - 0.06, length / 2.0, zc, 0, -PI / 2, 0), hm, "slab_leaf", gl["w"], false, false)
		ho["anim"] = "opacity = t >= SHOT[3] ? .2 : 1 (M4)"
		var gs: Dictionary = G["slab_strut"]; var dirv := [0.0, -STRUT.len, STRUT.out]
		var L := sqrt(dirv[0] * dirv[0] + dirv[1] * dirv[1] + dirv[2] * dirv[2])
		var dn := [dirv[0] / L, dirv[1] / L, dirv[2] / L]
		_obj(out, "strut_bar", 2305, Geo.box(5, L, 5).translate(0, L / 2.0, 0), _node(gs, 0, 0, 0, 0, 0, 0, [1, 1, 1], quat_unit([0.0, 1.0, 0.0], dn)), mat, "slab_strut", gs["w"])
		_crystal(out, G, "strut", 6.5, "#ff5fd2", true, 1.8, 2306)
	_build_dyn(out)

## later-shot props (not in the A1 / A1F export window; hidden until the behaviour shows them): Max's cable (ensureR4 R.cable, 14
## segments, pose with cable_xf), the cap-parachute strings (ensureR5 Q.strings, pose with string_xf), the v45_laser fx (buildFx45:
## 9 sound-wave rings + 14 hot cable segments). NOT ported: R.glows (THREE.Sprite + glowTex canvas: no export record, no sprite
## path in native_main), R.beams (Beam: props_w.gd's Beam port), Q.canopy / PB.cap (voxfig capGeo), the r10 heroes.
static func _build_dyn(out: Array) -> void:
	var I := M4.identity()
	var cm := std_mat("#1c1c22", 0.6, 0.0, 0xe9e3d6, true)
	for k in 14:
		var o := _obj(out, "cable%d" % k, -1, Geo.cylinder(0.45, 0.45, 1, 6), {"w": I}, cm, "world", I, true, false); o["hidden"] = true
		o["anim"] = "R.setCable(a, b, sag): matrix = cable_xf(a, b, sag)[k]; visible from LZ.plug (89.69) to 93.8"
	var sm := std_mat("#5a3a18", 0.7, 0.0, 0xe9e3d6, true)
	for k in 4:
		var o := _obj(out, "string%d" % k, -1, Geo.cylinder(0.32, 0.32, 1, 5).translate(0, 0.5, 0), {"w": I}, sm, "world", I, true, false); o["hidden"] = true
		o["anim"] = "Q.setString(k, a, b): matrix = string_xf(a, b) (canopy glide 88.3-88.86)"
	for k in 9:
		var rm := basic_mat(_mul(C3.hex("#ff6ad8"), 1.25), {"transparent": true, "opacity": 0.0, "blending": 2, "depthWrite": false, "toneMapped": false, "side": 2})
		var o := _obj(out, "fx45_ring%d" % k, -1, ring_geo(0.86, 1.0, 64), {"w": I}, rm, "world", I, false, false); o["hidden"] = true
		o["anim"] = "v45_laser sound-wave rings (drop_r5 frame: FX45.rings)"
	for k in 14:
		var hm := basic_mat(_mul(C3.hex("#ff7ae0"), 3.0), {"transparent": true, "opacity": 0.0, "blending": 2, "depthWrite": false, "toneMapped": false})
		var o := _obj(out, "fx45_hot%d" % k, -1, Geo.cylinder(0.8, 0.8, 1, 6), {"w": I}, hm, "world", I, false, false); o["hidden"] = true
		o["anim"] = "v45_laser hot cable overlay (FX45.hot, follows the cable segments)"

## R.setCable(a, b, sag): 14 segment matrices along a parabola-sagged line a -> b (world points [x, y, z])
static func cable_xf(a: Array, b: Array, sag: float = 14.0) -> Array:
	var n := 14; var out := []
	var P := func(u: float) -> Array: return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - sag * 4.0 * u * (1.0 - u), a[2] + (b[2] - a[2]) * u]
	for k in n:
		var p0: Array = P.call(float(k) / n); var p1: Array = P.call(float(k + 1) / n)
		var d := [p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]]; var L := sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
		out.append(M4.compose((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5, (p0[2] + p1[2]) * 0.5, quat_unit([0.0, 1.0, 0.0], [d[0] / L, d[1] / L, d[2] / L]), 1.0, L + 0.3, 1.0))
	return out

## Q.setString(k, a, b): position a, scale y = max(.1, |b - a|), oriented +y -> (b - a)
static func string_xf(a: Array, b: Array) -> Array:
	var d := [b[0] - a[0], b[1] - a[1], b[2] - a[2]]; var L := sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
	var q := quat_unit([0.0, 1.0, 0.0], [d[0] / L, d[1] / L, d[2] / L]) if L > 0.0 else [0.0, 0.0, 0.0, 1.0]
	return M4.compose(a[0], a[1], a[2], q, 1.0, maxf(0.1, L), 1.0)

static func _crystal(out: Array, G: Dictionary, who: String, r: float, color: String, mount: bool, fin: float, k: int) -> void:
	var gc: Dictionary = G[who + "_crystal"]; var cy := r * 0.8 + r * 1.25 if mount else 0.0
	if mount:
		_obj(out, who + "_cup", k, Geo.cylinder(r * 0.55, r * 0.9, r * 0.8, 8), _node(gc, 0, r * 0.4, 0), graphite("#55555c"), who + "_crystal", gc["w"]); k += 1
	var gm := std_mat("#eef3ff", 0.06, 0.15, 0xe9e3d6, true, {"emissive": C3.hex(color), "emissiveIntensity": 0.0, "transparent": true, "opacity": 0.92})
	var gg: Dictionary = G[who + "_gem"]
	var go := _obj(out, who + "_gem", k, Geo.octahedron(r, 0), _node(gg, 0, 0, 0, 0, 0, 0, [1.0, 1.35, 1.0]), gm, who + "_gem", gg["w"], true, false); k += 1
	go["anim"] = "Crystal.lit(k): emissiveIntensity 3.5 k emiK; gem.rotation.y = 1.6 t k"
	var ga: Dictionary = G[who + "_aim"]; var f := maxf(fin, 0.1)
	var fm := std_mat("#ffc24a", 0.3, 0.6, 0xe9e3d6, true, {"emissive": C3.hex("#ff9a20"), "emissiveIntensity": 0.35})
	var fg := Geo.cone(r * 0.32 * f, r * 1.5 * f, 6).rotate_z(-PI / 2).translate(r * (0.9 + 0.75 * fin), 0, 0)
	var fo := _obj(out, who + "_fin", k, fg, _node(ga, 0, 0, 0), fm, who + "_aim", ga["w"], true, false)
	fo["anim"] = "aim group rotation (0, yaw, pitch) YZX"
	# not exported (hidden in the export window): the sound-ring pulse (RingGeometry(.82, 1, 48), additive, size by scale)
	var rm := basic_mat(C3.hex(color), {"transparent": true, "opacity": 1.0, "blending": 2, "depthWrite": false, "toneMapped": false, "side": 2})
	var ro := _obj(out, who + "_pulse", -1, ring_geo(0.82, 1.0, 48), _node(gc, 0, cy, 0), rm, who + "_crystal", gc["w"], false, false)
	ro["hidden"] = true; ro["anim"] = "Crystal.pulse(age, axis, dur, size): scale r*size*(1.4+5u), opacity (1-u)^2, lookAt(centre + axis)"

## Dashes.set([[cp0, cp1, 1]], {gap 4, phase, scale}) for the Room A conduit -> instance matrices (Float32, column-major)
static func conduit_xf(phase: float, scale: float) -> PackedFloat32Array:
	var a := [SOCKET[0] + 6.0, LY + 0.6, SOCKET[1] + 4.0]; var b := [GATE[0] - 20.0, LY + 0.6, GATE[1] - 6.0]
	var gap := 4.0; var out := PackedFloat32Array()
	var d := [b[0] - a[0], b[1] - a[1], b[2] - a[2]]; var L := sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
	if L < 0.5: return out
	d = [d[0] / L, d[1] / L, d[2] / L]; var q := quat_unit([1.0, 0.0, 0.0], d)
	var s := fmod(fmod(phase, gap) + gap, gap)
	while s < L and out.size() / 16 < 260:
		out.append_array(PackedFloat32Array(M4.compose(a[0] + d[0] * s, a[1] + d[1] * s, a[2] + d[2] * s, q, scale, scale, scale))); s += gap
	return out

## RingGeometry(inner, outer, thetaSegments, phiSegments 1) (three r170 order)
static func ring_geo(ri: float, ro: float, ts: int, ps: int = 1) -> Geo:
	var g := Geo.new(); g.indexed = true
	var radius := ri; var step := (ro - ri) / ps
	for j in ps + 1:
		for i in ts + 1:
			var seg := float(i) / ts * TAU
			var x := radius * cos(seg); var y := radius * sin(seg)
			g.pos.append_array([x, y, 0.0]); g.nrm.append_array([0.0, 0.0, 1.0])
			g.uv.append_array([(x / ro + 1.0) / 2.0, (y / ro + 1.0) / 2.0])
		radius += step
	for j in ps:
		var th := j * (ts + 1)
		for i in ts:
			var a := i + th; var b := a + ts + 1; var c := a + ts + 2; var dd := a + 1
			g.idx.append_array([a, b, dd, b, c, dd])
	return g

## makeStub: ExtrudeGeometry of the bitten road outline (depth 222, rotateX PI/2, no uv), the smudge lip, the crumb pile
static func _build_stub(out: Array, stone: Dictionary) -> void:
	var x0: float = STUB.x0; var x1: float = STUB.x1; var z0: float = STUB.z0; var z1: float = STUB.z1; var bite: Dictionary = STUB.bite
	var sh := Shape.new(); sh.move_to(x0, z0); sh.line_to(x1, z0); sh.line_to(x1, z1)
	var dx := sqrt(maxf(0.0, bite.r * bite.r - (bite.z - z1) * (bite.z - z1)))
	var xa := minf(x1, bite.x + dx); var xb := maxf(x0, bite.x - dx)
	var a0 := atan2(z1 - bite.z, xa - bite.x); var a1 := atan2(z1 - bite.z, xb - bite.x)
	var da := a1 - a0 - (TAU if a1 > a0 else 0.0)
	var arc := []; var N := 30
	for i in N + 1:
		var a := a0 + da * i / N; arc.append([bite.x + cos(a) * bite.r, bite.z + sin(a) * bite.r])
	sh.line_to(xa, z1)
	for p in arc.slice(1): sh.line_to(p[0], p[1])
	sh.line_to(xb, z1); sh.line_to(x0, z1); sh.close_path()
	var geo := Earcut.extrude([sh], {"depth": 222.0})
	geo.rotate_x(PI / 2); geo.uv = PackedFloat32Array()
	var I := M4.identity()
	_obj(out, "stub", 2272, geo, {"w": I}, stone, "world", I)
	# the lip: a pale smudge band outward from the arc on the top face
	var smudge := std_mat("#e9e3d6", 0.92, 0.0, 0xe9e3d6, true)
	var lg := Geo.new(); lg.indexed = true
	for i in arc.size():
		var x: float = arc[i][0]; var z: float = arc[i][1]; var nx: float = (bite.x - x) / bite.r; var nz: float = (bite.z - z) / bite.r
		lg.pos.append_array([x, 0.12, z, x - nx * 7, 0.12, z - nz * 7])
		if i:
			var a := 2 * (i - 1); lg.idx.append_array([a, a + 2, a + 1, a + 1, a + 2, a + 3])
	lg.compute_vertex_normals()
	_obj(out, "stub_lip", 2273, lg, {"w": I}, smudge, "world", I, false, true)
	# the crumb pile: 110 instances, Park-Miller seed 19
	var crumb := std_mat("#d9a3a8", 0.9, 0.0, 0xe9e3d6, true)
	var sd := [19]
	var rnd := func() -> float:
		sd[0] = (sd[0] * 16807) % 2147483647; return float(sd[0]) / 2147483647.0
	var xf := PackedFloat32Array(); var N2 := 110
	for i in N2:
		var u: float = pow(rnd.call(), 1.4) * (1.0 if rnd.call() < 0.5 else -1.0)
		var a := a0 + da * (0.5 + 0.5 * u)
		var rr: float = bite.r + 2 + pow(rnd.call(), 0.8) * 12 * (1 if i < 95 else 3)
		var sc: float = 0.55 + rnd.call() * 0.9
		var x: float = bite.x + cos(a) * rr; var z: float = bite.z + sin(a) * rr
		var y: float = 0.6 * sc + (rnd.call() * 2.4 if rr < bite.r + 6 else 0.0)
		var ex: float = rnd.call(); var ey: float = rnd.call() * 3; var ez: float = rnd.call()
		xf.append_array(PackedFloat32Array(M4.compose(x, y, maxf(z0 + 2, z), M4.quat_from_euler(ex, ey, ez), sc, sc, sc)))
	var co := _obj(out, "stub_crumbs", 2274, Geo.box(2.2, 1.3, 1.7), {"w": I}, crumb, "world", I, true, true, "inst")
	co["inst_xf"] = xf

## the carved FIXTURES / FUNCTIONS faces on the leaf (setup(): group.rotation.y = PI/2 at (0, 0, zc) under leafPivot)
static func _build_carve(out: Array) -> void:
	var G := _graph(); var gl: Dictionary = G["slab_leaf"]; var zc := LEAF_Z0 + LEAF_W / 2.0
	var node := _node(gl, 0.0, 0.0, zc, 0.0, PI / 2, 0.0)
	for word in ["FIXTURES", "FUNCTIONS"]:
		var C: Dictionary = Carve.build(word, LEAF_W, LEN())
		var o := _obj(out, "carve_" + word.to_lower(), -1, C["geo"], node, C["mat"], "slab_leaf", gl["w"])
		o["carve"] = C["info"]
		o["anim"] = "visible: FIXTURES t < CUE.functions (89.95), FUNCTIONS after; carve uniforms per frame (setGlow, uCvBackK/KeyDir, uCvHatchK)"
		if C.has("floor_geo"):
			var f := _obj(out, "carve_" + word.to_lower() + "_floor", -1, C["floor_geo"], node, C["floor_mat"], "slab_leaf", gl["w"])
			f["anim"] = "rainbow floor: uGlow sweep / uGain (FUNCTIONS only)"
