extends "res://viewer.gd"
# hair_motion: play an animation baked into the glb (retarget.py output) with the hair springs, render beauty + decal-mask passes.
# godot --path . -- --glb ANIM.glb --cfg CFG.json --out DIR [--look LOOK.json] [--spring spring_bones.json] [--f0 N --f1 M]
# CFG: {"clip": name or "", "t0": s, "t1": s, "fps": 30, "sim_fps": 60, "res": [960,540], "passes": ["beauty","mask","nohair"],
#       "cams": [{"name": "back", "yaw": 180, "pitch": 4, "dist": 6.0, "ty": 0.95, "fov": 20, "follow_tau": 0.25}],
#       "mask_tex": ABS png (jacket UV mask: G = back dot, R = lettering), "dump_bones": true}
# Output: DIR/<cam>/<pass>/f%04d.png (frame index from t0 at fps), DIR/bones_f%04d_f%04d.json (skin joint world matrices per frame).
# Animation and springs are stepped MANUALLY at sim_fps, so a chunk [f0, f1) fast-forwards from t = 0 and is bit-identical to a single run.
var cfg := {}
var ap: AnimationPlayer
var hair_mis: Array[MeshInstance3D] = []
var beauty_mats := {}   # MeshInstance3D -> Array[Material]
var mask_mats := {}
var env_mask: Environment
var tgt_s := Vector3.ZERO   # smoothed follow target (xz)

func _find_ap(n: Node):
	if n is AnimationPlayer and ap == null: ap = n
	for c in n.get_children(): _find_ap(c)

func _hips_world() -> Vector3:
	var i := skel.find_bone("Hips")
	return (skel.global_transform * skel.get_bone_global_pose(i)).origin

func _mask_materials():
	var mtex := ImageTexture.create_from_image(Image.load_from_file(cfg["mask_tex"]))
	var sh_j := Shader.new()
	sh_j.code = "shader_type spatial;\nrender_mode unshaded, cull_disabled;\nuniform sampler2D mask_tex : filter_linear_mipmap;\nvoid fragment() { vec3 m = texture(mask_tex, UV).rgb; ALBEDO = FRONT_FACING ? m : vec3(0.0); }\n"
	var mj := ShaderMaterial.new(); mj.shader = sh_j; mj.set_shader_parameter("mask_tex", mtex)
	var sh_b := Shader.new()
	sh_b.code = "shader_type spatial;\nrender_mode unshaded, cull_disabled;\nvoid fragment() { ALBEDO = vec3(0.0); }\n"
	var mb := ShaderMaterial.new(); mb.shader = sh_b
	var hair_variants := {}
	for mi in meshes:
		var bl: Array = []; var ml: Array = []
		for s in mi.mesh.get_surface_count():
			var m: Material = mi.get_surface_override_material(s)
			bl.append(m)
			var src := mi.mesh.surface_get_material(s)
			var n := src.resource_name if src else ""
			if n.begins_with("JadeJacket2"): ml.append(mj)
			elif mi in hair_mis and m is ShaderMaterial:
				# same hair shader (same coverage), but black and unlit
				var sm: ShaderMaterial = m
				if not hair_variants.has(sm.shader):
					var v := Shader.new()
					var code: String = sm.shader.code
					code = code.replace("if (A <= 0.004) discard;", "ALBEDO = vec3(0.0); EMISSION = vec3(0.0);\n\tif (A <= 0.004) discard;")
					v.code = code; hair_variants[sm.shader] = v
				var hm := ShaderMaterial.new(); hm.shader = hair_variants[sm.shader]
				for u in sm.shader.get_shader_uniform_list():
					hm.set_shader_parameter(u["name"], sm.get_shader_parameter(u["name"]))
				ml.append(hm)
			else: ml.append(mb)
		beauty_mats[mi] = bl; mask_mats[mi] = ml
	env_mask = Environment.new(); env_mask.background_mode = Environment.BG_COLOR; env_mask.background_color = Color.BLACK
	env_mask.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env_mask.ambient_light_color = Color.BLACK; env_mask.ambient_light_energy = 0.0
	env_mask.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED; env_mask.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env_mask.ssao_enabled = false; env_mask.ssil_enabled = false; env_mask.glow_enabled = false; env_mask.adjustment_enabled = false

func _set_pass(p: String):
	var mm: Dictionary = beauty_mats if p == "beauty" else mask_mats   # masktop uses mask materials
	for mi in meshes:
		var l: Array = mm[mi]
		for s in l.size(): mi.set_surface_override_material(s, l[s])
	for h in hair_mis: h.visible = p != "nohair"
	# aj11 garment bug: the black crop top pokes through the jacket back beside the dot. mask / nohair hide it (dot as designed);
	# "masktop" = hair on + top visible (what aj11 shows on screen).
	for mi in meshes:
		if mi.name.contains("JadeTop"): mi.visible = p in ["beauty", "masktop"]
	rig.visible = p == "beauty"
	cam.environment = null if p == "beauty" else env_mask

func _step(dt: float):
	if ap: ap.advance(dt)
	skel.advance(dt)
	await get_tree().process_frame   # springs process here (deferred skeleton update), once per substep
	var h := _hips_world(); h.y = 0.0
	tgt_s = tgt_s.lerp(h, 1.0 - exp(-dt / float(cfg.get("follow_tau", 0.25))))

var _post_bones: Array = []
var cap_mod = null
func _on_skel_updated():
	_post_bones = _bones_now()

func _bones_now() -> Array:
	var out := []
	for i in skel.get_bone_count():
		var t := skel.global_transform * skel.get_bone_global_pose(i)
		var b := t.basis
		out.append([b.x.x, b.x.y, b.x.z, b.y.x, b.y.y, b.y.z, b.z.x, b.z.y, b.z.z, t.origin.x, t.origin.y, t.origin.z])
	return out

func _ready():
	_parse()
	cfg = JSON.parse_string(FileAccess.get_file_as_string(args["cfg"]))
	E = ENV.duplicate(true); L = LOOK.duplicate(true)
	if args.has("look"): _merge_look(JSON.parse_string(FileAccess.get_file_as_string(args["look"])))
	var doc := GLTFDocument.new(); var st := GLTFState.new()
	if doc.append_from_file(args["glb"], st) != OK: push_error("glb load failed"); get_tree().quit(1); return
	root = doc.generate_scene(st); add_child(root); _collect(root); _find_ap(root)
	for mi in meshes:
		if mi.name.contains("Hair"): hair_mis.append(mi)
	skel.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
	if args.has("spring"): _setup_spring(JSON.parse_string(FileAccess.get_file_as_string(args["spring"])))
	cap_mod = load("res://capture_mod.gd").new(); skel.add_child(cap_mod)   # last modifier: sees post-spring poses
	_build_materials()
	env = Environment.new(); env.sky = Sky.new(); env.sky.sky_material = ProceduralSkyMaterial.new()
	var we := WorldEnvironment.new(); we.environment = env; add_child(we)
	rig = Node3D.new(); add_child(rig)
	key = _light(true); fill = _light(true); rim_l = _light(false); rim_r = _light(false)
	cam = Camera3D.new(); add_child(cam); cam.current = true
	cal_vp = SubViewport.new(); cal_vp.size = Vector2i(128, 128); cal_vp.own_world_3d = true; cal_vp.msaa_3d = Viewport.MSAA_DISABLED
	cal_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(cal_vp)
	var ccam := Camera3D.new(); ccam.environment = env; cal_vp.add_child(ccam); ccam.current = true
	if cfg.has("bg"): E["bg_out"] = cfg["bg"]
	_apply_env(); _apply_uniforms()
	await _calibrate_bg(_col(E["bg_out"]))
	_set_shapes({})
	_mask_materials()
	var res: Array = cfg.get("res", [960, 540]); get_window().size = Vector2i(res[0], res[1])
	var out: String = args["out"]
	var fps: float = cfg.get("fps", 30.0); var sim_fps: float = cfg.get("sim_fps", 60.0); var sub := int(round(sim_fps / fps)); var dt := 1.0 / sim_fps
	var t0: float = cfg["t0"]; var t1: float = cfg["t1"]
	var nf := int(floor((t1 - t0) * fps + 1e-6))
	var f0 := int(args.get("f0", "0")); var f1 := mini(int(args.get("f1", str(nf))), nf)
	var passes: Array = cfg.get("passes", ["beauty", "mask", "nohair"])
	if ap:
		var an: String = cfg.get("clip", "")
		if an == "" or not ap.has_animation(an): an = ap.get_animation_list()[0]
		ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		ap.play(an); ap.seek(0.0, true)
		print("anim ", an, " len ", ap.current_animation_length)
	# rest-frame bones (for CPU skinning sanity checks)
	var dump := {"names": [], "frames": {}}
	for i in skel.get_bone_count(): dump["names"].append(skel.get_bone_name(i))
	# fast-forward: t = 0 .. t0 + f0 / fps (springs settle in the first 1 s: the take starts from its own first pose)
	var settle := int(cfg.get("settle_steps", 60))
	for k in settle:
		skel.advance(dt); await get_tree().process_frame   # animation held at t = 0
	var h0 := _hips_world(); h0.y = 0.0; tgt_s = h0
	var steps0 := int(round(t0 * sim_fps)); var steps := int(round((t0 + f0 / fps) * sim_fps))
	for k in steps0: await _step(dt)
	# camera yaws are relative to the character's facing at t0 (cfg heading = number in deg, or "auto" = hips rotation from rest applied to +Z)
	var heading := 0.0
	if str(cfg.get("heading", "auto")) == "auto":
		var hb := skel.global_transform.basis * skel.get_bone_global_pose(skel.find_bone("Hips")).basis * (skel.global_transform.basis * skel.get_bone_global_rest(skel.find_bone("Hips")).basis).inverse()
		var fz := hb * Vector3(0, 0, 1); heading = rad_to_deg(atan2(fz.x, fz.z))
	else: heading = float(cfg["heading"])
	print("heading ", heading)
	for k in range(steps0, steps): await _step(dt)
	for c in cfg["cams"]: DirAccess.make_dir_recursive_absolute("%s/%s" % [out, c["name"]])
	for f in range(f0, f1):
		if f > f0:
			for k in sub: await _step(dt)
		if passes.is_empty():
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
		if cfg.get("dump_bones", true): dump["frames"][str(f)] = cap_mod.poses if not cap_mod.poses.is_empty() else _bones_now()
		for c in cfg["cams"]:
			var tg := Vector3(tgt_s.x, float(c.get("ty", 0.95)), tgt_s.z)
			var p := tg + _dir(heading + float(c["yaw"]), float(c.get("pitch", 4.0))) * float(c.get("dist", 6.0))
			cam.projection = Camera3D.PROJECTION_PERSPECTIVE; cam.keep_aspect = Camera3D.KEEP_HEIGHT; cam.fov = float(c.get("fov", 20.0))
			cam.near = 0.05; cam.far = 50.0
			cam.look_at_from_position(p, tg)
			rig.rotation = Vector3(0, deg_to_rad(heading + float(c["yaw"])), 0)
			for ps in passes:
				_set_pass(ps)
				if ps == "beauty": _select_ah_materials()
				var d := "%s/%s/%s" % [out, c["name"], ps]; DirAccess.make_dir_recursive_absolute(d)
				await get_tree().process_frame
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("%s/f%04d.png" % [d, f])
	if cfg.get("dump_bones", true):
		var fh := FileAccess.open("%s/bones_f%04d_f%04d.json" % [out, f0, f1], FileAccess.WRITE); fh.store_string(JSON.stringify(dump)); fh.close()
	print("capture calls ", cap_mod.calls, " empty ", cap_mod.poses.is_empty())
	print("done ", f0, "-", f1)
	get_tree().quit()
