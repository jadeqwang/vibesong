extends Node
# QA-only (engine/checkpoints/smooth_cast_act3.md): the act-3 smooth cast (playthru PlaythruCharacter, configs bakeoff/act3_cast/cast/*.json)
# posed at 120 Hz over a song range and dumped as bakeoff-pose-v1 for playthru qa/run.py (pops, feet slide, sinks). No world, no render.
#   godot --headless --path bakeoff/godot_native res://tools/act3_cast_dump.tscn -- --cast ../act3_cast/cast --from 86.392 --to 88.05 --dump out/<tag>.pose.json
const Runner = preload("res://addons/playthru/runner/runner.gd")
const Char = preload("res://addons/playthru/character/character.gd")
var A = {}
var chars = []
var dumper = null
var t := 0.0
var t1 := 0.0
var rate := 120.0
var quitting := false

func _ready() -> void:
	var a = OS.get_cmdline_user_args(); var i = 0
	while i < a.size():
		if a[i].begins_with("--"): A[a[i].substr(2)] = a[i + 1] if i + 1 < a.size() and not a[i + 1].begins_with("--") else "1"
		i += 1
	var cdir = ProjectSettings.globalize_path("res://").path_join(A.get("cast", "../act3_cast/cast")).simplify_path()
	for h in A.get("heroes", "max,charlie,jade").split(","):
		var H = Char.new(); add_child(H); H.load_config(cdir.path_join(h + ".json")); chars.append(H)
	t = float(A.get("from", "86.392")); t1 = float(A.get("to", "88.05")); rate = float(A.get("rate", "120"))
	dumper = Runner.make_dumper(chars, {"config": "act3_smooth", "surf_every": int(A.get("surf_every", "3"))})

func _process(_dt: float) -> void:
	if quitting:
		var p = ProjectSettings.globalize_path("res://").path_join(A["dump"]).simplify_path()
		dumper.finish(p); print("[act3_cast_dump] wrote ", p)
		if A.has("props_out"):   # (v2cast)
			var f = FileAccess.open(ProjectSettings.globalize_path("res://").path_join(A["props_out"]).simplify_path(), FileAccess.WRITE); f.store_string(JSON.stringify(PS)); f.close()
		get_tree().quit(); return
	for H in chars: H.pose_at(t)
	dumper.sample(t)
	if A.has("props_out"): _props_sample()   # (v2cast)
	t += 1.0 / rate
	if t > t1 + 1e-6: quitting = true

# (v2cast) --props_out FILE: per sample, every hand-held prop holder (hand_prop_* nodes: origin = the prop's tip end, basis) and each
# reach layer's palm frame (palm centre, d / n / a) per hand, world metres -> hand-object contact QA (tools/v2_contacts.py, v2_tip.py)
var PS := {"t": [], "c": {}}
func _props_sample() -> void:
	PS["t"].append(snappedf(t, 0.0001))
	for H in chars:
		var e = PS["c"].get(H.id, {})
		for n in H.find_children("hand_prop_*", "Node3D", true, false):
			var g: Transform3D = n.global_transform
			if not e.has(n.name): e[n.name] = []
			e[n.name].append([g.origin.x, g.origin.y, g.origin.z, g.basis.x.x, g.basis.x.y, g.basis.x.z, g.basis.y.x, g.basis.y.y, g.basis.y.z, g.basis.z.x, g.basis.z.y, g.basis.z.z, 1 if n.visible else 0])
		var seen = {}
		for L in H.layers:
			if not L.has_method("palm_frame") or seen.has(L.hand): continue
			seen[L.hand] = true
			var ih: int = H.bidx[L.hand + "Hand"]; var Hg: Transform3D = H.gp(ih)
			var F: Basis = H.skel.global_transform.basis * L.palm_frame(Hg.basis); var pc: Vector3 = H.skel.global_transform * L.palm_centre(Hg.basis, Hg.origin)
			var k = "palm_" + L.hand
			if not e.has(k): e[k] = []
			e[k].append([pc.x, pc.y, pc.z, F.x.x, F.x.y, F.x.z, F.y.x, F.y.y, F.y.z, F.z.x, F.z.y, F.z.z, float(L.last.get("w", 0.0))] + (_v(L.last["palm"]) if L.last.has("palm") and float(L.last.get("w", 0.0)) > 0.0 else [pc.x, pc.y, pc.z]))
		PS["c"][H.id] = e

func _v(p: Vector3) -> Array:
	return [p.x, p.y, p.z]
