extends RefCounted
## DRAWN LOOK for native_main (flag: --look drawn). Off by default: without the flag nothing here is loaded.
## Fable's drawn material (docs/art_direction_half2_world.md 5.4) + the world-completion system (section 9: f = fixture /
## graphite structure, g = function / colour; BLANK -> SKETCH -> FIXTURE -> FUNCTION -> LIVE; nothing changes unless a body acts
## on a beat). The reusable parts live in playthru (addons/playthru/drawn/: drawn.gdshaderinc, drawn_surface / outline / sky
## shaders, completion.gd, props_cypress.gd; README there). This file is the vibesong glue:
##   world   every lit world-shader material (look/shaders/world.gdshaderinc, not HERO / MASK / UNLIT) gets a DRAWN variant made at
##           runtime by text-patching the include at fixed anchors (no edits to the shared shader files): pop-up in vertex(), paper /
##           graphite / coloured pencil by (f, g) in fragment(), f encoded in ROUGHNESS for the line pass, hatching in light()
##   objects per-node instance uniforms drawn_base (f, g floor), drawn_cap (hold BLANK), drawn_hinge (pop-up plane), animated from
##           the events json "objects" (draw, ship, solve pop-up, "after" a field event reaches the object)
##   sea     sea.gdshader patched: cobalt -> teal body in coloured-pencil strokes over paper, glitter kept
##   sky     playthru drawn_sky.gdshader with a Poly Haven HDRI (CC0, bakeoff/drawn_dl/hdri), yawed so its sun sits on g_sun_dir
##   haze    aerial-perspective colour leans to the drawn sky tint (post3d patched for t < 86.385; post_k8 u_fog_col after)
##   lines   playthru drawn_outline.gdshader on a camera quad after the post quad: loose boiling SKETCH strokes -> one clean FIXTURE
##           line, per pixel from f; softer on the hero mask
##   paper   final.gdshader patched: the sheet's grain over the frame; colour-script desaturation OFF (colour = g)
##   voxels  the cypress avenue near the cast ("replace") hidden; smooth PlaythruCypress trees in their place (drawn_surface)
## Events: look/drawn/events_rooma.json (make_events_rooma.py, Fable's Room A cue table). --drawn_events PATH for another list;
## --drawn_static F,G = no events, (F, G) everywhere (look stills).
## Tuning args: --drawn_sky NAME (HDRI stem), --drawn_sky_gain, --drawn_rad_gain, --drawn_paper_lum, --drawn_line, --drawn_haze_k,
##   --drawn_paper (screen paper amount), --drawn_exposure, --drawn_novox 0 (keep voxel cypresses)

const Completion = preload("res://addons/playthru/drawn/completion.gd")
const Cypress = preload("res://addons/playthru/drawn/props_cypress.gd")
const Footsteps = preload("res://addons/playthru/drawn/footsteps.gd")   # (r12) dance COLOURS: on-beat footprints
const INC := "res://addons/playthru/drawn/shaders/drawn.gdshaderinc"
const DL := "../drawn_dl"   # relative to bakeoff/godot_native: downloads (gitignored): hdri/<stem>.hdr, paper/P001/...
const UU := 44.375

var M = null
var A := {}
var C: Completion
var cfg := {}
var paper_tex: Texture2D
var world_src := ""
var patched := {}            # original Shader -> drawn Shader (or null = not drawn)
var mats := {}               # patched world ShaderMaterials
var outline_mat: ShaderMaterial
var sky_mat: ShaderMaterial
var sea_mats := []
var yaw_done := false
var cyp := []
var groups := []             # [{nodes: [GeometryInstance3D], hinge, centre, steps, pop, hold_f}]
var ev_t := {}               # field-event tag -> [t0, origin, speed] (for object steps "after")
var static_fg := Vector2(-1, -1)
var k8_patched := false
var steps = null             # (r12) PlaythruDrawnFootsteps (events json "steps"), built on the first update (the cast exists then)
var raise_nodes := []        # (r12) world pieces that lie flat (BLANK) until a solve wave raises them (events json "raise")
var raise_done := false

func setup(main) -> void:
	M = main; A = main.A
	var t0 := Time.get_ticks_msec()
	if A.has("drawn_static"):
		var s: PackedStringArray = str(A["drawn_static"]).split(",")
		static_fg = Vector2(float(s[0]), float(s[1]) if s.size() > 1 else 0.0)
	var ef: String = A.get("drawn_events", "res://look/drawn/events_rooma.json")
	if not ef.begins_with("res://"): ef = M.P(ef)
	cfg = JSON.parse_string(FileAccess.get_file_as_string(ef)) if FileAccess.file_exists(ef) else {}
	C = Completion.new(); C.register()
	paper_tex = _paper()
	world_src = FileAccess.get_file_as_string("res://look/shaders/world.gdshaderinc")
	_patch_all()
	_sea(); _sky(); _haze(); _outline(); _final()
	if A.get("drawn_novox", "1") == "1": _replace_voxels()
	_events()
	print("[drawn] look on: %d world materials patched, %d sea, %d field events, %d object groups, %d trees replaced, %d ms" % [mats.size(), sea_mats.size(), C.events.size(), groups.size(), cyp.size(), Time.get_ticks_msec() - t0])

# ------------------------------------------------------------------ events
func _node_of(id: String):
	for u in M.objs:
		var O: Dictionary = M.objs[u]
		if O["rec"].has("native") and str(O["rec"]["native"]) == id: return O["nodes"][0]
	return null

func _box(ids: Array) -> AABB:
	var bb := AABB(); var first := true
	for id in ids:
		var n = _node_of(str(id))
		if n == null: continue
		var b: AABB = n.global_transform * n.get_aabb()
		bb = b if first else bb.merge(b); first = false
	return bb

func _events() -> void:
	if static_fg.x >= 0.0:
		C.base_f = static_fg.x; C.base_g = static_fg.y; return
	C.base_f = float(cfg.get("base_f", 0.0)); C.base_g = float(cfg.get("base_g", 0.0))
	for e in cfg.get("events", []):
		var p: Vector3
		if e.has("pos_of"):
			var bb := _box(e["pos_of"])
			if bb.size == Vector3.ZERO: push_warning("[drawn] event %s: no objects %s" % [e.get("tag", ""), e["pos_of"]]); continue
			p = bb.get_center()
		else: p = Vector3(e["pos"][0], e["pos"][1], e["pos"][2])
		var tint := Color(0, 0, 0)
		if e.has("tint"): tint = Color(e["tint"][0], e["tint"][1], e["tint"][2])
		C.add({"t0": e["t0"], "pos": p, "radius": e["radius"], "speed": e["speed"], "target": e["target"], "chan": e["chan"], "tint": tint,
			"spring": e.get("spring", false), "tag": e.get("tag", "")})
		var tag := str(e.get("tag", ""))
		if not ev_t.has(tag): ev_t[tag] = [float(e["t0"]), p, float(e["speed"])]
	for G in cfg.get("objects", []):
		var nodes := []
		for id in G["ids"]:
			var n = _node_of(str(id))
			if n != null and n.material_override != null and mats.has(n.material_override): nodes.append(n)
		if nodes.is_empty(): push_warning("[drawn] object group %s: nothing drawn-patched" % G.get("tag", "")); continue
		var bb := _box(G["ids"])
		groups.append({"nodes": nodes, "hinge": bb.position.y, "centre": bb.get_center(), "steps": G.get("steps", []), "pop": float(G.get("pop", -1.0)),
			"hold_f": bool(G.get("hold_f", false)), "tag": G.get("tag", "")})

static func _ease(x: float) -> float:
	x = clampf(x, 0.0, 1.0); return x * x * (3.0 - 2.0 * x)

static func _spring(tau: float) -> float:
	if tau <= 0.0: return 0.0
	var x := tau / 0.1; return 1.0 - exp(-5.0 * x) * cos(5.5 * x)

func _groups(t: float) -> void:
	for G in groups:
		var bf := 0.0; var bg := 0.0; var cap := 1e3
		for s in G["steps"]:
			var ts := float(s.get("t", 0.0))
			if s.has("after"):
				var E = ev_t.get(str(s["after"]), null)
				if E == null: continue
				ts = E[0] + (G["centre"] as Vector3).distance_to(E[1]) / maxf(E[2], 1e-3)
			var k := _ease((t - ts) / 0.12)
			if s.has("f"): bf = maxf(bf, float(s["f"]) * k)
			if s.has("g"): bg = maxf(bg, float(s["g"]) * k)
		var pop: float = G["pop"]
		if pop > 0.0:
			bf = maxf(bf, 0.5 * _spring(t - pop))
			if G["hold_f"] and t < pop: cap = 0.0
		elif G["hold_f"]:
			var first := 1e9
			for s in G["steps"]:
				if s.has("t") and s.has("f"): first = minf(first, float(s["t"]))
			if t < first: cap = 0.0
			else: cap = bf   # the object only shows what has been drawn on it
		for n in G["nodes"]:
			n.set_instance_shader_parameter("drawn_base", Vector2(bf, bg))
			n.set_instance_shader_parameter("drawn_cap", Vector2(cap, 1e3))
			n.set_instance_shader_parameter("drawn_hinge", G["hinge"] if pop > 0.0 else -1e6)

# ------------------------------------------------------------------ textures
func _paper() -> Texture2D:
	var f: String = M.P(DL).path_join("paper/P001/Paper001_1K-JPG_Displacement.jpg")
	var im := Image.load_from_file(f) if FileAccess.file_exists(f) else null
	if im == null:
		push_warning("[drawn] paper scan missing (%s): procedural grain" % f)
		var nz := FastNoiseLite.new(); nz.frequency = 0.05
		im = nz.get_seamless_image(512, 512)
	im.convert(Image.FORMAT_L8); im.generate_mipmaps()
	return ImageTexture.create_from_image(im)

# ------------------------------------------------------------------ world materials
func _patch_code(code: String) -> String:
	if code.find("world.gdshaderinc") < 0: return ""
	for d in ["#define MASK", "#define HERO", "#define UNLIT"]:
		if code.find(d) >= 0: return ""
	var w := world_src
	var a0 := "void vertex(){"
	var a1 := "  v_pw = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz * U;"
	var a2 := "  ALBEDO = dc * (1.0 - fl);"
	var a3 := "#ifdef HERO\n  { float nv"
	for a in [a0, a1, a2, a3]:
		if w.find(a) < 0: push_error("[drawn] world.gdshaderinc anchor moved (%s): drawn look not applied" % a.substr(0, 30)); return ""
	w = w.replace(a0, "#include \"%s\"\ninstance uniform vec2 drawn_base = vec2(0.0);\ninstance uniform vec2 drawn_cap = vec2(1000.0);\ninstance uniform float drawn_hinge = -1e6;\nuniform float drawn_gate = 1.0;\nvarying vec3 v_dp;\nvarying vec3 v_dn;\nvarying vec2 v_dfg;\nvarying float v_dfp;\n%s" % [INC, a0])
	w = w.replace(a1, "  if (drawn_hinge > -1e5) { vec3 dwp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; vec4 dtt; vec2 dfg0 = min(drawn_fg(vec3(dwp.x, drawn_hinge, dwp.z), drawn_base, dtt), drawn_cap);   // (drawn) pop-up\n" +
		"    dwp.y = drawn_hinge + (dwp.y - drawn_hinge) * drawn_pop(dfg0.x); VERTEX = (inverse(MODEL_MATRIX) * vec4(dwp, 1.0)).xyz; }\n" + a1)
	w = w.replace(a2, "  v_dp = v_pw / U; v_dn = v_nw; v_dfp = length(fwidth(v_dp)); vec4 dtint; v_dfg = min(drawn_fg(v_dp, drawn_base, dtint), drawn_cap);   // (drawn)\n" +
		"  dc = drawn_albedo(dc, v_dp, v_dn, v_dfg, v_dfp);\n" + a2)
	w = w.replace(a3, "  EMISSION = EMISSION * mix(1.0, smoothstep(0.25, 0.5, v_dfg.y), drawn_gate) + dtint.rgb * dtint.a * 0.9;   // (drawn) lamps work at FUNCTION; the front's hero tint\n" +
		"  ROUGHNESS = drawn_rough_code(v_dfg.x); SPECULAR = 0.0;   // (drawn) f -> the line pass\n" + a3)
	w += "\nvoid light(){ DIFFUSE_LIGHT += LIGHT_COLOR / PI * drawn_light(dot(NORMAL, LIGHT), ATTENUATION, v_dp, v_dn, v_dfg, v_dfp); }   // (drawn)\n"
	return code.replace("#include \"res://look/shaders/world.gdshaderinc\"", w)

func _patch_mat(m: ShaderMaterial) -> void:
	if m == null or m.shader == null: return
	if mats.has(m) and patched.get(m.get_meta("drawn_src", null), null) == m.shader: return
	var sh: Shader = m.shader
	if patched.values().has(sh): return
	if not patched.has(sh):
		var code := _patch_code(sh.code)
		if code == "": patched[sh] = null
		else:
			var ns := Shader.new(); ns.code = code; patched[sh] = ns
	if patched[sh] == null: return
	m.set_meta("drawn_src", sh)
	m.shader = patched[sh]
	m.set_shader_parameter("drawn_paper_tex", paper_tex)
	mats[m] = true

func _patch_all() -> void:
	for n in M.root3d.find_children("*", "GeometryInstance3D", true, false):
		if n.layers & 1 == 0: continue
		if n.material_override is ShaderMaterial: _patch_mat(n.material_override)

# ------------------------------------------------------------------ sea / sky / haze / lines / paper
func _sea() -> void:
	var src := FileAccess.get_file_as_string("res://look/shaders/sea.gdshader")
	var a := "  vec3 col = mix(body, skyColor(R, false), fr);"
	if src.find(a) < 0: push_error("[drawn] sea.gdshader anchor moved"); return
	src = src.replace("void vertex(){", "#include \"%s\"\nuniform vec3 drs_deep = vec3(0.012, 0.045, 0.30);\nuniform vec3 drs_near = vec3(0.02, 0.16, 0.30);\nuniform vec3 drs_sky = vec3(0.35, 0.55, 0.9);\nuniform float drs_paper_lum = 1.0;\nuniform float drs_cover = 0.8;\nvoid vertex(){" % INC)
	src = src.replace(a, a + "\n  { vec3 cob = mix(drs_deep, drs_near, 1.0 - smoothstep(150.0, 2500.0, dist)) * (0.85 + 0.3 * max(dot(N, g_sun_dir), 0.0));   // (drawn) cobalt far, teal near\n" +
		"    vec3 sea = mix(cob, drs_sky, fr * 0.45);\n" +
		"    vec2 fc = FRAGCOORD.xy; float tooth = dr_noise(vec2(fc.x * 0.035, fc.y * 0.55)) * 0.65 + dr_noise(vec2(fc.x * 0.11, fc.y * 1.3)) * 0.35;   // horizontal strokes\n" +
		"    float amt = drs_cover * (0.75 + 0.25 * (1.0 - clamp(dist / 6000.0, 0.0, 1.0)));\n" +
		"    float cov = smoothstep(1.0 - amt - 0.1, 1.0 - amt + 0.1, tooth);\n" +
		"    col = mix(drawn_paper_col * drs_paper_lum, sea, cov); }")
	var sh := Shader.new(); sh.code = src
	for n in M.root3d.find_children("*", "GeometryInstance3D", true, false):
		var m = n.material_override
		if m is ShaderMaterial and m.shader != null and m.shader.code.find("env.js makeSea") >= 0 and m.shader.code.find("#define MASK") < 0 and not sea_mats.has(m):
			m.shader = sh
			m.set_shader_parameter("drawn_paper_tex", paper_tex); m.set_shader_parameter("drs_paper_lum", float(A.get("drawn_paper_lum", "1.0")))
			sea_mats.append(m)

func _sky() -> void:
	var stem: String = A.get("drawn_sky", "kloofendal_48d_partly_cloudy_puresky")
	var f: String = M.P(DL).path_join("hdri/%s.hdr" % stem)
	var im := Image.load_from_file(f) if FileAccess.file_exists(f) else null
	if im == null: push_warning("[drawn] HDRI missing (%s): keeping the old sky" % f); return
	if im.get_format() != Image.FORMAT_RGBF: im.convert(Image.FORMAT_RGBF)
	sky_mat = M.skymat
	sky_mat.shader = load("res://addons/playthru/drawn/shaders/drawn_sky.gdshader")
	sky_mat.set_shader_parameter("u_hdri", ImageTexture.create_from_image(im))
	sky_mat.set_shader_parameter("u_gain", float(A.get("drawn_sky_gain", "0.55")))
	sky_mat.set_shader_parameter("u_rad_gain", float(A.get("drawn_rad_gain", "0.35")))
	sky_mat.set_shader_parameter("u_paper_lum", float(A.get("drawn_paper_lum", "1.0")))
	var sm: Image = im.duplicate(); sm.resize(256, 128, Image.INTERPOLATE_BILINEAR)
	var best := -1.0; var bu := 0.5; var bv := 0.25
	for y in 64:
		for x in 256:
			var c := sm.get_pixel(x, y); var l := c.r + c.g + c.b
			if l > best: best = l; bu = (x + 0.5) / 256.0; bv = (y + 0.5) / 128.0
	sky_mat.set_meta("sun_az", (bu - 0.5) * TAU)
	print("[drawn] sky %s: HDRI sun at u %.3f v %.3f (elev %.1f deg)" % [stem, bu, bv, 90.0 - bv * 180.0])

func _solve_yaw() -> void:
	if sky_mat == null or yaw_done: return
	if M.sun == null or not M.sun.is_inside_tree(): return
	var sd: Vector3 = M.sun.global_transform.basis.z.normalized()   # toward the sun (a DirectionalLight3D shines along -Z)
	var want: float = sky_mat.get_meta("sun_az")
	var best := 1e9; var by := 0.0
	for i in 3600:
		var yw := TAU * i / 3600.0; var c := cos(yw); var s := sin(yw)
		var r := Vector3(c * sd.x + s * sd.z, sd.y, -s * sd.x + c * sd.z)
		var e := absf(wrapf(atan2(r.x, -r.z) - want, -PI, PI))
		if e < best: best = e; by = yw
	sky_mat.set_shader_parameter("u_yaw", by); yaw_done = true
	print("[drawn] sky yaw %.1f deg (sun dir %s)" % [rad_to_deg(by), sd])

func _haze() -> void:
	var src := FileAccess.get_file_as_string("res://look/shaders/post3d.gdshader")
	var a := "    vec3 ins = skyBase(normalize(vec3(rd.x, max(rd.y, 0.0) * 0.25 + 0.015, rd.z)));"
	if src.find(a) < 0: push_error("[drawn] post3d anchor moved"); return
	src = src.replace("uniform float u_atmos = 0.5;", "uniform float u_atmos = 0.5;\nuniform vec3 u_drawn_haze = vec3(0.8, 0.86, 0.95);\nuniform float u_drawn_haze_k = 0.0;")
	src = src.replace(a, a + "\n    ins = mix(ins, u_drawn_haze, u_drawn_haze_k);   // (drawn)")
	var sh := Shader.new(); sh.code = src
	M.post_mat.shader = sh
	M.post_mat.set_shader_parameter("u_drawn_haze_k", float(A.get("drawn_haze_k", "0.8")))

func _outline() -> void:
	var q := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(1, 1); q.mesh = qm; q.name = "DrawnOutline"
	outline_mat = ShaderMaterial.new(); outline_mat.shader = load("res://addons/playthru/drawn/shaders/drawn_outline.gdshader")
	outline_mat.render_priority = M.post_mat.render_priority + 1
	outline_mat.set_shader_parameter("u_mask_tex", M.svmask.get_texture()); outline_mat.set_shader_parameter("u_use_mask", true)
	outline_mat.set_shader_parameter("u_strength", float(A.get("drawn_line", "0.85")))
	q.material_override = outline_mat; q.extra_cull_margin = 16384.0; q.position = Vector3(0, 0, -1)
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; q.layers = 1
	M.cam.add_child(q)

func _final() -> void:
	var src := FileAccess.get_file_as_string("res://look/shaders/final.gdshader")
	var a := "  COLOR = vec4(col, 1.0);"
	if src.find(a) < 0: push_error("[drawn] final.gdshader anchor moved"); return
	src = src.replace("uniform bool u_ui_on = false;", "uniform bool u_ui_on = false;\nuniform sampler2D u_paper : filter_linear_mipmap, repeat_enable;\nuniform float u_paper_amt = 0.0;\nuniform float u_paper_scale = 1.0;")
	src = src.replace(a, "  { float pg = texture(u_paper, frag / 900.0 * u_paper_scale).r; col *= mix(1.0, 0.93 + 0.14 * pg, u_paper_amt); }   // (drawn) the sheet\n" + a)
	var sh := Shader.new(); sh.code = src
	M.final_mat.shader = sh
	M.final_mat.set_shader_parameter("u_paper", paper_tex)
	M.final_mat.set_shader_parameter("u_paper_amt", float(A.get("drawn_paper", "0.6")))

# ------------------------------------------------------------------ near voxels -> smooth procedural props
func _replace_voxels() -> void:
	var want := {}
	for id in cfg.get("replace", []): want[str(id)] = true
	var green := Vector3(0.045, 0.13, 0.05); var brown := Vector3(0.16, 0.09, 0.05)
	var surf := load("res://addons/playthru/drawn/shaders/drawn_surface.gdshader")
	var mask_mat := StandardMaterial3D.new(); mask_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mask_mat.albedo_color = Color.BLACK
	var k := 0
	for u in M.objs:
		var O: Dictionary = M.objs[u]
		if not O["rec"].has("native") or not want.has(str(O["rec"]["native"])): continue
		var node: GeometryInstance3D = O["nodes"][0]; var mnode: GeometryInstance3D = O["nodes"][1]
		var bb: AABB = node.global_transform * node.get_aabb()
		node.layers = 0; mnode.layers = 0; node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var h := bb.size.y - 2.0 / UU
		var mesh := Cypress.mesh(h, 11 + k)
		var t := MeshInstance3D.new(); t.name = "drawn_cypress_%s" % O["rec"]["native"]; t.mesh = mesh
		var mf := ShaderMaterial.new(); mf.shader = surf; mf.set_shader_parameter("albedo", green); mf.set_shader_parameter("drawn_paper_tex", paper_tex)
		var mt := ShaderMaterial.new(); mt.shader = surf; mt.set_shader_parameter("albedo", brown); mt.set_shader_parameter("drawn_paper_tex", paper_tex)
		t.set_surface_override_material(0, mf); t.set_surface_override_material(1, mt)
		t.position = Vector3(bb.get_center().x, bb.position.y + 2.0 / UU, bb.get_center().z)
		t.rotation.y = k * 1.3
		t.layers = 1; t.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		M.sv3d.add_child(t)
		var nid := str(O["rec"]["native"])   # Jade coloured avenue_0..4 by hand in the walk (81.87-85.63): FUNCTION; the rest SKETCH
		t.set_instance_shader_parameter("drawn_base", Vector2(0.5, 0.5 if nid.begins_with("avenue_") and int(nid.split("_")[1]) < 5 else 0.0))
		var tm := MeshInstance3D.new(); tm.mesh = mesh; tm.material_override = mask_mat; tm.layers = 2; tm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		t.add_child(tm)
		t.set_meta("src", node); t.set_meta("h", h)
		cyp.append(t); k += 1

# ------------------------------------------------------------------ per (sub-)frame, after the world / look / heroes are set
func update(t: float) -> void:
	if steps == null and cfg.has("steps") and static_fg.x < 0.0:   # (r12)
		var sc: Dictionary = cfg["steps"].duplicate(true); var T := {}
		for k in sc.get("tints", {}):
			var v = sc["tints"][k]; T[k] = v if v is String else Color(v[0], v[1], v[2])
		sc["tints"] = T
		steps = Footsteps.new(); steps.setup(C, M.smooth_heroes, sc)
		print("[drawn] steps on: %d characters, window %s-%s, %d beats, %d prints" % [M.smooth_heroes.size(), sc.get("from"), sc.get("to"), steps.beats.size(), steps.prints.size()])
		for pr in steps.prints: print("[drawn] step print %s" % [pr])
	if not raise_done and cfg.has("raise") and static_fg.x < 0.0: _raise_setup()
	C.update(t)
	_groups(t)
	_solve_yaw()
	M.final_mat.set_shader_parameter("uCsOn", 0.0)
	_exposure()
	_sync_cyp()
	if M.post_q.material_override == M.post_k8:   # (k8) the half-2 post: haze toward the drawn sky, no pair grade on the world
		M.post_k8.set_shader_parameter("u_fog_col", Vector3(0.78, 0.84, 0.95))
	if sky_mat != null:
		var sk: Dictionary = cfg.get("sky", {})
		var c := 1.0
		if sk.has("t") and static_fg.x < 0.0:
			var w := _ease((t - float(sk["t"][0])) / maxf(float(sk["t"][1]) - float(sk["t"][0]), 1e-3))
			c = lerpf(float(sk["complete"][0]), float(sk["complete"][1]), w)
		sky_mat.set_shader_parameter("u_complete", c)
	outline_mat.set_shader_parameter("u_time", t)
	if (t >= 86.385 and not k8_patched) or M.step % 32 == 0: k8_patched = k8_patched or t >= 86.385; _patch_all()   # materials swapped after setup (texture swaps, k8 carve variants)

# (r12) puzzles RAISE the world: pieces in a ring round the room lie flat on the page (BLANK) until the solve wave reaches them
# (the wave is an ordinary f event with "spring": true in the events list). json "raise": {"centre": [x, y, z] m | "centre_of": [ids],
# "r0", "r1" (ring, m), "min_h" (m: only pieces at least this tall), "max_w" (m: skip huge ground / sea pieces)}
func _raise_setup() -> void:
	raise_done = true
	var R: Dictionary = cfg["raise"]
	var c: Vector3
	if R.has("centre_of"): c = _box(R["centre_of"]).get_center()
	else: c = Vector3(R["centre"][0], R["centre"][1], R["centre"][2])
	var grouped := {}
	for G in groups:
		for n in G["nodes"]: grouped[n] = true
	for n in M.root3d.find_children("*", "GeometryInstance3D", true, false):
		if n.layers & 1 == 0 or grouped.has(n) or not (n.material_override is ShaderMaterial) or not mats.has(n.material_override): continue
		var bb: AABB = n.global_transform * n.get_aabb()
		var d := Vector2(bb.get_center().x - c.x, bb.get_center().z - c.z).length()
		if d < float(R.get("r0", 20.0)) or d > float(R.get("r1", 60.0)): continue
		if bb.size.y < float(R.get("min_h", 1.0)) or maxf(bb.size.x, bb.size.z) > float(R.get("max_w", 40.0)): continue
		n.set_instance_shader_parameter("drawn_hinge", bb.position.y)
		raise_nodes.append(n)
	print("[drawn] raise: %d pieces lie flat in the ring %.0f-%.0f m round %s" % [raise_nodes.size(), float(R.get("r0", 20.0)), float(R.get("r1", 60.0)), c])

# exposure: a multiplier on whatever the shot sets (paper albedo is much lighter than the voxel beige)
var _exp_set := -1.0
var _exp_base := 0.6
func _exposure() -> void:
	var mul := float(A.get("drawn_exposure", "0.72"))
	var cur := float(M.final_mat.get_shader_parameter("uExposure"))
	if absf(cur - _exp_set) > 1e-6: _exp_base = cur   # the engine re-set it this frame (or never touched it)
	_exp_set = _exp_base * mul
	M.final_mat.set_shader_parameter("uExposure", _exp_set)

# the replacement trees follow their voxel source (placement + visibility change per shot)
func _sync_cyp() -> void:
	for t in cyp:
		var node: GeometryInstance3D = t.get_meta("src")
		t.visible = node.is_visible_in_tree()
		if not t.visible: continue
		var bb: AABB = node.global_transform * node.get_aabb()
		t.position = Vector3(bb.get_center().x, bb.position.y + 2.0 / UU, bb.get_center().z)
		var h: float = t.get_meta("h")
		t.scale = Vector3.ONE * clampf((bb.size.y - 2.0 / UU) / h, 0.01, 100.0)
