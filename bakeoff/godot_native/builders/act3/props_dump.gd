extends SceneTree
## Headless dump of props_w groups straight from the builder (no cache; also builds PENDING_GROUPS, which build_world.gd can't):
##   godot --headless --path bakeoff/godot_native -s builders/act3/props_dump.gd -- --groups props_voidwall,props_bursts --dump out/geo/props_pending
const NW = preload("res://builders/native_world.gd")
const PW = preload("res://builders/act3/props_w.gd")
func _init():
	var A = {}; var a = OS.get_cmdline_user_args(); var i = 0
	while i < a.size():
		if a[i].begins_with("--"): A[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
		i += 1
	var groups = PW.GROUPS + PW.PENDING_GROUPS if A.get("groups", "all") == "all" else Array(A["groups"].split(","))
	var objs = []
	for g in groups:
		var t0 = Time.get_ticks_msec(); var o = PW.build(g); objs.append_array(o)
		print("[props_dump] %s: %d objects in %d ms" % [g, o.size(), Time.get_ticks_msec() - t0])
	if A.has("dump"):
		var p = ProjectSettings.globalize_path("res://" + A["dump"]); DirAccess.make_dir_recursive_absolute(p.get_base_dir()); NW.save_dump(objs, p)
		print("[props_dump] dump -> ", p)
	quit()
