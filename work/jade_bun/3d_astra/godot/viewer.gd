extends Node3D
# Jade film-look viewer (godot_d): loads a glb, applies the soft-lit 3D-film look, renders the shots in a JSON file.
# godot --path . -- --glb ABS.glb --shots ABS.json --out ABS_DIR [--look ABS.json]
#
# Shot keys (all optional except name):
#   name, shapes{}, pose{}                      as before
#   res [w,h] (alias: size)                     output size in px, default [960,960]
#   target [x,y,z]                              look-at point, default [0,1.465,0]
#   yaw, pitch (deg), dist (m)                  orbit camera around target (yaw 0 = front, + = camera to model's left)
#   roll (deg)                                  camera roll
#   pos [x,y,z]                                 explicit camera position (overrides yaw/pitch/dist)
#   ortho S                                     orthographic, S = vertical size in m
#   fov F                                       perspective, vertical FOV in deg (default 20 when no ortho)
#   focal MM                                    perspective by focal length on a 24 mm-high sensor (overrides fov)
#   near, far                                   clip planes
#   frames N                                    turntable, N frames over 360 deg
#   bg [r,g,b]                                  OUTPUT (post-tonemap, sRGB 0..1) background colour for this shot
#   light_follow (bool, default true)           light rig turns with the camera yaw (turnaround-style even light)
#   light_yaw (deg)                             extra rig yaw
#   look {..}                                   per-shot overrides, same format as the --look file
#
# Look file: {"_env": {key: value, ...}, "skin"|"eye"|"hair"|"soft"|"<material name>": {uniform: value, ...}}
var args := {}
var skel: Skeleton3D
var meshes: Array[MeshInstance3D] = []
var cam: Camera3D
var root: Node3D
var env: Environment
var rig: Node3D
var key: DirectionalLight3D
var fill: DirectionalLight3D
var rim_l: DirectionalLight3D
var rim_r: DirectionalLight3D
var mats := []   # [ [ShaderMaterial, class, material name] ]
# Keep the original shader program on every surface outside the left handover.
var ah_surfaces: Array = []
var cal_vp: SubViewport

# ---------------------------------------------------------------- default look
const ENV := {
	"bg_out": [0.835, 0.831, 0.831],      # background as it should appear in the PNG (213,212,212)
	"tonemap": "filmic",                     # agx | filmic | aces | linear | reinhard
	"exposure": 1.0, "white": 1.6, "agx_contrast": 1.25,
	"brightness": 1.0, "contrast": 1.0, "saturation": 1.0,   # Environment adjustments (post tonemap)
	"key_energy": 1.0, "key_color": [1.0, 0.975, 0.95], "key_yaw": -6.0, "key_pitch": 42.0, "key_size": 8.0,
	"fill_energy": 0.15, "fill_color": [0.95, 0.97, 1.0], "fill_yaw": 35.0, "fill_pitch": 15.0,
	"rim_energy": 0.15, "rim_color": [1.0, 0.98, 0.96], "rim_yaw": 140.0, "rim_pitch": 25.0,
	"sky_top": [0.90, 0.91, 0.93], "sky_horizon": [0.86, 0.86, 0.86], "ground": [0.42, 0.34, 0.30],
	"ambient_energy": 0.28,
	"ssao": true, "ssao_radius": 0.06, "ssao_intensity": 1.6, "ssao_power": 1.3, "ssao_light_affect": 0.4,
	"ssil": false, "ssil_radius": 0.3, "ssil_intensity": 0.6,
	"shadows": true, "shadow_blur": 1.5,
	"eye_tex": "res://tex/eye_film.png",
	"paint": false,   # r15: skin = paint_skin (texture x view-space SH from look["paint"]["sh"]), eyes = paint_eye; use with tonemap linear   # "" = use the glb's own eye texture (must not contain painted catchlights)
}
const LOOK := {
	"skin": {}, "eye": {}, "hair": {"strands_per_metre": 850.0}, "soft": {},
	"JadeJacket": {"wrap": 0.45, "roughness": 0.75, "fuzz_amount": 0.05},
	"JadeTop": {"roughness": 0.9, "spec_amount": 0.004, "env_specular": 0.0, "ambient_gain": 0.6},
	"JadeBlack": {"roughness": 0.9, "spec_amount": 0.004, "env_specular": 0.0, "ambient_gain": 0.6},
	"JadeHeadphone": {"roughness": 0.45, "spec_amount": 0.25, "spec_gloss": 60.0},
	"MH_Teeth": {"wrap": 0.8, "shadow_amount": 0.5, "spec_amount": 0.15},
	"MH_Inner": {"wrap": 0.6}, "MH_Tongue": {"wrap": 0.6, "spec_amount": 0.15},
}
var E := {}
var L := {}

func _parse():
	var a := OS.get_cmdline_user_args()
	var i := 0
	while i < a.size():
		if a[i].begins_with("--") and i + 1 < a.size():
			args[a[i].substr(2)] = a[i + 1]; i += 2
		else: i += 1

func _col(v) -> Color: return Color(v[0], v[1], v[2])

func _merge_look(d: Dictionary):
	for k in d:
		if not (d[k] is Dictionary): continue   # e.g. "_comment"
		if k == "_env":
			for e in d[k]: E[e] = d[k][e]
		else:
			if not L.has(k): L[k] = {}
			for u in d[k]: L[k][u] = d[k][u]

func _tex_from_file(p: String) -> Texture2D:
	var im := Image.load_from_file(ProjectSettings.globalize_path(p))
	if im == null: return null
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)

var look_tex := {}
var white_tex: ImageTexture
func _white() -> ImageTexture:
	if white_tex == null:
		var im := Image.create(4, 4, false, Image.FORMAT_RGBA8); im.fill(Color.WHITE); white_tex = ImageTexture.create_from_image(im)
	return white_tex

func _mat(sh: String, tex: Texture2D, p := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/%s.gdshader" % sh)
	if tex: m.set_shader_parameter("albedo_tex", tex)
	for k in p: m.set_shader_parameter(k, p[k])
	return m

func _classify(n: String) -> String:
	if n.begins_with("MH_Face") or n.begins_with("MH_Skin") or n.contains("SKIN") or n.to_lower().contains("skin"): return "skin"
	if n.begins_with("MH_EyeBag"): return "soft"
	if n.begins_with("MH_Eye") or n.to_lower().begins_with("eye"): return "eye"
	if n.begins_with("MH_Lash"): return "flat"
	if n.contains("Hair"): return "hair"
	return "soft"

func _build_materials():
	var eye_tex: Texture2D = null
	if str(E["eye_tex"]) != "": eye_tex = _tex_from_file(E["eye_tex"])
	for mi in meshes:
		var has_uv2 := false
		for s in mi.mesh.get_surface_count():
			var src := mi.mesh.surface_get_material(s) as BaseMaterial3D
			var n := src.resource_name if src else ""
			var has_tex := src != null and src.albedo_texture != null
			var tex: Texture2D = src.albedo_texture if has_tex else _white()
			var col: Color = src.albedo_color if src else Color.WHITE
			var cls := _classify(n)
			var m: ShaderMaterial
			if E["paint"] and (n.begins_with("JadeSkinPaint") or n.begins_with("JadeEyePaint") or n.begins_with("JadeLashPaint")):
				cls = "paint" if n.begins_with("JadeSkinPaint") else ("painteye" if n.begins_with("JadeEyePaint") else "paintlash")
				var im := tex.get_image()
				if im.is_compressed():
					im.decompress()
				im.generate_mipmaps()
				tex = ImageTexture.create_from_image(im)
			match cls:
				"paint": m = _mat("paint_skin", tex)
				"painteye": m = _mat("paint_eye", tex)
				"paintlash":
					m = _mat("paint_lash", tex)
					if E.get("hide_lash", false): mi.visible = false   # r20 debug (from Max r2): look _env.hide_lash hides the eye cards
				"skin": m = _mat("film_skin", tex, {"base_tint": Color.WHITE if has_tex else col})
				"eye": m = _mat("film_eye", eye_tex if eye_tex else tex)
				"flat": m = _mat("film_flat", null, {"tint": col})
				"hair":
					m = _mat("film_hair3" if n.contains("Hair3") else ("film_hair_alpha" if n.contains("HairAlpha") else "film_hair"), tex)   # hair3: comb alpha via COLOR.a   # r17 hair2: alpha hair (cap + rim cards) for material JadeHairAlpha
					var fmt: int = mi.mesh.surface_get_format(s)
					print("hair surface ", n, " tangents=", (fmt & Mesh.ARRAY_FORMAT_TANGENT) != 0, " uv2=", (fmt & Mesh.ARRAY_FORMAT_TEX_UV2) != 0, " blendshapes=", mi.mesh.get_blend_shape_count())
					# hair_d: strand flow stored as vertex colour -> exact, smooth tangents (the UV-derived ones flip where the UV map folds)
					if (fmt & Mesh.ARRAY_FORMAT_COLOR) != 0 and L.get("hair", {}).get("flow_from_color", false) and _flow_tangents(mi, s):
						fmt = mi.mesh.surface_get_format(s)
						print("hair surface ", n, ": tangents rebuilt from vertex-colour flow")
					m.set_shader_parameter("use_tangents", (fmt & Mesh.ARRAY_FORMAT_TANGENT) != 0)
					if E.get("hide_hair", false): mi.visible = false   # r24 temple probe: look _env.hide_hair hides the hair (unset = unchanged)
					m.set_meta("uv_per_m", _uv_per_metre(mi.mesh, s))
					if mi.mesh is ArrayMesh and (mi.mesh.surface_get_format(s) & Mesh.ARRAY_FORMAT_TEX_UV2) != 0:
						m.set_shader_parameter("depth_dark", 0.5)
				_: m = _mat(str(L.get(n, {}).get("shader", "film_soft")), tex, {"base_tint": Color.WHITE if has_tex else col})   # r20: look {"<material>": {"shader": "paint_mouth"}} (teeth / tongue); default unchanged
			# Diagnostic emission tag. Preserve geometry and alpha coverage.
			if E.get("accessory_id", false) and (cls == "hair" or n.begins_with("pink_") or n.begins_with("blue_")):
				var code := m.shader.code
				var frag_start := code.find("void fragment()")
				var frag_end := code.find("\n}", frag_start)
				var marked := Shader.new()
				marked.code = code.insert(frag_end, "\n    EMISSION = vec3(0.0,8.0,0.0);")
				m.shader = marked
			var bp := {}
			for u in m.shader.get_shader_uniform_list():
				var val = m.get_shader_parameter(u["name"])
				if val != null: bp[u["name"]] = val
			mats.append([m, cls, n, bp])
			mi.set_surface_override_material(s, m)
			if cls in ["painteye", "paintlash"]:
				ah_surfaces.append([mi, s, m, cls, n, bp, null, null])

func _prepare_ah_materials():
	for entry in ah_surfaces:
		if entry[6] != null or float(L.get(entry[3], {}).get("ah_transfer", 0.0)) == 0.0: continue
		var original: ShaderMaterial = entry[2]
		var variant := Shader.new()
		variant.code = "#define AH_LEFT_HANDOVER\n" + original.shader.code
		var material := ShaderMaterial.new()
		material.shader = variant
		entry[6] = material
		mats.append([material, entry[3], entry[4], entry[5]])

# The r37 transfer keeps its own two shaders. This third material only serves
# the unobstructed oblique eyeball, before the handover.
func _prepare_oblique_iris():
	if float(L.get("painteye", {}).get("ab_amount", 0.0)) <= 0.0: return
	for entry in ah_surfaces:
		if entry[3] != "painteye" or entry[7] != null: continue
		var original: ShaderMaterial = entry[2]
		var shader := Shader.new()
		shader.code = "#define AB_OBLIQUE_IRIS\n" + original.shader.code
		var brush := ShaderMaterial.new()
		brush.shader = shader
		entry[7] = brush
		mats.append([brush, entry[3], entry[4], entry[5]])

func _select_ah_materials():
	# Resolve the cut once for the entire frame, including explicit-position cameras and turntables.
	var direction_in_head := root.global_transform.basis.inverse() * cam.global_transform.basis.z
	var yaw_in_head := rad_to_deg(atan2(direction_in_head.x, direction_in_head.z))
	var use_side := 1.0 if yaw_in_head >= 79.2 else 0.0
	for entry in ah_surfaces:
		if entry[6] == null and entry[7] == null: continue
		var mesh: MeshInstance3D = entry[0]
		var direction := mesh.global_transform.basis.inverse() * cam.global_transform.basis.z
		var left_yaw := rad_to_deg(atan2(direction.x, direction.z))
		var active := entry[6] != null and left_yaw > 74.0 and left_yaw < 92.0 and float(L.get(entry[3], {}).get("ah_transfer", 0.0)) > 0.0
		if active: entry[6].set_shader_parameter("ah_owner", use_side)
		var wanted: ShaderMaterial = entry[6] if active else entry[2]
		if not active and entry[7] != null:
			var angle := absf(left_yaw)
			var w := smoothstep(30.0, 40.0, angle) * (1.0 - smoothstep(67.0, 74.0, angle))
			w *= float(L.get("painteye", {}).get("ab_amount", 0.0))
			if w > 0.00001:
				wanted = entry[7]
				wanted.set_shader_parameter("ab_weight", w)
				wanted.set_shader_parameter("ab_left", left_yaw > 0.0)
		if mesh.get_surface_override_material(entry[1]) != wanted:
			mesh.set_surface_override_material(entry[1], wanted)

# hair flow (Blender object space, z up, packed 0..1 in COLOR) -> TANGENT such that BINORMAL = cross(N, T) * w = flow. Single-surface meshes only.
func _flow_tangents(mi: MeshInstance3D, s: int) -> bool:
	var am := mi.mesh as ArrayMesh
	if am == null or am.get_surface_count() != 1 or am.get_blend_shape_count() != 0: return false
	var arr := am.surface_get_arrays(s)
	var C = arr[Mesh.ARRAY_COLOR]; var Nn = arr[Mesh.ARRAY_NORMAL]
	if C == null or Nn == null or C.size() != Nn.size() or C.size() == 0: return false
	var tg := PackedFloat32Array(); tg.resize(Nn.size() * 4)
	for i in Nn.size():
		var c: Color = C[i]
		var f := Vector3(c.r * 2.0 - 1.0, c.b * 2.0 - 1.0, -(c.g * 2.0 - 1.0))
		var t: Vector3 = f.cross(Nn[i])
		if t.length_squared() < 1e-8: t = Vector3.RIGHT
		t = t.normalized()
		tg[i * 4] = t.x; tg[i * 4 + 1] = t.y; tg[i * 4 + 2] = t.z; tg[i * 4 + 3] = 1.0
	arr[Mesh.ARRAY_TANGENT] = tg
	# hair3: COLOR.a carries the alpha-atlas v, keep the colours
	var fmt := am.surface_get_format(s); var mat := am.surface_get_material(s); var nm := am.surface_get_name(s)
	am.clear_surfaces()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, fmt & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS)
	am.surface_set_material(0, mat); am.surface_set_name(0, nm)
	return true

# median |d(uv)| per metre over the mesh edges, for u and v: lets strand noise be specified in strands per metre
func _uv_per_metre(mesh: Mesh, s: int) -> Vector2:
	var arr := mesh.surface_get_arrays(s)
	var P: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var U = arr[Mesh.ARRAY_TEX_UV]
	var I = arr[Mesh.ARRAY_INDEX]
	if U == null or I == null or U.size() == 0: return Vector2(1, 1)
	var au: Array[float] = []; var av: Array[float] = []
	var step: int = maxi(1, I.size() / 3 / 4000) * 3
	for i in range(0, I.size() - 2, step):
		for e in 3:
			var a: int = I[i + e]; var b: int = I[i + (e + 1) % 3]
			var l := P[a].distance_to(P[b])
			if l < 1e-6: continue
			var d: Vector2 = (U[a] - U[b]).abs() / l
			if d.x > 1e-3: au.append(d.x)
			if d.y > 1e-3: av.append(d.y)
	au.sort(); av.sort()
	return Vector2(au[au.size() / 2] if au.size() > 0 else 1.0, av[av.size() / 2] if av.size() > 0 else 1.0)

func _apply_uniforms():
	var sky_c := _col(E["sky_top"]); var gr_c := _col(E["ground"])
	for e in mats:
		var m: ShaderMaterial = e[0]
		# back to shader defaults + build-time params, so per-shot overrides do not leak into later shots
		for u in m.shader.get_shader_uniform_list(): m.set_shader_parameter(u["name"], e[3].get(u["name"]))
		if e[1] == "skin":
			m.set_shader_parameter("ambient_sky", sky_c); m.set_shader_parameter("ambient_ground", gr_c)
			m.set_shader_parameter("ambient_energy", E["ambient_energy"])
		if e[1] == "eye":
			m.set_shader_parameter("ambient", sky_c.lerp(gr_c, 0.4) * float(E["ambient_energy"]))
		for k in [e[1], e[2]]:
			if L.has(k):
				for u in L[k]:
					var v = L[k][u]
					if u == "sh":
						var pa := PackedVector3Array()
						for c in v: pa.append(Vector3(c[0], c[1], c[2]))
						m.set_shader_parameter("sh", pa); continue
					if v is String and u.ends_with("_tex"):   # r22 eyes: a look value 'xxx_tex': '/path.png' is a raw (non-colour) texture uniform, e.g. painteye.warp_tex
						if not look_tex.has(v): look_tex[v] = ImageTexture.create_from_image(Image.load_from_file(v))
						m.set_shader_parameter(u, look_tex[v]); continue
					if v is Array and v.size() == 2: v = Vector2(v[0], v[1])
					elif v is Array:
						v = Color(v[0], v[1], v[2]) if v.size() == 3 else Color(v[0], v[1], v[2], v[3])
						# non-colour vec3 uniforms take Vector3
						if u in ["scatter", "spec1_color", "spec2_color"]: v = Vector3(v.r, v.g, v.b)
					if u == "strands_per_metre" or u == "shader": continue
					m.set_shader_parameter(u, v)
		if e[1] == "hair" and m.has_meta("uv_per_m"):
			# strand noise frequency in real units, whatever the UV scale of the hair mesh
			var upm: Vector2 = m.get_meta("uv_per_m")
			var hl: Dictionary = L.get("hair", {}).duplicate(); hl.merge(L.get(e[2], {}), true)
			var along_u: bool = hl.get("uv_along_u", false)
			if not hl.has("strand_density"):
				m.set_shader_parameter("strand_density", float(hl.get("strands_per_metre", 850.0)) / (upm.y if along_u else upm.x))
			if not hl.has("strand_stretch"):
				m.set_shader_parameter("strand_stretch", 2.3 / (upm.x if along_u else upm.y) * 1.0)

# hair3: spring bones from spring_bones.json (Blender world coords: x, y back, z up) -> SpringBoneSimulator3D + capsule/sphere colliders on their bones.
# Shots that use it should set "settle": N frames (e.g. 150) so the chains come to rest before the frame is saved.
func _b2g(a) -> Vector3: return Vector3(a[0], a[2], -a[1])
func _setup_spring(d: Dictionary):
	if skel == null: return
	var sim := SpringBoneSimulator3D.new(); skel.add_child(sim)
	var ch: Dictionary = d["chains"]; sim.set_setting_count(ch.size())
	var i := 0
	for cn in ch:
		var c: Dictionary = ch[cn]; var bones: Array = c["bones"]
		sim.set_root_bone_name(i, bones[0]); sim.set_end_bone_name(i, bones[bones.size() - 1])
		sim.set_extend_end_bone(i, true); sim.set_end_bone_length(i, 0.11)
		sim.set_radius(i, c["hit_radius"]); sim.set_stiffness(i, c["stiffness"]); sim.set_drag(i, c["drag"]); sim.set_gravity(i, c["gravity"])
		sim.set_gravity_direction(i, Vector3(0, -1, 0)); sim.set_enable_all_child_collisions(i, true)
		i += 1
	for c in d["colliders"]:
		var bi := skel.find_bone(c["bone"])
		if bi < 0: continue
		var rest := skel.get_bone_global_rest(bi)
		if c["type"] == "sphere":
			var s := SpringBoneCollisionSphere3D.new(); sim.add_child(s); s.bone_name = c["bone"]; s.radius = c["radius"]
			s.position_offset = rest.affine_inverse() * _b2g(c["center"])
		else:
			var a := _b2g(c["a"]); var b := _b2g(c["b"]); var k := SpringBoneCollisionCapsule3D.new(); sim.add_child(k); k.bone_name = c["bone"]
			k.radius = c["radius"]; k.height = a.distance_to(b) + 2.0 * float(c["radius"])
			var yv := (b - a).normalized(); var xv := yv.cross(Vector3(0.3, 0.2, 0.9)).normalized(); var bs := Basis(xv, yv, xv.cross(yv))
			k.position_offset = rest.affine_inverse() * ((a + b) * 0.5); k.rotation_offset = (rest.basis.orthonormalized().inverse() * bs).get_rotation_quaternion()
	print("spring: ", ch.size(), " chains, ", d["colliders"].size(), " colliders")

func _dir(yaw_deg: float, pitch_deg: float) -> Vector3:
	var y := deg_to_rad(yaw_deg); var p := deg_to_rad(pitch_deg)
	return Vector3(sin(y) * cos(p), sin(p), cos(y) * cos(p))

func _aim(l: DirectionalLight3D, yaw: float, pitch: float):
	var d := _dir(yaw, pitch)
	l.position = d * 3.0
	l.look_at_from_position(d * 3.0, Vector3.ZERO, Vector3.UP if absf(d.y) < 0.99 else Vector3.FORWARD)

func _apply_env():
	env.background_mode = Environment.BG_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	var sm: ProceduralSkyMaterial = env.sky.sky_material
	sm.sky_top_color = _col(E["sky_top"]); sm.sky_horizon_color = _col(E["sky_horizon"])
	sm.ground_horizon_color = _col(E["sky_horizon"]).lerp(_col(E["ground"]), 0.5); sm.ground_bottom_color = _col(E["ground"])
	sm.sky_curve = 0.5; sm.ground_curve = 0.5; sm.sun_angle_max = 0.0; sm.sun_curve = 0.0001; sm.use_debanding = false
	env.ambient_light_energy = E["ambient_energy"]
	env.ambient_light_sky_contribution = 1.0
	var tm := {"agx": Environment.TONE_MAPPER_AGX, "filmic": Environment.TONE_MAPPER_FILMIC, "aces": Environment.TONE_MAPPER_ACES,
		"linear": Environment.TONE_MAPPER_LINEAR, "reinhard": Environment.TONE_MAPPER_REINHARDT}
	env.tonemap_mode = tm[E["tonemap"]]
	env.tonemap_exposure = E["exposure"]; env.tonemap_white = E["white"]
	if "tonemap_agx_contrast" in env: env.set("tonemap_agx_contrast", E["agx_contrast"])
	env.adjustment_enabled = true
	env.adjustment_brightness = E["brightness"]; env.adjustment_contrast = E["contrast"]; env.adjustment_saturation = E["saturation"]
	env.ssao_enabled = E["ssao"]; env.ssao_radius = E["ssao_radius"]; env.ssao_intensity = E["ssao_intensity"]
	env.ssao_power = E["ssao_power"]; env.ssao_light_affect = E["ssao_light_affect"]; env.ssao_detail = 0.5
	env.ssil_enabled = E["ssil"]; env.ssil_radius = E["ssil_radius"]; env.ssil_intensity = E["ssil_intensity"]
	key.light_energy = E["key_energy"]; key.light_color = _col(E["key_color"]); key.light_angular_distance = E["key_size"]
	key.shadow_enabled = bool(E["shadows"]) and args.get("shadows", "1") == "1"; key.shadow_blur = E["shadow_blur"]
	_aim(key, E["key_yaw"], E["key_pitch"])
	fill.shadow_enabled = key.shadow_enabled; fill.light_angular_distance = float(E["key_size"]) * 2.0; fill.shadow_blur = E["shadow_blur"]
	fill.light_energy = E["fill_energy"]; fill.light_color = _col(E["fill_color"]); _aim(fill, E["fill_yaw"], E["fill_pitch"])
	rim_l.light_energy = E["rim_energy"]; rim_l.light_color = _col(E["rim_color"]); _aim(rim_l, -float(E["rim_yaw"]), E["rim_pitch"])
	rim_r.light_energy = E["rim_energy"]; rim_r.light_color = _col(E["rim_color"]); _aim(rim_r, E["rim_yaw"], E["rim_pitch"])

# Find the linear background colour that comes out of the tonemapper as `target` (sRGB): render an empty
# SubViewport with the same Environment and iterate.
func _calibrate_bg(target: Color):
	var c := target.srgb_to_linear()
	var want := target.srgb_to_linear()
	for it in 10:
		env.background_color = c.linear_to_srgb()   # background_color is given in sRGB
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var got := cal_vp.get_texture().get_image().get_pixel(64, 64).srgb_to_linear()
		c = Color(clampf(c.r * want.r / maxf(got.r, 1e-4), 0.0, 16.0), clampf(c.g * want.g / maxf(got.g, 1e-4), 0.0, 16.0), clampf(c.b * want.b / maxf(got.b, 1e-4), 0.0, 16.0))
	env.background_color = c.linear_to_srgb()
	env.background_energy_multiplier = 1.0

func _collect(n: Node):
	if n is Skeleton3D: skel = n
	if n is MeshInstance3D: meshes.append(n)
	for c in n.get_children(): _collect(c)

var j33_syaw := 0.0   # r33 jaw: SIGNED camera yaw of the shot (+ = head_profile_l side); a game port passes the signed head-relative camera yaw
var b29_yaw := 0.0   # r29 blink: |camera yaw| of the shot (head-relative in these renders); a game port passes the head-relative camera yaw
func _set_shapes(d: Dictionary):
	for mi in meshes:
		for i in mi.get_blend_shape_count():
			var nm := str(mi.mesh.get_blend_shape_name(i))
			mi.set_blend_shape_value(i, float(d.get(nm, 0.0)))
			# r29 blink DRIVER: Lash morph b29_hide (open cards' upper half collapses as the closed-card lash takes over on the lid margin) follows the blink weight
			# when the shot does not key it: smoothstep(look _b29.b29_h0, b29_h1 (default .03 / .08), max(x_blink, eye-closure keys)). Meshes without the key (r28h2 and older) = unchanged.
			if nm == "b29_hide" and not d.has(nm):
				var bwh: float = max(float(d.get("x_blink", 0.0)), max(float(d.get("u_eye-left-closure", 0.0)), float(d.get("u_eye-right-closure", 0.0))))
				var pl: Dictionary = L.get("_b29", {})   # look section "_b29" (no material reads it)
				var pg: float = 1.0 - smoothstep(float(pl.get("b29_py0", 999.0)), float(pl.get("b29_py1", 1000.0)), b29_yaw)   # profile: open-card lashes kept (as r28h2), closed cards late (paint_lash b29_pc*)
				mi.set_blend_shape_value(i, pg * smoothstep(float(pl.get("b29_h0", 0.03)), float(pl.get("b29_h1", 0.08)), bwh))
			# r29 blink in-between DRIVER: Lash morph b29_corr (closed-card lash pushed down by one lid-margin travel) = piecewise-linear table of the blink weight,
			# look _b29.b29_ck (knot weights, ascending) / b29_cv (values); no table or no key = 0 (r28h2). Keeps the closed lash on the 3D lid margin at 5-35 %.
			if nm == "b29_corr" and not d.has(nm):
				var bwc: float = max(float(d.get("x_blink", 0.0)), max(float(d.get("u_eye-left-closure", 0.0)), float(d.get("u_eye-right-closure", 0.0))))
				var pc: Dictionary = L.get("_b29", {}); var ck: Array = pc.get("b29_ck", []); var cv: Array = pc.get("b29_cv", []); var cval := 0.0
				for j in range(ck.size() - 1):
					if bwc >= float(ck[j]) and bwc <= float(ck[j + 1]): cval = lerp(float(cv[j]), float(cv[j + 1]), (bwc - float(ck[j])) / max(float(ck[j + 1]) - float(ck[j]), 1e-6))
				mi.set_blend_shape_value(i, cval * (1.0 - float(L.get("_aj", {}).get("seat", 0.0)) * smoothstep(68.0, 76.0, b29_yaw)))
			# r30 eyes2 DRIVER: Body morph f30_tmp (Taubin-smoothed temporal lid opening of the -x eye: jagged corner at yaw -50..-65) = look _f30.f30_amt x camera-yaw tent
			# smoothstep(f30_y0, f30_y1, |yaw|) x (1 - smoothstep(f30_y2, f30_y3, |yaw|)); no _f30 / no key = 0 (r30e bit for bit). Scored views (|yaw| <= 21, >= 86) stay at 0.
			if nm.begins_with("aJ_profile_") or nm.begins_with("aJ_close_"):
				var aj_left := nm.ends_with("_l")
				var aj_weight: float = smoothstep(59.0, 76.0, j33_syaw if aj_left else -j33_syaw) * float(L.get("_aj", {}).get("seat", 0.0))
				var aj_close: float = max(float(d.get("x_blink", 0.0)),float(d.get("u_eye-left-closure" if aj_left else "u_eye-right-closure", 0.0)))
				mi.set_blend_shape_value(i, aj_weight * (aj_close if nm.begins_with("aJ_close_") else 1.0))
			if nm == "f30_tmp" and not d.has(nm):
				var pf: Dictionary = L.get("_f30", {})
				mi.set_blend_shape_value(i, float(pf.get("f30_amt", 0.0)) * smoothstep(float(pf.get("f30_y0", 38.0)), float(pf.get("f30_y1", 45.0)), b29_yaw) * (1.0 - smoothstep(float(pf.get("f30_y2", 70.0)), float(pf.get("f30_y3", 78.0)), b29_yaw)))
			# r33 jaw DRIVER: Body morphs j33_l / j33_r (profile jaw/under-chin/throat outline toward the L / R profile drawing) = look _j33.j33_amt x smoothstep(j33_y0, j33_y1, +-signed yaw)
			# (j33_l on yaw > 0 = head_profile_l side, j33_r on yaw < 0); no _j33 / no key = 0 (r32x3 bit for bit). Front / 3/4 (|yaw| < j33_y0) stay at 0.
			if (nm == "j33_l" or nm == "j33_r") and not d.has(nm):
				var pj: Dictionary = L.get("_j33", {})
				var sy: float = j33_syaw if nm == "j33_l" else -j33_syaw
				mi.set_blend_shape_value(i, float(pj.get("j33_amt", 0.0)) * smoothstep(float(pj.get("j33_y0", 40.0)), float(pj.get("j33_y1", 75.0)), sy))
			# r33 nose DRIVER: Body morph p33 (nose-side / cheek junction smoothing, positions + normals) = look _p33.p33_amt x smoothstep(p33_y0, p33_y1, |signed yaw|); no _p33 / no key = 0.
			if nm == "p33" and not d.has(nm):
				var pq: Dictionary = L.get("_p33", {})
				mi.set_blend_shape_value(i, float(pq.get("p33_amt", 0.0)) * smoothstep(float(pq.get("p33_y0", 40.0)), float(pq.get("p33_y1", 75.0)), absf(j33_syaw)))

func _pose(d: Dictionary):
	if skel == null: return
	skel.reset_bone_poses()
	for b in d:
		var idx := skel.find_bone(b)
		if idx < 0: continue
		var e: Array = d[b]
		var q := Quaternion.from_euler(Vector3(deg_to_rad(e[0]), deg_to_rad(e[1]), deg_to_rad(e[2])))
		# rotation given in MODEL space about the bone origin
		var rest_g := skel.get_bone_global_rest(idx).basis.get_rotation_quaternion()
		var local := skel.get_bone_rest(idx).basis.get_rotation_quaternion() * (rest_g.inverse() * q * rest_g)
		skel.set_bone_pose_rotation(idx, local)

func _light(sh: bool) -> DirectionalLight3D:
	var l := DirectionalLight3D.new()
	l.shadow_enabled = sh; l.shadow_bias = 0.03; l.shadow_normal_bias = 1.2
	l.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; l.directional_shadow_max_distance = 5.0
	rig.add_child(l); return l

func _ready():
	_parse()
	E = ENV.duplicate(true); L = LOOK.duplicate(true)
	if args.has("look"): _merge_look(JSON.parse_string(FileAccess.get_file_as_string(args["look"])))
	if OS.get_environment("JADE_LEFT_HANDOVER") == "1" and L.has("painteye") and L.has("paintlash"):
		L["painteye"]["ah_transfer"] = 1.0
		L["paintlash"]["ah_transfer"] = 1.0
		L["paintlash"]["ah_fit_tex"] = ProjectSettings.globalize_path("res://tex/aH_fit.png")
		L["paintlash"]["ah_register_tex"] = ProjectSettings.globalize_path("res://tex/aH2_register.png")
		L["paintlash"]["ah_uv_tex"] = ProjectSettings.globalize_path("res://tex/aH2_uv.png")
		L["paintlash"]["ah_mask_tex"] = ProjectSettings.globalize_path("res://tex/aH2_coverage.png")
	var doc := GLTFDocument.new(); var st := GLTFState.new()
	var err := doc.append_from_file(args["glb"], st)
	if err != OK: push_error("glb load failed"); get_tree().quit(1); return
	root = doc.generate_scene(st); add_child(root); _collect(root)
	if args.has("spring"): _setup_spring(JSON.parse_string(FileAccess.get_file_as_string(args["spring"])))
	_build_materials()
	env = Environment.new(); env.sky = Sky.new(); env.sky.sky_material = ProceduralSkyMaterial.new()
	var we := WorldEnvironment.new(); we.environment = env; add_child(we)
	rig = Node3D.new(); add_child(rig)
	key = _light(true); fill = _light(true); rim_l = _light(false); rim_r = _light(false)
	cam = Camera3D.new(); add_child(cam); cam.current = true
	cal_vp = SubViewport.new(); cal_vp.size = Vector2i(128, 128); cal_vp.own_world_3d = true; cal_vp.msaa_3d = Viewport.MSAA_DISABLED
	cal_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(cal_vp)
	var ccam := Camera3D.new(); ccam.environment = env; cal_vp.add_child(ccam); ccam.current = true
	var shots: Array = JSON.parse_string(FileAccess.get_file_as_string(args["shots"]))
	DirAccess.make_dir_recursive_absolute(args["out"])
	var E0 := E.duplicate(true); var L0 := L.duplicate(true)
	var last_cal := ""
	for sh in shots:
		E = E0.duplicate(true); L = L0.duplicate(true)
		if sh.has("look"): _merge_look(sh["look"])
		if sh.has("bg"): E["bg_out"] = sh["bg"]
		_prepare_ah_materials()
		_prepare_oblique_iris()
		_apply_env(); _apply_uniforms()
		var cal_key := JSON.stringify([E["bg_out"], E["tonemap"], E["exposure"], E["white"], E["agx_contrast"], E["brightness"], E["contrast"], E["saturation"]])
		if cal_key != last_cal:
			await _calibrate_bg(_col(E["bg_out"])); last_cal = cal_key
		var res: Array = sh.get("size", sh.get("res", [960, 960]))
		get_window().size = Vector2i(res[0], res[1])
		b29_yaw = abs(float(sh.get("yaw", 0.0)))   # r29 blink: profile gate for the b29_hide driver
		j33_syaw = float(sh.get("yaw", 0.0))   # r33 jaw: signed yaw for the j33_l / j33_r drivers
		_set_shapes(sh.get("shapes", {}))
		if L.has("_o24"):   # r23 open mouths (look key "_o24": {"lipopen_keys": {key: weight}}; absent = n5): pose-driven upper-lip tone, paint_skin o24_lipopen = max open-key weight of the shot
			var o24w := 0.0
			for kn in L["_o24"].get("lipopen_keys", {}): o24w = max(o24w, float(sh.get("shapes", {}).get(kn, 0.0)) * float(L["_o24"]["lipopen_keys"][kn]))
			for e in mats:
				if e[1] == "paint": e[0].set_shader_parameter("o24_lipopen", o24w)
		var pz: Dictionary = sh.get("pose", {}).duplicate()
		if sh.has("gaze"):
			pz["LeftEye"] = [sh["gaze"][0], sh["gaze"][1], 0]; pz["RightEye"] = [sh["gaze"][0], sh["gaze"][1], 0]
		_pose(pz)
		# r27 eyes: eye-card aperture clear follows the eye rotation (paint_lash gaze_deg; the drawn white / iris ring of the cards is only right for gaze 0)
		var gze: Array = pz.get("LeftEye", [0, 0, 0])
		for e in mats:
			if e[1] == "paintlash": e[0].set_shader_parameter("gaze_deg", sqrt(float(gze[0]) * float(gze[0]) + float(gze[1]) * float(gze[1])))
			if e[1] == "paintlash": e[0].set_shader_parameter("gaze_vec", Vector2(float(gze[0]), float(gze[1])))
			if e[1] == "painteye": e[0].set_shader_parameter("gaze_vec", Vector2(float(gze[0]), float(gze[1])))   # r28 ring: paint_eye limbal ring where the card ring is cleared
			var shp: Dictionary = sh.get("shapes", {})
			var bw: float = max(float(shp.get("x_blink", 0.0)), max(float(shp.get("u_eye-left-closure", 0.0)), float(shp.get("u_eye-right-closure", 0.0))))   # r28: the MakeHuman closure keys blink too (neutral blink view)
			if e[1] == "paintlash":
				e[0].set_shader_parameter("blink_w", bw)
				var aj_both: float = float(shp.get("x_blink", 0.0))
				e[0].set_shader_parameter("aj_closure", Vector2(max(aj_both, float(shp.get("u_eye-left-closure", 0.0))), max(aj_both, float(shp.get("u_eye-right-closure", 0.0)))))
			if e[1] == "paint": e[0].set_shader_parameter("blink_w", bw)   # r28 blink: paint_skin lid term (lid_amount 0 = off)
			if e[1] == "painteye": e[0].set_shader_parameter("blink_w", bw)   # r28 corner: paint_eye eyeball under the closed card (bk_amt 0 = off)
		var tg: Array = sh.get("target", [0, 1.465, 0])
		var frames: int = sh.get("frames", 1)
		for f in frames:
			var yaw_deg: float = sh.get("yaw", 0.0) + (360.0 * f / frames if frames > 1 else 0.0)
			var t := Vector3(tg[0], tg[1], tg[2])
			var dist: float = sh.get("dist", 2.2)
			var p: Vector3 = t + _dir(yaw_deg, sh.get("pitch", 0.0)) * dist
			if sh.has("pos"):
				p = Vector3(sh["pos"][0], sh["pos"][1], sh["pos"][2])
				yaw_deg = rad_to_deg(atan2(p.x - t.x, p.z - t.z))
			if sh.has("ortho"):
				cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = sh["ortho"]
			else:
				cam.projection = Camera3D.PROJECTION_PERSPECTIVE; cam.keep_aspect = Camera3D.KEEP_HEIGHT
				cam.fov = sh.get("fov", 20.0)
				if sh.has("focal"): cam.fov = rad_to_deg(2.0 * atan(12.0 / float(sh["focal"])))
			cam.near = sh.get("near", 0.05); cam.far = sh.get("far", 50.0)
			cam.look_at_from_position(p, t)
			if sh.has("roll"): cam.rotate_object_local(Vector3(0, 0, 1), deg_to_rad(sh["roll"]))
			_select_ah_materials()
			rig.rotation = Vector3(0, deg_to_rad((yaw_deg if sh.get("light_follow", true) else 0.0) + sh.get("light_yaw", 0.0)), 0)
			for k in int(sh.get("settle", 4)): await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var img := get_viewport().get_texture().get_image()
			var name: String = sh["name"] + ("_%03d" % f if frames > 1 else "")
			img.save_png("%s/%s.png" % [args["out"], name])
	get_tree().quit()
