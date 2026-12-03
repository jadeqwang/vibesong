extends "res://addons/playthru/behaviour/behaviour.gd"
## Act-3 behaviour module "st_bhv": native port of engine/src/scenes/act3/battle.js (r5 + RAP_V48 'face') for the native_stage window
## (engine/checkpoints/native_stage_world.md): THE BAND shot (BAND_CUT, 109.633-110.45), T1 over-the-shoulder (T1_CUT 110.45-111.662),
## RAP_FACE (111.662-112.471) (+ the RAP_FIRE camera after, for completeness). From ST_T0 on; v2_bhv stops at V2_T1.
##   S.cam (shot + the FALL / GUARD shake, the shot's look on battle.js's per-frame LOOK) and S.glob (look_k8 via look_glob) + the three
##   stage SpotLights (spots(): lamp / aim / colour / intensity / angle), P.burst (book slams + falls), the SYNTAX books (placeBooks +
##   the MISS paint: st_books group, builders/act3/st_w.gd), the k08b sunbeam off.
## FX (st_fx_bhv / native_stage_fx.md): bugs, spot cones + pools (use spot_at() below), glows, checker floor. CAST: heroes.
## Hero positions for the spots = battle.js heroesAt (hero_pos()): verified against the engine dump world_st/hero_tracks.json.
const M4 = preload("res://addons/playthru/world/m4.gd")
const Cue = preload("res://addons/playthru/behaviour/cue.gd")
const Cam = preload("res://addons/playthru/behaviour/three_cam.gd")
const Burst = preload("res://addons/playthru/behaviour/burst.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const Glob = preload("res://builders/act3/look_glob.gd")

const ST_T0 := 109.6
const ST_T1 := 110.4666        # (db) db_bhv owns t >= snap(T1_CUT) 110.4667 (the dance battle); was 113.885 (SENT_CUT)
const TOP := 10.0               # MESA_B.top
const DISC := 16.0              # top + 6
const SC: Array[float] = [1360.0, 10.0, 450.0]
const STOPS: Array[float] = [107.615, 108.195, 108.835]
const OPEN := 107.283; const TAUNT := 109.14; const T1 := 110.41; const T2 := 112.07; const EH: Array[float] = [112.33, 112.56, 112.78]
const REVEAL := 121.405; const END := 123.354; const FLOOD := 119.02; const GUARD := 117.23; const ENTER := 111.705
const BAND_T: Array[float] = [107.2, 110.45]; const BAND_CUT := 107.641; const T1_CUT := 110.45
const RAP_FACE := 111.662; const RAP_FIRE := 112.471; const SENT_CUT := 113.885
const STAGEB := {"charlie": [1426.0, TOP, 402.0], "jade": [1414.0, TOP, 432.0], "max": [1426.0, TOP, 462.0]}
const PARTY := {"jade": [1468.0, TOP, 496.0], "charlie": [1494.0, TOP, 490.0], "max": [1520.0, TOP, 500.0]}
const R5_C_T2: Array[float] = [1482.0, TOP, 534.0]
const ORDER := ["jade", "charlie", "max"]
const BAND_COL := ["ffc24a", "ff5fae", "3fd6e6"]          # gold (Jade), rose (Charlie), teal (Max)
const SPOT_COL := ["fff2d8", "ff4fb8", "3fd8ff"]          # props.js P.spots[i].col
const BAND_KEY := {"keyAz": 158.0, "keyElev": 22.0}
const BAND_LOOK := {"dim": 0.32, "hemi": 0.4, "envInt": 0.28, "fill": 0.25, "atmos": 0.12, "rays": 0.0, "bloomAmt": 0.07, "exposure": 0.62, "heroFill": 0.34, "heroRim": 0.7, "sat": 1.22}
const BAND_R5 := {"sunGain": 0.4, "hemiGain": 0.4, "skyGain": 0.5, "lift": 0.0, "vignette": 0.55, "warm": 0.2}
const FALL: Array[float] = [110.75, 111.0, 111.25, 111.705, 112.33, 112.56]
const BOOK_A_DEG: Array[float] = [230.0, 248.0, 266.0, 284.0, 302.0, 320.0]
const BOOK_R := 100.0
const BOOK_IN := 110.41
const SPOT_IDS := ["f1f6a348-1800-43c1-bd05-a4713b035ab8", "706df030-49ef-487d-bde3-d03546a471ca", "bc116f4f-b9b1-417b-99e4-f2009880da38"]   # look_glob.SPOT_IDS (P.spots 0-2)

var burst: Burst
var gctx := {"fps": 30.0}
var R5C := {}                   # data/st/r5cull.json: the r5 column-cull uniforms per shot (tools/st_r5cull.py, from the world_st oracle glob)
var use_glob := true
var ctx_has_beam := false
var book_ids := []              # st_w.gd native books: [[cover, pages, lab0, lab1] x 6]
var beats = null
var paint_ids := []             # stage disc / seats / arch (stageLP.all(0), clearSpheres)

func setup(c: Dictionary) -> void:
	super.setup(c)
	use_glob = str(c.get("drop_glob", "native")) != "oracle"
	burst = Burst.new(260, C3.hex("#e8dcc6"))
	beats = c.get("beats", null)
	var rp := ProjectSettings.globalize_path("res://data/st/r5cull.json")
	if FileAccess.file_exists(rp): R5C = JSON.parse_string(FileAccess.get_file_as_string(rp))
	ctx_has_beam = c.get("objs", {}).has("k8beam")
	paint_ids = []
	for id in c.get("objs", {}).keys():
		var sid := str(id)
		if sid == "stage_disc" or sid == "stage_seats" or sid.begins_with("arch_col_") or sid == "arch_lintel": paint_ids.append(sid)
	book_ids = []
	for i in 6:
		var row := []
		for part in ["cover", "pages", "lab0", "lab1"]:
			var id := "st_book%d_%s" % [i, part]
			if c.get("objs", {}).has(id): row.append(id)
		book_ids.append(row)

func covers() -> Array:
	var out := ["burst_burst", "burst_sparks", "k8beam", "mesaB_tops"] + paint_ids
	for r in book_ids: out += r
	return out

# ------------------------------------------------------------------ small maths (doubles)
static func _lerp3(a: Array, b: Array, u: float) -> Array: return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]
static func _add3(a: Array, b: Array) -> Array: return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
static func _sub3(a: Array, b: Array) -> Array: return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
static func _sc3(a: Array, k: float) -> Array: return [a[0] * k, a[1] * k, a[2] * k]
static func floor_y(x: float, z: float) -> float: return DISC if Vector2(x - SC[0], z - SC[2]).length() < 46.0 else TOP
static func ease_(u: float) -> float: u = Cue.clamp01(u); return 1.0 - (1.0 - u) * (1.0 - u)
static func band_on(t: float) -> bool: return t >= BAND_T[0] and t < BAND_T[1]
## three.js Color('#hex') -> linear (ColorManagement on)
static func lin(h: String) -> Array: return Glob._srgb_hex_lin(h)
func beat_at(t: float) -> float: return beats.beat_at(t) if beats != null else 0.0
## timing.js beatPulse(t, s, d)
func beat_pulse(t: float, s: float = 1.0, d: float = 0.1) -> float:
	if beats == null: return 0.0
	var b: float = beats.beat_at(t + 0.5 / 30.0) * s; var k := floorf(b)
	return exp(-maxf(0.0, t - Cue.snap(beats.beat(k / s))) / d)

# ------------------------------------------------------------------ battle.js pure functions
## the hero group position (W.heroes[n].position = heroesAt(tw)[n] x / y / z): the stage (band) or the battle line + Charlie's beat bob
## and his T2 step-up (r5)
func hero_pos(n: String, t: float) -> Array:
	if band_on(t):
		var p: Array = STAGEB[n]; var u := Cue.clamp01((t - 107.2) / 0.28)
		return [p[0], floor_y(p[0], p[2]) + 70.0 * pow(1.0 - u, 2.0), p[2]]
	var h: Array = PARTY[n].duplicate()
	if n == "charlie":
		h[1] += 2.0 * beat_pulse(t, 1.0, 0.1)
		for st in [[R5_C_T2, 112.1, 112.32, 113.5, 113.68], [[1472.0, TOP, 558.0], 115.3, 115.54, 116.7, 116.9]]:
			if t >= st[1] and t < st[4]:
				var k := Cue.smooth(st[1], st[2], t) * (1.0 - Cue.smooth(st[3], st[4], t)); var q := _lerp3(PARTY.charlie, st[0], k); h[0] = q[0]; h[2] = q[2]
	return h

## the stage spot i (0 Jade gold, 1 Charlie rose, 2 Max teal) at t on the hero at hp (battle.js spots()). k <= 0: off.
## -> {k, band, lamp, aim, dir, len, col (hex), light_col (linear), i (light intensity), angle, cone_op, cone_col (linear), pool_op, pool_col, pool_pos}
static func spot_at(t: float, i: int, hp: Array, dark: float, beat4: float) -> Dictionary:
	var k := (1.0 + 0.8 * Cue.pulse(t, [STOPS[i]], 0.12)) if Cue.on(t, STOPS[i]) else 0.0
	if t >= TAUNT: k *= 0.8
	if i == 0 and t >= T2 and t < EH[2]:   # the firefly's flicker (beat4 = T.beatAt(t) * 4)
		var f := int(floor(beat4 + 0.5))
		if f % 2 == 1 or (int(floor(t * 30.0)) * 7) % 5 == 0: k *= 0.15
	if i == 1 and t >= 113.74: k *= (0.1 if int(floor(t * 30.0)) % 2 else 1.6) if t < 113.84 else 0.0
	k *= 1.0 - Cue.smooth(FLOOD, 119.4, t)
	if k <= 0.0: return {"k": 0.0}
	var band := band_on(t)
	if band and i == 0: k *= 0.55
	var lamp: Array
	if band: lamp = [hp[0] - 70.0, hp[1] + 150.0, hp[2] + (-14.0 if i == 1 else (14.0 if i == 2 else 0.0))]
	else: var P: Array = PARTY[ORDER[i]]; lamp = [P[0] - 18.0 - 8.0 * i, P[1] + 128.0, P[2] + 70.0]
	var aim := [hp[0], hp[1] + (6.0 if band else 18.0), hp[2]]
	var col: String = BAND_COL[i] if band else SPOT_COL[i]
	var c := lin(col); var w := lin("ffffff"); var wl := lin("fff4e6")
	var dir := _sub3(aim, lamp); var L := Vector3(dir[0], dir[1], dir[2]).length(); dir = _sc3(dir, 1.0 / L)
	var lf := 0.35 if band else 0.75
	return {"k": k, "band": band, "lamp": lamp, "aim": aim, "dir": dir, "len": L, "col": col,
		"light_col": _lerp3(c, wl, lf), "i": (3200.0 if band else 2400.0) * k * (0.5 + 0.5 * dark), "angle": 0.17 if band else 0.2,
		"cone_op": ((0.16 if i == 0 else 0.24) if band else 0.05) * minf(1.0, k) * (0.4 + 0.6 * dark), "cone_col": _sc3(c, 0.8),
		"cone_scale": [1.15, L / 170.0, 1.15],
		"pool_op": (0.85 if band else 0.5) * minf(1.0, k / (0.55 if (i == 0 and band) else 1.0)), "pool_col": _lerp3(c, w, 0.1),
		"pool_pos": [hp[0], floor_y(hp[0], hp[2]) + 0.9, hp[2]]}

## battle.js frame(): dark (the stage's darkness after the stops)
static func dark_at(t: float) -> float:
	if t < STOPS[0]: return 0.0
	if t < TAUNT: return 1.0 - 0.75 * Cue.smooth(TAUNT, TAUNT + 0.4, t)   # (= 1: the smooth starts at TAUNT)
	if t < FLOOD: return 0.25
	return 0.25 * (1.0 - Cue.smooth(FLOOD, 119.4, t))

## bookPose(i, phi): position + rotation of book i (group matrix; rotation order YXZ: Ry(yaw) Rx(phi pi/2))
static func book_pose(i: int, phi: float) -> Array:
	var a: float = BOOK_A_DEG[i] * PI / 180.0; var J: Array = PARTY.jade
	var base := [J[0] + cos(a) * BOOK_R, 0.0, J[2] + sin(a) * BOOK_R]; base[1] = floor_y(base[0], base[2])
	var yaw := atan2(-cos(a), -sin(a))
	var qY := M4.rot_y(yaw); var q := M4.mul(M4.rot_y(yaw), M4.rot_x(phi * PI / 2.0))
	var o := _add3(base, _xf3(qY, [22.0, 0.0, 0.0])); o = _add3(o, _xf3(qY, [0.0, 0.0, 7.0])); o = _sub3(o, _xf3(q, [0.0, 0.0, 7.0]))
	return [o, q]
static func _xf3(m: Array, v: Array) -> Array:   # linear part of a column-major 4x4 times v
	return [m[0] * v[0] + m[4] * v[1] + m[8] * v[2], m[1] * v[0] + m[5] * v[1] + m[9] * v[2], m[2] * v[0] + m[6] * v[1] + m[10] * v[2]]
## placeBooks: the group matrix of book i at t ([] = not yet cast) + its MISS paint (lp all)
static func book_at(i: int, t: float) -> Dictionary:
	var tIn := BOOK_IN + 0.04 * i
	if t < tIn: return {}
	var u := Cue.clamp01((t - FALL[i] + 0.24) / 0.24); var phi := u * u
	if u >= 1.0: phi = 1.0 - 0.03 * exp(-(t - FALL[i]) * 9.0) * absf(sin((t - FALL[i]) * 30.0))
	var bp := book_pose(i, phi)
	var drop := 120.0 * pow(1.0 - (t - tIn) / 0.14, 2.0) if t < tIn + 0.14 else 0.0
	var m: Array = bp[1].duplicate(); m[12] = bp[0][0]; m[13] = bp[0][1] + drop; m[14] = bp[0][2]
	var s := t - FALL[i]; var v := 1.0 if t >= REVEAL else (ease_(s / 0.45) if i >= 3 and s >= 0.0 else 0.0)
	return {"m": m, "paint": v}

# ------------------------------------------------------------------ cameras (SHOTS_R5 after the RAP_V48 'face' edit)
## -> {pos, tgt, fov, focus, look (the shot's LOOK overrides incl. r5), shot}
static func shot_at(t: float) -> Dictionary:
	var j: Array = STAGEB.jade; var P: Array = PARTY.jade
	if t < Cue.snap(T1_CUT) - 1e-6:
		var k := Cue.smooth(STOPS[0], BAND_T[1], t); var fo := [j[0], TOP + 52.0, j[2]]
		var lo := {"dofAmount": 0.1}; lo.merge(BAND_LOOK, true)
		var r5 := BAND_KEY.duplicate(); r5.merge(BAND_R5, true); r5.merge({"dof": 0.22, "tilt": 0.0, "focus": fo, "columns": {"keep": ["R0", "R1"]}}, true); lo["r5"] = r5
		return {"shot": "band", "pos": [j[0] - 200.0 + 22.0 * k, TOP + 48.0, j[2] - 8.0], "tgt": [j[0], TOP + 44.0, j[2] - 3.0], "fov": 27.0, "focus": fo, "look": lo}
	if t < Cue.snap(RAP_FACE) - 1e-6:
		var k := Cue.smooth(T1, T2, t)
		return {"shot": "t1", "pos": [1550.0 - 8.0 * k, 70.0, 666.0 - 8.0 * k], "tgt": [1414.0, 32.0, 490.0], "fov": 46.0, "focus": [1468.0, 30.0, 496.0], "look": {}}
	if t < Cue.snap(RAP_FIRE) - 1e-6:
		var k := Cue.smooth(RAP_FACE, RAP_FIRE, t); var face := [P[0], TOP + 52.0, P[2]]
		return {"shot": "face", "pos": [P[0] - 124.0 + 14.0 * k, TOP + 34.0, P[2] - 46.0 + 6.0 * k], "tgt": [P[0], TOP + 46.0, P[2] - 4.0], "fov": 40.0, "focus": face,
			"look": {"dofAmount": 0.1, "r5": {"dof": 0.2, "tilt": 0.0, "focus": face, "columns": {"cull": []}}}}
	var k := Cue.smooth(RAP_FIRE, SENT_CUT, t); var fo := [P[0], TOP + 50.0, P[2]]
	return {"shot": "fire", "pos": [1352.0 + 6.0 * k, TOP + 46.0, 574.0 - 6.0 * k], "tgt": [1458.0, TOP + 34.0, 516.0], "fov": 40.0, "focus": fo,
		"look": {"dofAmount": 0.12, "r5": {"dof": 0.25, "tilt": 0.0, "focus": fo, "columns": {"cull": []}}}}

## battle.js frame(): the per-frame LOOK overrides (golden hour g + dark) + the shot's look
static func look_at_t(t: float, dark: float, shot_look: Dictionary) -> Dictionary:
	var g := Cue.smooth(OPEN, OPEN + 0.3, t) * (1.0 - Cue.smooth(REVEAL + 0.6, END - 0.2, t))
	var L := {"dim": 1.0 - 0.32 * dark, "rays": 0.4 * (1.0 - dark) + 0.08 * g, "atmos": 1.0, "dofAmount": 0.18, "bloomAmt": 0.18 + 0.1 * dark + 0.06 * g,
		"hemi": 1.0 + 0.15 * g, "fill": 1.1 + 0.3 * g, "exposure": 0.6 + 0.13 * g, "sunWarm": 1.0 + 0.5 * g, "sunGain": 1.0 + 0.15 * g,
		"heroFill": 0.42 + 0.25 * g, "heroRim": 0.55 + 0.2 * g, "sat": 1.12 + 0.08 * g}
	L.merge(shot_look.duplicate(true), true)
	return L

# ================================================================================== update
func update(t: float, S) -> void:
	if t < ST_T0 - 1e-6 or t >= ST_T1: return
	var sh := shot_at(t)
	var shake := Cue.pulse(t, FALL.slice(3) + [GUARD], 0.1) * 1.6
	var pos := _add3(sh["pos"], [sin(t * 70.0) * shake, cos(t * 63.0) * shake, 0.0])
	var dark := dark_at(t)
	var look := look_at_t(t, dark, sh["look"])
	var d := Cam.aim(pos, sh["tgt"], sh["fov"])
	S.cam = {"p": d["p"], "q": d["q"], "fov": d["fov"], "near": d["near"], "far": d["far"], "focus": sh["focus"], "look": look, "target": sh["tgt"], "shadowExtent": 360.0, "shot": sh["shot"]}
	if ctx_has_beam: S.set_visible("k8beam", false)   # k08b BEAMS do not cover the battle; no shot sets r5 beam > 0
	_books(t, S)
	_bursts(t, S)
	_paint(t, S)
	if use_glob:
		gctx["target"] = sh["tgt"]; gctx["shadowExtent"] = 360.0
		if R5C.has(sh["shot"]): gctx["r5"] = R5C[sh["shot"]]
		else: gctx.erase("r5")
		S.glob = Glob.glob(t, S.cam, sh["focus"], gctx)
		_spot_lights(t, dark, S.glob)

## the three P.spots SpotLights into the glob's light records ({i, c, g, tg, m} + angle / pen / dist / decay)
func _spot_lights(t: float, dark: float, G: Dictionary) -> void:
	if not G.has("lights"): return
	for i in 3:
		var sp := spot_at(t, i, hero_pos(ORDER[i], t), dark, beat_at(t) * 4.0)
		var u: String = SPOT_IDS[i]
		if float(sp["k"]) <= 0.0: G["lights"][u] = {"i": 0.0, "c": lin(SPOT_COL[i]), "g": null, "tg": [0.0, 0.0, 0.0], "m": M4.translation(0.0, 1.0, 0.0)}; continue
		G["lights"][u] = {"i": sp["i"], "c": sp["light_col"], "g": null, "tg": sp["aim"], "m": M4.translation(sp["lamp"][0], sp["lamp"][1], sp["lamp"][2]),
			"angle": sp["angle"], "pen": 0.45, "dist": 400.0, "decay": 1.2}

func _books(t: float, S) -> void:
	for i in book_ids.size():
		var ids: Array = book_ids[i]
		if ids.is_empty(): continue
		var b := book_at(i, t)
		for id in ids: S.set_visible(id, not b.is_empty())
		if b.is_empty(): continue
		for id in ids:
			S.set_matrix(id, M4.mul(b["m"], ctx["objs"][id]["matrix"]))   # builder matrices = the part's local in the book group
			if not str(id).contains("_lab"): S.set_mat(id, {"uLAll": b["paint"]})

## battle.js paint(): the battle's paint ledger. Mesa-B tops (k8ground_bhv mirrors it onto the mesaB chunks): edge 16, a sphere of colour
## under each hero's battle-line spot from its stop (18 x ease(s / 0.3)); the stage disc / seats / arch: no paint
func _paint(t: float, S) -> void:
	var ls := []
	for i in 3:
		var s: float = t - STOPS[i]
		if s >= 0.0: var P: Array = PARTY[ORDER[i]]; ls.append([P[0], TOP, P[2], maxf(1e-3, 18.0 * ease_(s / 0.3))])
	if t >= 113.28: ls.append([1442.0, TOP, 514.0, maxf(1e-3, 15.0 * ease_((t - 113.28) / 0.3))])   # (CONV.firefly: the lamp's pool; out of this window)
	while ls.size() < 8: ls.append([0.0, 0.0, 0.0, -1.0])
	S.set_mat("mesaB_tops", {"uLS": ls, "uLSW": 16.0})
	var none := []
	for i in 8: none.append([0.0, 0.0, 0.0, -1.0])
	for id in paint_ids: S.set_mat(id, {"uLS": none, "uLAll": 0.0})

func _bursts(t: float, S) -> void:
	var ev := []
	for i in 6:
		var bp: Array = book_pose(i, 1.0)[0]
		ev.append({"t0": FALL[i], "x": bp[0], "y": TOP, "z": bp[2], "n": 12, "speed": 60.0, "up": 20.0, "g": 160.0, "dur": 0.7, "seed": 500 + i, "size": 1.5,
			"colors": ["#ff4d6d", "#ffe14d", "#4fd06a", "#2bb4e8"] if i >= 3 else ["#efe7d6", "#d8c9b0"], "tag": "fall"})
	for i in 6:
		var bp: Array = book_pose(i, 0.0)[0]
		ev.append({"t0": BOOK_IN + 0.04 * i + 0.14, "x": bp[0], "y": TOP, "z": bp[2], "n": 8, "speed": 50.0, "up": 14.0, "g": 160.0, "dur": 0.5, "seed": 520 + i, "size": 1.3, "tag": "slam"})
	ev.append({"t0": FLOOD, "x": 1354.0, "y": TOP, "z": 454.0, "n": 40, "speed": 120.0, "up": 40.0, "g": 100.0, "dur": 1.2, "seed": 77, "size": 1.4,
		"colors": ["#ff4d6d", "#ffb02e", "#ffe14d", "#4fd06a", "#2bb4e8", "#a35cff"], "tag": "flood"})
	var r := burst.run(t, ev)
	var tags := []
	for e in ev: tags.append(e.get("tag", ""))
	S.set_inst("burst_burst", {"n": r["n"], "m": r["m"], "c": r["c"], "e": r["e"], "tags": tags, "em": C3.hex("#e8dcc6"), "ei": 0.0, "col": [1.0, 1.0, 1.0]})
	S.set_visible("burst_burst", r["n"] > 0)
	S.set_visible("burst_sparks", false)   # P.sparks: the stop sparks end 109.435, conversions from 113.28
