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
## (a2, engine/checkpoints/native_drop_a2_world.md) shots A2-A5 88.052-94.204: cameraA5 (A2 springCam chase, the LZ 'wave' insert on Max,
## A3 drift push, A4 firefly close-up + bezier pull-back, A5 springCam), Room A state (_room_late: receiver rise, crystals lit / aim /
## pulse, gate lamps + field, conduit, plate held, amp lens + stripe, slab fall, carve uniforms, Jade's paint on the slab), the sparks
## list, S.cam target + S.glob (look_k8 via look_glob) for t >= 86.385, the stele text hidden (blank like the master).
## Hero-coupled world logic reads the ENGINE hero tracks (roomATracksR5 .state, dumped to bakeoff/drop_oracle/world_a2/hero_tracks.json
## by tools/dump_heroes.mjs; linear between the 120 Hz samples). Beams / glows / cable / fx45 / firefly / canopy: drop_fx_bhv.gd (FX unit).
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
	"CAM": {"reveal": [[822.0, 60.0, -112.0], [770.0, 18.0, 300.0]], "reveal1": [[830.0, 104.0, -98.0], [776.0, -12.0, 212.0]], "reveal2": [[832.0, 112.0, -96.0], [776.0, -16.0, 210.0]],
		"close": [[730.0, 60.0, 352.0], [756.0, 54.0, 310.0]], "cross": [[848.0, 36.0, 42.0], [776.0, 28.0, 330.0]]},
	"HOP": [0.1, 0.2], "LAMPS": [90.29, 90.32, 90.35], "SWING0": 91.11, "JOLT": 0.2, "SWING_DUR": 0.36, "RESUME": 92.56,
	"FF": {"on": 90.9, "hop": [92.56, 93.18], "off": 93.58, "gone": 94.3}, "OFFPLATE": 93.7, "TIP": 93.85, "RECV_H": 26.0,
}
## (a2) drop_r5.js LZ / LZ_CAM / LZ_HITS / V47.pull / M4 / CARVE
const LZ := {"plug": 89.69, "up": 89.86, "hit": 89.933, "up2": 90.0, "hit2": 90.05, "fling": 90.1, "rehit": 91.11, "end": 91.4, "ins": [89.284, 90.105], "spark": 0.025}
const LZ_CAM := {"pos": [[550.0, 53.0, -48.0], [556.0, 53.0, -42.0]], "tgt": [779.0, 58.0, 92.0], "fov": 42.0}
const LZ_HITS := [89.933, 90.05, 91.11]
const PULL := {"p0": [727.0, 58.0, 350.0], "pc": [690.0, 100.0, 425.0], "p1": [605.0, 215.0, 445.0], "t1": [775.0, 10.0, 205.0], "fov": [30.0, 44.0], "hold": 0.16, "land": 0.86}
const M4K := {"hatchK": 0.2, "backHatch": 0.2, "closeGlow": 0.15}
const CARVE_FILL := 0.12
const HERO_TRACKS := "res://../drop_oracle/world_a2/hero_tracks.json"
const KEY_DIR0 := [-0.62, 0.52, 0.58]     # carved_slab.js buildSlab keyDir default (normalised in the material); backK 1 (drop_r5 mk), hatchK 0.55
const HATCH_K0 := 0.55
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
var LIVE = null         # (ms) Jade's live smooth-cast track {from, hz, hips, hand_r} (engine units), see setup
var HT = null           # (a2) engine hero tracks (hero_tracks.json): {t0, hz, heroes: {n: [[x, y, z, h, air], ...]}, room, tGate, ...}
var tGate := 94.3; var tR := 90.15; var tJolt := 91.27; var jack0 := [671.426018, 37.0, 7.884345]
var FLAT := 0.0         # the slab's lie-down angle (PI/2 - slope)
var beats = null

const Glob = preload("res://builders/act3/look_glob.gd")
var gctx := {"fps": 30.0}
var use_glob := true   # (a2) S.glob native for t >= 86.385 (native_main --drop_glob oracle turns it off: the oracle k8 glob)

func setup(c: Dictionary) -> void:
	super.setup(c)
	use_glob = str(c.get("drop_glob", "native")) != "oracle"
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
	# (a2)
	beats = c.get("beats", null)
	ctx_has_beam = c.get("objs", {}).has("k8beam")
	FLAT = PI / 2.0 - atan2(0.0 - RA5["BY"], LEN)
	tR = RA5_FUN + RA5["HOP"][1]; tJolt = RA5["SWING0"] + RA5["SWING_DUR"] * sqrt(RA5["JOLT"])
	var hp := ProjectSettings.globalize_path(HERO_TRACKS).simplify_path()
	if FileAccess.file_exists(hp):
		HT = JSON.parse_string(FileAccess.get_file_as_string(hp))
		tGate = float(HT["tGate"]); jack0 = HT["room"][0]["jack"]
	# (ms) Jade's paint run follows HER smooth body (Jade, ms1 answers: Skip at her own pace; paint + camera follow her): the live
	# smooth-cast track baked from a cast pose dump (bakeoff/motion_swap/tools/live_track.py); --jade_live 0 = the engine track (old)
	var lp := ProjectSettings.globalize_path("res://data/drop_live_jade.json").simplify_path()
	if str(c.get("jade_live", "1")) == "1" and FileAccess.file_exists(lp): LIVE = JSON.parse_string(FileAccess.get_file_as_string(lp))
	ra_late = []
	for k in ra_objs.keys():
		if not (k in ra_keys) and not _fx_obj(k): ra_late.append(k)

var ra_late := []   # (a2) the other rooma objects (static props, receiver, gate, amp, plate, conduit...): written from SHOT[1] on

func covers() -> Array: return road_keys + ra_keys + ra_late + ["k8beam", "burst_burst", "burst_sparks", "beam_seg0_core", "beam_seg0_glow", "sea"]

static func holdClock(t: float, stops: Array) -> float:
	# talos_plan.js holdClock: the clock holds through each stop (the frozen frames), then runs on
	var c := t
	for s in stops:
		if c >= float(s[0]) and c < float(s[1]): return float(s[0])
	return c

func update(t: float, S) -> void:
	if t < T0 - 1e-6: return
	if t >= 94.204 - 1e-6: return   # (v2) act3.verse2 from 94.204: v2_bhv.gd
	var tc := t   # (v47_drop 'drift') tau = identity
	S.set_mat("sea", {"uTime": t})
	_carry(t, S)
	S.set_visible("beam_seg0_core", false); S.set_visible("beam_seg0_glow", false)   # the turn's switch-4 click beam stays out of the r5 reveal
	var P := pose(tc)   # (a2) Room A pivots at tc (+ recvC / crysC / tip / firefly)
	_particles(tc, S, P)
	if t < SHOT[1]: _room(t, tc, S)   # A1 + A1F (unchanged)
	else: _room_late(t, tc, S, P)    # (a2) A2-A5
	S.set_visible("rooma_stele_text", false)   # (a2) Jade drop2 card 6: the stele is BLANK like the master (its text canvas never drew there)
	var c := camera(t, tc, P)
	if not c.has("todo"):
		# focus + the shot's LOOK() overrides + the aim target ride along in S.cam; S.glob = the half-2 globals from them (look_k8 via look_glob)
		S.cam = {"p": c["p"], "q": c["q"], "fov": c["fov"], "near": c["near"], "far": c["far"], "focus": c["focus"], "look": c["look"], "target": c["target"]}
		_sunbeam(S, c)   # (a2) k08b's sunbeam cone (r5 beam 1: the LZ insert + A3)
		if use_glob:
			gctx["target"] = c["target"]
			S.glob = Glob.glob(t, S.cam, c["focus"], gctx)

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

func _particles(tc: float, S, P: Dictionary = {}) -> void:
	var SL: Array = RA5["SLASH"]; var BASE: Array = RA5["BASE"]; var ST: Dictionary = RA5["STRUT"]; var RISE: float = RA5["RISE"]
	var ev := []
	for k in 3:
		ev.append({"t0": float(SL[k]) + 0.04, "x": BASE[0] + [0.0, 0.0, 28.0][k], "y": SEA_Y, "z": BASE[1] - [8.0, 8.0, 0.0][k], "n": 40, "speed": 120.0, "up": 140.0, "g": 260.0, "dur": 1.0, "seed": 70 + k, "size": 1.9, "colors": ["#ffffff", "#cfe6f2", "#9fc6dc"], "tag": "slash_spray"})
	for k in 3:
		ev.append({"t0": float(SL[k]) + 0.04 + RISE, "x": BASE[0] + [0.0, 0.0, 36.0][k], "y": [12.0, LEN + 12.0, ST["anchorY"] - ST["len"] + 12.0][k], "z": BASE[1] - [6.0, 6.0, 0.0][k], "n": 14, "speed": 50.0, "up": 30.0, "g": 200.0, "dur": 0.6, "seed": 80 + k, "size": 1.8, "colors": ["#4a4a50", "#9a9aa2"], "tag": "pier_dust"})
	ev.append({"t0": RA5["SLAM"], "x": RA5["LAND"][0], "y": 3.0, "z": RA5["LAND"][1], "n": 26, "speed": 80.0, "up": 34.0, "g": 220.0, "dur": 0.7, "seed": 90, "size": 2.1, "colors": ["#4a4a50", "#9a9aa2", "#e8dcc6"], "tag": "slam"})
	ev.append({"t0": tJolt, "x": BASE[0], "y": 70.0, "z": BASE[1] - 50.0, "n": 10, "speed": 40.0, "up": 20.0, "g": 200.0, "dur": 0.5, "seed": 91, "size": 1.6, "colors": ["#4a4a50", "#9a9aa2"], "tag": "jolt"})   # (a2)
	ev.append({"t0": RA5["RISE_R"], "x": RA5["SOCKET"][0], "y": RA5["LY"] + 1.0, "z": RA5["SOCKET"][1], "n": 22, "speed": 50.0, "up": 26.0, "g": 160.0, "dur": 0.55, "seed": 92, "size": 1.7, "colors": ["#e8dcc6", "#cfc0a4", "#ffffff"], "tag": "recv_rise"})
	ev.append({"t0": RA5["LAND_T"], "x": RA5["PLATE"][0], "y": RA5["LY"] + 2.0, "z": RA5["PLATE"][1], "n": 12, "speed": 40.0, "up": 16.0, "g": 120.0, "dur": 0.45, "seed": 93, "size": 1.4, "colors": ["#ffd27a", "#ffffff"], "tag": "plate_land"})
	_inst(S, "burst_burst", burst.run(tc, ev), ev, C3.hex("#e8dcc6"), 0.0)
	# P.sparks: drop_r5's list (jack sparks 89.69, run sparks 91.97, gate, hey sparks at the receiver crystal NOW): none before 89.69 (A1 / A1F: empty)
	var sp := []
	if tc >= LZ["plug"] - 1e-6:   # (a2) (Burst.run skips events not started: the gate keeps A1 / A1F bit-identical)
		sp.append({"t0": LZ["plug"], "x": jack0[0], "y": jack0[1], "z": jack0[2], "n": 10, "speed": 30.0, "up": 18.0, "g": 120.0, "dur": 0.3, "seed": 540, "colors": ["#ff9ae6", "#ffffff"], "tag": "jack"})
		sp.append({"t0": RA5["RUN"] - 0.05, "x": RA5["LAND"][0], "y": 2.0, "z": RA5["LAND"][1] + 8.0, "n": 16, "speed": 45.0, "up": 30.0, "g": 120.0, "dur": 0.5, "seed": 200, "colors": ["#ff4d6d", "#ffe14d", "#3ad06a", "#2bb4e8", "#a35cff"], "tag": "run"})
		sp.append({"t0": tGate - 0.1, "x": RA5["GATE"][0], "y": RA5["LY"] + 40.0, "z": RA5["GATE"][1], "n": 30, "speed": 60.0, "up": 20.0, "g": 40.0, "dur": 0.6, "seed": 500, "colors": ["#5ab4ff", "#ffffff"], "tag": "gate"})
		var rc: Array = P.get("recvC", [0.0, 0.0, 0.0])
		for i in RA5["HEY"].size():
			sp.append({"t0": RA5["HEY"][i], "x": rc[0], "y": rc[1] + 4.0, "z": rc[2], "n": 8, "speed": 26.0, "up": 14.0, "g": 60.0, "dur": 0.35, "seed": 520 + i, "colors": ["#e8ff6a", "#ffffff"], "tag": "hey"})
	_inst(S, "burst_sparks", sparks.run(tc, sp), sp, [1.0, 1.0, 1.0], 2.5)

func _inst(S, id: String, r: Dictionary, ev: Array, em: Array, ei: float) -> void:
	var tags := []
	for e in ev: tags.append(e.get("tag", ""))
	S.set_inst(id, {"n": r["n"], "m": r["m"], "c": r["c"], "e": r["e"], "tags": tags, "em": em, "ei": ei, "col": [1.0, 1.0, 1.0]})
	S.set_visible(id, r["n"] > 0)

static func _lerp3(a: Array, b: Array, u: float) -> Array: return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]

## drop_r5.js cameraA5 (A1 + A1F so far). Returns three.js-style {p, q, fov, near, far, focus, look}
func camera(t: float, tc: float, P: Dictionary = {}) -> Dictionary:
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
		var r := camera_late(t, tc, P)   # (a2) A2-A5 + the LZ insert
		pos = r["pos"]; tgt = r["tgt"]; fov = r["fov"]; focus = r["focus"]
		look = {"rays": 0.3, "dofAmount": r.get("dof", 0.18), "r5": {"columns": {"keep": []}}}
		look["r5"].merge(r.get("r5", {}), true)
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

# ================================================================================== (a2) shots A2-A5 (drop_r5.js cameraA5, DROP_V47 'drift', LASER_V45 'wave')
static func _add3(a: Array, b: Array) -> Array: return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
static func _sc3(a: Array, k: float) -> Array: return [a[0] * k, a[1] * k, a[2] * k]
static func _sub3(a: Array, b: Array) -> Array: return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
static func _nrm3(a: Array) -> Array:
	var l := sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]); return a if l == 0.0 else [a[0] / l, a[1] / l, a[2] / l]

## the LZ insert on Max (picture time): snap(89.284) <= t < snap(90.105)
static func in_ins(t: float) -> bool: return t >= Cue.snap(LZ["ins"][0]) - 1e-6 and t < Cue.snap(LZ["ins"][1]) - 1e-6

## roomATracksR5 .state(t) from the engine dump (120 Hz, linear; heading shortest-arc): [x, y, z, h]
func hero(n: String, t: float) -> Array:
	if HT == null: return [0.0, 0.0, 0.0, 0.0]
	var A: Array = HT["heroes"][n]; var f := (t - float(HT["from"])) * float(HT["hz"])
	f = clampf(f, 0.0, A.size() - 1.0); var i0 := int(floor(f)); var i1 := mini(i0 + 1, A.size() - 1); var w := f - i0
	var a: Array = A[i0]; var b: Array = A[i1]
	var dh := fposmod(float(b[3]) - float(a[3]) + PI, TAU) - PI
	return [lerpf(a[0], b[0], w), lerpf(a[1], b[1], w), lerpf(a[2], b[2], w), float(a[3]) + dh * w]

## (ms) Jade's live smooth body (engine units) for the paint run + the A5 follow: key "hips" | "hand_r"; the engine track without LIVE
func jade_live(t: float, key: String = "hips") -> Array:
	if LIVE == null: return hero("jade", t)
	var A: Array = LIVE[key]; var f := clampf((t - float(LIVE["from"])) * float(LIVE["hz"]), 0.0, A.size() - 1.0); var i0 := int(floor(f)); var i1 := mini(i0 + 1, A.size() - 1); var w := f - i0
	return [lerpf(A[i0][0], A[i1][0], w), lerpf(A[i0][1], A[i1][1], w) - (40.0 if key == "hips" else 0.0), lerpf(A[i0][2], A[i1][2], w)]   # hips -> ground level like the engine track

static func glide_y(u: float) -> float: return RA5["LY"] * u + 46.0 * pow(sin(PI * pow(u, 0.5)), 1.2)
static func glide_u(t: float) -> float: return (t - RA5["POP"]) / (RA5["LAND_T"] - RA5["POP"])

## talos_plan.js springCam = playthru PlaythruThreeCam.spring_follow (order-free: re-integrated from max(t0, t - 1.2) each frame)
static func spring_cam(fn: Callable, t: float, t0: float, w: float, zeta: float) -> Dictionary: return Cam.spring_follow(fn, t, t0, w, zeta, 1.2, 1.0 / 120.0)

func _rig_a2(tt: float) -> Dictionary:
	var cs := hero("charlie", tt); var u := Cue.clamp01(glide_u(tt)); var y: float = glide_y(u) if u > 0.0 and u < 1.0 else cs[1]
	var pos := [cs[0] - 44.0 + 12.0 * u, y + 36.0 + 8.0 * u, cs[2] - 124.0 - 36.0 * u]
	var tgt := _lerp3([cs[0] + 2.0, y + 28.0, cs[2] + 26.0], [RA5["PLATE"][0], RA5["LY"] + 24.0, RA5["PLATE"][1]], 0.4 + 0.3 * u)
	var fo := [cs[0], y + 30.0, cs[2]]
	return {"pos": pos, "tgt": tgt, "fov": 44.0, "focus": fo, "r5": {"dof": 0.4, "focus": fo, "beam": 0.0}}

func _rig_a5(tt: float) -> Dictionary:
	var s := jade_live(minf(tt, 93.9)); var u := Cue.smooth(SHOT[4], 94.2, tt); var C: Array = RA5["CAM"]["cross"]   # (ms) live body
	if LIVE != null:   # (ms) keep the master's framing relative to HER: the cross rig moves by her offset from the old track
		var e := hero("jade", minf(tt, 93.9)); var d := [s[0] - e[0], 0.0, s[2] - e[2]]; C = [_add3(C[0], d), _add3(C[1], d)]
	var fo := [s[0], s[1] + 30.0, s[2]]
	return {"pos": [C[0][0] - 10.0 * u, C[0][1] + 4.0 * u, C[0][2] + 30.0 * u], "tgt": _lerp3(C[1], fo, 0.3), "fov": 44.0, "r5": {"dof": 0.4, "focus": fo, "beam": 0.0}}

## cameraA5 past A1F -> {pos, tgt, fov, focus, dof, r5}
func camera_late(t: float, tc: float, P: Dictionary) -> Dictionary:
	if in_ins(t):   # (v45_laser 'wave') the camera beat on Max: a slow push, a jolt on the hits
		var k := Cue.smooth(LZ["ins"][0], LZ["ins"][1], t); var s := hero("max", 89.6)
		var pos := _lerp3(LZ_CAM["pos"][0], LZ_CAM["pos"][1], k); var tgt: Array = (LZ_CAM["tgt"] as Array).duplicate()
		var sh := 2.4 * Cue.pulse(tc, [LZ["hit"]], 0.1) + 1.0 * Cue.pulse(tc, [LZ["hit2"]], 0.08); pos[0] += sin(tc * 90.0) * sh; pos[1] += cos(tc * 70.0) * sh
		var chest := [s[0], s[1] + 40.0, s[2]]
		return {"pos": pos, "tgt": tgt, "fov": LZ_CAM["fov"], "focus": chest, "dof": 0.2, "r5": {"beam": 1.0, "dof": 0.3, "tilt": 0.0, "focus": chest}}
	if t < SHOT[2]:   # A2: the glide, a spring chase behind-right of Charlie
		var r := spring_cam(_rig_a2, t, SHOT[1], 6.0, 0.72)
		return {"pos": r["pos"], "tgt": r["tgt"], "fov": r["fov"], "focus": r["focus"], "r5": r["r5"]}
	if t < SHOT[3]:   # A3: FUNCTIONS! the glamour push (drift: a steady push + crane, a slight sway)
		var c := t; var k := Cue.smooth(89.694, 91.4, c)
		var pos := [692.0 + 6.0 * k, 46.0, -300.0 + 14.0 * k]; var tgt := [822.0, 96.0, 245.0]
		var sh := 1.2 * Cue.pulse(tc, [tJolt], 0.12) + 1.6 * Cue.pulse(tc, [RA5_FUN], 0.1); pos[0] += sin(tc * 80.0) * sh; pos[1] += cos(tc * 60.0) * sh
		var kk := Cue.clamp01((c - 89.694) / (SHOT[3] - 89.694)); pos = _add3(pos, [5.0 * kk, 5.0 * kk, 22.0 * kk]); tgt[1] -= 4.0 * kk
		pos[0] += 2.2 * sin(1.7 * c + 0.4); pos[1] += 1.0 * sin(1.2 * c)
		var word := [887.0, 112.0, 242.0]
		return {"pos": pos, "tgt": tgt, "fov": 35.0, "focus": word, "dof": 0.12, "r5": {"beam": 1.0, "dof": 0.22, "tilt": 0.0, "focus": word}}
	if t < SHOT[4]:   # A4: the firefly close-up, then the bezier pull-back over the receiver
		var ffp: Array = P["ff"]["p"] if P["ff"]["v"] else P["recvC"]
		var u := Cue.clamp01((t - SHOT[3]) / (SHOT[4] - SHOT[3])); var v := Cue.clamp01((u - PULL["hold"]) / (PULL["land"] - PULL["hold"]))
		var e := 4.0 * v * v * v if v < 0.5 else 1.0 - pow(-2.0 * v + 2.0, 3) / 2.0
		var p0 := _add3(PULL["p0"], _sc3([-3.0, -2.0, -2.0], Cue.clamp01(u / PULL["hold"]))); var pc: Array = PULL["pc"]; var p1: Array = PULL["p1"]
		var pos := _add3(_add3(_sc3(p0, (1.0 - e) * (1.0 - e)), _sc3(pc, 2.0 * (1.0 - e) * e)), _sc3(p1, e * e))
		pos = _add3(pos, _sc3(_nrm3(_sub3(p1, pc)), 5.0 * Cue.clamp01((u - PULL["land"]) / (1.0 - PULL["land"]))))
		var eT := minf(1.0, 1.15 * pow(e, 0.8)); var tgt := _lerp3(_lerp3(RA5["CAM"]["close"][1], ffp, 0.35), PULL["t1"], eT)
		var fov: float = PULL["fov"][0] + (PULL["fov"][1] - PULL["fov"][0]) * e
		var focus := _lerp3(ffp, _lerp3(P["recvC"], PULL["t1"], 0.5), e)
		return {"pos": pos, "tgt": tgt, "fov": fov, "focus": focus, "dof": 0.42 - 0.28 * e, "r5": {"dof": 0.7 - 0.5 * e, "focus": focus, "beam": 0.0}}
	# A5: the crossing (springCam on Jade); no focus in the rig: the frame's focus = the (sprung) target
	var r := spring_cam(_rig_a5, t, SHOT[4], 5.0, 0.8)
	return {"pos": r["pos"], "tgt": r["tgt"], "fov": r["fov"], "focus": r["tgt"], "r5": r["r5"]}

# ================================================================================== (a2) Room A at tc: pivots + derived points (pure in tc)
static func _hash3(x: int, y: int, z: int) -> float:   # creatures/vox.js hash3 (32-bit int maths of the JS original)
	var h := _i32(x * 374761393 + y * 668265263 + z * 2147483647)
	h = _i32(_u32(h ^ (_u32(h) >> 13)) * 1274126177)
	h = h ^ (_u32(h) >> 16)
	return float(_u32(h)) / 4294967296.0
static func _i32(v: int) -> int: v = v & 0xFFFFFFFF; return v - 0x100000000 if v >= 0x80000000 else v
static func _u32(v: int) -> int: return v & 0xFFFFFFFF

func _beat_pulse(t: float, d: float = 0.1) -> float:   # timing.js beatPulse(t, 1, d)
	var b: float = beats.beat_at(t + 0.5 / 30.0); var k := floorf(b)
	return exp(-maxf(0.0, t - Cue.snap(beats.beat(k))) / d)

static func fall_at(tc: float, tj: float) -> float:   # drop_r5 fallAt: swing, jolt (a dying shudder), resume, slam
	var S0: float = RA5["SWING0"]; var J: float = RA5["JOLT"]
	if tc < S0: return 0.0
	if tc < tj: return pow((tc - S0) / RA5["SWING_DUR"], 2)
	if tc < RA5["RESUME"]: return J + 0.012 * sin((tc - tj) * 70.0) * exp(-(tc - tj) * 6.0)
	var u := Cue.clamp01((tc - RA5["RESUME"]) / (RA5["SLAM"] - RA5["RESUME"])); return J + (1.0 - J) * u * u
static func beam_off(tc: float) -> float: return Cue.smooth(RA5["RESUME"] + 0.04, RA5["SLAM"] - 0.1, tc)
static func lens_k(tc: float) -> float:
	if tc >= RA5_FUN: return 3.0 + 2.0 * Cue.pulse(tc, LZ_HITS, 0.12)
	if tc < LZ["plug"]: return 0.25
	var c := Cue.smooth(89.75, LZ["hit"], tc); return 0.7 + 1.1 * c + 0.3 * c * sin(tc * 70.0)

func _wpos(m: Array) -> Array: return [m[12], m[13], m[14]]
func _local_dir(m: Array, d: Array) -> Array:   # world direction -> the pivot's local frame (rotation part, orthonormal)
	var bx := _nrm3([m[0], m[1], m[2]]); var by := _nrm3([m[4], m[5], m[6]]); var bz := _nrm3([m[8], m[9], m[10]])
	return [bx[0] * d[0] + bx[1] * d[1] + bx[2] * d[2], by[0] * d[0] + by[1] * d[1] + by[2] * d[2], bz[0] * d[0] + bz[1] * d[1] + bz[2] * d[2]]

## the firefly on the receiver lens (fireflyAt): {v, p, glow}; the drift clamps tc to funStop[0] inside the stop
func firefly(tc0: float, rc: Array) -> Dictionary:
	var FF: Dictionary = RA5["FF"]
	var tc := FUN_STOP[0] if tc0 >= FUN_STOP[0] and tc0 < FUN_STOP[1] else tc0
	if tc < FF["on"] or tc >= FF["gone"]: return {"v": false, "p": rc, "glow": 0.0}
	var p := [rc[0], rc[1] + 4.6 * 1.35 + 0.6, rc[2]]
	var D := [[3.6, 0.6, -3.2], [7.2, -3.2, -6.4]]
	for k in FF["hop"].size():
		var th: float = FF["hop"][k]
		if tc < th: break
		var u := Cue.clamp01((tc - th) / 0.16); p = _add3(p, [D[k][0] * u, D[k][1] * u + 3.0 * sin(PI * u), D[k][2] * u])
	var glow := 0.0
	if tc >= FF["off"]:
		var u := Cue.clamp01((tc - FF["off"]) / 0.72); p = _add3(p, [-44.0 * u, 36.0 * sin(PI * u) + 26.0 * u, -34.0 * u]); p[1] += 1.2 * sin(tc * 23.0)
		glow = 1.0 if _beat_pulse(tc, 0.1) > 0.35 else 0.05
	elif beats != null:   # bugs.js firefly 'bug': blinks OFF the beat (jittered), sometimes skips
		var b: float = beats.beat_at(tc); var k := int(floor(b)); var off := 0.5 + (_hash3(k, 7, 3) - 0.5) * 0.4; var ph := b - k
		var skip := _hash3(k, 1, 9) < 0.25
		glow = 1.0 if (not skip and ph > off and ph < off + 0.22) else 0.05
	return {"v": true, "p": p, "glow": glow}

func pose(tc: float) -> Dictionary:
	var SL: Array = RA5["SLASH"]; var RISE: float = RA5["RISE"]; var drop := LEN + 240.0
	var e := []
	for k in 3:
		var t0 := float(SL[k]) + 0.04
		if tc < t0: e.append(-1.0)
		else:
			var u := Cue.clamp01((tc - t0) / RISE); e.append(1.0 - pow(1.0 - u, 3) + 0.06 * sin(PI * u))
	var fall := fall_at(tc, tJolt)
	var Lp := {}
	Lp["slab_pier"] = _ty(ra_piv["slab_pier"]["L"], -(1.0 - maxf(0.0, e[0])) * drop)
	Lp["slab_leaf"] = M4.mul(_ty(ra_piv["slab_leaf"]["L"], (RA5["BY"] - 9.0) - (1.0 - maxf(0.0, e[1])) * drop, true), M4.rot_z(-FLAT * fall))
	Lp["slab_strut"] = _ty(ra_piv["slab_strut"]["L"], RA5["STRUT"]["anchorY"] - (1.0 - maxf(0.0, e[2])) * drop, true)
	Lp["strut_crystal"] = M4.mul(ra_piv["strut_crystal"]["L"], M4.rot_z(FLAT * fall))
	# the receiver rises out of the socket on 89.68 (a slight overshoot)
	var rh := RoomA.RISE_H(); var RR: float = RA5["RISE_R"]
	var ry: float = RA5["LY"] - rh + rh * Cue.smooth(RR, RR + 0.24, tc) + 3.0 * sin(PI * Cue.clamp01((tc - RR - 0.16) / 0.22))
	Lp["recv"] = _ty(ra_piv["recv"]["L"], ry, true)
	var rc := _wpos(_pw("recv_crystal", Lp))
	var cw := _pw("strut_aim", Lp); var cc := _wpos(cw)   # Crystal.centre() = (0, cy, 0) in the crystal = the aim pivot's origin
	# the strut crystal's aim: wrong (2.3, 0.45) until FUNCTIONS! + HOP[0], snapping onto the receiver over 0.14 s
	var h0: float = RA5_FUN + RA5["HOP"][0]; var turn := Cue.smooth(h0, h0 + 0.14, tc)
	var d := _sub3(rc, cc); var dl := _local_dir(_pw("strut_crystal", Lp), d)
	var yaw_l := atan2(-dl[2], dl[0])
	var yaw: float; var pitch: float
	if turn >= 1.0: yaw = yaw_l; pitch = atan2(dl[1], Vector2(dl[0], dl[2]).length())
	else: yaw = 2.3 * (1.0 - turn) + yaw_l * turn; pitch = (1.0 - turn) * 0.45 + turn * atan2(d[1], Vector2(d[0], d[2]).length())
	Lp["strut_aim"] = M4.mul(ra_piv["strut_aim"]["L"], M4.mul(M4.rot_y(yaw), M4.rot_z(pitch)))
	var ff := firefly(tc, rc)
	var flick := 0.45 - 0.38 * float(ff["glow"]) if tc >= RA5["SWING0"] and tc < RA5["RESUME"] else 1.0
	var recv_lit := Cue.smooth(tR, tR + 0.06, tc) * flick
	var off := beam_off(tc)
	var slit := Cue.smooth(h0, h0 + 0.04, tc) * (1.0 - off) if tc >= h0 else 0.0
	Lp["strut_gem"] = M4.mul(ra_piv["strut_gem"]["L"], M4.rot_y(tc * 1.6 * slit * 0.7))
	Lp["recv_gem"] = M4.mul(ra_piv["recv_gem"]["L"], M4.rot_y(tc * 1.6 * recv_lit))
	var tip := M4.mul(_pw("slab_leaf", Lp), M4.translation(0.0, LEN, 0.0))
	return {"Lp": Lp, "e": e, "fall": fall, "recvC": rc, "crysC": cc, "tip": _wpos(tip), "ff": ff, "flick": flick, "recvLit": recv_lit, "strutLit": slit * 0.7, "off": off}

## drop_r5.js frame() "the room" from SHOT[1] (A2-A5): every Room A object this module drives (beams / glows / cable / fx45 / firefly /
## canopy: drop_fx_bhv.gd). Emissive intensities are folded into "emissive" (u_emissive = colour x intensity; the export has no
## emissiveIntensity, so these are engine-logic values, not oracle-checked). Gate lamps: Jade drop2 card 2 = LIT (Godot's look, the
## oracle's emissive x1), the engine's lighting-up on top: x max(1, 4 smooth(LAMPS[k]) flick).
func _room_late(t: float, tc: float, S, P: Dictionary) -> void:
	var Lp: Dictionary = P["Lp"]; var e: Array = P["e"]
	var vis := {"slab_pier": e[0] >= 0.0, "slab_leaf": e[1] >= 0.0, "slab_strut": e[2] >= 0.0}
	var posed := ["slab_pier", "slab_leaf", "slab_strut", "strut_crystal", "strut_gem", "strut_aim", "recv", "recv_crystal", "recv_aim", "recv_gem"]
	for id in ra_objs.keys():
		if _fx_obj(id): continue   # drop_fx_bhv.gd's (cable, strings, fx45): not written here (oracle / FX)
		var O: Dictionary = ra_objs[id]; var piv: String = O["pivot"]
		var v := true; var n := piv
		while n != "" and n != "world":
			if vis.has(n) and not vis[n]: v = false
			n = ra_piv[n]["parent"]
		if piv in posed: S.set_matrix(id, M4.mul(_pw(piv, Lp), O["local"]))
		S.set_visible(id, v)
	for k in ["rooma_slab_leaf", "rooma_recv_pulse", "rooma_strut_pulse"]: S.set_visible(k, false)
	# the carved face: FIXTURES until the chord, then FUNCTIONS (setGlow sweep; the close-up's gain M4.closeGlow), the back's key / hatch
	var fun := tc >= RA5_FUN; var lv: bool = e[1] >= 0.0
	S.set_visible("rooma_carve_fixtures", lv and not fun); S.set_visible("rooma_carve_functions", lv and fun); S.set_visible("rooma_carve_functions_floor", lv and fun)
	var close := t >= SHOT[3] - 1e-6 and t < SHOT[4]
	var glow := Cue.smooth(RA5_FUN, RA5_FUN + CARVE_FILL, tc); var gain := (1.9 + 0.9 * Cue.pulse(tc, [RA5_FUN], 0.25)) * (M4K["closeGlow"] if close else 1.0)
	var kb := 1.0 - Cue.smooth(RA5["RESUME"], RA5["SLAM"] + 0.08, tc) if close else 0.0
	var kd := _nrm3(KEY_DIR0); kd = _nrm3([kd[0], kd[1], kd[2] * (1.0 - 2.0 * kb)])
	var late := t >= SHOT[3] - 1e-6
	var cu := {"u_cv_backk": 1.0 * (1.0 - kb), "u_cv_key_dir": kd, "u_cv_hatchk": HATCH_K0 * (M4K["hatchK"] if late else 1.0)}
	S.set_mat("rooma_carve_fixtures", cu.duplicate())
	var cf := cu.duplicate(); cf["u_cv_glow"] = glow; cf["u_cv_gain"] = gain; S.set_mat("rooma_carve_functions", cf)
	S.set_mat("rooma_carve_functions_floor", {"uGlow": glow, "uGain": gain})
	S.set_mat("rooma_slab_hatchback", {"opacity": M4K["backHatch"] if late else 1.0})
	# Jade colours the slab as she runs across (one paint sphere per frame: build.js resets every lp per frame); the 一 beam leaves the
	# slab's material for the pier's at RUN - 0.05
	var ls := []
	for i in 8: ls.append([0.0, 0.0, 0.0, -1.0])
	var lsw := 30.0
	if t >= RA5["RUN"] - 0.05:
		var s := jade_live(t, "hand_r") if LIVE != null else hero("jade", tc)   # (ms) the paint front = her pencil hand (live), not the old sprint path
		var along := Cue.clamp01((s[2] - RA5["LAND"][1]) / (RA5["HINGE"][1] - RA5["LAND"][1])); var c := Cue.smooth(RA5["RUN"] - 0.05, RA5["RUN"] + 0.3, t)
		var reach := 1.0 if LIVE == null else Cue.clamp01((s[2] - (RA5["LAND"][1] - 24.0)) / 24.0)   # (ms) live: no paint until her hand reaches the plank foot
		ls[0] = [RA5["LAND"][0], 2.0, RA5["LAND"][1], maxf(1e-3, (10.0 + 22.0 * c) * reach + (LEN + 36.0) * along)]; lsw = 14.0
	var paint := {"uLS": ls, "uLSW": lsw}
	for k in ["rooma_strut_bar", "rooma_carve_fixtures", "rooma_carve_functions"]: S.set_mat(k, paint.duplicate())
	if t >= RA5["RUN"] - 0.05: S.set_mat("rooma_slab_beam", {"color": PIER_COL, "uLS": _ls_empty(), "uLSW": 30.0})
	else: S.set_mat("rooma_slab_beam", {"color": SLAB_COL, "uLS": ls, "uLSW": lsw})
	S.set_visible("rooma_pad", tc >= float(RA5["SLASH"][0]) + 0.04 + RA5["RISE"]); S.set_visible("rooma_pad2", tc >= float(RA5["SLASH"][0]) + 0.04 + RA5["RISE"])
	# crystals: the receiver lit when the beam reaches it (flickers with the firefly), the strut crystal lit from FUN + HOP[0]
	S.set_mat("rooma_recv_gem", {"emissive": _sc3(GEM_COL, 3.5 * float(P["recvLit"]))})
	S.set_mat("rooma_strut_gem", {"emissive": _sc3(GEM_COL, 3.5 * float(P["strutLit"]))})
	var rp := _ring(P["recvC"], [0.0, 0.0, -1.0], tc - tR, 0.7, 1.4 * 4.6)
	if tc >= RA5["RESUME"]: rp = _ring(P["recvC"], [0.0, 0.0, -1.0], tc - RA5["RESUME"], 0.5, 1.1 * 4.6)   # it holds
	if not rp.is_empty(): S.set_visible("rooma_recv_pulse", true); S.set_matrix("rooma_recv_pulse", rp["m"]); S.set_mat("rooma_recv_pulse", {"opacity": rp["o"]})
	var h0: float = RA5_FUN + RA5["HOP"][0]
	var sp := _ring(P["crysC"], [0.0, 1.0, 0.0], tc - RA5_FUN - RA5["HOP"][0], 0.45, 1.0 * 6.5)   # (the engine's float order: tc - FUN - HOP[0])
	if not sp.is_empty() and vis["slab_strut"] and vis["slab_leaf"]: S.set_visible("rooma_strut_pulse", true); S.set_matrix("rooma_strut_pulse", sp["m"]); S.set_mat("rooma_strut_pulse", {"opacity": sp["o"]})
	# the gate: lamps light one by one (LIT base: Jade), the field flashes with them and opens as Jade reaches it
	var flick: float = P["flick"]
	for k in 3:
		var L: float = RA5["LAMPS"][k]
		S.set_mat("rooma_gate_lamp%d" % k, {"emissive": _sc3(LAMP_COL, maxf(1.0, 4.0 * Cue.smooth(L, L + 0.03, tc) * flick))})
	var open := Cue.smooth(tGate - 0.3, tGate + 0.04, t)
	S.set_visible("rooma_gate_field", open < 0.999); S.set_mat("rooma_gate_field", {"uT": t, "uOpen": open, "uFlash": 0.6 * Cue.pulse(tc, RA5["LAMPS"], 0.1)})
	# the conduit dashes run once the receiver is lit
	var lit: bool = float(P["recvLit"]) > 0.0
	S.set_inst("rooma_conduit", {"n": 0, "m": RoomA.conduit_xf(tc * 40.0 if lit else 0.0, 1.0 if lit else 0.6)})
	S.set_mat("rooma_conduit", {"color": _sc3(CONDUIT_LIT, 2.2) if lit else CONDUIT_COL})
	S.set_mat("rooma_socket_ring", {"opacity": (0.45 + 0.4 * pow(sin(tc * 8.0), 2)) if tc < RA5["RISE_R"] else 0.3})
	# the plate: down + lit while Charlie stands on it (engine charlie track)
	var cs := hero("charlie", tc)
	var held := tc >= RA5["LAND_T"] - 0.02 and tc < RA5["OFFPLATE"] + 0.1 and Vector2(cs[0] - RA5["PLATE"][0], cs[2] - RA5["PLATE"][1]).length() < 9.0
	S.set_matrix("rooma_plate_slab", M4.mul(ra_piv["plate"]["w"], M4.translation(0.0, 0.6 if held else 1.5, 0.0)))
	for k in 4: S.set_mat("rooma_plate_edge%d" % k, {"color": _sc3(EDGE_HELD, 3.0) if held else EDGE_COL})
	# the amp: lens colour (charging, full on the chord), the power stripe once plugged in
	S.set_mat("rooma_amp_lensglass", {"color": _sc3(LENS_COL, lens_k(tc))})
	S.set_mat("rooma_amp_stripe", {"emissive": _sc3(STRIPE_COL, (1.4 + 2.5 * Cue.pulse(tc, LZ_HITS, 0.12)) if tc >= LZ["plug"] else 0.0)})

static func _fx_obj(id: String) -> bool: return id.begins_with("rooma_cable") or id.begins_with("rooma_string") or id.begins_with("rooma_fx45")

## Crystal.pulse(age, axis, dur, size): the ring at the crystal centre facing axis (Object3D.lookAt: +z -> axis), scale r size (1.4 + 5u), opacity (1-u)^2
func _ring(c: Array, axis: Array, age: float, dur: float, rsize: float) -> Dictionary:
	if age < 0.0 or age > dur: return {}
	var u := age / dur; var sc := rsize * (1.4 + 5.0 * u)
	var z := _nrm3(axis); var x := [z[2], 0.0, -z[0]]   # up (0,1,0) x z
	if x[0] * x[0] + x[2] * x[2] == 0.0: z = _nrm3([z[0], z[1], z[2] + 0.0001]); x = [z[2], 0.0, -z[0]]
	x = _nrm3(x); var y := [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]]
	return {"m": [x[0] * sc, x[1] * sc, x[2] * sc, 0.0, y[0] * sc, y[1] * sc, y[2] * sc, 0.0, z[0] * sc, z[1] * sc, z[2] * sc, 0.0, c[0], c[1], c[2], 1.0], "o": (1.0 - u) * (1.0 - u)}

static func _ls_empty() -> Array:
	var a := []
	for i in 8: a.append([0.0, 0.0, 0.0, -1.0])
	return a
## linear colours (C3.hex = THREE.Color linear)
var GEM_COL: Array = C3.hex("#ff5fd2"); var LAMP_COL: Array = C3.hex("#ffd27a"); var CONDUIT_COL: Array = C3.hex("#5a4a55"); var CONDUIT_LIT: Array = C3.hex("#ff9ae6")
var EDGE_COL: Array = C3.hex("#5a5048"); var EDGE_HELD: Array = C3.hex("#ffe7a8"); var LENS_COL: Array = C3.hex("#ff5fd2"); var STRIPE_COL: Array = C3.hex("#ff6a00")
var PIER_COL: Array = C3.hex("#3a3a42"); var SLAB_COL: Array = C3.hex("#ff5a4e")

## k08b.js beamAt (r5: a = the shot's r5.beam; on in the LZ insert + A3 only): the cone from bs (high, upper left) to be (behind / left of
## the target), apex radius 0 -> 0.16 d, uAmt 0.9 a. Placed from this pass's camera (pos -> target) like the engine.
func _sunbeam(S, c: Dictionary) -> void:
	if not ctx_has_beam: return
	var a := float(c["look"].get("r5", {}).get("beam", 0.0))
	S.set_visible("k8beam", a > 0.0)
	if a <= 0.0: return
	var p: Array = c["p"]; var tg: Array = c["target"]
	var bf := _nrm3([tg[0] - p[0], 0.0, tg[2] - p[2]]); var br := _nrm3([-bf[2], 0.0, bf[0]])   # bf x up
	var d := Vector3(p[0] - tg[0], p[1] - tg[1], p[2] - tg[2]).length()
	var be := _add3(_add3(tg, _sc3(bf, 0.35 * d)), _sc3(br, -0.25 * d)); be[1] = tg[1] - 25.0
	var bs := _add3(_add3(be, _sc3(br, -1.6 * d)), _sc3(bf, 0.8 * d)); bs[1] = be[1] + 2.2 * d
	var L := Vector3(bs[0] - be[0], bs[1] - be[1], bs[2] - be[2]).length()
	var z := _nrm3(_sub3(be, bs)); var x := _nrm3([z[2], 0.0, -z[0]]); var y := [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]]
	var w := 0.16 * d
	S.set_matrix("k8beam", [x[0] * w, x[1] * w, x[2] * w, 0.0, y[0] * w, y[1] * w, y[2] * w, 0.0, z[0] * L, z[1] * L, z[2] * L, 0.0, bs[0], bs[1], bs[2], 1.0])
	S.set_mat("k8beam", {"uAmt": 0.9 * a})
var ctx_has_beam := false
