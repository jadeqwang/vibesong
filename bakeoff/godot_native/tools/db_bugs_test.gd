extends SceneTree
## (db) Headless run of builders/act3/db_bugs_bhv.gd (DANCE BATTLE bugs, unit FXB) over s100-s356 (t = 107.1333 + s/30): checks it
## parses / runs, and writes the per-frame bug head anchors for OVL's rating pops + the bug states:
##   godot --headless --path bakeoff/godot_native -s tools/db_bugs_test.gd -- [--out out/db/bug_anchors.json] [--db_notrip 1]
## -> {variant, s0, s1, rating, solo, frames: {s: {bug: {a: [x, y, z] (anchor), p: [x, y, z] (feet), pose, glitch, trip}}}}
const B = preload("res://builders/act3/act3_bhv.gd")
const SS = preload("res://addons/playthru/behaviour/scene_state.gd")
func _init():
	var A = {}; var a = OS.get_cmdline_user_args(); var i = 0
	while i < a.size():
		if a[i].begins_with("--"): A[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
		i += 1
	var notrip = A.get("db_notrip", "0") == "1"
	var out = ProjectSettings.globalize_path("res://").path_join(A.get("out", "out/db/bug_anchors%s.json" % ("_notrip" if notrip else "")))
	var ctx = B.make_ctx([], {}, {"world": "", "headless": true, "db_notrip": "1" if notrip else "0"})
	var sc = load("res://builders/act3/db_bugs_bhv.gd")
	if sc == null or not sc.can_instantiate(): print("[db_bugs_test] module failed to load"); quit(1); return
	var m = sc.new(); m.setup(ctx)
	var S = SS.new(); var fr = {}; var t0 = Time.get_ticks_msec()
	for s in range(int(A.get("s0", "100")), int(A.get("s1", "356")) + 1):
		var t = 107.1333 + s / 30.0
		S.clear(t); m.update(t, S)
		var d = {}
		for b in m.last:
			var st: Dictionary = m.last[b]
			d[b] = {"a": S.glob["db_bug_anchors"][b], "p": [st["x"], st["y"], st["z"]], "pose": st["pose"], "glitch": st.get("glitch", 0.0), "trip": st.get("trip", 0.0)}
		fr[str(s)] = d
	DirAccess.make_dir_recursive_absolute(out.get_base_dir())
	var f = FileAccess.open(out, FileAccess.WRITE)
	f.store_string(JSON.stringify({"variant": "notrip" if notrip else "trip", "s0": 100, "s1": 356, "t_of_s": "107.1333 + s/30", "rating": m.RATING, "solo": m.SOLO, "frames": fr})); f.close()
	var tf = FileAccess.open(out.get_base_dir().path_join("bug_timing.json"), FileAccess.WRITE); tf.store_string(JSON.stringify(m.timing_table(), "  ")); tf.close()
	print("[db_bugs_test] %d frames, %d ms/frame -> %s" % [fr.size(), (Time.get_ticks_msec() - t0) / max(1, fr.size()), out])
	quit()
