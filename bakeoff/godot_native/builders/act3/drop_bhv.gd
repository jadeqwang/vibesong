extends "res://addons/playthru/behaviour/behaviour.gd"
## Act-3 behaviour module "drop_bhv": native port of engine/src/scenes/act3/drop_r5.js frame() (act3.drop, Room A, round 5) from
## 86.385 (engine/checkpoints/native_drop_a1.md). The first-half modules (turn_bhv, fx_bhv, look_bhv) return early from 86.385;
## whatever this module does not write falls back to the oracle export (bakeoff/drop_oracle/world tracks.json), counted in [bhv].
## Ported so far (shot A1, 86.385-86.833):
##   - turnCarry (turn.js): the 4th click's road state for 1 s (the last causeway chunk rises, switch 4 hit -> on -> sinks; every
##     other turnProps child hidden: lips, switches 1-3, pings 0-2), Max's click beam hidden (r5: P.beam.visible = false)
##   - the particle meshes: drop_r5 re-runs P.burst / P.sparks with its own lists (they REPLACE turnCarry's: Burst.run rebuilds),
##     so the switch sparks never show; slash spray + pier dust etc. (closed form, PlaythruBurst)
##   - cameraA5 A1 (the reveal crane, holdClock, landing shakes) + A1F (the carved-slab push) -> S.cam
##   - sea uTime
## Not yet: Room A props state (slab rise, gate field, socket ring, receiver, plate, conduit, amp lens) = needs the rooma builder
## ids; the k8 / r5 look globals (look agent: look_glob.gd); heroes (engine voxel figures replayed from the export by default).
const M4 = preload("res://addons/playthru/world/m4.gd")
const Cue = preload("res://addons/playthru/behaviour/cue.gd")
const Cam = preload("res://addons/playthru/behaviour/three_cam.gd")
const Burst = preload("res://addons/playthru/behaviour/burst.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const B = preload("res://builders/act3/act3_bhv.gd")
const TurnB = preload("res://builders/act3/turn_bhv.gd")
const RoomA = preload("res://builders/act3/rooma_w.gd")

const T0 := 86.385                      # act3.drop t0 (= CUE.pairs[3], the 4th click)
## talos_plan.js RA5 (the Room A r5 layout) + drop_r5.js constants
const RA5 := {
	"AMP": [670.0, 18.0], "BASE": [812.0, 250.0], "BY": 10.0, "FOOT": [800.0, 72.0], "HINGE": [812.0, 252.0], "LAND": [806.0, 64.0], "LY": 10.0,
	"SOCKET": [750.0, 316.0], "PLATE": [784.0, 316.0], "GATE": [770.0, 362.0], "STELE": [830.0, -56.0],
	"STRUT": {"len": 42.0, "out": 30.0, "anchorY": 88.0}, "SLASH": [86.63, 86.87, 87.13], "RISE": 0.16, "PULSE": 86.45,
	"POP": 88.3, "LAND_T": 88.86, "RISE_R": 89.68, "SLAM": 92.86, "RUN": 92.02, "HEY": [92.56, 93.18, 93.58],
	"CAM": {"reveal": [[822.0, 60.0, -112.0], [770.0, 18.0, 300.0]], "reveal1": [[830.0, 104.0, -98.0], [776.0, -12.0, 212.0]], "reveal2": [[832.0, 112.0, -96.0], [776.0, -16.0, 210.0]]},
}
const FIX_STOP := [87.26, 87.83]         # common.js CUE.fixStop / funStop (holdClock)
const FUN_STOP := [90.375, 91.11]
const SHOT := [86.385, 88.052, 89.694, 91.335, 92.975, 94.204]
const CUT_FIX := 86.819
const DROP_V47 := "drift"
const SEA_Y := -2.0
var LEN := 0.0                           # L2(BASE, LAND) - 3: the plank reaches the lip when it lies down
var turn                                 # a turn_bhv instance (roadState is shared: turnCarry)
var burst: Burst
var sparks: Burst
var road_keys := []
var ra_piv := {}        # rooma pivot name -> {w (rest world), parent, L (rest local vs parent)}
var ra_objs := {}       # rooma object id -> {pivot, local (vs the pivot's rest world)}
var ra_keys := []

func setup(c: Dictionary) -> void:
	super.setup(c)
	LEN = Vector2(RA5["BASE"][0] - RA5["LAND"][0], RA5["BASE"][1] - RA5["LAND"][1]).length() - 3.0
	turn = TurnB.new(); turn.setup(c)
	burst = Burst.new(260, C3.hex("#e8dcc6")); sparks = Burst.new(120, C3.hex("#ffffff"))
	road_keys = []
	for o in c.get("objs", {}).keys():
		for p in ["turn_seg", "turn_lip", "turn_switch", "turn_ping"]:
			if str(o).begins_with(p): road_keys.append(o)
	# Room A (builders/act3/rooma_w.gd): pivots + each object's local vs its pivot (world(t) = pivot_world(t) * local)
	ra_piv = RoomA.pivots(); ra_objs = {}; ra_keys = []
	for n in ra_piv:
		var P: Dictionary = ra_piv[n]; var par: String = P["parent"]
		P["L"] = M4.mul(RoomA._inv_rigid(ra_piv[par]["w"]), P["w"]) if par != "" else P["w"]
	var by_obj := {}
	for g in ["rooma", "rooma_carve"]:
		for o in (RoomA.build(g) if g == "rooma" else []): by_obj[o["id"]] = o
	for id in c.get("objs", {}).keys():
		var sid := str(id)
		if not sid.begins_with("rooma_"): continue
		var piv := str(by_obj[sid]["pivot"]) if by_obj.has(sid) else ("slab_leaf" if sid.begins_with("rooma_carve") else "world")
		ra_objs[sid] = {"pivot": piv, "local": M4.mul(RoomA._inv_rigid(ra_piv[piv]["w"]), c["objs"][sid]["matrix"])}
	for k in ["rooma_slab_pier", "rooma_slab_beam", "rooma_slab_leaf", "rooma_slab_hatchback", "rooma_strut_bar", "rooma_strut_cup", "rooma_strut_gem", "rooma_strut_fin",
			"rooma_strut_pulse", "rooma_recv_pulse", "rooma_pad", "rooma_pad2", "rooma_socket_ring", "rooma_gate_field",
			"rooma_carve_fixtures", "rooma_carve_functions", "rooma_carve_functions_floor"]:
		if ra_objs.has(k): ra_keys.append(k)

func covers() -> Array: return road_keys + ra_keys + ["burst_burst", "burst_sparks", "beam_seg0_core", "beam_seg0_glow", "sea"]

static func holdClock(t: float, stops: Array) -> float:
	# talos_plan.js holdClock: the clock holds through each stop (the frozen frames), then runs on
	var c := t
	for s in stops:
		if c >= float(s[0]) and c < float(s[1]): return float(s[0])
	return c

func update(t: float, S) -> void:
	if t < T0 - 1e-6: return
	var tc := t   # (v47_drop 'drift') tau = identity
	S.set_mat("sea", {"uTime": t})
	_carry(t, S)
	S.set_visible("beam_seg0_core", false); S.set_visible("beam_seg0_glow", false)   # the turn's switch-4 click beam stays out of the r5 reveal
	_particles(tc, S)
	if t < SHOT[1]: _room(t, tc, S)   # (Room A state: ported for A1 + A1F so far; later shots fall back to the oracle)
	var c := camera(t, tc)
	if not c.has("todo"):   # later shots: the oracle camera (frames.json) until ported
		# focus + the shot's LOOK() overrides ride along in S.cam (S.glob must stay empty until the k8 globals are native)
		S.cam = {"p": c["p"], "q": c["q"], "fov": c["fov"], "near": c["near"], "far": c["far"], "focus": c["focus"], "look": c["look"]}

## turn.js turnCarry.update(t): active for 0 <= t - snap(86.385) <= 1.0
func _carry(t: float, S) -> void:
	var s := t - Cue.snap(T0)
	if s < -1e-6 or s > 1.0: return
	for k in road_keys: S.set_visible(k, false)   # TP.root.children.forEach(o => o.visible = false)
	turn._road(t, S)                               # roadState(TP, t)
	for k in road_keys:
		var ks := str(k)
		if ks.begins_with("turn_lip"): S.set_visible(k, false)
		elif ks.begins_with("turn_switch") and not ks.begins_with("turn_switch4_"): S.set_visible(k, false)
		elif ks.begins_with("turn_ping") and not ks.begins_with("turn_ping3_"): S.set_visible(k, false)

func _particles(tc: float, S) -> void:
	var SL: Array = RA5["SLASH"]; var BASE: Array = RA5["BASE"]; var ST: Dictionary = RA5["STRUT"]; var RISE: float = RA5["RISE"]
	var ev := []
	for k in 3:
		ev.append({"t0": float(SL[k]) + 0.04, "x": BASE[0] + [0.0, 0.0, 28.0][k], "y": SEA_Y, "z": BASE[1] - [8.0, 8.0, 0.0][k], "n": 40, "speed": 120.0, "up": 140.0, "g": 260.0, "dur": 1.0, "seed": 70 + k, "size": 1.9, "colors": ["#ffffff", "#cfe6f2", "#9fc6dc"], "tag": "slash_spray"})
	for k in 3:
		ev.append({"t0": float(SL[k]) + 0.04 + RISE, "x": BASE[0] + [0.0, 0.0, 36.0][k], "y": [12.0, LEN + 12.0, ST["anchorY"] - ST["len"] + 12.0][k], "z": BASE[1] - [6.0, 6.0, 0.0][k], "n": 14, "speed": 50.0, "up": 30.0, "g": 200.0, "dur": 0.6, "seed": 80 + k, "size": 1.8, "colors": ["#4a4a50", "#9a9aa2"], "tag": "pier_dust"})
	ev.append({"t0": RA5["SLAM"], "x": RA5["LAND"][0], "y": 3.0, "z": RA5["LAND"][1], "n": 26, "speed": 80.0, "up": 34.0, "g": 220.0, "dur": 0.7, "seed": 90, "size": 2.1, "colors": ["#4a4a50", "#9a9aa2", "#e8dcc6"], "tag": "slam"})
	# (tJolt 91.11 + 0.36 sqrt(0.2) jolt dust, receiver rise dust, plate landing: all after 89; ported with the rest of Room A)
	ev.append({"t0": RA5["RISE_R"], "x": RA5["SOCKET"][0], "y": RA5["LY"] + 1.0, "z": RA5["SOCKET"][1], "n": 22, "speed": 50.0, "up": 26.0, "g": 160.0, "dur": 0.55, "seed": 92, "size": 1.7, "colors": ["#e8dcc6", "#cfc0a4", "#ffffff"], "tag": "recv_rise"})
	ev.append({"t0": RA5["LAND_T"], "x": RA5["PLATE"][0], "y": RA5["LY"] + 2.0, "z": RA5["PLATE"][1], "n": 12, "speed": 40.0, "up": 16.0, "g": 120.0, "dur": 0.45, "seed": 93, "size": 1.4, "colors": ["#ffd27a", "#ffffff"], "tag": "plate_land"})
	_inst(S, "burst_burst", burst.run(tc, ev), ev, C3.hex("#e8dcc6"), 0.0)
	# P.sparks: drop_r5's list (jack sparks 89.69, run sparks 91.97, gate, hey sparks): none before 89.69 (A1 / A1F: empty)
	var sp := []
	_inst(S, "burst_sparks", sparks.run(tc, sp), sp, [1.0, 1.0, 1.0], 2.5)

func _inst(S, id: String, r: Dictionary, ev: Array, em: Array, ei: float) -> void:
	var tags := []
	for e in ev: tags.append(e.get("tag", ""))
	S.set_inst(id, {"n": r["n"], "m": r["m"], "c": r["c"], "e": r["e"], "tags": tags, "em": em, "ei": ei, "col": [1.0, 1.0, 1.0]})
	S.set_visible(id, r["n"] > 0)

static func _lerp3(a: Array, b: Array, u: float) -> Array: return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]

## drop_r5.js cameraA5 (A1 + A1F so far). Returns three.js-style {p, q, fov, near, far, focus, look}
func camera(t: float, tc: float) -> Dictionary:
	var C: Dictionary = RA5["CAM"]; var SL: Array = RA5["SLASH"]; var RISE: float = RA5["RISE"]
	var lands := [float(SL[0]) + 0.04 + RISE, float(SL[1]) + 0.04 + RISE, float(SL[2]) + 0.04 + RISE]
	var pos: Array; var tgt: Array; var fov: float; var focus; var look: Dictionary
	if t >= Cue.snap(CUT_FIX) - 1e-6 and t < SHOT[1]:   # A1F: FIXTURES! the carved slab looms; a slow push that never stops (v47 drift)
		var c := t   # camClock = t under DROP_V47
		var k := Cue.smooth(CUT_FIX, 88.052, c)
		pos = _lerp3([835.0, 30.0, -380.0], [836.0, 31.0, -334.0], 0.35 * Cue.clamp01((c - CUT_FIX) / (88.052 - CUT_FIX)) + 0.65 * k)
		tgt = [876.0, 94.0, 245.0]
		var sh := 2.2 * Cue.pulse(tc, lands, 0.1); pos[0] += sin(tc * 90.0) * sh; pos[1] += cos(tc * 70.0) * sh
		fov = 21.0
		tgt[1] += 3.0 * k; pos[0] += 3.0 * sin(1.9 * c); pos[1] += 1.2 * sin(1.3 * c + 0.7)
		var word := [887.0, 112.0, 242.0]
		focus = word; look = {"rays": 0.3, "dofAmount": 0.12, "r5": {"columns": {"keep": []}, "dof": 0.25, "focus": word, "tilt": 0.0, "beam": 0.0}}
	elif t < SHOT[1]:   # A1: the reveal: a crane from chest height up over the hold; focus rack stele -> gap
		var c := holdClock(t, [FIX_STOP, FUN_STOP])
		var k := Cue.smooth(86.385, 86.72, c); var k2 := Cue.smooth(86.72, 87.26, c)
		pos = _lerp3(_lerp3(C["reveal"][0], C["reveal1"][0], k), C["reveal2"][0], k2)
		tgt = _lerp3(_lerp3(C["reveal"][1], C["reveal1"][1], k), C["reveal2"][1], k2)
		var sh := 1.7 * Cue.pulse(tc, lands, 0.1); pos[0] += sin(tc * 90.0) * sh; pos[1] += cos(tc * 70.0) * sh
		fov = 48.0
		var stele := [RA5["STELE"][0], 18.0, RA5["STELE"][1]]
		var rack := Cue.smooth(86.6, 86.9, c)
		var dst := Vector3(pos[0] - stele[0], pos[1] - stele[1], pos[2] - stele[2]).length()
		var fd := dst * (1.0 - rack) + 240.0 * rack
		focus = stele if rack < 0.5 else [780.0, 4.0, 120.0]
		look = {"rays": 0.3, "dofAmount": 0.22, "r5": {"columns": {"keep": []}, "dof": 0.1, "focus": fd, "beam": 0.0}}
	else:
		return {"p": [0.0, 0.0, 0.0], "q": [0.0, 0.0, 0.0, 1.0], "fov": 40.0, "near": 1.0, "far": 120000.0, "focus": [0.0, 0.0, 0.0], "look": {}, "todo": true}
	var d := Cam.aim(pos, tgt, fov)
	d["focus"] = focus; d["look"] = look; d["target"] = tgt
	return d

## drop_r5.js frame() "the room" for t < 88.052 (A1 + A1F): the slab's three strokes rise (pier 86.67, leaf 86.91, strut 87.17), the pads,
## the socket ring breathing, the gate field (closed, no flash before the lamps), the carved FIXTURES face on the leaf. Everything
## else in Room A is static here (receiver sunk, lamps off, lens 0.25, plate free, crystals unlit, no fall) = its rest build.
func _room(t: float, tc: float, S) -> void:
	var SL: Array = RA5["SLASH"]; var RISE: float = RA5["RISE"]; var drop := LEN + 240.0
	var rise := func(k: int) -> float:
		var t0 := float(SL[k]) + 0.04
		if tc < t0: return -1.0
		var u := Cue.clamp01((tc - t0) / RISE); return 1.0 - pow(1.0 - u, 3) + 0.06 * sin(PI * u)
	var e1: float = rise.call(0); var e2: float = rise.call(1); var e3: float = rise.call(2)
	var Lp := {}   # posed pivot locals (translation y only; fall = 0 before 91.11)
	Lp["slab_pier"] = _ty(ra_piv["slab_pier"]["L"], -(1.0 - maxf(0.0, e1)) * drop)
	Lp["slab_leaf"] = _ty(ra_piv["slab_leaf"]["L"], (RA5["BY"] - 9.0) - (1.0 - maxf(0.0, e2)) * drop, true)
	Lp["slab_strut"] = _ty(ra_piv["slab_strut"]["L"], RA5["STRUT"]["anchorY"] - (1.0 - maxf(0.0, e3)) * drop, true)
	# the strut crystal's aim: Crystal.aimYaw(wrongYaw 2.3, wrongPitch 0.45) until FUNCTIONS! turns it (aim group rotation (0, yaw, pitch) YZX = Ry Rz)
	Lp["strut_aim"] = M4.mul(ra_piv["strut_aim"]["L"], M4.mul(M4.rot_y(2.3), M4.rot_z(0.45)))
	var vis := {"slab_pier": e1 >= 0.0, "slab_leaf": e2 >= 0.0, "slab_strut": e3 >= 0.0}
	for id in ra_keys:
		var O: Dictionary = ra_objs[id]; var piv: String = O["pivot"]
		var v := true; var n := piv
		while n != "" and n != "world":
			if vis.has(n) and not vis[n]: v = false
			n = ra_piv[n]["parent"]
		if piv in ["slab_pier", "slab_leaf", "slab_strut", "strut_crystal", "strut_gem", "strut_aim"]:
			S.set_matrix(id, M4.mul(_pw(piv, Lp), O["local"]))
		S.set_visible(id, v)
	S.set_visible("rooma_slab_leaf", false)                       # the carved face is the leaf
	S.set_visible("rooma_strut_pulse", false); S.set_visible("rooma_recv_pulse", false)   # Crystal.pulse: none before the beam
	var fix := tc < RA5_FUN
	S.set_visible("rooma_carve_fixtures", e2 >= 0.0 and fix); S.set_visible("rooma_carve_functions", e2 >= 0.0 and not fix); S.set_visible("rooma_carve_functions_floor", e2 >= 0.0 and not fix)
	var pv := tc >= float(SL[0]) + 0.04 + RISE
	S.set_visible("rooma_pad", pv); S.set_visible("rooma_pad2", pv)
	S.set_mat("rooma_socket_ring", {"opacity": (0.45 + 0.4 * pow(sin(tc * 8.0), 2)) if tc < RA5["RISE_R"] else 0.3})
	S.set_visible("rooma_gate_field", true); S.set_mat("rooma_gate_field", {"uT": t, "uOpen": 0.0, "uFlash": 0.0})   # open only as Jade reaches the gate (~93)
const RA5_FUN := 89.95

## pivot world at t: chain of posed locals (Lp) or rest locals up to the world
func _pw(n: String, Lp: Dictionary) -> Array:
	var m: Array = Lp[n] if Lp.has(n) else ra_piv[n]["L"]
	var par: String = ra_piv[n]["parent"]
	return m if par == "" else M4.mul(_pw(par, Lp), m)

static func _ty(L: Array, y: float, absolute: bool = false) -> Array:
	var m := L.duplicate(); m[13] = y if absolute else L[13] + y; return m
