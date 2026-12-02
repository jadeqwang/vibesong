extends RefCounted
## act3.turn HUD/bar SHATTER plates (engine src/scenes/act3/turn_ui.js), native: the 2D build-bar layer cut into 10x9 tiles over
## the HUD band (y 0..HUD_H) and the top band (GH-27..GH), flying off from the 80.815 impact (snapped 80.8). Drawn after the
## post chain (final.gdshader u_ui), like the engine's make3D overlay. After the impact the bar is frozen (turn_ui.js update:
## tb = min(t, snap(IMP) - 0.5/fps)), so the plate is ONE canonical texture: the engine's own UI render target, read back raw
## by bakeoff/godot_look/tools/dump_turn_plates.mjs -> data/turn_plates/plate_rt.rgba (GL row order, sampled as GL uv).
## Generic part: playthru behaviour/shatter.gd (PlaythruShatter) + shatter_layer.gd (PlaythruShatterLayer).
##   var PU = preload(".../plates_ui.gd").new(); PU.build(svfinal, "res://data/turn_plates")
##   PU.apply(t_frame) -> true if anything may be drawn; PU.texture()

const Shatter = preload("res://addons/playthru/behaviour/shatter.gd")
const Layer = preload("res://addons/playthru/behaviour/shatter_layer.gd")
const Cue = preload("res://addons/playthru/behaviour/cue.gd")

const GW := 320.0
const GH := 180.0
const HUD_H := 36.0          # core/ui.js
const TW := 10.0
const TH := 9.0
const IMPACT := 80.815       # scenes/act3/common.js CUE.impact
const BANDS := [[0.0, HUD_H, 160.0, -6.0], [GH - 27.0, GH, 160.0, GH + 4.0]]   # [y0, y1, cx, cy]

var S: Shatter
var L: Layer
var imp := 0.0

func make_shatter() -> Shatter:
	return Shatter.new(GW, GH, Shatter.grid(GW, GH, BANDS, TW, TH), TW, TH)

func build(parent: Node, data_dir: String, out_size: Vector2i = Vector2i(960, 540)) -> void:
	imp = Cue.snap(IMPACT, 30.0)
	S = make_shatter()
	var meta = JSON.parse_string(FileAccess.get_file_as_string(data_dir.path_join("engine_shards.json")))["plate"]
	var w := int(meta["W"]); var h := int(meta["H"])
	var img := Image.create_from_data(w, h, false, Image.FORMAT_RGBA8, FileAccess.get_file_as_bytes(data_dir.path_join("plate_rt.rgba")))
	L = Layer.new(); L.name = "PLATES"; parent.add_child(L)
	L.setup(S, ImageTexture.create_from_image(img), out_size)

## pose at the output frame's time (the engine draws the overlay once per frame at the frame t)
func apply(t: float) -> bool:
	var st := L.apply(t - imp)
	return st["visible"] and t >= imp - 1e-6

func texture() -> Texture2D: return L.get_texture()
