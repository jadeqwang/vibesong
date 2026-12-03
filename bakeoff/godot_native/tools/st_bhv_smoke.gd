extends SceneTree
## (st) headless check of st_bhv against the engine dump (bakeoff/drop_oracle/world_st/hero_tracks.json, tools/dump_st.mjs): at every dump
## time evaluates st_bhv alone and writes out/bhv/st_vsdump.json (S.cam p/q/fov/focus, the three spot light records, the books' group
## matrices + paint, hero_pos) for tools/st_vsdump.py.   godot --headless --path . -s tools/st_bhv_smoke.gd
const NW = preload("res://builders/native_world.gd")
const B = preload("res://builders/act3/act3_bhv.gd")
const SS = preload("res://addons/playthru/behaviour/scene_state.gd")
func _init():
	var objs = NW.objects(["st_books", "props_bursts"])
	var ctx = B.make_ctx(objs, {}, {"world": "", "headless": true})
	var sc = load("res://builders/act3/st_bhv.gd")
	if sc == null or not sc.can_instantiate(): print("[smoke] st_bhv failed to load"); quit(1); return
	var m = sc.new(); m.setup(ctx)
	var S = SS.new(); var t0 = Time.get_ticks_msec()
	var HT = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://../drop_oracle/world_st/hero_tracks.json")))
	var rows = []
	for t in HT["t"]:
		t = float(t); S.clear(t); m.update(t, S)
		if S.cam.is_empty(): rows.append(null); continue
		var L = {}
		for i in 3: L[str(i)] = S.glob["lights"][m.SPOT_IDS[i]] if S.glob.has("lights") else null
		var books = []
		for i in 6: books.append(m.book_at(i, t))
		var hp = {}
		for n in ["jade", "charlie", "max"]: hp[n] = m.hero_pos(n, t)
		rows.append({"t": t, "p": S.cam["p"], "q": S.cam["q"], "fov": S.cam["fov"], "focus": S.cam["focus"], "shot": S.cam["shot"], "lights": L, "books": books, "hp": hp,
			"burst_n": S.objs.get("burst_burst", {}).get("inst", {}).get("n", 0), "glob": S.glob})
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://out/bhv"))
	var f = FileAccess.open(ProjectSettings.globalize_path("res://out/bhv/st_vsdump.json"), FileAccess.WRITE); f.store_string(JSON.stringify(rows)); f.close()
	print("[smoke] st vsdump %d in %d ms" % [rows.size(), Time.get_ticks_msec() - t0]); quit()
