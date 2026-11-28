extends RefCounted
# (fret_hold, 2026-11-27) `--fret hold`: ONE static chord hand per guitarist, held rigidly on the guitar neck for the whole shot.
# Data (engine-neutral, bakeoff/common/fret/): cast.json (character -> guitar, chord, pose file), pose_<char>_<guitar>_<chord>.json
# solved offline on the skinned hand mesh by bakeoff/common/tools/fret_solve.py: Hand bone rotation + wrist in the guitar frame,
# elbow pole (guitar frame), finger bone local rotations, QA sample points (bone-local bind offsets + weights).
# Per pose: wrist = guitar * hand.p (arm 2-bone IK, elbow pole = guitar * elbow_pole), Hand global basis = guitar basis * hand.q
# (forearm takes half the roll as everywhere else), finger bones = stored local rotations. No chord changes, no timing.
# Runs AFTER the guitar layer (guitar_natural.gd or hero._guitar_and_hands), so the strumming hand / strap / guitar are untouched.
var H
var on = false                  # pose applied (`--fret hold`); false = only QA sample points (dump before/after comparisons)
var P = {}                      # pose json
var side = "Left"
var hand_q = Quaternion()
var hand_p = Vector3.ZERO
var pole = Vector3.ZERO
var bones = {}                  # bone idx -> Quaternion (local)
var pts = []                    # [[label, [bone idx...], [Vector3 off...], [w...]]...]
var labels = PackedStringArray()

static func load_for(hero, apply: bool):
	var path = hero.common + "/fret/cast.json"
	if not FileAccess.file_exists(path): return null
	var cast = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not cast.has(hero.id): return null
	# (v7) cast pose_by_carriage {tag: file}: pose solved against that carriage layer's shoulder track (hero.carriage = active tag)
	var pname = String(cast[hero.id]["pose"]); var pbc = cast[hero.id].get("pose_by_carriage", {})
	if hero.carriage != "" and pbc.has(hero.carriage): pname = String(pbc[hero.carriage])
	var pf = hero.common + "/fret/" + pname
	if not FileAccess.file_exists(pf):
		print("[hero %s] fret hold: no pose file %s" % [hero.id, pf]); return null
	var f = load("res://scripts/fret_hold.gd").new()
	f.setup(hero, JSON.parse_string(FileAccess.get_file_as_string(pf)), apply)
	return f

func setup(hero, pose: Dictionary, apply: bool) -> void:
	H = hero; P = pose; on = apply; side = String(P.get("side", "Left"))
	var q: Array = P["hand"]["q"]; hand_q = Quaternion(q[0], q[1], q[2], q[3]).normalized()
	var p: Array = P["hand"]["p"]; hand_p = Vector3(p[0], p[1], p[2])
	var e: Array = P["elbow_pole"]; pole = Vector3(e[0], e[1], e[2])
	for bn in P["bones"].keys():
		var b: int = H.skel.find_bone(bn)
		if b < 0: continue
		var r: Array = P["bones"][bn]; bones[b] = Quaternion(r[0], r[1], r[2], r[3]).normalized()
	for sp in P["sample_pts"]:
		var bi = []; var offs = []; var ws = []
		for k in sp["bones"].size():
			bi.append(H.skel.find_bone(sp["bones"][k])); var o: Array = sp["off"][k]; offs.append(Vector3(o[0], o[1], o[2])); ws.append(float(sp["w"][k]))
		pts.append([sp["label"], bi, offs, ws]); labels.append(sp["label"])
	print("[hero %s] fret hold %s: %s on %s (pose %s, solved %s; qa %s)" % [H.id, "ON" if on else "qa-only", P["chord"], P["guitar"], P["character"], P.get("solved", "?"), JSON.stringify(P.get("qa", {}))])

func cam_x() -> float:
	return float(P.get("cam_x", 0.4))

func _guitar_in_skel() -> Transform3D:
	var G: Transform3D = H.skel.global_transform.affine_inverse() * H.guitar.global_transform
	return Transform3D(G.basis.orthonormalized(), G.origin)

func pose(_t: float) -> void:
	if not on or H.guitar == null: return
	var G = _guitar_in_skel()
	var W: Vector3 = G * hand_p
	H._arm_ik(side, W, G * pole)
	H._set_hand(side, G.basis * Basis(hand_q), 0.5)
	for b in bones.keys(): H.skel.set_bone_pose_rotation(b, bones[b])

func sample_world() -> PackedVector3Array:
	# QA sample points (world), LBS: sum w * bone_global_pose * off
	var out = PackedVector3Array(); var gx: Transform3D = H.skel.global_transform; var cache = {}
	for sp in pts:
		var acc = Vector3.ZERO
		for k in sp[1].size():
			var b: int = sp[1][k]
			if not cache.has(b): cache[b] = H.skel.get_bone_global_pose(b)
			acc += ((cache[b] as Transform3D) * (sp[2][k] as Vector3)) * float(sp[3][k])
		out.append(gx * acc)
	return out
