extends RefCounted
## Act-3 world module "dropfx" (unit FX, engine/checkpoints/native_drop_a2_fx.md): the hero-coupled FX props of act3.drop
## (drop_r5.js frame() 88.05-93.0) that rooma_w.gd does not build. All hidden at rest; builders/act3/drop_fx_bhv.gd poses them.
##   dropfx_beam_seg{0,1}_{core,glow}  R.beams[0] (props.js Beam radius 1.15, colour #ff5fd2 x6 core / x1.2 @ .35 additive glow,
##                                     glowR = 4 radius): segment k of the lens -> crystal -> receiver polyline
##   dropfx_glow{0..7}                 R.glows (THREE.Sprite, glowTex(), #ff9ae6 x2.2, additive): camera-facing quads (behaviour sets
##                                     compose(p, camera q, size))
##   dropfx_cglow_{strut,recv}         the two Room A Crystal.glow sprites (#ff5fd2 x2.5)
##   dropfx_cap / dropfx_canopy        PB.cap / Q.canopy (voxfig capGeo(0.52): Charlie's modelled r8e cap), hero material
##   dropfx_ff_<part>                  PB.bugs.firefly (creatures firefly, s 0.225): one mesh per rig part, posed by the behaviour
## Canonical data (tools/dropfx_data.py from the engine dump bakeoff/drop_oracle/fx_a2/fx.json): data/dropfx/glow.png (THE glow
## texture, byte-exact glowTex canvas), cap_geo.json, firefly_rig.json. Matrices in engine units (world = Godot * 44.375).
## Same object-record contract as act3_world.gd; t_on 86.385 (native_main hides them until a behaviour shows them).

const Geo = preload("res://addons/playthru/world/geo.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const Mat = preload("res://builders/act3/mat.gd")
const Tex = preload("res://builders/act3/tex.gd")

const GROUPS := ["dropfx"]
const T0 := 86.385
const DATA := "res://data/dropfx/"
const BEAM := {"radius": 1.15, "glow": 4.0, "color": "#ff5fd2", "intensity": 6.0}
const N_GLOW := 8
const GLOW_TEX := "dropfx_glow"

static func build(group: String) -> Array:
	var out := []
	if group != "dropfx": push_error("unknown group " + group); return out
	var I := M4.identity()
	# ---- the beam (two segments: lens -> crystal, crystal -> receiver)
	var bc := C3.hex(BEAM["color"])
	var core := _basic(C3.mul(bc, BEAM["intensity"]), {"toneMapped": false})
	var glow := _basic(C3.mul(bc, 1.2), {"transparent": true, "opacity": 0.35, "blending": 2, "depthWrite": false})
	for k in 2:
		_obj(out, "beam_seg%d_core" % k, Geo.cylinder(1, 1, 1, 10, 1, true), I, core, false)
		_obj(out, "beam_seg%d_glow" % k, Geo.cylinder(1, 1, 1, 14, 1, true), I, glow, false)
	# ---- glow sprites
	var im := Image.load_from_file(ProjectSettings.globalize_path(DATA + "glow.png"))
	Tex.put(GLOW_TEX, im, {"mag": "linear", "mip": true, "wrap": "clamp"})
	var quad := Geo.plane(1, 1)
	for k in N_GLOW: _obj(out, "glow%d" % k, quad, I, _sprite(C3.mul(C3.hex("#ff9ae6"), 2.2)), false)
	for w in ["strut", "recv"]: _obj(out, "cglow_" + w, quad, I, _sprite(C3.mul(C3.hex("#ff5fd2"), 2.5)), false)
	# ---- Charlie's cap: in his hand before the pop, and the canopy (same geometry + material)
	var cj = JSON.parse_string(FileAccess.get_file_as_string(DATA + "cap_geo.json"))
	var cg := _geo(cj["geo"])
	var cm := _hero_std(cj["mat"])
	_obj(out, "cap", cg, I, cm, true)
	_obj(out, "canopy", cg, I, cm, true)
	# ---- the firefly
	var fj = JSON.parse_string(FileAccess.get_file_as_string(DATA + "firefly_rig.json"))
	for p in fj["parts"]:
		if p["mesh"] == null: continue
		var o := _obj(out, "ff_" + str(p["name"]), _geo(p["mesh"]["geo"]), I, _hero_std(p["mesh"]["mat"]), true)
		o["noAO"] = false
	return out

static func _obj(out: Array, id: String, geo: Geo, m: Array, mat: Dictionary, cast: bool) -> Dictionary:
	var o := {"id": "dropfx_" + id, "oracle": -1, "oracle_drop": -1, "kind": "mesh", "geo": geo, "matrix": m, "mat": mat, "cast": cast, "recv": cast,
		"t_on": T0, "hidden": true, "dyn": true}
	if not cast: o["noAO"] = true
	out.append(o); return o

static func _basic(color: Array, o: Dictionary = {}) -> Dictionary:
	var m := Mat.basic({"color": color, "transparent": o.get("transparent", false), "opacity": o.get("opacity", 1.0), "side": o.get("side", 0), "blending": o.get("blending", 1)})
	m["toneMapped"] = o.get("toneMapped", true); m["depthWrite"] = o.get("depthWrite", true)
	if o.has("map"): m["map"] = o["map"]
	return m

## THREE.SpriteMaterial({map: glowTex(), color, AdditiveBlending, depthWrite false, toneMapped false, transparent})
static func _sprite(color: Array) -> Dictionary:
	return _basic(color, {"map": GLOW_TEX, "transparent": true, "blending": 2, "depthWrite": false, "toneMapped": false, "side": 2})

## MeshStandardMaterial + patchPaint({noPaint, hero}) as the export records it (key ...|act3paint|hero|k8|r5hero, k8kind 8)
static func _hero_std(M: Dictionary) -> Dictionary:
	var m := Mat.std({"vertexColors": bool(M.get("vertexColors", true)), "roughness": float(M["roughness"]), "metalness": float(M.get("metalness", 0.0)),
		"noPaint": true, "hero": true, "color": M.get("color", [1, 1, 1]), "emissive": M.get("emissive", [0, 0, 0]),
		"transparent": bool(M.get("transparent", false)), "opacity": float(M.get("opacity", 1.0)), "side": int(M.get("side", 0))})
	m["key"] = str(m["key"]) + "|r5hero"; m["emissiveIntensity"] = float(M.get("emissiveIntensity", 1.0))
	m["k8kind"] = 8; m["toneMapped"] = true; m["depthWrite"] = bool(M.get("depthWrite", true))
	return m

## engine BufferGeometry dump -> PlaythruGeo (int8-normalised normals -> floats; colours are linear floats already)
static func _geo(G: Dictionary) -> Geo:
	var g := Geo.new()
	g.pos = PackedFloat32Array(G["position"]["data"])
	if G.has("normal"):
		var n := PackedFloat32Array(G["normal"]["data"])
		if bool(G["normal"]["norm"]):
			for i in n.size(): n[i] = maxf(-1.0, n[i] / 127.0)
		g.nrm = n
	if G.has("color"): g.col = PackedFloat32Array(G["color"]["data"])
	if G.has("uv"): g.uv = PackedFloat32Array(G["uv"]["data"])
	if G.get("index") != null: g.idx = PackedInt32Array(G["index"]); g.indexed = true
	return g
