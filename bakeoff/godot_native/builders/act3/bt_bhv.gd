extends "res://addons/playthru/behaviour/behaviour.gd"
## Act-3 behaviour module "bt_bhv": native port of engine/src/scenes/act3/battle.js (r5 + RAP_V48 'face' + the k09 flood, --look k08b) for the
## native_battle window 112.4667-119.0 (engine/checkpoints/native_battle_world.md): RAP_FIRE (112.471), SENT_CUT (113.885), RAP_MOTH (114.492),
## RAP_LOOP (115.303), T5 (116.88), TRIPLE TECH (117.65), the k09 hero shot (K9T.hero0 118.525), the ring front (RING_T.front 118.927).
## From BT_T0 (= snap(RAP_FIRE)) on; st_bhv stops there.
##   S.cam (shot + the FALL / GUARD shake, the shot's look on battle.js's per-frame LOOK, ext), S.glob (look_k8 via look_glob) + the three stage
##   SpotLights (st_bhv.spot_at on the hit-stop hero positions), the SYNTAX books (st_bhv.book_at), P.burst (book dust) + P.sparks (CONVERT sparks
##   on the bugs, the lamp knock-out, the drafts' dust) + P.petals (bt_w.gd bt_petals), the mesa-B paint ledger (spheres + the wheel capsule),
##   the giant pencil + the k09 rainbow tip (bt_w.gd), the k08b sunbeam off.
## FX (FXB / FXP): bugs, spot cones + pools, the FX group. CAST: heroes. Statics below are shared with them (hit_stop, hero_pos, bug_pos, ...).
const M4 = preload("res://addons/playthru/world/m4.gd")
const Cue = preload("res://addons/playthru/behaviour/cue.gd")
const Cam = preload("res://addons/playthru/behaviour/three_cam.gd")
const Burst = preload("res://addons/playthru/behaviour/burst.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const Glob = preload("res://builders/act3/look_glob.gd")
const ST = preload("res://builders/act3/st_bhv.gd")

const BT_T1 := 119.02            # CUE.flood: the plant (the flood is out of this window; the module stops on it)
const TOP := 10.0
const DISC := 16.0
const FPS := 30.0
const OPEN := 107.283; const REVEAL := 121.405; const END := 123.354; const FLOOD := 119.02
const RAP_FIRE := 112.471; const SENT_CUT := 113.885; const SENT_OTS := 114.492; const RAP_MOTH := 114.492; const RAP_LOOP := 115.303
const T2 := 112.07; const T3 := 113.68; const KAI := 114.998; const T4 := 115.30; const AXLE := 115.6; const BOOM: Array[float] = [116.11, 116.51]
const T5 := 116.88; const OVER := 117.05; const GUARD := 117.23; const STEP: Array[float] = [117.3, 117.65]; const TECH := 117.65
const CAO := 118.017; const RUN_RING := 118.175; const GAO := 118.278; const HATS := 118.38
const HERO0 := 118.525; const RING_FRONT := 118.927; const RING_PASS := 119.732; const RACE0 := 120.135
const FALL: Array[float] = [110.75, 111.0, 111.25, 111.705, 112.33, 112.56]
const BOOK_IN := 110.41
const R5_HOLD := 2
const CONVERT := [[113.28, "firefly"], [114.95, "moth"], [116.51, "beetle"], [118.469, "caterpillar"], [118.659, "ladybug"]]
const CONV := {"firefly": 113.28, "moth": 114.95, "beetle": 116.51, "caterpillar": 118.469, "ladybug": 118.659}
const BUG_NAMES := ["ladybug", "beetle", "moth", "caterpillar", "firefly"]
const ORDER := ["jade", "charlie", "max"]
const STOPS: Array[float] = [107.615, 108.195, 108.835]
const PARTY := {"jade": [1468.0, TOP, 496.0], "charlie": [1494.0, TOP, 490.0], "max": [1520.0, TOP, 500.0]}
const FORWARD := {"jade": [1404.0, TOP, 528.0], "charlie": [1422.0, TOP, 514.0], "max": [1440.0, TOP, 518.0]}
const CFRONT: Array[float] = [1422.0, TOP, 514.0]
const BOSS := {"ladybug": [1298.0, TOP, 534.0], "caterpillar": [1352.0, TOP, 538.0]}
const SIDE := {"firefly": [1502.0, TOP, 444.0], "beetle": [1530.0, TOP, 544.0], "moth": [1500.0, TOP + 70.0, 436.0]}
const JADE_PENCIL: Array[float] = [1368.0, DISC, 462.0]
const FIREFLY_LAND: Array[float] = [1442.0, TOP, 514.0]
const LOOP: Array[float] = [1430.0, TOP, 542.0]
const R5_C_T2: Array[float] = [1482.0, TOP, 534.0]
const R5_C_T4: Array[float] = [1472.0, TOP, 558.0]
const PENCIL: Array[float] = [1354.0, TOP, 454.0]
const NEAR_MOTH: Array[float] = [1444.0, TOP + 26.0, 518.0]
const JADE_FREEZE := 117.6333333333   # the k09 figure takes Jade from 117.65 (putHero returns early on visible false): her group keeps the last
                                      # drawn frame's position (master frame 3529)
const SPOT_IDS := ["f1f6a348-1800-43c1-bd05-a4713b035ab8", "706df030-49ef-487d-bde3-d03546a471ca", "bc116f4f-b9b1-417b-99e4-f2009880da38"]
const SPOT_COL := ["fff2d8", "ff4fb8", "3fd8ff"]
const RB6 := ["#ff4d6d", "#ffe14d", "#4fd06a", "#2bb4e8", "#a35cff", "#ffffff"]

var burst: Burst
var sparks: Burst
var petals: Burst
var gctx := {"fps": 30.0}
var R5C := {}                   # data/bt/r5cull.json (tools/bt_r5cull.py)
var use_glob := true
var ctx_has_beam := false
var book_ids := []
var beats = null
var paint_ids := []
var has_pencil := false
var has_petals := false
static var _BUGB := {}          # battle.js BUGB (seat heights applied)
static var _RING := {}          # RSTANCE / JDIR / RCAM / RLAT / RPUSH

func setup(c: Dictionary) -> void:
	super.setup(c)
	use_glob = str(c.get("drop_glob", "native")) != "oracle"
	burst = Burst.new(260, C3.hex("#e8dcc6"))
	sparks = Burst.new(120, C3.hex("#ffffff"))
	petals = Burst.new(320, C3.hex("#e8dcc6"))
	beats = c.get("beats", null)
	var rp := ProjectSettings.globalize_path("res://data/bt/r5cull.json")
	if FileAccess.file_exists(rp): R5C = JSON.parse_string(FileAccess.get_file_as_string(rp))
	var objs: Dictionary = c.get("objs", {})
	ctx_has_beam = objs.has("k8beam")
	has_pencil = objs.has("bt_pencil_body")
	has_petals = objs.has("bt_petals")
	paint_ids = []
	for id in objs.keys():
		var sid := str(id)
		if sid == "stage_disc" or sid == "stage_seats" or sid.begins_with("arch_col_") or sid == "arch_lintel": paint_ids.append(sid)
	book_ids = []
	for i in 6:
		var row := []
		for part in ["cover", "pages", "lab0", "lab1"]:
			var id := "st_book%d_%s" % [i, part]
			if objs.has(id): row.append(id)
		book_ids.append(row)

func covers() -> Array:
	var out := ["burst_burst", "burst_sparks", "k8beam", "mesaB_tops"] + paint_ids
	if has_petals: out.append("bt_petals")
	if has_pencil: out += PENCIL_PARTS.map(func(p): return "bt_pencil_" + p) + ["bt_rtip"]
	for r in book_ids: out += r
	return out
const PENCIL_PARTS := ["body", "wood", "tip", "fer", "cap"]

# ------------------------------------------------------------------ small maths
static func _lerp3(a: Array, b: Array, u: float) -> Array: return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]
static func _add3(a: Array, b: Array) -> Array: return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
static func _sub3(a: Array, b: Array) -> Array: return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
static func _sc3(a: Array, k: float) -> Array: return [a[0] * k, a[1] * k, a[2] * k]
static func _nxz(a: Array) -> Array: var l := Vector2(a[0], a[2]).length(); return [a[0] / l, 0.0, a[2] / l]
static func floor_y(x: float, z: float) -> float: return DISC if Vector2(x - 1360.0, z - 450.0).length() < 46.0 else TOP
static func ease_(u: float) -> float: u = Cue.clamp01(u); return 1.0 - (1.0 - u) * (1.0 - u)
func beat_at(t: float) -> float: return beats.beat_at(t) if beats != null else 0.0
func beat_pulse(t: float, s: float = 1.0, d: float = 0.1) -> float:
	if beats == null: return 0.0
	var b: float = beats.beat_at(t + 0.5 / 30.0) * s; var k := floorf(b)
	return exp(-maxf(0.0, t - Cue.snap(beats.beat(k / s))) / d)

## battle.js seatY (props.js seats: 7 rows, r 70 + 13k, height 4 + 4.5k, arc .74pi..1.26pi)
static func seat_y(x: float, z: float) -> float:
	var dx := x - 1360.0; var dz := z - 450.0; var r := sqrt(dx * dx + dz * dz); var a := atan2(-dz, dx)
	if a < 0.0: a += 2.0 * PI
	if r < 70.0 or r >= 161.0 or a < PI * 0.74 or a > PI * 1.26: return -1e9
	return TOP + 4.0 + 4.5 * floorf((r - 70.0) / 13.0)
static func bugb(b: String) -> Array:
	if _BUGB.is_empty():
		var B := {"firefly": [1284.0, TOP, 498.0], "ladybug": [1306.0, TOP, 496.0], "beetle": [1328.0, TOP, 492.0], "moth": [1350.0, TOP, 494.0], "caterpillar": [1372.0, TOP, 496.0]}
		for k in B: var p: Array = B[k]; p[1] = maxf(floor_y(p[0], p[2]), seat_y(p[0], p[2])); _BUGB[k] = p
		_BUGB["firefly"][1] += 6.0
	return _BUGB[b].duplicate()
## the ring flood's front-on staging (battle.js _rs / RSTANCE / JDIR / RCAM / RLAT / RPUSH)
static func ring() -> Dictionary:
	if not _RING.is_empty(): return _RING
	var FJ: Array = FORWARD.jade; var st: Array = PENCIL.duplicate()
	for i in 3:
		var cd := _nxz([st[0] - FJ[0], 0.0, st[2] - FJ[2]]); var right := [cd[2], 0.0, -cd[0]]
		st = _add3(_add3(PENCIL, _sc3(cd, -12.0)), _sc3(right, 8.0))
	var rs := [st[0], DISC, st[2]]
	var jd := _nxz([rs[0] - FJ[0], 0.0, rs[2] - FJ[2]])
	var rc := _add3(rs, _sc3(jd, 122.0)); rc[1] = 0.0
	var rl := [-jd[2], 0.0, jd[0]]
	var rp := _add3(_sc3(rl, 0.9), _sc3(jd, 0.3)); var l := Vector3(rp[0], rp[1], rp[2]).length(); rp = _sc3(rp, 1.0 / l)
	_RING = {"RSTANCE": rs, "JDIR": jd, "RCAM": rc, "RLAT": rl, "RPUSH": rp}
	return _RING

## (r5) the conversion hit-stop: R5_HOLD frames before each conversion frame hold (fc - R5_HOLD) / 30 (heroes, bugs, fx; camera / particles on t)
static func hit_stop(t: float) -> float:
	var f := int(round(t * FPS))
	for cv in CONVERT:
		var fc := int(round(float(cv[0]) * FPS))
		if f >= fc - R5_HOLD and f < fc: return float(fc - R5_HOLD) / FPS
	return t

# ------------------------------------------------------------------ battle.js heroesAt: the hero group positions (x / y / z only)
func hero_pos(n: String, tw: float) -> Array:
	if n == "jade" and tw >= 117.65: tw = hit_stop(JADE_FREEZE)
	var fw := Cue.smooth(STEP[0], STEP[1], tw); var jp := Cue.smooth(118.75, 118.95, tw)
	var bp := beat_pulse(tw, 1.0, 0.1)
	var h: Array
	if n == "charlie": h = PARTY.charlie.duplicate(); h[1] += 2.0 * bp
	elif n == "jade": h = _lerp3(_lerp3(PARTY.jade, FORWARD.jade, fw), JADE_PENCIL, jp)
	else: h = _lerp3(PARTY.max, FORWARD.max, fw)
	if n == "charlie":
		for st in [[R5_C_T2, 112.1, 112.32, 113.5, 113.68], [R5_C_T4, 115.3, 115.54, 116.7, 116.9]]:
			if tw >= st[1] and tw < st[4]:
				var k := Cue.smooth(st[1], st[2], tw) * (1.0 - Cue.smooth(st[3], st[4], tw)); var q := _lerp3(PARTY.charlie, st[0], k); h[0] = q[0]; h[2] = q[2]
		if tw >= 116.92:
			var u := Cue.clamp01((tw - 116.92) / 0.2); var p := _lerp3(_lerp3(PARTY.charlie, CFRONT, u), PARTY.charlie, Cue.smooth(117.55, 117.85, tw))
			h = [p[0], p[1] + 2.0 * bp + (16.0 * sin(PI * u) if u < 1.0 else 0.0), p[2]]
	if n == "jade" and tw >= 118.75 and tw < 118.95: h[1] += 26.0 * sin(PI * Cue.smooth(118.75, 118.95, tw))
	# feet on the floor they stand on (disc / mesa): home y = TOP (jade's JADE_PENCIL leg is on the disc: home y lerps to DISC)
	var home_y := TOP + (DISC - TOP) * jp if n == "jade" else TOP
	if absf(h[1] - home_y) < 3.5: h[1] += floor_y(h[0], h[2]) - home_y
	return h

# ------------------------------------------------------------------ battle.js bugsAt: positions only (the sparks' origins; FXB owns the bugs)
func bug_pos(b: String, tw: float) -> Array:
	var p := bugb(b)
	var hop := func(from: Array, to: Array, t0: float, t1: float, apex: float) -> Array:
		var u := Cue.smooth(t0, t1, tw); var q := _lerp3(from, to, u); q[1] += apex * sin(PI * u); return q
	if b == "firefly":
		var land := _add3(FIREFLY_LAND, [0.0, 4.0, 0.0])
		if tw >= T2 - 0.2: p = hop.call(bugb("firefly"), land, T2 - 0.2, T2 + 0.15, 16.0); p[1] += 2.0 * sin(tw * 9.0) if tw < 112.9 else 0.0
		if tw >= 113.62: p = hop.call(FIREFLY_LAND, SIDE.firefly, 113.62, 114.05, 44.0)
	elif b == "moth":
		var lamp := _add3(ST.spot_lamp(1), [0.0, -18.0, 0.0])
		if tw >= T3 - 0.1 and tw < 113.8: p = _lerp3(bugb("moth"), lamp, Cue.smooth(T3 - 0.1, 113.78, tw))
		if tw >= 113.78 and tw < 115.6:
			var q := _lerp3(lamp, NEAR_MOTH, Cue.smooth(113.78, 114.1, tw)); p = [q[0] + 2.0 * sin(tw * 13.0), q[1] + 3.0 * sin(tw * 17.0), q[2]]
		if tw >= 114.62 and tw < 115.6:
			var tk := CONV.moth if (tw >= CONV.moth and tw < T4) else tw
			var k := Cue.smooth(114.62, 115.4, tk); p = [NEAR_MOTH[0] - 10.0 * sin(k * 6.0), NEAR_MOTH[1] + 50.0 * k, NEAR_MOTH[2] + 10.0 * cos(k * 6.0) - 10.0]
		if tw >= 115.6:
			var k := Cue.smooth(115.6, 116.2, tw); var a := (tw - 115.6) * 1.5; var c: Array = SIDE.moth
			var circ := [c[0] + 22.0 * cos(a), c[1] + 5.0 * sin(a * 2.0), c[2] + 12.0 * sin(a)]
			p = _lerp3([NEAR_MOTH[0], NEAR_MOTH[1] + 50.0, NEAR_MOTH[2]], circ, k)
	elif b == "beetle":
		if tw >= T4 - 0.15 and tw < BOOM[1]:
			var into := Cue.smooth(T4 - 0.15, T4 + 0.05, tw); var a := (tw - T4) * 2.0 * PI * 1.9
			var on_loop := [LOOP[0] + 15.0 * cos(a), LOOP[1], LOOP[2] + 15.0 * sin(a)]
			p = _lerp3(bugb("beetle"), on_loop, into)
			if tw >= BOOM[0] + 0.22: var k := Cue.smooth(BOOM[0] + 0.22, BOOM[1], tw); p[0] = lerpf(on_loop[0], LOOP[0] - 6.0, k); p[2] = lerpf(on_loop[2], LOOP[2], k)
		if tw >= BOOM[1]:
			var u := ease_((tw - BOOM[1] - 0.3) / 0.6); p = _lerp3(_add3(LOOP, [-6.0, 0.0, 0.0]), SIDE.beetle, u); p[1] = TOP
	if (b == "ladybug" or b == "caterpillar") and tw >= T5 - 0.05: p = hop.call(bugb(b), BOSS[b], T5 - 0.05, T5 + 0.25, 14.0)
	if tw >= FLOOD and (b == "firefly" or b == "caterpillar" or b == "ladybug"): p[1] += 3.0 * absf(sin(PI * beat_at(tw)))
	return p

# ------------------------------------------------------------------ the giant pencil (k9Pencil, ring mode: pushDir = RPUSH) -> {v, m}
static func pencil_at(t: float) -> Dictionary:
	if t < 118.40: return {"v": false}
	var H0 := DISC + 14.0; var UP := 26.0; var y: float; var tilt := 0.0
	if t < 118.74: var u := (t - 118.40) / 0.34; y = H0 + 300.0 * (1.0 - u) * (1.0 - u); tilt = -0.25 * (1.0 - u)
	elif t < 118.99: y = H0 + UP * pow(Cue.smooth(118.75, 118.99, t), 0.8) - 2.0 * exp(-(t - 118.74) * 30.0)
	elif t < FLOOD: var u := Cue.clamp01((t - 118.99) / (FLOOD - 118.99)); y = H0 + UP + (TOP - 6.0 - H0 - UP) * u * u
	else:
		y = TOP - 6.0; var s := t - FLOOD
		tilt = 0.3 * Cue.smooth(FLOOD + 0.02, 119.2, t) + 0.035 * exp(-s * 7.0) * sin(s * 38.0)
		tilt *= 1.0 - Cue.smooth(RACE0 + 0.2, RACE0 + 0.9, t)
	var pd: Array = ring()["RPUSH"]
	var ax := Vector3(pd[0] * sin(tilt), cos(tilt), pd[2] * sin(tilt))
	var q := Quaternion(Vector3.UP, ax.normalized()) if ax.normalized().distance_to(Vector3.UP) > 1e-12 else Quaternion.IDENTITY
	var B := Basis(q)
	return {"v": true, "m": [B.x.x, B.x.y, B.x.z, 0.0, B.y.x, B.y.y, B.y.z, 0.0, B.z.x, B.z.y, B.z.z, 0.0, PENCIL[0], y, PENCIL[2], 1.0]}

## show.js global overlay flash (battle.js: GUARD exact frame) -> [alpha, "#hex"] ([0] = none)
static func flash_at(t: float) -> Array:
	if Cue.exact_frame(t, [GUARD]): return [0.3, "#bfe4ff"]
	if Cue.exact_frame(t, [FLOOD]): return [0.25, "#ffffff"]
	return [0.0, "#ffffff"]

# ------------------------------------------------------------------ cameras (the k09 shot list from RAP_FIRE on)
static func _sh(name: String, t0: float) -> bool: return true
static func shot_at(t: float) -> Dictionary:
	var j: Array = PARTY.jade
	var cuts := [[RAP_FIRE, "fire"], [SENT_CUT, "sent"], [RAP_MOTH, "moth"], [RAP_LOOP, "loop"], [T5, "t5"], [TECH, "tech"], [HERO0, "hero0"], [RING_FRONT, "ring"]]
	var shot := "fire"
	for c in cuts:
		if t >= Cue.snap(c[0]) - 1e-6: shot = c[1]
	match shot:
		"fire":
			var k := Cue.smooth(RAP_FIRE, SENT_CUT, t); var fo := [j[0], TOP + 50.0, j[2]]
			return {"shot": shot, "pos": [1352.0 + 6.0 * k, TOP + 46.0, 574.0 - 6.0 * k], "tgt": [1458.0, TOP + 34.0, 516.0], "fov": 40.0, "focus": fo, "ext": 360.0,
				"look": {"dofAmount": 0.12, "r5": {"dof": 0.25, "tilt": 0.0, "focus": fo, "columns": {"cull": []}}}}
		"sent":
			var k := Cue.smooth(SENT_CUT, SENT_OTS, t); var face := [j[0], TOP + 54.0, j[2]]
			return {"shot": shot, "pos": [j[0] - 112.0 + 8.0 * k, TOP + 52.0, j[2] + 34.0], "tgt": [j[0], TOP + 44.0, j[2] + 6.0], "fov": 34.0, "focus": face, "ext": 360.0,
				"look": {"dofAmount": 0.1, "r5": {"dof": 0.2, "tilt": 0.0, "focus": face, "columns": {"cull": []}}}}
		"moth":
			var rr := 50.0 * Cue.smooth(114.62, 115.4, minf(t, CONV.moth)); var o := Cue.smooth(114.9, 115.12, t); var fo := [j[0], TOP + 50.0, j[2]]
			return {"shot": shot, "pos": [1394.0 - 8.0 * o, TOP + 50.0 + 0.4 * rr + 12.0 * o, 424.0 - 10.0 * o], "tgt": [1460.0, TOP + 42.0 + 0.5 * rr, 506.0], "fov": 44.0 + 4.0 * o,
				"focus": fo, "ext": 360.0, "look": {"dofAmount": 0.1, "r5": {"dof": 0.2, "tilt": 0.0, "beam": 0.0, "focus": fo, "columns": {"keep": ["R1", "C108"]}}}}
		"loop":
			var k := Cue.smooth(RAP_LOOP, T5, t); var c := [1452.0, TOP + 28.0, 532.0]
			return {"shot": shot, "pos": [1344.0 + 8.0 * k, TOP + 66.0, 612.0 - 8.0 * k], "tgt": c, "fov": 42.0, "focus": c, "ext": 360.0,
				"look": {"dofAmount": 0.1, "r5": {"dof": 0.2, "tilt": 0.0, "focus": c, "columns": {"cull": []}}}}
		"t5":
			var k := Cue.smooth(T5, 117.65, t)
			return {"shot": shot, "pos": [1404.0, 62.0, 762.0 - 10.0 * k], "tgt": [1404.0, 30.0, 508.0], "fov": 44.0, "focus": [1404.0, 20.0, 512.0], "ext": 360.0, "look": {}}
		"tech":
			var k := Cue.smooth(117.65, FLOOD, t)
			return {"shot": shot, "pos": [1350.0, 72.0 - 2.0 * k, 700.0 - 6.0 * k], "tgt": [1352.0, 34.0, 536.0], "fov": 42.0, "focus": [1330.0, 18.0, 536.0], "ext": 360.0,
				"look": {"dofAmount": 0.3}}
		"hero0":
			var e := 0.75 * Cue.smooth(119.06, 119.45, t) + 0.25 * Cue.smooth(119.45, RACE0 - 0.05, t)
			var w := Cue.smooth(118.62, 118.99, t) * (1.0 - Cue.smooth(119.02, 119.2, t)); var punch := Cue.pulse(t, [FLOOD], 0.11)
			var p := _add3(_lerp3([1418.0, 118.0, 642.0], [1342.0, 226.0, 786.0], e), [0.0, -6.0 * w, -8.0 * w])
			var g := _add3(_lerp3([1366.0, 44.0, 452.0], [1306.0, 52.0, 468.0], e), [0.0, 8.0 * w, 0.0])
			return {"shot": shot, "pos": p, "tgt": g, "fov": 42.0 + 4.0 * e - 5.0 * punch, "focus": [PENCIL[0], 40.0, PENCIL[2]], "ext": 700.0,
				"look": {"rays": 0.3, "dofAmount": 0.12, "sat": 1.18}}
	# "ring": the front-on plant (the window ends before the plant: k = 0, no punch)
	var R := ring(); var k := Cue.smooth(FLOOD, RING_PASS, t); var punch := Cue.pulse(t, [FLOOD], 0.11)
	var pos := _add3(R["RCAM"], _sc3(R["JDIR"], -8.0 * k)); pos[1] = TOP + 74.0 + 4.0 * k
	var jf: Array = R["RSTANCE"].duplicate(); jf[1] = DISC + 50.0
	var tg := _add3(R["RSTANCE"], _sc3(R["RLAT"], 4.0)); tg[1] = DISC + 34.0
	return {"shot": "ring", "pos": pos, "tgt": tg, "fov": 38.0 - 5.0 * punch, "focus": jf, "ext": 700.0,
		"look": {"rays": 0.25, "dofAmount": 0.08, "sat": 1.18, "r5": {"dof": 0.18, "tilt": 0.0, "focus": jf}}}

## battle.js frame(): the per-frame camera shake (book falls + GUARD; the k09 plant punch from 119.02)
static func shake_at(t: float) -> float:
	return Cue.pulse(t, FALL.slice(3) + [GUARD], 0.1) * 1.6 + Cue.pulse(t, [FLOOD], 0.09) * 2.6

# ================================================================================== update
func update(t: float, S) -> void:
	if t < Cue.snap(RAP_FIRE) - 1e-6 or t >= BT_T1: return
	var tw := hit_stop(t)
	var sh := shot_at(t)
	var shake := shake_at(t)
	var pos := _add3(sh["pos"], [sin(t * 70.0) * shake, cos(t * 63.0) * shake, 0.0])
	var dark := ST.dark_at(t)
	var look := ST.look_at_t(t, dark, sh["look"])
	var d := Cam.aim(pos, sh["tgt"], sh["fov"])
	S.cam = {"p": d["p"], "q": d["q"], "fov": d["fov"], "near": d["near"], "far": d["far"], "focus": sh["focus"], "look": look, "target": sh["tgt"],
		"shadowExtent": sh["ext"], "shot": "bt_" + sh["shot"], "flash": flash_at(t)}
	if ctx_has_beam: S.set_visible("k8beam", false)
	_books(t, S)
	_bursts(t, tw, S)
	_paint(t, S)
	_pencil(t, S)
	if use_glob:
		gctx["target"] = sh["tgt"]; gctx["shadowExtent"] = sh["ext"]
		if R5C.has(sh["shot"]): gctx["r5"] = R5C[sh["shot"]]
		else: gctx.erase("r5")
		S.glob = Glob.glob(t, S.cam, sh["focus"], gctx)
		_spot_lights(t, tw, dark, S.glob)

func _spot_lights(t: float, tw: float, dark: float, G: Dictionary) -> void:
	if not G.has("lights"): return
	for i in 3:
		var sp := ST.spot_at(t, i, hero_pos(ORDER[i], tw), dark, beat_at(t) * 4.0)
		var u: String = SPOT_IDS[i]
		if float(sp["k"]) <= 0.0: G["lights"][u] = {"i": 0.0, "c": ST.lin(SPOT_COL[i]), "g": null, "tg": [0.0, 0.0, 0.0], "m": M4.translation(0.0, 1.0, 0.0)}; continue
		G["lights"][u] = {"i": sp["i"], "c": sp["light_col"], "g": null, "tg": sp["aim"], "m": M4.translation(sp["lamp"][0], sp["lamp"][1], sp["lamp"][2]),
			"angle": sp["angle"], "pen": 0.45, "dist": 400.0, "decay": 1.2}

func _books(t: float, S) -> void:
	for i in book_ids.size():
		var ids: Array = book_ids[i]
		if ids.is_empty(): continue
		var b := ST.book_at(i, t)
		for id in ids: S.set_visible(id, not b.is_empty())
		if b.is_empty(): continue
		for id in ids:
			S.set_matrix(id, M4.mul(b["m"], ctx["objs"][id]["matrix"]))
			if not str(id).contains("_lab"): S.set_mat(id, {"uLAll": b["paint"]})

func _pencil(t: float, S) -> void:
	if not has_pencil: return
	var p := pencil_at(t)
	for part in PENCIL_PARTS + ["rtip"]:
		var id: String = "bt_rtip" if part == "rtip" else "bt_pencil_" + part
		if not ctx["objs"].has(id): continue
		S.set_visible(id, p["v"])
		if p["v"]: S.set_matrix(id, M4.mul(p["m"], ctx["objs"][id]["matrix"]))   # builder matrices = the part's local in the pencil group

## battle.js paint(): the mesa-B ledger (k8ground_bhv mirrors mesaB_tops onto the mesaB chunks): edge 16; the three stop spheres, the lamp's
## pool (113.28), the flowers on 开 (KAI + .45), the wheel's track (capsule LOOP -> the rolling wheel, from BOOM[1]), BRIDGE + BUTTON
func _paint(t: float, S) -> void:
	var ls := []
	for i in 3:
		var s: float = t - STOPS[i]
		if s >= 0.0: var P: Array = PARTY[ORDER[i]]; ls.append([P[0], TOP, P[2], maxf(1e-3, 18.0 * ease_(s / 0.3))])
	if t >= CONV.firefly: ls.append([FIREFLY_LAND[0], TOP, FIREFLY_LAND[2], maxf(1e-3, 15.0 * ease_((t - CONV.firefly) / 0.3))])
	var sk := t - KAI - 0.45
	if sk >= 0.0: ls.append([1474.0, TOP, 524.0, maxf(1e-3, 22.0 * ease_(sk / 0.5))])
	if t >= CONV.caterpillar: ls.append([BOSS.caterpillar[0], TOP, BOSS.caterpillar[2], maxf(1e-3, 20.0 * ease_((t - CONV.caterpillar) / 0.35))])
	if t >= CONV.ladybug: ls.append([BOSS.ladybug[0], TOP, BOSS.ladybug[2], maxf(1e-3, 18.0 * ease_((t - CONV.ladybug) / 0.35))])
	while ls.size() < 8: ls.append([0.0, 0.0, 0.0, -1.0])
	var mv := {"uLS": ls, "uLSW": 16.0}
	if t >= BOOM[1]:
		var u := ease_((t - BOOM[1] - 0.3) / 0.6); var b := _lerp3(_add3(LOOP, [-6.0, 0.0, 0.0]), SIDE.beetle, u)
		mv["uCapA"] = [LOOP[0], TOP, LOOP[2], 7.0]; mv["uCapB"] = [b[0], TOP, b[2]]
	else: mv["uCapA"] = [0.0, 0.0, 0.0, -1.0]
	S.set_mat("mesaB_tops", mv)
	var none := []
	for i in 8: none.append([0.0, 0.0, 0.0, -1.0])
	for id in paint_ids: S.set_mat(id, {"uLS": none, "uLAll": 0.0})

func _bursts(t: float, tw: float, S) -> void:
	# P.burst: the book dust (FALL + slams) and the k09 plant (119.02)
	var ev := []
	for i in 6:
		var bp: Array = ST.book_pose(i, 1.0)[0]
		ev.append({"t0": FALL[i], "x": bp[0], "y": TOP, "z": bp[2], "n": 12, "speed": 60.0, "up": 20.0, "g": 160.0, "dur": 0.7, "seed": 500 + i, "size": 1.5,
			"colors": ["#ff4d6d", "#ffe14d", "#4fd06a", "#2bb4e8"] if i >= 3 else ["#efe7d6", "#d8c9b0"], "tag": "fall"})
	for i in 6:
		var bp: Array = ST.book_pose(i, 0.0)[0]
		ev.append({"t0": BOOK_IN + 0.04 * i + 0.14, "x": bp[0], "y": TOP, "z": bp[2], "n": 8, "speed": 50.0, "up": 14.0, "g": 160.0, "dur": 0.5, "seed": 520 + i, "size": 1.3, "tag": "slam"})
	ev.append({"t0": FLOOD, "x": PENCIL[0], "y": DISC, "z": PENCIL[2], "n": 60, "speed": 95.0, "up": 26.0, "g": 160.0, "dur": 0.9, "seed": 78, "size": 1.6,
		"colors": ["#efe7d6", "#e6dcc8", "#fff4e6", "#d8c9b0"], "tag": "flood"})
	_run(burst, "burst_burst", t, ev, "#e8dcc6", 0.0)
	# P.sparks: the conversions (at the bug's CURRENT group position = bugsAt(tw)), the stops, the joins (out of the window), Charlie's lamp
	# knocked out (113.76), the drafts' graphite dust (草 / 稿)
	var sv := []
	for i in CONVERT.size():
		var b: String = CONVERT[i][1]; var g := bug_pos(b, tw)
		sv.append({"t0": CONVERT[i][0], "x": g[0], "y": g[1] + 14.0, "z": g[2], "n": 22, "speed": 70.0, "up": 40.0, "g": 80.0, "dur": 0.2 if b == "moth" else 0.7, "seed": 400 + i, "colors": RB6, "tag": "conv"})
	for i in 3:
		var b: Array = PARTY[ORDER[i]]
		sv.append({"t0": STOPS[i], "x": b[0], "y": b[1] + 2.0, "z": b[2], "n": 14, "speed": 40.0, "up": 30.0, "g": 60.0, "dur": 0.6, "seed": 200 + i, "colors": ["#" + SPOT_COL[i], "#ffffff"], "tag": "stop"})
	var L1 := ST.spot_lamp(1)
	sv.append({"t0": 113.76, "x": L1[0], "y": L1[1] - 10.0, "z": L1[2], "n": 20, "speed": 50.0, "up": 10.0, "g": 120.0, "dur": 0.8, "seed": 260, "colors": ["#ff4fb8", "#ffffff", "#ffe14d"], "tag": "lamp"})
	for i in 2:
		var b: Array = BOSS["caterpillar" if i == 1 else "ladybug"]
		sv.append({"t0": [CAO, GAO][i], "x": b[0], "y": b[1] + 14.0, "z": b[2], "n": 10, "speed": 30.0, "up": 20.0, "g": 60.0, "dur": 0.5, "seed": 280 + i, "colors": ["#4a4a50", "#9a9aa2"], "tag": "draft"})
	_run(sparks, "burst_sparks", t, sv, "#ffffff", 2.5)
	# P.petals: the flowers spilling on 开
	if has_petals:
		var pv := []
		for k in 3:
			pv.append({"t0": KAI + 0.12 + k * 0.1, "x": 1474.0 + (k - 1) * 22.0, "y": TOP + 70.0, "z": 522.0, "n": 34, "speed": 40.0, "up": 30.0, "size": 0.55, "g": 120.0, "dur": 1.8,
				"seed": 300 + k, "floor": TOP + 0.4, "sz": 1.3, "cone": 0.9, "colors": ["#ff4d6d", "#ffb02e", "#ffe14d", "#e858d0", "#a35cff", "#ffffff", "#4fd06a"], "tag": "kai"})
		_run(petals, "bt_petals", t, pv, "#e8dcc6", 0.0)

func _run(B: Burst, id: String, t: float, ev: Array, em: String, ei: float) -> void:
	var r := B.run(t, ev)
	var tags := []
	for e in ev: tags.append(e.get("tag", ""))
	S_last.set_inst(id, {"n": r["n"], "m": r["m"], "c": r["c"], "e": r["e"], "tags": tags, "em": C3.hex(em), "ei": ei, "col": [1.0, 1.0, 1.0]})
	S_last.set_visible(id, r["n"] > 0)
var S_last = null
