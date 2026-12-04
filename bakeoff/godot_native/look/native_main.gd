extends Node
# NATIVE WORLD PORT (engine/checkpoints/godot_world_port.md): copy of bakeoff/godot_look/look/look_main.gd (11:35 snapshot) where the
# world can come from the native GDScript builders (builders/, --native <groups>|all) instead of the engine export (the ORACLE,
# used only for diffing). Native objects replace the oracle objects they port (by export manifest index) and, until scene
# behaviour is ported, inherit those objects' recorded timelines (tracks.json). --oracle 0 drops every remaining oracle object.
# (+ transparency fix from the turn-join test, ON by default; --transpfix 0 = old l3 behaviour) Phase 0 look test (docs/plan_godot_toolkit.md): the engine's voxel world for the 81.4-86.38 trio shot, rebuilt in Godot.
#   world   = the engine's own geometry/materials/timelines exported by tools/export_world.mjs (world/gd/*.bin, tracks.json, bursts.json)
#   heroes  = the bake-off cast (scripts/hero.gd etc., snapshot copies of bakeoff/godot/scripts, preset v7 flags on the command line)
#   look    = shaders/world.gdshaderinc (materials), sky/sea/voidwall, post3d (DOF + atmos + god rays), Godot SSAO + glow,
#             accum (sub-frame motion blur, 8 x 0.33 shutter exactly like the engine's --mblur 8) and final (ACES + grade + colour script).
# Run (windowed; time is driven by frame count): godot --path bakeoff/godot_look --fixed-fps 240 -- --cam show|trio --out out/<tag> \
#   [--frames a:b] [--nsub 8] <hero preset flags>
const U = 44.375
const COMMON = "../common"
var A = {}
var WD = ""
var idx = {}
var tracks = {}
var fcam = {}
var bursts = {}
var sv3d: SubViewport
var svmask: SubViewport
var svacc: SubViewport
var svfinal: SubViewport
var cam: Camera3D
var camm: Camera3D
var root3d: Node3D
var env: Environment
var skymat: ShaderMaterial
var sun: DirectionalLight3D
var fill: DirectionalLight3D
var post_mat: ShaderMaterial
var accum_mat: ShaderMaterial
var final_mat: ShaderMaterial
var heroes = []
var hero_parent: Node3D
var objs = {}            # uuid -> {nodes: [main, mask], rec, mats: [[mat, maskmat]]}
var matpairs = {}        # material index -> [mat, maskmat]
var burst_nodes = {}     # uuid -> {mm, node, mask}
var shader_cache = {}
var tex_cache = {}
var plan = []            # [{k, i, n, t, cam}]
var step = -1
var pending = ""
var out_dir = ""
var T0 = 81.2            # hero.gd reads get_parent().T0 for Jade's physics clock (set on hero_parent too)
var light_uuid = {}
var t_frames = []
var maps = {}            # texture-swap timelines (tools/dump_maps.mjs)
const NW = preload("res://builders/native_world.gd")
const NTex = preload("res://builders/act3/tex.gd")
var replaced = {}        # oracle uuid -> native id
var native_objs = []
# (bhv) --bhv native: scene BEHAVIOUR from the native modules (builders/act3/act3_bhv.gd: turn_bhv, fx_bhv, look_bhv) instead of
# the oracle tracks / bursts / camera / globals; whatever a module does not write still comes from the oracle (fallback, counted
# in the [bhv] log line). Default off = the gw2 path, unchanged. engine/checkpoints/godot_native_behaviour.md
const BHV = preload("res://builders/act3/act3_bhv.gd")
const SState = preload("res://addons/playthru/behaviour/scene_state.gd")
var bhv_mods = []
var bhv_S = null
var bhv_stats = {}
var plates = null        # (bhv) native HUD-shatter plates 81.40-81.90 (builders/act3/plates_ui.gd); --plates engine = the oracle ui/u%04d.png
var reticle = null       # (v2fx) first-person crosshair layer (playthru PlaythruReticleLayer), posed from v2_fx_bhv.cross_state()
var drawn = null          # (drawn) --look drawn: the drawn look test (look/drawn/drawn_look.gd); off by default
# (drop) act3.drop from 86.385 (engine/checkpoints/native_drop_a1.md): drop_r5's per-frame world culls (world/culls.json from
# bakeoff/drop_oracle/tools/dump_culls.mjs: hidden while the frame renders, restored before the export's snapshot), and the heroes:
# --drop_heroes oracle = the engine's r10 voxel figures replayed from the export (Godot cast hidden from 86.385),
# godot = the Godot cast stays visible (no drop motion yet: placeholder), none = no heroes
const DROP_T0 := 86.385
var drop_cull := {}      # export uuid -> true
var drop_heroes := "smooth"   # (smooth) default
# (smooth) --drop_heroes smooth (DEFAULT since native_drop_a2_cast.md; engine/checkpoints/smooth_cast_act3.md): from 86.385 the band = the SMOOTH glTF cast (playthru
# PlaythruCharacter, configs --smooth_cast DIR, default ../act3_cast/cast: clips retargeted from the engine's evaluated voxel skeletons,
# already in world metres), the bake-off cast and the r10 replay hidden. Before 86.385 nothing changes.
var smooth_heroes := []
const SEGS = [[-408, 240, -1.0], [240, 352, 82.265], [352, 552, 83.09], [552, 664, 85.56], [664, 1400, 86.385]]   # turn_props.js causeway chunks

func P(rel: String) -> String:
	return ProjectSettings.globalize_path("res://").path_join(rel).simplify_path()

func _ready() -> void:
	var a = OS.get_cmdline_user_args(); var i = 0
	while i < a.size():
		if a[i].begins_with("--"): A[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
		i += 1
	WD = P(A.get("world", "../godot_look/world"))
	out_dir = P(A.get("out", "out/test")).path_join(A.get("cam", "show"))
	DirAccess.make_dir_recursive_absolute(out_dir)
	var t0 = Time.get_ticks_msec()
	idx = JSON.parse_string(FileAccess.get_file_as_string(WD + "/gd/index.json"))
	tracks = JSON.parse_string(FileAccess.get_file_as_string(WD + "/tracks.json"))
	t_frames = tracks["t"]
	var cf = P(A["camfile"]) if A.has("camfile") else (WD.path_join("frames.json") if A.get("cam", "show") == "show" else WD.path_join("../out/frames_trio.json").simplify_path())
	fcam = JSON.parse_string(FileAccess.get_file_as_string(cf))
	if FileAccess.file_exists(WD + "/maps.json"): maps = JSON.parse_string(FileAccess.get_file_as_string(WD + "/maps.json"))
	if FileAccess.file_exists(WD + "/bursts.json"): bursts = JSON.parse_string(FileAccess.get_file_as_string(WD + "/bursts.json"))
	if FileAccess.file_exists(WD + "/culls.json"):   # (drop)
		for fr in JSON.parse_string(FileAccess.get_file_as_string(WD + "/culls.json"))["frames"]:
			for u in (fr["hidden"] if fr["hidden"] != null else []): drop_cull[u] = true   # (a2) null = no 3D pass
	drop_heroes = A.get("drop_heroes", "smooth")   # (smooth) default smooth from 86.385 (native_drop_a2_cast.md); --drop_heroes oracle = voxel replay
	_build_viewports()
	_build_env()
	_build_world()
	_drop_cull_rule()   # (a2) the native visibility rule (default; --drop_cull oracle = the dumped culls.json list)
	_build_heroes()
	_build_bhv()
	_build_plan()
	if A.get("look", "") == "drawn": drawn = load("res://look/drawn/drawn_look.gd").new(); drawn.setup(self)   # (drawn)
	print("[look] ready in %d ms: %d objects, %d godot frames planned" % [Time.get_ticks_msec() - t0, objs.size(), plan.size()])

# ------------------------------------------------------------------ viewports: 3D (HDR) -> accumulate (HDR) -> final (8-bit); mask pass
func _sv(hdr: bool, parent: Node, sz: Vector2i = Vector2i(960, 540)) -> SubViewport:
	var v = SubViewport.new(); v.size = sz; v.use_hdr_2d = hdr; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	parent.add_child(v); return v

func _rect(vp: SubViewport, shader: String) -> ShaderMaterial:
	var cr = ColorRect.new(); cr.size = Vector2(vp.size); var m = ShaderMaterial.new(); m.shader = load("res://look/shaders/%s.gdshader" % shader); cr.material = m; vp.add_child(cr); return m

var bloom_hp: ShaderMaterial
var bloom_comp: ShaderMaterial
var post_k8: ShaderMaterial   # (k8) the half-2 post quad shader (look/shaders/post3d_k8.gdshader), swapped in for t >= 86.385
var post_q: MeshInstance3D    # (k8) the full-screen post quad
var fxlook_mats: Array = []   # (st) blended FX materials that take look.js pair grade + split tone (u_fxlook)
const LK8 = preload("res://builders/act3/look_k8.gd")   # (k8)

func _build_viewports() -> void:
	# Nested so that every consumer viewport is an ANCESTOR of what it reads (Godot draws child viewports first: no 1-frame lag):
	#   SVFINAL { final ; SVMASK ; SVACC { accum ; COMP { comp ; V4 { H4 { V3 { ... H0 { HP { SV3D } } } } } } } }
	svfinal = _sv(false, self); svfinal.name = "SVFINAL"
	svmask = _sv(false, svfinal); svmask.name = "SVMASK"; svmask.transparent_bg = false
	svacc = _sv(true, svfinal); svacc.name = "SVACC"; svacc.transparent_bg = true; svacc.render_target_clear_mode = SubViewport.CLEAR_MODE_NEVER
	var comp = _sv(true, svacc, Vector2i(480, 270)); comp.name = "BLOOMCOMP"
	var parent: Node = comp; var vs = []; var hs = []
	for i in range(4, -1, -1):
		var sz = Vector2i(960 >> (i + 1), 540 >> (i + 1))
		var v = _sv(true, parent, sz); v.name = "BV%d" % i
		var h = _sv(true, v, sz); h.name = "BH%d" % i
		vs.push_front(v); hs.push_front(h); parent = h
	var hp = _sv(true, parent); hp.name = "BHP"
	sv3d = _sv(true, hp); sv3d.msaa_3d = Viewport.MSAA_4X; sv3d.name = "SV3D"
	bloom_hp = _rect(hp, "bloom_hp"); bloom_hp.set_shader_parameter("u_src", sv3d.get_texture())
	for i in 5:
		var mh = _rect(hs[i], "bloom_blur"); mh.set_shader_parameter("u_src", hp.get_texture() if i == 0 else vs[i - 1].get_texture())
		mh.set_shader_parameter("u_dir", Vector2(1, 0)); mh.set_shader_parameter("u_inv", Vector2(1.0 / hs[i].size.x, 1.0 / hs[i].size.y)); mh.set_shader_parameter("u_kr", [3, 5, 7, 9, 11][i])
		var mv = _rect(vs[i], "bloom_blur"); mv.set_shader_parameter("u_src", hs[i].get_texture())
		mv.set_shader_parameter("u_dir", Vector2(0, 1)); mv.set_shader_parameter("u_inv", Vector2(1.0 / vs[i].size.x, 1.0 / vs[i].size.y)); mv.set_shader_parameter("u_kr", [3, 5, 7, 9, 11][i])
	bloom_comp = _rect(comp, "bloom_comp")
	for i in 5: bloom_comp.set_shader_parameter("b%d" % i, vs[i].get_texture())
	root3d = Node3D.new(); root3d.name = "World"; root3d.scale = Vector3.ONE / U; sv3d.add_child(root3d)
	cam = Camera3D.new(); cam.name = "Cam"; sv3d.add_child(cam); cam.current = true; cam.keep_aspect = Camera3D.KEEP_HEIGHT
	camm = Camera3D.new(); camm.name = "CamMask"; svmask.add_child(camm); camm.current = true; camm.cull_mask = 2
	var menv = Environment.new(); menv.background_mode = Environment.BG_COLOR; menv.background_color = Color(0, 0, 0); menv.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	menv.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED; menv.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	camm.environment = menv
	cam.cull_mask = 1
	var q = MeshInstance3D.new(); var qm = QuadMesh.new(); qm.size = Vector2(1, 1); q.mesh = qm
	post_mat = ShaderMaterial.new(); post_mat.shader = load("res://look/shaders/post3d.gdshader"); q.material_override = post_mat
	if A.get("transpfix", "1") == "1": post_mat.render_priority = -128   # (turn_join) blended objects draw after the post3d quad (it overwrote them: screen texture = opaque pass only)
	post_k8 = ShaderMaterial.new(); post_k8.shader = load("res://look/shaders/post3d_k8.gdshader"); post_k8.render_priority = post_mat.render_priority   # (k8)
	post_k8.set_shader_parameter("u_mask_tex", svmask.get_texture()); post_q = q   # (k8) hero mask (b) for the r5 pair grade
	q.extra_cull_margin = 16384.0; q.position = Vector3(0, 0, -1); q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; q.layers = 1
	cam.add_child(q)
	accum_mat = _rect(svacc, "accum"); accum_mat.set_shader_parameter("u_src", sv3d.get_texture()); accum_mat.set_shader_parameter("u_bloom", comp.get_texture())
	final_mat = _rect(svfinal, "final"); final_mat.set_shader_parameter("u_hdr", svacc.get_texture()); final_mat.set_shader_parameter("u_mask", svmask.get_texture())
	var show = TextureRect.new(); show.texture = svfinal.get_texture(); show.size = Vector2(960, 540); add_child(show)

func _build_env() -> void:
	env = Environment.new()
	var sky = Sky.new(); skymat = ShaderMaterial.new(); skymat.shader = load("res://look/shaders/sky.gdshader"); sky.sky_material = skymat
	sky.process_mode = Sky.PROCESS_MODE_REALTIME; sky.radiance_size = Sky.RADIANCE_SIZE_256
	env.background_mode = Environment.BG_SKY; env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.ambient_light_energy = 0.55; env.ambient_light_sky_contribution = 1.0
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; env.tonemap_exposure = 1.0
	env.ssao_enabled = true; env.ssao_radius = float(A.get("ssao_radius", "0.16")); env.ssao_intensity = float(A.get("ssao_int", "2.0"))
	env.ssao_power = 1.5; env.ssao_detail = 0.5; env.ssao_light_affect = float(A.get("ssao_light", "1.0")); env.ssao_ao_channel_affect = 0.0
	env.glow_enabled = false; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE; env.glow_hdr_threshold = 1.2; env.glow_hdr_scale = 2.0
	env.glow_hdr_luminance_cap = 64.0; env.glow_bloom = 0.0; env.glow_strength = 1.0; env.glow_normalized = false
	var lv = [0.0, 0.52, 0.56, 0.6, 0.64, 0.68, 0.0]   # UnrealBloomPass factors lerped with radius 0.6 (5 mips)
	for k in 7: env.set_glow_level(k, lv[k])
	env.glow_intensity = 0.35
	var we = WorldEnvironment.new(); we.environment = env; sv3d.add_child(we)
	sun = DirectionalLight3D.new(); sun.name = "Sun"; sun.shadow_enabled = A.get("sun_shadow", "1") == "1"; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = float(A.get("shadow_dist", "60")); sun.shadow_blur = float(A.get("shadow_blur", "1.0")); sun.shadow_bias = float(A.get("shadow_b", "0.03")); sun.shadow_normal_bias = float(A.get("shadow_nb", "1.0"))   # (v2look) --shadow_b / --shadow_nb debug args (defaults unchanged)
	sun.directional_shadow_blend_splits = true; sun.light_specular = 1.0
	sv3d.add_child(sun)
	fill = DirectionalLight3D.new(); fill.name = "Fill"; fill.shadow_enabled = false; sv3d.add_child(fill)

# ------------------------------------------------------------------ world
func _shader(kind: String, defs: Array, cull: int, extra_mode: String = "") -> Shader:
	var key = kind + "|" + ",".join(defs) + "|" + str(cull) + "|" + extra_mode
	if shader_cache.has(key): return shader_cache[key]
	var sh = Shader.new()
	var culls = ["cull_back", "cull_front", "cull_disabled"]
	var code = ""
	if kind == "world":
		var mode = "diffuse_lambert, specular_schlick_ggx, " + culls[cull]
		if defs.has("UNLIT") or defs.has("MASK"): mode = "unshaded, " + culls[cull]
		if extra_mode != "": mode += ", " + extra_mode
		code = "shader_type spatial;\nrender_mode %s;\n" % mode
		for d in defs: code += "#define %s\n" % d
		code += "#include \"res://look/shaders/world.gdshaderinc\"\n"
	else:
		code = FileAccess.get_file_as_string("res://look/shaders/%s.gdshader" % kind)
		if defs.has("MASK"): code = code.replace("shader_type spatial;", "shader_type spatial;\n#define MASK")
	sh.code = code; shader_cache[key] = sh; return sh

func _tex(id: String) -> Texture2D:
	if tex_cache.has(id): return tex_cache[id]
	var rec = null
	for t in idx["textures"]:
		if t["id"] == id: rec = t
	var im = Image.load_from_file(WD + "/png/%s.png" % id)
	if rec and rec.get("mip", true): im.generate_mipmaps()
	var tx = ImageTexture.create_from_image(im); tex_cache[id] = tx; return tx

func _tex2(key: String) -> Texture2D:
	if tex_cache.has("tex2_" + key): return tex_cache["tex2_" + key]
	var im = Image.load_from_file(WD + "/png/tex2_%s.png" % key); im.generate_mipmaps()
	var tx = ImageTexture.create_from_image(im); tex_cache["tex2_" + key] = tx; return tx

func _texrec(id: String) -> Dictionary:
	for t in idx["textures"]:
		if t["id"] == id: return t
	return {}

func _v3(a) -> Vector3: return Vector3(float(a[0]), float(a[1]), float(a[2]))

func _make_mat(mi: int, rec: Dictionary) -> Array:
	return _make_mat_dict(idx["mats"][mi], rec)

func _ntex(id: String) -> Texture2D:
	return _tex(id) if id.begins_with("tex") else NTex.get_texture(id)

func _ntexrec(id: String) -> Dictionary:
	return _texrec(id) if id.begins_with("tex") else NTex.texrec(id)

func _make_mat_dict(M: Dictionary, rec: Dictionary) -> Array:
	var key: String = str(M.get("key", ""))
	var typ: String = M["type"]
	var cull = int(M.get("side", 0))
	var mat = ShaderMaterial.new(); var mmat = ShaderMaterial.new()
	if typ == "ShaderMaterial":
		var sid = str(M.get("shader", ""))
		var kind = M.get("kind", {"sh1": "sea", "sh2": "voidwall"}.get(sid, ""))
		if kind == "": return []
		mat.shader = _shader(kind, [], 2); mmat.shader = _shader(kind, ["MASK"], 2)
		for p in [mat, mmat]:
			for k in M.get("uniforms", {}).keys():
				var v = M["uniforms"][k]
				if v is Array and v.size() == 3: p.set_shader_parameter(k, _v3(v))
				elif v is float or v is int: p.set_shader_parameter(k, float(v))
		return [mat, mmat]
	var defs = []; var extra = ""
	var hero = key.find("|hero") >= 0
	if typ == "MeshBasicMaterial":
		defs.append("UNLIT")
		if M.get("transparent", false) and A.get("transpfix", "1") == "1" and float(M.get("alphaTest", 0)) > 0.0 and int(M.get("blending", 1)) != 2: defs.append("SCISSOR")   # (turn_join --transpfix 1) alpha-tested: opaque pass + alpha scissor
		elif M.get("transparent", false): defs.append("TRANSP"); extra = "depth_draw_never"
		if int(M.get("blending", 1)) == 2: extra = "blend_add, depth_draw_never"
	elif hero: defs.append("HERO")
	mat.shader = _shader("world", defs, cull, extra)
	mmat.shader = _shader("world", ["MASK"], cull, "")
	var masked = hero or key.find("csTag") >= 0
	for p in [mat, mmat]:
		p.set_shader_parameter("u_mask_val", 1.0 if masked else 0.0)
		p.set_shader_parameter("u_color", _v3(M.get("color", [1, 1, 1])))
		p.set_shader_parameter("u_opacity", float(M.get("opacity", 1.0)))
		p.set_shader_parameter("u_rough", float(M.get("roughness", 1.0)))
		p.set_shader_parameter("u_metal", float(M.get("metalness", 0.0)))
		p.set_shader_parameter("u_emissive", _v3(M.get("emissive", [0, 0, 0])) * float(M.get("emissiveIntensity", 1.0)))
		p.set_shader_parameter("u_vc", bool(M.get("vertexColors", false)))
		p.set_shader_parameter("u_inst", rec["kind"] == "inst")
		if M.has("map") and M["map"] != null:
			var tid = str(M["map"]); var tr = _ntexrec(tid)
			p.set_shader_parameter("u_use_map", true)
			if tr.get("mag", "linear") == "nearest": p.set_shader_parameter("u_map_nearest", true); p.set_shader_parameter("u_map_n", _ntex(tid))
			else: p.set_shader_parameter("u_map", _ntex(tid))
			var e = tr.get("matrix", [1, 0, 0, 0, 1, 0, 0, 0, 1])
			p.set_shader_parameter("u_uvx", Basis(Vector3(e[0], e[1], e[2]), Vector3(e[3], e[4], e[5]), Vector3(e[6], e[7], e[8])))
		if M.has("tri"):
			p.set_shader_parameter("u_tri", true); p.set_shader_parameter("u_tri_tex", _ntex(str(M["tri"]["tex"])))
			p.set_shader_parameter("u_tri_scale", float(M["tri"]["scale"])); p.set_shader_parameter("u_bump", float(M["tri"]["bump"])); p.set_shader_parameter("u_rough_var", float(M["tri"]["roughVar"]))
		p.set_shader_parameter("u_paint", key.find("act3paint") >= 0)
		p.set_shader_parameter("u_strip", key.find("drawnstrip") >= 0)
		p.set_shader_parameter("u_hanzi", key.find("blockhanzi") >= 0)
		p.set_shader_parameter("u_ink", key.find("inkstroke") >= 0)   # (v2) the 一 stroke bridge (roomb_w.gd v2yi)
		p.set_shader_parameter("u_r5cull", key.find("r5cull") >= 0)
		if M.has("paint"): _apply_paint(p, M["paint"])
	return [mat, mmat]

func _apply_paint(p: ShaderMaterial, U_: Dictionary) -> void:
	if U_.has("uPlaster"): p.set_shader_parameter("u_plaster", _v3(U_["uPlaster"]))
	if U_.has("uNoPaint"): p.set_shader_parameter("u_nopaint", float(U_["uNoPaint"]) > 0.5)
	if U_.has("uLS"):
		var arr = []
		for v in U_["uLS"]: arr.append(Vector4(v[0], v[1], v[2], v[3]))
		p.set_shader_parameter("u_ls", arr)
	if U_.has("uLSW"): p.set_shader_parameter("u_lsw", float(U_["uLSW"]))
	if U_.has("uLY"): p.set_shader_parameter("u_ly", Vector2(U_["uLY"][0], U_["uLY"][1]))
	if U_.has("uLAll"): p.set_shader_parameter("u_lall", float(U_["uLAll"]))
	if U_.has("uCapA"): p.set_shader_parameter("u_capa", Vector4(U_["uCapA"][0], U_["uCapA"][1], U_["uCapA"][2], U_["uCapA"][3]))
	if U_.has("uCapB"): p.set_shader_parameter("u_capb", _v3(U_["uCapB"]))
	if U_.has("uGlow"): p.set_shader_parameter("u_glow", float(U_["uGlow"]))
	if U_.has("uGlowC"): p.set_shader_parameter("u_glowc", _v3(U_["uGlowC"]))

func _apply_matvals(pair: Array, vals: Dictionary) -> void:
	for p in pair:
		_apply_paint(p, vals)
		if vals.has("color"): p.set_shader_parameter("u_color", _v3(vals["color"]))
		if vals.has("emissive"): p.set_shader_parameter("u_emissive", _v3(vals["emissive"]))
		if vals.has("opacity"): p.set_shader_parameter("u_opacity", float(vals["opacity"]))
		for k in ["uT", "uCrack", "uOpen", "uFlash", "uGlow", "uGain", "u_cv_glow", "u_cv_gain", "u_cv_backk", "u_cv_hatchk", "uAmt", "u_ink_prog", "u_ink_col", "uCell", "uR"]:   # (v2fx) uR glitch radius   # (v2) + ink bridge, checker cell   # (a2) + gate field, carve floor, carve uniforms, k8 sunbeam
			if vals.has(k): p.set_shader_parameter(k, float(vals[k]))
		if vals.has("u_cv_key_dir"): p.set_shader_parameter("u_cv_key_dir", _v3(vals["u_cv_key_dir"]))
		if vals.has("uC"): p.set_shader_parameter("uC", _v3(vals["uC"]))   # (v2fx) glitch centre
		for k in ["uBg", "uMinor", "uMajor"]:
			if vals.has(k): p.set_shader_parameter(k, _v3(vals[k]))

func _xf(m: Array) -> Transform3D:
	return Transform3D(Basis(Vector3(m[0], m[1], m[2]), Vector3(m[4], m[5], m[6]), Vector3(m[8], m[9], m[10])), Vector3(m[12], m[13], m[14]))

func _build_world() -> void:
	var t0 = Time.get_ticks_msec()
	_build_native()
	var use_oracle = A.get("oracle", "1") == "1"
	for rec in idx["objs"]:
		if replaced.has(rec["uuid"]) or not use_oracle: continue
		var mi = int(rec["mat"])
		var r10 = str(rec.get("name", "")).begins_with("r10_")   # (drop) the engine's voxel heroes: hero look + hero mask
		if r10 and drop_heroes != "oracle": continue
		if r10 and not matpairs.has("r10:%d" % mi):
			var M10: Dictionary = idx["mats"][mi].duplicate(); M10["key"] = str(M10.get("key", "")) + "|hero"; matpairs["r10:%d" % mi] = _make_mat_dict(M10, rec)
		if not r10 and not matpairs.has(mi): matpairs[mi] = _make_mat(mi, rec)
		var pair: Array = matpairs["r10:%d" % mi] if r10 else matpairs[mi]
		if pair.is_empty(): continue   # sky sphere: Godot's sky
		var bytes = FileAccess.get_file_as_bytes(WD + "/" + rec["bin"])
		var sec: Dictionary = rec["sec"]
		var arrays = []; arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = bytes.slice(sec["pos"][0], sec["pos"][0] + sec["pos"][1]).to_vector3_array()
		arrays[Mesh.ARRAY_NORMAL] = bytes.slice(sec["nrm"][0], sec["nrm"][0] + sec["nrm"][1]).to_vector3_array()
		if sec.has("col"): arrays[Mesh.ARRAY_COLOR] = bytes.slice(sec["col"][0], sec["col"][0] + sec["col"][1]).to_color_array()
		if sec.has("uv"): arrays[Mesh.ARRAY_TEX_UV] = bytes.slice(sec["uv"][0], sec["uv"][0] + sec["uv"][1]).to_vector2_array()
		var flags = 0
		for c in [["c0", Mesh.ARRAY_CUSTOM0, Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT], ["c1", Mesh.ARRAY_CUSTOM1, Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT], ["c2", Mesh.ARRAY_CUSTOM2, Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT]]:
			if sec.has(c[0]):
				arrays[c[1]] = bytes.slice(sec[c[0]][0], sec[c[0]][0] + sec[c[0]][1]).to_float32_array()
				flags |= Mesh.ARRAY_CUSTOM_RGBA_FLOAT << c[2]
		arrays[Mesh.ARRAY_INDEX] = bytes.slice(sec["idx"][0], sec["idx"][0] + sec["idx"][1]).to_int32_array()
		var am = ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, flags)
		var node: GeometryInstance3D; var mnode: GeometryInstance3D
		var is_burst = bursts.has("s") and _burst_index(rec["uuid"]) >= 0
		if rec["kind"] == "inst":
			var mm = MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = am
			if sec.has("mm"):
				mm.instance_count = int(rec["ninst"]); mm.buffer = bytes.slice(sec["mm"][0], sec["mm"][0] + sec["mm"][1]).to_float32_array()
			else: mm.instance_count = 0
			var n1 = MultiMeshInstance3D.new(); n1.multimesh = mm; node = n1
			var n2 = MultiMeshInstance3D.new(); n2.multimesh = mm; mnode = n2
			if is_burst: burst_nodes[rec["uuid"]] = {"mm": mm, "node": n1, "mask": n2, "k": _burst_index(rec["uuid"])}
		else:
			var n1 = MeshInstance3D.new(); n1.mesh = am; node = n1
			var n2 = MeshInstance3D.new(); n2.mesh = am; mnode = n2
		node.material_override = pair[0]; mnode.material_override = pair[1]
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if rec.get("cast", false) else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if str(idx["mats"][int(rec["mat"])]["type"]) == "MeshBasicMaterial": node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mnode.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.layers = 1; mnode.layers = 2
		node.extra_cull_margin = 64.0 if not rec.has("voidwall") else 16384.0; mnode.extra_cull_margin = node.extra_cull_margin
		var xf = _xf(rec["matrix"])
		node.transform = xf; mnode.transform = xf
		root3d.add_child(node); root3d.add_child(mnode)
		var tr = tracks["objs"].get(rec["uuid"], {})
		if tr.has("m0"): node.transform = _xf(tr["m0"]); mnode.transform = node.transform
		if tr.has("mat0"): _apply_matvals(pair, tr["mat0"][0])
		objs[rec["uuid"]] = {"nodes": [node, mnode], "rec": rec, "pair": pair, "tr": tr}
		if str(idx["mats"][mi].get("key", "")).find("drawnstrip") >= 0:
			# the strip's saturation is a closure uniform in the engine (turn.js roadState): sat 0.05 until the chunk's click, then up
			var x = float(rec["matrix"][12]); var seg = 0
			for j in SEGS.size():
				if x >= SEGS[j][0] - 0.01 and x < SEGS[j][1] - 0.01: seg = j
			objs[rec["uuid"]]["seg"] = seg
			# one material per strip mesh (shared materials would mix chunks)
			var own = [pair[0].duplicate(), pair[1].duplicate()]; node.material_override = own[0]; mnode.material_override = own[1]; objs[rec["uuid"]]["pair"] = own
		if maps.has("objs") and maps["objs"].has(rec["uuid"]):
			var own2 = [pair[0].duplicate(), pair[1].duplicate()]; node.material_override = own2[0]; mnode.material_override = own2[1]; objs[rec["uuid"]]["pair"] = own2
			objs[rec["uuid"]]["maps"] = maps["objs"][rec["uuid"]]
	print("[look] world built in %d ms" % (Time.get_ticks_msec() - t0))

func _build_native() -> void:
	var groups = A.get("native", "")
	if groups == "": return
	var gl = NW.all_groups() if groups == "all" else Array(groups.split(","))
	native_objs = NW.objects(gl, A.get("nocache", "0") != "1")
	var man = JSON.parse_string(FileAccess.get_file_as_string(WD + "/manifest.json"))
	# --oracle_map: native oracle indices refer to bakeoff/godot_look/world; another export (e.g. bakeoff/turn_join/world for
	# t < 81.4) lists the same scene objects under other indices (tools/oracle_map.py)
	var omap = JSON.parse_string(FileAccess.get_file_as_string(P(A["oracle_map"]))) if A.has("oracle_map") else null
	var nmap = JSON.parse_string(FileAccess.get_file_as_string(P(A["native_map"]))) if A.has("native_map") and not str(A["native_map"]).contains(",") else null   # (a2) (dropfx: single file here)
	if A.has("native_map") and str(A["native_map"]).contains(","):   # (dropfx) several maps, comma-separated (W's + tools/dropfx_map.py's), merged in order
		nmap = {}
		for f in str(A["native_map"]).split(","): nmap.merge(JSON.parse_string(FileAccess.get_file_as_string(P(f))), true)
	for o in native_objs:
		var k = int(o.get("oracle", -1))
		if omap != null: k = int(omap.get(str(k), -1)) if k >= 0 else -1
		# (k8ground) half-2 objects (oracle -1) reference the drop export directly: oracle_drop = its manifest index, used only if
		# the loaded export's record there has the same uuid (oracle_uuid)
		var kd = int(o.get("oracle_drop", -1))
		if k < 0 and kd >= 0 and kd < man["objs"].size() and str(man["objs"][kd]["uuid"]) == str(o.get("oracle_uuid", "")): k = kd
		if k < 0 and nmap != null and nmap.has(str(o["id"])):   # (a2) --native_map: half-2 objects in another drop export (tools/native_map_drop.py)
			var nm = nmap[str(o["id"])]
			if int(nm[0]) < man["objs"].size() and str(man["objs"][int(nm[0])]["uuid"]) == str(nm[1]): k = int(nm[0])
		var uuid = man["objs"][k]["uuid"] if k >= 0 else "native:" + str(o["id"])
		if k >= 0: replaced[uuid] = o["id"]
		var rec = {"uuid": uuid, "kind": o["kind"], "cast": o.get("cast", true), "matrix": o["matrix"], "native": o["id"]}
		var pair: Array = []
		var ssrc = str(o["mat"].get("shader_src", ""))
		if str(o["mat"]["type"]) == "ShaderMaterial" and ssrc != "" and FileAccess.file_exists(ssrc):   # (rooma) builder-provided unlit shader (gate field, carve floor); [main, MASK]
			var scode = FileAccess.get_file_as_string(ssrc)
			for mdef in ["", "#define MASK\n"]:
				var shm = Shader.new(); shm.code = scode.replace("shader_type spatial;", "shader_type spatial;\n" + mdef)
				var sm = ShaderMaterial.new(); sm.shader = shm
				for uk in o["mat"].get("uniforms", {}).keys():
					var uv_ = o["mat"]["uniforms"][uk]
					if uv_ is String: sm.set_shader_parameter(uk, _ntex(uv_))
					elif uv_ is Array and uv_.size() == 3: sm.set_shader_parameter(uk, _v3(uv_))
					elif uv_ is Array and uv_.size() == 2: sm.set_shader_parameter(uk, Vector2(float(uv_[0]), float(uv_[1])))
					elif uv_ is float or uv_ is int: sm.set_shader_parameter(uk, float(uv_))
				pair.append(sm)
		else: pair = _make_mat_dict(o["mat"], rec)
		if pair.is_empty(): continue   # (rooma) a ShaderMaterial with no Godot port: not drawn (same as the oracle path)
		matpairs["n:" + str(o["id"])] = pair
		var am = ArrayMesh.new()
		if o.has("voidwall"):
			var va = load("res://builders/act3/props_w.gd").voidwall_arrays(o)   # per-instance quads + CUSTOM0..2 (prep_godot layout)
			am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, va[0], [], {}, va[1])
		else: am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, o["geo"].to_arrays())
		var node: GeometryInstance3D; var mnode: GeometryInstance3D
		if o["kind"] == "inst":
			var mm = MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = am
			var xf: PackedFloat32Array = o["inst_xf"]; var ic: PackedFloat32Array = o.get("inst_col", PackedFloat32Array())
			var n = xf.size() / 16; mm.instance_count = n
			var buf = PackedFloat32Array(); buf.resize(n * 16)
			for j in n:
				for r in 3:
					for c in 4: buf[j * 16 + r * 4 + c] = xf[j * 16 + c * 4 + r]
				if ic.size() >= (j + 1) * 3: buf[j * 16 + 12] = ic[j * 3]; buf[j * 16 + 13] = ic[j * 3 + 1]; buf[j * 16 + 14] = ic[j * 3 + 2]
				else: buf[j * 16 + 12] = 1.0; buf[j * 16 + 13] = 1.0; buf[j * 16 + 14] = 1.0
			if n > 0: mm.buffer = buf
			var n1 = MultiMeshInstance3D.new(); n1.multimesh = mm; node = n1
			var n2 = MultiMeshInstance3D.new(); n2.multimesh = mm; mnode = n2
			if o.has("burst") and _burst_index(uuid) >= 0: burst_nodes[uuid] = {"mm": mm, "node": n1, "mask": n2, "k": _burst_index(uuid)}
		else:
			var n1 = MeshInstance3D.new(); n1.mesh = am; node = n1
			var n2 = MeshInstance3D.new(); n2.mesh = am; mnode = n2
		node.material_override = pair[0]; mnode.material_override = pair[1]
		if o.get("noAO", false) and pair.size() > 1 and pair[1] is ShaderMaterial: pair[1].set_shader_parameter("u_mask_noao", 1.0)   # (k8) engine userData.noAO: hidden from the GTAO pass (mask g = 0.5, t >= 86.385 only)
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if o.get("cast", true) and str(o["mat"]["type"]) != "MeshBasicMaterial" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mnode.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if A.has("nocast") and str(o["id"]).begins_with(str(A["nocast"])): node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF   # (v2) debug: --nocast <native id prefix>
		node.layers = 1; mnode.layers = 2
		# (st) blended FX volumes (additive, or blended + depthWrite false + noAO: the stage cones / pools) never touch the engine's mask: additive
		# blending leaves rtScene alpha (hero = .5) ~unchanged, and GTAO hides noAO meshes. Drawn opaque into the mask pass they occluded the heroes
		# (no hero exemption from the warm-plaster grade / pair grade, no AO) -> layer 0 = not in the mask pass. --fxmask 1 = old behaviour.
		var om = o["mat"]
		if A.get("fxmask", "0") != "1" and om.get("transparent", false) and not om.get("depthWrite", true) and (int(om.get("blending", 1)) == 2 or o.get("noAO", false)): mnode.layers = 0
		if om.get("fxlook", false) and A.get("fxlook", "1") == "1" and pair[0] is ShaderMaterial: fxlook_mats.append(pair[0]); pair[0].set_shader_parameter("u_fx_mask", svmask.get_texture())   # (st) LookPass colour terms on blended FX (_st_dbg)
		node.extra_cull_margin = 16384.0 if o.has("voidwall") else 64.0; mnode.extra_cull_margin = node.extra_cull_margin
		var xform = _xf(o["matrix"]); node.transform = xform; mnode.transform = xform
		root3d.add_child(node); root3d.add_child(mnode)
		if k < 0 and o.has("t_on"): node.visible = false; mnode.visible = false   # (k8ground) not in this export: hidden unless a behaviour shows it
		if k < 0 and omap != null and int(o.get("oracle", -1)) >= 0: node.visible = false; mnode.visible = false   # (drop) a first-half object this export never shows (chute, chant, cubes, ...): hidden unless a behaviour shows it
		var tr = tracks["objs"].get(uuid, {})
		if tr.has("m0"): node.transform = _xf(tr["m0"]); mnode.transform = node.transform
		if tr.has("mat0"): _apply_matvals(pair, tr["mat0"][0])
		objs[uuid] = {"nodes": [node, mnode], "rec": rec, "pair": pair, "tr": tr, "noAO": o.get("noAO", false)}   # (a2) noAO for the drop cull rule
		if str(o["mat"].get("key", "")).find("drawnstrip") >= 0:
			# causeway chunk saturation (turn.js roadState closure, same rule as the oracle path above): per-mesh material
			var x = float(o["matrix"][12]); var seg = 0
			for j in SEGS.size():
				if x >= SEGS[j][0] - 0.01 and x < SEGS[j][1] - 0.01: seg = j
			objs[uuid]["seg"] = seg
			var own = [pair[0].duplicate(), pair[1].duplicate()]; node.material_override = own[0]; mnode.material_override = own[1]; objs[uuid]["pair"] = own
		if maps.has("objs") and maps["objs"].has(uuid):
			var own2 = [objs[uuid]["pair"][0].duplicate(), objs[uuid]["pair"][1].duplicate()]; node.material_override = own2[0]; mnode.material_override = own2[1]; objs[uuid]["pair"] = own2
			objs[uuid]["maps"] = maps["objs"][uuid]
	print("[native] %d native objects, %d oracle objects replaced" % [native_objs.size(), replaced.size()])

func _build_bhv() -> void:
	if A.get("bhv", "") != "native": return
	var uuid_of = {}
	for u in objs:
		if objs[u]["rec"].has("native"): uuid_of[str(objs[u]["rec"]["native"])] = u
	var hn = {}
	for H in heroes: hn[str(H.name)] = H
	var ctx = BHV.make_ctx(native_objs, uuid_of, {"world": WD, "hero_nodes": hn, "headless": false, "mblur": int(A.get("bhv_mblur", "1")), "drop_glob": A.get("drop_glob", "native"), "db_notrip": A.get("db_notrip", "0") == "1"})   # (a2) drop_glob   # (db) --db_notrip 1: the dance battle no-trip variant (FXB / CAST / db_bhv)
	if A.has("hero_src"): ctx["hero_src"] = A["hero_src"]   # engine = beams aim from the engine cast's recorded hands (pixel parity test)
	var sn = {}   # (dropfx) the smooth cast for drop_fx_bhv's anchors (posed before the behaviour in _process); --fx_src engine = engine points
	for S in smooth_heroes: sn[str(S.id) if str(S.get("id")) != "" else str(S.name).trim_prefix("smooth_")] = S   # (dropfx) by character id (node names get de-duplicated)
	ctx["smooth_nodes"] = sn
	if A.has("fx_src"): ctx["fx_src"] = A["fx_src"]
	if A.has("max_plug"): ctx["max_plug"] = A["max_plug"]   # (fm3) drop_fx_bhv cable: hand_r | hand_l | pre
	bhv_mods = BHV.modules()
	for m in bhv_mods: m.setup(ctx)
	bhv_S = SState.new()
	if A.get("plates", "native") == "native":
		plates = preload("res://builders/act3/plates_ui.gd").new(); plates.build(svfinal, "res://data/turn_plates")
	if A.get("ui", "1") == "1":   # (v2fx) the verse-2 crosshair (R.cross ui2d), drawn after the post chain like the plates
		reticle = preload("res://addons/playthru/behaviour/reticle_layer.gd").new(); reticle.name = "RETICLE"; svfinal.add_child(reticle); reticle.setup(svfinal.size)
	for u in objs:
		if objs[u]["rec"].has("native"): objs[u]["nid"] = str(objs[u]["rec"]["native"])
	var cov = 0
	for m in bhv_mods: cov += m.covers().size()
	print("[bhv] native behaviour: modules %s, %d objects covered" % [bhv_mods.map(func(m): return m.name()), cov])

func _burst_index(uuid: String) -> int:
	if not bursts.has("s") or bursts["s"].is_empty(): return -1
	var s0: Array = bursts["s"][0]
	for k in s0.size():
		if s0[k]["uuid"] == uuid: return k
	return -1

# ------------------------------------------------------------------ heroes (bake-off cast, v7 flags passed on the command line)
func _build_heroes() -> void:
	hero_parent = Node3D.new(); hero_parent.name = "Heroes"; hero_parent.set_script(load("res://look/hero_parent.gd")); sv3d.add_child(hero_parent)
	var sj = JSON.parse_string(FileAccess.get_file_as_string(P(COMMON + "/scene_82_86.json")))
	for h in ["max", "charlie", "jade"]:
		var H = load("res://scripts/hero.gd").new(); H.name = h
		hero_parent.add_child(H); H.setup(h, P(COMMON), sj); heroes.append(H)
	# look: engine hero material (MeshStandard roughness 0.75 + hero fill/rim, colour-script exempt) on bodies, straps, hair;
	# guitars keep a plain lit material (the engine does not hero-patch them, so the colour script grades them).
	for H in heroes:
		var gnodes = []
		if H.guitar != null: gnodes = H.guitar.find_children("*", "MeshInstance3D", true, false)
		for mi in H.find_children("*", "MeshInstance3D", true, false):
			var is_g = gnodes.has(mi)
			_hero_look(mi, not is_g)
	if drop_heroes == "smooth": _build_smooth_heroes()   # (smooth)

# (smooth) the act-3 smooth cast: same hero look as the bake-off cast (bodies hero-lit + hero mask incl. the k8 pair-grade bit; the
# instrument props keep a plain lit material); posed in _process from DROP_T0 only.
func _build_smooth_heroes() -> void:
	var dir = P(A.get("smooth_cast", "../act3_cast/cast"))
	for h in ["max", "charlie", "jade"]:
		var S = load("res://addons/playthru/character/character.gd").new(); S.name = "smooth_" + h
		hero_parent.add_child(S); S.load_config(dir.path_join(h + ".json")); S.visible = false; smooth_heroes.append(S)
		var props = []
		if S.instrument != null: props = S.instrument.find_children("*", "MeshInstance3D", true, false)
		for mi in S.find_children("*", "MeshInstance3D", true, false):
			if mi.top_level and mi.name == "strap": continue   # rebuilt every frame (ImmediateMesh): keeps its own material
			_hero_look(mi, not props.has(mi))
		for mi2 in S.find_children("*", "MeshInstance3D", true, false):
			if mi2.layers != 2 or mi2.mesh == null: continue
			for sidx in mi2.mesh.get_surface_count():
				var mm = mi2.get_surface_override_material(sidx)
				if mm is ShaderMaterial and float(mm.get_shader_parameter("u_mask_val")) > 0.5: mm.set_shader_parameter("u_mask_hero", 1.0)
	if A.has("smooth_bugs"):   # (db) --smooth_bugs DIR: extra playthru characters (the five bug dancers), ids from DIR/cast_list.json; plain lit (not hero-masked)
		var bdir = P(A["smooth_bugs"])
		for bid in JSON.parse_string(FileAccess.get_file_as_string(bdir.path_join("cast_list.json")))["ids"]:
			var Sb = load("res://addons/playthru/character/character.gd").new(); Sb.name = "smooth_" + str(bid)
			hero_parent.add_child(Sb); Sb.load_config(bdir.path_join(str(bid) + ".json")); Sb.visible = false; smooth_heroes.append(Sb)
			for mi in Sb.find_children("*", "MeshInstance3D", true, false): _hero_look(mi, false)
			# (db) the firefly glb's KHR point light "LampLight" (RIG) blew the whole battle out to white/gold (db1, cdb2): off unless --db_bug_lights 1
			if A.get("db_bug_lights", "0") != "1":
				for lt in Sb.find_children("*", "Light3D", true, false): lt.visible = false; lt.light_energy = 0.0
	print("[smooth] act-3 smooth cast from %s: %d heroes" % [dir, smooth_heroes.size()])

func _hero_look(mi: MeshInstance3D, hero: bool) -> void:
	if mi.mesh == null or mi.has_meta("look_done"): return
	mi.set_meta("look_done", true)
	var dupe = MeshInstance3D.new(); dupe.mesh = mi.mesh; dupe.skin = mi.skin; dupe.transform = mi.transform; dupe.set_meta("look_done", true)
	for k in mi.mesh.get_surface_count():
		var src: Material = mi.get_active_material(k)
		var dbl = src is BaseMaterial3D and src.cull_mode == BaseMaterial3D.CULL_DISABLED
		var m = ShaderMaterial.new(); m.shader = _shader("world", ["HERO"] if hero else [], 2 if dbl else 0)
		var mm = ShaderMaterial.new(); mm.shader = _shader("world", ["MASK"], 2 if dbl else 0)
		mm.set_shader_parameter("u_mask_val", 1.0 if hero else 0.0)
		if src is BaseMaterial3D:
			var c: Color = src.albedo_color.srgb_to_linear()
			m.set_shader_parameter("u_color", Vector3(c.r, c.g, c.b))
			if src.albedo_texture != null: m.set_shader_parameter("u_use_map", true); m.set_shader_parameter("u_map", src.albedo_texture)
			m.set_shader_parameter("u_rough", 0.75 if hero else src.roughness)
			m.set_shader_parameter("u_metal", 0.0 if hero else src.metallic)
		mi.set_surface_override_material(k, m)
		dupe.set_surface_override_material(k, mm)
	mi.layers = 1
	dupe.layers = 2; dupe.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.add_sibling(dupe)
	if mi.skeleton != NodePath(""): dupe.skeleton = mi.skeleton

# ------------------------------------------------------------------ plan: one Godot frame per motion-blur sub-frame of the reference
func _build_plan() -> void:
	var nsub = int(A.get("nsub", "8"))
	var calls: Array = fcam["calls"]
	var pre = int(A.get("preroll", "6"))
	# --frames a:b (contiguous) or k1,k2,... (stills: each gets its own pre-roll)
	var ranges = []
	var fs: String = A.get("frames", "0:150")
	if fs.find(",") >= 0 or fs.find(":") < 0:
		for x in fs.split(","): ranges.append([int(x), int(x) + 1])
	else:
		var fr = fs.split(":"); ranges.append([int(fr[0]), int(fr[1])])
	for rg in ranges:
		var a = rg[0]; var b = rg[1]
		# pre-roll (springs / IK / physics warm-up): plain frames at 30 fps before the first planned frame
		var c0 = _subs(calls[a], 1)[0]
		for j in range(pre, 0, -1):
			for i in nsub: plan.append({"k": a, "i": -1, "n": nsub, "t": float(calls[a]["t"]) - j / 30.0 + i * 0.33 / 30.0 / nsub, "cam": c0["cam"], "warm": true})
		for k in range(a, b):
			var subs = _subs(calls[k], nsub)
			for i in subs.size(): plan.append({"k": k, "i": i, "n": subs.size(), "t": float(subs[i]["t"]), "cam": subs[i]["cam"]})
	T0 = float(plan[0]["t"]); hero_parent.T0 = T0

func _subs(call: Dictionary, nsub: int) -> Array:
	var s = []
	for x in call["log"]:
		if x["k"] == "sub" and x["mode"] == "sub": s.append(x)
	if s.is_empty():
		for x in call["log"]:
			if x["k"] == "final": s.append(x); break
	if s.is_empty():   # (a2) a frame the engine drew no 3D pass for (world_a2 from 93.0: the dance video insert): synthetic sub-frame times
		# at the export's shutter (8 x 0.33 / 30), placeholder camera = the export's first one (the behaviour sets S.cam: --bhv native)
		var c0 = _subs(fcam["calls"][0], 1)[0]["cam"]
		for i in nsub: s.append({"k": "sub", "mode": "sub", "t": float(call["t"]) + i * 0.33 / 30.0 / nsub, "cam": c0})
	if nsub == 1: return [s[0]]
	return s

# ------------------------------------------------------------------ per frame
func _process(_dt: float) -> void:
	if pending != "":
		svfinal.get_texture().get_image().save_png(pending)
		if not A.has("mode"): svmask.get_texture().get_image().save_png(pending.get_base_dir().path_join("m" + pending.get_file().substr(1)))
		pending = ""
	step += 1
	if step >= plan.size():
		print("[look] done"); get_tree().quit(); return
	var p: Dictionary = plan[step]
	var t: float = p["t"]
	if bhv_S != null:
		for H in heroes: H.pose_at(t)
		for S in smooth_heroes:   # (dropfx) the smooth cast is posed BEFORE the behaviour (drop_fx_bhv reads its hands / guitar)
			S.visible = t >= DROP_T0 - 1e-6
			if S.visible: S.pose_at(t)   # (sets visible from the config's hidden windows)
		bhv_S.clear(t)
		for m in bhv_mods: m.update(t, bhv_S)
		_set_camera(bhv_S.cam if not bhv_S.cam.is_empty() else p["cam"])
		_set_world(t, int(p["k"]), int(p["i"]))
		if step % 240 == 0: print("[bhv] t %.3f: %s" % [t, bhv_stats])
	else:
		_set_camera(p["cam"])
		_set_world(t, int(p["k"]), int(p["i"]))
		for H in heroes: H.pose_at(t)
	_st_dbg()
	if drawn != null: drawn.update(t)   # (drawn) after world / look / heroes of this sub-frame
	if t >= DROP_T0 - 1e-6 and drop_heroes != "godot":   # (drop) the Godot cast has no act3.drop motion yet
		for H in heroes: H.visible = false
	for S in smooth_heroes:   # (smooth) the act-3 smooth cast takes over at the drop
		if t < DROP_T0 - 1e-6: S.visible = false
		elif bhv_S == null: S.visible = true; S.pose_at(t)   # (dropfx) with --bhv native: already posed (and its visibility set) before the behaviour
		# (drop3) pose_at owns visibility from the drop on: its config "hidden" windows (Jade in the LZ insert 89.284-90.105) were overwritten here
	# accumulation: clear on the first sub-frame of every output frame
	var i = int(p["i"])
	if i <= 0: svacc.render_target_clear_mode = SubViewport.CLEAR_MODE_ONCE
	accum_mat.set_shader_parameter("u_inv_n", 1.0 / float(p["n"]) if i >= 0 else 1.0)
	if i == int(p["n"]) - 1:
		_set_ui(int(p["k"]))
		pending = out_dir.path_join(("f%04d.png" % int(p["k"])) if not A.has("mode") else ("f%04d_%s.png" % [int(p["k"]), A["mode"]]))

# (st) debug single-term A/B (defaults unchanged): --stdbg nocs / nocone / nopool (any combination), applied after the world / look of the sub-frame
func _st_dbg() -> void:
	if not fxlook_mats.is_empty():   # (st) copy this sub-frame's LookPass pair grade / split tone onto the blended FX (drawn after the post quad)
		var on = post_q != null and post_q.material_override == post_k8 and bool(post_k8.get_shader_parameter("u_look_on"))
		for fm in fxlook_mats:
			fm.set_shader_parameter("u_fxlook", on)
			if on:
				for kk in [["u_fx_pair_on", "u_pair_on"], ["u_fx_pair_amt", "u_pair_amt"], ["u_fx_pair_a", "u_pair_a"], ["u_fx_pair_b", "u_pair_b"], ["u_fx_prot_l", "u_prot_l"], ["u_fx_prot_sat", "u_prot_sat"], ["u_fx_split", "u_split"], ["u_fx_key", "u_key"], ["u_fx_fill", "u_fill"]]:
					fm.set_shader_parameter(kk[0], post_k8.get_shader_parameter(kk[1]))
	var dbg = str(A.get("stdbg", ""))
	if dbg == "": return
	if dbg.find("nocs") >= 0: final_mat.set_shader_parameter("uCsOn", 0.0)
	for pk in matpairs.keys():
		if (dbg.find("nocone") >= 0 and str(pk).begins_with("n:stfx_cone")) or (dbg.find("nopool") >= 0 and str(pk).begins_with("n:stfx_pool")):
			for pm in matpairs[pk]: pm.set_shader_parameter("u_opacity", 0.0)

func _set_ui(k: int) -> void:
	if reticle != null:   # (v2fx) crosshair state of this frame's last sub-frame (v2_fx_bhv)
		for m in bhv_mods:
			if m.has_method("cross_state") and reticle.apply(m.cross_state()):
				final_mat.set_shader_parameter("u_ui", reticle.get_texture()); final_mat.set_shader_parameter("u_ui_on", true); return
	if plates != null:   # (bhv) the overlay is the native plate layer (a child of svfinal, so it renders first), posed at the frame t
		var on = A.get("ui", "1") == "1" and plates.apply(float(fcam["calls"][clampi(k, 0, fcam["calls"].size() - 1)]["t"]))
		final_mat.set_shader_parameter("u_ui", plates.texture()); final_mat.set_shader_parameter("u_ui_on", on); return
	var f = WD + "/ui/u%04d.png" % k
	if A.get("ui", "1") == "1" and FileAccess.file_exists(f):
		final_mat.set_shader_parameter("u_ui", ImageTexture.create_from_image(Image.load_from_file(f))); final_mat.set_shader_parameter("u_ui_on", true)
	else: final_mat.set_shader_parameter("u_ui_on", false)

func _set_camera(c: Dictionary) -> void:
	var q = c["q"]; var pp = c["p"]
	var xf = Transform3D(Basis(Quaternion(q[0], q[1], q[2], q[3])), Vector3(pp[0], pp[1], pp[2]) / U)
	for cm in [cam, camm]:
		cm.global_transform = xf; cm.fov = float(c["fov"]); cm.near = float(c["near"]) / U; cm.far = float(c["far"]) / U
		cm.keep_aspect = Camera3D.KEEP_HEIGHT

func _fidx(t: float) -> Array:
	var f = (t - float(t_frames[0])) * 30.0
	var n = t_frames.size()
	f = clamp(f, 0.0, n - 1.0)
	var i0 = int(floor(f + 1e-6)); var i1 = min(i0 + 1, n - 1)
	return [i0, i1, f - i0]

func _lerpv(a, b, w: float):
	if a is Dictionary and b is Dictionary:
		var o = {}
		for k in a: o[k] = _lerpv(a[k], b[k], w) if b.has(k) else a[k]
		return o
	if a is Array:
		var o = []
		for j in a.size(): o.append(_lerpv(a[j], b[j], w))
		return o
	if (a is float or a is int) and (b is float or b is int): return lerp(float(a), float(b), w)
	return a

func _set_world(t: float, k: int, i: int) -> void:
	var fi = _fidx(t); var i0: int = fi[0]; var i1: int = fi[1]; var w: float = fi[2]
	var g0: Dictionary = tracks["glob"][i0]; var g1: Dictionary = tracks["glob"][i1]
	var SG = bhv_S.glob if bhv_S != null and not bhv_S.glob.is_empty() else null
	var G = func(path: Array):
		if SG != null:
			var x = SG
			for key in path: x = x[key]
			return x
		var a = g0; var b = g1
		for key in path: a = a[key]; b = b[key]
		return _lerpv(a, b, w)
	var RS = RenderingServer
	RS.global_shader_parameter_set("g_flat", G.call(["G", "uFlat"]))
	RS.global_shader_parameter_set("g_value_keep", G.call(["G", "uValueKeep"]))
	RS.global_shader_parameter_set("g_paint_r", G.call(["G", "uPaintR"]))
	RS.global_shader_parameter_set("g_paint_w", G.call(["G", "uPaintW"]))
	RS.global_shader_parameter_set("g_paint_c", _v3(G.call(["G", "uPaintC"])))
	RS.global_shader_parameter_set("g_accent", G.call(["PAINT_U", "uAccent"]))
	RS.global_shader_parameter_set("g_hero_fill", G.call(["HERO_U", "uHeroFill"]))
	RS.global_shader_parameter_set("g_hero_rim", G.call(["HERO_U", "uHeroRim"]))
	RS.global_shader_parameter_set("g_rim_col", _v3(G.call(["HERO_U", "uRimCol"])))
	RS.global_shader_parameter_set("g_time", t)
	if A.has("dbg"): print("[dbg] t %.4f flat %s vk %s accent %s envInt %s amb %s" % [t, G.call(["G", "uFlat"]), G.call(["G", "uValueKeep"]), G.call(["PAINT_U", "uAccent"]), G.call(["envInt"]), env.ambient_light_energy])
	var sd = _v3(G.call(["env", "uSunDir"])).normalized()
	RS.global_shader_parameter_set("g_sun_dir", sd)
	# post params
	var par = func(k2): return G.call(["params", k2])
	post_mat.set_shader_parameter("u_atmos", par.call("atmos")); post_mat.set_shader_parameter("u_dist_offset", par.call("distOffset"))
	post_mat.set_shader_parameter("u_rays", par.call("rays")); post_mat.set_shader_parameter("u_dof", par.call("dof")); post_mat.set_shader_parameter("u_focus", par.call("focus"))
	for k2 in ["uDensity", "uHeightFall", "uSeaY"]:
		post_mat.set_shader_parameter({"uDensity": "u_density", "uHeightFall": "u_height_fall", "uSeaY": "u_sea_y"}[k2], G.call(["atmos", k2]))
	env.ssao_enabled = false
	post_mat.set_shader_parameter("u_ao", float(par.call("ao")) * float(A.get("ao_k", "0.8")))
	post_mat.set_shader_parameter("u_ao_scale", float(A.get("ao_scale", "1.25")))
	post_mat.set_shader_parameter("u_noise_seed", float(step % 64))
	bloom_comp.set_shader_parameter("u_strength", float(par.call("bloom")) * float(A.get("glow_k", "1.0")))
	bloom_comp.set_shader_parameter("u_radius", float(G.call(["bloom", "r"])))
	bloom_hp.set_shader_parameter("u_th", float(G.call(["bloom", "th"])))
	env.ambient_light_energy = 1.0
	var mode = A.get("mode", "full")
	if mode == "noatmos" or mode == "nopost": post_mat.set_shader_parameter("u_atmos", 0.0); post_mat.set_shader_parameter("u_rays", 0.0)
	if mode == "noao" or mode == "nopost": post_mat.set_shader_parameter("u_ao", 0.0)
	if mode == "nopost" or mode.find("0") >= 0: post_mat.set_shader_parameter("u_dof", 0.0); bloom_comp.set_shader_parameter("u_strength", 0.0); post_mat.set_shader_parameter("u_atmos", 0.0); post_mat.set_shader_parameter("u_rays", 0.0); post_mat.set_shader_parameter("u_ao", 0.0)
	skymat.set_shader_parameter("u_env_int", float(G.call(["envInt"])))
	if A.get("mode", "").find("amb0") >= 0: skymat.set_shader_parameter("u_env_int", 0.0); skymat.set_shader_parameter("u_hemi_i", 0.0)
	if A.get("mode", "").find("env0") >= 0: skymat.set_shader_parameter("u_env_int", 0.0)   # (v2look) single-term A/B: IBL off
	# final pass
	for k2 in ["uTone", "uExposure", "uFlatGain", "uVignette", "uGrain", "uGrade", "uSat", "uContrast", "uCsOn", "uCsSat", "uCsTintAmt", "uCsKeepAmt", "uCsProtL", "uCsProtSat", "uK8Lift"]:
		if (SG if SG != null else g0)["fin"].has(k2): final_mat.set_shader_parameter(k2, float(G.call(["fin", k2])))
	final_mat.set_shader_parameter("uCsTint", _v3(G.call(["fin", "uCsTint"])))
	final_mat.set_shader_parameter("uTime", float(g0["fin"]["uTime"]) if SG == null else float(fcam["calls"][clampi(k, 0, fcam["calls"].size() - 1)]["t"]))   # the engine's final pass runs at the FRAME time (grain / dither seed); (bhv) = the output frame's t   # the engine's final pass runs at the frame time (grain seed)
	# r5 column cull (constant over the shot)
	var r5k = str((SG if SG != null else g0)["r5"]["n"]) + ":" + str((SG if SG != null else g0)["r5"]["h"]).md5_text() + str((SG if SG != null else g0)["r5"]["a"]).md5_text()   # (v2) re-set when the shot's column-cull list changes (verse 2: keep M1 per shot)
	if get_meta("r5set", "") != r5k:
		set_meta("r5set", r5k)
		var r5 = (SG if SG != null else g0)["r5"]; var aa = []; var hh = PackedFloat32Array()
		for j in 64:
			aa.append(Vector4(r5["a"][j][0], r5["a"][j][1], r5["a"][j][2], r5["a"][j][3]) if j < int(r5["n"]) else Vector4())
			hh.append(float(r5["h"][j]) if j < int(r5["n"]) else 0.0)
		for mi in matpairs:
			for p in matpairs[mi]:
				p.set_shader_parameter("u_r5n", int(r5["n"])); p.set_shader_parameter("u_r5a", aa); p.set_shader_parameter("u_r5h", hh)
	_set_k8(t, G, SG if SG != null else g0)   # (k8) the half-2 look (k08b + r5) for t >= 86.385; t < 86.385: switched off, the old path exactly
	# lights
	var SL = SG["lights"] if SG != null and SG.has("lights") else null
	for u in tracks["lights"]:
		var L = tracks["lights"][u]; var l0 = L["l"][i0]; var l1 = L["l"][i1]
		var inten = lerp(float(l0["i"]), float(l1["i"]), w)
		var lm0 = L["m"][i0]; var lm1 = L["m"][i1]; var lw = w
		if SL != null and SL.has(u):   # (bhv) native light state at t: {i, c, g, tg, m}
			l0 = SL[u]; l1 = SL[u]; inten = float(l0["i"]); lm0 = l0["m"]; lm1 = l0["m"]; lw = 0.0
		if _spot(u) != null: _set_spot(u, l0, l1, inten, lm0, lm1, lw); continue   # (st) three.js SpotLight (the stage spots) -> Godot SpotLight3D
		if l0["g"] != null:   # hemisphere
			skymat.set_shader_parameter("u_hemi_sky", _v3(l0["c"])); skymat.set_shader_parameter("u_hemi_ground", _v3(l0["g"])); skymat.set_shader_parameter("u_hemi_i", 0.0 if (A.get("mode", "").find("amb0") >= 0 or A.get("mode", "").find("hemi0") >= 0) else inten)   # (v2look) hemi0: hemi off
			continue
		if inten <= 0.0 or l0["tg"] == null: continue
		var m0 = lm0; var m1 = lm1
		var pos = _v3([m0[12], m0[13], m0[14]]).lerp(_v3([m1[12], m1[13], m1[14]]), lw)
		var tg = _v3(l0["tg"]).lerp(_v3(l1["tg"]), lw)
		var lt: DirectionalLight3D = sun if bool(light_uuid.get(u, _is_sun(u))) else fill
		lt.light_color = Color(l0["c"][0], l0["c"][1], l0["c"][2]).linear_to_srgb(); lt.light_energy = inten / PI   # Godot light colours are sRGB
		var md = A.get("mode", "")
		if A.has("dbg"): print("[dbg] light %s sun=%s pos %s tg %s energy %.3f -Z %s" % [u.substr(0, 8), lt == sun, pos, tg, lt.light_energy, -lt.global_transform.basis.z])
		if (md.find("sun0") >= 0 and lt == sun) or (md.find("fill0") >= 0 and lt == fill): lt.light_energy = 0.0
		if lt == sun:
			# the engine's sun shadow is an ortho box +-700 u around the light target (the heroes): beyond it nothing is shadowed.
			# Godot's PSSM covers camera distance instead: end the shadow where the engine's box ends along the view.
			var camp = cam.global_position * U
			sun.directional_shadow_max_distance = (camp.distance_to(tg) + float(A.get("shadow_box", "700"))) / U
			sun.directional_shadow_fade_start = 0.97
			if t >= 94.204 - 1e-6 and A.get("shadow_cull", "1") == "1":   # (v2) the engine's ortho shadow box: only casters inside it shadow (verse 2: low sun, long shadows)
				var pk = G.call(["k8", "K8M", "uK8PenK"]) if (SG != null and SG.has("k8")) or (g0.has("k8")) else null
				_shadow_box_cull(tg, pos, 5990.0 * 0.03 / (2.0 * float(pk)) if pk != null and float(pk) > 0.0 else 700.0)
		lt.global_transform = Transform3D(Basis.looking_at((tg - pos).normalized(), Vector3.UP if abs((tg - pos).normalized().y) < 0.99 else Vector3.RIGHT), Vector3.ZERO)
	# objects
	bhv_stats = {"native": 0, "oracle": 0}
	for u in objs:
		var O = objs[u]; var tr: Dictionary = O["tr"]
		if bhv_S != null and O.has("nid") and bhv_S.objs.has(O["nid"]):
			_apply_bhv(O, bhv_S.objs[O["nid"]], tr, i0); bhv_stats["native"] += 1; continue
		if tr.is_empty(): continue
		if bhv_S != null and (tr.has("m") or tr.has("mat") or tr.get("v", 1) is Array): bhv_stats["oracle"] += 1
		var v = tr.get("v", 1)
		var vis = (int(v[i0]) if v is Array else int(v)) == 1
		for n in O["nodes"]: n.visible = vis
		if tr.has("m") and vis:
			var a = tr["m"][i0]; var b = tr["m"][i1]
			if a != null and b != null:
				var xf = _xf(_lerpv(a, b, w)); xf.basis = xf.basis.orthonormalized() * Basis.from_scale(_xf(a).basis.get_scale().lerp(_xf(b).basis.get_scale(), w))
				for n in O["nodes"]: n.transform = xf
		if tr.has("mat") and vis:
			var ma = tr["mat"][i0]; var mb = tr["mat"][i1]
			if ma != null and mb != null: _apply_matvals(O["pair"], _lerpv(ma[0], mb[0], w) if ma[0].keys() == mb[0].keys() else ma[0])
	# (drop) drop_r5's per-frame world culls (cypresses / ruins / compose in the Room A lens box): hidden while the frame renders
	if t >= DROP_T0 - 1e-6 and (t < 94.204 - 1e-6 or A.get("drop_cull", "native") == "oracle"):   # (v2) act3.verse2 (94.204) has no lens-box culls (--drop_cull oracle: the dumped list of this export)
		for u in drop_cull:
			if objs.has(u):
				for n in objs[u]["nodes"]: n.visible = false
	# causeway chunk saturation (turn.js roadState) + texture swaps
	for u in objs:
		var O = objs[u]
		if O.has("seg"):
			var te: float = SEGS[O["seg"]][2]; var sat = 1.0
			if te > 0.0:
				var sn = round(te * 30.0) / 30.0; var ss = t - sn
				sat = 0.05 if ss < 0.0 else 0.05 + 0.95 * smoothstep(0.0, 0.35, ss)
			for p in O["pair"]: p.set_shader_parameter("u_strip_sat", sat)
		if O.has("maps") and not O.get("bhv_map", false):
			var key = O["maps"][i0]
			if key != null and O.get("mapkey", "") != key:
				O["mapkey"] = key
				var tx = _tex2(key)
				for p in O["pair"]: p.set_shader_parameter("u_map_n", tx); p.set_shader_parameter("u_map", tx)
	# bursts (exact sub-frame states)
	if not burst_nodes.is_empty():
		var bi = clamp(k * 8 + max(i, 0) - int(t_frames[0] * 30.0 - round(t_frames[0] * 30.0)), 0, bursts["s"].size() - 1)
		bi = _burst_step(t)
		var st: Array = bursts["s"][bi]
		for u in burst_nodes:
			var B = burst_nodes[u]; var s: Dictionary = st[B["k"]]
			var nid = objs[u].get("nid", "")
			if bhv_S != null and bhv_S.objs.has(nid) and bhv_S.objs[nid].has("inst"): _apply_bhv_inst(objs[u], B, bhv_S.objs[nid]); continue
			var n = int(s["n"]); var buf = PackedFloat32Array(); buf.resize(n * 16)
			var m: Array = s["m"]; var c = s["c"]
			for j in n:
				for r in 3:
					for cc in 4: buf[j * 16 + r * 4 + cc] = m[j * 16 + cc * 4 + r]
				buf[j * 16 + 12] = c[j * 3] if c != null else 1.0; buf[j * 16 + 13] = c[j * 3 + 1] if c != null else 1.0; buf[j * 16 + 14] = c[j * 3 + 2] if c != null else 1.0; buf[j * 16 + 15] = 0.0
			B["mm"].instance_count = n
			if n > 0: B["mm"].buffer = buf
			B["node"].visible = int(s["v"]) == 1 and n > 0; B["mask"].visible = B["node"].visible
			var pr = objs[u]["pair"]
			for p in pr:
				p.set_shader_parameter("u_emissive", _v3(s["em"]) * float(s["ei"])); p.set_shader_parameter("u_color", _v3(s["col"]))
				p.set_shader_parameter("u_inst", true)

## (bhv) one object's native state: visibility, matrix, material values, texture swap (bursts: _apply_bhv_inst)
func _apply_bhv(O: Dictionary, st: Dictionary, tr: Dictionary, i0: int) -> void:
	var vis = bool(st["v"]) if st.has("v") else ((int(tr["v"][i0]) if tr.get("v", 1) is Array else int(tr.get("v", 1))) == 1)
	for n in O["nodes"]: n.visible = vis
	if not vis: return
	if st.has("m"):
		var xf = _xf(st["m"])
		for n in O["nodes"]: n.transform = xf
	elif tr.has("m") and tr["m"][i0] != null:
		for n in O["nodes"]: n.transform = _xf(tr["m"][i0])
	if st.has("mat"): _apply_matvals(O["pair"], st["mat"])
	elif tr.has("mat") and tr["mat"][i0] != null: _apply_matvals(O["pair"], tr["mat"][i0][0])
	if st.has("inst") and O["nodes"][0] is MultiMeshInstance3D and not burst_nodes.has(O["rec"]["uuid"]):   # (a2) a behaviour-driven instanced object (e.g. the Room A conduit dashes)
		var I: Dictionary = st["inst"]; var m: PackedFloat32Array = I.get("m", PackedFloat32Array()); var n = m.size() / 16
		var mm: MultiMesh = O["nodes"][0].multimesh; var buf = PackedFloat32Array(); buf.resize(n * 16)
		for j in n:
			for r in 3:
				for cc in 4: buf[j * 16 + r * 4 + cc] = m[j * 16 + cc * 4 + r]
			var ic = I.get("c", null)   # (v2) per-instance colours (flowers)
			if ic != null: buf[j * 16 + 12] = ic[j * 3]; buf[j * 16 + 13] = ic[j * 3 + 1]; buf[j * 16 + 14] = ic[j * 3 + 2]; buf[j * 16 + 15] = 0.0
			else: buf[j * 16 + 12] = 1.0; buf[j * 16 + 13] = 1.0; buf[j * 16 + 14] = 1.0; buf[j * 16 + 15] = 0.0
		mm.instance_count = n
		if n > 0: mm.buffer = buf
	if st.has("map"):
		O["bhv_map"] = true
		var key: String = st["map"]
		if O.get("mapkey", "") != key:
			O["mapkey"] = key
			var tx = _ntex(key)
			for p in O["pair"]: p.set_shader_parameter("u_map_n", tx); p.set_shader_parameter("u_map", tx)

func _apply_bhv_inst(O: Dictionary, B: Dictionary, st: Dictionary) -> void:
	var I: Dictionary = st["inst"]; var n = int(I.get("n", 0))
	var m: PackedFloat32Array = I.get("m", PackedFloat32Array()); var c = I.get("c", null)
	var buf = PackedFloat32Array(); buf.resize(n * 16)
	for j in n:
		for r in 3:
			for cc in 4: buf[j * 16 + r * 4 + cc] = m[j * 16 + cc * 4 + r]
		buf[j * 16 + 12] = c[j * 3] if c != null else 1.0; buf[j * 16 + 13] = c[j * 3 + 1] if c != null else 1.0; buf[j * 16 + 14] = c[j * 3 + 2] if c != null else 1.0; buf[j * 16 + 15] = 0.0
	B["mm"].instance_count = n
	if n > 0: B["mm"].buffer = buf
	var vis = bool(st.get("v", true)) and n > 0
	B["node"].visible = vis; B["mask"].visible = vis
	for p in O["pair"]:
		if I.has("em"): p.set_shader_parameter("u_emissive", _v3(I["em"]) * float(I.get("ei", 1.0)))
		if I.has("col"): p.set_shader_parameter("u_color", _v3(I["col"]))
		p.set_shader_parameter("u_inst", true)

func _burst_step(t: float) -> int:
	var ts: Array = bursts["t"]; var best = 0; var bd = 1e9
	var guess = int(clamp((t - float(ts[0])) * 240.0, 0, ts.size() - 1))
	for j in range(max(0, guess - 24), min(ts.size(), guess + 24)):
		var d = abs(float(ts[j]) - t)
		if d < bd: bd = d; best = j
	return best

## (st) the stage spots (props.js P.spots: three.js SpotLight, castShadow false) as Godot SpotLight3D nodes, by light uuid (manifest
## type SpotLight). Same distance falloff in both renderers (pow(d, -decay) x (1 - (d / distance)^4)^2): Godot metres = engine / U, so
## energy = i x U^-decay (no 1/PI here: measured, see _set_spot). Angular falloff: three smoothstep(cos angle, cos angle(1 - penumbra)) ~ Godot
## 1 - rim^e, e = 1.97 (least squares for penumbra .45, angle .17-.2). Per-frame angle / penumbra / distance / decay from the record
## (bhv light keys angle, pen, dist, decay) else the manifest's.
var spot_nodes = {}
func _spot(u: String):
	if spot_nodes.has(u): return spot_nodes[u]
	spot_nodes[u] = null
	var man = JSON.parse_string(FileAccess.get_file_as_string(WD + "/manifest.json"))
	for L in man.get("lights", []):
		if str(L["uuid"]) == u and str(L["type"]) == "SpotLight":
			var n = SpotLight3D.new(); n.name = "Spot_" + u.substr(0, 8); n.shadow_enabled = false; n.light_specular = float(A.get("spot_spec", "1")); n.visible = false   # (st LOOK) --spot_spec: debug (spec .3 vs 1 at s90: mean |diff| 0.09; the acoustic hot stripe was the cast guitar, gone in the CAST update)
			spot_nodes[u] = {"n": n, "rec": L}
	return spot_nodes[u]
func _set_spot(u: String, l0: Dictionary, l1: Dictionary, inten: float, lm0, lm1, lw: float) -> void:
	var S = spot_nodes[u]; var n: SpotLight3D = S["n"]; var r: Dictionary = S["rec"]
	if inten <= 0.0 or l0.get("tg", null) == null or A.get("mode", "").find("spot0") >= 0: n.visible = false; return
	var pos = _v3([lm0[12], lm0[13], lm0[14]]).lerp(_v3([lm1[12], lm1[13], lm1[14]]), lw)
	var tg = _v3(l0["tg"]).lerp(_v3(l1["tg"] if l1.get("tg", null) != null else l0["tg"]), lw)
	var dec = float(l0.get("decay", r.get("decay", 2.0)))
	n.visible = true; n.light_color = Color(l0["c"][0], l0["c"][1], l0["c"][2]).linear_to_srgb()
	n.light_energy = inten * pow(U, -dec) * float(A.get("spot_k", "1"))   # NOT / PI (unlike sun / fill): A/B w_st1 vs w_st2 (native_stage_world.md 09:50): x PI matches the master's lit floors (Max pool floor 143 vs master 145; /PI 87); --spot_k debug multiplier
	n.spot_range = float(l0.get("dist", r.get("distance", 400.0))) / U; n.spot_attenuation = dec
	n.spot_angle = rad_to_deg(float(l0.get("angle", r.get("angle", 0.2)))); n.spot_angle_attenuation = 1.97
	var d = (tg - pos).normalized()
	n.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP if abs(d.y) < 0.99 else Vector3.RIGHT), pos / U)

func _is_sun(u: String) -> bool:
	var L = tracks["lights"][u]
	var sunish = false
	for x in L["l"]:
		if float(x["i"]) > 2.0: sunish = true
	light_uuid[u] = sunish
	return sunish

## (v2) emulate three.js's directional shadow camera (sun at target + sd * 3000 looking at the target, ortho +-ext, near 10, far 6000):
## an object casts only if its world AABB meets that box in light space (Godot's PSSM would shadow from everything in range: with the
## verse-2 sun at 11-18 deg, far props drew long bands the engine never has). Objects that do not cast at build are left alone.
func _shadow_box_cull(tg: Vector3, lpos: Vector3, ext: float) -> void:
	var fwd := (tg - lpos).normalized(); var up := Vector3.UP if absf(fwd.y) < 0.99 else Vector3.RIGHT
	var right := fwd.cross(up).normalized(); var up2 := right.cross(fwd)
	for u in objs:
		var O = objs[u]; var n0 = O["nodes"][0]
		if not O.has("cast0"): O["cast0"] = n0.cast_shadow
		if O["cast0"] == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or not n0.visible: continue
		var bb: AABB = n0.global_transform * n0.get_aabb()
		var mn := Vector3(1e30, 1e30, 1e30); var mx := -mn
		for c in 8:
			var q := (bb.get_endpoint(c) * U) - lpos
			var l := Vector3(q.dot(right), q.dot(up2), q.dot(fwd)); mn = mn.min(l); mx = mx.max(l)
		var inside := mx.x >= -ext and mn.x <= ext and mx.y >= -ext and mn.y <= ext and mx.z >= 10.0 and mn.z <= 6000.0
		n0.cast_shadow = O["cast0"] if inside else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

# ------------------------------------------------------------------ (a2) drop_r5.js world culls as a NATIVE rule (engine/checkpoints/native_drop_a2_world.md)
## setup-time rule of drop_r5 (hidden while every act3.drop frame renders): plain meshes (not instanced, not noAO, not Room A / prebattle)
## whose world AABB at build meets the lens box x 560..1060, z -340..-20, top above y 8, and narrower than 900; + the compose layer
## (root + s88), W.ruins (ruins_* + monument_*), the avenue cypresses with 560 < x < 1060. Replaces the dumped culls.json list (checked against it at build).
## Voxel-instance culls (InstancedMesh >= 2000 unnamed in the box): none in 86.4-94.2 (dump_culls), not ported.
func _drop_cull_rule() -> void:
	if A.get("drop_cull", "native") == "oracle": return
	var man = JSON.parse_string(FileAccess.get_file_as_string(WD + "/manifest.json"))
	var path_of := {}; var noao_of := {}
	for r in man["objs"]: path_of[r["uuid"]] = str(r["path"]); noao_of[r["uuid"]] = bool(r.get("noAO", false))
	var rule := {}
	for u in objs:
		var O = objs[u]; var rec = O["rec"]; var nid := str(rec.get("native", ""))
		var path := str(path_of.get(u, rec.get("path", "")))
		var x := float(rec["matrix"][12])
		if nid.begins_with("ruins_") or nid.begins_with("monument_") or nid.begins_with("compose_") or path.begins_with("compose/") or (nid.begins_with("avenue_") and x > 560.0 and x < 1060.0): rule[u] = true; continue
		if str(rec.get("kind", "mesh")) != "mesh" or O.get("noAO", false) or noao_of.get(u, false): continue
		if path.begins_with("prebattle/") or nid.begins_with("rooma_") or nid.begins_with("k8g_") or str(rec.get("name", "")).begins_with("r10_"): continue
		var n0 = O["nodes"][0]
		if not (n0 is MeshInstance3D) or n0.mesh == null: continue
		var bb: AABB = _xf(rec["matrix"]) * n0.mesh.get_aabb()
		var mn := bb.position; var mx := bb.end
		if mx.x > 560.0 and mn.x < 1060.0 and mx.z > -340.0 and mn.z < -20.0 and mx.y > 8.0 and (mx.x - mn.x) < 900.0: rule[u] = true
	var miss := 0; var extra := 0
	if not drop_cull.is_empty():
		for u in drop_cull:
			if objs.has(u) and not rule.has(u): miss += 1
		for u in rule:
			if not drop_cull.has(u): extra += 1
	print("[drop] native cull rule: %d objects (vs the dumped culls.json: %d listed in the scene, %d missing, %d extra)" % [rule.size(), drop_cull.size(), miss, extra])
	if A.get("drop_cull_dbg", "0") == "1":
		for u in rule: print("[drop] cull ", u, " ", objs[u]["rec"].get("native", path_of.get(u, "")), " listed=", drop_cull.has(u))
	drop_cull = rule

# ------------------------------------------------------------------ (k8) the half-2 look: engine look.js / env.js / paint.js / k08b.js / post.js r5
## globals, the post quad (post3d_k8 for t >= 86.385, post3d before), final-pass values IN EFFECT (glob.fin8), per-material k8 kinds.
## K = glob.k8 (oracle tracks: tools/dump_frames.mjs; native: builders/act3/look_k8.gd), lerped between frames by G like every glob key.
func _set_k8(t: float, G: Callable, gsrc: Dictionary) -> void:
	var RS = RenderingServer
	var on = t >= LK8.H2_T0 - 1e-6 and gsrc.get("k8", null) != null
	if not on:
		if post_q.material_override != post_mat: post_q.material_override = post_mat
		if has_meta("k8was"):   # a range that crosses back below 86.385 in one run: switch every k8 global off again
			remove_meta("k8was"); RS.global_shader_parameter_set("g_k8_on", 0.0); RS.global_shader_parameter_set("g_k8_sky", 0.0)
		return
	set_meta("k8was", true)
	if not has_meta("k8set"):   # material kinds (paint.js k8KindOf) + the hero mask channel, once
		set_meta("k8set", true)
		var nmat = {}
		for o in native_objs: nmat[str(o["id"])] = o["mat"]
		var todo = []   # [pair, material dict]: the shared pairs + the per-object copies (strip chunks, texture swaps)
		for mi in matpairs: todo.append([matpairs[mi], idx["mats"][mi] if mi is int else nmat.get(str(mi).substr(2), {})])
		for u in objs:
			var rec: Dictionary = objs[u]["rec"]
			todo.append([objs[u]["pair"], nmat.get(str(rec["native"]), {}) if rec.has("native") else idx["mats"][int(rec["mat"])]])
		for it in todo:
			var M: Dictionary = it[1]; var kind = LK8.kind_of(M); var hero = str(M.get("key", "")).find("|hero") >= 0
			for p in it[0]:
				if p == null: continue
				p.set_shader_parameter("u_k8kind", kind); p.set_shader_parameter("u_mask_hero", 1.0 if hero else 0.0)
				if str(M.get("key", "")).find("|k8grow") >= 0: p.set_shader_parameter("u_k8grow", 1.0); p.set_shader_parameter("u_k8stub", float(M.get("k8stub", 0.2)))
			if A.get("carve", "1") == "1" and M.has("carveU") and it[0].size() > 0 and it[0][0] != null:   # (k8, default on; --carve 0 = plain world paint) the carved slab faces: the CARVE variant of the world shader + its uniforms
				var cm: ShaderMaterial = it[0][0]; var CU: Dictionary = M["carveU"]
				if not cm.has_meta("k8carve"):
					cm.set_meta("k8carve", true); cm.shader = _shader("world", ["CARVE"], int(M.get("side", 0)))
				cm.set_shader_parameter("u_cv_sd", _ntex(str(CU["uCvSD"]))); cm.set_shader_parameter("u_cv_hatch", _ntex(str(CU["uCvHatch"])))
				cm.set_shader_parameter("u_cv_wh", Vector2(CU["uCvWH"][0], CU["uCvWH"][1])); cm.set_shader_parameter("u_cv_hx", Vector2(CU["uCvHX"][0], CU["uCvHX"][1]))
				for k3 in [["u_cv_backk", "uCvBackK"], ["u_cv_depth", "uCvDepth"], ["u_cv_bev", "uCvBev"], ["u_cv_key", "uCvKey"], ["u_cv_glow", "uCvGlow"], ["u_cv_gain", "uCvGain"],
						["u_cv_rain", "uCvRain"], ["u_cv_vox", "uCvVox"], ["u_cv_sdr", "uCvSDR"], ["u_cv_hatchk", "uCvHatchK"]]:
					cm.set_shader_parameter(k3[0], float(CU[k3[1]]))
				cm.set_shader_parameter("u_cv_key_dir", _v3(CU["uCvKeyDir"])); cm.set_shader_parameter("u_cv_key_col", _v3(CU["uCvKeyCol"]))
		for H in heroes:   # the Godot cast: hero-masked surfaces (u_mask_val 1) are heroes for the pair grade too
			for mi2 in H.find_children("*", "MeshInstance3D", true, false):
				if mi2.layers != 2 or mi2.mesh == null: continue
				for sidx in mi2.mesh.get_surface_count():
					var mm = mi2.get_surface_override_material(sidx)
					if mm is ShaderMaterial and float(mm.get_shader_parameter("u_mask_val")) > 0.5: mm.set_shader_parameter("u_mask_hero", 1.0)
	var K: Dictionary = G.call(["k8"])
	var M8: Dictionary = K["K8M"]; var U8: Dictionary = K["K8U"]
	RS.global_shader_parameter_set("g_k8_on", float(M8["uK8On"])); RS.global_shader_parameter_set("g_k8_rim", float(M8["uK8Rim"]))
	RS.global_shader_parameter_set("g_k8_rimcol", _v3(M8["uK8RimCol"])); RS.global_shader_parameter_set("g_k8_skyrimcol", _v3(M8["uK8SkyRimCol"]))
	RS.global_shader_parameter_set("g_k8_sky", float(U8["uK8"]))
	for k2 in [["g_k8_zen", "uK8Zen"], ["g_k8_hi", "uK8Hi"], ["g_k8_midsun", "uK8MidSun"], ["g_k8_midaway", "uK8MidAway"], ["g_k8_hzsun", "uK8HzSun"], ["g_k8_hzaway", "uK8HzAway"],
			["g_k8_cloudlit", "uK8CloudLit"], ["g_k8_cloudshade", "uK8CloudShade"], ["g_k8_suncol", "uK8SunCol"]]:
		RS.global_shader_parameter_set(k2[0], _v3(U8[k2[1]]))
	RS.global_shader_parameter_set("g_k8_cloudcov", float(U8["uK8CloudCov"])); RS.global_shader_parameter_set("g_k8_halo", float(U8["uK8Halo"]))
	# the post quad: same AO / atmos constants as post3d, the params IN EFFECT (look.js begin), the r5 DOF, the LookPass
	if post_q.material_override != post_k8: post_q.material_override = post_k8
	var pm: Dictionary = K["params"]; var D: Dictionary = K["dof"]; var LU: Dictionary = K["look"]
	for k2 in ["u_dist_offset", "u_density", "u_height_fall", "u_sea_y", "u_ao", "u_ao_scale", "u_noise_seed"]: post_k8.set_shader_parameter(k2, post_mat.get_shader_parameter(k2))
	post_k8.set_shader_parameter("u_atmos", float(pm["atmos"])); post_k8.set_shader_parameter("u_rays", float(pm["rays"]))
	post_k8.set_shader_parameter("u_ao", float(pm["ao"]) * float(A.get("ao_k8", "0.3")))   # (k8) fitted vs the engine A1 stills (ao_k8 0 / .25 / .4 / .8: world dE 2.87 / 2.85 / 2.88 / 3.03): its GTAO reads much weaker here than post3d's ao_k .8
	post_k8.set_shader_parameter("u_dof", float(pm["dof"]) if float(pm["dof"]) > 0.0001 else 0.0); post_k8.set_shader_parameter("u_focus", float(pm["focus"]))
	var r5dof = int(K.get("dofR5", 0)) == 1
	post_k8.set_shader_parameter("u_max_r", float(D["uMaxR"])); post_k8.set_shader_parameter("u_tilt", float(D.get("uTilt", 0.0)) if r5dof else 0.0)
	post_k8.set_shader_parameter("u_tilt_y", float(D.get("uTiltY", 0.5))); post_k8.set_shader_parameter("u_dof_prot_l", float(D.get("uProtL", 1e9)) if r5dof else 1e9)
	post_k8.set_shader_parameter("u_look_on", float(LU["uOn"]) > 0.5)
	for k2 in [["u_warm", "uWarm"], ["u_split", "uSplit"], ["u_volmax", "uVolMax"], ["u_fog_start", "uFogStart"], ["u_fog_dens", "uFogDens"], ["u_fog_fall", "uFogFall"],
			["u_fog_base", "uFogBase"], ["u_haze", "uHaze"], ["u_shaft", "uShaft"], ["u_fog_amb", "uFogAmb"], ["u_streak", "uStreak"], ["u_streak_thr", "uStreakThr"],
			["u_pair_on", "uPairOn"], ["u_pair_amt", "uPairAmt"], ["u_prot_l", "uProtL"], ["u_prot_sat", "uProtSat"], ["u_sky_gain", "uSkyGain"]]:
		post_k8.set_shader_parameter(k2[0], float(LU[k2[1]]))
	for k2 in [["u_sand", "uSand"], ["u_key", "uKey"], ["u_fill", "uFill"], ["u_fog_col", "uFogCol"], ["u_sun_c", "uSunC"], ["u_pair_a", "uPairA"], ["u_pair_b", "uPairB"]]:
		post_k8.set_shader_parameter(k2[0], _v3(LU[k2[1]]))
	post_k8.set_shader_parameter("u_shadow_on", 0.0)   # (k8) sun-shaft shadow map: not ported yet (fog lit everywhere)
	var mode = A.get("mode", "full")
	if mode == "noatmos" or mode == "nopost": post_k8.set_shader_parameter("u_atmos", 0.0); post_k8.set_shader_parameter("u_rays", 0.0); post_k8.set_shader_parameter("u_look_on", false)
	if mode == "noao" or mode == "nopost": post_k8.set_shader_parameter("u_ao", 0.0)
	if mode == "nopost" or mode.find("0") >= 0: post_k8.set_shader_parameter("u_dof", 0.0); post_k8.set_shader_parameter("u_atmos", 0.0); post_k8.set_shader_parameter("u_rays", 0.0); post_k8.set_shader_parameter("u_ao", 0.0); post_k8.set_shader_parameter("u_look_on", false)
	if mode == "nolook": post_k8.set_shader_parameter("u_look_on", false)
	if mode == "nodof": post_k8.set_shader_parameter("u_dof", 0.0)
	# final pass: the values in effect (vignette / grain / sat / contrast / lift nudged by the look, restored by the engine after the frame)
	var F8 = gsrc.get("fin8", null)
	if F8 != null:
		for k2 in ["uExposure", "uVignette", "uGrain", "uGrade", "uSat", "uContrast", "uCsOn", "uCsSat", "uCsTintAmt", "uCsKeepAmt", "uCsProtL", "uCsProtSat", "uK8Lift"]:
			if F8.has(k2): final_mat.set_shader_parameter(k2, float(G.call(["fin8", k2])))

