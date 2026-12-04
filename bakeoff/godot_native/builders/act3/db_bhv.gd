extends "res://addons/playthru/behaviour/behaviour.gd"
## (db) Act-3 behaviour module "db_bhv": the DANCE BATTLE (bakeoff/godot_native/out/db/DANCE_BRIEF.md, engine/checkpoints/native_battle_world.md
## "DANCE"), t >= snap(T1_CUT) = 110.4667 (st_bhv stops there) to the flood 119.02. New shots (no engine counterpart), world = the world_st
## (110.4667-112.4333) + world_bt (112.4667-119.0) exports. Owns: S.cam (cameras A-D, cut on the bar lines), the look (battle LOOK + a gradual
## sunset -> blue-hour dusk grade), S.glob + the three stage SpotLights on the heroes (steady, pulsing on the beat from the band's answer),
## the mesa-B paint ledger (the three stop pools only), and HIDES everything menu-battle: the SYNTAX books, P.burst / P.sparks / P.petals, the
## giant pencil (db_w.gd stand-ins mapped onto the world_bt records), the k08b sunbeam.
## Statics for FXB / FXP / CAST / OVL: shot_at(t), spot_at(t, i, beat), hero_spot_pos(n), bars, DB_SHOTS. ctx["db_notrip"] is read by FXB/CAST
## (nothing world-side changes with it).
const M4 = preload("res://addons/playthru/world/m4.gd")
const Cue = preload("res://addons/playthru/behaviour/cue.gd")
const Cam = preload("res://addons/playthru/behaviour/three_cam.gd")
const Glob = preload("res://builders/act3/look_glob.gd")
const ST = preload("res://builders/act3/st_bhv.gd")

const DB_T0 := 110.4666           # = st_bhv ST_T1
const DB_T1 := 119.02             # CUE.flood (out of the window 119.0)
const TOP := 10.0
const DISC := 16.0
const BAR := [110.45, 112.066, 113.683, 115.303, 116.915, 118.525]   # bars 67-72 (analysis/timing.json)
## shot cuts (on the bar lines; snapped to frames like battle.js shotAt): A menu bookend / T1 wide, B bugs' round (reverse from the party side),
## C1 band's answer front-on three-shot, C2 wider (band + bugs), D all together (wide)
const DB_SHOTS := [[110.45, "A"], [112.066, "B"], [113.683, "C1"], [115.303, "C2"], [116.915, "D"]]
const PARTY := {"jade": [1468.0, TOP, 496.0], "charlie": [1494.0, TOP, 490.0], "max": [1520.0, TOP, 500.0]}
const ORDER := ["jade", "charlie", "max"]
const STOPS: Array[float] = [107.615, 108.195, 108.835]
const SPOT_IDS := ["f1f6a348-1800-43c1-bd05-a4713b035ab8", "706df030-49ef-487d-bde3-d03546a471ca", "bc116f4f-b9b1-417b-99e4-f2009880da38"]
const SPOT_COL := ["fff2d8", "ff4fb8", "3fd8ff"]
const HIDE := ["burst_burst", "burst_sparks", "bt_petals", "db_hide_pencil0", "db_hide_pencil1", "db_hide_pencil2", "db_hide_pencil3", "db_hide_pencil4", "db_hide_petals", "db_hide_sparks"]

var gctx := {"fps": 30.0}
var R5C := {}
var use_glob := true
var ctx_has_beam := false
var book_ids := []
var paint_ids := []
var hide_ids := []
var beats = null
var notrip := false
var spots := {}                 # CAST's band spots (bakeoff/act3_cast/db/spots.json, metres -> engine units); else PARTY
const SPOTS_JSON := "res://../act3_cast/db/spots.json"

func setup(c: Dictionary) -> void:
	super.setup(c)
	use_glob = str(c.get("drop_glob", "native")) != "oracle"
	beats = c.get("beats", null)
	notrip = bool(c.get("db_notrip", false))
	var rp := ProjectSettings.globalize_path("res://data/st/r5cull.json")
	if FileAccess.file_exists(rp): R5C = JSON.parse_string(FileAccess.get_file_as_string(rp))
	var objs: Dictionary = c.get("objs", {})
	ctx_has_beam = objs.has("k8beam")
	spots = {}
	var sj := ProjectSettings.globalize_path(SPOTS_JSON)
	if FileAccess.file_exists(sj):
		var J = JSON.parse_string(FileAccess.get_file_as_string(sj))
		for n in ORDER:
			if J.has(n): spots[n] = [float(J[n][0]) * 44.375, TOP, float(J[n][1]) * 44.375]
	paint_ids = []; book_ids = []; hide_ids = []
	for id in objs.keys():
		var sid := str(id)
		if sid == "stage_disc" or sid == "stage_seats" or sid.begins_with("arch_col_") or sid == "arch_lintel": paint_ids.append(sid)
		if sid.begins_with("st_book"): book_ids.append(sid)
		if sid in HIDE: hide_ids.append(sid)

func covers() -> Array:
	var out := ["k8beam", "mesaB_tops"] + paint_ids + book_ids + hide_ids
	return out

static func _add3(a: Array, b: Array) -> Array: return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
static func ease_(u: float) -> float: u = Cue.clamp01(u); return 1.0 - (1.0 - u) * (1.0 - u)
func beat_at(t: float) -> float: return beats.beat_at(t) if beats != null else 0.0
func beat_pulse(t: float, s: float = 1.0, d: float = 0.1) -> float:
	if beats == null: return 0.0
	var b: float = beats.beat_at(t + 0.5 / 30.0) * s; var k := floorf(b)
	return exp(-maxf(0.0, t - Cue.snap(beats.beat(k / s))) / d)

## the shot name at t (cuts snapped to frames)
static func shot_name(t: float) -> String:
	var n := "A"
	for c in DB_SHOTS:
		if t >= Cue.snap(c[0]) - 1e-6: n = c[1]
	return n

static func _hexlerp(a: String, b: String, u: float) -> String:
	var o := "#"
	for i in 3: o += "%02x" % int(round(lerpf(a.substr(i * 2, 2).hex_to_int(), b.substr(i * 2, 2).hex_to_int(), u)))
	return o
## the dusk: 0 at the T1 cut (sunset) -> 1 at the flood (blue hour)
static func dusk(t: float) -> float: return Cue.smooth(110.45, 119.02, t)

## -> {shot, pos, tgt, fov, focus, ext, look (LOOK overrides incl. r5)}; engine units (x right / y up / z toward the m1 master camera)
static func shot_at(t: float) -> Dictionary:
	var s := shot_name(t); var sh: Dictionary
	match s:
		"A":   # st_bhv's approved T1 wide (over the party's shoulder, the bug row beyond)
			var k := Cue.smooth(110.41, 112.07, t)
			sh = {"pos": [1550.0 - 8.0 * k, 70.0, 666.0 - 8.0 * k], "tgt": [1414.0, 32.0, 490.0], "fov": 46.0, "focus": [1468.0, 30.0, 496.0], "look": {}, "r5c": "t1"}
		"B":   # reverse from the party side onto the bug row (the seats behind them); the party just out of frame right; slow push in
			var k := Cue.smooth(BAR[1], BAR[2], t); var fo := [1328.0, TOP + 20.0, 494.0]
			sh = {"pos": [1460.0 - 8.0 * k, TOP + 46.0 - 2.0 * k, 600.0 - 6.0 * k], "tgt": [1328.0, TOP + 18.0, 494.0], "fov": 32.0, "focus": fo,
				"look": {"dofAmount": 0.1, "r5": {"dof": 0.2, "tilt": 0.0, "focus": fo, "columns": {"cull": []}}}, "r5c": "face"}
		"C1":  # front-on medium three-shot of the band: on CAST's dance heading (spots.json heading_c -32 deg: they face the lens)
			var k := Cue.smooth(BAR[2], BAR[3], t); var fo := [1495.0, TOP + 40.0, 491.0]
			sh = {"pos": [1421.0 + 3.0 * k, TOP + 38.0, 610.0 - 6.0 * k], "tgt": [1495.0, TOP + 30.0, 490.0], "fov": 36.0, "focus": fo,
				"look": {"dofAmount": 0.1, "r5": {"dof": 0.2, "tilt": 0.0, "focus": fo, "columns": {"cull": []}}}, "r5c": "face"}
		"C2":  # wider from the party's front-right: the band near, the bug row behind them on the left
			var k := Cue.smooth(BAR[3], BAR[4], t); var fo := [1468.0, TOP + 30.0, 496.0]
			sh = {"pos": [1504.0 - 10.0 * k, TOP + 40.0, 652.0 - 6.0 * k], "tgt": [1420.0, TOP + 22.0, 496.0], "fov": 46.0, "focus": fo,
				"look": {"dofAmount": 0.1, "r5": {"dof": 0.15, "tilt": 0.0, "focus": fo, "columns": {"cull": []}}}, "r5c": "face"}
		_:     # "D": all together: the wide on the whole line (band + five bugs), a slow push to the flood
			var k := Cue.smooth(BAR[4], 119.02, t); var fo := [1404.0, 24.0, 496.0]
			sh = {"pos": [1404.0, 96.0 - 6.0 * k, 770.0 - 24.0 * k], "tgt": [1404.0, 30.0, 496.0], "fov": 44.0, "focus": fo,
				"look": {"dofAmount": 0.08, "r5": {"dof": 0.1, "tilt": 0.0, "focus": fo, "columns": {"cull": []}}}, "r5c": "face"}
	sh["shot"] = s; sh["ext"] = 360.0
	# the dusk grade (colour script: sunset -> blue hour, indigo / violet / gold points): the sun sinks and dims, sky + hemi cool down
	var u := dusk(t); var lo: Dictionary = sh["look"]
	lo.merge({"exposure": lerpf(0.73, 0.44, u), "sunGain": lerpf(1.15, 0.12, u), "sunWarm": lerpf(1.5, 2.0, u), "hemi": lerpf(1.15, 0.7, u)}, true)   # (db2) pushed: db1 still read grey, not blue hour
	var r5: Dictionary = lo.get("r5", {})
	r5.merge({"skyGain": lerpf(1.0, 0.3, u), "warm": lerpf(0.45, 0.0, u), "hemiGain": lerpf(0.9, 0.75, u),
		"pair": [_hexlerp("f0cf9a", "b8c4ee", u), _hexlerp("7d6cb0", "1f2c78", u)], "pairAmt": lerpf(0.7, 0.92, u)}, true)   # (db2) light end cools to pale blue (was f0b060 gold)
	lo["r5"] = r5
	return sh

## where the three spots aim: CAST's band spots (spots.json; they dance in place), else the battle line PARTY
func hero_spot_pos(n: String) -> Array: return spots[n].duplicate() if spots.has(n) else PARTY[n].duplicate()

## spot i at t: the battle-line spot (st_bhv.spot_at, non-band, k .8) scaled by the dance pulse: steady through the menu and the bugs' round,
## then pulsing on the beat (1 + .35 beat pulse, eased in over bar 69). -> st_bhv.spot_at dict with i / cone_op / pool_op scaled
func spot_at(t: float, i: int) -> Dictionary:
	var sp := ST.spot_at(110.5, i, hero_spot_pos(ORDER[i]), 0.25, 0.0)   # (110.5: past every stop, before the menu battle's flicker / knock-out)
	var k := 1.0 + 0.35 * beat_pulse(t, 1.0, 0.12) * Cue.smooth(BAR[2], BAR[2] + 0.8, t)
	sp["i"] = float(sp["i"]) * k; sp["cone_op"] = float(sp["cone_op"]) * minf(k, 1.2); sp["pool_op"] = minf(1.0, float(sp["pool_op"]) * k)
	return sp

# ================================================================================== update
func update(t: float, S) -> void:
	if t < DB_T0 or t >= DB_T1: return
	var sh := shot_at(t)
	var dark := ST.dark_at(t)
	var look := ST.look_at_t(t, dark, sh["look"])
	var d := Cam.aim(sh["pos"], sh["tgt"], sh["fov"])
	S.cam = {"p": d["p"], "q": d["q"], "fov": d["fov"], "near": d["near"], "far": d["far"], "focus": sh["focus"], "look": look, "target": sh["tgt"],
		"shadowExtent": sh["ext"], "shot": "db_" + sh["shot"]}
	if ctx_has_beam: S.set_visible("k8beam", false)
	for id in book_ids: S.set_visible(id, false)
	for id in hide_ids:
		S.set_visible(id, false)
		if id.begins_with("burst_") or id == "bt_petals": S.set_inst(id, {"n": 0, "m": PackedFloat32Array(), "c": PackedFloat32Array(), "e": [], "tags": [], "em": [0.0, 0.0, 0.0], "ei": 0.0, "col": [1.0, 1.0, 1.0]})
	_paint(t, S)
	if use_glob:
		gctx["target"] = sh["tgt"]; gctx["shadowExtent"] = sh["ext"]
		if R5C.has(sh["r5c"]): gctx["r5"] = R5C[sh["r5c"]]
		else: gctx.erase("r5")
		S.glob = Glob.glob(t, S.cam, sh["focus"], gctx)
		_spot_lights(t, S.glob)
		var hp := {}
		for n in ORDER: hp[n] = hero_spot_pos(n)
		S.glob["db_hero_pos"] = hp   # (FXB's spot pools)

func _spot_lights(t: float, G: Dictionary) -> void:
	if not G.has("lights"): return
	for i in 3:
		var sp := spot_at(t, i)
		G["lights"][SPOT_IDS[i]] = {"i": sp["i"], "c": sp["light_col"], "g": null, "tg": sp["aim"], "m": M4.translation(sp["lamp"][0], sp["lamp"][1], sp["lamp"][2]),
			"angle": sp["angle"], "pen": 0.45, "dist": 400.0, "decay": 1.2}

## the mesa-B ledger: only the three stop pools under the party (no lamp pool / flowers / wheel track / bridge / button)
func _paint(t: float, S) -> void:
	var ls := []
	for i in 3:
		var s: float = t - STOPS[i]
		if s >= 0.0: var P: Array = PARTY[ORDER[i]]; ls.append([P[0], TOP, P[2], maxf(1e-3, 18.0 * ease_(s / 0.3))])
	while ls.size() < 8: ls.append([0.0, 0.0, 0.0, -1.0])
	S.set_mat("mesaB_tops", {"uLS": ls, "uLSW": 16.0, "uCapA": [0.0, 0.0, 0.0, -1.0]})
	var none := []
	for i in 8: none.append([0.0, 0.0, 0.0, -1.0])
	for id in paint_ids: S.set_mat(id, {"uLS": none, "uLAll": 0.0})
