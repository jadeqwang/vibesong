extends Node
# QA-only (unit JADE, engine/checkpoints/native_drop_a2_jade.md): Jade's hand-held props (playthru hand_prop layer) over a song range:
# per-frame finger / palm penetration into the prop, contact points, wrap, wrist flexion / deviation, tip-leads-the-motion; JSON out.
#   godot --headless --path bakeoff/godot_native res://tools/jade_hand_qa.tscn -- --cfg ABS/jade.json --from 86.392 --to 88.03 --out ABS.json
const Char = preload("res://addons/playthru/character/character.gd")
var A = {}
var H = null
var HP = null
var t := 0.0
var t1 := 0.0
var rate := 120.0
var rows := []
const SkinU = preload("res://addons/playthru/core/skinning.gd")
var hair_pts = []
var torso_pts = []

func _ready() -> void:
	var a = OS.get_cmdline_user_args(); var i = 0
	while i < a.size():
		if a[i].begins_with("--"): A[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
		i += 1
	H = Char.new(); add_child(H); H.load_config(A["cfg"])
	for L in H.layers:
		if L.has_method("qa_frame"): HP = L
	if A.has("hair"):   # long-hair check: hair samples (Spring_HairBack* dominant) vs torso samples: nearest distance per hair point
		var hb = []
		for b in H.skel.get_bone_count():
			if H.skel.get_bone_name(b).begins_with("Spring_HairBack"): hb.append(H.skel.get_bone_name(b))
		hair_pts = SkinU.sample_by_bones(H.skel, H.model, hb, 150, 5)
		torso_pts = SkinU.sample_by_bones(H.skel, H.model, ["Spine", "Spine1", "Spine2", "LeftShoulder", "RightShoulder", "LeftArm", "RightArm"], 300, 6, ["hair_down"])
	t = float(A.get("from", "86.392")); t1 = float(A.get("to", "88.03")); rate = float(A.get("rate", "120"))

func _process(_dt: float) -> void:
	if t > t1 + 1e-6:
		var f = FileAccess.open(A["out"], FileAccess.WRITE)
		f.store_string(JSON.stringify({"solve": HP.report, "frames": rows})); f.close()
		print("[jade_hand_qa] wrote %s (%d frames)" % [A["out"], rows.size()]); get_tree().quit(); return
	H.pose_at(t)
	var row = {"t": t, "p": HP.qa_frame(t, 1.0 / rate)}
	if not hair_pts.is_empty() and rows.size() % int(A.get("hair_every", "6")) == 0:
		var hp = SkinU.skin(H.skel, hair_pts); var tp = SkinU.skin(H.skel, torso_pts)
		var near = 0; var mind = 1e9
		for p in hp:
			var m = 1e9
			for q in tp: m = min(m, p.distance_squared_to(q))
			m = sqrt(m); mind = min(mind, m)
			if m < 0.008: near += 1
		row["hair"] = {"n": hp.size(), "near8mm": near, "min_mm": snappedf(mind * 1000.0, 0.1)}
	rows.append(row)
	t += 1.0 / rate
