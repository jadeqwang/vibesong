extends SceneTree
## (v2) headless smoke test of v2_bhv (no export needed): evaluates the behaviour modules at a few verse-2 times and prints S.cam + counts.
##   godot --headless --path . -s tools/v2_bhv_smoke.gd -- [--t 94.5,96.2,101.5,104.0,106.0]
const NW = preload("res://builders/native_world.gd")
const B = preload("res://builders/act3/act3_bhv.gd")
const SS = preload("res://addons/playthru/behaviour/scene_state.gd")
func _init():
	var A = {}; var a = OS.get_cmdline_user_args(); var i = 0
	while i < a.size():
		if a[i].begins_with("--"): A[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
		i += 1
	var objs = NW.objects(NW.all_groups())
	var ctx = B.make_ctx(objs, {}, {"world": "", "headless": true})
	var mods = B.modules()
	for m in mods: m.setup(ctx)
	var S = SS.new(); var t0 = Time.get_ticks_msec()
	if A.has("vsdump"):   # every engine-dump time: S.cam -> out/bhv/v2_cam_vsdump.json (tools/v2_cam_vsdump.py)
		var HT = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://../drop_oracle/world_v2a/hero_tracks.json")))
		var rows = []
		for t in HT["t"]:
			S.clear(float(t))
			for m in mods: m.update(float(t), S)
			rows.append({"t": t, "p": S.cam["p"], "q": S.cam["q"], "fov": S.cam["fov"], "focus": S.cam["focus"]})
		var f = FileAccess.open(ProjectSettings.globalize_path("res://out/bhv/v2_cam_vsdump.json"), FileAccess.WRITE); f.store_string(JSON.stringify(rows)); f.close()
		print("[smoke] vsdump %d in %d ms" % [rows.size(), Time.get_ticks_msec() - t0]); quit(); return
	for ts in str(A.get("t", "94.5,96.2,97.5,99.5,100.85,101.5,102.2,103.0,104.0,104.75,106.0")).split(","):
		var t = float(ts); S.clear(t)
		for m in mods:
			m.update(t, S)
			if A.has("probe"): print("[probe] ", m.name(), " ", str(S.objs.get(A["probe"], {})).substr(0, 120))
		var nv = 0
		for k in S.objs: if S.objs[k].get("v", false): nv += 1
		print("[smoke] t %.3f cam p %s fov %s | %d objs, %d visible | glob %s" % [t, S.cam.get("p"), S.cam.get("fov"), S.objs.size(), nv, S.glob.has("k8")])
	print("[smoke] %d ms" % (Time.get_ticks_msec() - t0)); quit()
