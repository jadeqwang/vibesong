extends RefCounted
## Native port of the act-3 turn heroes' ROOT paths (x, z) 81.62-86.6 as the engine builds them with
## ?walk=mix&phys=r15 (engine/src/scenes/act3/turn.js setup: MotionTrack.land().follow(walkPaths44) = the "base" track, then
## core/motion/walkMix.js mixSetup: mocapTrack view = base blended over 0.3 s into root15 (the GVHMR take's own travel, stride
## factor S + heading th2 solved so it reaches PH15.end at 86.4; Jade's flights at constant horizontal velocity)).
## Everything is computed at setup from the formulas + the take data (engine/assets/mocap/mocapMix/mix_rig.json: traj, strikes,
## contacts, the pelvis-height column for the r15 crouch knots). Constants read off the engine (figure units: model pivots x
## figscale 1.3; designPerMetre from the clip library meta) are listed in UNIT / DPM.
## Used by look_bhv.gd (the v44 orbit camera's party anchor, Jade's focus) and available to other modules: root(n, t) -> [x, z].
const Cue = preload("res://addons/playthru/behaviour/cue.gd")

const DT := 1.0 / 240.0                      # MotionTrack fixed step
const H := ["jade", "charlie", "max"]
## engine constants (read off the engine page, tools/eng_anchor.mjs): MotionFigure.unit = rs * scale (model pivot / 45.5 x 1.3)
const UNIT := {"jade": 0.7657549268041197, "charlie": 0.7515677069402247, "max": 0.6717983119950518}
const DPM := 48.8197                         # R.clips.meta.designPerMetre (motion library)
## turn.js
const STAND_C := 205.0
const APEX_C := [68.0, 68.0]
const LAND_J := 81.6
const LAND_C := 81.8
const ZOF := {"jade": 0.0, "charlie": -7.0, "max": 7.0}
const RECOVER := {"jade": 0.24, "charlie": 0.28, "max": 0.32}   # LANDO[n].recover (tail 0)
const HEADING := {"jade": 40.0, "charlie": 30.0, "max": 40.0}     # MotionTrack heading (deg)
const V44 := {"go": {"jade": 82.294, "max": 82.294, "charlie": 82.706}, "mps": {"jade": 1.46, "charlie": 1.66, "max": 1.68}, "fz": {"jade": 16.0, "charlie": 0.0, "max": -16.0}}
const UNTIL := 86.6
## walkMix.js
const MX := {"jade": {"clip": "mx_jade", "rate": [0.6, 1.9]}, "charlie": {"clip": "mx_charlie", "rate": [0.6, 1.7]}, "max": {"clip": "mx_max", "rate": [0.6, 1.7]}}
const LEAD := 0.25
const FADE := 0.3
const MX_END := 86.6
const PH_HEROES := ["jade"]
const PH_MINAIR := 8
const PH15 := {"Tair": 0.40, "Tpush": 0.17, "Tabs": 0.12, "minHop": 3, "tE": 86.4, "S": [0.5, 2.8],
	"end": {"jade": [292.0, -21.0], "charlie": [239.0, -5.0], "max": [206.0, 17.0]}}
const NJ := 11
const DYI := NJ * 4 + 1
const ROW := NJ * 4 + 3 + 2 + 2

var beats    # PlaythruCue.Beats
var imp := 0.0
var R := {}  # n -> per-hero data

static func smooth01(x: float) -> float:
	x = minf(1.0, maxf(0.0, x)); return x * x * (3.0 - 2.0 * x)
static func smooth(a: float, b: float, x: float) -> float: return Cue.smooth(a, b, x)
static func wrap_pi(a: float) -> float: return atan2(sin(a), cos(a))
static func jround(x: float) -> float: return floor(x + 0.5)   # JS Math.round

func _init(beat_grid, clips_path: String) -> void:
	beats = beat_grid
	imp = Cue.snap(80.815, 30.0)
	var lib: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(clips_path))["clips"]
	var land := {"jade": chute_x(LAND_J + 0.02) + 9.0, "charlie": STAND_C, "max": chute_x(LAND_J + 0.02) - 10.0}
	var w_land := {"jade": LAND_J + 0.02, "charlie": LAND_C, "max": LAND_J + 0.02}
	var M := DPM * float(UNIT["jade"])
	for n in H:
		var r := {"n": n, "unit": float(UNIT[n]), "land": land[n]}
		_build_base(r, float(w_land[n]), M)
		_build_view(r, lib[MX[n]["clip"]])
		R[n] = r

func chute_x(t: float) -> float: return APEX_C[0] + (STAND_C - APEX_C[0]) * smooth(imp, LAND_C, t)

# ------------------------------------------------------------------ base MotionTrack: land (in place) then follow(walkPaths44)
func _path(r: Dictionary, t: float) -> Array:
	var n: String = r["n"]; var a: float = r["a"]; var v: float = r["v"]; var RAMP := 0.5
	var u := (t - a) / RAMP; var dx := 0.0
	if u <= 0.0: dx = 0.0
	elif u < 1.0: dx = v * RAMP * (u * u * u - u * u * u * u / 2.0)
	else: dx = v * RAMP * 0.5 + v * (t - a - RAMP)
	var z0: float = ZOF[n]
	return [float(r["land"]) + dx, z0 + (float(V44["fz"][n]) - z0) * smooth(a, float(r["go"]) + 1.4, t)]

func _build_base(r: Dictionary, t0: float, M: float) -> void:
	var n: String = r["n"]
	var X := PackedFloat64Array(); var Z := PackedFloat64Array()
	var t := t0; var x: float = r["land"]; var z: float = ZOF[n]
	var nR := int(jround(float(RECOVER[n]) / DT))
	for i in nR: X.append(x); Z.append(z); t += DT
	var tF := t
	r["tF"] = tF
	r["go"] = maxf(float(V44["go"][n]), tF + 0.14); r["a"] = float(r["go"]) - 0.12; r["v"] = float(V44["mps"][n]) * M
	var nf := maxi(1, int(jround((UNTIL - t) / DT)))
	for i in nf:
		var p := _path(r, t); X.append(p[0]); Z.append(p[1]); t += DT
	r["t0"] = t0; r["t1"] = t; r["X"] = X; r["Z"] = Z
	# heading at the mocap view's start: the follow only turns once the path moves (v > 4 u/s); before that it keeps the landing heading
	r["h0"] = HEADING[n] * PI / 180.0

## MotionTrack.state(t) x / z (linear between the 240 Hz samples, clamped)
func base_xz(r: Dictionary, t: float) -> Array:
	var X: PackedFloat64Array = r["X"]; var Z: PackedFloat64Array = r["Z"]; var ns := X.size()
	var f := minf(ns - 1, maxf(0.0, (t - float(r["t0"])) / DT)); var i := mini(ns - 2, int(floor(f))); var a := maxf(0.0, minf(1.0, f - i))
	return [X[i] + (X[i + 1] - X[i]) * a, Z[i] + (Z[i + 1] - Z[i]) * a]

# ------------------------------------------------------------------ monotone cubic (walkMix.js monotone)
static func mono_make(K: Array) -> Dictionary:
	var n := K.size(); var d := []; var m := []
	m.resize(n); m.fill(0.0)
	for i in n - 1: d.append((float(K[i + 1][1]) - float(K[i][1])) / (float(K[i + 1][0]) - float(K[i][0])))
	m[0] = d[0]; m[n - 1] = d[n - 2]
	for i in range(1, n - 1): m[i] = 0.0 if d[i - 1] * d[i] <= 0.0 else (d[i - 1] + d[i]) / 2.0
	for i in n - 1:
		if d[i] == 0.0: m[i] = 0.0; m[i + 1] = 0.0; continue
		var a: float = m[i] / d[i]; var b: float = m[i + 1] / d[i]; var s := a * a + b * b
		if s > 9.0:
			var tt := 3.0 / sqrt(s); m[i] = tt * a * d[i]; m[i + 1] = tt * b * d[i]
	return {"K": K, "m": m}
static func mono_at(g: Dictionary, x: float) -> float:
	var K: Array = g["K"]; var m: Array = g["m"]; var n := K.size()
	if x <= float(K[0][0]): return float(K[0][1]) + m[0] * (x - float(K[0][0]))
	if x >= float(K[n - 1][0]): return float(K[n - 1][1]) + m[n - 1] * (x - float(K[n - 1][0]))
	var i := 0
	while x > float(K[i + 1][0]): i += 1
	var h := float(K[i + 1][0]) - float(K[i][0]); var t := (x - float(K[i][0])) / h; var t2 := t * t; var t3 := t2 * t
	return (2.0 * t3 - 3.0 * t2 + 1.0) * float(K[i][1]) + (t3 - 2.0 * t2 + t) * h * m[i] + (-2.0 * t3 + 3.0 * t2) * float(K[i + 1][1]) + (t3 - t2) * h * m[i + 1]
## the warp W.f: the monotone spline, or (physWarp15) a constant-rate flight segment lin = [t0, tL, u0, u1, T]
static func warp_at(W: Dictionary, t: float) -> float:
	var L = W.get("lin")
	if L != null and t >= float(L[0]) and t <= float(L[1]): return float(L[2]) + (float(L[3]) - float(L[2])) * (t - float(L[0])) / float(L[4])
	return mono_at(W["g"], t)
static func warp_inv(W: Dictionary, u: float, lo: float, hi: float, it: int) -> float:
	for k in it:
		var m := (lo + hi) / 2.0
		if warp_at(W, m) < u: lo = m
		else: hi = m
	return (lo + hi) / 2.0

# ------------------------------------------------------------------ the walkMix mocap view + root15
static func _air_runs(C: Dictionary, N: int, min_len: int) -> Dictionary:
	var air := []
	for i in N:
		var inc := false
		for sd in ["R", "L"]:
			for ab in C["contacts"][sd]:
				if i >= int(jround(float(ab[0]) * (N - 1))) and i < int(jround(float(ab[1]) * (N - 1))): inc = true
		air.append(not inc)
	var runs := []; var i := 0
	while i < N:
		if air[i]:
			var j := i
			while j + 1 < N and air[j + 1]: j += 1
			if j - i + 1 >= min_len: runs.append([i, j])
			i = j
		i += 1
	return {"runs": runs, "air": air}

func _beat_warp(C: Dictionary, tA: float, tEnd: float, rate: Array) -> Dictionary:
	var K := [[tA, 0.0]]; var tPrev := tA; var bPrev := -1e9
	for s in C["strikes"]:
		var st := float(s["t"])
		var tn := tPrev + (st - float(K[-1][1]))
		var b := jround(beats.beat_at(tn) / 1.0) * 1.0
		if b <= bPrev: b = bPrev + 1.0
		var tb: float = beats.beat(b)
		var rt := (st - float(K[-1][1])) / (tb - float(K[-1][0]))
		if rt < float(rate[0]) or rt > float(rate[1]) or tb <= float(K[-1][0]) + 0.12: continue
		if tb > tEnd + 0.4: break
		K.append([tb, st]); tPrev = tb; bPrev = b
	var L: Array = K[-1]; K.append([float(L[0]) + 1.0, float(L[1]) + 1.0])
	return {"g": mono_make(K), "K": K, "lin": null}

func _phys_warp15(W: Dictionary, C: Dictionary, dy: PackedFloat32Array, fps: float, N: int) -> void:
	var ar := _air_runs(C, N, PH_MINAIR); var air: Array = ar["air"]
	for run in ar["runs"]:
		var i0: int = run[0]; var i1: int = run[1]
		var u0 := i0 / fps; var u1 := (i1 + 1) / fps; var tL := warp_inv(W, u1, 70.0, 100.0, 60); var T: float = PH15["Tair"]; var t0 := tL - T
		var ib := i0 - 1
		for i in range(i0 - 1, maxi(0, i0 - 1 - int(jround(0.35 * fps))) - 1, -1):
			if dy[i] < dy[ib]: ib = i
		var ia := i1 + 1
		for i in range(i1 + 1, mini(N - 1, i1 + 1 + int(jround(0.25 * fps))) + 1):
			if air[i]: break
			if dy[i] < dy[ia]: ia = i
		var ub := ib / fps; var ua := ia / fps; var tb := t0 - float(PH15["Tpush"]); var ta := tL + float(PH15["Tabs"])
		var K := []
		for k in W["K"]:
			if (float(k[0]) < tb - 0.08 or float(k[0]) > ta + 0.08) and (float(k[1]) < ub or float(k[1]) > ua): K.append(k)
		K.append([tb, ub]); K.append([t0, u0]); K.append([tL, u1]); K.append([ta, ua])
		K.sort_custom(func(p, q): return float(p[0]) < float(q[0]))
		W["g"] = mono_make(K); W["K"] = K; W["lin"] = [t0, tL, u0, u1, T]

func _build_view(r: Dictionary, C: Dictionary) -> void:
	var n: String = r["n"]; var unit: float = r["unit"]
	var fps := float(C["fps"]); var N := int(C["n"])
	var tA: float = float(r["go"]) - LEAD
	var W := _beat_warp(C, tA, MX_END, MX[n]["rate"])
	if n in PH_HEROES:
		var dy := PackedFloat32Array()
		for i in N: dy.append(float(C["frames"][i][DYI]))
		_phys_warp15(W, C, dy, fps, N)
	r["W"] = W; r["fps"] = fps; r["N"] = N; r["tA"] = tA
	var TR := []
	for q in C["traj"]: TR.append([float(q[0]), float(q[1]), float(q[2])])
	r["TR"] = TR
	var TS := [PackedFloat64Array(), PackedFloat64Array()]
	for k in 2:
		var sg := 8.0; var RR := 24
		for i in N:
			var a := 0.0; var w := 0.0
			for j in range(-RR, RR + 1):
				var q: Array = TR[maxi(0, mini(N - 1, i + j))]; var g := exp(-0.5 * pow(j / sg, 2.0))
				a += g * float(q[k]); w += g
			TS[k].append(a / w)
	r["TS"] = TS
	# th: the take's overall travel onto the base path's (or the base heading for short travel)
	var s0 := base_xz(r, tA); var s1 := base_xz(r, minf(MX_END, float(r["t1"])))
	var tauEnd := tau(r, MX_END)
	var p0 := traj_at(r, 0.0); var p1 := traj_at(r, tauEnd)
	var dm := [p1[0] - p0[0], p1[1] - p0[1]]; var db := [s1[0] - s0[0], s1[1] - s0[1]]
	var mlen := Vector2(dm[0], dm[1]).length() * unit
	var mlen_d := sqrt(dm[0] * dm[0] + dm[1] * dm[1]) * unit; var dbl := sqrt(db[0] * db[0] + db[1] * db[1])
	mlen = mlen_d
	var th: float
	if mlen > 0.25 * dbl and mlen > 8.0: th = atan2(db[1], db[0]) - atan2(dm[1], dm[0])
	else:
		th = wrap_pi(float(r["h0"]) - p0[2])
		# the base heading is the landing heading only while the path has not moved yet (true for this staging)
		if absf(_path(r, tA + 0.02)[0] - _path(r, tA - 0.02)[0]) > 1e-9 or float(r["a"]) < tA: push_warning("walk_root: %s base heading at tA not the landing heading" % n)
	r["th"] = th
	# root15: stride factor S and heading th2 so the root reaches PH15.end at tE
	var P0 := s0; var q0 := sm_at(r, 0.0)
	r["P0"] = P0; r["p0"] = p0; r["q0"] = q0
	var tuE := tau(r, float(PH15["tE"])); var E: Array = PH15["end"][n]; var S := 1.0; var th2 := th
	var qE := sm_at(r, tuE); var pE := traj_at(r, tuE)
	var Lq := [qE[0] - q0[0], qE[1] - q0[1]]; var sg2 := [(pE[0] - qE[0]) - (p0[0] - q0[0]), (pE[1] - qE[1]) - (p0[1] - q0[1])]
	var G := [(float(E[0]) - P0[0]) / unit, (float(E[1]) - P0[1]) / unit]
	for k in 6:
		var c := cos(th2); var s := sin(th2)
		var Hh := [G[0] - (c * sg2[0] - s * sg2[1]), G[1] - (s * sg2[0] + c * sg2[1])]
		S = sqrt(Hh[0] * Hh[0] + Hh[1] * Hh[1]) / maxf(1e-6, sqrt(Lq[0] * Lq[0] + Lq[1] * Lq[1])); th2 = atan2(Hh[1], Hh[0]) - atan2(Lq[1], Lq[0])
	S = minf(float(PH15["S"][1]), maxf(float(PH15["S"][0]), S))
	r["S"] = S; r["th2"] = th2; r["c2"] = cos(th2); r["s2"] = sin(th2)
	# Jade's flights: horizontals at constant velocity between take-off and landing (song time through the warp's inverse)
	var flights := []
	if n in PH_HEROES:
		for run in _air_runs(C, N, int(PH15["minHop"]))["runs"]:
			var a0 := warp_inv(W, run[0] / fps, tA - 1.0, float(PH15["tE"]) + 3.0, 60); var a1 := warp_inv(W, (run[1] + 1) / fps, tA - 1.0, float(PH15["tE"]) + 3.0, 60)
			if a1 > tA and a0 < float(PH15["tE"]) + 0.3: flights.append([a0, a1])
	r["flights"] = flights

func tau(r: Dictionary, t: float) -> float: return maxf(0.0, minf((int(r["N"]) - 1) / float(r["fps"]), warp_at(r["W"], t)))
func traj_at(r: Dictionary, tu: float) -> Array:
	var N: int = r["N"]; var f := maxf(0.0, minf(N - 1, tu * float(r["fps"]))); var i := mini(N - 2, int(floor(f))); var a := f - i
	var A: Array = r["TR"][i]; var B: Array = r["TR"][i + 1]
	return [A[0] + (B[0] - A[0]) * a, A[1] + (B[1] - A[1]) * a, A[2] + wrap_pi(B[2] - A[2]) * a]
func sm_at(r: Dictionary, tu: float) -> Array:
	var N: int = r["N"]; var f := maxf(0.0, minf(N - 1, tu * float(r["fps"]))); var i := mini(N - 2, int(floor(f))); var a := f - i
	var T0: PackedFloat64Array = r["TS"][0]; var T1: PackedFloat64Array = r["TS"][1]
	return [T0[i] + (T0[i + 1] - T0[i]) * a, T1[i] + (T1[i + 1] - T1[i]) * a]

func _xz15(r: Dictionary, t: float) -> Array:
	var tu := tau(r, t); var p := traj_at(r, tu); var q := sm_at(r, tu); var p0: Array = r["p0"]; var q0: Array = r["q0"]; var S: float = r["S"]
	var l0: float = S * (q[0] - q0[0]) + (p[0] - q[0]) - (p0[0] - q0[0]); var l1: float = S * (q[1] - q0[1]) + (p[1] - q[1]) - (p0[1] - q0[1])
	var c2: float = r["c2"]; var s2: float = r["s2"]; var unit: float = r["unit"]; var P0: Array = r["P0"]
	return [P0[0] + (c2 * l0 - s2 * l1) * unit, P0[1] + (s2 * l0 + c2 * l1) * unit]
func _root15(r: Dictionary, t: float) -> Array:
	var m := _xz15(r, t)
	for f in r["flights"]:
		if t > f[0] and t < f[1]:
			var a := _xz15(r, f[0]); var b := _xz15(r, f[1]); var k: float = (t - f[0]) / (f[1] - f[0])
			m = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]
	return m

## the hero's root x / z at song time t (= the engine's MO.tr[n].state(t).x / .z)
func root(n: String, t: float) -> Array:
	var r: Dictionary = R[n]; var tA: float = r["tA"]
	if t < tA: return base_xz(r, t)
	var b := base_xz(r, minf(t, float(r["t1"]))); var m := _root15(r, t); var w := smooth01((t - tA) / FADE)
	if w >= 1.0: return m
	return [b[0] + (m[0] - b[0]) * w, b[1] + (m[1] - b[1]) * w]

## the v44 camera's party anchor: 0.4 Jade + 0.3 Charlie + 0.3 Max (x, z; y = 0)
func anchor(t: float) -> Array:
	var x := 0.0; var z := 0.0
	for nw in [["jade", 0.4], ["charlie", 0.3], ["max", 0.3]]:
		var s := root(nw[0], t); x += nw[1] * s[0]; z += nw[1] * s[1]
	return [x, 0.0, z]

func info() -> Dictionary:
	var o := {}
	for n in H: o[n] = {"tF": R[n]["tF"], "go": R[n]["go"], "tA": R[n]["tA"], "th": R[n]["th"], "S": R[n]["S"], "th2_deg": float(R[n]["th2"]) * 57.3, "flights": R[n]["flights"], "K": (R[n]["W"]["K"] as Array).size()}
	return o
