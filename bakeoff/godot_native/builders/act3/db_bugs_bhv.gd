extends "res://builders/act3/stage_fx_bhv.gd"
## Act-3 behaviour module "db_bugs_bhv" (unit FXB, DANCE BATTLE first pass: bakeoff/godot_native/out/db/DANCE_BRIEF.md,
## engine/checkpoints/native_battle_fxb.md "DANCE"). Owns the stage FX objects (stfx_*: the five voxel bugs + glitch twins, the
## checker floor, the spot cones / pools; built by stfx_w.gd) for t >= DB_T0 (110.45, the T1 cut); stage_fx_bhv keeps t < DB_T0
## untouched (this module writes nothing there). Reuses stage_fx_bhv's creature port (bugs.js ANIMS + upright stance + r5 glitch).
##   A 110.45-112.066  bugs idle in their row (BUGB), small hops OFF the beat (per-bug jitter), glitch .3
##   B 112.066-113.683 BUGS' ROUND: each bug its glitch loop ('bug' anim) half a beat off, plus one solo accent on its own off-beat
##                     (SOLO: hop + pop + whole-body glitch): firefly OFF BEAT, beetle LOOP, moth MISS (late), ladybug GLITCH,
##                     caterpillar LAG (last, behind the bar). glitch .45
##   C 113.683-116.915 'dance', phase pulled from off-beat to ON the beat (per-bug lock curve, staggered over bars 69-70); the glitch
##                     duty falls with the lock (.4 -> .03); the checker floor fades with it
##   D 116.915-119.0   all on the beat, solid (no glitch); the row hops +DX toward the party on the bar line (one line), faces turn to
##                     the camera side; the CATERPILLAR TRIPS on 117.72 (falls flat: stance -> crawl, slam, glitch burst), lies
##                     there, gets up 118.5-118.85. --db_notrip 1 (cmdline user arg, or ctx db_notrip) = it never trips.
##   spots cones + pools on the three heroes (battle lamps, as the stage T1 formula) pulsing on the beat as the sync rises
##   anchors   S.glob["db_bug_anchors"] = {bug: [x, y, z]} (world point ~4 u above the highest part) + S.glob["db_bug_solo"]
## Hero positions for the pools: S.glob["db_hero_pos"] {jade|charlie|max: [x, y, z]} if an earlier module (W) writes it, else PARTY.

const ST = preload("res://builders/act3/st_bhv.gd")
const DB_T0 := 110.45
const DB_END := 119.02
const BAR := [110.45, 112.066, 113.683, 115.303, 116.915, 118.525]
const TRIP := 117.72
const UP := [118.5, 118.85]
const DX := 30.0                           # D: the row closes up toward the party
const D_HOP := [116.915, 117.2]
const SOLO := {"firefly": 112.268, "beetle": 112.673, "moth": 113.13, "ladybug": 113.482, "caterpillar": 113.6}
const RATING := {"firefly": "OFF BEAT", "beetle": "LOOP", "moth": "MISS", "ladybug": "GLITCH", "caterpillar": "LAG"}
const OFF := {"firefly": 0.5, "beetle": 0.42, "moth": 0.6, "ladybug": 0.5, "caterpillar": 0.7}   # beat offset while off-beat
const LOCK := {"firefly": [113.683, 114.7], "beetle": [113.9, 115.0], "moth": [114.2, 115.4], "ladybug": [114.5, 115.6], "caterpillar": [114.9, 116.3]}

var notrip := false
var rig_bugs := false     # --db_rig_bugs 1 / ctx db_rig_bugs: the rigged humanoid bug dancers (RIG/CAST) are drawn: hide the voxel bugs + glitch twins (timing / anchors still published)
var _boff := 0.0
var _trip := 0.0
var _orig_hero := {}

func setup(c: Dictionary) -> void:
	super.setup(c)
	notrip = str(c.get("db_notrip", "0")).to_lower() in ["1", "true"]
	rig_bugs = str(c.get("db_rig_bugs", "0")).to_lower() in ["1", "true"]
	var a := OS.get_cmdline_user_args()
	for i in a.size():
		if a[i] == "--db_notrip" and i + 1 < a.size(): notrip = a[i + 1] == "1"
		if a[i] == "--db_rig_bugs" and i + 1 < a.size(): rig_bugs = a[i + 1] == "1"

func covers() -> Array: return ids

func beat_at(t: float) -> float: return beats.beat_at(t) + _boff

static func lock_k(b: String, t: float) -> float:
	var L: Array = LOCK[b]; return sstep(L[0], L[1], t)

## the caterpillar's trip amount 0..1 (0 = upright)
func trip_k(t: float) -> float:
	if notrip or t < TRIP: return 0.0
	var fall := Cue.clamp01((t - TRIP) / 0.13); fall = fall * fall                       # accelerating fall
	var up := sstep(UP[0], UP[1], t)
	return fall * (1.0 - up)

func db_state(b: String, t: float) -> Dictionary:
	var p := bugb(b); var bt: float = beats.beat_at(t); var i := BUG_NAMES.find(b)
	var s := {"x": p[0], "y": p[1], "z": p[2], "pose": "idle", "t": t, "facing": 1.0, "rotY": Y3, "boff": 0.0, "glitch": 0.0}
	var seedf := float(i + 1)
	if t < BAR[1]:                                                       # A: idle, off-beat jitter hops
		var ph: float = bt + 0.5 + 0.08 * sin(seedf * 3.1)
		s["y"] = p[1] + 1.6 * pow(absf(sin(PI * ph)), 6.0) * (0.6 + 0.4 * R.hash2(floorf(ph), seedf, 4.0))
		s["glitch"] = 0.3
	elif t < BAR[2]:                                                     # B: the bugs' round
		s["pose"] = "bug"; s["boff"] = OFF[b]; s["glitch"] = 0.45
		var ts: float = SOLO[b]; var u := (t - ts) / 0.3
		if u >= 0.0 and u <= 1.0:
			s["y"] = p[1] + 10.0 * sin(PI * u); s["scale"] = 1.0 + 0.18 * sin(PI * minf(1.0, u * 1.6)); s["glitch"] = 0.85
			if b == "moth": s["y"] = p[1] + 16.0 * sin(PI * u)
	else:                                                                # C / D: dance, phase locking in
		var k := lock_k(b, t)
		s["pose"] = "dance"; s["boff"] = OFF[b] * (1.0 - k)
		s["glitch"] = 0.03 + 0.37 * (1.0 - k) if t < BAR[4] else 0.0
		if t >= BAR[4]:
			var hu := sstep(D_HOP[0], D_HOP[1], t)
			s["x"] = p[0] + DX * hu; s["y"] = p[1] + 8.0 * sin(PI * hu)
			s["rotY"] = Y3 + (-0.65) * hu
		if b == "caterpillar":
			var tk := trip_k(t)
			if tk > 0.0:
				s["trip"] = tk
				if t < TRIP + 0.45: s["glitch"] = 0.7                       # the glitch burst on the slam
				elif t < UP[1]: s["glitch"] = 0.25
				if tk > 0.6: s["pose"] = "idle"; s["blink"] = 0.75
	if b == "firefly": s["y"] = float(s["y"]) + 1.5 * sin(t * 2.7)
	return s

# ------------------------------------------------------------------ trip: blend the upright stance toward the crawl pose
func anim_bug(b: String, Rg: Dictionary, o: Dictionary) -> Dictionary:
	var A := super.anim_bug(b, Rg, o)
	if b != "caterpillar" or _trip <= 0.0: return A
	var o2 := o.duplicate(); o2["stance"] = "crawl"
	var F: Dictionary = super.anim_bug(b, Rg, o2)["J"]; var J: Dictionary = A["J"]
	for n in J:
		if not F.has(n): continue
		for k in ["p", "r"]:
			for c in 3: J[n][k][c] = lerpf(J[n][k][c], F[n][k][c], _trip)
	# the slam: a little bounce off the floor after impact
	var ts := float(o["t"]) - TRIP
	if ts > 0.13 and ts < 0.6: J["_root"]["p"][1] += 1.6 * maxf(0.0, exp(-(ts - 0.13) * 8.0) * sin((ts - 0.13) * 22.0)) * _trip
	return A

# ------------------------------------------------------------------ per frame
func update(t: float, S) -> void:
	last = {}
	if src == "off" or t < DB_T0 - 1e-6 or t >= DB_END: return
	for id in ids: S.set_visible(id, false)
	var anchors := {}
	for b in BUG_NAMES:
		var s := db_state(b, t)
		last[b] = s
		_boff = float(s["boff"]); _trip = float(s.get("trip", 0.0))
		_pose_bug(S, b, s)
		_boff = 0.0; _trip = 0.0
		anchors[b] = _anchor(S, b)
		if rig_bugs:
			for id in S.objs:
				if str(id).begins_with("stfx_%s_" % BK[b]): S.set_visible(id, false)
	S.glob["db_bug_anchors"] = anchors
	S.glob["db_bug_solo"] = {"t": SOLO, "rating": RATING}
	S.glob["db_bug_timing"] = timing_table()
	# ---- checker floor under the row: flickers in A-B, fades as the sync rises (gone by the D bar line)
	var beat: float = beats.beat_at(t); var e8 := int(floor(beat * 2.0))
	var fade := 1.0 - sstep(BAR[2], BAR[4], t)
	var on := (int(floor(t * 30.0)) * 13) % 7 != 0
	var kc := (0.55 + 0.25 * float(e8 % 2)) * fade * (1.0 if on else 0.2)
	if kc > 0.02:
		S.set_visible("stfx_checker", true); S.set_mat("stfx_checker", {"opacity": kc})
		S.set_matrix("stfx_checker", M4.trs(1358.0 + DX * 0.5 * sstep(D_HOP[0], D_HOP[1], t), TOP + 0.25, 496.0, -PI / 2.0, 0.0, 0.0, 1.45, 0.55 + 0.02 * float(e8 % 2), 1.0))
	# ---- spots
	var hp = S.glob.get("db_hero_pos", null)
	for i in 3: _db_spot(S, i, t, hp)

## the shared timing table (also out/db/bug_timing.json via tools/db_bugs_test.gd): CAST drives the rigged bug dancers on these times
func timing_table() -> Dictionary:
	return {"bars": BAR, "phases": {"A_idle_offbeat": [BAR[0], BAR[1]], "B_bugs_round": [BAR[1], BAR[2]], "C_lock_in": [BAR[2], BAR[4]], "D_all_on_beat": [BAR[4], DB_END]},
		"solo": SOLO, "solo_dur": 0.3, "rating": RATING, "beat_offset_offbeat": OFF, "lock": LOCK,
		"d_hop": D_HOP, "d_dx": DX, "trip": {"bug": "caterpillar", "t": TRIP, "fall_dur": 0.13, "down_until": UP[0], "up_by": UP[1], "notrip_flag": "--db_notrip 1"},
		"unsynced_look": "voxel fallback: checker glitch duty per frame; rigged dancers: grey/graphite = unsynced (no full-body checker, art_direction_half2_world 4.3)"}

func _anchor(S, b: String) -> Array:
	var pre := "stfx_%s_" % BK[b]; var top := -1e9; var sx := 0.0; var sz := 0.0; var n := 0
	for id in S.objs:
		if not str(id).begins_with(pre) or not S.objs[id].get("v", false) or not S.objs[id].has("m"): continue
		var m: Array = S.objs[id]["m"]; top = maxf(top, m[13]); sx += m[12]; sz += m[14]; n += 1
	if n == 0: return []
	return [sx / n, top + 4.0, sz / n]

func _db_hero(n: String, hp) -> Array:
	if hp != null and hp.has(n): return hp[n]
	var p: Array = PARTY[n]; return [p[0], TOP, p[1]]   # (= db_bhv.hero_spot_pos: PARTY at the mesa top)

## W's db_bhv.spot_at(t, i) (= st_bhv.spot_at(110.5, ...) battle-line spot, k x (1 + .35 beat pulse eased in over bar 69)), on the
## hero position (S.glob db_hero_pos if given, else db_bhv.hero_spot_pos = PARTY)
func _db_spot(S, i: int, t: float, hp) -> void:
	var n: String = HERO_ORDER[i]; var b := _db_hero(n, hp)
	var sp: Dictionary = ST.spot_at(110.5, i, b, 0.25, 0.0)
	if float(sp.get("k", 0.0)) <= 0.0: return
	var k := 1.0 + 0.35 * beat_pulse(t, 0.12) * Cue.smooth(BAR[2], BAR[2] + 0.8, t)
	var lamp: Array = sp["lamp"]; var aim: Array = sp["aim"]
	var d := Vector3(aim[0] - lamp[0], aim[1] - lamp[1], aim[2] - lamp[2]); var ln := d.length(); d = d / ln
	var q := _quat_unit(Vector3(0, -1, 0), d)
	var col := C3.hex(SPOT_COL[i])
	var cid := "stfx_cone%d" % i; var pid := "stfx_pool%d" % i
	S.set_visible(cid, true); S.set_matrix(cid, M4.compose(lamp[0], lamp[1], lamp[2], q, 1.15, ln / 170.0, 1.15))
	S.set_mat(cid, {"color": C3.mul(col, 0.8), "opacity": float(sp["cone_op"]) * minf(k, 1.2)})
	var pp: Array = sp["pool_pos"]
	S.set_visible(pid, true); S.set_matrix(pid, M4.trs(pp[0], pp[1], pp[2], -PI / 2.0, 0.0, 0.0))
	S.set_mat(pid, {"color": C3.lerp(col, [1.0, 1.0, 1.0], 0.1), "opacity": minf(1.0, float(sp["pool_op"]) * k)})
