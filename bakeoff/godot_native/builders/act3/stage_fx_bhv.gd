extends "res://addons/playthru/behaviour/behaviour.gd"
## Act-3 behaviour module "stage_fx_bhv" (unit FX, engine/checkpoints/native_stage_fx.md): the battle FX of the stage band shot
## (109.633-110.45), T1 (110.45-111.662) and RAP_FACE (111.662-112.471) - engine battle.js (r5, RAP_V48 'face') frame(): bugsAt /
## cast.setBugState (battle_cast.js + creatures bugs.js ANIMS / stance.js) / spots() / fxAt (checker). Pure functions of song time.
##   bugs     the five voxel bugs in the row (BUGB, upright stance, CAST_S 0.9), hidden in the band shot (the band's alone); 'idle'
##            from T1, 'dance' from ENTER 111.705; the firefly hops out of the row into Jade's pool (T2 - .2 .. T2 + .15) in its 'bug'
##            loop (blinks off the beat). r5 glitch: on a per-frame hash the whole body (duty = glitch) or single parts (glitch * .4)
##            switch to the checker material (stfx_<bk>_<part>_g); duty .26 after the hearts of ENTER, + .25 in 'bug'.
##   checker  battle_fx F.checker: the missing-texture floor under the row from the taunt (109.14), flickering on the 8ths
##   spots    P.spots[i] cone + pool (Jade gold / Charlie rose / Max teal in the band shot; the warm / magenta / cyan battle lamps from
##            the T1 cut; Jade's flickers from T2 112.07). The SpotLights themselves are unit W's (spot_light(i) gives the engine values).
## Window: [T0, T_END); outside it everything is hidden. ctx "fx_src" = "off" hides all.
const Cue = preload("res://addons/playthru/behaviour/cue.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const R = preload("res://addons/playthru/world/rng.gd")

const T0 := 109.6
const T_END := 112.4667                                   # the RAP_FIRE cut frame (112.471): the firefly's T2 continues after it
const RIGS := "res://data/stfx/rigs.json"
const BK := {"ladybug": "lb", "beetle": "bt", "moth": "mo", "caterpillar": "cp", "firefly": "ff"}
const BUG_NAMES := ["ladybug", "beetle", "moth", "caterpillar", "firefly"]
# battle.js layout (mesa B top 10, the stage disc 16)
const TOP := 10.0
const DISC := 16.0
const SC := [1360.0, 450.0]
const BUGB_XZ := {"firefly": [1284.0, 498.0], "ladybug": [1306.0, 496.0], "beetle": [1328.0, 492.0], "moth": [1350.0, 494.0], "caterpillar": [1372.0, 496.0]}
const PARTY := {"jade": [1468.0, 496.0], "charlie": [1494.0, 490.0], "max": [1520.0, 500.0]}
const STAGEB := {"charlie": [1426.0, 402.0], "jade": [1414.0, 432.0], "max": [1426.0, 462.0]}
const FIREFLY_LAND := [1442.0, 514.0]
const R5_C_T2 := [1482.0, 534.0]
const Y3 := -0.55
# timing (battle_ui.js / common.js CUE)
const OPEN := 107.283
const TAUNT := 109.14
const T1 := 110.41
const ENTER := 111.705
const T2 := 112.07
const EH := [112.33, 112.56, 112.78]
const STOPS := [107.615, 108.195, 108.835]
const BAND_T := [107.2, 110.45]
const FLOOD := 119.02
const CONV := {"firefly": 113.28, "moth": 114.95, "beetle": 116.51, "caterpillar": 118.469, "ladybug": 118.659}
const HEARTS := [[111.705, "ladybug", 1], [111.755, "beetle", 1], [111.805, "moth", 1], [111.855, "caterpillar", 1], [111.905, "firefly", 1],
	[112.33, "firefly", 1], [112.56, "firefly", 1], [112.78, "firefly", 1], [113.28, "firefly", 1], [113.82, "moth", 1], [114.035, "moth", 1],
	[114.597, "moth", 1], [114.95, "moth", 1], [115.6, "beetle", 2], [116.11, "beetle", 1], [116.51, "beetle", 1],
	[118.017, "ladybug", 1], [118.047, "caterpillar", 1], [118.175, "ladybug", 1], [118.205, "caterpillar", 1], [118.278, "ladybug", 1],
	[118.308, "caterpillar", 1], [118.38, "ladybug", 1], [118.41, "caterpillar", 1]]
const R5_HOLD := 2
# spots
const SPOT_COL := ["#fff2d8", "#ff4fb8", "#3fd8ff"]
const BAND_COL := ["#ffc24a", "#ff5fae", "#3fd6e6"]
const HERO_ORDER := ["jade", "charlie", "max"]
# creatures (stance.js STANCES; index.js SEED from the dump)
const STANCES := {
	"ladybug": {"Q": [-14.0, 5.0], "theta": 1.22, "hipY": 7.2, "headK": 0.88, "arms": 0.55, "hover": false},
	"beetle": {"Q": [-16.0, 5.0], "theta": 1.22, "hipY": 7.4, "headK": 0.9, "arms": 0.55, "hover": false},
	"moth": {"Q": [-14.0, 6.0], "theta": 1.12, "hipY": 5.4, "headK": 0.85, "arms": 0.5, "hover": false},
	"firefly": {"Q": [0.0, 20.0], "theta": 0.85, "hipY": 20.0, "headK": 0.75, "arms": 0.45, "hover": true},
	"caterpillar": {"R": 17.0, "from": 2.5}}
const TAIL_EMI := [1.0, 0.6866853124288864, 0.06847816983662762]   # firefly glow material emissive #ffd84a (linear)

var beats
var rigs := {}
var ids := []
var src := "auto"
var last := {}            # per bug: the state s this frame (tests)

func setup(c: Dictionary) -> void:
	super.setup(c)
	beats = c.get("beats")
	rigs = JSON.parse_string(FileAccess.get_file_as_string(RIGS))
	src = str(c.get("fx_src", "auto"))
	ids = ["stfx_checker"]
	for i in 3: ids.append_array(["stfx_cone%d" % i, "stfx_pool%d" % i, "stfx_ring%d" % i])
	for b in BUG_NAMES:
		var Rg: Dictionary = rigs[b]
		var pv := {}; var by := {}
		for p in Rg["parts"]: pv[str(p["name"])] = p["pivot"]; by[str(p["name"])] = p
		Rg["_pivots"] = pv; Rg["_by"] = by
		# parent-first order
		var order := []
		var visit := func(n: String, f: Callable) -> void:
			if order.has(n): return
			var par = by[n]["parent"]
			if par != null: f.call(str(par), f)
			order.append(n)
		for p in Rg["parts"]: visit.call(str(p["name"]), visit)
		Rg["_order"] = order
		for p in Rg["parts"]:
			if p["mesh"] != null: ids.append_array(["stfx_%s_%s" % [BK[b], p["name"]], "stfx_%s_%s_g" % [BK[b], p["name"]]])

func covers() -> Array: return ids

# ------------------------------------------------------------------ helpers
static func floor_y(x: float, z: float) -> float: return DISC if Vector2(x - float(SC[0]), z - float(SC[1])).length() < 46.0 else TOP
static func seat_y(x: float, z: float) -> float:
	var dx: float = x - float(SC[0]); var dz: float = z - float(SC[1]); var r := sqrt(dx * dx + dz * dz); var a := atan2(-dz, dx)
	if a < 0.0: a += 2.0 * PI
	if r < 70.0 or r >= 161.0 or a < PI * 0.74 or a > PI * 1.26: return -1e9
	return TOP + 4.0 + 4.5 * floor((r - 70.0) / 13.0)
static func bugb(b: String) -> Array:
	var p: Array = BUGB_XZ[b]; var y := maxf(floor_y(p[0], p[1]), seat_y(p[0], p[1]))
	if b == "firefly": y += 6.0
	return [p[0], y, p[1]]
static func snap(e: float) -> float: return float(Cue.frame_of(e, 30.0)) / 30.0
static func on_(t: float, e: float) -> bool: return t >= snap(e) - 1e-6
static func hearts_at(t: float, id: String) -> int:
	var n := 0
	for h in HEARTS: if h[1] == id and on_(t, h[0]): n += int(h[2])
	return mini(5, n)
func beat_at(t: float) -> float: return beats.beat_at(t)
## timing.js beatPulse(t, 1, d)
func beat_pulse(t: float, d: float = 0.1) -> float:
	var b: float = beats.beat_at(t + 0.5 / 30.0); var k := floorf(b)
	return exp(-maxf(0.0, t - snap(beats.beat(k))) / d)
static func band_on(t: float) -> bool: return t >= BAND_T[0] and t < BAND_T[1]
## battle.js glitch hash: fract(sin(a * 127.1 + b * 311.7) * 43758.5453) (JS x - floor(x))
static func ghash(a: float, b: float) -> float:
	var x := sin(a * 127.1 + b * 311.7) * 43758.5453; return x - floor(x)

# ------------------------------------------------------------------ battle.js heroes (positions only: the spots follow them)
func hero_pos(n: String, t: float) -> Array:
	if band_on(t):
		var u := Cue.clamp01((t - 107.2) / 0.28); var p: Array = STAGEB[n]
		return [p[0], floor_y(p[0], p[1]) + 70.0 * pow(1.0 - u, 2.0), p[1]]
	var p: Array = PARTY[n]; var x: float = p[0]; var z: float = p[1]; var y := TOP
	if n == "charlie":
		y += 2.0 * beat_pulse(t, 0.1)
		if t >= 112.1 and t < 113.68:
			var k := Cue.smooth(112.1, 112.32, t) * (1.0 - Cue.smooth(113.5, 113.68, t))
			x = p[0] + (R5_C_T2[0] - p[0]) * k; z = p[1] + (R5_C_T2[1] - p[1]) * k
	if absf(y - TOP) < 3.5 and t >= 107.5: y += floor_y(x, z) - TOP
	return [x, y, z]

# ------------------------------------------------------------------ battle.js bugsAt (r5, 109.14 <= t < 112.78)
func bug_state(b: String, t: float) -> Dictionary:
	var beat := beat_at(t); var p := bugb(b); var i := BUG_NAMES.find(b)
	var waiting := b != "ladybug" and b != "caterpillar"
	var ti := (OPEN - 1.0) if waiting else (OPEN + 0.04 + 0.05 * i)
	var u := 1.0 if waiting else Cue.clamp01((t - ti) / 0.3)
	var s := {"x": p[0], "y": p[1] + 110.0 * pow(1.0 - u, 2.0), "z": p[2], "pose": "idle", "t": t, "facing": 1.0, "rotY": Y3}
	if t < ti: s["visible"] = false
	if not waiting and u >= 1.0 and t < ti + 0.45: s["scale"] = 1.0 + 0.15 * sin(PI * Cue.clamp01((t - ti - 0.3) / 0.15))
	if t >= TAUNT and t < T1:
		s["pose"] = "dance"; s["y"] = p[1] + 4.0 * absf(sin(PI * beat)); s["rotY"] = -1.2 if int(floor(beat * 2.0)) % 2 != 0 else Y3
	if t >= ENTER and t < CONV[b]: s["pose"] = "dance"
	if b == "firefly" and t >= T2 - 0.2:
		var fp := bugb("firefly"); var land := [FIREFLY_LAND[0], TOP + 4.0, FIREFLY_LAND[1]]
		var hu := Cue.smooth(T2 - 0.2, T2 + 0.15, t)
		var q := [fp[0] + (land[0] - fp[0]) * hu, fp[1] + (land[1] - fp[1]) * hu + 16.0 * sin(PI * hu), fp[2] + (land[2] - fp[2]) * hu]
		s["x"] = q[0]; s["y"] = q[1] + (2.0 * sin(t * 9.0) if t < 112.9 else 0.0); s["z"] = q[2]; s["pose"] = "bug"; s["rotY"] = -0.9
	# r5 diegetic state
	if s.get("visible", true) and t < CONV[b]:
		var gl := 0.12 if t < TAUNT else (0.3 if t < T1 else minf(0.5, 0.1 + 0.2 * (1.0 - float(hearts_at(t, b)) / 5.0) + (0.25 if s["pose"] == "bug" else 0.0)))
		s["glitch"] = gl
		if t >= TAUNT and t < T1: s["glitchSync"] = 5.0
		var f := Cue.frame_of(t, 30.0); var fc := Cue.frame_of(CONV[b], 30.0)
		if f >= fc - R5_HOLD and f < fc: s["silhouette"] = 1; s["glitch"] = 0.0
	return s

# ------------------------------------------------------------------ per frame
func update(t: float, S) -> void:
	for id in ids: S.set_visible(id, false)
	last = {}
	if src == "off" or t < T0 - 1e-6 or t >= T_END: return
	var beat := beat_at(t)
	# ---- bugs (the band shot is the band's alone: hidden from Jade's stop to the T1 cut)
	var hide := t >= snap(STOPS[0]) - 1e-6 and t < BAND_T[1]
	for b in BUG_NAMES:
		var s := bug_state(b, t)
		if hide: s["visible"] = false
		last[b] = s
		if s.get("visible", true): _pose_bug(S, b, s)
	# ---- checker floor (fxAt)
	if t >= TAUNT and t < FLOOD:
		var e8 := int(floor(beat * 2.0)); var flick := (1.0 if e8 % 2 == 0 else 0.35) if t < T1 else 0.55 + 0.25 * float(e8 % 2)
		var fade := 1.0 - Cue.smooth(CONV["ladybug"], CONV["ladybug"] + 0.3, t)
		var on := (int(floor(t * 30.0)) * 13) % 7 != 0; var k := flick * fade * (1.0 if on else 0.2)
		if k > 0.02:
			S.set_visible("stfx_checker", true); S.set_mat("stfx_checker", {"opacity": k})
			S.set_matrix("stfx_checker", M4.trs(1358.0, TOP + 0.25, 496.0, -PI / 2.0, 0.0, 0.0, 1.45, 0.55 + 0.02 * float(e8 % 2), 1.0))
	# ---- T2: metronome rings from Max's guitar on eh eh eh (fxAt)
	for i in 3:
		var se: float = t - EH[i]
		if se < 0.0 or se > 0.45: continue
		var mp := hero_pos("max", t); var Rr := 8.0 + 90.0 * se; var rid := "stfx_ring%d" % i
		S.set_visible(rid, true); S.set_mat(rid, {"opacity": 1.0 - se / 0.45})
		S.set_matrix(rid, M4.trs(mp[0] - 6.0, mp[1] + 24.0, mp[2], 0.0, PI / 2.0, 0.0, Rr, Rr, Rr))
	# ---- spots
	for i in 3: _spot(S, i, t)

func dark_at(t: float) -> float:
	if t < STOPS[0]: return 0.0
	if t < TAUNT: return 1.0 - 0.75 * Cue.smooth(TAUNT, TAUNT + 0.4, t)
	if t < FLOOD: return 0.25
	return 0.25 * (1.0 - Cue.smooth(FLOOD, 119.4, t))

## battle.js spots(): the spot's k (0 = off) and its geometry; also the SpotLight's values (unit W)
func spot_state(i: int, t: float) -> Dictionary:
	var k := (1.0 + 0.8 * Cue.pulse(t, [STOPS[i]], 0.12)) if on_(t, STOPS[i]) else 0.0
	if t >= TAUNT: k *= 0.8
	if i == 0 and t >= T2 and t < EH[2]:
		var f := int(floor(beat_at(t) * 4.0 + 0.5))
		if f % 2 == 1 or (int(floor(t * 30.0)) * 7) % 5 == 0: k *= 0.15
	if i == 1 and t >= 113.74: k *= (0.1 if int(floor(t * 30.0)) % 2 != 0 else 1.6) if t < 113.84 else 0.0
	k *= 1.0 - Cue.smooth(FLOOD, 119.4, t)
	if k <= 0.0: return {"on": false}
	var n: String = HERO_ORDER[i]; var b := hero_pos(n, t); var dark := dark_at(t)
	var band := band_on(t)
	if band and i == 0: k *= 0.55
	var lamp: Array
	if band: lamp = [b[0] - 70.0, b[1] + 150.0, b[2] + (-14.0 if i == 1 else (14.0 if i == 2 else 0.0))]
	else: var pp: Array = PARTY[n]; lamp = [pp[0] - 18.0 - 8.0 * i, TOP + 128.0, pp[1] + 70.0]
	var aim := [b[0], b[1] + (6.0 if band else 18.0), b[2]]
	var col := C3.hex(BAND_COL[i] if band else SPOT_COL[i])
	return {"on": true, "k": k, "band": band, "b": b, "lamp": lamp, "aim": aim, "col": col, "dark": dark,
		"cone_op": (((0.16 if i == 0 else 0.24) if band else 0.05) * minf(1.0, k) * (0.4 + 0.6 * dark)),
		"pool_op": (0.85 if band else 0.5) * minf(1.0, k / (0.55 if (i == 0 and band) else 1.0)),
		"light_col": C3.lerp(col, C3.hex("#fff4e6"), 0.35 if band else 0.75), "light_i": (3200.0 if band else 2400.0) * k * (0.5 + 0.5 * dark), "angle": 0.17 if band else 0.2}

func _spot(S, i: int, t: float) -> void:
	var st := spot_state(i, t)
	if not st["on"]: return
	var lamp: Array = st["lamp"]; var aim: Array = st["aim"]
	var d := Vector3(aim[0] - lamp[0], aim[1] - lamp[1], aim[2] - lamp[2]); var ln := d.length(); d = d / ln
	var q := _quat_unit(Vector3(0, -1, 0), d)
	var cid := "stfx_cone%d" % i; var pid := "stfx_pool%d" % i
	S.set_visible(cid, true); S.set_matrix(cid, M4.compose(lamp[0], lamp[1], lamp[2], q, 1.15, ln / 170.0, 1.15))
	S.set_mat(cid, {"color": C3.mul(st["col"], 0.8), "opacity": st["cone_op"]})
	var b: Array = st["b"]
	S.set_visible(pid, true); S.set_matrix(pid, M4.trs(b[0], floor_y(b[0], b[2]) + 0.9, b[2], -PI / 2.0, 0.0, 0.0))
	S.set_mat(pid, {"color": C3.lerp(st["col"], [1.0, 1.0, 1.0], 0.1), "opacity": st["pool_op"]})

## THREE.Quaternion.setFromUnitVectors(a, b) -> [x, y, z, w]
static func _quat_unit(a: Vector3, b: Vector3) -> Array:
	var r := a.dot(b) + 1.0; var x: float; var y: float; var z: float; var w: float
	if r < 1e-8:
		r = 0.0
		if absf(a.x) > absf(a.z): x = -a.y; y = a.x; z = 0.0; w = r
		else: x = 0.0; y = -a.z; z = a.y; w = r
	else:
		x = a.y * b.z - a.z * b.y; y = a.z * b.x - a.x * b.z; z = a.x * b.y - a.y * b.x; w = r
	var l := sqrt(x * x + y * y + z * z + w * w)
	return [x / l, y / l, z / l, w / l]

# ================================================================== bugs: creatures ANIMS + stance (index.js assemble set())
## joint state: name -> {p: [x, y, z] (local position), r: [x, y, z] (Euler XYZ), s: [x, y, z], v: bool}
static func _rest(Rg: Dictionary) -> Dictionary:
	var J := {}
	for p in Rg["parts"]: J[str(p["name"])] = {"p": (p["p"] as Array).duplicate(), "r": [0.0, 0.0, 0.0], "s": [1.0, 1.0, 1.0], "v": true}
	J["_root"] = {"p": [0.0, 0.0, 0.0], "r": [0.0, 0.0, 0.0], "s": [1.0, 1.0, 1.0], "v": true}
	return J
static func _j(J: Dictionary, n: String) -> Dictionary:
	if not J.has(n): J[n] = {"p": [0.0, 0.0, 0.0], "r": [0.0, 0.0, 0.0], "s": [1.0, 1.0, 1.0], "v": true, "_dummy": true}
	return J[n]
static func blink_at(t: float, period: float, phase: float, dur: float = 0.13) -> float:
	var u := fmod(fmod(t + phase, period) + period, period); return sin(PI * u / dur) if u < dur else 0.0
static func sstep(a: float, b: float, x: float) -> float:
	var u := Cue.clamp01((x - a) / (b - a)); return u * u * (3.0 - 2.0 * u)
static func _legs_walk(J: Dictionary, ph: float, amp: float, lift: float) -> void:
	for sd in [1.0, -1.0]:
		for i in 3:
			var n := "leg%s%d" % ["L" if sd > 0.0 else "R", i]
			if not J.has(n): continue
			var p := ph * PI * 2.0 + float((i + (0 if sd > 0.0 else 1)) % 2) * PI
			J[n]["r"][1] += sd * amp * sin(p); J[n]["r"][0] += -sd * lift * maxf(0.0, cos(p))
static func _wings_flap(J: Dictionary, a: float, names: Array = ["wingL", "wingR"]) -> void:
	for n in names: if J.has(n): J[n]["r"][0] += (1.0 if str(n).ends_with("L") else -1.0) * a
## JS a % m for a >= 0 (fmod) and a < 0 (sign of a)
static func _jsmod(a: float, m: float) -> float: return fmod(a, m)

## index.js set(): commonAnim, ANIMS[name], stance (upright). Returns {J, U}
func anim_bug(b: String, Rg: Dictionary, o: Dictionary) -> Dictionary:
	var J := _rest(Rg); var U := {}
	var t: float = o["t"]; var bt: float = o["beat"]; var mode: String = o["anim"]; var s: float = Rg["s"]; var seed: float = float(Rg["seed"])
	# commonAnim
	var bl: float = o["blink"] if o.has("blink") else blink_at(t, 3.1 + seed * 0.37, seed * 1.3)
	for n in ["eyeL", "eyeR"]: if J.has(n): J[n]["s"][1] = maxf(0.08, 1.0 - 0.9 * bl)
	for n in ["antL", "antR"]:
		if J.has(n): var sd := 1.0 if n == "antL" else -1.0; J[n]["r"][0] += sd * 0.08 * sin(t * 2.3 + seed); J[n]["r"][2] += 0.07 * sin(t * 1.7 + seed * 2.0)
	var B: Dictionary = _j(J, "body"); var H: Dictionary = _j(J, "head")
	match b:
		"ladybug":
			if mode == "dance":
				B["p"][1] += s * 2.4 * absf(sin(PI * bt)); B["r"][0] = 0.13 * sin(PI * bt); H["r"][2] = 0.16 * sin(2.0 * PI * bt)
				var op := pow(maxf(0.0, sin(PI * bt)), 3.0) * 0.35; _j(J, "shellL")["r"][0] = -op; _j(J, "shellR")["r"][0] = op
				_legs_walk(J, bt * 0.5, 0.3, 0.45)
			elif mode == "bug":
				var f := _jsmod(bt, 2.0); var on := ((1.0 if int(floor(bt * 4.0)) % 2 == 0 else 0.35) if f < 1.25 else 0.0); U["flash"] = on
				_j(J, "shellL")["r"][0] = -0.12 * on; _j(J, "shellR")["r"][0] = 0.12 * on; B["p"][1] += s * 0.6 * on; B["r"][2] += 0.04 * on * sin(bt * 40.0)
				_legs_walk(J, t * 0.3, 0.1, 0.1)
			else:
				B["p"][1] += s * 0.25 * sin(t * 2.6); H["r"][1] = 0.12 * sin(t * 0.8 + 1.0); _legs_walk(J, t * 0.15, 0.06, 0.05)
			U["flash"] = float(o["flash"]) if o.has("flash") else float(U.get("flash", 0.0))
		"beetle":
			if mode == "dance":
				B["p"][1] += s * 2.0 * absf(sin(PI * bt)); B["r"][0] = 0.15 * sin(PI * bt); H["r"][2] = -0.14 * sin(2.0 * PI * bt)
				_j(J, "hornL")["r"][0] = 0.15 * sin(2.0 * PI * bt); _j(J, "hornR")["r"][0] = -0.15 * sin(2.0 * PI * bt); _legs_walk(J, bt * 0.5, 0.3, 0.4)
			elif mode == "bug":
				var Rr: float = float(o.get("ringR", 20.0)) * s; var a := (bt / 2.0) * PI * 2.0
				J["_root"]["p"] = [Rr * sin(a), 0.0, Rr * (1.0 - cos(a)) - Rr]; J["_root"]["r"] = [0.0, -a, 0.0]; B["r"][0] = -0.12
				_legs_walk(J, bt * 2.0, 0.45, 0.35); H["r"][2] = 0.05 * sin(bt * 12.0)
			else:
				B["p"][1] += s * 0.2 * sin(t * 2.2); H["r"][1] = 0.1 * sin(t * 0.9); _legs_walk(J, t * 0.15, 0.05, 0.05)
		"moth":
			var W4 := ["wingL", "wingR", "hwingL", "hwingR"]
			if mode == "dance":
				B["p"][1] += s * 3.0 * absf(sin(PI * bt)); B["r"][2] += 0.1 * sin(PI * bt); _wings_flap(J, 0.5 * sin(PI * 2.0 * bt), W4); H["r"][2] = 0.15 * sin(2.0 * PI * bt)
				_legs_walk(J, bt * 0.5, 0.25, 0.3)
			elif mode == "bug":
				var f := fmod(fmod(bt, 2.0) + 2.0, 2.0); var x := 0.0; var y := 0.0; var rz := 0.0; var sq := 0.0
				if f < 0.6: var k := sstep(0.0, 0.6, f); x = -6.0 * k; y = 6.0 * k; rz = 0.25 * k; _wings_flap(J, 0.6 * sin(f * 30.0), W4)
				elif f < 0.85: var k := (f - 0.6) / 0.25; x = -6.0 + 26.0 * k * k; y = 6.0 - 9.0 * k; rz = 0.25 - 0.7 * k; _wings_flap(J, -0.5, W4)
				elif f < 1.3:
					var k := (f - 0.85) / 0.45; x = 20.0 - 14.0 * sstep(0.0, 1.0, k); y = -3.0 + 5.0 * sin(PI * k); rz = -0.45 + 0.9 * k; sq = exp(-k * 5.0)
					B["r"][1] = 0.5 * sin(k * 18.0) * (1.0 - k); H["r"][0] = 0.4 * sin(k * 24.0) * (1.0 - k); _wings_flap(J, 0.4 * sin(k * 20.0), W4)
				else: var k := sstep(1.3, 2.0, f); x = 6.0 * (1.0 - k); y = 2.0 * (1.0 - k); _wings_flap(J, 0.5 * sin(f * 25.0), W4)
				B["p"][0] += x * s; B["p"][1] += y * s; B["r"][2] += rz; B["s"] = [1.0 - 0.3 * sq, 1.0 + 0.18 * sq, 1.0 + 0.18 * sq]
			else:
				B["p"][1] += s * 0.3 * sin(t * 2.4); _wings_flap(J, 0.12 * sin(t * 5.5), W4); H["r"][1] = 0.12 * sin(t * 0.7)
		"caterpillar":
			var ov: float = float(o["overflow"]) if o.has("overflow") else (minf(6.0, fmod(bt, 8.0)) if mode == "bug" else 0.0)
			for e in 6:
				var g := _j(J, "xseg%d" % e); var k := Cue.clamp01(ov - e); g["v"] = k > 0.0
				var pop := (1.25 * sstep(0.0, 0.7, k) - 0.25 * sstep(0.7, 1.0, k)) if k < 1.0 else 1.0; var sc := maxf(0.001, pop); g["s"] = [sc, sc, sc]
			var segs := ["xseg5", "xseg4", "xseg3", "xseg2", "xseg1", "xseg0", "seg0", "seg1", "seg2", "seg3", "seg4", "seg5"]
			if mode == "dance":
				for i in segs.size(): _j(J, segs[i])["p"][1] += s * 2.4 * maxf(0.0, sin(PI * 2.0 * bt - i * 0.7))
				H["p"][1] += s * 2.4 * maxf(0.0, sin(PI * 2.0 * bt + 0.7)); H["r"][2] = 0.2 * sin(PI * bt)
			elif mode == "bug":
				for i in segs.size(): var g := _j(J, segs[i]); g["p"][1] += s * 1.2 * maxf(0.0, sin(PI * 4.0 * bt - i * 0.9)); g["p"][2] += s * 1.0 * sin(bt * 2.0 + i * 0.6)
				H["r"][1] = 0.15 * sin(bt * PI)
			else:
				for i in segs.size(): _j(J, segs[i])["p"][1] += s * 0.5 * maxf(0.0, sin(t * 3.0 - i * 0.8))
				H["r"][2] = 0.06 * sin(t * 1.3)
		"firefly":
			var glow := 0.75 + 0.25 * sin(t * 3.0)
			_wings_flap(J, 0.35 * sin(t * 2.0 * PI * 7.3))
			if mode == "dance":
				var a := PI * bt; B["p"][0] += s * 4.0 * sin(a); B["p"][1] += s * 3.0 * sin(2.0 * a); B["r"][2] += 0.15 * cos(a); glow = 0.6 + 0.4 * absf(cos(PI * bt))
				_legs_walk(J, bt, 0.25, 0.2)
			elif mode == "bug":
				var k := floorf(bt); var off := 0.5 + (R.hash2(k, 7.0, 3.0) - 0.5) * 0.4; var ph := bt - k; var skip := R.hash2(k, 1.0, 9.0) < 0.25
				glow = 1.0 if (not skip and ph > off and ph < off + 0.22) else 0.05
				B["p"][1] += s * 1.2 * sin(t * 3.1); B["p"][0] += s * 1.5 * sin(t * 1.3)
			else:
				B["p"][1] += s * 1.4 * sin(t * 2.2); B["p"][0] += s * 0.8 * sin(t * 0.9)
			U["glow"] = float(o["glow"]) if o.has("glow") else glow
	if str(o.get("stance", "upright")) == "upright": _stance(b, J, Rg, s, bt, mode)
	return {"J": J, "U": U}

## stance.js applyStance
static func _stance(name: String, J: Dictionary, Rg: Dictionary, s: float, bt: float, mode: String) -> void:
	var st: Dictionary = STANCES[name]; var pv: Dictionary = Rg["_pivots"]
	if name == "caterpillar":
		var x0 := -19.0 + float(st["from"]) * 6.4; var Rr: float = st["R"]
		var lift := func(x: float) -> Array:
			var a := x - x0
			if a <= 0.0: return [0.0, 0.0]
			var ang := a / Rr; return [x0 + Rr * sin(ang) - x, Rr * (1.0 - cos(ang))]
		for i in 6:
			var g: Dictionary = J["seg%d" % i]; var px: float = pv["seg%d" % i][0]; var dd: Array = lift.call(px)
			g["p"][0] += dd[0] * s; g["p"][1] += dd[1] * s; g["r"][2] += maxf(0.0, (px - x0) / Rr) * 0.5
		var hx: float = float(pv["head"][0]) + 3.5; var dh: Array = lift.call(hx)
		J["head"]["p"][0] += dh[0] * s; J["head"]["p"][1] += dh[1] * s; J["head"]["r"][2] -= 0.08
		return
	var th: float = st["theta"]; var B: Dictionary = J["body"]; var P: Array = pv["body"]
	var rb: Array = Rg["_by"]["body"]["p"]
	var ox: float = B["p"][0] - rb[0]; var oy: float = B["p"][1] - rb[1]; var oz: float = B["p"][2] - rb[2]
	B["r"][2] += th
	var M := M4.rot_euler(B["r"][0], B["r"][1], B["r"][2])
	var vx: float = (float(st["Q"][0]) - float(P[0])) * s; var vy: float = (float(st["Q"][1]) - float(P[1])) * s
	var v := [M[0] * vx + M[4] * vy, M[1] * vx + M[5] * vy, M[2] * vx + M[6] * vy]
	var tx := float(st["Q"][0]) * s if st["hover"] else 0.0; var ty := float(st["hipY"]) * s
	B["p"] = [tx - v[0] + ox, ty - v[1] + oy, oz]
	if J.has("head"): J["head"]["r"][2] -= th * float(st["headK"])
	var dance := mode == "dance"
	for sd in [1.0, -1.0]:
		var L := "L" if sd > 0.0 else "R"
		if J.has("leg%s2" % L):
			var hind: Dictionary = J["leg%s2" % L]
			if not st["hover"]: var hp: Array = pv["leg%s2" % L]; hind["p"] = [(float(st["Q"][0]) - P[0]) * s, (float(st["Q"][1]) - P[1]) * s, (hp[2] - P[2]) * s]
			hind["r"][2] -= th * (0.7 if st["hover"] else 1.0)
		var up: float = float(st["arms"]) + ((0.9 * maxf(0.0, sin(PI * (bt + (0.0 if sd > 0.0 else 0.5))))) if dance else 0.1 * sin(bt * PI + sd))
		if J.has("leg%s0" % L): var a0: Dictionary = J["leg%s0" % L]; a0["r"][2] += up; a0["r"][0] += -sd * 0.55
		if J.has("leg%s1" % L):
			var a1: Dictionary = J["leg%s1" % L]; a1["r"][2] += 0.15 + ((0.35 * maxf(0.0, sin(PI * (bt + (0.5 if sd > 0.0 else 0.0))))) if dance else 0.0); a1["r"][0] += -sd * 0.25

## battle_cast.js setBugState (u = 0: the bug model): group matrix, anim, glitch material swap, emissive params
func _pose_bug(S, b: String, s: Dictionary) -> void:
	var Rg: Dictionary = rigs[b]; var pre := "stfx_%s_" % BK[b]
	var t: float = s["t"]; var bt := beat_at(t)
	var mode: String = "bug" if s["pose"] == "bug" else ("dance" if s["pose"] == "dance" else "idle")
	var o := {"t": t, "beat": bt, "anim": mode, "stance": "upright"}
	for k in ["blink", "glow", "flash", "overflow", "ringR"]: if s.has(k): o[k] = s[k]
	var A := anim_bug(b, Rg, o); var J: Dictionary = A["J"]; var U: Dictionary = A["U"]
	var sc: float = float(s.get("scale", 1.0))
	var G := M4.trs(s["x"], s["y"], s["z"], 0.0, float(s.get("rotY", 0.0)) + (PI if float(s.get("facing", 1.0)) < 0.0 else 0.0), 0.0, sc, sc, sc)
	for k in ["mo", "bug", "inner", "root"]: if Rg["chain"].has(k) and k != "inner": G = M4.mul(G, Rg["chain"][k])
	var rt: Dictionary = J["_root"]
	var Wm := {"": M4.mul(G, M4.trs(rt["p"][0], rt["p"][1], rt["p"][2], rt["r"][0], rt["r"][1], rt["r"][2]))}
	var V := {"": true}
	# glitch (r5): whole body on hash(f, seed) < glitch, else single parts on hash(f + mi * 31, seed + 3) < glitch * .4
	var gl: float = float(s.get("glitch", 0.0)); var f := float(Cue.frame_of(t, 30.0))
	var seed: float = float(s["glitchSync"]) if s.has("glitchSync") else float((BUG_NAMES.find(b) + 1) * 17)
	var all_g := gl > 0.0 and ghash(f, seed) < gl
	var sil := bool(s.get("silhouette", false))
	for n in Rg["_order"]:
		var p: Dictionary = Rg["_by"][n]; var d: Dictionary = J[n]; var par = p["parent"]; var pk := str(par) if par != null else ""
		var loc := M4.trs(d["p"][0], d["p"][1], d["p"][2], d["r"][0], d["r"][1], d["r"][2], d["s"][0], d["s"][1], d["s"][2])
		Wm[n] = M4.mul(Wm[pk], loc); V[n] = V[pk] and bool(d["v"])
		if p["mesh"] == null or not V[n]: continue
		var m: Array = Wm[n] if not p["mesh"].has("local") else M4.mul(Wm[n], p["mesh"]["local"])
		var mi := int(p["mesh"]["mi"])
		var g := (not sil) and gl > 0.0 and (all_g or ghash(f + mi * 31, seed + 3.0) < gl * 0.4)
		var id := pre + str(n) + ("_g" if g else "")
		S.set_visible(id, true); S.set_matrix(id, m)
		if g: continue
		if p["mat"] == "glow" and U.has("glow"): S.set_mat(id, {"emissive": C3.mul(TAIL_EMI, 0.15 + 2.4 * float(U["glow"]))})
		if p["mat"] == "flash" and b == "ladybug": var fl := 2.2 * float(U.get("flash", 0.0)); S.set_mat(id, {"emissive": [fl, 0.92 * fl, 0.55 * fl]})
