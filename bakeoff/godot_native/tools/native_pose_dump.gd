extends "res://look/native_main.gd"
# QA-only (engine/checkpoints/native_world_v8.md, 2026-12-02): native_main + a bakeoff-pose-v1 dump of the heroes at the native clip's
# OWN sample times (first sub-frame of every output frame = 30 Hz; the hero clock / Jade's physics clock run exactly as in a render).
# tools/pose_dumper.gd = verbatim copy of bakeoff/godot/scripts/dumper.gd. Does not change native_main / scene behaviour.
# Run: tools/pose_dump.sh <tag>  (PRESET=v7|v8; world dropped with --oracle 0 for speed: heroes do not read the world)
var dumper = null
var dumped = false

func _ready() -> void:
	super()
	dumper = load("res://tools/pose_dumper.gd").new()
	dumper.setup(heroes, P(A["dump"]), 30.0, int(A.get("surf_every", "1")))

func _process(dt: float) -> void:
	if step + 1 >= plan.size() and not dumped:
		dumped = true; dumper.finish()
	super(dt)
	if step >= 0 and step < plan.size() and int(plan[step]["i"]) == 0: dumper.sample(float(plan[step]["t"]))
