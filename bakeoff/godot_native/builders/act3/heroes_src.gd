extends RefCounted
## Hero positions for the native act-3 behaviour (fx_bhv: beam origins, Charlie's boomerang hand, footfall dust), in ENGINE units u
## (44.375 u = 1 m, engine world frame = Godot world * 44.375). Two sources:
##   "godot"  (RUNTIME) ctx.hero_nodes = {jade|max|charlie: scripts/hero.gd node}, already posed at t by native_main: bones of the
##            Godot cast (hero.skel / hero.gpts). Only the CURRENT pose exists, so point() ignores t (it must be the pose time).
##   "engine" (HEADLESS fallback, or ctx.hero_src = "engine") data/heroes_engine_82_86.json (tools/heroes_engine_table.py): the
##            engine's own mocap cast recorded at 120 Hz (bakeoff/qa dump, same query as the oracle export), linear in t.
## point(hero, what, t) -> [x, y, z] (u) or null (hero absent); what: root (ground point of the engine MotionTrack state = what
## turn.js's MO.tr[n].state(t) x/z are), hips, hand_r, hand_l, pencil_tip, guitar_strum, head.
## footfalls(hero) -> [{t, foot, x, z, h}] (the gait's footfalls = hero timemap contact starts; x/z/h = engine root state at that time;
## shared by both sources: a past pose cannot be read from the live Godot heroes).
const U := 44.375
const TAB := "res://data/heroes_engine_82_86.json"
const Cue = preload("res://addons/playthru/behaviour/cue.gd")
const WalkRoot = preload("res://builders/act3/walk_root.gd")

## engine root state vs the recorded pelvis ("legs" joint): root = legs + R_legs (ox, 0, oz) once the mocap walk view runs
## (t >= tA, walkMix.js); before tA the track holds the landing spot (turn.js land / ZOF). Charlie's offset measured from the
## oracle boomerang (+-0.02 u after 82.7); Jade / Max from the footfall puffs (tools/bhv_burst_diff.py --fit).
const ROOT_OFF := {"jade": [0.0, 0.0], "max": [0.0, 0.0], "charlie": [0.66, -0.14]}
const TA := {"jade": 82.044, "max": 82.044, "charlie": 82.456}        # walk mix hand-over (engine log / timemaps tA)
const ZOF := {"jade": 0.0, "charlie": -7.0, "max": 7.0}
const HEAD0 := {"jade": 40.0, "charlie": 30.0, "max": 40.0}            # landing heading (deg), turn.js mk()
const BONES := {"hips": "Hips", "hand_r": "RightHand", "hand_l": "LeftHand", "pencil_tip": "RightHand", "head": "Head"}

var mode := "engine"
var nodes := {}
var tab := {}
var _ff := {}
var WR = null                               # walk_root.gd: the engine's exact MO.tr[n].state(t) x / z (shared via ctx.walk_root)

func _init(ctx: Dictionary = {}) -> void:
	nodes = ctx.get("hero_nodes", {})
	mode = str(ctx.get("hero_src", "godot" if not nodes.is_empty() else "engine"))
	var p := ProjectSettings.globalize_path(TAB)
	if FileAccess.file_exists(p): tab = JSON.parse_string(FileAccess.get_file_as_string(p))
	elif mode == "engine": push_error("[heroes_src] missing " + p + " (tools/heroes_engine_table.py)")
	WR = ctx.get("walk_root", null)
	if WR == null and ctx.has("beats"):
		var eng := ProjectSettings.globalize_path("res://").path_join("../../engine").simplify_path()
		WR = WalkRoot.new(ctx["beats"], eng.path_join("assets/mocap/mocapMix/mix_rig.json"))
		ctx["walk_root"] = WR

## the landing spot (turn.js: land = chuteAt(W_LAND).x +9 / -10, STAND.charlie; z = ZOF)
static func land(n: String) -> Array:
	if n == "charlie": return [205.0, -7.0]
	var x := _chute_x(81.62)
	return [x + 9.0, 0.0] if n == "jade" else [x - 10.0, 7.0]
static func _chute_x(t: float) -> float: return 68.0 + (205.0 - 68.0) * Cue.smooth(Cue.snap(80.815), 81.8, t)

func point(n: String, what: String, t: float):
	if what == "root" and WR != null:   # exact engine root path in both modes (the Godot cast is placed on the same path)
		var xz: Array = WR.root(n, t); return [xz[0], 0.0, xz[1]]
	if mode == "godot" and nodes.has(n): return _godot(n, what)
	return _engine(n, what, t)

# ------------------------------------------------------------------ engine table
func _row(n: String, key: String, t: float):
	if tab.is_empty(): return null
	var A: Array = tab["heroes"][n][key]; var f := (t - float(tab["t0"])) * float(tab["rate"])
	var i := clampi(int(floor(f)), 0, A.size() - 2); var u := clampf(f - i, 0.0, 1.0)
	var a = A[i]; var b = A[i + 1]
	if a == null and b == null: return null
	if a == null: return b.duplicate()
	if b == null: return a.duplicate()
	var o := []
	for c in a.size(): o.append(float(a[c]) + (float(b[c]) - float(a[c])) * u)
	return o

## engine root state {x, z, h} (h: heading, forward = (cos h, sin h) in x/z)
## engine state heading h (walkMix.js view.state): before tA the base track's (= the landing heading while the base path has not
## moved, walk_root checks this), then blended over FADE into root15's h = take heading (traj[2]) + th2
func heading(n: String, t: float) -> float:
	var b := deg_to_rad(HEAD0[n]); var r: Dictionary = WR.R[n]; var tA: float = r["tA"]
	if t < tA: return b
	var m: float = WR.traj_at(r, WR.tau(r, t))[2] + float(r["th2"]); var w := WalkRoot.smooth01((t - tA) / WalkRoot.FADE)
	return m if w >= 1.0 else b + WalkRoot.wrap_pi(m - b) * w

func root_state(n: String, t: float):
	if WR != null:
		var xz: Array = WR.root(n, t)
		return {"x": xz[0], "z": xz[1], "h": heading(n, t)}
	if t < float(TA[n]):
		var l := land(n); return {"x": l[0], "z": l[1], "h": deg_to_rad(HEAD0[n])}
	var p = _row(n, "hips", t); var hx = _row(n, "hx", t)
	if p == null or hx == null: return null
	var o: Array = ROOT_OFF[n]
	return {"x": p[0] + hx[0] * o[0] - hx[1] * o[1], "z": p[2] + hx[1] * o[0] + hx[0] * o[1], "h": atan2(hx[1], hx[0])}

func _engine(n: String, what: String, t: float):
	match what:
		"root":
			var s = root_state(n, t)
			return null if s == null else [s["x"], 0.0, s["z"]]
		"hips": return _row(n, "hips", t)
		"hand_r", "pencil_tip": return _row(n, "hand_r", t)   # the r10 figure holds no pencil item: turn.js falls back to hand('R')
		"hand_l": return _row(n, "hand_l", t)
		"head": return _row(n, "head", t)
		"guitar_strum": return _row(n, "strum", t)
	return null

func footfalls(n: String) -> Array:
	if _ff.has(n): return _ff[n]
	var out := []
	if not tab.is_empty():
		for f in tab["heroes"][n]["footfalls"]:
			var s = root_state(n, float(f["t"]))
			if s != null: out.append({"t": float(f["t"]), "foot": f["foot"], "x": s["x"], "z": s["z"], "h": s["h"]})
	_ff[n] = out
	return out

# ------------------------------------------------------------------ live Godot cast
func _bone(H, name: String):
	if H.skel == null or not H.bidx.has(name): return null
	var p: Vector3 = H.skel.global_transform * H.skel.get_bone_global_pose(H.bidx[name]).origin
	return [p.x * U, p.y * U, p.z * U]

func _godot(n: String, what: String):
	var H = nodes[n]
	if H == null or not H.visible: return null
	match what:
		"root":
			var p = _bone(H, "Hips")
			return null if p == null else [p[0], 0.0, p[2]]
		"guitar_strum":
			if H.gpts.has("strum"):
				var g: Vector3 = H.gpts["strum"].global_position
				return [g.x * U, g.y * U, g.z * U]
			return _bone(H, "RightHand")
	if BONES.has(what): return _bone(H, BONES[what])
	return null
