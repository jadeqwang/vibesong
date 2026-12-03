extends SceneTree
## (dropfx) State dump of builders/act3/drop_fx_bhv.gd for the parity check vs the engine dump (bakeoff/drop_oracle/fx_a2/fx.json):
## runs the module alone (fx_src engine: engine anchors + crystal centres + camera from data/dropfx/anchors_engine.json, hero states from
## world_a2/hero_tracks.json) at every fx.json sample time and writes the written state (visible / matrix / mat) to --out.
##   godot --headless --path bakeoff/godot_native -s tools/dropfx_test.gd -- [--out out/dropfx/state.json] [--src engine] [--step 1]
##   ../../.venv/bin/python tools/dropfx_diff.py out/dropfx/state.json
const NW = preload("res://builders/native_world.gd")
const B = preload("res://builders/act3/act3_bhv.gd")
const SS = preload("res://addons/playthru/behaviour/scene_state.gd")
func _init():
	var A = {}; var a = OS.get_cmdline_user_args(); var i = 0
	while i < a.size():
		if a[i].begins_with("--"): A[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
		i += 1
	var out = ProjectSettings.globalize_path("res://").path_join(A.get("out", "out/dropfx/state.json"))
	var WD = ProjectSettings.globalize_path("res://").path_join(A.get("world", "../drop_oracle/world_a2")).simplify_path()
	var objs = NW.objects(["dropfx"]) if A.get("build", "1") == "1" else []
	var ctx = B.make_ctx(objs, {}, {"world": WD, "headless": true, "fx_src": A.get("src", "engine")})
	var m = load("res://builders/act3/drop_fx_bhv.gd").new(); m.setup(ctx)
	var tab = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://data/dropfx/anchors_engine.json")))
	var S = SS.new(); var res = []; var step = int(A.get("step", "1"))
	var smp: Array = tab["samples"]
	for k in range(0, smp.size(), step):
		var t = float(smp[k]["t"])
		S.clear(t); m.update(t, S)
		res.append(S.to_dict(6))
	DirAccess.make_dir_recursive_absolute(out.get_base_dir())
	var f = FileAccess.open(out, FileAccess.WRITE); f.store_string(JSON.stringify({"samples": res})); f.close()
	print("[dropfx_test] %d samples -> %s" % [res.size(), out])
	quit()
