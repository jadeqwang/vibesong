extends SceneTree
## (db fxp) Headless check of builders/act3/db_fx_bhv.gd (the firefly crowd): builds group dbfx, runs the module, prints the Kuramoto
## order parameter sync(t) (0 random .. 1 in phase) per half-beat-ish step, for the normal and the --db_notrip variant, + setup time.
##   flock /tmp/vibesong-gpu.lock godot --headless --path bakeoff/godot_native -s tools/dbfx_test.gd
const NW = preload("res://builders/native_world.gd")
const B = preload("res://builders/act3/act3_bhv.gd")
const SS = preload("res://addons/playthru/behaviour/scene_state.gd")
func _init():
	var objs = NW.objects(["dbfx"])
	print("[dbfx_test] objects: ", objs.map(func(o): return o["id"]))
	var lines := {}
	for nt in ["0", "1"]:
		var ctx = B.make_ctx(objs, {}, {"world": "", "headless": true, "db_notrip": nt})
		var t0 = Time.get_ticks_msec()
		var m = load("res://builders/act3/db_fx_bhv.gd").new(); m.setup(ctx)
		print("[dbfx_test] notrip %s: setup %d ms, n %d" % [nt, Time.get_ticks_msec() - t0, m.n])
		var S = SS.new(); var row := []
		var t := 110.5
		while t < 119.03:
			S.clear(t); m.update(t, S)
			row.append("%.2f:%.2f/%.2f" % [t, m.sync(t), m.last.get("mean_bri", 0.0)])
			t += 0.25
		lines[nt] = row
		var f := FileAccess.open(ProjectSettings.globalize_path("res://out/db_fxp/sync_notrip%s.json" % nt), FileAccess.WRITE)
		if f == null: DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://out/db_fxp")); f = FileAccess.open(ProjectSettings.globalize_path("res://out/db_fxp/sync_notrip%s.json" % nt), FileAccess.WRITE)
		var ser := []
		var tt := 110.45
		while tt < 119.04: ser.append([snappedf(tt, 0.001), snappedf(m.sync(tt), 0.001)]); tt += 1.0 / 30.0
		f.store_string(JSON.stringify(ser)); f.close()
	for nt in lines: print("[dbfx_test] notrip ", nt, " t:sync/bri ", " ".join(lines[nt]))
	quit()
