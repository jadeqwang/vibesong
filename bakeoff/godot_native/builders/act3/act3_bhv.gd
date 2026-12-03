extends RefCounted
## Act-3 scene BEHAVIOUR registry (engine/checkpoints/godot_native_behaviour.md): the native port of what the engine's act3
## scene code does per frame (turn.js frame() + roadState + paint ledger + look + camera) for 81.367-86.385, as
## PlaythruBehaviour modules (addons/playthru/behaviour/) writing a PlaythruSceneState keyed by native world object id.
## look/native_main.gd runs them with `--bhv native` (default off = the gw2 path: objects replay the oracle tracks.json);
## tools/bhv_dump.gd + tools/bhv_diff.py check them against the oracle recording headless.
## Modules missing on disk are skipped (parallel porting). Order matters: later modules may read what earlier ones wrote.
const MODULES := ["turn_bhv", "fx_bhv", "look_bhv", "drop_bhv", "v2_bhv", "st_bhv", "db_bhv", "drop_fx_bhv", "v2_fx_bhv", "stage_fx_bhv", "db_bugs_bhv", "db_fx_bhv", "k8ground_bhv"]   # (db) db_fx_bhv: the firefly crowd (FXP; reads db_bhv S.cam)   # (db) db_bugs_bhv after stage_fx_bhv: the dance-battle bugs + spot cones/pools + checker from 110.45 (FXB)   # (db) db_bhv after st_bhv: the dance battle from 110.4667 (st_bhv stops there)   # (st) stage_fx_bhv: the stage FX from 109.6   # (st) st_bhv after v2_bhv (the stage window from 109.6; v2_bhv stops at 107.22)   # (v2fx) v2_fx_bhv after v2_bhv + drop_fx_bhv (reads W's Room B gems + S.cam; overrides the reused dropfx ids from 94.204)   # (drop) drop_bhv: act3.drop from DROP_T0; (dropfx) drop_fx_bhv after drop_bhv (reads its Room A state + S.cam); (k8ground) reads S.cam: keep it last
const DROP_T0 := 86.385
const Cue = preload("res://addons/playthru/behaviour/cue.gd")

## engine/src/scenes/act3/common.js CUE (measured micro-cues) + the turn constants several modules share
const CUE := {
	"roll": [77.757, 77.895, 78.033, 78.17, 78.308, 78.446, 78.583, 78.721, 78.859, 78.996, 79.134, 79.272],
	"chant": [79.36, 79.536, 79.767, 80.309], "lastHit": 79.82, "silence": [79.87, 80.805], "impact": 80.815, "b49": 81.058,
	"whistle": [81.87, 82.93, 84.15, 85.19, 85.63], "pairs": [82.265, 83.09, 85.56, 86.385, 88.86, 89.68],
}
const TREE_HITS := [[81.87, 0], [82.93, 1], [84.15, 2], [85.19, 3], [85.63, 4]]   # paintlog.js: Jade's cypress flicks [t, avenue k]
const HAT := [[81.93, 82.1, 82.42], [82.5, 82.84, 83.24], [84.98, 85.3, 85.66], [85.78, 86.04, 86.36]]   # turn.js boomerang: throw, tag, catch

static func modules() -> Array:
	var out := []
	for m in MODULES:
		var p := "res://builders/act3/%s.gd" % m
		if not FileAccess.file_exists(p): continue
		var sc = load(p)   # (a2) a module that fails to parse (another unit mid-edit) is skipped with an error, not fatal to the rest
		if sc == null or not sc.can_instantiate(): push_error("[bhv] module %s failed to load: skipped" % m); continue
		out.append(sc.new())
	return out

## shared setup context. objs: native object id -> {matrix (build-time world, 16 col-major), oracle, uuid, mat}
static func make_ctx(native_objs: Array, uuid_of: Dictionary, extra: Dictionary = {}) -> Dictionary:
	var by_id := {}
	for o in native_objs: by_id[str(o["id"])] = {"matrix": o["matrix"], "oracle": int(o.get("oracle", -1)), "uuid": uuid_of.get(str(o["id"]), ""), "mat": o.get("mat", {}), "kind": o.get("kind", "mesh"), "k8": o.get("k8", null)}   # (k8ground) k8 = k8ground_w.gd chunk record
	var tj = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://../../analysis/timing.json")))
	var c := {"objs": by_id, "beats": Cue.Beats.from_doc(tj), "fps": 30.0, "U": 44.375}
	c.merge(extra, true)
	return c
