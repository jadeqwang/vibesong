extends RefCounted
## Act-3 world module "dbfx" (unit FXP, DANCE BATTLE first pass, engine/checkpoints/native_battle_fxp.md "DANCE"): the FIREFLY CROWD in
## the amphitheatre seats. Two instanced camera-facing quads per firefly (builders/act3/db_fx_bhv.gd places them every frame):
##   dbfx_crowd_halo   soft glow (dropfx glowTex), additive gold, ~9 u
##   dbfx_crowd_core   hot centre (same texture, small, bright: blooms), additive
## Hidden at rest; the behaviour writes the instances (positions on the seat steps, brightness per firefly in the instance colour).

const Geo = preload("res://addons/playthru/world/geo.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const DFX = preload("res://builders/act3/dropfx_w.gd")
const Tex = preload("res://builders/act3/tex.gd")

const GROUPS := ["dbfx"]
const T0 := 110.45
const GLOW_TEX := "dbfx_glow"
const DATA_VERSION := 1

static func build(group: String) -> Array:
	var out := []
	if group != "dbfx": push_error("unknown group " + group); return out
	var im := Image.load_from_file(ProjectSettings.globalize_path("res://data/dropfx/glow.png"))
	Tex.put(GLOW_TEX, im, {"mag": "linear", "mip": true, "wrap": "clamp"})
	var quad := Geo.plane(1, 1)
	for k in ["halo", "core"]:
		var m := DFX._basic([1.0, 1.0, 1.0], {"map": GLOW_TEX, "transparent": true, "blending": 2, "depthWrite": false, "toneMapped": false, "side": 2})
		var o := {"id": "dbfx_crowd_" + k, "oracle": -1, "oracle_drop": -1, "kind": "inst", "geo": quad, "matrix": M4.identity(), "mat": m, "cast": false, "recv": false,
			"t_on": T0, "hidden": true, "dyn": true, "noAO": true, "inst_xf": PackedFloat32Array(), "inst_col": PackedFloat32Array()}
		out.append(o)
	return out
