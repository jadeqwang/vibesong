extends RefCounted
## Act-3 world module "stfx" (unit FX, engine/checkpoints/native_stage_fx.md): the battle FX of the stage band shot, T1 and RAP_FACE
## (engine battle.js / battle_cast.js / battle_fx.js, r5 + RAP_V48 'face', 109.6 - 112.47). All hidden at rest; builders/act3/
## stage_fx_bhv.gd poses them.
##   stfx_<bk>_<part>      the five battle bugs (battle_cast.js: creatures makeBug(name, {s: CAST_S = VOXEL * 2, stance 'upright'}),
##                         bk = lb ladybug / bt beetle / mo moth / cp caterpillar / ff firefly): one voxel mesh per rigged part,
##                         creatures materials (patchPaint hero: the colour-script hero mask keeps their colours)
##   stfx_<bk>_<part>_g    the same mesh with the r5 GLITCH material (battle_cast checkerMat: unlit magenta / near-black cells of
##                         2 voxels in the part's local space): the behaviour shows it instead of the normal mesh on glitch frames
##   stfx_checker          battle_fx F.checker: the missing-texture checkerboard floor under the bug row (90 x 84, 7-unit cells)
##   stfx_cone0-2          the stage spotlights' volumetric cones (props.js P.spots[i].cone: open ConeGeometry(16, 170), apex at 0,
##                         additive, double-sided) - replace the export's cs:stage_cone_i (out/native_map_world_st_fx.json)
##   stfx_ring0-2          battle_fx F.rings[0-2]: Max's metronome rings on eh eh eh (T2, from 112.33)
##   stfx_pool0-2          their floor pools (CircleGeometry(15, 40), blended, flat) - replace cs:stage_pool_i
## Canonical data: data/stfx/rigs.json (tools/stfx_data.py from bakeoff/drop_oracle/fx_st/fx.json). Matrices in engine units.

const Geo = preload("res://addons/playthru/world/geo.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const DFX = preload("res://builders/act3/dropfx_w.gd")
const Mat = preload("res://builders/act3/mat.gd")

const GROUPS := ["stfx"]
const T0 := 109.6
const DATA := "res://data/stfx/"
const DATA_VERSION := 1   # bump when data/stfx changes (the native-world cache hashes this file, not the data)
const BK := {"lb": "ladybug", "bt": "beetle", "mo": "moth", "cp": "caterpillar", "ff": "firefly"}
const SPOT_COL := ["#fff2d8", "#ff4fb8", "#3fd8ff"]
const GLITCH_SH := "res://builders/act3/stfx_glitch.gdshader"
const CHECKER_SH := "res://builders/act3/stfx_checker.gdshader"

static func build(group: String) -> Array:
	var out := []
	if group != "stfx": push_error("unknown group " + group); return out
	var I := M4.identity()
	var rj = JSON.parse_string(FileAccess.get_file_as_string(DATA + "rigs.json"))
	for pre in BK:
		var R: Dictionary = rj[BK[pre]]
		var cell := float(R["s"]) * 2.0
		for p in R["parts"]:
			if p["mesh"] == null: continue
			var M: Dictionary = R["mats"][p["mesh"]["matKey"]].duplicate()
			var ek := float(M.get("emissiveIntensity", 1.0)); M["emissive"] = C3.mul(M.get("emissive", [0, 0, 0]), ek); M["emissiveIntensity"] = 1.0
			var g := DFX._geo(p["mesh"]["geo"])
			var o := _obj(out, pre + "_" + str(p["name"]), g, I, DFX._hero_std(M), true)
			o["noAO"] = false
			var gm := {"type": "ShaderMaterial", "side": 0, "transparent": false, "opacity": 1.0, "depthWrite": true, "blending": 1, "alphaTest": 0.0, "vertexColors": false,
				"toneMapped": false, "key": "stfx_glitch", "shader": "stfx_glitch", "shader_src": GLITCH_SH, "uniforms": {"uCell": cell}}
			_obj(out, pre + "_" + str(p["name"]) + "_g", g, I, gm, true)
	# battle_fx F.checker: PlaneGeometry(90, 84), map checkerTex([90 / 14, 84 / 14]) (2 x 2 px canvas: nearest, sRGB), transparent,
	# depthWrite false, polygonOffset -4, renderOrder 2, toneMapped false; rotation.x = -PI / 2 (set in the matrix by the behaviour)
	var cm := {"type": "ShaderMaterial", "side": 0, "transparent": true, "opacity": 1.0, "depthWrite": false, "blending": 1, "alphaTest": 0.0, "vertexColors": false,
		"toneMapped": false, "key": "stfx_checker", "shader": "stfx_checker", "shader_src": CHECKER_SH, "uniforms": {"u_opacity": 1.0, "uRep": [90.0 / 14.0, 84.0 / 14.0]}}
	var co := _obj(out, "checker", Geo.plane(90, 84), I, cm, false)
	co["noAO"] = true
	# the spots (props.js): cone MeshBasic additive double-sided depthWrite false (colour col * .8); pool MeshBasic blended (col ~ white .1)
	for i in 3:
		var cg := Geo.cone(16, 170, 32, 1, true).translate(0, -85, 0)
		var c := C3.hex(SPOT_COL[i])
		var cmat := DFX._basic(C3.mul(c, 0.8), {"transparent": true, "opacity": 0.0, "blending": 2, "depthWrite": false, "side": 2}); cmat["fxlook"] = true   # (st) LOOK: pair grade + split tone like rtScene objects (native_main fxlook)
		var pmat := DFX._basic(C3.lerp(c, [1.0, 1.0, 1.0], 0.1), {"transparent": true, "opacity": 0.0, "depthWrite": false}); pmat["fxlook"] = true   # (st)
		_obj(out, "cone%d" % i, cg, I, cmat, false)
		_obj(out, "pool%d" % i, Geo.circle(15, 40), I, pmat, false)
	# battle_fx F.rings[0-2]: Max's metronome rings on eh eh eh (TorusGeometry(1, .035, 8, 72), #7fe8ff x 3, additive, depthWrite false)
	for i in 3:
		_obj(out, "ring%d" % i, Geo.torus(1.0, 0.035, 8, 72), I, DFX._basic(C3.mul(C3.hex("#7fe8ff"), 3.0), {"transparent": true, "opacity": 1.0, "blending": 2, "depthWrite": false, "toneMapped": false}), false)
	return out

static func _obj(out: Array, id: String, geo: Geo, m: Array, mat: Dictionary, cast: bool) -> Dictionary:
	var o := {"id": "stfx_" + id, "oracle": -1, "oracle_drop": -1, "kind": "mesh", "geo": geo, "matrix": m, "mat": mat, "cast": cast, "recv": cast,
		"t_on": T0, "hidden": true, "dyn": true}
	if not cast: o["noAO"] = true
	out.append(o); return o
