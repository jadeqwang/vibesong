extends Node3D
# One hero: rigged glTF from bakeoff/common/characters, mocap clips from bakeoff/common/anim, all Godot-side motion layers:
#   AnimationTree (in-place walk loop before tA -> cross-fade 0.3 s -> beat-timed song clip), root placed on the engine's path
#   (rigid 2D fit, no stride scaling: feet never slide), TwoBoneIK3D feet (ground clamp + planted lock) and hands (guitar grips),
#   SpringBoneSimulator3D on Spring_* chains, CharacterBody3D + gravity for Jade's flight, guitars on a strap + own arm/hand IK (see guitar section).
const G = 9.81
var id = ""
var common = ""
var SJ = {}
var model: Node3D
var skel: Skeleton3D
var tree: AnimationTree
var song: Animation
var loopa: Animation
var tm = {}                     # timemap json
var tA = 82.0
var present_from = 81.6
var loopw = Vector2(0, 1)
var loop_v = Vector3.ZERO       # model-space hips velocity of the walk loop (m/s)
var song_t0 = 81.4
var bidx = {}
var rest_ankle_y = 0.09
var ground = 0.0
# IK
var leg_ik = {}                 # side -> {ik, target, pole, lock, locked}
var arm_ik = {}                 # side -> {ik, target, pole}
var springs: SpringBoneSimulator3D
# guitar
var guitar: Node3D = null
var gpts = {}                   # empty name -> Node3D in the guitar
var g_off = Transform3D()       # guitar transform in the chest frame
var g_lag = Vector3.ZERO        # sway spring state
var g_lag_v = Vector3.ZERO
var strum = {}                  # song-time table of strum stroke
# jump (Jade)
var body: CharacterBody3D = null
var jump = {}
var phys_t = 0.0
var phys_ticks = 0
var jump_dy = 0.0
var jump_landed_t = -1.0
var last_t = -1.0
# (godot_v6) options
var real = false                # real-mocap walk clip in use (placed, no root fit)
var carriage = ""               # (v7) active upper-body carriage tag (`--carriage <tag>`), "" = none
var spread = Vector3.ZERO       # engine formation spread (world m), full until SPREAD_T.x, eased out by SPREAD_T.y
const SPREAD = {"max": Vector3(0, 0, 0.22), "charlie": Vector3(0, 0, -0.10), "jade": Vector3(0.06, 0, 0.12)}
const SPREAD_T = Vector2(84.3, 84.9)
var strap2 = null               # scripts/strap_v2.gd (`--strap v2`)
var strap_qa_on = false         # dumper wants strap rows + gaps (old strap too, measured with strap_v2's surface)
var strap_rows = 0              # last strap ribbon: rows across, world positions, signed gaps
var strap_pos = PackedVector3Array()
var strap_gap = PackedFloat32Array()
# (v8) `--feet blend`: foot lock engages / releases without a step (checkpoints/feet_pops_v8.md). v7 (no flag): engage snaps the
# ankle down to the ground (up to lock height 3 cm) and release jumps from the lock to the clip's foot in one frame (82.31: 40 cm).
var feet_blend = false
var contact_ankle_y = 0.0        # (v8) lock height above ground for --feet blend (v7 locks at rest_ankle_y, the clip-wide minimum)
const FEET_ENGAGE_S = 0.08       # engage: lock xz = the foot's current target, height eases to the ground over this
const FEET_RELEASE_S = Vector2(0.12, 0.35)   # release: lock - clip offset eases out over offset / FEET_RELEASE_V, clamped to
const FEET_RELEASE_V = 1.2                    #   [0.12 s, min(0.35 s, time to this foot's next contact)]
const FEET_REACH_SOFT = 0.95    # soft reach knee (fraction of thigh + shin) (v8)
const FEET_REACH_MAX = 0.995    # never asked to go straighter than this (unless the clip itself does) (v8)
const FEET_LIFT = 0.01          # (v8) lock releases when the ankle rises this far above the planted height (and above v7's rest + 3 cm)
const FEET_DRIFT = Vector2(0.06, 0.12)   # (v8) planted foot: horizontal lock - clip offset passes up to 6 cm, then soft-caps at 12 cm
                                        # (Jade 82.04-82.31: her clip carried the right foot ~40 cm while "in contact"; the held lock crossed it behind the left)
const FEET_POLE_BIAS = 0.03     # m of pelvis-forward added to the knee pole offset (v8)
var feet_log = OS.get_environment("VS_FEET_LOG") != ""

static func _uarg(k: String, dflt: String) -> String:
	var ua = OS.get_cmdline_user_args(); var i = ua.find(k)
	return ua[i + 1] if i >= 0 and i + 1 < ua.size() else dflt

func setup(hero: String, common_dir: String, scene_json: Dictionary) -> void:
	id = hero; common = common_dir; SJ = scene_json
	ground = float(SJ.get("ground_y_m", 0.0))
	present_from = float(SJ["heroes"][id]["present_from_s"])
	var clip: String = {"jade": "jade_walkjump", "max": "max_walkstrum", "charlie": "charlie_walkstrum"}[id]
	var tmname = "timemap_%s.json" % id
	loopw = {"jade": Vector2(0.1667, 1.2917), "max": Vector2(1.25, 2.7917), "charlie": Vector2(1.25, 2.75)}[id]
	# (godot_v6) `--walk real`: engine ?gltf=v4+ real-mocap walk (walk_weight; 100STYLE Monk_FW, CC BY 4.0) for every hero that has
	# anim/<hero>_walkreal{,_song}.glb + timemap_<hero>_walkreal.json (Max, Charlie): clip placed in world (timemap walk_weight.place),
	# no root fit, no formation spread. Heroes without real clips keep their clip (+ the engine's spread with `--spread engine`).
	real = _uarg("--walk", "") == "real" and FileAccess.file_exists(common + "/anim/%s_walkreal_song.glb" % id) \
		and FileAccess.file_exists(common + "/anim/timemap_%s_walkreal.json" % id)
	if real:
		clip = id + "_walkreal"; tmname = "timemap_%s_walkreal.json" % id; loopw = Vector2(0.5, 2.1)
	# (v7) `--carriage <tag>`: upper-body player-carriage layer over the real walk (engine ?carriage=<tag>, checkpoints/carriage.md):
	# anim/carriage/<hero>_walkreal_<tag>{,_song}.glb for every real-walk hero that has both files; same timemap as the real walk.
	var carr = _uarg("--carriage", "")
	if real and carr != "" and carr != "none" and FileAccess.file_exists(common + "/anim/carriage/%s_walkreal_%s_song.glb" % [id, carr]) \
			and FileAccess.file_exists(common + "/anim/carriage/%s_walkreal_%s.glb" % [id, carr]):
		clip = "carriage/%s_walkreal_%s" % [id, carr]; carriage = carr
	feet_blend = _uarg("--feet", "") == "blend"
	if _uarg("--spread", "") == "engine" and not real and SPREAD.has(id): spread = SPREAD[id]
	tm = JSON.parse_string(FileAccess.get_file_as_string(common + "/anim/" + tmname))
	tA = float(tm["tA"])
	print("[hero %s] clip %s, timemap %s, tA %.3f%s" % [id, clip, tmname, tA, (", spread %s" % spread) if spread != Vector3.ZERO else ""])
	model = _load_glb(common + "/characters/%s.glb" % id)
	add_child(model)
	skel = model.find_children("*", "Skeleton3D", true, false)[0]
	for i in skel.get_bone_count(): bidx[skel.get_bone_name(i)] = i
	# animations: the song-time clip (60 fps, t0 = 81.4) and the take-time clip (for the pre-tA walk loop)
	song = _first_anim(common + "/anim/%s_song.glb" % clip)
	var take = _first_anim(common + "/anim/%s.glb" % clip)
	loopa = _make_inplace_loop(take)
	var lib = AnimationLibrary.new()
	lib.add_animation("song", song); lib.add_animation("loop", loopa)
	tree = AnimationTree.new(); tree.name = "AnimationTree"
	model.add_child(tree)
	tree.root_node = NodePath("..")
	tree.add_animation_library("m", lib)
	var bt = AnimationNodeBlendTree.new()
	var a1 = AnimationNodeAnimation.new(); a1.animation = "m/song"
	var a2 = AnimationNodeAnimation.new(); a2.animation = "m/loop"
	bt.add_node("song", a1); bt.add_node("loop", a2)
	bt.add_node("seek_song", AnimationNodeTimeSeek.new()); bt.add_node("seek_loop", AnimationNodeTimeSeek.new())
	bt.connect_node("seek_song", 0, "song"); bt.connect_node("seek_loop", 0, "loop")
	bt.add_node("mix", AnimationNodeBlend2.new())
	bt.connect_node("mix", 0, "seek_loop"); bt.connect_node("mix", 1, "seek_song")
	bt.connect_node("output", 0, "mix")
	tree.tree_root = bt
	tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	tree.active = true
	_fit_root()
	_ankle_ref()
	_setup_leg_ik()
	if id != "jade": _setup_guitar()
	_setup_springs()
	if id == "jade": _setup_jump()

# ------------------------------------------------------------------ loading
func _glb_node_extras(path: String, node_name: String) -> Dictionary:
	# glTF node extras straight from the glb's JSON chunk (independent of the importer's metadata handling)
	var f = FileAccess.open(path, FileAccess.READ)
	if f == null: return {}
	f.seek(12); var n = f.get_32(); f.seek(20)
	var J = JSON.parse_string(f.get_buffer(n).get_string_from_utf8())
	if J == null: return {}
	for nd in J.get("nodes", []):
		if nd.get("name", "") == node_name: return nd.get("extras", {})
	return {}

func _load_glb(path: String) -> Node3D:
	var doc = GLTFDocument.new(); var st = GLTFState.new()
	var err = doc.append_from_file(path, st)
	assert(err == OK, "glb load failed: " + path)
	return doc.generate_scene(st)

func _first_anim(path: String) -> Animation:
	var sc = _load_glb(path)
	var ap: AnimationPlayer = sc.find_children("*", "AnimationPlayer", true, false)[0]
	var a: Animation = ap.get_animation(ap.get_animation_list()[0]).duplicate(true)
	sc.free()
	return a

func _hips_track(a: Animation) -> int:
	return a.find_track(NodePath("Armature/Skeleton3D:Hips"), Animation.TYPE_POSITION_3D)

func _make_inplace_loop(take: Animation) -> Animation:
	# walk loop window of the take clip, hips de-trended so it walks in place; the hero node carries the travel
	var a = take.duplicate(true)
	var ht = _hips_track(a)
	var p0: Vector3 = a.position_track_interpolate(ht, loopw.x)
	var p1: Vector3 = a.position_track_interpolate(ht, loopw.y)
	loop_v = (p1 - p0) / (loopw.y - loopw.x); loop_v.y = 0
	var s0: Vector3 = song.position_track_interpolate(_hips_track(song), 0.0)   # song clip's first hips pose (held before tA)
	for k in a.track_get_key_count(ht):
		var kt = a.track_get_key_time(ht, k)
		var p: Vector3 = a.track_get_key_value(ht, k)
		var lin = p0 + loop_v * (kt - loopw.x)
		a.track_set_key_value(ht, k, Vector3(p.x - lin.x + s0.x, p.y, p.z - lin.z + s0.z))
	return a

# ------------------------------------------------------------------ root placement
func _song_hips(t: float) -> Vector3:
	return song.position_track_interpolate(_hips_track(song), clamp(t - song_t0, 0.0, song.length))

func _fit_root() -> void:
	# (godot_v6) real walk: the clip already follows the engine's world track -> place it (engine _fitRoot `walk_weight.place`)
	if real and tm.has("walk_weight") and tm["walk_weight"].has("place"):
		var pl: Array = tm["walk_weight"]["place"]
		model.transform = Transform3D(Basis(), Vector3(float(pl[0]), 0.0, float(pl[1])))
		print("[hero %s] real walk placed at %.3f, %.3f (no root fit)" % [id, float(pl[0]), float(pl[1])])
		return
	# rigid 2D (yaw + translation) least-squares fit of the clip's own hips travel onto the engine hero's hips path
	var path: Array = SJ["heroes"][id]["hips_xz_30fps"]
	var A = []; var B = []
	for r in path:
		var tt: float = r[0]
		if r[1] == null or tt < tA + 0.3 or tt > 86.38: continue
		var h = _song_hips(tt)
		A.append(Vector2(h.x, h.z)); B.append(Vector2(r[1], r[2]))
	var ca = Vector2.ZERO; var cb = Vector2.ZERO
	for i in A.size(): ca += A[i]; cb += B[i]
	ca /= A.size(); cb /= B.size()
	var sxx = 0.0; var sxy = 0.0
	for i in A.size():
		var a: Vector2 = A[i] - ca; var b: Vector2 = B[i] - cb
		sxx += a.dot(b); sxy += a.cross(b)
	var th = atan2(sxy, sxx)          # rotation in the x-z plane taking a -> b (2D, x then z)
	# 2D rotation (x,z) by th == rotation about +Y by -th
	var basis = Basis(Vector3.UP, -th)
	var ra = Vector2(ca.x * cos(th) - ca.y * sin(th), ca.x * sin(th) + ca.y * cos(th))
	var tr = cb - ra
	model.transform = Transform3D(basis, Vector3(tr.x, 0.0, tr.y))
	var err = 0.0
	for i in A.size():
		var a: Vector2 = A[i]
		var r2 = Vector2(a.x * cos(th) - a.y * sin(th), a.x * sin(th) + a.y * cos(th)) + tr
		err = max(err, r2.distance_to(B[i]))
	print("[hero %s] root fit yaw %.1f deg, max dev from engine path %.2f m over %d samples" % [id, rad_to_deg(th), err, A.size()])

func _ankle_ref() -> void:
	var miny = 1e9
	for k in 200:
		var tt = song_t0 + song.length * k / 199.0
		_eval_anim(tt)
		for s in ["Left", "Right"]:
			miny = min(miny, skel.get_bone_global_pose(bidx[s + "Foot"]).origin.y)
	rest_ankle_y = miny
	contact_ankle_y = miny
	if feet_blend:
		# (v8) planted ankle height = median over the clip's contact windows of each window's lowest ankle (the clip's own
		# flat-foot height); the clip-wide minimum above can be a crouch / landing frame (Jade: 2-3 cm lower -> soles sank, legs
		# went straight into the IK reach limit and every lock engage dropped the foot ~3 cm in one frame)
		var lows = []
		for s in ["Left", "Right"]:
			for c in tm["contacts"]["left" if s == "Left" else "right"]:
				var c0 = max(float(c[0]), tA + 0.3); var c1 = min(float(c[1]), song_t0 + song.length)
				if c1 - c0 < 0.05: continue
				var lo = 1e9
				for k in 13:
					_eval_anim(lerp(c0, c1, k / 12.0)); lo = min(lo, skel.get_bone_global_pose(bidx[s + "Foot"]).origin.y)
				lows.append(lo)
		if lows.size() > 0:
			lows.sort(); contact_ankle_y = max(miny, lows[lows.size() / 2])
		print("[hero %s] feet blend: ankle min %.4f, planted (contact median) %.4f, from %d contacts" % [id, miny, contact_ankle_y, lows.size()])

# ------------------------------------------------------------------ IK + springs
func _marker(n: String) -> Node3D:
	var m = Node3D.new(); m.name = n; add_child(m); return m

func _setup_leg_ik() -> void:
	for s in ["Left", "Right"]:
		var ik = TwoBoneIK3D.new(); ik.name = "LegIK_" + s
		skel.add_child(ik)
		ik.setting_count = 1
		ik.set_root_bone_name(0, s + "UpLeg"); ik.set_middle_bone_name(0, s + "Leg"); ik.set_end_bone_name(0, s + "Foot")
		var tg = _marker("foot_target_" + s); var pl = _marker("knee_pole_" + s)
		ik.set_target_node(0, ik.get_path_to(tg)); ik.set_pole_node(0, ik.get_path_to(pl))
		leg_ik[s] = {"ik": ik, "target": tg, "pole": pl, "lock": Vector3.ZERO, "locked": false,
			"out": Vector3.ZERO, "has_out": false, "t_eng": -1e9, "eng_y": 0.0, "rel_off": Vector3.ZERO, "t_rel": -1e9, "rel_s": 0.2}

func _setup_arm_ik(s: String) -> Dictionary:
	var ik = TwoBoneIK3D.new(); ik.name = "ArmIK_" + s
	skel.add_child(ik)
	ik.setting_count = 1
	ik.set_root_bone_name(0, s + "Arm"); ik.set_middle_bone_name(0, s + "ForeArm"); ik.set_end_bone_name(0, s + "Hand")
	var tg = _marker("hand_target_" + s); var pl = _marker("elbow_pole_" + s)
	ik.set_target_node(0, ik.get_path_to(tg)); ik.set_pole_node(0, ik.get_path_to(pl))
	return {"ik": ik, "target": tg, "pole": pl}

func _setup_springs() -> void:
	var roots = []
	for n in bidx.keys():
		if not n.begins_with("Spring_"): continue
		var p = skel.get_bone_parent(bidx[n])
		if p >= 0 and skel.get_bone_name(p).begins_with("Spring_"): continue
		roots.append(n)
	if roots.is_empty(): return
	springs = SpringBoneSimulator3D.new(); springs.name = "Springs"
	skel.add_child(springs)
	springs.setting_count = roots.size()
	for i in roots.size():
		var r: String = roots[i]
		var e = r
		while true:
			var ch = skel.get_bone_children(bidx[e])
			var nx = ""
			for c in ch:
				if skel.get_bone_name(c).begins_with("Spring_"): nx = skel.get_bone_name(c)
			if nx == "": break
			e = nx
		springs.set_root_bone_name(i, r); springs.set_end_bone_name(i, e)
		springs.set_extend_end_bone(i, true); springs.set_end_bone_length(i, 0.08)
		springs.set_radius(i, 0.02)
		var hem = r.contains("Hem")
		springs.set_stiffness(i, 2.0 if hem else 1.2)
		springs.set_drag(i, 0.4)
		springs.set_gravity(i, 0.3)
	print("[hero %s] spring chains: %s" % [id, roots])

# ------------------------------------------------------------------ guitar (godot_fix_guitar, 2026-11-26)
# The guitar hangs from a strap in a TORSO frame (origin Hips, up Hips->Spine2, x = character left, z = forward): body against the
# belly / right hip, neck ~14 deg up and 10 deg forward, top facing out; its distance from the body is solved once at setup against
# CPU-skinned torso vertices sampled over the whole clip (no penetration), then it follows the torso through a lag spring.
# Arms: own analytic two-bone IK (bone poses written after the AnimationTree, before the skeleton modifiers run): the target is
# the PALM contact (not the wrist), the hand rotation comes from a palm frame (fingers d, palm normal n) per hand, elbow poles
# are explicit (fretting elbow down / back; strumming elbow above / behind the upper edge so the forearm rests on the body),
# and the elbow is pushed (never the hand) until the forearm clears the guitar. Forearm twist takes half of the hand's roll.
# Fingers: rest-relative curls (chord shapes on the neck, loose pick grip). Strum: wrist flick + small forearm swing from the
# clip's strum rhythm (timemap strum.z). Fretting hand slides only on chord changes. Charlie's hat throw 84.68-85.32: the
# strumming hand leaves (IK weight blend), grabs the cap, throws it (cap = Spring_Cap1 bone flies to the switch and back).
const GSHAPE = {
	"strat": {"body": {"cx": 0.0, "a": 0.227, "b": 0.165, "z0": -0.0225, "z1": 0.0285}, "neck": {"x0": 0.11, "x1": 0.70, "zc": 0.017, "r": 0.022},
		"strum_zone": {"x0": -0.11, "x1": 0.09, "y": 0.035}, "strings_z": 0.040, "nut_x": 0.60},
	"acoustic": {"body": {"cx": 0.0, "a": 0.25, "b": 0.195, "z0": -0.05, "z1": 0.05}, "neck": {"x0": 0.24, "x1": 0.713, "zc": 0.042, "r": 0.024},
		"strum_zone": {"x0": -0.04, "x1": 0.16, "y": 0.04}, "strings_z": 0.062, "nut_x": 0.62}}
# placement in the torso frame (m, deg): body centre cx (right = negative), cy above Hips; neck up / forward; top tilted up
const GPARAM = {
	"max": {"kind": "strat", "cx": -0.10, "cy": 0.12, "up": 18.0, "fw": 18.0, "tilt": 10.0, "strum_x": 0.0},
	"charlie": {"kind": "acoustic", "cx": -0.09, "cy": 0.11, "up": 14.0, "fw": 10.0, "tilt": 10.0, "strum_x": 0.07}}
var GS = {}                      # shape of this hero's guitar
var GP = {}
var g_rot = Basis()              # guitar basis in the torso frame
var g_pos = Vector3.ZERO         # guitar origin in the torso frame
var hand_rest = {}               # side -> palm frame data from the rest pose
var arm_len = {}
var torso_dims = {}              # chest front / back depth, half width (torso frame)
var strap_mi: MeshInstance3D = null
var cap_bone = -1
var hat_dbg = {}
var cap_split = {}               # Charlie: {mi, orig, nocap, cap (rigid MeshInstance3D), dome, dome_xf}
var ik_report = {"clamped": 0, "pushes": 0}
var fret = null                  # (fret_hold) `--fret hold`: scripts/fret_hold.gd static chord hand (one chord, rigid on the neck)
var gnat = null                  # (guitar_natural_godot) `--guitar natural`: scripts/guitar_natural.gd layer (engine ?gltf=v3 port)

func _setup_guitar() -> void:
	var gname: String = {"max": "strat", "charlie": "acoustic"}[id]
	var gp = common + "/props/%s.glb" % gname
	if not FileAccess.file_exists(gp): return
	guitar = _load_glb(gp); guitar.name = "guitar"
	add_child(guitar)
	for n in guitar.find_children("*", "Node3D", true, false):
		gpts[String(n.name)] = n
	GS = GSHAPE[gname]; GP = GPARAM[id]
	if tm.has("strum"): strum = tm["strum"]
	for s in ["Left", "Right"]:
		_hand_rest(s)
		arm_len[s] = Vector2(skel.get_bone_rest(bidx[s + "ForeArm"]).origin.length(), skel.get_bone_rest(bidx[s + "Hand"]).origin.length())
	cap_bone = bidx.get("Spring_Cap1", -1)
	if id == "charlie" and cap_bone >= 0: _split_cap()
	_solve_guitar_place()
	strap_mi = MeshInstance3D.new(); strap_mi.name = "strap"; strap_mi.top_level = true
	var sm = StandardMaterial3D.new(); sm.albedo_color = Color("3a2a20"); sm.roughness = 0.75; sm.cull_mode = BaseMaterial3D.CULL_DISABLED
	strap_mi.material_override = sm
	add_child(strap_mi)
	# (godot_v6) `--strap v2`: strap on the skinned surface (scripts/strap_v2.gd); a dump also measures the old strap with its surface
	strap_qa_on = _uarg("--dump", "") != "" and DisplayServer.get_name() != "headless"   # strap_v2 needs a renderer (skin bake)
	if _uarg("--strap", "") == "v2" or strap_qa_on:
		strap2 = preload("res://scripts/strap_v2.gd").new(); strap2.setup(self)
		strap2.enabled = _uarg("--strap", "") == "v2"
		strap_mi.visible = not strap2.enabled
	var ua = OS.get_cmdline_user_args(); var gi = ua.find("--guitar")
	if gi >= 0 and gi + 1 < ua.size() and ua[gi + 1] == "natural":
		gnat = preload("res://scripts/guitar_natural.gd").new(); gnat.setup(self)
	# (fret_hold) `--fret hold`: static chord hand (scripts/fret_hold.gd, data bakeoff/common/fret/); without the flag it is loaded
	# QA-only (dump sample points, fret close-up cam centre) and never touches the pose
	fret = preload("res://scripts/fret_hold.gd").load_for(self, _uarg("--fret", "") == "hold")

func fret_cam_x() -> float:
	# (fret_hold) neck x (guitar frame) the fret close-up cam centres on
	if fret != null: return fret.cam_x()
	return gpts["grip_neck"].position.x if gpts.has("grip_neck") else 0.4

func _hand_rest(s: String) -> void:
	# palm frame (columns d, n, a) in hand-bone-local coordinates + palm centre / pick offsets in that frame + finger curl axes
	var g = func(n): return skel.get_bone_global_rest(bidx[s + n])
	var H: Transform3D = g.call("Hand")
	var w = H.origin; var i1 = g.call("HandIndex1").origin; var m1 = g.call("HandMiddle1").origin; var p1 = g.call("HandPinky1").origin
	var d = (m1 - w).normalized(); var a = (i1 - p1)
	var n = (a.cross(d) if s == "Right" else d.cross(a)).normalized()
	a = (n.cross(d) if s == "Left" else d.cross(n)).normalized()
	var F = Basis(d, n, a)                      # world-rest columns
	var Fl = H.basis.inverse() * F              # in hand-local
	var c = 0.5 * w + 0.5 * (i1 + m1 + p1) / 3.0
	var cF = F.transposed() * (c - w)           # palm centre in palm-frame coords (d, n, a)
	hand_rest[s] = {"Fl": Fl, "cF": cF, "len": (m1 - w).length()}
	# curl axis (rest world) = d x n: rotating a finger about it bends it toward the palm side (+n)
	var kw = d.cross(n).normalized()
	var fingers = {}
	for f in ["Index", "Middle", "Ring", "Pinky", "Thumb"]:
		var axes = []
		for j in [1, 2, 3]:
			var b = bidx.get(s + "Hand" + f + str(j), -1)
			if b < 0: continue
			var pb = skel.get_bone_parent(b)
			var PB: Basis = skel.get_bone_global_rest(pb).basis
			var k = kw
			if f == "Thumb":
				# thumb: flex toward the palm about (thumb dir x n), plus opposition about the palm direction d
				var td = (skel.get_bone_global_rest(bidx[s + "HandThumb3"]).origin - skel.get_bone_global_rest(bidx[s + "HandThumb1"]).origin).normalized()
				k = td.cross(n).normalized()
			axes.append([b, (PB.inverse() * k).normalized(), skel.get_bone_rest(b).basis.get_rotation_quaternion(), (PB.inverse() * d).normalized()])
		fingers[f] = axes
	hand_rest[s]["fingers"] = fingers

func _split_cap() -> void:
	# faces whose 3 verts are >= 50% Spring_Cap1 -> rigid cap mesh in the cap bone's rest frame; body copy without them
	# (charlie_hair 2026-11-27: the glb's own `hair_hatless` mesh (bakeoff tools/hair_hatless.py; hidden while the cap is on)
	#  replaces the dark dome; the cap-less body copy then also drops every face that touches a cap vertex (>= 0.5) or a vertex
	#  listed in the hair node's extras.hide_body_verts (quantised glTF positions *5000: cap-edge ring, cap-coloured shards, the
	#  old flat hair the graft covers))
	# (charlie_hair_trim) `--hair T1|T2|T3|P13`: the trimmed variant node hair_hatless_<T> instead of the default hair_hatless (P13: 2013 photo cut, charlie_hair_p13)
	# (mc_wings_p13 2026-11-27) P13 is the DEFAULT now (Jade approved); `--hair curls` = the old curly node hair_hatless
	var ua = OS.get_cmdline_user_args(); var hx = ua.find("--hair")
	var hsel = ua[hx + 1] if hx >= 0 and hx + 1 < ua.size() else "P13"
	var hair_name = "hair_hatless" if hsel == "curls" else "hair_hatless_" + hsel
	var hair_mi: MeshInstance3D = null
	for mi in model.find_children("*", "MeshInstance3D", true, false):
		if String(mi.name).begins_with("hair_hatless"):
			mi.visible = false
			if String(mi.name) == hair_name: hair_mi = mi
	var hide_keys = {}
	if hair_mi != null:
		var hk: Array = _glb_node_extras(common + "/characters/%s.glb" % id, hair_name).get("hide_body_verts", [])
		for i in range(0, hk.size(), 3): hide_keys["%d,%d,%d" % [int(hk[i]), int(hk[i + 1]), int(hk[i + 2])]] = true
	for mi in model.find_children("*", "MeshInstance3D", true, false):
		if mi.skin == null or String(mi.name).begins_with("hair_hatless"): continue
		var skin: Skin = mi.skin
		var capbind = -1; var bindpose = Transform3D()
		for b in skin.get_bind_count():
			var bi = skin.get_bind_bone(b)
			if bi < 0: bi = skel.find_bone(skin.get_bind_name(b))
			if bi == cap_bone: capbind = b; bindpose = skin.get_bind_pose(b)
		if capbind < 0: continue
		var nocap = ArrayMesh.new(); var capm = ArrayMesh.new()
		var lo = Vector3(1e9, 1e9, 1e9); var hi = -lo; var ncap = 0
		for sidx in mi.mesh.get_surface_count():
			var arr: Array = mi.mesh.surface_get_arrays(sidx)
			var V: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var BI = arr[Mesh.ARRAY_BONES]; var BW = arr[Mesh.ARRAY_WEIGHTS]; var IDX: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
			var nb: int = BI.size() / V.size()
			var cw = PackedFloat32Array(); cw.resize(V.size())
			var hid = PackedByteArray(); hid.resize(V.size())
			for v in V.size():
				var w = 0.0
				for k in nb:
					if BI[v * nb + k] == capbind: w += BW[v * nb + k]
				cw[v] = w
				if not hide_keys.is_empty():
					var p3: Vector3 = V[v]     # (float64 maths like the python side: Vector3 is float32)
					hid[v] = 1 if hide_keys.has("%d,%d,%d" % [roundi(float(p3.x) * 5000.0), roundi(float(p3.y) * 5000.0), roundi(float(p3.z) * 5000.0)]) else 0
			var keep = PackedInt32Array(); var capi = PackedInt32Array()
			for f in range(0, IDX.size(), 3):
				if cw[IDX[f]] >= 0.5 and cw[IDX[f + 1]] >= 0.5 and cw[IDX[f + 2]] >= 0.5:
					capi.append(IDX[f]); capi.append(IDX[f + 1]); capi.append(IDX[f + 2])
				elif hair_mi != null and (cw[IDX[f]] >= 0.5 or cw[IDX[f + 1]] >= 0.5 or cw[IDX[f + 2]] >= 0.5 \
						or hid[IDX[f]] + hid[IDX[f + 1]] + hid[IDX[f + 2]] > 0):
					pass    # cap edge / listed by the hatless hair: hidden with the cap
				else:
					keep.append(IDX[f]); keep.append(IDX[f + 1]); keep.append(IDX[f + 2])
			var a2 = arr.duplicate(); a2[Mesh.ARRAY_INDEX] = keep
			nocap.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a2)
			nocap.surface_set_material(nocap.get_surface_count() - 1, mi.get_active_material(sidx))
			if capi.size() == 0: continue
			var a3 = []; a3.resize(Mesh.ARRAY_MAX)
			var V3 = PackedVector3Array(); var N3 = PackedVector3Array(); var NN: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
			for v in V.size():
				var q = bindpose * V[v]; V3.append(q); N3.append((bindpose.basis * NN[v]).normalized() if NN.size() else Vector3.UP)
				if cw[v] >= 0.5: lo = lo.min(q); hi = hi.max(q); ncap += 1
			a3[Mesh.ARRAY_VERTEX] = V3; a3[Mesh.ARRAY_NORMAL] = N3; a3[Mesh.ARRAY_TEX_UV] = arr[Mesh.ARRAY_TEX_UV]; a3[Mesh.ARRAY_INDEX] = capi
			if arr[Mesh.ARRAY_COLOR]: a3[Mesh.ARRAY_COLOR] = arr[Mesh.ARRAY_COLOR]
			capm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a3)
			capm.surface_set_material(capm.get_surface_count() - 1, mi.get_active_material(sidx))
		if capm.get_surface_count() == 0: continue
		var cmi = MeshInstance3D.new(); cmi.name = "cap_flying"; cmi.mesh = capm; cmi.top_level = true; cmi.visible = false; add_child(cmi)
		# hair dome under the cap: ellipsoid in the cap-rest frame -> head frame
		var dome = MeshInstance3D.new(); dome.name = "hair_dome"; var sp = SphereMesh.new(); sp.radius = 0.5; sp.height = 1.0
		dome.mesh = sp; var hm = StandardMaterial3D.new(); hm.albedo_color = Color("1d1713"); hm.roughness = 0.9; dome.material_override = hm
		dome.top_level = true; dome.visible = false; add_child(dome)
		var ext = hi - lo; var cen = (lo + hi) * 0.5
		var capRest: Transform3D = skel.get_bone_global_rest(cap_bone)
		var headRest: Transform3D = skel.get_bone_global_rest(bidx["Head"])
		var dome_cap = Transform3D(Basis.from_scale(Vector3(ext.x * 0.80, ext.y * 1.3, ext.z * 0.62)), Vector3(cen.x, lo.y + ext.y * 0.15, cen.z - ext.z * 0.12))
		cap_split = {"mi": mi, "orig": mi.mesh, "nocap": nocap, "cap": cmi, "dome": dome, "dome_xf": headRest.affine_inverse() * capRest * dome_cap, "hair": hair_mi}
		print("[hero %s] cap split: %d cap verts, extent %s, hatless hair %s (hide list %d)" % [id, ncap, ext, hair_mi != null, hide_keys.size()])
		return

func _torso_frame() -> Transform3D:
	# skeleton space: origin Hips, y = Hips->Spine2, x = character left (hips + shoulder lines), z = forward
	var hp = skel.get_bone_global_pose(bidx["Hips"]).origin
	var s2 = skel.get_bone_global_pose(bidx["Spine2"]).origin
	var y = (s2 - hp).normalized()
	var x = (skel.get_bone_global_pose(bidx["LeftUpLeg"]).origin - skel.get_bone_global_pose(bidx["RightUpLeg"]).origin).normalized() \
		+ (skel.get_bone_global_pose(bidx["LeftArm"]).origin - skel.get_bone_global_pose(bidx["RightArm"]).origin).normalized()
	x = (x - y * x.dot(y)).normalized()
	var z = x.cross(y).normalized()
	return Transform3D(Basis(x, y, z), hp)

func _guitar_basis() -> Basis:
	var up = deg_to_rad(float(GP["up"])); var fw = deg_to_rad(float(GP["fw"])); var tl = deg_to_rad(float(GP["tilt"]))
	var X = Vector3(cos(up) * cos(fw), sin(up), cos(up) * sin(fw)).normalized()
	var Z = Vector3(0.0, sin(tl), cos(tl))
	Z = (Z - X * Z.dot(X)).normalized()
	var Y = Z.cross(X).normalized()
	return Basis(X, Y, Z)

func _torso_samples() -> Array:
	# fixed subset of skinned torso vertices: [mesh arrays ref, v, bones, weights]
	var out = []
	var rng = RandomNumberGenerator.new(); rng.seed = 77
	var TL = ["Hips", "Spine", "Spine1", "Spine2"]
	for mi in model.find_children("*", "MeshInstance3D", true, false):
		if mi.skin == null: continue
		var skin: Skin = mi.skin
		var binds = []
		for b in skin.get_bind_count():
			var bi = skin.get_bind_bone(b)
			if bi < 0: bi = skel.find_bone(skin.get_bind_name(b))
			binds.append([bi, skin.get_bind_pose(b)])
		for sidx in mi.mesh.get_surface_count():
			var arr: Array = mi.mesh.surface_get_arrays(sidx)
			var V: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var BI = arr[Mesh.ARRAY_BONES]; var BW = arr[Mesh.ARRAY_WEIGHTS]
			var nb: int = BI.size() / V.size()
			var cand = []
			for v in V.size():
				var best = 0; var bw = -1.0
				for k in nb:
					if BW[v * nb + k] > bw: bw = BW[v * nb + k]; best = BI[v * nb + k]
				if skel.get_bone_name(binds[best][0]) in TL: cand.append(v)
			for j in min(2500, cand.size()):
				var v: int = cand[rng.randi_range(0, cand.size() - 1)]
				var bs = []; var ws = []
				for k in nb:
					if BW[v * nb + k] > 0.0: bs.append(binds[BI[v * nb + k]]); ws.append(BW[v * nb + k])
				out.append([V[v], bs, ws])
	return out

func _skin_pts(S: Array) -> PackedVector3Array:
	var P = PackedVector3Array(); var cache = {}
	for p in S:
		var acc = Vector3.ZERO
		for k in p[1].size():
			var bd: Array = p[1][k]
			if not cache.has(bd[0]): cache[bd[0]] = skel.get_bone_global_pose(bd[0])
			acc += ((cache[bd[0]] as Transform3D) * (bd[1] as Transform3D) * (p[0] as Vector3)) * float(p[2][k])
		P.append(acc)
	return P

func _solve_guitar_place() -> void:
	g_rot = _guitar_basis()
	var B: Dictionary = GS["body"]
	var S = _torso_samples()
	var o0 = Vector3(float(GP["cx"]), float(GP["cy"]), 0.0)
	var kz = g_rot.z.z                      # guitar-local z gained per metre the guitar moves forward
	var need = []
	var front = []; var back = []; var halfw = []
	var t0 = max(present_from, tA - 0.4)
	for k in 14:
		var tt = t0 + (86.38 - t0) * k / 13.0
		_eval_anim(tt)
		var T = _torso_frame(); var Ti = T.affine_inverse()
		var s2y = (Ti * skel.get_bone_global_pose(bidx["Spine2"]).origin).y
		var zs = []
		for p in _skin_pts(S):
			var q = Ti * p
			if abs(q.y - s2y) < 0.05:
				front.append(q.z); back.append(q.z); halfw.append(abs(q.x))
			var l = g_rot.transposed() * (q - o0)
			var ex = (l.x - B["cx"]) / B["a"]; var ey = l.y / B["b"]
			if ex * ex + ey * ey > 1.0: continue
			zs.append((l.z - (float(B["z0"]) - 0.012)) / kz)
		zs.sort()
		if zs.size() > 3: need.append(zs[zs.size() - 3])
	need.sort()
	var s = need[need.size() - 1] if need.size() else 0.15
	g_pos = o0 + Vector3(0, 0, s)
	front.sort(); back.sort(); halfw.sort()
	torso_dims = {"front": front[int(front.size() * 0.97)] if front.size() else 0.12, "back": back[int(back.size() * 0.03)] if back.size() else -0.1,
		"halfw": halfw[int(halfw.size() * 0.97)] if halfw.size() else 0.17}
	print("[hero %s] guitar placed: torso-frame origin %s (clearance solve over %d poses, %d torso pts), chest dims %s" % [id, g_pos, need.size(), S.size(), torso_dims])

func _guitar_point(n: String) -> Vector3:
	return gpts[n].global_position if gpts.has(n) else guitar.global_position

# ---------------------------------------------------------------- bone helpers (skeleton space)
func _gp(b: int) -> Transform3D:
	return skel.get_bone_global_pose(b)

func _set_gbasis(b: int, B: Basis) -> void:
	var p = skel.get_bone_parent(b)
	var PB: Basis = _gp(p).basis if p >= 0 else Basis()
	skel.set_bone_pose_rotation(b, (PB.inverse() * B).orthonormalized().get_rotation_quaternion())

func _arm_ik(s: String, W: Vector3, pole: Vector3) -> Vector3:
	# analytic two-bone IK: upper arm swung + twisted so the bend plane contains the pole, forearm aimed at W; returns the elbow
	var ia: int = bidx[s + "Arm"]; var ifa: int = bidx[s + "ForeArm"]; var ih: int = bidx[s + "Hand"]
	var A = _gp(ia); var S = A.origin; var E0 = _gp(ifa).origin; var W0 = _gp(ih).origin
	var l1: float = arm_len[s].x; var l2: float = arm_len[s].y
	var dv = W - S; var dl = dv.length()
	var dlc = clamp(dl, abs(l1 - l2) + 0.01, (l1 + l2) * 0.995)
	if dlc < dl - 0.002: ik_report["clamped"] += 1
	var u = dv / max(dl, 1e-6); W = S + u * dlc
	var ca = (l1 * l1 + dlc * dlc - l2 * l2) / (2.0 * l1 * dlc)
	var pv = pole - S; pv = pv - u * pv.dot(u)
	if pv.length() < 1e-4: pv = Vector3.DOWN - u * Vector3.DOWN.dot(u)
	pv = pv.normalized()
	var E = S + u * (ca * l1) + pv * sqrt(max(l1 * l1 - (ca * l1) * (ca * l1), 0.0))
	var du = (E0 - S).normalized(); var dn = (E - S).normalized()
	var R1 = Basis(Quaternion(du, dn))
	var Bu = R1 * A.basis
	var bn0 = (E0 - S).cross(W0 - E0); var bn = (E - S).cross(W - E)
	if bn0.length() > 1e-5 and bn.length() > 1e-5:
		var b0 = R1 * bn0; b0 = (b0 - dn * b0.dot(dn)).normalized(); var b1 = (bn - dn * bn.dot(dn)).normalized()
		Bu = Basis(dn, atan2(b0.cross(b1).dot(dn), b0.dot(b1))) * Bu
	_set_gbasis(ia, Bu)
	var F = _gp(ifa)
	var fdir = (F.basis * skel.get_bone_pose_position(ih)).normalized()
	_set_gbasis(ifa, Basis(Quaternion(fdir, (W - E).normalized())) * F.basis)
	return E

func _set_hand(s: String, Hb: Basis, twist_share: float) -> void:
	# hand global basis Hb; part of its roll about the forearm axis goes to the forearm (no candy-wrap at the wrist)
	var ifa: int = bidx[s + "ForeArm"]; var ih: int = bidx[s + "Hand"]
	var F = _gp(ifa)
	var fd = (F.basis * skel.get_bone_pose_position(ih)).normalized()
	var Hc = F.basis * Basis(skel.get_bone_pose_rotation(ih))
	var q = Quaternion((Hb * Hc.inverse()).orthonormalized())
	var tw = 2.0 * atan2(Vector3(q.x, q.y, q.z).dot(fd), q.w)
	tw = wrapf(tw, -PI, PI)
	_set_gbasis(ifa, Basis(fd, tw * twist_share) * F.basis)
	_set_gbasis(ih, Hb)

func _palm_basis(s: String, d: Vector3, n: Vector3) -> Basis:
	d = d.normalized(); n = (n - d * n.dot(d)).normalized()
	var a = n.cross(d) if s == "Left" else d.cross(n)
	return Basis(d, n, a) * (hand_rest[s]["Fl"] as Basis).inverse()

func _wrist_for(s: String, palm_c: Vector3, d: Vector3, n: Vector3) -> Vector3:
	d = d.normalized(); n = (n - d * n.dot(d)).normalized()
	var a = n.cross(d) if s == "Left" else d.cross(n)
	var cF: Vector3 = hand_rest[s]["cF"]
	return palm_c - (d * cF.x + n * cF.y + a * cF.z)

func _pose_fingers(s: String, curl: Array, thumb: Vector2) -> void:
	# curl = [index, middle, ring, pinky] each [j1, j2, j3] deg (rest-relative, toward the palm); thumb = (flex, opposition) deg
	var Fd: Dictionary = hand_rest[s]["fingers"]
	var names = ["Index", "Middle", "Ring", "Pinky"]
	for fi in 4:
		var ax: Array = Fd[names[fi]]
		for j in ax.size():
			var e: Array = ax[j]
			skel.set_bone_pose_rotation(e[0], Quaternion(e[1], deg_to_rad(float(curl[fi][j]))) * (e[2] as Quaternion))
	var th: Array = Fd["Thumb"]
	for j in th.size():
		var e: Array = th[j]
		var q = Quaternion(e[1], deg_to_rad(thumb.x * (1.0 if j > 0 else 0.5)))
		if j == 0: q = Quaternion(e[3], deg_to_rad(thumb.y * (1.0 if s == "Right" else -1.0))) * q
		skel.set_bone_pose_rotation(e[0], q * (e[2] as Quaternion))

func _reach(s: String, palm_c: Vector3, d: Vector3, n: Vector3, pole: Vector3, G: Transform3D, push: Vector3, max_wrist: float) -> Basis:
	# palm contact fixed; wrist limiter turns the hand toward the forearm (keeps the palm on its grip) and the elbow is pushed
	# along `push` until the forearm clears the guitar; returns the hand basis to apply
	for it in 4:
		var W = _wrist_for(s, palm_c, d, n)
		var E = Vector3.ZERO
		for k in 6:
			E = _arm_ik(s, W, pole)
			if push == Vector3.ZERO or _forearm_depth(E, W, G, 0.035) <= 0.0: break
			pole += push; ik_report["pushes"] += 1
		var fa = (W - E).normalized()
		var ang = rad_to_deg(fa.angle_to(d.normalized()))
		if ang <= max_wrist: break
		var ax = d.cross(fa).normalized()
		var rot = deg_to_rad(ang - max_wrist + 2.0)
		d = d.rotated(ax, rot); n = n.rotated(ax, rot)
		ik_report["wrist_fix"] = ik_report.get("wrist_fix", 0) + 1
	return _palm_basis(s, d, n)

func _forearm_depth(E: Vector3, W: Vector3, G: Transform3D, r: float) -> float:
	# deepest point of the forearm capsule (radius r) into the guitar body slab / neck capsule (guitar G in skeleton space)
	var Gi = G.affine_inverse(); var B: Dictionary = GS["body"]; var N: Dictionary = GS["neck"]
	var worst = -1.0
	for k in 11:
		var l = Gi * E.lerp(W, k / 10.0)
		var ex = (l.x - B["cx"]) / B["a"]; var ey = l.y / B["b"]; var e = sqrt(ex * ex + ey * ey)
		var rim = max(e - 1.0, 0.0) * min(float(B["a"]), float(B["b"]))
		var zc = 0.5 * (B["z0"] + B["z1"]); var hz = 0.5 * (B["z1"] - B["z0"])
		var dz = abs(l.z - zc) - hz
		var dep = (r - dz) if (rim <= 0.0 and dz <= 0.0) else r - sqrt(rim * rim + max(dz, 0.0) * max(dz, 0.0))
		var xn = clamp(l.x, float(N["x0"]), float(N["x1"]))
		var dn = r + float(N["r"]) - l.distance_to(Vector3(xn, 0.0, N["zc"]))
		worst = max(worst, max(dep, dn))
	return worst

# ---------------------------------------------------------------- performance timing
func _beats() -> Array:
	var b = []
	for e in tm.get("beats_used", []): b.append(float(e["song"]))
	return b

const CHORDS = [   # fret offset along the neck from grip_neck (m), finger curls [I, M, R, P] x [j1, j2, j3], thumb (flex, opp)
	{"dx": 0.0, "curl": [[38, 62, 30], [48, 66, 32], [44, 64, 30], [40, 58, 28]], "thumb": Vector2(12, 8)},
	{"dx": -0.045, "curl": [[46, 66, 34], [40, 60, 28], [50, 68, 34], [36, 54, 26]], "thumb": Vector2(16, 10)},
	{"dx": 0.035, "curl": [[42, 70, 36], [50, 62, 30], [40, 60, 28], [46, 64, 32]], "thumb": Vector2(10, 6)},
	{"dx": -0.02, "curl": [[50, 64, 30], [44, 68, 34], [46, 62, 30], [38, 56, 26]], "thumb": Vector2(14, 8)}]

func _chord_at(t: float) -> Dictionary:
	# chord changes every second beat (the hand slides over 0.1 s ending on the beat), otherwise the hand holds still
	var bs = _beats()
	var idx = 0; var k = 1.0
	for i in range(0, bs.size(), 2):
		var tb: float = bs[i]
		if t >= tb - 0.1:
			idx = (i / 2 + 1) % CHORDS.size()
			k = _smooth01((t - (tb - 0.1)) / 0.1)
	var c1: Dictionary = CHORDS[idx]; var c0: Dictionary = CHORDS[(idx + CHORDS.size() - 1) % CHORDS.size()]
	if idx == 0 and k >= 1.0: c0 = c1
	var curl = []
	for f in 4:
		var row = []
		for j in 3: row.append(lerp(float(c0["curl"][f][j]), float(c1["curl"][f][j]), k))
		curl.append(row)
	return {"dx": lerp(float(c0["dx"]), float(c1["dx"]), k), "curl": curl, "thumb": (c0["thumb"] as Vector2).lerp(c1["thumb"], k)}

func _strum_vel(t: float) -> float:
	return (_strum_at(t + 0.01) - _strum_at(t - 0.01)) / 0.02

func _hat_weight(t: float) -> float:
	if id != "charlie" or not tm["marks"].has("hat_main"): return 0.0
	var w: Array = tm["marks"]["hat_main"]["window"]
	return _smooth01((t - float(w[0])) / 0.1) * (1.0 - _smooth01((t - (float(w[1]) - 0.12)) / 0.12))

# ---------------------------------------------------------------- per frame
func _guitar_and_hands(t: float) -> void:
	var gx = skel.global_transform
	var T = _torso_frame()
	var want = gx * (T * Transform3D(g_rot, g_pos))
	var dt = 1.0 / 30.0 if last_t < 0 else clamp(t - last_t, 0.0, 0.1)
	if last_t < 0: g_lag = want.origin
	var w0 = TAU * 3.0
	g_lag_v += (-(w0 * w0) * (g_lag - want.origin) - 2.0 * w0 * g_lag_v) * dt
	g_lag += g_lag_v * dt
	var lagc = (g_lag - want.origin).limit_length(0.02)
	lagc -= want.basis.z.normalized() * min(lagc.dot(want.basis.z.normalized()), 0.0)   # never sway back into the belly
	guitar.global_transform = Transform3D(want.basis, want.origin + lagc)
	var G = gx.affine_inverse() * guitar.global_transform           # guitar in skeleton space
	var Xg = G.basis.x.normalized(); var Yg = G.basis.y.normalized(); var Zg = G.basis.z.normalized()
	var up = T.basis.y; var fwd = T.basis.z; var left = T.basis.x
	var N: Dictionary = GS["neck"]; var B: Dictionary = GS["body"]
	# ---- fretting hand (left): palm under the neck, thumb behind it, fingers round the front onto the board
	var ch = _chord_at(t)
	var gnx: float = gpts["grip_neck"].position.x if gpts.has("grip_neck") else 0.4
	var nk = G * Vector3(gnx + float(ch["dx"]), 0.0, float(N["zc"]))
	var dL = (Yg * 0.55 + Zg * 0.80 - Xg * 0.10).normalized()
	var nL = (Yg * 0.80 - Zg * 0.60)
	var palmL = nk - (nL - dL * nL.dot(dL)).normalized() * (float(N["r"]) + 0.018) - dL * 0.012
	var SL = _gp(bidx["LeftArm"]).origin
	var poleL = SL - up * 0.45 - fwd * 0.08 + left * 0.12
	_set_hand("Left", _reach("Left", palmL, dL, nL, poleL, G, -Zg * 0.06 - Yg * 0.04, 55.0), 0.5)
	_pose_fingers("Left", ch["curl"], ch["thumb"])
	# ---- strumming hand (right): forearm over the upper edge of the body, hand hanging over the strings, pick to the strings
	var sv = _strum_at(t); var vel = _strum_vel(t)
	var zs: float = GS["strings_z"]
	var pick = G * Vector3(float(GP["strum_x"]), sv * 0.03, zs + 0.006)
	var flick = deg_to_rad(clamp(-vel * 0.05, -1.0, 1.0) * 14.0)     # fingers trail the stroke
	var dR = (Xg * 0.30 - Yg * 0.88 - Zg * 0.30).normalized()
	var nR = -Zg
	var aR = dR.cross((nR - dR * nR.dot(dR)).normalized())
	dR = dR.rotated(aR, flick); nR = nR.rotated(aR, flick)
	var dev = deg_to_rad(sv * 8.0)
	dR = dR.rotated(Zg, dev); nR = nR.rotated(Zg, dev)
	var nRo = (nR - dR * nR.dot(dR)).normalized()
	var palmR = pick - nRo * 0.045 - dR * 0.035
	var poleR = G * Vector3(-0.10, float(B["b"]) + 0.06, float(B["z0"]) - 0.04)
	var curlR = [[52, 64, 36], [58, 70, 44], [62, 74, 46], [66, 76, 46]]
	var thR = Vector2(26, 30)
	var hw = _hat_weight(t)
	if hw > 0.0:
		# hat throw: palm target / hand frame / elbow pole blended from the strum pose to the throw path by the IK weight hw
		var th = _hat_target(t, T)
		palmR = palmR.lerp(th["palm"], hw); poleR = poleR.lerp(th["pole"], hw)
		var qd = Quaternion(Basis(dR, nRo, dR.cross(nRo))).slerp(Quaternion(Basis(th["d"], th["n"], (th["d"] as Vector3).cross(th["n"]))), hw)
		var Bq = Basis(qd); dR = Bq.x; nR = Bq.y
		for f in 4:
			for j in 3: curlR[f][j] = lerp(float(curlR[f][j]), float(th["curl"]), hw)
	var HbR = _reach("Right", palmR, dR, nR, poleR, G, Yg * 0.03 + Zg * 0.02, 55.0)
	_set_hand("Right", HbR, 0.5)
	_pose_fingers("Right", curlR, thR)
	_cap(t, T)
	_strap(gx, T)

# ---------------------------------------------------------------- Charlie's hat throw (84.68-85.32; cap in the air 84.98-85.66)
func _hat_target(t: float, T: Transform3D) -> Dictionary:
	var up = T.basis.y; var fwd = T.basis.z; var right = -T.basis.x
	var S = _gp(bidx["RightArm"]).origin
	var head = _gp(bidx["Head"]).origin
	var keys = [[84.68, S + fwd * 0.30 - up * 0.30], [84.82, head + up * 0.10 + fwd * 0.05 + right * 0.06],
		[84.90, S + up * 0.24 + right * 0.12 - fwd * 0.06], [84.98, S + up * 0.12 + fwd * 0.42 + right * 0.10],
		[85.08, S - up * 0.02 + fwd * 0.38 - right * 0.02], [85.32, S + fwd * 0.30 - up * 0.30]]
	var W: Vector3 = keys[0][1]
	for i in keys.size() - 1:
		if t >= float(keys[i][0]) and t <= float(keys[i + 1][0]):
			W = (keys[i][1] as Vector3).lerp(keys[i + 1][1], _smooth01((t - float(keys[i][0])) / (float(keys[i + 1][0]) - float(keys[i][0]))))
	if t > float(keys[keys.size() - 1][0]): W = keys[keys.size() - 1][1]
	var d = fwd * 0.7 + up * 0.7
	var n = -fwd
	if t < 84.86:          # reaching up to the cap's brim
		d = up
		n = fwd * 0.3 - up * 0.2 - right * 0.9
	elif t > 84.95:
		d = fwd + up * 0.2
		n = -up
	var pole = S + right * 0.35 - up * 0.25 - fwd * 0.05
	d = d.normalized(); n = (n - d * n.dot(d)).normalized()
	return {"palm": W, "pole": pole, "d": d, "n": n, "curl": 35.0 if t < 84.98 else 12.0}

func _cap(t: float, T: Transform3D) -> void:
	if cap_bone < 0 or id != "charlie" or not tm["marks"].has("hat_main"): return
	var hm: Dictionary = tm["marks"]["hat_main"]
	var grab = 84.82; var rel: float = hm["release"]; var tag: float = hm["tag"]; var catch_t: float = hm["catch"]
	var on_head = t < grab or t >= catch_t + 0.12
	if on_head:
		if not hat_dbg.is_empty() and not cap_split.is_empty():
			cap_split["mi"].mesh = cap_split["orig"]; cap_split["cap"].visible = false; cap_split["dome"].visible = false
			if cap_split["hair"] != null: cap_split["hair"].visible = false
			hat_dbg = {}
		return
	var head = _gp(bidx["Head"])
	var rest_cap: Transform3D = head * skel.get_bone_rest(cap_bone)     # where the cap sits on the head now
	var hand = _gp(bidx["RightHand"])
	var palm = hand * Vector3.ZERO
	var held: Transform3D = Transform3D(rest_cap.basis, palm + (hand.basis * Vector3(0, 0.06, 0)) + T.basis.y * 0.04)
	var gxi = skel.global_transform.affine_inverse()
	var sw = gxi * Vector3(12.44, 1.0, 0.0)                     # the switch it tags (segment raised at 85.56), engine turn.js HAT[2]
	var P: Vector3; var spin = 0.0
	if t < rel:
		var k = _smooth01((t - grab) / 0.06)
		P = rest_cap.origin.lerp(held.origin, k)
	elif t < tag:
		var u = (t - rel) / (tag - rel)
		var a: Vector3 = held.origin
		var mid = a.lerp(sw, 0.5) + T.basis.y * 1.2
		P = a * (1 - u) * (1 - u) + mid * 2 * u * (1 - u) + sw * u * u; spin = u * 4.0 * TAU
	elif t < catch_t:
		var u = (t - tag) / (catch_t - tag)
		var lp = clamp(u / 0.3, 0.0, 1.0) * TAU
		var swl = sw + Vector3(cos(lp) * 0.3 - 0.3, 0.15 * sin(lp), sin(lp) * 0.3)
		var v = clamp((u - 0.3) / 0.7, 0.0, 1.0)
		var mid = swl.lerp(rest_cap.origin, 0.5) + T.basis.y * 0.8
		P = swl * (1 - v) * (1 - v) + mid * 2 * v * (1 - v) + rest_cap.origin * v * v; spin = (4.0 + u * 5.0) * TAU
	else:
		P = rest_cap.origin
	var Bc = Basis(T.basis.y, spin) * rest_cap.basis
	# the flying cap is a rigid copy of the cap faces (moving the bone would stretch the hair-blended border verts);
	# the body mesh swaps to its cap-less copy and a hair dome covers the open crown
	if cap_split.is_empty(): return
	var gxx = skel.global_transform
	cap_split["mi"].mesh = cap_split["nocap"]
	cap_split["cap"].visible = true
	cap_split["cap"].global_transform = gxx * Transform3D(Bc, P)
	if cap_split["hair"] != null: cap_split["hair"].visible = true          # skinned to Head / Spring_HairBack*
	else:
		cap_split["dome"].visible = true
		cap_split["dome"].global_transform = gxx * head * cap_split["dome_xf"]
	hat_dbg = {"t": t, "P": P}

# ---------------------------------------------------------------- strap ribbon: strap_top -> over the left shoulder -> back -> end pin
func _strap(gx: Transform3D, T: Transform3D) -> void:
	if strap_mi == null or not gpts.has("strap_top") or not gpts.has("strap_bottom"): return
	if strap2 != null and strap2.enabled:
		strap2.build(cur_t, T); return
	var up = T.basis.y; var fwd = T.basis.z; var left = T.basis.x
	var fr: float = torso_dims["front"]; var bk: float = torso_dims["back"]; var hw: float = torso_dims["halfw"]
	var ls = _gp(bidx["LeftShoulder"]).origin.lerp(_gp(bidx["LeftArm"]).origin, 0.55)
	var s1 = _gp(bidx["Spine1"]).origin; var sp = _gp(bidx["Spine"]).origin
	var Ti = T.affine_inverse()
	var lsT = Ti * ls
	var c = 0.02
	var pts = [gx.affine_inverse() * _guitar_point("strap_top"),
		T * Vector3(lsT.x - 0.01, lsT.y - 0.10, fr + c),
		T * Vector3(lsT.x, lsT.y + 0.02, fr * 0.6 + c),
		ls + up * 0.07,
		T * Vector3(lsT.x - 0.01, lsT.y + 0.02, bk * 0.7 - c),
		T * Vector3(0.02, (Ti * s1).y + 0.02, bk - c),
		T * Vector3(-hw * 0.7, (Ti * sp).y - 0.02, bk * 0.8 - c),
		T * Vector3(-hw - c, (Ti * sp).y - 0.08, 0.0),
		gx.affine_inverse() * _guitar_point("strap_bottom")]
	# Catmull-Rom resample + ribbon (width 5 cm, flat against the body: side vector = tangent x outward)
	var P = []
	for i in pts.size() - 1:
		var p0: Vector3 = pts[max(i - 1, 0)]; var p1: Vector3 = pts[i]; var p2: Vector3 = pts[i + 1]; var p3: Vector3 = pts[min(i + 2, pts.size() - 1)]
		for k in 6:
			var u = k / 6.0
			P.append(0.5 * ((2.0 * p1) + (-p0 + p2) * u + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * u * u + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * u * u * u))
	P.append(pts[pts.size() - 1])
	var im = ImmediateMesh.new()
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	var axis0 = T.origin
	var QP = PackedVector3Array()
	for i in P.size():
		var p: Vector3 = P[i]
		var tg = ((P[min(i + 1, P.size() - 1)] as Vector3) - (P[max(i - 1, 0)] as Vector3)).normalized()
		var ax = axis0 + up * up.dot(p - axis0)
		var outv = (p - ax); outv = (outv - tg * outv.dot(tg)).normalized()
		var side = tg.cross(outv).normalized() * 0.025
		im.surface_set_normal(gx.basis * outv)
		im.surface_add_vertex(gx * (p - side))
		im.surface_set_normal(gx.basis * outv)
		im.surface_add_vertex(gx * (p + side))
		QP.append(gx * (p - side)); QP.append(gx * (p + side))
	im.surface_end()
	if strap_qa_on and strap2 != null:
		strap_rows = 2; strap_pos = QP; strap_gap = strap2.gaps(cur_t, QP)
	strap_mi.mesh = im
	strap_mi.global_transform = Transform3D()

# ------------------------------------------------------------------ jump (Jade): CharacterBody3D under real gravity
func _setup_jump() -> void:
	var mk: Dictionary = tm["marks"]
	jump = {"takeoff": float(mk["takeoff"]), "landing_plan": float(mk["landing"]), "hop": mk.get("hop", null)}
	body = CharacterBody3D.new(); body.name = "jump_body"
	var cs = CollisionShape3D.new(); var cap = CapsuleShape3D.new(); cap.radius = 0.15; cap.height = 0.6
	cs.shape = cap; cs.position.y = 0.3; body.add_child(cs)
	add_child(body)
	body.position = Vector3(0, ground, 200.0)                 # its own lane far from the set, flat floor below
	var fl = StaticBody3D.new(); var fs = CollisionShape3D.new(); var bx = BoxShape3D.new(); bx.size = Vector3(4, 0.2, 4)
	fs.shape = bx; fs.position = Vector3(0, ground - 0.1, 200.0); fl.add_child(fs); add_child(fl)
	var hips = _hips_track(song)
	jump["y0"] = (song.position_track_interpolate(hips, jump["takeoff"] - song_t0) as Vector3).y
	# takeoff velocity from the planned hang time (0.40 s); landing then comes out of the physics step
	jump["v0"] = G * (jump["landing_plan"] - jump["takeoff"]) / 2.0
	body.floor_snap_length = 0.0

func _physics_process(delta: float) -> void:
	if body == null: return
	phys_ticks += 1
	phys_t = float(get_parent().T0) + phys_ticks * delta
	var tk: float = jump["takeoff"]
	if not jump.has("launched") and phys_t >= tk - 1e-4:
		jump["launched"] = true; body.velocity = Vector3(0, jump["v0"], 0)
		body.position.y = ground + 0.002
	if jump.has("launched") and not jump.has("landed"):
		body.velocity.y -= G * delta
		body.move_and_slide()
		if body.is_on_floor() and body.velocity.y <= 0.0 and phys_t > tk + 0.05:
			jump["landed"] = phys_t
			print("[hero jade] physics landing at %.4f (plan %.4f, bar 84.352)" % [phys_t, jump["landing_plan"]])
	jump_dy = body.position.y - ground

# ------------------------------------------------------------------ per frame
func _eval_anim(t: float) -> void:
	var w: float = clamp((t - tA) / 0.3, 0.0, 1.0)
	w = w * w * (3.0 - 2.0 * w)
	# one continuous pass through the loop window over the short pre-tA stretch (no wrap inside present_from..tA+0.3)
	var tl = loopw.x + fposmod(t - (present_from - 0.05), loopw.y - loopw.x)
	tree.set("parameters/seek_song/seek_request", clamp(t - song_t0, 0.0, song.length - 1e-4))
	tree.set("parameters/seek_loop/seek_request", tl)
	tree.set("parameters/mix/blend_amount", w)
	tree.advance(0.0)

var cur_t = 0.0
func pose_at(t: float) -> void:
	cur_t = t
	visible = t >= present_from
	_eval_anim(t)
	# before tA the in-place loop walks; the hero node carries the loop's travel up to the hand-over point
	var pre: float = min(t - tA, 0.0)
	position = model.transform.basis * (loop_v * pre)
	if spread != Vector3.ZERO: position += spread * (1.0 - _smooth01((t - SPREAD_T.x) / (SPREAD_T.y - SPREAD_T.x)))
	# Jade's flight: hips height from the physics body instead of the clip (clip and physics should agree: printed)
	if body and jump.has("launched"):
		var hi: int = bidx["Hips"]
		var hp = skel.get_bone_pose_position(hi)
		var tk: float = jump["takeoff"]
		var land: float = jump.get("landed", 1e9)
		if t >= tk and t <= land + 0.0001:
			var target_y: float = jump["y0"] + jump_dy
			jump["maxdev"] = max(jump.get("maxdev", 0.0), abs(target_y - hp.y))
			jump["last_d"] = target_y - hp.y
			skel.set_bone_pose_position(hi, Vector3(hp.x, target_y, hp.z))
		elif t > land and t < land + 0.12:
			# hand back from the physics body to the clip's landing absorb without a step
			var k: float = 1.0 - _smooth01((t - land) / 0.12)
			skel.set_bone_pose_position(hi, Vector3(hp.x, hp.y + jump.get("last_d", 0.0) * k, hp.z))
	_feet(t)
	if guitar:
		if gnat != null: gnat.pose(t)
		else: _guitar_and_hands(t)
		if fret != null: fret.pose(t)
	last_t = t

func _in_contact(side: String, t: float) -> bool:
	var C: Array = tm["contacts"]["left" if side == "Left" else "right"]
	for c in C:
		if t >= float(c[0]) and t <= float(c[1]): return true
	return t < tA   # before the clip starts: feet treated as planted per loop gait below

func _feet(t: float) -> void:
	var gx = skel.global_transform
	for s in ["Left", "Right"]:
		var L: Dictionary = leg_ik[s]
		var ank: Vector3 = gx * skel.get_bone_global_pose(bidx[s + "Foot"]).origin
		var kn: Vector3 = gx * skel.get_bone_global_pose(bidx[s + "Leg"]).origin
		var hip: Vector3 = gx * skel.get_bone_global_pose(bidx[s + "UpLeg"]).origin
		var tgt = ank
		tgt.y = max(tgt.y, ground + rest_ankle_y)
		var planted = t >= tA and _in_contact(s, t) and (ank.y - ground - rest_ankle_y) < 0.03
		if feet_blend:
			tgt.y = max(ank.y, ground + contact_ankle_y)
			planted = t >= tA and _in_contact(s, t) and (ank.y - ground) < max(rest_ankle_y + 0.03, contact_ankle_y + FEET_LIFT)
			tgt = _foot_blend(s, L, t, tgt, planted)
			tgt = _soft_reach(hip, kn, ank, tgt)
			L["out"] = tgt
		elif planted:
			if not L["locked"]:
				L["locked"] = true; L["lock"] = Vector3(tgt.x, ground + rest_ankle_y, tgt.z)
				if feet_log: print("[feet %s] %s engage t %.4f dy %.3f" % [id, s, t, tgt.y - L["lock"].y])
			tgt = L["lock"]
		else:
			if feet_log and L["locked"]: print("[feet %s] %s release t %.4f off %.3f" % [id, s, t, (L["lock"] - tgt).length()])
			L["locked"] = false
		L["target"].global_position = tgt
		# pole: push the animated knee away from the hip-ankle line (keeps the clip's own knee direction)
		var d = (ank - hip); var u = d.normalized()
		var foot_pt = hip + u * (kn - hip).dot(u)
		var out = kn - foot_pt
		if feet_blend:
			# (v8) a near-straight clip knee gives a tiny, noisy `out` whose direction can swing between frames (knee-only pops
			# when the IK leg is bent more than the clip's): bias it toward the pelvis forward, fading as the clip knee bends
			var hb: Basis = (gx * skel.get_bone_global_pose(bidx["Hips"])).basis.orthonormalized()
			var fwd: Vector3 = hb.z; fwd -= u * fwd.dot(u)
			if fwd.length() > 1e-4: out += fwd.normalized() * FEET_POLE_BIAS
		if out.length() < 0.01: out = model.global_transform.basis.z * 0.05
		L["pole"].global_position = kn + out.normalized() * 0.5

# (v8) soft reach: a lock left behind by the moving hips (or a release offset) must not ask for more than the leg can give.
# A target beyond reach straightens the leg, and leaving that limit snaps the knee (82.717: 9 cm in one 1/120 s step). Distances
# up to max(FEET_REACH_SOFT x leg length, the clip's own hip-ankle distance) pass unchanged; beyond, they approach the limit
# FEET_REACH_MAX x leg length smoothly (tanh), so the foot trails slightly instead of the leg locking straight.
func _soft_reach(hip: Vector3, kn: Vector3, ank: Vector3, tgt: Vector3) -> Vector3:
	var lmax = hip.distance_to(kn) + kn.distance_to(ank)
	var hard = FEET_REACH_MAX * lmax
	var d0 = min(max(FEET_REACH_SOFT * lmax, hip.distance_to(ank)), hard - 0.002)
	var v = tgt - hip; var d = v.length()
	if d <= d0 or d < 1e-6: return tgt
	var w = hard - d0
	return hip + v / d * (d0 + w * tanh((d - d0) / w))

func _next_contact(side: String, t: float) -> float:
	var nx = 1e9
	for c in tm["contacts"]["left" if side == "Left" else "right"]:
		if float(c[0]) > t: nx = min(nx, float(c[0]))
	return nx

# (v8 `--feet blend`) foot target = the clip's ankle target plus a lock offset that never steps (and, while planted, never more
#  than FEET_DRIFT from the clip horizontally: the lock tracks a clip that carries the foot away):
#  engage -> lock xz = the target the foot had last frame (so a re-lock during a release blend is continuous), height eases from
#            there to the ground over FEET_ENGAGE_S; release -> offset (last target - clip target) eases out (smoothstep) at about
#            FEET_RELEASE_V m/s average, within [0.12 s, min(0.35 s, time to this foot's next contact)] (cf. the engine's swing blend,
#            motion/figure.js _liftOff); small offsets go fast so the swing / Jade's takeoff keep the clip's own foot path.
func _foot_blend(s: String, L: Dictionary, t: float, clip_tgt: Vector3, planted: bool) -> Vector3:
	var o: Vector3
	var prev: Vector3 = L["out"] if L["has_out"] else clip_tgt
	if planted:
		if not L["locked"]:
			L["locked"] = true; L["t_eng"] = t; L["eng_y"] = prev.y
			L["lock"] = Vector3(prev.x, ground + contact_ankle_y, prev.z)
			if feet_log: print("[feet %s] %s engage t %.4f dy %.3f dxz %.3f" % [id, s, t, prev.y - L["lock"].y, Vector2(prev.x - clip_tgt.x, prev.z - clip_tgt.z).length()])
		o = L["lock"]
		o.y = lerp(float(L["eng_y"]), o.y, _smooth01((t - float(L["t_eng"])) / FEET_ENGAGE_S))
		if FEET_DRIFT.y > 0.0:
			# the lock tracks the clip when the clip carries the foot away (horizontal lock - clip offset soft-capped)
			var e = Vector2(o.x - clip_tgt.x, o.z - clip_tgt.z); var el = e.length()
			if el > FEET_DRIFT.x:
				var w = FEET_DRIFT.y - FEET_DRIFT.x
				var e2 = e / el * (FEET_DRIFT.x + w * tanh((el - FEET_DRIFT.x) / w))
				o.x = clip_tgt.x + e2.x; o.z = clip_tgt.z + e2.y
	else:
		if L["locked"]:
			L["locked"] = false; L["t_rel"] = t; L["rel_off"] = prev - clip_tgt
			var cap = max(FEET_RELEASE_S.x, min(FEET_RELEASE_S.y, _next_contact(s, t) - t - 0.02))
			L["rel_s"] = clamp(float(L["rel_off"].length()) / FEET_RELEASE_V, FEET_RELEASE_S.x, cap)
			if feet_log: print("[feet %s] %s release t %.4f off %.3f over %.3f" % [id, s, t, (prev - clip_tgt).length(), L["rel_s"]])
		var k = 1.0 - _smooth01((t - float(L["t_rel"])) / float(L["rel_s"]))
		o = clip_tgt + L["rel_off"] * k
		o.y = max(o.y, ground + contact_ankle_y)
	L["out"] = o; L["has_out"] = true
	return o

func _smooth01(x: float) -> float:
	x = clamp(x, 0.0, 1.0); return x * x * (3.0 - 2.0 * x)

func _strum_at(t: float) -> float:
	if strum.is_empty() or not strum.has("z"): return sin(TAU * 2.0 * t) * 0.5
	var z: Array = strum["z"]; var t0: float = float(strum.get("t0", tm["song_range"][0])); var rate: float = float(strum.get("rate", tm["rate"]))
	var f: float = clamp((t - t0) * rate, 0.0, z.size() - 1.001)
	var i = int(f)
	return lerp(float(z[i]), float(z[i + 1]), f - i)

