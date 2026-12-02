extends SceneTree
## headless check of builders/act3/look_glob.gd against the oracle (bakeoff/godot_look/world/tracks.json glob + lights).
## cam = frames.json calls[k] 'final' record (the pass at the frame time t); target = the oracle sun target (tests the formulas),
## and a second run with the target derived (no target passed); focus = (x, 20, 0) with x backed out of the oracle params.focus
## (root nearest the target x). Writes out/look_glob_test.json; diff with tools/look_glob_diff.py.
const LG = preload("res://builders/act3/look_glob.gd")
func _init() -> void:
	var WD := ProjectSettings.globalize_path("res://../godot_look/world").simplify_path()
	var tr = JSON.parse_string(FileAccess.get_file_as_string(WD + "/tracks.json"))
	var fr = JSON.parse_string(FileAccess.get_file_as_string(WD + "/frames.json"))
	var calls: Array = fr["calls"]
	var out := {"t": [], "glob": [], "glob_derived": []}
	for k in tr["t"].size():
		var t: float = tr["t"][k]
		var rec = null
		for c in calls:
			if absf(float(c["t"]) - t) < 1e-6:
				for e in c["log"]:
					if e["k"] == "final": rec = e
		var cam: Dictionary = rec["cam"]
		var tg: Array = tr["lights"][LG.SUN_ID]["l"][k]["tg"]
		var F: float = tr["glob"][k]["params"]["focus"]; var p: Array = cam["p"]
		var rr: float = F * F - (p[1] - 20.0) * (p[1] - 20.0) - p[2] * p[2]
		var s := sqrt(maxf(rr, 0.0)); var x1: float = p[0] - s; var x2: float = p[0] + s
		var fx := x1 if absf(x1 - tg[0]) < absf(x2 - tg[0]) else x2
		out["t"].append(t)
		out["glob"].append(LG.glob(t, cam, [fx, 20.0, 0.0], {"target": tg, "fps": 30.0}))
		out["glob_derived"].append(LG.glob(t, cam, [fx, 20.0, 0.0], {"fps": 30.0}))
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://out"))
	var f := FileAccess.open(ProjectSettings.globalize_path("res://out/look_glob_test.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(out, "", false, true)); f.close()
	print("look_glob_test: wrote ", out["t"].size(), " frames")
	quit()
