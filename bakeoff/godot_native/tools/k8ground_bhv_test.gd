extends SceneTree
## State parity of builders/act3/k8ground_bhv.gd (k08b ground chunk visibility = pure function of the camera) vs the drop export:
## for every export frame, S.cam = the engine's rendered camera (frames.json 'final' cam) or, with --chain 1, whatever the native
## behaviour modules before k8ground_bhv write (act3_bhv.gd MODULES, e.g. drop_bhv's cameraA5); then each k8g_* chunk's
## visibility is compared with tracks.json v (mapped chunks, k8ground_oracle.json) / must be hidden (chunks not in the export:
## never visible in the window). Headless, no GPU:
##   godot --headless --path bakeoff/godot_native -s tools/k8ground_bhv_test.gd -- [--world ../drop_oracle/world] [--chain 1]
const NW = preload("res://builders/native_world.gd")
const B = preload("res://builders/act3/act3_bhv.gd")
const SS = preload("res://addons/playthru/behaviour/scene_state.gd")
func _init():
	var A = {}; var a = OS.get_cmdline_user_args(); var i = 0
	while i < a.size():
		if a[i].begins_with("--"): A[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
		i += 1
	var WD = ProjectSettings.globalize_path("res://").path_join(A.get("world", "../drop_oracle/world")).simplify_path()
	var chain = A.get("chain", "0") == "1"
	var objs = NW.objects(NW.all_groups() if chain else ["k8ground"])
	var man = JSON.parse_string(FileAccess.get_file_as_string(WD + "/manifest.json"))
	var tracks = JSON.parse_string(FileAccess.get_file_as_string(WD + "/tracks.json"))
	var F = JSON.parse_string(FileAccess.get_file_as_string(WD + "/frames.json"))
	var uuid_of = {}
	var omap = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://out/oracle_map_drop.json"))) if chain else null
	for o in objs:
		var k = int(o.get("oracle", -1))
		if omap != null and k >= 0: k = int(omap.get(str(k), -1))
		var kd = int(o.get("oracle_drop", -1))
		if k < 0 and kd >= 0 and kd < man["objs"].size() and man["objs"][kd]["uuid"] == o.get("oracle_uuid", ""): k = kd
		if k >= 0: uuid_of[str(o["id"])] = man["objs"][k]["uuid"]
	var ctx = B.make_ctx(objs, uuid_of, {"world": WD, "headless": true})
	var mods = B.modules() if chain else [load("res://builders/act3/k8ground_bhv.gd").new()]
	for m in mods: m.setup(ctx)
	var cams = {}
	for c in F["calls"]:
		for x in c["log"]:
			if x["k"] == "final": cams[snappedf(float(x["t"]), 0.0001)] = x["cam"]
	var times: Array = tracks["t"]
	var S = SS.new(); var nbad = 0; var ncmp = 0; var bad_frames = {}; var per_layer = {}; var camd = 0.0
	for fi in times.size():
		var t = float(times[fi])
		var ec = cams.get(snappedf(t, 0.0001), null)
		S.clear(t)
		if chain:
			for m in mods: m.update(t, S)
			if ec != null and S.cam.has("p"):
				camd = maxf(camd, Vector3(S.cam["p"][0], S.cam["p"][1], S.cam["p"][2]).distance_to(Vector3(ec["p"][0], ec["p"][1], ec["p"][2])))
		else:
			S.cam = {"p": ec["p"]}; mods[0].update(t, S)
		for o in objs:
			var id = str(o["id"])
			if not id.begins_with("k8g_"): continue
			var exp = false
			if uuid_of.has(id):
				var v = tracks["objs"][uuid_of[id]].get("v", 1)
				exp = (int(v[fi]) if v is Array else int(v)) == 1
			var got = S.is_visible(id, true)
			ncmp += 1
			var L = o["k8"]["layer"]
			if not per_layer.has(L): per_layer[L] = [0, 0]
			per_layer[L][0] += 1
			if got != exp:
				nbad += 1; per_layer[L][1] += 1; bad_frames[fi] = bad_frames.get(fi, 0) + 1
				if fi == 0 and A.has("v"): print("  bad %s mapped=%s exp=%s got=%s k8=%s" % [id, uuid_of.has(id), exp, got, o["k8"]])
	print("[k8bhv] %s camera: %d frames, %d chunk states compared, %d mismatches; per layer [n, bad] %s; bad frames %s" % ["chain (S.cam from the modules)" if chain else "engine (frames.json)", times.size(), ncmp, nbad, per_layer, bad_frames])
	if chain: print("[k8bhv] max |S.cam.p - engine cam p| over frames: %.4f" % camd)
	S.clear(86.3); S.cam = {"p": [800.0, 60.0, -100.0]}
	for m in mods: if m.name() == "k8ground_bhv": m.update(86.3, S)
	var hid = 0
	for o in objs:
		if str(o["id"]).begins_with("k8g_") and not S.is_visible(str(o["id"]), true): hid += 1
	print("[k8bhv] t = 86.3: %d chunks hidden (all %d expected)" % [hid, ctx["objs"].keys().filter(func(k): return str(k).begins_with("k8g_")).size()])
	quit()
