extends RefCounted
## Act-3 TALOS world, native (port of engine/src/scenes/act3/world/build.js + its builders), dispatcher over MODULES.
## A module is a script with `const GROUPS := [...]` and `static func build(group: String) -> Array` returning object dicts:
##   {id, oracle (export manifest index, for diffing only; -1 = none), kind "mesh"|"inst", geo (PlaythruGeo, CCW three.js order),
##    inst_xf (PackedFloat32Array 16 floats/instance, column-major like three's instanceMatrix), inst_col (rgb linear),
##    matrix (16 doubles column-major = the engine's matrixWorld), mat (spec from mat.gd), cast, recv}
## Groups are built independently and cached by native_world.gd (hash = shared files + the module file).
## Modules missing on disk are skipped (parallel porting).

const MODULES := ["base_w", "turn_w", "detail_w", "compose_w", "props_w", "chute_w", "k8ground_w", "rooma_w", "dropfx_w", "k8beam_w", "room2_w", "roomb_w", "v2fx_w", "st_w", "stfx_w", "db_w", "dbfx_w"]   # (db) dbfx_w: the firefly crowd (FXP)   # (db) db_w: world_bt objects the dance battle hides (pencil, petals, sparks)   # (st) stfx_w: stage FX (bugs, checker floor, spot cones + pools)   # (st) the stage SYNTAX books   # (v2fx) verse-2 FX props   # (v2) verse-2 Room 2 + Room B (+ letters, flowers, the 一 bridge)   # (rooma) Room A of act3.drop; (dropfx) drop FX props; (a2) k8beam_w: the k08b sunbeam cone
const SHARED := ["res://builders/act3/proto.gd", "res://builders/act3/mat.gd", "res://builders/act3/tex.gd"]

static func _mod(m: String):
	var p := "res://builders/act3/%s.gd" % m
	return load(p) if FileAccess.file_exists(p) else null

static func groups() -> Array:
	var out := []
	for m in MODULES:
		var s = _mod(m)
		if s != null: out.append_array(s.GROUPS)
	return out

static func module_of(group: String) -> String:
	for m in MODULES:
		var s = _mod(m)
		if s != null and group in s.GROUPS: return m
	return ""

static func build(group: String) -> Array:
	var m := module_of(group)
	if m == "": push_error("unknown group " + group); return []
	return _mod(m).build(group)
