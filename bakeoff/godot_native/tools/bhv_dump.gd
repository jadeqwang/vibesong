extends SceneTree
## Headless dump of the native act-3 scene behaviour (builders/act3/act3_bhv.gd), no GPU: evaluates every module at the oracle
## export's frame times (world/tracks.json t, 30 fps) and writes out/bhv/<tag>.json = {t: [...], frames: [PlaythruSceneState.to_dict
## keyed by oracle uuid where the object has one]}. Diff with tools/bhv_diff.py <tag>.
##   godot --headless --path bakeoff/godot_native -s tools/bhv_dump.gd -- [--tag x] [--world ../godot_look/world] [--sub 1] [--oracle_map out/oracle_map_drop.json]
##   --sub 1: also every motion-blur sub-frame (8 per frame, frames.json times) -> <tag>_sub.json (cameras, bursts)
const NW = preload("res://builders/native_world.gd")
const B = preload("res://builders/act3/act3_bhv.gd")
const SS = preload("res://addons/playthru/behaviour/scene_state.gd")
func _init():
	var A = {}; var a = OS.get_cmdline_user_args(); var i = 0
	while i < a.size():
		if a[i].begins_with("--"): A[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
		i += 1
	var WD = ProjectSettings.globalize_path("res://").path_join(A.get("world", "../godot_look/world")).simplify_path()
	var objs = NW.objects(NW.all_groups())
	var man = JSON.parse_string(FileAccess.get_file_as_string(WD + "/manifest.json"))
	var uuid_of = {}
	var omap = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join(A["oracle_map"]))) if A.has("oracle_map") else null   # (drop) another export's index space
	var nmap = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join(A["native_map"]))) if A.has("native_map") else null   # (a2)
	for o in objs:
		var k = int(o.get("oracle", -1))
		if omap != null and k >= 0: k = int(omap.get(str(k), -1))
		var kd = int(o.get("oracle_drop", -1))   # (drop) half-2 objects (k8ground / rooma) reference the drop export directly
		if k < 0 and kd >= 0 and kd < man["objs"].size() and str(man["objs"][kd]["uuid"]) == str(o.get("oracle_uuid", "")): k = kd
		if k < 0 and nmap != null and nmap.has(str(o["id"])) and str(man["objs"][int(nmap[str(o["id"])][0])]["uuid"]) == str(nmap[str(o["id"])][1]): k = int(nmap[str(o["id"])][0])   # (a2) --native_map
		if k >= 0: uuid_of[str(o["id"])] = man["objs"][k]["uuid"]
	var tracks = JSON.parse_string(FileAccess.get_file_as_string(WD + "/tracks.json"))
	var ctx = B.make_ctx(objs, uuid_of, {"world": WD, "headless": true, "drop_glob": A.get("drop_glob", "native")})
	var mods = B.modules()
	for m in mods: m.setup(ctx)
	print("[bhv_dump] modules: ", mods.map(func(m): return m.name()))
	var times: Array = tracks["t"]
	if A.get("sub", "0") == "1":
		var F = JSON.parse_string(FileAccess.get_file_as_string(WD + "/frames.json")); times = []
		for c in F["calls"]:
			for x in c["log"]:
				if x["k"] == "sub" and x["mode"] == "sub": times.append(float(x["t"]))
	var S = SS.new(); var frames = []; var t0 = Time.get_ticks_msec()
	var tmax := float(A.get("tmax", "1e9"))   # (a2) the drop export past 93.0 has no 3D frames
	for t in times:
		if float(t) > tmax: continue
		S.clear(float(t))
		for m in mods: m.update(float(t), S)
		var d = S.to_dict()
		var o2 = {}
		for k in d["objs"]: o2[uuid_of.get(k, k)] = d["objs"][k]
		d["objs"] = o2; frames.append(d)
	var cov = {}
	for m in mods: cov[m.name()] = m.covers().size()
	var out = ProjectSettings.globalize_path("res://out/bhv/%s%s.json" % [A.get("tag", "cur"), "_sub" if A.get("sub", "0") == "1" else ""])
	DirAccess.make_dir_recursive_absolute(out.get_base_dir())
	var f = FileAccess.open(out, FileAccess.WRITE); f.store_string(JSON.stringify({"t": times, "frames": frames, "coverage": cov, "id_of": _inv(uuid_of)})); f.close()
	print("[bhv_dump] %d frames in %d ms -> %s; coverage %s" % [times.size(), Time.get_ticks_msec() - t0, out, cov])
	quit()
func _inv(d: Dictionary) -> Dictionary:
	var r = {}
	for k in d: r[d[k]] = k
	return r
