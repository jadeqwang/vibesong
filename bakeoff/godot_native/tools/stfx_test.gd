extends SceneTree
## (stfx) State dump of builders/act3/stage_fx_bhv.gd for the parity check vs the engine dump (bakeoff/drop_oracle/fx_st/fx.json):
## runs the module alone at every 120 Hz sample time 109.6-112.45 and writes the written state (visible / matrix / mat) + the bug
## states (module.last) to --out.
##   godot --headless --path bakeoff/godot_native -s tools/stfx_test.gd -- [--out out/st_fx/state.json] [--from 109.6 --to 112.45 --rate 120]
##   ../../.venv/bin/python tools/stfx_diff.py out/st_fx/state.json
const NW = preload("res://builders/native_world.gd")
const B = preload("res://builders/act3/act3_bhv.gd")
const SS = preload("res://addons/playthru/behaviour/scene_state.gd")
func _init():
	var A = {}; var a = OS.get_cmdline_user_args(); var i = 0
	while i < a.size():
		if a[i].begins_with("--"): A[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
		i += 1
	var out = ProjectSettings.globalize_path("res://").path_join(A.get("out", "out/st_fx/state.json"))
	var objs = NW.objects(["stfx"]) if A.get("build", "1") == "1" else []
	var ctx = B.make_ctx(objs, {}, {"world": "", "headless": true, "fx_src": "engine"})
	var m = load("res://builders/act3/stage_fx_bhv.gd").new(); m.setup(ctx)
	var S = SS.new(); var res = []
	var rate = float(A.get("rate", "120")); var n0 = int(ceil(float(A.get("from", "109.6")) * rate - 1e-6)); var n1 = int(floor(float(A.get("to", "112.45")) * rate + 1e-6))
	for n in range(n0, n1 + 1):
		var t = n / rate
		S.clear(t); m.update(t, S)
		var d = S.to_dict(7); d["bugs"] = m.last.duplicate(true); res.append(d)
	DirAccess.make_dir_recursive_absolute(out.get_base_dir())
	var f = FileAccess.open(out, FileAccess.WRITE); f.store_string(JSON.stringify({"samples": res})); f.close()
	print("[stfx_test] %d samples -> %s" % [res.size(), out])
	quit()
