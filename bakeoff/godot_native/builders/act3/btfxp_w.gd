extends RefCounted
## Act-3 world module "btfxp" (unit FXP, engine/checkpoints/native_battle_fxp.md): the battle's non-bug effect props 112.4-119.02
## (engine battle_fx.js makeBattleFX children + props.js P.petals + flood_wave.js rainbowTip; battle.js fxAt / frame(), r5 + RAP_V48
## 'face' + the k09 flood path). All hidden at rest; builders/act3/bt_fxp_bhv.gd poses them. Matrices in engine units.
##   btfxp_lring0-2   F.loopRings: the beetle's glitch rings (RingGeometry(1, 1.22, 64, 1), checkerTex([16, 1]) on three's planar ring
##                    UVs, double-sided, depthWrite false, polygonOffset -4)
##   btfxp_cap0-2     F.caps: Charlie's flat caps (engine capGeo; used only when the live smooth Charlie has no glTF cap: the behaviour
##   btfxp_boomer     F.boomer   otherwise flies copies of his own glTF cap)
##   btfxp_axle       F.axle: Jade's graphite stroke (CylinderGeometry(1.5, 2.1, 1, 8) translated -0.5: drawn top-down by scale.y)
##   btfxp_ring3      F.rings[3]: Max's run ring (torus, additive) [F.rings[0-2], the eh rings, reuse the stage's stfx_ring0-2]
##   btfxp_updraft    F.updraft: 60 additive streaks (BoxGeometry(.5, 7, .5) instances)
##   btfxp_wave       F.wave: the boss's glitch wave (PlaneGeometry(120, 34) on y 0..34, checkerTex([20, 34 / 6]), double-sided)
##   btfxp_wbits      F.waveBits: its 80 debris cubes (BoxGeometry(3), instance colours magenta / dark purple)
##   btfxp_shield     F.shield: Charlie's GUARD bubble (half SphereGeometry(1, 32, 16, 0, PI), additive)
##   btfxp_petals     P.petals: the flowers spilling on 开 (props.js Burst(320, geo BoxGeometry(3, 1.2, 3)), instance colours)
##   btfxp_tip        the k09 giant pencil's rainbow tip (rainbowTip(): 6-sided cone, vertex colours x 1.6, unlit)
## The checker floor and the eh rings are the stage's stfx_checker / stfx_ring0-2 (same engine objects): bt_fxp_bhv drives them from
## 112.4667. Canonical data: data/btfxp/static.json (tools/btfxp_data.py from bakeoff/drop_oracle/fxp_bt/fx.json).

const Geo = preload("res://addons/playthru/world/geo.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const DFX = preload("res://builders/act3/dropfx_w.gd")
const Mat = preload("res://builders/act3/mat.gd")

const GROUPS := ["btfxp"]
const T0 := 112.4
const DATA := "res://data/btfxp/"
const DATA_VERSION := 1   # bump when data/btfxp changes (the native-world cache hashes this file, not the data)
const CHECKER2_SH := "res://builders/act3/btfxp_checker.gdshader"
const MISS_A := "#b028c8"

static func build(group: String) -> Array:
	var out := []
	if group != "btfxp": push_error("unknown group " + group); return out
	var I := M4.identity()
	var st = JSON.parse_string(FileAccess.get_file_as_string(DATA + "static.json"))
	# ---- glitch rings (checker on the planar ring UVs; double-sided; polygon offset)
	for i in 3:
		var rm := {"type": "ShaderMaterial", "side": 2, "transparent": true, "opacity": 1.0, "depthWrite": false, "blending": 1, "alphaTest": 0.0, "vertexColors": false,
			"toneMapped": false, "key": "btfxp_checker", "shader": "btfxp_checker", "shader_src": CHECKER2_SH, "uniforms": {"u_opacity": 1.0, "uRep": [16.0, 1.0], "u_poff": 1.0}}
		_obj(out, "lring%d" % i, ring_geo(1.0, 1.22, 64, 1), I, rm, false)
	# ---- caps (engine capGeo, hero material: the r5 hero mask keeps their tan)
	var cg := DFX._geo(st["cap"]["geo"]); var cm := DFX._hero_std(st["cap"]["mat"])
	for i in 3: _obj(out, "cap%d" % i, cg, I, cm, true)
	_obj(out, "boomer", cg, I, cm, true)
	# ---- the axle (MeshStandard #3e3e45, rough .45, metal .35, noPaint)
	var am := Mat.std({"vertexColors": false, "roughness": 0.45, "metalness": 0.35, "noPaint": true, "color": C3.hex("#3e3e45")})
	_obj(out, "axle", Geo.cylinder(1.5, 2.1, 1.0, 8).translate(0, -0.5, 0), I, am, true)
	# ---- run ring (torus #7fe8ff x 3, additive)
	_obj(out, "ring3", Geo.torus(1.0, 0.035, 8, 72), I, DFX._basic(C3.mul(C3.hex("#7fe8ff"), 3.0), {"transparent": true, "opacity": 1.0, "blending": 2, "depthWrite": false, "toneMapped": false}), false)
	# ---- updraft streaks (instanced; additive #e8f6ff x 2.2, opacity .85)
	var uo := _obj(out, "updraft", Geo.box(0.5, 7.0, 0.5), I, DFX._basic(C3.mul(C3.hex("#e8f6ff"), 2.2), {"transparent": true, "opacity": 0.85, "blending": 2, "depthWrite": false, "toneMapped": false}), false)
	uo["kind"] = "inst"; uo["inst_xf"] = PackedFloat32Array(); uo["inst_col"] = PackedFloat32Array()
	# ---- the glitch wave (checker wall, double-sided, opacity animated)
	var wm := {"type": "ShaderMaterial", "side": 2, "transparent": true, "opacity": 0.85, "depthWrite": false, "blending": 1, "alphaTest": 0.0, "vertexColors": false,
		"toneMapped": false, "key": "btfxp_checker", "shader": "btfxp_checker", "shader_src": CHECKER2_SH, "uniforms": {"u_opacity": 0.85, "uRep": [20.0, 34.0 / 6.0], "u_poff": 0.0}}
	_obj(out, "wave", Geo.plane(120, 34).translate(0, 17, 0), I, wm, false)
	var bo := _obj(out, "wbits", Geo.box(3, 3, 3), I, DFX._basic([1.0, 1.0, 1.0], {"toneMapped": false}), false)
	bo["kind"] = "inst"; bo["inst_xf"] = PackedFloat32Array(); bo["inst_col"] = PackedFloat32Array()
	# ---- GUARD bubble (half sphere, additive #7fc4ff x 1.6)
	_obj(out, "shield", Geo.sphere(1.0, 32, 16, 0.0, PI), I, DFX._basic(C3.mul(C3.hex("#7fc4ff"), 1.6), {"transparent": true, "opacity": 0.35, "blending": 2, "depthWrite": false, "side": 2, "toneMapped": false}), false)
	# ---- petals (props.js Burst: MeshStandard white, rough .9, emissive #e8dcc6 x 0, noPaint; instance colours)
	var pm := Mat.std({"vertexColors": false, "roughness": 0.9, "metalness": 0.0, "noPaint": true, "color": [1.0, 1.0, 1.0]})
	var po := _obj(out, "petals", Geo.box(3.0, 1.2, 3.0), I, pm, true)
	po["kind"] = "inst"; po["inst_xf"] = PackedFloat32Array(); po["inst_col"] = PackedFloat32Array(); po["recv"] = true
	# ---- the k09 pencil's rainbow tip (engine geometry: vertex colours, MeshBasic colour 1.6, toneMapped false)
	if st.get("tip") != null:
		var tm := DFX._basic([1.6, 1.6, 1.6], {"toneMapped": false}); tm["vertexColors"] = true
		_obj(out, "tip", DFX._geo(st["tip"]["geo"]), I, tm, false)
	return out

## THREE.RingGeometry(inner, outer, thetaSegments, phiSegments): xy plane, normal +z, uv = (p / outer + 1) / 2
static func ring_geo(inner: float, outer: float, ts: int, ps: int) -> Geo:
	var g := Geo.new(); var pos := PackedFloat32Array(); var nrm := PackedFloat32Array(); var uv := PackedFloat32Array(); var idx := PackedInt32Array()
	var r := inner; var step := (outer - inner) / float(ps)
	for j in ps + 1:
		for i in ts + 1:
			var a := float(i) / float(ts) * TAU; var x := r * cos(a); var y := r * sin(a)
			pos.append_array([x, y, 0.0]); nrm.append_array([0.0, 0.0, 1.0]); uv.append_array([(x / outer + 1.0) / 2.0, (y / outer + 1.0) / 2.0])
		r += step
	for j in ps:
		var lvl := j * (ts + 1)
		for i in ts:
			var s := i + lvl; var a := s; var b := s + ts + 1; var c := s + ts + 2; var d := s + 1
			idx.append_array([a, b, d, b, c, d])
	g.pos = pos; g.nrm = nrm; g.uv = uv; g.idx = idx; g.indexed = true
	return g

static func _obj(out: Array, id: String, geo: Geo, m: Array, mat: Dictionary, cast: bool) -> Dictionary:
	var o := {"id": "btfxp_" + id, "oracle": -1, "oracle_drop": -1, "kind": "mesh", "geo": geo, "matrix": m, "mat": mat, "cast": cast, "recv": cast,
		"t_on": T0, "hidden": true, "dyn": true}
	if not cast: o["noAO"] = true
	out.append(o); return o
