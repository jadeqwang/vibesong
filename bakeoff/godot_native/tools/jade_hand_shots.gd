extends Node3D
# Close-up sheet renders of a PlaythruCharacter's hand-held props (unit JADE): for each song time and each prop, 4 cameras round the
# grip (palm side, back of hand, thumb side, pinky side) + one framing the whole figure. Window render (needs the GPU lock).
#   godot --position 7680,2160 --path bakeoff/godot_native res://tools/jade_hand_shots.tscn -- --cfg ABS/jade.json --t 86.5,86.8 --out ABS_DIR
const Char = preload("res://addons/playthru/character/character.gd")
var A = {}
var H = null
var HP = null
var cam: Camera3D
var jobs := []
var ji := 0
var wait := 0

func _ready() -> void:
	var a = OS.get_cmdline_user_args(); var i = 0
	while i < a.size():
		if a[i].begins_with("--"): A[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
		i += 1
	get_window().size = Vector2i(int(A.get("res", "640")), int(A.get("res", "640")))
	var env = WorldEnvironment.new(); var e = Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.72, 0.72, 0.7)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color(0.55, 0.55, 0.58); e.ambient_light_energy = 0.8
	env.environment = e; add_child(env)
	var sun = DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 30, 0); sun.light_energy = 1.4; sun.shadow_enabled = true; add_child(sun)
	var fill = DirectionalLight3D.new(); fill.rotation_degrees = Vector3(-20, -150, 0); fill.light_energy = 0.5; add_child(fill)
	cam = Camera3D.new(); cam.fov = float(A.get("fov", "30")); cam.near = 0.01; add_child(cam); cam.current = true
	H = Char.new(); add_child(H); H.load_config(A["cfg"])
	for L in H.layers:
		if L.has_method("qa_frame"): HP = L
	DirAccess.make_dir_recursive_absolute(A["out"])
	for ts in A.get("t", "86.5").split(","):
		for P in HP.props:
			for v in ["palm", "back", "thumb", "pinky"]: jobs.append([float(ts), P, v])
		jobs.append([float(ts), null, "body"])

func _process(_dt: float) -> void:
	if ji >= jobs.size(): get_tree().quit(); return
	var J = jobs[ji]
	H.pose_at(J[0])
	if J[1] == null:
		var hp = H.skel.global_transform * H.skel.get_bone_global_pose(H.skel.find_bone("Hips")).origin
		var fwd = (H.skel.global_transform.basis * H.skel.get_bone_global_pose(H.skel.find_bone("Hips")).basis * Vector3(0, 0, 1)).normalized()
		cam.fov = 30.0; cam.look_at_from_position(hp + Vector3(0, 0.25, 0) + fwd * 3.2 + Vector3(0, 0.6, 0), hp + Vector3(0, 0.25, 0))
	else:
		var P = J[1]; var hd = P["hd"]
		var Hg: Transform3D = H.skel.global_transform * H.skel.get_bone_global_pose(hd["ih"])
		var c = P["node"].global_transform * (P["axis"] * P["grip_at"])
		var dirs = {"palm": Hg.basis * hd["n"], "back": -(Hg.basis * hd["n"]), "thumb": Hg.basis * hd["t"], "pinky": -(Hg.basis * hd["t"])}
		var dv: Vector3 = (dirs[J[2]] as Vector3).normalized()
		var upv = (Hg.basis * hd["d"]).normalized()
		if abs(upv.dot(dv)) > 0.95: upv = Vector3.UP
		cam.fov = float(A.get("fov", "30")); cam.look_at_from_position(c + dv * float(A.get("dist", "0.45")), c, -upv)
	wait += 1
	if wait < 3: return
	wait = 0
	var img = get_viewport().get_texture().get_image()
	var nm = "%s/t%.3f_%s_%s.png" % [A["out"], J[0], ("body" if J[1] == null else J[1]["id"]), J[2]]
	img.save_png(nm); ji += 1
