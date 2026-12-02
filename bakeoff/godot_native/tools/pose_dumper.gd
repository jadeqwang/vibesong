extends RefCounted
# bakeoff-pose-v1 writer (bakeoff/qa/README.md): joint world positions every sample, skinned surface samples (CPU skinning of a
# fixed vertex subset) every `surf_every` samples, guitars as props with their named empties. Everything inline JSON.
var heroes = []
var out_path = ""
var fps = 30.0
var surf_every = 3
var n = 0
var C = {}       # id -> {joints, parents, idx, t, pos, surf:{...}}
var PR = {}      # prop id -> {...}
const GUITAR_PTS = ["grip_neck", "grip_body", "strum", "strap_top", "strap_bottom", "body_bottom", "body_top", "headstock_end"]
# guitar QA (bakeoff/qa/guitar_qa.py): guitar-local frame points written per sample + body/neck shape in that frame (from the prop meshes)
const GFRAME_PTS = ["g_origin", "g_xtip", "g_ytip", "g_ztip"]   # origin, origin + 0.1 m along local +X (neck), +Y (bass side), +Z (top)
const GSHAPE = {
	"strat": {"body": {"cx": 0.0, "a": 0.227, "b": 0.165, "z0": -0.0225, "z1": 0.0285}, "neck": {"x0": 0.11, "x1": 0.70, "zc": 0.017, "r": 0.022},
		"strum_zone": {"x0": -0.11, "x1": 0.09, "y": 0.035}, "strings_z": 0.040, "nut_x": 0.60},
	"acoustic": {"body": {"cx": 0.0, "a": 0.25, "b": 0.195, "z0": -0.05, "z1": 0.05}, "neck": {"x0": 0.24, "x1": 0.713, "zc": 0.042, "r": 0.024},
		"strum_zone": {"x0": -0.04, "x1": 0.16, "y": 0.04}, "strings_z": 0.062, "nut_x": 0.62}}
# hand points for palm / finger checks (character extra.hand): wrist + finger joints
const HAND_PTS = ["Hand", "HandThumb1", "HandThumb2", "HandThumb3", "HandIndex1", "HandIndex2", "HandIndex3", "HandMiddle1", "HandMiddle2",
	"HandMiddle3", "HandRing1", "HandRing2", "HandRing3", "HandPinky1", "HandPinky2", "HandPinky3"]

func setup(hs: Array, path: String, f: float, se: int) -> void:
	heroes = hs; out_path = path; fps = f; surf_every = max(1, se)
	for H in heroes:
		var sk: Skeleton3D = H.skel
		var names = []; var idx = []; var par = []
		for i in sk.get_bone_count():
			var bn = sk.get_bone_name(i)
			if bn.contains("Thumb") or bn.contains("Index") or bn.contains("Ring") or bn.contains("Pinky"): continue
			if bn.contains("HandMiddle") and not bn.ends_with("Middle1"): continue
			names.append(bn); idx.append(i)
		for i in idx:
			var p = sk.get_bone_parent(i)
			par.append(sk.get_bone_name(p) if p >= 0 else null)
		var hn = []; var hi = []
		for s in ["Left", "Right"]:
			for k in HAND_PTS:
				if sk.find_bone(s + k) >= 0: hn.append(s + k); hi.append(sk.find_bone(s + k))
		C[H.id] = {"joints": names, "idx": idx, "parents": par, "t": [], "pos": [], "surf": _surf_setup(H), "hand_names": hn, "hand_idx": hi, "hand_pos": [], "fret_pos": []}
		if H.guitar:
			PR["guitar_" + H.id] = {"owner": H.id, "t": [], "pos": [], "names": GUITAR_PTS.filter(func(x): return H.gpts.has(x)) + GFRAME_PTS, "surf": _prop_surf_setup(H.guitar)}

func _label_bone(sk: Skeleton3D, b: int) -> String:
	# fingers -> hand, Spring_* -> first non-spring ancestor
	var n = sk.get_bone_name(b)
	while n.begins_with("Spring_") and sk.get_bone_parent(b) >= 0:
		b = sk.get_bone_parent(b); n = sk.get_bone_name(b)
	for s in ["Left", "Right"]:
		if n.begins_with(s + "Hand") and n != s + "Hand": return s + "Hand"
	if n.ends_with("HeadTop_End"): return "Head"
	return n

func _albedo_image(mi: MeshInstance3D, surf: int) -> Image:
	var m = mi.get_active_material(surf)
	if m is BaseMaterial3D and m.albedo_texture:
		var img: Image = m.albedo_texture.get_image()
		if img:
			if img.is_compressed(): img.decompress()
			return img
	return null

func _albedo_color(mi: MeshInstance3D, surf: int) -> Color:
	var m = mi.get_active_material(surf)
	return m.albedo_color if m is BaseMaterial3D else Color.WHITE

func _surf_setup(H) -> Dictionary:
	var sk: Skeleton3D = H.skel
	var pts = []      # [mi, binds(Array of [bone, bindpose]), v, bones4, weights4]
	var rng = RandomNumberGenerator.new(); rng.seed = 1234
	var labels = []; var colors = []
	for mi in H.model.find_children("*", "MeshInstance3D", true, false):
		if mi.skin == null: continue
		if String(mi.name).begins_with("hair_hatless"): continue    # charlie_hair: hatless hair, hidden while the cap is on
		var skin: Skin = mi.skin
		var binds = []
		for b in skin.get_bind_count():
			var bi = skin.get_bind_bone(b)
			if bi < 0: bi = sk.find_bone(skin.get_bind_name(b))
			binds.append([bi, skin.get_bind_pose(b)])
		for s in mi.mesh.get_surface_count():
			var arr: Array = mi.mesh.surface_get_arrays(s)
			var V: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var BI = arr[Mesh.ARRAY_BONES]; var BW = arr[Mesh.ARRAY_WEIGHTS]
			var UV = arr[Mesh.ARRAY_TEX_UV]; var COL = arr[Mesh.ARRAY_COLOR]
			var nb: int = BI.size() / V.size()
			var img = _albedo_image(mi, s); var base = _albedo_color(mi, s)
			# per-label quota: >= 150 per hand, ~3500 total
			var by = {}
			for v in V.size():
				var best = 0; var bw = -1.0
				for k in nb:
					if BW[v * nb + k] > bw: bw = BW[v * nb + k]; best = BI[v * nb + k]
				var lab = _label_bone(sk, binds[best][0])
				if not by.has(lab): by[lab] = []
				by[lab].append(v)
			var total = V.size()
			for lab in by.keys():
				var L: Array = by[lab]
				var want = int(ceil(3500.0 * L.size() / total))
				if lab.ends_with("Hand"): want = max(want, 150)
				want = min(want, L.size())
				for j in want:
					var v: int = L[rng.randi_range(0, L.size() - 1)]
					var bs = []; var ws = []
					for k in nb: bs.append(BI[v * nb + k]); ws.append(BW[v * nb + k])
					pts.append([mi, binds, V[v], bs, ws])
					labels.append(lab)
					var c = base
					if img and UV: c = base * img.get_pixelv(Vector2i(clamp(int(UV[v].x * img.get_width()), 0, img.get_width() - 1), clamp(int(UV[v].y * img.get_height()), 0, img.get_height() - 1)))
					elif COL: c = base * COL[v]
					colors.append([int(c.r8), int(c.g8), int(c.b8)])
	return {"pts": pts, "labels": labels, "colors": colors, "t": [], "pos": []}

func _prop_surf_setup(g: Node3D) -> Dictionary:
	var pts = []; var labels = []; var colors = []
	var rng = RandomNumberGenerator.new(); rng.seed = 99
	for mi in g.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			var arr: Array = mi.mesh.surface_get_arrays(s)
			var V: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]; var UV = arr[Mesh.ARRAY_TEX_UV]; var COL = arr[Mesh.ARRAY_COLOR]
			var img = _albedo_image(mi, s); var base = _albedo_color(mi, s)
			for j in min(600, V.size()):
				var v = rng.randi_range(0, V.size() - 1)
				pts.append([mi, V[v]]); labels.append(String(mi.name))
				var c = base
				if img and UV: c = base * img.get_pixelv(Vector2i(clamp(int(UV[v].x * img.get_width()), 0, img.get_width() - 1), clamp(int(UV[v].y * img.get_height()), 0, img.get_height() - 1)))
				elif COL: c = base * COL[v]
				colors.append([int(c.r8), int(c.g8), int(c.b8)])
	return {"pts": pts, "labels": labels, "colors": colors, "t": [], "pos": []}

func _r(v: Vector3) -> Array:
	return [snappedf(v.x, 0.0001), snappedf(v.y, 0.0001), snappedf(v.z, 0.0001)]

# SkeletonModifier3D results (TwoBoneIK3D legs, springs) exist only while the skeleton updates (the pose is restored afterwards),
# so each hero is recorded from its skeleton_updated signal after sample(t) armed it (godot_fix_guitar: the v1/v2 dumps read
# the pre-IK pose). main.gd --dump_sync direct = old behaviour.
var pending = {}       # hero id -> [t, do_surf]
var wired = false
var direct = false

func _wire() -> void:
	wired = true
	for H in heroes:
		H.skel.skeleton_updated.connect(_on_updated.bind(H))

func _on_updated(H) -> void:
	if not pending.has(H.id): return
	var a: Array = pending[H.id]; pending.erase(H.id)
	_record_hero(H, a[0], a[1])
	for pid in PR.keys():
		if PR[pid]["owner"] == H.id: _record_prop(pid, a[0], a[1])

func _flush(H) -> void:
	if not pending.has(H.id): return
	var a: Array = pending[H.id]; pending.erase(H.id)
	_record_hero(H, a[0], a[1])
	for pid in PR.keys():
		if PR[pid]["owner"] == H.id: _record_prop(pid, a[0], a[1])

func sample(t: float) -> void:
	var do_surf = (n % surf_every) == 0
	if direct:
		for H in heroes: _record_hero(H, t, do_surf)
		for pid in PR.keys(): _record_prop(pid, t, do_surf)
	else:
		if not wired: _wire()
		for H in heroes:
			_flush(H)   # skeleton did not update since the last sample: record what it has now
			pending[H.id] = [t, do_surf]
	n += 1

func _record_hero(H, t: float, do_surf: bool) -> void:
	if true:
		var c: Dictionary = C[H.id]
		var sk: Skeleton3D = H.skel
		c["t"].append(snappedf(t, 0.00001))
		if not H.visible:
			var nr = []
			for i in c["idx"]: nr.append([null, null, null])
			c["pos"].append(nr)
		else:
			var gx = sk.global_transform
			var row = []
			for i in c["idx"]: row.append(_r(gx * sk.get_bone_global_pose(i).origin))
			c["pos"].append(row)
		var hrow = []
		for i in c["hand_idx"]: hrow.append(_r(sk.global_transform * sk.get_bone_global_pose(i).origin) if H.visible else [null, null, null])
		c["hand_pos"].append(hrow)
		# (fret_hold) fretting-hand skin sample points (fret_hold.gd), for bakeoff/qa/fret_qa.py
		if H.fret != null:
			var frow = []
			if H.visible:
				for q in H.fret.sample_world(): frow.append(_r(q))
			c["fret_pos"].append(frow)
		if do_surf:
			var S: Dictionary = c["surf"]
			S["t"].append(snappedf(t, 0.00001))
			if not H.visible:
				var nr2 = []
				for p in S["pts"]: nr2.append([null, null, null])
				S["pos"].append(nr2)
			else:
				var gx2 = sk.global_transform
				var cache = {}
				var row2 = []
				for p in S["pts"]:
					var binds: Array = p[1]; var v: Vector3 = p[2]
					var acc = Vector3.ZERO
					for k in p[3].size():
						var w: float = p[4][k]
						if w <= 0.0: continue
						var bb: int = p[3][k]
						if not cache.has(bb): cache[bb] = gx2 * sk.get_bone_global_pose(binds[bb][0]) * binds[bb][1]
						acc += (cache[bb] * v) * w
					row2.append(_r(acc))
				S["pos"].append(row2)

func _record_prop(pid: String, t: float, do_surf: bool) -> void:
	if true:
		var pr: Dictionary = PR[pid]
		var H = null
		for h in heroes: if h.id == pr["owner"]: H = h
		pr["t"].append(snappedf(t, 0.00001))
		var row = []
		var GT: Transform3D = H.guitar.global_transform
		for nm in pr["names"]:
			match nm:
				"g_origin": row.append(_r(GT.origin))
				"g_xtip": row.append(_r(GT * Vector3(0.1, 0, 0)))
				"g_ytip": row.append(_r(GT * Vector3(0, 0.1, 0)))
				"g_ztip": row.append(_r(GT * Vector3(0, 0, 0.1)))
				_: row.append(_r(H.gpts[nm].global_position))
		pr["pos"].append(row)
		if do_surf:
			var S: Dictionary = pr["surf"]
			S["t"].append(snappedf(t, 0.00001))
			var row2 = []
			for p in S["pts"]: row2.append(_r(p[0].global_transform * p[1]))
			S["pos"].append(row2)
			# (godot_v6) strap ribbon vertices (world, rows across, row-major along the strap) + signed gap (hero strap_v2.gd) for guitar_qa.py
			if H.visible and H.strap_rows > 0 and H.strap_pos.size() > 0:
				if not pr.has("strap"): pr["strap"] = {"t": [], "rows": H.strap_rows, "pos": [], "gap": []}
				var st: Dictionary = pr["strap"]
				st["t"].append(snappedf(t, 0.00001))
				var sp = []; var sg = []
				for q in H.strap_pos: sp.append(_r(q))
				for g in H.strap_gap: sg.append(snappedf(g, 0.0001))
				st["pos"].append(sp); st["gap"].append(sg)

func finish() -> void:
	for H in heroes: _flush(H)
	var doc = {"format": "bakeoff-pose-v1", "source": "Godot 4.7.2 bakeoff/godot (hero.gd: AnimationTree + TwoBoneIK3D + SpringBoneSimulator3D + CharacterBody3D jump)",
		"config": "godot", "units": "m", "up": "+Y", "handedness": "right", "time": "song seconds", "ground_y": 0.0, "characters": {}, "props": {}}
	var order = heroes.duplicate()
	order.sort_custom(func(a, b): return ["jade", "max", "charlie"].find(a.id) < ["jade", "max", "charlie"].find(b.id))
	for H in order:
		var c: Dictionary = C[H.id]; var S: Dictionary = c["surf"]
		var ch = {"joints": c["joints"], "parents": c["parents"], "t": c["t"], "pos": c["pos"], "height_m": float(H.SJ["heroes"][H.id]["height_m"])}
		if S["pts"].size() > 0: ch["surface"] = {"labels": S["labels"], "colors": S["colors"], "t": S["t"], "pos": S["pos"]}
		ch["extra"] = {"hand": {"names": c["hand_names"], "pos": c["hand_pos"]}}
		if H.fret != null:
			ch["extra"]["fret"] = {"on": H.fret.on, "labels": H.fret.labels, "pos": c["fret_pos"], "chord": H.fret.P["chord"], "guitar": H.fret.P["guitar"],
				"targets": H.fret.P["targets"], "thumb_style": H.fret.P["thumb_style"], "side": H.fret.side}
		doc["characters"][H.id] = ch
	for pid in PR.keys():
		var pr: Dictionary = PR[pid]
		var nm: Array = pr["names"]
		var caps = []
		if nm.has("body_top") and nm.has("headstock_end"): caps.append({"name": "neck", "a": "body_top", "b": "headstock_end", "radius": 0.03})
		if nm.has("body_bottom") and nm.has("body_top"): caps.append({"name": "body_core", "a": "body_bottom", "b": "body_top", "radius": 0.06})
		var S: Dictionary = pr["surf"]
		doc["props"][pid] = {"kind": "guitar", "owner": pr["owner"], "t": pr["t"], "points": {"names": nm, "pos": pr["pos"]}, "capsules": caps,
			"grips": {"LeftHand": ["grip_neck"], "RightHand": ["strum", "grip_body"]}, "grip_radius_m": 0.12,
			"guitar_shape": GSHAPE.get(_gkind(pr["owner"]), {}), "fretting_hand": "LeftHand", "strumming_hand": "RightHand",
			"free_windows": _free_windows(pr["owner"]),
			"surface": {"labels": S["labels"], "colors": S["colors"], "t": S["t"], "pos": S["pos"]}}
		if pr.has("strap"): doc["props"][pid]["strap"] = pr["strap"]
	var f = FileAccess.open(out_path, FileAccess.WRITE)
	f.store_string(JSON.stringify(doc))
	f.close()
	print("[dump] wrote ", out_path, " samples ", n)

func _gkind(owner: String) -> String:
	return {"max": "strat", "charlie": "acoustic"}.get(owner, "")

func _free_windows(owner: String) -> Dictionary:
	# times a hand is allowed off the guitar (Charlie's hat throw): guitar_qa skips that hand's grip checks there
	for H in heroes:
		if H.id == owner and owner == "charlie" and H.tm.has("marks") and H.tm["marks"].has("hat_main"):
			var w: Array = H.tm["marks"]["hat_main"]["window"]
			return {"RightHand": [[float(w[0]), float(w[1])]]}
	return {}
