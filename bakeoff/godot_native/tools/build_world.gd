extends SceneTree
## Headless native world build (+ optional parity dump), no GPU needed:
##   godot --headless --path bakeoff/godot_native -s tools/build_world.gd -- [--groups a,b|all] [--nocache] [--dump out/geo/x]
const NW = preload("res://builders/native_world.gd")
func _init():
	var A = {}; var a = OS.get_cmdline_user_args(); var i = 0
	while i < a.size():
		if a[i].begins_with("--"): A[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
		i += 1
	var groups = NW.all_groups() if A.get("groups", "all") == "all" else A["groups"].split(",")
	var t0 = Time.get_ticks_msec()
	var objs = NW.objects(Array(groups), not A.has("nocache"))
	print("[build_world] %d objects in %d ms " % [objs.size(), Time.get_ticks_msec() - t0])
	if A.has("dump"):
		var p = ProjectSettings.globalize_path("res://" + A["dump"]); DirAccess.make_dir_recursive_absolute(p.get_base_dir()); NW.save_dump(objs, p)
		print("[build_world] dump -> ", p)
	quit()
