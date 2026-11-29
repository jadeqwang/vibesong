extends Node3D
# bakeoff 82-86: trio walk-dance in Godot 4.7. Deterministic: everything is a function of song time t = from + frame / fps.
# Run (Movie Maker): godot --path bakeoff/godot --write-movie out/<cam>/f.png --fixed-fps 30 -- --cam show|trio [--from 81.4 --to 86.4]
#   [--dump out/godot.pose.json] [--look plain|voxel]
const COMMON = "../common"
var A = {}                 # cmdline args
var T0 = 81.4
var T1 = 86.4
var FPS = 30.0
var frame = 0
var scene_json = {}
var cam: Camera3D
var heroes = []            # Hero nodes
var segs = []              # [node, raise_t]
var dumper = null
var t = 0.0
var quitting = false
var shots = []
var shot_pending = ""

func P(rel: String) -> String:
	return ProjectSettings.globalize_path("res://").path_join(rel).simplify_path()

func _ready() -> void:
	var a = OS.get_cmdline_user_args()
	var i = 0
	while i < a.size():
		if a[i].begins_with("--"):
			A[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
		i += 1
	FPS = float(A.get("fps", "30")); T0 = float(A.get("from", "81.4")) - float(A.get("preroll", "0")); T1 = float(A.get("to", "86.4"))
	scene_json = JSON.parse_string(FileAccess.get_file_as_string(P(COMMON + "/scene_82_86.json")))
	_build_env()
	_build_set()
	cam = Camera3D.new(); add_child(cam); cam.current = true
	if A.get("look", "plain") == "pixel":
		# bonus: chunky pixel look as a screen-space post pass (blocks of ~4 px, colour posterized), to test matching the voxel world
		var cl = CanvasLayer.new(); add_child(cl)
		var cr = ColorRect.new(); cr.set_anchors_preset(Control.PRESET_FULL_RECT); cl.add_child(cr)
		var sh = Shader.new()
		sh.code = "shader_type canvas_item;\nuniform sampler2D scr : hint_screen_texture, filter_nearest;\nuniform float px = 4.0;\nvoid fragment(){ vec2 res = 1.0 / SCREEN_PIXEL_SIZE; vec2 uv = (floor(SCREEN_UV * res / px) + 0.5) * px / res; vec3 c = texture(scr, uv).rgb; c = floor(c * 24.0 + 0.5) / 24.0; vec2 f = fract(SCREEN_UV * res / px); float e = step(f.x, 1.0/px) + step(f.y, 1.0/px); c *= 1.0 - 0.06 * min(e, 1.0); COLOR = vec4(c, 1.0); }"
		var m = ShaderMaterial.new(); m.shader = sh; cr.material = m
	for h in ["max", "charlie", "jade"]:
		if not FileAccess.file_exists(P(COMMON + "/characters/%s.glb" % h)) or not FileAccess.file_exists(P(COMMON + "/anim/timemap_%s.json" % h)):
			push_warning("missing hero " + h); continue
		var clipn: String = {"jade": "jade_walkjump", "max": "max_walkstrum", "charlie": "charlie_walkstrum"}[h]
		if not FileAccess.file_exists(P(COMMON + "/anim/%s_song.glb" % clipn)): push_warning("missing clip " + clipn); continue
		var H = preload("res://scripts/hero.gd").new()
		H.name = h
		add_child(H)
		H.setup(h, P(COMMON), scene_json)
		heroes.append(H)
	if A.has("dump"):
		dumper = preload("res://scripts/dumper.gd").new()
		dumper.setup(heroes, P(A["dump"]), FPS, int(A.get("surf_every", "3")))
		dumper.direct = A.get("dump_sync", "signal") == "direct"
	if A.has("shots"):
		for x in A["shots"].split(","): shots.append(float(x))
		DirAccess.make_dir_recursive_absolute(P(A.get("shot_dir", "out/shots")))
	t = T0
	_apply(t)

func _process(_dt: float) -> void:
	# Movie Maker calls _process once per written frame with a fixed delta: drive by frame count, never by wall clock
	if shot_pending != "":
		# the frame posed in the previous _process has been drawn now: save it (--shots t1,t2,.. --shot_dir D)
		get_viewport().get_texture().get_image().save_png(shot_pending); print("[shot] ", shot_pending); shot_pending = ""
	if quitting:
		# one extra frame so the dumper records the last sample from its skeleton_updated signal (post-IK pose)
		if dumper: dumper.finish()
		get_tree().quit(); return
	t = T0 + frame / FPS
	_apply(t)
	if dumper: dumper.sample(t)
	for st in shots:
		if abs(t - st) < 0.5 / FPS:
			shot_pending = P(A.get("shot_dir", "out/shots")).path_join("%s_%s.png" % [A.get("cam", "show").replace(":", "_"), String.num(st, 2)])
	if not shots.is_empty() and t > shots.max() + 0.5 / FPS and shot_pending == "": get_tree().quit()
	frame += 1
	if t >= T1 - 1e-6:
		if dumper: quitting = true
		else: get_tree().quit()

func _apply(tt: float) -> void:
	var close = A.get("cam", "show").begins_with("close") or A.get("cam", "show").begins_with("head") or A.get("cam", "show").begins_with("fret")
	if not close: _cam_at(tt)
	for s in segs:
		var k: float = clamp((tt - s[1]) / 0.35, 0.0, 1.0) if s[1] > 0 else 1.0
		k = 1.0 - pow(1.0 - k, 3.0)
		s[0].position.y = lerp(-1.6, 0.0, k)
	for H in heroes: H.pose_at(tt)
	if close: _close_cam()

func _close_cam() -> void:
	# --cam close:<hero>[:front|right|left|top]: guitar/hands close-up that follows the hero's chest (godot_fix_guitar)
	var parts = A["cam"].split(":")
	var hn = parts[1] if parts.size() > 1 else "max"; var view = parts[2] if parts.size() > 2 else "front"
	for H in heroes:
		if H.id != hn: continue
		var gx: Transform3D = H.skel.global_transform
		var c = gx * H.skel.get_bone_global_pose(H.skel.find_bone("Spine")).origin
		var f = (gx.basis * Vector3(0, 0, 1)); f.y = 0; f = f.normalized()
		if H.real: f = gx.basis * H._torso_frame().basis.z; f.y = 0; f = f.normalized()   # (godot_v6) placed real-walk clips: skeleton +Z is not the facing
		var l = Vector3.UP.cross(f).normalized()
		var dirs = {"front": f * 1.0 - l * 0.35, "right": -l * 1.0 + f * 0.35, "left": l * 1.0 + f * 0.45, "top": f * 0.6 + Vector3.UP * 0.8 - l * 0.2}
		var dist = float(parts[3]) if parts.size() > 3 else 1.25
		if parts[0] == "head":
			# --cam head:<hero>:<front|q34|side|back>:<dist>  head close-up aimed at the Head bone (charlie_hair)
			var hc = gx * H.skel.get_bone_global_pose(H.skel.find_bone("Head")).origin + Vector3.UP * 0.07
			var hd = {"front": f, "q34": (f - l).normalized(), "side": -l, "back": -f, "lside": l}
			var hp = hc + (hd.get(view, f) + Vector3.UP * 0.12).normalized() * dist
			cam.global_transform = Transform3D(Basis.looking_at(hc - hp, Vector3.UP), hp)
			cam.fov = 30.0; cam.near = 0.02; cam.far = 400.0
			return
		if parts[0] == "fret" and H.guitar != null:
			# (fret_hold) --cam fret:<hero>:<face|player|top|below|side>:<dist>  fretting-hand close-up in the guitar frame
			var gb: Basis = H.guitar.global_transform.basis.orthonormalized()
			var hcen = gx * H.skel.get_bone_global_pose(H.skel.find_bone("LeftHand")).origin
			hcen = hcen.lerp(H.guitar.global_transform * Vector3(H.fret_cam_x(), 0.0, 0.03), 0.6)
			var X = gb.x; var Y = gb.y; var Z = gb.z
			var fd = {"face": Z * 1.0 - X * 0.15 + Y * 0.1, "player": Y * 0.9 + Z * 0.45 - X * 0.25, "top": Y * 1.0 + Z * 0.2,
				"below": -Y * 0.9 + Z * 0.5 - X * 0.15, "side": X * 1.0 + Z * 0.5 + Y * 0.15}
			var hp = hcen + (fd.get(view, fd["face"]) as Vector3).normalized() * dist
			var upv = Vector3.UP if view != "top" else X
			cam.global_transform = Transform3D(Basis.looking_at(hcen - hp, upv), hp)
			cam.fov = 30.0; cam.near = 0.02; cam.far = 400.0
			return
		var d: Vector3 = dirs.get(view, dirs["front"])
		var pos = c + d.normalized() * dist + Vector3.UP * 0.12
		cam.global_transform = Transform3D(Basis.looking_at(c - pos + Vector3.UP * 0.02, Vector3.UP), pos)
		cam.fov = 38.0; cam.near = 0.05; cam.far = 400.0

func _cam_at(tt: float) -> void:
	var C: Dictionary = scene_json["cameras"][A.get("cam", "show")]
	var ts: Array = C["t"]
	var n = ts.size()
	var f: float = clamp((tt - float(ts[0])) * float(scene_json["camera_fps"]), 0.0, n - 1.0001)
	var i0 = int(floor(f)); var w = f - i0
	var p0: Array = C["pos"][i0]; var p1: Array = C["pos"][i0 + 1]
	var q0: Array = C["quat_xyzw"][i0]; var q1: Array = C["quat_xyzw"][i0 + 1]
	var pos = Vector3(p0[0], p0[1], p0[2]).lerp(Vector3(p1[0], p1[1], p1[2]), w)
	var q = Quaternion(q0[0], q0[1], q0[2], q0[3]).slerp(Quaternion(q1[0], q1[1], q1[2], q1[3]), w)
	cam.global_transform = Transform3D(Basis(q), pos)
	cam.fov = lerp(float(C["fov_y_deg"][i0]), float(C["fov_y_deg"][i0 + 1]), w)
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.near = 0.05; cam.far = 400.0
	if A.has("crop"):
		# (v8) `--crop px,py,zoom`: exact Z x crop of this camera's 960x540 frame centred at pixel (px, py), as an off-axis frustum
		# (Movie Maker always records the project's 960x540, so eyeball crops are rendered sharp instead of upscaled)
		var cr = A["crop"].split(","); var zm = float(cr[2])
		var h = cam.near * tan(deg_to_rad(cam.fov) * 0.5); var asp = 960.0 / 540.0
		var nx = 2.0 * float(cr[0]) / 960.0 - 1.0; var ny = 1.0 - 2.0 * float(cr[1]) / 540.0
		cam.projection = Camera3D.PROJECTION_FRUSTUM
		cam.size = 2.0 * h / zm; cam.frustum_offset = Vector2(nx * h * asp, ny * h)

# ---------------------------------------------------------------- look
func _build_env() -> void:
	var env = Environment.new()
	var sky = Sky.new(); var sm = ProceduralSkyMaterial.new()
	sm.sky_top_color = Color("8a97a6"); sm.sky_horizon_color = Color("d9d4c8"); sm.ground_horizon_color = Color("d9d4c8"); sm.ground_bottom_color = Color("9b968c")
	sm.sun_angle_max = 20.0
	sky.sky_material = sm
	env.background_mode = Environment.BG_SKY; env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.ambient_light_energy = 0.8
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.ssao_enabled = true; env.ssao_radius = 0.6; env.ssao_intensity = 1.2
	env.fog_enabled = true; env.fog_light_color = Color("d6d1c6"); env.fog_density = 0.004; env.fog_aerial_perspective = 0.4
	env.glow_enabled = true; env.glow_intensity = 0.3
	var we = WorldEnvironment.new(); we.environment = env; add_child(we)
	var sun = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38, -30, 0)   # warm late sun from behind-left of the show camera
	sun.light_color = Color("fff1dc"); sun.light_energy = 1.6
	sun.shadow_enabled = true; sun.directional_shadow_max_distance = 40.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	add_child(sun)

func _mat(c: String, rough = 0.9) -> StandardMaterial3D:
	var m = StandardMaterial3D.new(); m.albedo_color = Color(c); m.roughness = rough; return m

func _box(size: Vector3, pos: Vector3, m: Material, parent: Node = self) -> MeshInstance3D:
	var mi = MeshInstance3D.new(); var b = BoxMesh.new(); b.size = size; mi.mesh = b
	mi.material_override = m; mi.position = pos; parent.add_child(mi); return mi

func _build_set() -> void:
	var U: float = scene_json["engine_units_per_m"]
	var hw: float = scene_json["causeway"]["half_width_m"]
	var grass = _mat("4cae40"); var soil = _mat("6e4426"); var plaster = _mat("efe6d6", 0.85); var curb = _mat("e8e2d6", 0.8)
	# plaster plaza the causeway is sunk into (top at y = -1.44: the sunken bays), with the always-up first chunk
	_box(Vector3(200, 2, 200), Vector3(0, -2.6 - 0.02, 0), plaster)
	var SEGS = [[-408, 240, -1.0], [240, 352, 82.265], [352, 552, 83.09], [552, 664, 85.56], [664, 1400, 86.385]]
	for s in SEGS:
		var x0: float = s[0] / U; var x1: float = s[1] / U
		var g = Node3D.new(); add_child(g)
		_box(Vector3(x1 - x0, 0.06, 2 * hw), Vector3((x0 + x1) / 2, -0.03, 0), grass, g)
		_box(Vector3(x1 - x0, 1.44, 2 * hw), Vector3((x0 + x1) / 2, -0.06 - 0.72, 0), soil, g)
		segs.append([g, float(s[2])])
		if s[2] > 0:
			for z in [-27.0 / U, 27.0 / U]:
				_box(Vector3(x1 - x0, 6.0 / U, 6.0 / U), Vector3((x0 + x1) / 2, -3.0 / U, z), curb)
	# plaza surface beside the road (the white causeway lip on the camera side + plaster beyond)
	_box(Vector3(60, 1.44, 30), Vector3(5, -0.72 - 0.06, -15 - hw - 0.14), plaster)
	_box(Vector3(60, 1.44, 30), Vector3(5, -0.72 - 0.20, 15 + hw + 0.14), plaster)
	# voxel cypresses beside the road (the r15 shots show one right of Jade's jump and a row behind)
	var leaf = _mat("1f5a22", 1.0); var trunk = _mat("a5532a")
	for c in [[7.3, -0.9, 3.4], [9.6, -1.6, 3.8], [12.0, -1.2, 3.2], [3.0, -2.5, 3.6], [14.5, -2.2, 3.9], [5.8, -6.0, 4.2], [10.5, -7.0, 4.5]]:
		_cypress(Vector3(c[0], 0.0, c[1]), c[2], leaf, trunk)
	# white voxel temple + stepped plinth far behind, distant plaster blocks
	var stone = _mat("e9e4da", 0.8)
	var tx = 9.0; var tz = -22.0
	for k in 4: _box(Vector3(16 - k * 0.8, 0.5, 6 - k * 0.4), Vector3(tx, 0.25 + k * 0.5, tz), stone)
	for k in 8: _box(Vector3(0.9, 5.0, 0.9), Vector3(tx - 6.3 + k * 1.8, 4.5, tz + 2.0), stone)
	_box(Vector3(15, 1.0, 5.6), Vector3(tx, 7.5, tz), stone)
	_box(Vector3(15, 1.2, 5.6), Vector3(tx, 8.6, tz), stone).scale = Vector3(1, 1, 1)
	var rng = RandomNumberGenerator.new(); rng.seed = 7
	for k in 40:
		var s = Vector3(rng.randf_range(1, 4), rng.randf_range(0.5, 6), rng.randf_range(1, 4))
		_box(s, Vector3(rng.randf_range(-20, 35), s.y / 2 - 0.1, rng.randf_range(-45, -12)), stone)
	# the rainbow glyph stand-in (one chunky stroke so the frame has its colour accent)
	var cols = ["ff3b3b", "ff9a2e", "ffe23b", "39d353", "2ea8ff", "8b4dff", "ff4dd2"]
	for k in 7: _box(Vector3(0.35, 0.35, 0.35), Vector3(2.3 + k * 0.18, 1.6 + sin(k * 0.8) * 0.4, -1.4), _mat(cols[k], 0.5))

func _cypress(p: Vector3, h: float, leaf: Material, trunk: Material) -> void:
	_box(Vector3(0.18, 0.5, 0.18), p + Vector3(0, 0.25, 0), trunk)
	var n = 9
	for k in n:
		var f = float(k) / n
		var w: float = 0.85 * sin(PI * (0.15 + 0.85 * f)) * (1.0 - 0.6 * f) + 0.12
		_box(Vector3(w, h / n + 0.02, w), p + Vector3(0, 0.45 + (k + 0.5) * (h - 0.4) / n, 0), leaf)
