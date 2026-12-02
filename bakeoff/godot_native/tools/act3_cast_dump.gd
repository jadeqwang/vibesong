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
		dumper.finish(p); print("[act3_cast_dump] wrote ", p); get_tree().quit(); return
	for H in chars: H.pose_at(t)
	dumper.sample(t)
	t += 1.0 / rate
	if t > t1 + 1e-6: quitting = true
