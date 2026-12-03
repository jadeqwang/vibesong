extends "res://addons/playthru/behaviour/behaviour.gd"
## Act-3 behaviour module "v2_bhv": native port of engine/src/scenes/act3/verse2_r5.js (act3.verse2, round 5) from 94.204 to 107.15
## (engine/checkpoints/native_verse2_world.md). drop_bhv returns from 94.204 on; whatever this module does not write falls back to the
## oracle export (bakeoff/drop_oracle/world_v2a / world_v2b tracks.json).
##   ROOM 2 (t < 101.0): cameras C1 climb / C2 cypress firefly cutaway / C3 terrace -> because gate / C4 ladybug close-up; the lift
##     (liftRise5 + sink), its stomp plate + edges, the gear housing (cog turns with the lift, checker skin flicker, glitch rings on each
##     jerk), Jade's paint capsule on the terrace, the flowers growing from CUE.v2, the because-gate letters + crumbs, P.burst.
##   ROOM B (t >= 101.0): cameras F front-on / B1 reveal / B2 acting / FP Jade's eye rig / K the k08b frame + pan; amp lens, plate held +
##     edges, the curtain (Field), the socket ring, the tripod (pick-up, the viewmodel carry, the plant + Tripod.set splay), the tripod and
##     receiver-2 crystals (lit / spin / receiver pulse), the stroke bridge (yiBridge: placement, setProgress(bridgeAt), setColour), P.sparks.
##   S.cam (+ target / focus / look) and S.glob (look_k8 via look_glob; FP: bloom .12, no streak) per shot; the k08b sunbeam (r5 beam) +
##   hidden in first person; D.s101 hidden (already hidden in the export tracks).
## Engine-figure-coupled values (Room 2 C4 ladybug, the FP eye = the voxel Jade's head joint, the C2 firefly height) and the hero tracks
## come from the engine dump bakeoff/drop_oracle/world_v2a/hero_tracks.json (tools/dump_v2.mjs, 120 Hz, linear between samples).
## FX unit (v2_fx_bhv.gd): beams, glow sprites, bugs, caps, crosshair. CAST: heroes.
const M4 = preload("res://addons/playthru/world/m4.gd")
const Cue = preload("res://addons/playthru/behaviour/cue.gd")
const Cam = preload("res://addons/playthru/behaviour/three_cam.gd")
const Burst = preload("res://addons/playthru/behaviour/burst.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const Glob = preload("res://builders/act3/look_glob.gd")
const R2W = preload("res://builders/act3/room2_w.gd")
const RBW = preload("res://builders/act3/roomb_w.gd")
const RoomA = preload("res://builders/act3/rooma_w.gd")

const V2_T0 := 94.204
const T_B := 101.0
const V2_T1 := 107.22   # (st)
const HERO_TRACKS := "res://../drop_oracle/world_v2a/hero_tracks.json"
# talos_plan.js R2 / R2_5
const R2 := {"TOP": 10.0, "TER": {"x0": 652.0, "x1": 905.0, "z0": 300.0, "z1": 422.0, "y": 44.0}, "LANE": {"jade": 348.0, "charlie": 392.0, "max": 312.0},
	"LIFT": [624.0, 314.0], "LIFT_UP": 56.0, "CH": {"throw": 94.97, "hatDown": 95.06, "on": 95.16, "boing": 95.255, "land": 95.6, "caught": 95.8},
	"RK": {"stomp": 95.831, "off": 96.613}, "GATE_X": 862.0, "GZ": 348.0, "BC": {"test": [100.2, 100.62], "step": 100.66, "ready": 99.3}}
const R2_5 := {"HOUSING": [668.0, 44.0, 329.0], "HOUSING_W": 22.0, "LIFT5": {"t0": 95.9, "stall": 96.18, "free": 96.26, "top": 96.36},
	"POKE": {"reach": 96.02, "hit": 96.2, "done": 96.34}, "BEETLE": {"out": 96.26, "gone": 97.2}, "DUCK": {"t0": 100.72, "t1": 101.0}, "SHOT4": 100.735}
# talos_plan.js RB5 + verse2_r5.js
const TB := {"amp": 101.36, "plate": 103.45, "plant": 104.7, "pull": 105.2, "hatDrop": 105.52, "off": 105.618, "tip": 105.68, "fp": [103.581, 104.803], "point": [102.78, 103.06], "nod": 102.8, "snap": [104.35, 104.45]}
const MOTH := [104.9, 105.3]
const CAMB := {"reveal": [[970.0, 44.0, 652.0], [1040.0, 16.0, 430.0]], "act": [[846.0, 44.0, 588.0], [962.0, 28.0, 498.0]], "k08b": [[992.0, 58.0, 637.0], [1010.0, 24.0, 325.0]]}
const FRONT_B := 101.955
const SHOT_B := [101.0, 102.768, 103.581, 104.803, 107.2]
const FP_YAW := 24.0 * PI / 180.0
const FP_PITCH := -34.0 * PI / 180.0
const PLANT_ROT := 1.0
const KEY_B := {"keyAz": 34.0, "keyElev": 18.0}
const SUN_AZ_B := 0.0

var HT = null
var hs := 1.377732539999074          # PB.hs (heroH(jade) / 52): data/room2/letters.json
var burst: Burst
var sparks: Burst
var p2 := {}; var pb := {}           # pivots (rest world, parent, L)
var objs2 := {}; var objsB := {}     # id -> {pivot, local}
var flowers := []; var fcols := []
var BR := []                         # bridgeAt samples from 104.0 at 1/240
var gctx := {"fps": 30.0}
var R5C := {}                        # data/v2/r5cull.json: the r5 column-cull list per effective keep set (tools/v2_r5cull.py)
var use_glob := true
var ctx_has_beam := false
var s101 := ""                       # D.s101 native id (compose dressing), hidden every verse-2 frame
var other_ids := []                  # half-2 props the verse never shows (R.begin / PB.begin hide them): Room A
var tPick := 103.16; var tPlant := 104.7; var tLit := 104.733; var stompT := 95.831; var tTake := 96.37; var hopTouch := 96.613; var vaultTouch := 94.889
var treeC := [0.0, 0.0, 0.0]; var treeR := 10.0; var treeBox := [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
var yi_y0 := 0.0; var yi_x0 := 980.0

func setup(c: Dictionary) -> void:
	super.setup(c)
	use_glob = str(c.get("drop_glob", "native")) != "oracle"
	burst = Burst.new(260, C3.hex("#e8dcc6")); sparks = Burst.new(120, C3.hex("#ffffff"))
	var L := R2W.letters_data(); hs = float(L["hs"])
	p2 = _piv(R2W.pivots()); pb = _piv(RBW.pivots())
	objs2 = {}; objsB = {}; other_ids = []
	for id in c.get("objs", {}).keys():
		var sid := str(id); var O: Dictionary = c["objs"][sid]
		if sid.begins_with("room2_"): objs2[sid] = _local_of(sid, O, p2, R2W)
		elif sid.begins_with("roomb_"): objsB[sid] = _local_of(sid, O, pb, RBW)
		elif sid.begins_with("rooma_"): other_ids.append(sid)
		if sid.begins_with("compose_") and sid.contains("s101"): s101 = sid
	var rp := ProjectSettings.globalize_path("res://data/v2/r5cull.json")
	if FileAccess.file_exists(rp): R5C = JSON.parse_string(FileAccess.get_file_as_string(rp))
	flowers = R2W.flower_items()
	fcols = [R2W.flower_cols(flowers, true), R2W.flower_cols(flowers, false)]
	ctx_has_beam = c.get("objs", {}).has("k8beam")
	var hp := ProjectSettings.globalize_path(HERO_TRACKS).simplify_path()
	if FileAccess.file_exists(hp):
		HT = JSON.parse_string(FileAccess.get_file_as_string(hp))
		var A: Dictionary = HT["room2"]; var Bb: Dictionary = HT["roomB"]
		stompT = float(A["stompT"]); tTake = float(A["tTake"]); hopTouch = float(A["hopOffTouch"]); vaultTouch = float(A["vaultTouch"])
		treeC = A["treeC"]; treeR = float(A["treeR"]); treeBox = A["treeBox"]
		tPick = float(Bb["tPick"]); tPlant = float(Bb["tPlant"]); tLit = float(Bb["tLit"])
	else: push_error("[v2_bhv] no engine dump %s: hero tracks / figure points missing" % hp)
	# the yiBridge build y (props.js: A.top - heightWorld + 1.5) from the builder record
	for id in c.get("objs", {}).keys():
		if str(id) == "v2yi": var m: Array = c["objs"][id]["matrix"]; yi_x0 = m[12]; yi_y0 = m[13]
	# bridgeAt: the integrated progress from 104.0 (dt 1/240): up 2/s while lit, held during a stall, down .5/s otherwise
	BR = []; var p := 0.0; var tt := 104.0
	while tt < 107.3:
		if lit_at(tt): p = minf(1.0, p + 2.0 * (1.0 / 240.0))
		elif stall(tt): pass
		else: p = maxf(0.0, p - 0.5 * (1.0 / 240.0))
		BR.append(p); tt += 1.0 / 240.0

func covers() -> Array: return objs2.keys() + objsB.keys() + ["v2yi", "burst_burst", "burst_sparks", "k8beam"]

static func _piv(P: Dictionary) -> Dictionary:
	for n in P:
		var par: String = P[n]["parent"]
		P[n]["L"] = M4.mul(RoomA._inv_rigid(P[par]["w"]), P[n]["w"]) if par != "" else P[n]["w"]
	return P

static func _local_of(sid: String, O: Dictionary, P: Dictionary, Wm) -> Dictionary:
	return {"pivot": "world", "local": O["matrix"]}

## pivot world at t from posed locals Lp (else the rest locals)
static func _pw(P: Dictionary, n: String, Lp: Dictionary) -> Array:
	var m: Array = Lp[n] if Lp.has(n) else P[n]["L"]
	var par: String = P[n]["parent"]
	return m if par == "" else M4.mul(_pw(P, par, Lp), m)

# ------------------------------------------------------------------ engine dump (120 Hz)
func _fi(t: float) -> Array:
	var f := (t - float(HT["from"])) * float(HT["hz"]); var n: int = HT["t"].size()
	f = clampf(f, 0.0, n - 1.0); var i0 := int(floor(f)); return [i0, mini(i0 + 1, n - 1), f - i0]
func hero(n: String, t: float) -> Array:
	if HT == null: return [0.0, 0.0, 0.0, 0.0, 0.0]
	var fi := _fi(t); var A: Array = HT["heroes"][n]; var a: Array = A[fi[0]]; var b: Array = A[fi[1]]; var w: float = fi[2]
	if HT["room"][fi[0]] != HT["room"][fi[1]]: return (b if t >= T_B - 1e-6 else a).duplicate()   # no blend across the room cut (different plans)
	var dh := fposmod(float(b[3]) - float(a[3]) + PI, TAU) - PI
	return [lerpf(a[0], b[0], w), lerpf(a[1], b[1], w), lerpf(a[2], b[2], w), float(a[3]) + dh * w, a[4]]
func fig_pt(who: String, key: String, t: float) -> Array:   # engine voxel figure point (head / hR / hL), linear
	var fi := _fi(t); var a = HT["fig"][fi[0]][who][key]; var b = HT["fig"][fi[1]][who][key]
	if a == null or b == null: return a if a != null else [0.0, 0.0, 0.0]
	return _lerp3(a, b, fi[2])
func s_pos(key: String, t: float, any_vis: bool = false) -> Array:   # room-state object position (matrix translation) from the dump, linear; [] if invisible (any_vis: the stale position too)
	var fi := _fi(t); var a = HT["s"][fi[0]].get(key, null); var b = HT["s"][fi[1]].get(key, null)
	if a == null or (not int(a["v"]) and not any_vis): return []
	var pa := [a["m"][12], a["m"][13], a["m"][14]]
	if b == null or (not int(b["v"]) and not any_vis): return pa
	if int(a["v"]) != int(b["v"]): return pa if fi[2] < 0.5 else [b["m"][12], b["m"][13], b["m"][14]]   # (a jump: no blend across a visibility change)
	return _lerp3(pa, [b["m"][12], b["m"][13], b["m"][14]], fi[2])

# ------------------------------------------------------------------ small maths
static func _lerp3(a: Array, b: Array, u: float) -> Array: return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]
static func _add3(a: Array, b: Array) -> Array: return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
static func _sub3(a: Array, b: Array) -> Array: return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
static func _sc3(a: Array, k: float) -> Array: return [a[0] * k, a[1] * k, a[2] * k]
static func _nrm3(a: Array) -> Array:
	var l := sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]); return a if l == 0.0 else [a[0] / l, a[1] / l, a[2] / l]
static func _dist3(a: Array, b: Array) -> float: return Vector3(a[0] - b[0], a[1] - b[1], a[2] - b[2]).length()
static func smooth01(x: float) -> float: x = Cue.clamp01(x); return x * x * (3.0 - 2.0 * x)

# ------------------------------------------------------------------ talos_plan.js pure functions
static func lift_rise5(t: float) -> float:
	var L: Dictionary = R2_5["LIFT5"]
	if t < L.t0: return 0.0
	if t < L.stall:
		var u: float = (t - L.t0) / (L.stall - L.t0); var k := mini(2, int(floor(u * 3.0))); var f := Cue.clamp01((u * 3.0 - k) / 0.55)
		return 0.4 * (k / 3.0 + f * f * (3.0 - 2.0 * f) / 3.0)
	if t < L.free: return 0.4 + 0.012 * sin((t - L.stall) * 90.0) * (1.0 - 0.5 * Cue.clamp01((t - L.stall) / 0.2))
	return 0.4 + 0.6 * smooth01((t - L.free) / (L.top - L.free))
static func lift_y(t: float) -> float:
	var down := smooth01((t - R2["RK"]["off"] - 0.05) / 0.5)
	return (R2["LIFT_UP"] - R2["TOP"]) * lift_rise5(t) * (1.0 - down)
func plate_held(t: float) -> bool:
	if t >= TB.hatDrop + 0.06: return true
	var s := hero("charlie", t); return Vector2(s[0] - RBW.PLATE[0], s[2] - RBW.PLATE[1]).length() < 7.0
func open_at(t: float) -> float:
	var k := 0.0
	for i in 6: k += 1.0 if plate_held(t - i * 0.02) else 0.0
	return k / 6.0
static func stall(t: float) -> bool:
	for tb in MOTH:
		if t >= tb and t < tb + 0.2: return true
	return false
func lit_at(t: float) -> bool: return t >= tPlant + 0.03 and open_at(t) > 0.5 and not stall(t)
func bridge_at(t: float) -> float:
	if t < 104.0 or BR.is_empty(): return 0.0
	return BR[mini(BR.size() - 1, int(floor((t - 104.0) / (1.0 / 240.0))))]

# ================================================================================== update
func update(t: float, S) -> void:
	if t < V2_T0 - 1e-6 or t >= V2_T1: return   # (st) the verse ends with the K shot's s2 (107.2); st_bhv takes the stage from 109.6
	for k in other_ids: S.set_visible(k, false)   # R.begin(): the talos_r4 root's children (Room A) hidden; each room shows its own
	if s101 != "": S.set_visible(s101, false)
	var c: Dictionary
	if t < T_B - 1e-6:
		_hide(S, objsB.keys() + ["v2yi"]); room2(t, S); c = camera2(t)
	else:
		_hide(S, objs2.keys()); c = cameraB(t)
		roomB(t, S, c)
	var d := Cam.aim(c["pos"], c["tgt"], c["fov"])
	var look: Dictionary
	if t < T_B - 1e-6:
		var dof = c.get("dof", null)
		look = {"rays": 0.3, "dofAmount": dof if dof != null else 0.2, "r5": {"dof": dof if dof != null else 0.45, "focus": c["focus"], "beam": 0.0}}
	elif c.get("fp", false):
		look = {"rays": 0.12, "bloom": 0.35, "bloomThr": 2.4, "dofAmount": 0.04, "k8SunAz": SUN_AZ_B, "r5": {"dof": 0.0, "beam": 0.0, "rim": 0.0, "columns": {"keep": ["M1"]}, "keyAz": KEY_B.keyAz, "keyElev": KEY_B.keyElev}}
	else:
		var r5 := {"keyAz": KEY_B.keyAz, "keyElev": KEY_B.keyElev}; r5.merge(c.get("r5", {}), true)
		look = {"rays": 0.3, "dofAmount": c.get("dof", 0.18) if c.get("dof", null) != null else 0.18, "k8SunAz": SUN_AZ_B, "r5": r5}
	S.cam = {"p": d["p"], "q": d["q"], "fov": d["fov"], "near": d["near"], "far": d["far"], "focus": c["focus"], "look": look, "target": c["tgt"]}
	_sunbeam(S, S.cam, c.get("fp", false))
	if use_glob:
		gctx["target"] = c["tgt"]; gctx["shadowExtent"] = 450.0 if t < T_B - 1e-6 else 520.0
		var keep = look["r5"].get("columns", {}).get("keep", null)   # the shot's columns override the range's (look_k8 R5_RANGES)
		if keep == null: keep = ["A4", "C101", "M2"] if t < T_B - 1e-6 else ["M1", "M2", "C101"]
		var kk := ",".join(PackedStringArray(keep))
		if R5C.has(kk): gctx["r5"] = R5C[kk]
		else: gctx.erase("r5")
		S.glob = Glob.glob(t, S.cam, c["focus"], gctx)
		if c.get("fp", false) and S.glob.has("k8"):   # verse2_r5 render(): first person: LookPass P.bloom .12 for the frame
			var pe: Dictionary = S.glob["k8"]["params"]; pe["bloom"] = maxf(float(S.glob["params"]["bloom"]), 0.12)
			S.glob["bloom"]["s"] = pe["bloom"]   # (the uStreak = 0 there is overwritten by LookPass.begin inside the chain: the engine draws the streak; export glob k8.look.uStreak 0.1)

func _hide(S, ids: Array) -> void:
	for k in ids: S.set_visible(k, false)

# ================================================================================== ROOM 2
func room2(t: float, S) -> void:
	var TY: float = R2["TER"]["y"]; var top: float = R2["TOP"]; var GX: float = R2["GATE_X"]; var GZ: float = R2["GZ"]
	for k in objs2.keys(): S.set_visible(k, true)
	for k in ["room2_hs_skin", "room2_hs_ring0", "room2_hs_ring1"]: S.set_visible(k, false)
	# the lift
	var ly := lift_y(t)
	var Lp := {"lift": M4.translation(R2["LIFT"][0], top + ly, R2["LIFT"][1])}
	var lw := _pw(p2, "lift", Lp)
	for k in objs2.keys():
		if str(k).begins_with("room2_lift_"): S.set_matrix(k, M4.mul(lw, M4.mul(RoomA._inv_rigid(p2["lift"]["w"]), ctx["objs"][k]["matrix"])))
	var pressed := t >= stompT and t < tTake
	S.set_matrix("room2_lift_plate", M4.mul(lw, M4.translation(0.0, 0.3 if pressed else 0.8, 0.0)))
	for k in 4: S.set_mat("room2_lift_edge%d" % k, {"color": _sc3(C3.hex("#ffe7a8"), 3.0) if pressed else C3.hex("#5a5048")})
	# the gear housing: cog turns with the lift, checker skin while the beetle is in it, glitch rings on each jerk
	var hw: Array = p2["housing"]["w"]
	S.set_matrix("room2_hs_cog", M4.mul(_pw(p2, "cog", {"cog": M4.mul(p2["cog"]["L"], M4.rot_y(ly * 0.3))}), M4.identity()))
	var L5: Dictionary = R2_5["LIFT5"]
	var gs := 0
	if t >= L5.t0 + 0.02 and t < L5.free:
		var f := int(floor(t * 18.0)); gs = 1 if f % 3 == 0 else (1 if f % 7 == 0 else 0)
	S.set_visible("room2_hs_skin", gs > 0)
	var jerks := [L5.t0, L5.t0 + (L5.stall - L5.t0) / 3.0, L5.t0 + 2.0 * (L5.stall - L5.t0) / 3.0, L5.stall + 0.1]
	var w: float = R2_5["HOUSING_W"]
	for r in 2:
		var id := "room2_hs_ring%d" % r
		for tj in jerks:
			var age: float = t - tj - r * 0.09
			if age < 0.0 or age > 0.42: continue
			var u := age / 0.42; var sc := w * (0.5 + 2.2 * u)
			S.set_visible(id, true); S.set_matrix(id, M4.mul(hw, M4.compose(0.0, w * 0.35, 0.0, M4.quat_from_euler(-PI / 2, 0.0, 0.0), sc, sc, sc)))
			S.set_mat(id, {"opacity": (1.0 - u) * (1.0 - u)}); break
	# Jade's paint capsule along her lane on the terrace (lp reset each frame: edge 30, no capsule)
	var js := hero("jade", t); var jx := minf(GX + 40.0, js[0])
	if jx > R2["TER"]["x0"]: S.set_mat("room2_terrace", {"uCapA": [R2["TER"]["x0"], TY, R2["LANE"]["jade"], 22.0], "uCapB": [jx + 8.0, TY, R2["LANE"]["jade"]], "uLSW": 16.0})
	else: S.set_mat("room2_terrace", {"uCapA": [0.0, 0.0, 0.0, -1.0], "uCapB": [0.0, 0.0, 0.0], "uLSW": 30.0})
	# the flowers grow from CUE.v2 (FlowerField.update)
	var fx := R2W.flower_xf(flowers, t)
	# paintlog.js ledger: Jade's path of colour through the flowers (capsule along PATH_V2 behind jadeV2X(t), edge 18)
	var px := minf(890.0, jade_v2x(t)); var fpaint := {"uCapA": [578.0, 10.0, 348.0, 24.0], "uCapB": [px + 10.0, 10.0, 348.0], "uLSW": 18.0}
	S.set_mat("room2_flower_stems", fpaint.duplicate()); S.set_mat("room2_flower_heads", fpaint.duplicate())
	S.set_inst("room2_flower_stems", {"n": fx[0].size() / 16, "m": fx[0], "c": fcols[0]}); S.set_inst("room2_flower_heads", {"n": fx[1].size() / 16, "m": fx[1], "c": fcols[1]})
	# P.burst (vault, stomp, hop-off, Charlie's landing, the poke)
	var ev := [{"t0": vaultTouch, "x": 674.0, "y": TY, "z": R2["LANE"]["jade"], "n": 10, "speed": 40.0, "up": 18.0, "g": 150.0, "dur": 0.5, "seed": 11, "size": 1.3, "tag": "vault"},
		{"t0": stompT, "x": R2["LIFT"][0], "y": top + 1.0, "z": R2["LIFT"][1], "n": 22, "speed": 70.0, "up": 25.0, "g": 180.0, "dur": 0.6, "seed": 12, "size": 1.8, "tag": "stomp"},
		{"t0": hopTouch, "x": 672.0, "y": TY, "z": R2["LANE"]["max"], "n": 16, "speed": 55.0, "up": 20.0, "g": 180.0, "dur": 0.6, "seed": 13, "size": 1.6, "tag": "hop"},
		{"t0": R2["CH"]["land"], "x": 680.0, "y": TY, "z": R2["LANE"]["charlie"], "n": 10, "speed": 40.0, "up": 18.0, "g": 150.0, "dur": 0.5, "seed": 14, "size": 1.3, "tag": "land"},
		{"t0": R2_5["POKE"]["hit"], "x": R2_5["HOUSING"][0], "y": R2_5["HOUSING"][1] + 8.0, "z": R2_5["HOUSING"][2], "n": 12, "speed": 40.0, "up": 22.0, "g": 160.0, "dur": 0.5, "seed": 15, "size": 1.2, "colors": ["#4a4a50", "#b028c8", "#9a9aa2"], "tag": "poke"}]
	_inst(S, "burst_burst", burst.run(t, ev), ev, C3.hex("#e8dcc6"), 0.0)
	S.set_visible("burst_sparks", false)

## makeRoom2 cameras (cuts on beats 230 / 234 / 240) -> {pos, tgt, fov, focus, dof}
func camera2(t: float) -> Dictionary:
	var TY: float = R2["TER"]["y"]; var GX: float = R2["GATE_X"]; var GZ: float = R2["GZ"]
	if t < 96.659:
		var k := Cue.smooth(94.204, 96.659, t)
		return {"pos": [580.0 + 50.0 * k, 68.0, 470.0], "tgt": [652.0 + 30.0 * k, 44.0, 340.0], "focus": [646.0 + 30.0 * k, 44.0, 340.0], "fov": 50.0, "dof": null}
	if t < 98.292:
		var k := Cue.smooth(96.659, 98.292, t)
		var ff := s_pos("ff", t, true) if HT != null else []   # (the engine reads the firefly position even before FFw: its stale value)
		var fy: float = firefly_y(t) if t >= 96.7 - 1e-9 else (ff[1] if not ff.is_empty() and float(ff[1]) != 0.0 else float(treeC[1]))   # from FFw[0] the firefly is placed before the camera reads it   # (JS: position.y || treeC.y)
		return {"pos": [treeC[0] + 50.0 - 8.0 * k, fy + 14.0, treeC[2] + 120.0 - 10.0 * k], "tgt": [treeC[0], fy + 4.0, treeC[2]], "fov": 36.0, "focus": [treeC[0], fy, treeC[2] + treeR], "dof": null}
	if t < R2_5["SHOT4"]:
		var k := Cue.smooth(98.292, 100.4, t)
		return {"pos": [640.0 + 70.0 * k, 100.0 - 26.0 * k, 452.0 - 30.0 * k], "tgt": [GX - 10.0, TY + 50.0 - 16.0 * k, GZ + 6.0], "focus": [GX - 40.0, TY + 20.0, GZ], "fov": 48.0 - 4.0 * k, "dof": null}
	# C4: the ladybug close-up, rigid on Charlie's head frame (the ladybug = the engine figure's cap crown: dump)
	var lb := s_pos("lb", t); var s := hero("charlie", t); var fw := [cos(s[3]), 0.0, sin(s[3])]; var rt := [-sin(s[3]), 0.0, cos(s[3])]
	if lb.is_empty(): lb = [s[0], s[1] + 60.0, s[2]]
	return {"pos": _add3(_add3(_add3(lb, _sc3(fw, -24.0)), _sc3(rt, 12.0)), [0.0, 14.0, 0.0]), "tgt": _add3(_add3(lb, [0.0, 1.0, 0.0]), _sc3(fw, 6.0)), "fov": 30.0, "focus": lb, "dof": 0.5}

## the firefly's height on the cypress (makeRoom2: FFw 96.7-98.25)
func firefly_y(t: float) -> float:
	var u := (t - 96.7) / (98.25 - 96.7)
	return treeBox[0][1] + (0.35 + 0.2 * u) * (treeBox[1][1] - treeBox[0][1])

## paintlog.js jadeV2X(t): Jade's x on mesa A in verse 2 (the colour path)
static func jade_v2x(t: float) -> float:
	if t < 94.42: return 588.0 + (600.0 - 588.0) * Cue.clamp01((t - 94.204) / (94.42 - 94.204))
	if t < 94.889: return 600.0 + (662.0 - 600.0) * ((t - 94.42) / (94.889 - 94.42))
	if t < 99.2: return 662.0 + (890.0 - 662.0) * ((t - 94.889) / (99.2 - 94.889))
	return 890.0 + 40.0 * minf(1.0, (t - 99.2) / 0.7)

# ================================================================================== ROOM B
func roomB(t: float, S, cam: Dictionary) -> void:
	var top := RBW.TOP; var fp: bool = cam.get("fp", false)
	for k in objsB.keys(): S.set_visible(k, true)
	for k in ["roomb_tp_pulse", "roomb_recv_pulse"]: S.set_visible(k, false)
	var ampOn := t >= TB.amp + 0.04; var open := open_at(t); var lit := lit_at(t); var held := plate_held(t)
	S.set_mat("roomb_amp_lensglass", {"color": _sc3(C3.hex("#ff5fd2"), 3.0 if ampOn else 0.25)})
	var fo := Cue.smooth(0.2, 0.8, open)
	S.set_visible("roomb_curtain_field", fo < 0.999); S.set_mat("roomb_curtain_field", {"uT": t, "uOpen": fo, "uFlash": 0.0 if lit else 0.2 * Cue.pulse(t, [TB.plate], 0.2)})
	S.set_matrix("roomb_plate_slab", M4.mul(pb["plate"]["w"], M4.translation(0.0, 0.6 if held else 1.5, 0.0)))
	for k in 4: S.set_mat("roomb_plate_edge%d" % k, {"color": _sc3(C3.hex("#ffe7a8"), 3.0) if held else C3.hex("#5a5048")})
	S.set_mat("roomb_socket_ring", {"opacity": (0.5 + 0.4 * pow(sin(t * 8.0), 2)) if t < tPlant else 0.25})
	# the tripod (tripodAt): its group matrix + the legs / feet of Tripod.set(splay)
	var T := tripod_at(t)
	var tw: Array = T["w"]
	var ts := RBW.tripod_set(T["splay"], 0.0)
	for k in 3:
		S.set_matrix("roomb_tp_leg%d" % k, M4.mul(tw, ts["legs"][k])); S.set_matrix("roomb_tp_foot%d" % k, M4.mul(tw, ts["feet"][k]))
	for k in ["roomb_tp_hub", "roomb_tp_cup", "roomb_tp_ring"]: S.set_matrix(k, M4.mul(tw, ctx["objs"][k]["matrix"]))
	# crystals: the tripod crystal lit once planted (amp on; 0 in first person), receiver 2 lit / stalled, its pulse ring
	var cwm := M4.mul(tw, pb["tripod_crystal"]["L"])
	var ck := (0.0 if fp else 0.7) if ampOn and t >= tPlant else 0.0
	S.set_matrix("roomb_tp_gem", M4.mul(M4.mul(cwm, M4.rot_y(t * 1.6 * ck)), M4.scaling(1.0, 1.15, 1.0)))
	S.set_mat("roomb_tp_gem", {"emissive": _sc3(C3.hex("#ff5fd2"), 3.5 * ck * 0.12)})
	var rk := 1.0 if lit else (0.3 if t >= tLit and stall(t) else 0.0)
	var rcw := _pw(pb, "recv_crystal", {})
	S.set_matrix("roomb_recv_gem", M4.mul(M4.mul(rcw, M4.rot_y(t * 1.6 * rk)), M4.scaling(1.0, 1.35, 1.0)))
	S.set_mat("roomb_recv_gem", {"emissive": _sc3(C3.hex("#ff5fd2"), 3.5 * rk)})
	var rc := [rcw[12], rcw[13], rcw[14]]
	var toSock := _nrm3([RBW.SOCKET[0] - RBW.RECV[0], 0.0, RBW.SOCKET[1] - RBW.RECV[1]])
	var rp := _ring(rc, toSock, t - tLit, 0.7, 4.6 * 1.6)
	if not rp.is_empty(): S.set_visible("roomb_recv_pulse", true); S.set_matrix("roomb_recv_pulse", rp["m"]); S.set_mat("roomb_recv_pulse", {"opacity": rp["o"]})
	# the stroke bridge: moved over the chasm for this room, draws with bridgeAt, colours from 105.85
	S.set_visible("v2yi", true)
	S.set_matrix("v2yi", M4.mul(M4.translation(yi_x0, yi_y0 + RBW.BRIDGE.dy, RBW.BRIDGE.z), M4.mul(M4.rot_z(RBW.BRIDGE.tilt), M4.scaling(1.0, 1.0, RBW.BRIDGE.sz))))
	S.set_mat("v2yi", {"u_ink_prog": bridge_at(t), "u_ink_col": Cue.clamp01((t - 105.85) / 0.9) * 1.05})
	# P.sparks: moth bonks (at the moth's position now), the amp's splash on the stack, the plant, the plate
	var mp := moth_pos(t, T["crys"])
	var sh: Array = HT["roomB"]["stackHit"] if HT != null else [1035.0, 33.0, 408.0]
	var sp := []
	for i in MOTH.size(): sp.append({"t0": MOTH[i], "x": mp[0], "y": mp[1] + 3.0, "z": mp[2], "n": 14, "speed": 35.0, "up": 20.0, "g": 60.0, "dur": 0.4, "seed": 600 + i, "colors": ["#ff5fd2", "#ffffff", "#8a6bff"], "tag": "moth"})
	sp.append({"t0": TB.amp + 0.1, "x": sh[0], "y": sh[1], "z": sh[2], "n": 24, "speed": 60.0, "up": 20.0, "g": 120.0, "dur": 0.6, "seed": 619, "colors": ["#ff5fd2", "#ffffff"], "tag": "stack"})
	sp.append({"t0": tPlant, "x": RBW.SOCKET[0], "y": top + 2.0, "z": RBW.SOCKET[1], "n": 22, "speed": 50.0, "up": 22.0, "g": 160.0, "dur": 0.5, "seed": 620, "colors": ["#e8dcc6", "#cfc0a4", "#ffffff"], "tag": "plant"})
	sp.append({"t0": TB.plate, "x": RBW.PLATE[0], "y": top + 2.0, "z": RBW.PLATE[1], "n": 12, "speed": 40.0, "up": 16.0, "g": 120.0, "dur": 0.45, "seed": 621, "colors": ["#ffd27a", "#ffffff"], "tag": "plate"})
	_inst(S, "burst_sparks", sparks.run(t, sp), sp, [1.0, 1.0, 1.0], 2.5)
	S.set_visible("burst_burst", false)

## tripodAt(t) -> {w (group world matrix), splay, crys (crystal centre)}; the carry follows the ENGINE Jade's head (dump)
func tripod_at(t: float) -> Dictionary:
	var top := RBW.TOP; var pos: Array; var ry: float; var splay: float
	if t < tPick:
		pos = [RBW.TRIPOD0[0], top, RBW.TRIPOD0[1]]; ry = 0.4; splay = 0.35
	else:
		var s := hero("jade", t); var yw: float = s[3] + FP_YAW; var fw := [cos(yw), 0.0, sin(yw)]
		if HT != null and t < tPlant:   # the carry: the ENGINE pose (tripodAt reads the voxel Jade's head after her first apply, before the hand IK re-poses her: not in the dump)
			var D := tp_dump(t); var a0 := Cue.smooth(tPick, tPick + 0.25, t); var un0 := Cue.smooth(tPlant, tPlant + 0.16, t)
			var sp0 := 0.35 * (1.0 - a0) + 0.12 * a0 * (1.0 - un0) + un0
			var w0 := M4.mul(M4.translation(D[0], D[1], D[2]), M4.rot_y(D[3])); var cw0 := M4.mul(w0, pb["tripod_crystal"]["L"])
			return {"w": w0, "splay": sp0, "crys": [cw0[12], cw0[13], cw0[14]]}
		var eye := _add3(fig_pt("jade", "head", t), [0.0, 10.0, 0.0]); var rt := [-sin(yw), 0.0, cos(yw)]
		var heldp := _add3(_add3(_add3(eye, _sc3(fw, 21.0)), _sc3(rt, 13.0)), [0.0, -9.0 - (RBW.TRIPOD_H + 6.3), 0.0])
		var a := Cue.smooth(tPick, tPick + 0.25, t); var b := Cue.smooth(tPlant - 0.2, tPlant, t)
		var p0 := [RBW.TRIPOD0[0], top, RBW.TRIPOD0[1]]; var p2_ := [RBW.SOCKET[0], top + 4.0 * (1.0 - Cue.smooth(tPlant - 0.03, tPlant + 0.02, t)), RBW.SOCKET[1]]
		pos = _lerp3(_lerp3(p0, heldp, a), p2_, b); ry = (-yw) * (1.0 - b) + PLANT_ROT * b + 0.4 * (1.0 - a)
		var un := Cue.smooth(tPlant, tPlant + 0.16, t); splay = 0.35 * (1.0 - a) + 0.12 * a * (1.0 - un) + un
	var w := M4.mul(M4.translation(pos[0], pos[1], pos[2]), M4.rot_y(ry))
	var cw := M4.mul(w, pb["tripod_crystal"]["L"])
	return {"w": w, "splay": splay, "crys": [cw[12], cw[13], cw[14]]}

## the engine tripod group pose from the dump (s.tp matrix): [x, y, z, yaw], linear (yaw shortest arc)
func tp_dump(t: float) -> Array:
	var fi := _fi(t); var a = HT["s"][fi[0]].get("tp", null); var b = HT["s"][fi[1]].get("tp", null)
	if a == null: a = b
	if b == null: b = a
	var ma: Array = a["m"]; var mb: Array = b["m"]; var ya := atan2(float(ma[8]), float(ma[0])); var yb := atan2(float(mb[8]), float(mb[0]))
	var w: float = fi[2]; var dy := fposmod(yb - ya + PI, TAU) - PI
	return [lerpf(ma[12], mb[12], w), lerpf(ma[13], mb[13], w), lerpf(ma[14], mb[14], w), ya + dy * w]

## the moth (104.55-106.0): drawn to the tripod -> receiver beam, two bonks (verse2_r5 frame); its position only (FX draws it)
func moth_pos(t: float, crys: Array) -> Array:
	if t < 104.55 or t >= 106.0:
		var d := s_pos("moth", clampf(t, 104.55, 105.99)) if HT != null else []
		return d if not d.is_empty() else crys
	var rcw := _pw(pb, "recv_crystal", {}); var b := [rcw[12], rcw[13], rcw[14]]
	var k := 0.42 + 0.06 * sin((t - 104.0) * 1.3); var on := _lerp3(crys, b, k)
	var off := [0.0, 9.0 * hs + 3.0 * sin(t * 7.0), 7.0 * hs + 4.0 * sin(t * 4.3)]
	for tb in MOTH:
		var s: float = t - tb
		if s > -0.18 and s < 0.0:
			var u := (s + 0.18) / 0.18; off = _sc3(off, 1.0 - 0.85 * u * u)
		elif s >= 0.0 and s < 0.4:
			var u := s / 0.4; off = _sc3([0.0, 9.0 * hs, 7.0 * hs], 0.15 + 1.1 * sin(PI * minf(1.0, u * 1.4)) + 0.2 * u); off[1] -= 6.0 * hs * sin(PI * u)
	var lv := Cue.smooth(105.55, 106.0, t); off = _add3(off, [-30.0 * lv, 40.0 * lv, 30.0 * lv])
	var p := _add3(on, off); p[1] -= 5.0 * hs
	return p

## makeRoomB cameraB(t) (+ eyeRig: the ENGINE Jade head joint from the dump) -> {pos, tgt, fov, focus, dof, r5, fp}
func cameraB(t: float) -> Dictionary:
	if t < Cue.snap(FRONT_B):
		var j := hero("jade", t); var fx := cos(j[3]); var fz := sin(j[3]); var k := Cue.smooth(101.0, FRONT_B, t)
		var face := [j[0], j[1] + 54.0, j[2]]
		return {"pos": [j[0] + fx * (96.0 - 8.0 * k) - fz * 14.0, j[1] + 52.0, j[2] + fz * (96.0 - 8.0 * k) + fx * 14.0], "tgt": [j[0], j[1] + 44.0, j[2]], "fov": 34.0, "focus": face, "dof": 0.12,
			"r5": {"dof": 0.2, "tilt": 0.0, "focus": face, "beam": 0.6, "columns": {"keep": ["M1"]}}}
	if t < SHOT_B[1]:
		var k := Cue.smooth(101.0, SHOT_B[1], t); var C: Array = CAMB["reveal"]
		return {"pos": [C[0][0] + 6.0 * k, C[0][1], C[0][2] - 14.0 * k], "tgt": C[1].duplicate(), "fov": 50.0, "focus": [1010.0, 20.0, 460.0], "dof": 0.2,
			"r5": {"dof": 0.18, "focus": [1010.0, 20.0, 460.0], "beam": 0.6, "columns": {"keep": ["M1"]}}}
	if t < SHOT_B[2]:
		var k := Cue.smooth(SHOT_B[1], SHOT_B[2], t); var C: Array = CAMB["act"]
		return {"pos": [C[0][0] + 4.0 * k, C[0][1], C[0][2] - 8.0 * k], "tgt": C[1].duplicate(), "fov": 44.0, "focus": [960.0, 30.0, 500.0], "dof": 0.2,
			"r5": {"dof": 0.35, "focus": [960.0, 30.0, 500.0], "beam": 0.6, "columns": {"keep": ["M1"]}}}
	if t < SHOT_B[3]:
		var e := eye_rig(t); e["fp"] = true; e["focus"] = e["tgt"]; return e
	var k := Cue.smooth(SHOT_B[3], 107.15, t); var pan := Cue.smooth(105.7, 107.1, t); var C: Array = CAMB["k08b"]
	var fo := [975.0 + 90.0 * pan, 30.0, 480.0 + 20.0 * pan]
	return {"pos": [C[0][0] + 40.0 * pan, C[0][1] - 3.0 * k + 12.0 * pan, C[0][2] + 36.0 * pan], "tgt": [C[1][0] + 100.0 * pan, C[1][1] - 22.0 * pan, C[1][2] + 110.0 * pan], "fov": 44.0,
		"focus": fo, "dof": null, "r5": {"dof": 0.4, "focus": fo, "beam": 0.85}}

func eye_rig(tt: float) -> Dictionary:
	var s := hero("jade", tt); var head := fig_pt("jade", "head", tt); var fw := [cos(s[3]), 0.0, sin(s[3])]
	var eye := _add3(_add3(head, _sc3(fw, 4.0)), [0.0, 10.0, 0.0])
	var u := tt - tPlant; eye[1] -= 7.0 * (0.0 if u < 0.0 else (u / 0.06 if u < 0.06 else exp(-(u - 0.06) / 0.12)))
	var yaw: float = s[3] + FP_YAW; var pit := FP_PITCH
	var look := _add3(eye, _sc3([cos(yaw) * cos(pit), sin(pit), sin(yaw) * cos(pit)], 60.0))
	look = _lerp3(look, [RBW.SOCKET[0] + 10.0, RBW.TOP + 12.0, RBW.SOCKET[1] - 4.0], 0.45 * Cue.smooth(tPlant - 0.1, tPlant + 0.05, tt))
	return {"pos": eye, "tgt": look, "fov": 80.0}

# ================================================================================== shared
func _inst(S, id: String, r: Dictionary, ev: Array, em: Array, ei: float) -> void:
	var tags := []
	for e in ev: tags.append(e.get("tag", ""))
	S.set_inst(id, {"n": r["n"], "m": r["m"], "c": r["c"], "e": r["e"], "tags": tags, "em": em, "ei": ei, "col": [1.0, 1.0, 1.0]})
	S.set_visible(id, r["n"] > 0)

## Crystal.pulse(age, axis, dur, size) ring: world matrix (lookAt +z -> axis) + opacity
func _ring(c: Array, axis: Array, age: float, dur: float, rsize: float) -> Dictionary:
	if age < 0.0 or age > dur: return {}
	var u := age / dur; var sc := rsize * (1.4 + 5.0 * u)
	var z := _nrm3(axis); var x := [z[2], 0.0, -z[0]]
	if x[0] * x[0] + x[2] * x[2] == 0.0: z = _nrm3([z[0], z[1], z[2] + 0.0001]); x = [z[2], 0.0, -z[0]]
	x = _nrm3(x); var y := [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]]
	return {"m": [x[0] * sc, x[1] * sc, x[2] * sc, 0.0, y[0] * sc, y[1] * sc, y[2] * sc, 0.0, z[0] * sc, z[1] * sc, z[2] * sc, 0.0, c[0], c[1], c[2], 1.0], "o": (1.0 - u) * (1.0 - u)}

## k08b.js beamAt (the r5 shot's beam): drop_bhv._sunbeam; hidden in first person (verse2_r5 scene.update)
func _sunbeam(S, c: Dictionary, fp: bool) -> void:
	if not ctx_has_beam: return
	var a := 0.0 if fp else float(c["look"].get("r5", {}).get("beam", 0.0))
	S.set_visible("k8beam", a > 0.0)
	if a <= 0.0: return
	var p: Array = c["p"]; var tg: Array = c["target"]
	var bf := _nrm3([tg[0] - p[0], 0.0, tg[2] - p[2]]); var br := _nrm3([-bf[2], 0.0, bf[0]])
	var d := Vector3(p[0] - tg[0], p[1] - tg[1], p[2] - tg[2]).length()
	var be := _add3(_add3(tg, _sc3(bf, 0.35 * d)), _sc3(br, -0.25 * d)); be[1] = tg[1] - 25.0
	var bs := _add3(_add3(be, _sc3(br, -1.6 * d)), _sc3(bf, 0.8 * d)); bs[1] = be[1] + 2.2 * d
	var L := Vector3(bs[0] - be[0], bs[1] - be[1], bs[2] - be[2]).length()
	var z := _nrm3(_sub3(be, bs)); var x := _nrm3([z[2], 0.0, -z[0]]); var y := [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]]
	var w := 0.16 * d
	S.set_matrix("k8beam", [x[0] * w, x[1] * w, x[2] * w, 0.0, y[0] * w, y[1] * w, y[2] * w, 0.0, z[0] * L, z[1] * L, z[2] * L, 0.0, bs[0], bs[1], bs[2], 1.0])
	S.set_mat("k8beam", {"uAmt": 0.9 * a})
