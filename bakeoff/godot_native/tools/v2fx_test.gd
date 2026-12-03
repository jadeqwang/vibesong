extends SceneTree
## (v2fx) State dump of builders/act3/v2_fx_bhv.gd for the parity check vs the engine dump (bakeoff/drop_oracle/fx_v2/fx.json):
## runs the module alone (fx_src engine: engine anchors / room points / camera from data/v2fx/anchors_engine.json) at every sample time
## and writes the written state (visible / matrix / mat) + the crosshair state to --out.
##   godot --headless --path bakeoff/godot_native -s tools/v2fx_test.gd -- [--out out/v2fx/state.json] [--src engine] [--step 1]
##   ../../.venv/bin/python tools/v2fx_diff.py out/v2fx/state.json
const NW = preload("res://builders/native_world.gd")
const B = preload("res://builders/act3/act3_bhv.gd")
const SS = preload("res://addons/playthru/behaviour/scene_state.gd")
func _init():
	var A = {}; var a = OS.get_cmdline_user_args(); var i = 0
	while i < a.size():
		if a[i].begins_with("--"): A[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
		i += 1
	var out = ProjectSettings.globalize_path("res://").path_join(A.get("out", "out/v2fx/state.json"))
	var objs = NW.objects(["v2fx"]) if A.get("build", "1") == "1" else []
	var ctx = B.make_ctx(objs, {}, {"world": "", "headless": true, "fx_src": A.get("src", "engine"), "v2fx_gems": true, "v2fx_cross_clamp": {}})
	var m = load("res://builders/act3/v2_fx_bhv.gd").new(); m.setup(ctx)
	var tab = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://data/v2fx/anchors_engine.json")))
	var S = SS.new(); var res = []; var step = int(A.get("step", "1"))
	var smp: Array = tab["samples"]
	for k in range(0, smp.size(), step):
		var t = float(smp[k]["t"])
		S.clear(t); m.update(t, S)
		var d = S.to_dict(6); d["cross"] = m.cross_state().duplicate(); res.append(d)
	DirAccess.make_dir_recursive_absolute(out.get_base_dir())
	var f = FileAccess.open(out, FileAccess.WRITE); f.store_string(JSON.stringify({"samples": res})); f.close()
	print("[v2fx_test] %d samples -> %s" % [res.size(), out])
	quit()
