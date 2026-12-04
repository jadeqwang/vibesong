extends Node3D
## concepts r12 LOOKDEV SET (vibesong): the dance-battle stage as Jade approved it on concepts-r2 (2026-12-03), built standalone on
## the playthru runner (bakeoff/concepts_r12/godot; run config + shots from tools/make_run.py). Not the production battle world.
##   world   drawn (playthru drawn_surface / outline / sky): a paper ground, a stone cavea (stepped rows round the stage), a
##           colonnade + cypresses at the back; FIXTURE (f = 1) from the start (the amphitheatre was cleaned at the stage)
##   desk    real objects at the EDGES only: the stage is a giant masking-tape roll (deck = drawn paper), two giant books
##           (SYNTAX standing, MANUAL leaning) at the ends of the cavea (bakeoff/common/desk/*.glb, built by the Eraser/desk agent)
##   crowd   the rest of the string of lights (playthru PlaythruStringLights) draped along the row fronts: flaky flicker until
##           the bugs lock in, then a pulse on 2 and 4 (sync = mean lock of the five bugs)
##   bugs    the five stationery bugs (bakeoff/common/bugs/stationery/*.glb, real materials, no pencil lines) dancing the db1
##           battle takes; each is the DRAWER model (dust + stuck fault) until it locks onto the beat, then the BEFRIENDED model
##           (two characters per bug, swapped by the configs' "hidden" windows) with a colour burst at its feet
##   colour  dance COLOURS: on-beat footprints from the band, and from each bug once it is in time (playthru footsteps);
##           the unison at 116.915 sends one colour wave over the whole set
##   lines   real objects (band, bugs, desk objects, Eraser) are masked out of the pencil line pass (a mask viewport, layer 2)
## Options (runner --flags): --eraser 1 (the Eraser stands at the stage edge, size check), --lines 0, --sky NAME.

const Completion = preload("res://addons/playthru/drawn/completion.gd")
const Footsteps = preload("res://addons/playthru/drawn/footsteps.gd")
const Cypress = preload("res://addons/playthru/drawn/props_cypress.gd")
const Lights = preload("res://addons/playthru/prop/string_lights.gd")
const SURF := "res://addons/playthru/drawn/shaders/drawn_surface.gdshader"
const VS := "/home/jade/Documents/vibesong"
const DL := VS + "/bakeoff/drawn_dl"

const C0 := Vector3(31.7, 0.0, 11.0)     # stage centre (deck top, y = 0); the db1 battle line runs along x through it, seats at -z
const GROUND := -1.5                     # ground level = the tape roll's height below the deck
const ROWS := 11
const ROW_D := 0.95
const ROW_H := 0.45
const R_IN := 7.6
const ARC := 210.0                       # degrees of cavea, centred on -z
const BAR := [110.45, 112.066, 113.683, 115.303, 116.915, 118.525]
const LOCK := {"firefly": [113.683, 114.7], "beetle": [113.9, 115.0], "moth": [114.2, 115.4], "ladybug": [114.5, 115.6], "caterpillar": [114.9, 116.3]}
const TINT := {"max": [0.15, 0.75, 1.0], "charlie": [1.0, 0.62, 0.15], "jade": "rainbow",
	"ladybug": [0.95, 0.12, 0.1], "beetle": [0.55, 0.6, 0.7], "moth": [1.0, 0.82, 0.15], "caterpillar": [0.3, 0.8, 0.2], "firefly": [1.0, 0.75, 0.35]}
const UNISON := 116.915

var R = null           # the runner
var A := {}
var C: Completion
var F = null
var paper: Texture2D
var lights: Node3D
var mask_vp: SubViewport
var mask_cam: Camera3D
var outline_mat: ShaderMaterial
var bugs_ready := false
var beats: Array = []
var real_nodes: Array = []

func _ready() -> void:
	R = get_parent()
	A = R.A if R != null and "A" in R else {}
	C = Completion.new(); C.register()
	C.base_f = 1.0; C.base_g = 0.0
	paper = _paper()
	_env()
	_ground(); _cavea(); _back()
	_desk()
	_crowd()
	if str(A.get("eraser", "0")) == "1": _eraser()
	var tj = JSON.parse_string(FileAccess.get_file_as_string(VS + "/analysis/timing.json"))
	for b in tj["beat_grid"]["beats"]: beats.append(float(b["t"]) if b is Dictionary else float(b))
	C.add({"t0": UNISON, "pos": C0 + Vector3(0, -0.2, 0.3), "radius": 34.0, "speed": 11.0, "target": 0.7, "chan": "g", "tint": Color(1.0, 0.55, 0.85), "tag": "sync_wave"})
	if R.clock != null: R.clock.ticked.connect(_tick)
	print("[set] built: %d bulbs, rows %d, ground %.1f" % [lights.count, ROWS, GROUND])

# ------------------------------------------------------------------ materials
func _paper() -> Texture2D:
	var f := DL + "/paper/P001/Paper001_1K-JPG_Displacement.jpg"
	var im := Image.load_from_file(f) if FileAccess.file_exists(f) else null
	if im == null:
		var nz := FastNoiseLite.new(); nz.frequency = 0.05; im = nz.get_seamless_image(512, 512)
	im.convert(Image.FORMAT_L8); im.generate_mipmaps()
	return ImageTexture.create_from_image(im)

func _drawn(col: Color, emis := Color(0, 0, 0)) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load(SURF)
	m.set_shader_parameter("albedo", Vector3(col.r, col.g, col.b)); m.set_shader_parameter("drawn_paper_tex", paper)
	m.set_shader_parameter("emission", Vector3(emis.r, emis.g, emis.b))
	return m

func _mi(mesh: Mesh, mat: Material, xf := Transform3D()) -> MeshInstance3D:
	var n := MeshInstance3D.new(); n.mesh = mesh; n.material_override = mat; n.transform = xf; add_child(n); return n

# ------------------------------------------------------------------ environment
func _env() -> void:
	var stem: String = A.get("sky", "qwantani_late_afternoon_puresky")
	var im := Image.load_from_file(DL + "/hdri/%s.hdr" % stem)
	var sm := ShaderMaterial.new(); sm.shader = load("res://addons/playthru/drawn/shaders/drawn_sky.gdshader")
	if im != null:
		if im.get_format() != Image.FORMAT_RGBF: im.convert(Image.FORMAT_RGBF)
		sm.set_shader_parameter("u_hdri", ImageTexture.create_from_image(im))
	sm.set_shader_parameter("u_gain", 0.5); sm.set_shader_parameter("u_rad_gain", 0.3)
	sm.set_shader_parameter("u_tint", Vector3(1.0, 0.86, 0.9)); sm.set_shader_parameter("u_horizon_lift", 0.15)
	sm.set_shader_parameter("u_yaw", float(A.get("sky_yaw", "2.6")))
	var sky := Sky.new(); sky.sky_material = sm
	var env := Environment.new(); env.background_mode = Environment.BG_SKY; env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.ambient_light_energy = 0.7
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = float(A.get("exposure", "1.0"))
	env.ssao_enabled = true; env.glow_enabled = str(A.get("glow", "0")) == "1"; env.glow_intensity = 0.5; env.glow_bloom = 0.05; env.glow_hdr_threshold = 1.4
	var we := WorldEnvironment.new(); we.environment = env; add_child(we)
	var sun := DirectionalLight3D.new(); sun.name = "Sun"
	sun.light_color = Color(1.0, 0.78, 0.55); sun.light_energy = 1.6; sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 80.0; sun.light_cull_mask = 1
	sun.rotation_degrees = Vector3(-24.0, float(A.get("sun_yaw", "-35")), 0.0)   # low late-afternoon sun from the camera side, front-right, shining toward the seats
	add_child(sun)

# ------------------------------------------------------------------ the drawn world
func _ground() -> void:
	var pm := PlaneMesh.new(); pm.size = Vector2(420, 420); pm.subdivide_width = 8; pm.subdivide_depth = 8
	_mi(pm, _drawn(Color(0.72, 0.64, 0.5)), Transform3D(Basis(), Vector3(C0.x, GROUND, C0.z)))

## stepped ring sector (one row of seats): top + front riser + ends
func _row_mesh(r0: float, r1: float, y0: float, y1: float, a0: float, a1: float, seg: int) -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var P = func(r: float, a: float, y: float) -> Vector3: return Vector3(C0.x + r * sin(a), y, C0.z - r * cos(a))
	for i in seg:
		var a := lerpf(a0, a1, float(i) / seg); var b := lerpf(a0, a1, float(i + 1) / seg)
		var q := [[P.call(r0, a, y1), P.call(r1, a, y1), P.call(r1, b, y1), P.call(r0, b, y1)],        # top
			[P.call(r0, a, y0), P.call(r0, a, y1), P.call(r0, b, y1), P.call(r0, b, y0)]]                 # riser (faces the stage)
		for quad in q:
			var n: Vector3 = (quad[1] - quad[0]).cross(quad[2] - quad[0]).normalized()
			if quad == q[0] and n.y < 0: n = -n
			for k in [0, 1, 2, 0, 2, 3]: st.set_normal(n); st.add_vertex(quad[k])
	for a in [a0, a1]:   # end caps: each row reads as a solid stone step from the side
		var q := [P.call(r0, a, y0), P.call(r1, a, y0), P.call(r1, a, y1), P.call(r0, a, y1)]
		for k in [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2]: st.add_vertex(q[k])   # both windings (one is culled)
	st.generate_normals()   # no index(): flat faces, and the double-wound caps keep their own normals
	return st.commit()

func _cavea() -> void:
	var stone := _drawn(Color(0.78, 0.72, 0.6))
	var a0 := deg_to_rad(-ARC * 0.5); var a1 := deg_to_rad(ARC * 0.5)
	for i in ROWS:
		var r0 := R_IN + i * ROW_D
		var y1 := GROUND + (i + 1) * ROW_H
		var m := _row_mesh(r0, r0 + ROW_D + 0.02, GROUND - 0.05, y1, a0, a1, 72)
		var n := _mi(m, stone)
	# orchestra: the floor round the stage (a paler paving ring)
	_hue_disc(R_IN, Vector3(C0.x, GROUND + 0.02, C0.z), 0.6)
	# stairs splitting the cavea (three aisles), drawn as narrow darker strips
	for ad in [-55.0, 0.0, 55.0]:
		var a := deg_to_rad(ad)
		for i in ROWS:
			var r0 := R_IN + i * ROW_D
			var bx := BoxMesh.new(); bx.size = Vector3(0.9, 0.06, ROW_D)
			var p := Vector3(C0.x + (r0 + ROW_D * 0.5) * sin(a), GROUND + (i + 1) * ROW_H + 0.02, C0.z - (r0 + ROW_D * 0.5) * cos(a))
			_mi(bx, _drawn(Color(0.62, 0.56, 0.46)), Transform3D(Basis(Vector3.UP, -a), p))

func _back() -> void:
	var stone := _drawn(Color(0.86, 0.82, 0.74))
	var rt := R_IN + ROWS * ROW_D + 1.2; var yt := GROUND + ROWS * ROW_H
	for k in 9:   # a broken colonnade along the top
		var a := deg_to_rad(lerpf(-70.0, 70.0, k / 8.0))
		var h := 6.5 if k % 3 != 1 else 3.2
		var col := CylinderMesh.new(); col.top_radius = 0.42; col.bottom_radius = 0.48; col.height = h; col.radial_segments = 16
		var p := Vector3(C0.x + rt * sin(a), yt + h * 0.5, C0.z - rt * cos(a))
		_mi(col, stone, Transform3D(Basis(), p))
		var cap := BoxMesh.new(); cap.size = Vector3(1.2, 0.35, 1.2)
		_mi(cap, stone, Transform3D(Basis(Vector3.UP, -a), p + Vector3(0, h * 0.5 + 0.17, 0)))
	var green := _drawn(Color(0.06, 0.16, 0.07)); var brown := _drawn(Color(0.2, 0.12, 0.07))
	for k in 12:
		var a := deg_to_rad(lerpf(-95.0, 95.0, k / 11.0) + (k % 2) * 4.0)
		var r := rt + 4.0 + (k % 3) * 3.0
		var h := 7.0 + (k * 37 % 5)
		var tr := MeshInstance3D.new(); tr.mesh = Cypress.mesh(h, 3 + k)
		tr.set_surface_override_material(0, green); tr.set_surface_override_material(1, brown)
		tr.position = Vector3(C0.x + r * sin(a), yt - 0.3, C0.z - r * cos(a)); add_child(tr)

## a flat disc whose hidden colour is a pencil rainbow (hue by angle): grey graphite at g = 0, coloured where the dancers colour it
var _hue_tex: Texture2D = null
func _hue_disc(r: float, c: Vector3, sat := 0.75) -> MeshInstance3D:
	if _hue_tex == null:
		var im := Image.create(256, 256, false, Image.FORMAT_RGB8)
		for y in 256:
			for x in 256:
				var u := (x + 0.5) / 128.0 - 1.0; var v := (y + 0.5) / 128.0 - 1.0
				var rr := sqrt(u * u + v * v)
				var h := fposmod(atan2(v, u) / TAU + 0.35 * rr + 0.03 * sin(40.0 * rr), 1.0)   # pencil-shaded bands, not a colour wheel
				im.set_pixel(x, y, Color.from_hsv(h, 0.34 + 0.06 * sin(23.0 * (u + v)), 0.9))
		im.generate_mipmaps(); _hue_tex = ImageTexture.create_from_image(im)
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 96
	for i in n:
		var a := TAU * i / n; var b := TAU * (i + 1) / n
		for q in [Vector2.ZERO, Vector2(cos(a), sin(a)), Vector2(cos(b), sin(b))]:
			st.set_normal(Vector3.UP); st.set_uv(Vector2(q.x * 0.5 + 0.5, q.y * 0.5 + 0.5)); st.add_vertex(Vector3(q.x * r, 0, q.y * r))
	var m := _drawn(Color(1, 1, 1)); m.set_shader_parameter("albedo_tex", _hue_tex)
	return _mi(st.commit(), m, Transform3D(Basis(), c))

# ------------------------------------------------------------------ desk objects (real) at the edges
func _glb(path: String) -> Node3D:
	if not FileAccess.file_exists(path): push_warning("[set] missing " + path); return null
	var doc := GLTFDocument.new(); var st := GLTFState.new()
	if doc.append_from_file(path, st) != OK: push_warning("[set] cannot load " + path); return null
	return doc.generate_scene(st)

func _real(n: Node) -> void:   # real objects: masked out of the pencil line pass
	for mi in n.find_children("*", "GeometryInstance3D", true, false): mi.layers = 1 | 2; real_nodes.append(mi)
	if n is GeometryInstance3D: n.layers = 1 | 2; real_nodes.append(n)

func _desk() -> void:
	var D := VS + "/bakeoff/common/desk/"
	var tape := _glb(D + "tape_stage.glb")
	if tape != null:
		add_child(tape); tape.position = C0
		_real(tape)
		for mi in tape.find_children("*", "MeshInstance3D", true, false):   # the deck is the page: replaced by a drawn disc that takes the colour
			if str(mi.name).to_lower().contains("deck"): mi.visible = false
		_hue_disc(3.27, C0 + Vector3(0, 0.003, 0))
	else:   # placeholder roll
		var cy := CylinderMesh.new(); cy.top_radius = 5.0; cy.bottom_radius = 5.0; cy.height = 1.5; cy.radial_segments = 96
		var mt := StandardMaterial3D.new(); mt.albedo_color = Color(0.86, 0.78, 0.6); mt.roughness = 0.6
		var n := _mi(cy, mt, Transform3D(Basis(), C0 + Vector3(0, -0.75, 0))); _real(n)
		var dk := CylinderMesh.new(); dk.top_radius = 4.98; dk.bottom_radius = 4.98; dk.height = 0.02; dk.radial_segments = 96
		_mi(dk, _drawn(Color(0.9, 0.87, 0.8)), Transform3D(Basis(), C0 + Vector3(0, -0.005, 0)))
	var ra := R_IN + ROWS * ROW_D + 2.5
	for b in [["book_syntax.glb", -1.0, 0.0], ["book_manual.glb", 1.0, 1.0]]:
		var bk := _glb(D + b[0])
		if bk == null: continue
		add_child(bk); _real(bk)
		var a := deg_to_rad(float(b[1]) * (ARC * 0.5 + 6.0))
		bk.position = Vector3(C0.x + ra * sin(a), GROUND, C0.z - ra * cos(a))
		bk.rotation = Vector3(0, -a + PI * 0.5 * float(b[1]), 0)
		if float(b[2]) > 0.0: bk.rotate_object_local(Vector3(0, 0, 1), deg_to_rad(-11.0))   # leaning on the cavea's end

func _eraser() -> void:
	var e := _glb(VS + "/bakeoff/common/desk/eraser.glb")
	if e == null: return
	add_child(e); _real(e)
	e.position = C0 + Vector3(4.3, 0, 1.6); e.rotation_degrees = Vector3(0, -25, 0)
	var clean := str(A.get("eraser_clean", "0")) == "1"   # grimy + sleepy (drawer) by default; --eraser_clean 1 = pink + awake
	for mi in e.find_children("*", "MeshInstance3D", true, false):
		var nm := str(mi.name)
		if nm == "face_awake": mi.visible = clean
		elif nm == "face": mi.visible = not clean
		elif nm == "grime": mi.visible = not clean
		if nm.begins_with("face") or nm == "grime":   # decal sort: face over grime
			for si in mi.mesh.get_surface_count():
				var m = mi.get_active_material(si)
				if m is Material: m = m.duplicate(); m.render_priority = 2 if nm.begins_with("face") else 1; mi.set_surface_override_material(si, m)

# ------------------------------------------------------------------ the crowd: the rest of the string of lights
func _crowd() -> void:
	lights = Lights.new(); lights.name = "string_lights"; add_child(lights)
	var lines := []
	for i in range(1, ROWS, 1):
		var r := R_IN + i * ROW_D + 0.15; var y := GROUND + (i + 1) * ROW_H + 0.55
		var line := []
		for k in 29:
			var a := deg_to_rad(lerpf(-ARC * 0.5 + 3.0, ARC * 0.5 - 3.0, k / 28.0))
			line.append(Vector3(C0.x + r * sin(a), y, C0.z - r * cos(a)))
		lines.append(line)
	lights.build(lines, {"spacing": 0.62, "sag": 0.28, "post_every": 2.6, "bulb_r": 0.075, "energy": 7.0, "spill": 10, "spill_energy": float(A.get("spill", "0.6")), "spill_range": 8.0})

# ------------------------------------------------------------------ per frame (after the runner posed the characters for t)
func _sync_k(t: float) -> float:
	var s := 0.0
	for b in LOCK: s += clampf((t - LOCK[b][0]) / (LOCK[b][1] - LOCK[b][0]), 0.0, 1.0)
	return s / LOCK.size()

func _pulse(t: float) -> float:
	var bi: float = R.clock.beat_at(t) if R.clock.beats.size() > 0 else 0.0
	var k := floori(bi); var ph := bi - k
	var accent := 1.0 if (k % 2) == 1 else 0.45            # 2 and 4 strong
	return clampf(accent * exp(-ph * 5.0), 0.0, 1.0)

func _setup_late() -> void:
	bugs_ready = true
	for H in R.characters.values():
		for mi in H.find_children("*", "GeometryInstance3D", true, false): mi.layers = mi.layers | 2
		for L in H.find_children("*", "Light3D", true, false):   # glTF punctual lights come in at photometric strength: tame them (Bulb's lamp)
			if L is OmniLight3D:
				var on: bool = L.light_energy > 0.0
				L.light_energy = float(A.get("lamp", "1.2")) if on else 0.0; L.omni_range = 2.5; L.omni_attenuation = 1.5; L.shadow_enabled = false
				print("[set] lamp %s/%s -> %.2f" % [H.id, L.name, L.light_energy])
	var chars: Array = R.characters.values()
	var tints := {}; var cf := {}
	for H in chars:
		var base := str(H.id).replace("_drawer", "")
		if TINT.has(base): tints[str(H.id)] = TINT[base] if TINT[base] is String else Color(TINT[base][0], TINT[base][1], TINT[base][2])
		if LOCK.has(base): cf[str(H.id)] = float(LOCK[base][0]) + 0.5 * (float(LOCK[base][1]) - float(LOCK[base][0]))
		if base.begins_with("cat") and base.length() == 4: cf[str(H.id)] = float(LOCK["caterpillar"][1])
	F = Footsteps.new()
	F.setup(C, chars, {"from": 110.4, "to": 119.1, "beats": beats.filter(func(b): return b > 110.0 and b < 119.5), "tol": 0.1,
		"radius": 1.0, "radius_beat": 0.75, "beat_s": 0.405, "target": 0.75, "beat_prints": true, "tints": tints, "char_from": cf, "ground_y": -0.03})
	# befriend bursts: a colour front at each bug's feet when it locks
	for b in LOCK:
		var H = R.characters.get(b, null)
		if H == null: continue
		H.pose_at(float(LOCK[b][1])); var p: Vector3 = H.skel.global_transform * H.skel.get_bone_global_pose(H.skel.find_bone("Hips")).origin
		var tc: Array = TINT[b]
		C.add({"t0": float(LOCK[b][1]), "pos": Vector3(p.x, 0.0, p.z), "radius": 1.6, "speed": 4.0, "target": 0.6, "chan": "g", "tint": Color(tc[0], tc[1], tc[2]), "tag": "befriend:" + b})
	_lines()
	for e in C.events:
		var q: Vector3 = e["pos"]
		if is_nan(q.x) or is_nan(q.y) or is_nan(q.z) or is_nan(float(e["speed"])) or is_inf(float(e["speed"])): print("[set] BAD EVENT ", e)
	print("[set] late setup: %d characters, %d footprints (%s)" % [chars.size(), F.prints.size(), ", ".join(F.prints.map(func(p): return "%s@%.2f" % [p["id"], p["t"]]))])

func _lines() -> void:
	if str(A.get("lines", "1")) != "1": return
	mask_vp = SubViewport.new(); mask_vp.size = get_viewport().size; mask_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	mask_vp.transparent_bg = false
	add_child(mask_vp)
	mask_cam = Camera3D.new(); mask_cam.cull_mask = 2
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color.BLACK
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color.WHITE; env.ambient_light_energy = 4.0
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.fog_enabled = true; env.fog_light_color = Color.WHITE; env.fog_light_energy = 4.0; env.fog_density = 50.0; env.fog_sky_affect = 0.0   # any real object -> white
	mask_cam.environment = env
	mask_vp.add_child(mask_cam)
	var q := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(1, 1); q.mesh = qm; q.name = "DrawnOutline"
	outline_mat = ShaderMaterial.new(); outline_mat.shader = load("res://addons/playthru/drawn/shaders/drawn_outline.gdshader")
	outline_mat.render_priority = 10
	outline_mat.set_shader_parameter("u_mask_tex", mask_vp.get_texture()); outline_mat.set_shader_parameter("u_use_mask", true)
	outline_mat.set_shader_parameter("u_mask_k", 0.0); outline_mat.set_shader_parameter("u_strength", 0.8)
	outline_mat.set_shader_parameter("u_far0", 18.0); outline_mat.set_shader_parameter("u_far1", 120.0)
	q.material_override = outline_mat; q.extra_cull_margin = 16384.0; q.position = Vector3(0, 0, -1); q.layers = 1
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	R.cam.add_child(q)
	for L in lights.get_children():
		if L is Light3D: L.light_cull_mask = 1

## the stationery bugs have no neck: their Neck / Head rotation from the mocap is dropped (glb extras "stationery" mute_rotation_bones)
func _mute_necks() -> void:
	for H in R.characters.values():
		if str(H.id) in ["max", "charlie", "jade"] or H.skel == null: continue
		for bn in ["Neck", "Head"]:
			var i: int = H.skel.find_bone(bn)
			if i >= 0: H.skel.set_bone_pose_rotation(i, H.skel.get_bone_rest(i).basis.get_rotation_quaternion())

func _tick(t: float, _frame: int) -> void:
	if not bugs_ready: _setup_late()
	_mute_necks()
	C.update(t)
	lights.update(t, _sync_k(t), _pulse(t))
	if outline_mat != null: outline_mat.set_shader_parameter("u_time", t)
	if mask_cam != null:
		mask_cam.global_transform = R.cam.global_transform; mask_cam.fov = R.cam.fov; mask_cam.near = R.cam.near; mask_cam.far = R.cam.far
