extends RefCounted
## Act-3 world module "v2fx" (unit FX, engine/checkpoints/native_verse2_fx.md): the hero-coupled FX props of act3 verse 2
## (verse2_r5.js frame(), 94.2333-107.15) that neither roomb_w / room2 (unit W) nor dropfx_w already build. All hidden at rest;
## builders/act3/v2_fx_bhv.gd poses them. REUSED from dropfx_w (the same engine objects): dropfx_beam_seg* (R.beams[0]),
## dropfx_glow0-7 (R.glows), dropfx_cap (PB.cap: Charlie's thrown cap in Room 2), dropfx_ff_* (PB.bugs.firefly).
##   v2fx_cglow_recv          receiver 2's Crystal.glow sprite (#ff5fd2 x2.5, glowTex, additive)
##   v2fx_cap2                the spare cap (X.cap2 = capGeo(0.52), PB.cap material) - only without a live smooth Charlie
##                            (with him: a copy of his own glTF cap, placed directly by the behaviour)
##   v2fx_lb_<part>           Q.ladybug (creatures ladybug, s VOXEL * 0.6): the cap rider
##   v2fx_bt_<part>           PB.bugs.beetle (s VOXEL * 0.5): rolls in circles in the gear housing
##   v2fx_mo_<part>           PB.bugs.moth (s VOXEL * 0.8): drawn to the beam, bonks twice
##   v2fx_glitch              PB.glitch: the missing-texture checker streak on the cypress around the firefly (tree geometry, own shader)
## Canonical data (tools/v2fx_data.py from bakeoff/drop_oracle/fx_v2/fx.json): data/v2fx/rigs.json (bug rigs: parts, rest offsets,
## voxel meshes + materials), data/v2fx/glitch_tree.json (the cypress avenue[1] geometry + matrixWorld); glow texture + capGeo from
## data/dropfx/. Matrices in engine units. Same object-record contract as act3_world.gd; t_on 94.204.

const Geo = preload("res://addons/playthru/world/geo.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const DFX = preload("res://builders/act3/dropfx_w.gd")

const GROUPS := ["v2fx"]
const T0 := 94.204
const DATA := "res://data/v2fx/"
const DATA_VERSION := 2   # bump when data/v2fx changes (the native-world cache hashes this file, not the data)
const BUGS := {"lb": "ladybug", "bt": "beetle", "mo": "moth"}

static func build(group: String) -> Array:
	var out := []
	if group != "v2fx": push_error("unknown group " + group); return out
	var I := M4.identity()
	# the glow texture is registered by dropfx_w (DFX.GLOW_TEX): build that group's texture here too in case only v2fx is built
	var im := Image.load_from_file(ProjectSettings.globalize_path("res://data/dropfx/glow.png"))
	preload("res://builders/act3/tex.gd").put(DFX.GLOW_TEX, im, {"mag": "linear", "mip": true, "wrap": "clamp"})
	_obj(out, "cglow_recv", Geo.plane(1, 1), I, DFX._sprite(C3.mul(C3.hex("#ff5fd2"), 2.5)), false)
	var cj = JSON.parse_string(FileAccess.get_file_as_string("res://data/dropfx/cap_geo.json"))
	_obj(out, "cap2", DFX._geo(cj["geo"]), I, DFX._hero_std(cj["mat"]), true)
	var rj = JSON.parse_string(FileAccess.get_file_as_string(DATA + "rigs.json"))
	for pre in BUGS:
		for p in rj[BUGS[pre]]["parts"]:
			if p["mesh"] == null: continue
			var M: Dictionary = p["mesh"]["mat"].duplicate()   # emissive baked x emissiveIntensity (ladybug spots: #fff08c x 0 = dark, not glowing)
			var ek := float(M.get("emissiveIntensity", 1.0)); M["emissive"] = C3.mul(M.get("emissive", [0, 0, 0]), ek); M["emissiveIntensity"] = 1.0
			var o := _obj(out, pre + "_" + str(p["name"]), DFX._geo(p["mesh"]["geo"]), I, DFX._hero_std(M), true)
			o["noAO"] = false
	# the glitch streak: PB.glitch (MeshBasicMaterial + onBeforeCompile checker, polygonOffset -2/-4, noAO) on the tree's geometry
	var tj = JSON.parse_string(FileAccess.get_file_as_string(DATA + "glitch_tree.json"))
	var gm := {"type": "ShaderMaterial", "side": 0, "transparent": false, "opacity": 1.0, "depthWrite": true, "blending": 1, "alphaTest": 0.0, "vertexColors": false,
		"toneMapped": false, "key": "obc", "shader": "v2fx_glitch", "shader_src": "res://builders/act3/v2fx_glitch.gdshader",
		"uniforms": {"uC": [0.0, 0.0, 0.0], "uR": 0.0, "uCell": 2.2}}
	var go := _obj(out, "glitch", DFX._geo(tj["geo"]), tj["m"], gm, false)
	go["noAO"] = true
	return out

static func _obj(out: Array, id: String, geo: Geo, m: Array, mat: Dictionary, cast: bool) -> Dictionary:
	var o := {"id": "v2fx_" + id, "oracle": -1, "oracle_drop": -1, "kind": "mesh", "geo": geo, "matrix": m, "mat": mat, "cast": cast, "recv": cast,
		"t_on": T0, "hidden": true, "dyn": true}
	if not cast: o["noAO"] = true
	out.append(o); return o
