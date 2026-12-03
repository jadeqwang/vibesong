extends SceneTree
## (db) the DANCE BATTLE cameras per frame for OVL's projections / CAST / FXB framing: evaluates db_bhv headless at t = 107.1333 + s / 30 for
## s100-s356 and writes out/db/cams.json {aspect, W, H, units "engine", frames: [{s, t, shot, pos, quat [x,y,z,w], basis [right, up, back]
## (columns of the camera's world rotation, three.js convention: the camera looks down -back), fov (vertical deg), near, far, target, focus}]}.
## Project a world point P: v = (P - pos) in camera axes (x = dot(right), y = dot(up), z = dot(back)); ndc = (x / (-z * tan(fov/2) * aspect),
## y / (-z * tan(fov/2))); pixel = ((ndc.x + 1) / 2 * W, (1 - ndc.y) / 2 * H).     godot --headless --path . -s tools/db_cams.gd
const B = preload("res://builders/act3/act3_bhv.gd")
const SS = preload("res://addons/playthru/behaviour/scene_state.gd")
func _init():
	var ctx = B.make_ctx([], {}, {"world": "", "headless": true})
	var m = load("res://builders/act3/db_bhv.gd").new(); m.setup(ctx)
	var S = SS.new(); var rows = []
	for s in range(100, 357):
		var t := 107.1333333333 + s / 30.0
		S.clear(t); m.update(t, S)
		var q: Array = S.cam["q"]; var Q := Quaternion(q[0], q[1], q[2], q[3]); var Bs := Basis(Q)
		rows.append({"s": s, "t": snappedf(t, 1e-6), "shot": S.cam["shot"], "pos": S.cam["p"], "quat": q, "basis": [[Bs.x.x, Bs.x.y, Bs.x.z], [Bs.y.x, Bs.y.y, Bs.y.z], [Bs.z.x, Bs.z.y, Bs.z.z]],
			"fov": S.cam["fov"], "near": S.cam["near"], "far": S.cam["far"], "target": S.cam["target"], "focus": S.cam["focus"]})
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://out/db"))
	var f = FileAccess.open(ProjectSettings.globalize_path("res://out/db/cams.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify({"aspect": 960.0 / 540.0, "W": 960, "H": 540, "units": "engine (MESA_B top y = 10; 1 m = 44.375 u)", "frames": rows})); f.close()
	print("[db_cams] %d frames" % rows.size()); quit()
