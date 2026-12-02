extends SceneTree
## (k8) headless check of builders/act3/look_k8.gd against the drop oracle (bakeoff/drop_oracle/world: tracks.json glob incl. the
## extended k8 / fin8 snapshot + lights). Per frame k: the k8 block is evaluated at the LAST motion-blur sub-frame (its camera and time,
## where the oracle recorded it), everything else at the frame time with the frame's final-pass camera. Shot inputs = look_k8.shot_a1
## (A1, 86.385-86.833) with the target = the oracle sun target. Writes out/look_k8_test.json; diff: tools/look_k8_diff.py.
const LK = preload("res://builders/act3/look_k8.gd")
func _init() -> void:
	var WD := ProjectSettings.globalize_path("res://../drop_oracle/world").simplify_path()
	var tr = JSON.parse_string(FileAccess.get_file_as_string(WD + "/tracks.json"))
	var fr = JSON.parse_string(FileAccess.get_file_as_string(WD + "/frames.json"))
	var calls: Array = fr["calls"]
	var out := {"t": [], "glob": []}
	var kmax := int(OS.get_environment("KMAX")) if OS.get_environment("KMAX") != "" else 13
	for k in mini(kmax, tr["t"].size()):
		var t: float = tr["t"][k]
		var fin = null; var sub = null
		for c in calls:
			if absf(float(c["t"]) - t) < 1e-6:
				for e in c["log"]:
					if e["k"] == "final": fin = e
					if e["k"] == "sub" and e["mode"] == "sub": sub = e
		var tg: Array = tr["lights"][LK.LG.SUN_ID]["l"][k]["tg"]
		var g: Dictionary = LK.glob(t, fin["cam"], LK.shot_a1(t, fin["cam"]["p"], tg), {"final_t": t, "final_cam": fin["cam"]})
		var gs: Dictionary = LK.glob(float(sub["t"]), sub["cam"], LK.shot_a1(float(sub["t"]), sub["cam"]["p"], tg), {"final_t": t, "final_cam": fin["cam"]})
		g["k8"] = gs["k8"]; g["k8"]["cam"] = sub["cam"]
		if k == 0:   # the look_glob.gd dispatch (drop_bhv-style cam with focus + look + target) must give the same globals
			var sh: Dictionary = LK.shot_a1(t, fin["cam"]["p"], tg); var c2: Dictionary = fin["cam"].duplicate(); c2["focus"] = sh["focus"]; c2["target"] = tg
			var lo: Dictionary = sh["look"].duplicate(); lo["r5"] = sh["r5"]; c2["look"] = lo
			var g2: Dictionary = LK.LG.glob(t, c2, [], {"final_t": t, "final_cam": fin["cam"]})
			print("look_glob dispatch == look_k8.glob: ", JSON.stringify(g2["fin8"]) == JSON.stringify(g["fin8"]) and JSON.stringify(g2["lights"]) == JSON.stringify(g["lights"]) and JSON.stringify(g2["params"]) == JSON.stringify(g["params"]))
		out["t"].append(t); out["glob"].append(g)
	var f := FileAccess.open(ProjectSettings.globalize_path("res://out/look_k8_test.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(out, "", false, true)); f.close()
	print("look_k8_test: wrote ", out["t"].size(), " frames")
	quit()
