extends SceneTree
## walk_root.gd (native hero root paths) vs the engine's MO.tr[n].state(t) sampled by tools/eng_anchor.mjs (out/look/eng_anchor.json)
const WR = preload("res://builders/act3/walk_root.gd")
const Cue = preload("res://addons/playthru/behaviour/cue.gd")
func _init():
	var tj = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://../../analysis/timing.json")))
	var w = WR.new(Cue.Beats.from_doc(tj), ProjectSettings.globalize_path("res://../../engine/assets/mocap/mocapMix/mix_rig.json"))
	print(JSON.stringify(w.info()))
	var E = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://out/look/eng_anchor.json")))
	for n in ["jade", "charlie", "max"]:
		var eb := 0.0; var ev := 0.0; var tw := 0.0
		for s in E["samples"][n]:
			var t: float = s[0]
			var r = w.root(n, t); var b = w.base_xz(w.R[n], t)
			var d = maxf(absf(r[0] - s[1]), absf(r[1] - s[2]))
			if d > ev: ev = d; tw = t
			eb = maxf(eb, maxf(absf(b[0] - s[3]), absf(b[1] - s[4])))
		print(n, ": base max err ", eb, " u, view max err ", ev, " u at ", tw)
	quit()
