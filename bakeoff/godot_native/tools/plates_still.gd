extends SceneTree
## Native HUD-shatter plate overlay stills + state check (builders/act3/plates_ui.gd).
##   godot --path . --position 7680,2160 -s tools/plates_still.gd -- --out <dir> --frames 0,6,12
##     -> <dir>/p%04d.png (premultiplied rgb + coverage, same format as the oracle world/ui/u%04d.png) for frame k (t = 81.4 + k/30)
##   godot --headless --path . -s tools/plates_still.gd -- --state <out.json>
##     -> per-frame tile matrices (three.js column-major 16) + opacity/crack/visible for frames 0..30, for tools/plates_diff.py
const PU = preload("res://builders/act3/plates_ui.gd")
var A := {}
var pu
var ks: Array = []
var step := -1
var out := ""

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	for i in range(0, args.size() - 1, 2): A[args[i].trim_prefix("--")] = args[i + 1]
	pu = PU.new()
	if A.has("state"):
		var S = pu.make_shatter(); var imp := preload("res://addons/playthru/behaviour/cue.gd").snap(PU.IMPACT, 30.0); var fr := []
		for k in 31:
			var t := roundf(81.4 * 30.0 + k) / 30.0
			var st: Dictionary = S.state(t - imp); var m := []
			for x in st["xf"]:
				var c := cos(float(x[2])); var s := sin(float(x[2]))
				m.append_array([c * x[3], s * x[3], 0, 0, -s * x[4], c * x[4], 0, 0, 0, 0, 1, 0, x[0], x[1], 0, 1])
			fr.append({"k": k, "t": t, "visible": st["visible"], "uOpacity": st["opacity"], "uCrack": st["crack"], "edge": [st["edge"].x, st["edge"].y], "m": m})
		var f := FileAccess.open(A["state"], FileAccess.WRITE); f.store_string(JSON.stringify({"frames": fr})); f.close()
		print("[plates] state dumped"); quit(); return
	out = A.get("out", "res://out/plates"); DirAccess.make_dir_recursive_absolute(out)
	for x in A.get("frames", "0").split(","): ks.append(int(x))
	pu.build(root, A.get("data", "res://data/turn_plates"))

func _process(_dt: float) -> bool:
	if step >= 0 and step < ks.size():
		pu.texture().get_image().save_png(out.path_join("p%04d.png" % int(ks[step])))
	step += 1
	if step >= ks.size(): print("[plates] done ", ks.size()); return true
	var t := roundf(81.4 * 30.0 + int(ks[step])) / 30.0
	pu.apply(t)
	return false
