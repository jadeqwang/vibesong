extends "res://addons/playthru/behaviour/behaviour.gd"
## Act-3 behaviour module "db_fx_bhv" (unit FXP, DANCE BATTLE first pass; engine/checkpoints/native_battle_fxp.md "DANCE";
## brief bakeoff/godot_native/out/db/DANCE_BRIEF.md): the FIREFLY CROWD in the amphitheatre seats, 110.45-119.0333.
## The crowd is the SYNC meter, physically: a coupled-oscillator (Kuramoto) model with nearest-neighbour coupling plus a pull toward
## the song's beat phase. Each firefly i has a phase theta_i (cycles) and flashes when it wraps:
##   dtheta_i/dt = f_beat (1 + spread(t) (r_i - .5)) + K(t) / k sum_nbr sin(2 pi (theta_j - theta_i)) / 2 pi + F(t) sin(2 pi (beat(t) - theta_i)) / 2 pi
## A-B (bars 67-68, to 113.683): uncoupled, wide frequency spread: random blinking. C (bars 69-70): neighbour coupling rises: PATCHES
## lock together and spread, a mild beat pull. D (bars 71-72, from 116.915): strong beat pull: the whole amphitheatre flashes on the
## beat, accent on the bar downbeats. The caterpillar's trip (117.72) knocks the crowd out of phase (random kicks) and it re-locks; ctx
## "db_notrip" true (render flag --db_notrip 1) = no kick (the second take that lands).
## The model is integrated ONCE in setup (dt 1/240 from 110.0, fixed seeds) and sampled per frame: pure in t, same every run.
## sync(t) = the order parameter |mean exp(2 pi i theta)| (0 random .. 1 all in phase) for OVL / tests.
## Writes dbfx_crowd_halo / dbfx_crowd_core instances: camera-facing quads (S.cam q from W's camera module, else +z), brightness in
## the instance colour. ctx "fx_src" = "off" hides it; "db_crowd_n" overrides the count.
const Cue = preload("res://addons/playthru/behaviour/cue.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const Rng = preload("res://addons/playthru/world/rng.gd")

const T0 := 110.45                                     # bar 67: the stage (<= 110.4333) is unchanged
const T_END := 119.0333                                # s357, the flood cut
const SIM_T0 := 110.0
const DT := 1.0 / 240.0
const TOP := 10.0
const SC := [1360.0, 450.0]                            # stage centre; seats: 7 rows r 70 + 13 k, top 4 + 4.5 k, arc .74 pi .. 1.26 pi
const BUGB := [[1284.0, 498.0], [1306.0, 496.0], [1328.0, 492.0], [1350.0, 494.0], [1372.0, 496.0]]
const BARS := {"C": 113.683, "C2": 115.303, "D": 116.915, "trip": 117.72}
const GOLD := [1.0, 0.6866853124288864, 0.06847816983662762]   # #ffd84a linear (the firefly tail's emissive)
const HALO_S := 5.5                                  # (dbfx1 stills: 9 read as one haze cloud in the D wide)
const CORE_S := 1.8
const KNN := 6

var beats
var n := 420
var pos := []            # [x, y, z, bob phase]
var rr := PackedFloat32Array()
var nbr := []            # per firefly: KNN neighbour indices
var th := []             # per step: PackedFloat32Array(n) phases (cycles)
var notrip := false
var src := "auto"
var last := {}

func setup(c: Dictionary) -> void:
	super.setup(c)
	beats = c.get("beats")
	src = str(c.get("fx_src", "auto"))
	notrip = str(c.get("db_notrip", "0")) in ["1", "true", "True"]
	n = int(c.get("db_crowd_n", n))

func covers() -> Array: return ["dbfx_crowd_halo", "dbfx_crowd_core"]

# ------------------------------------------------------------------ the crowd on the seat steps
func _place() -> void:
	var R := Rng.new(1207)
	var rows := []; var tot := 0.0
	for k in 7: var rm := 70.0 + 13.0 * k + 6.5; rows.append(rm * 0.52 * PI); tot += rows[k]
	while pos.size() < n:
		var u := R.next() * tot; var k := 0
		while k < 6 and u > rows[k]: u -= rows[k]; k += 1
		var a := PI * (0.74 + 0.52 * R.next()); var r := 70.0 + 13.0 * k + 2.0 + 9.0 * R.next()
		var x := SC[0] + r * cos(a); var z := SC[1] - r * sin(a); var y := TOP + 4.0 + 4.5 * k + 2.0 + 9.0 * R.next()
		var ok := true
		for b in BUGB: if Vector2(x - b[0], z - b[1]).length() < 16.0: ok = false
		var ph := R.next() * TAU; var ri := R.next()
		if ok: pos.append([x, y, z, ph]); rr.append(ri)
	for i in n:   # nearest neighbours (seat-plane distance)
		var d := []
		for j in n: if j != i: d.append([Vector3(pos[i][0] - pos[j][0], (pos[i][1] - pos[j][1]) * 2.0, pos[i][2] - pos[j][2]).length_squared(), j])
		d.sort_custom(func(p, q): return p[0] < q[0])
		var ids := PackedInt32Array()
		for m in KNN: ids.append(int(d[m][1]))
		nbr.append(ids)

## lazy: the crowd + the integration only when a frame inside the window is first asked for (other act-3 renders pay nothing)
func _ensure() -> void:
	if not th.is_empty(): return
	_place(); _simulate()

## the schedules (functions of song time)
func spread_at(t: float) -> float: return 0.9 - 0.55 * Cue.smooth(BARS["C"], BARS["D"], t) - 0.3 * Cue.smooth(BARS["D"], BARS["D"] + 0.8, t)
func k_at(t: float) -> float: return 9.0 * Cue.smooth(BARS["C"], BARS["C"] + 1.6, t) + 4.0 * Cue.smooth(BARS["D"], BARS["D"] + 0.8, t)
func f_at(t: float) -> float:
	var f := 1.2 * Cue.smooth(BARS["C2"], BARS["D"], t) + 9.0 * Cue.smooth(BARS["D"], BARS["D"] + 0.6, t)
	if not notrip: f *= 1.0 - 0.85 * Cue.smooth(BARS["trip"], BARS["trip"] + 0.05, t) * (1.0 - Cue.smooth(117.95, 118.25, t))   # the trip: the crowd loses the beat
	return f

func _simulate() -> void:
	var R := Rng.new(4242)
	var th0 := PackedFloat32Array(); th0.resize(n)
	for i in n: th0[i] = R.next()
	var cur := PackedFloat64Array(); cur.resize(n)
	for i in n: cur[i] = th0[i]
	var steps := int(ceil((T_END + 0.05 - SIM_T0) / DT)) + 1
	var kicked := false
	for s in steps:
		var t := SIM_T0 + s * DT
		th.append(cur.duplicate())
		if not notrip and not kicked and t >= BARS["trip"]:   # the caterpillar falls flat: everyone startles out of phase
			kicked = true
			for i in n: cur[i] += 0.35 * (R.next() - 0.5) * 2.0
		var b: float = beats.beat_at(t); var fb: float = 1.0 / maxf(0.2, beats.beat(floor(b) + 1.0) - beats.beat(floor(b)))
		var sp := spread_at(t); var K := k_at(t); var F := f_at(t)
		var nx := PackedFloat64Array(); nx.resize(n)
		for i in n:
			var ci: float = cur[i]; var cpl := 0.0
			if K > 0.0:
				for j in nbr[i]: cpl += sin(TAU * (cur[j] - ci))
				cpl *= K / KNN / TAU
			nx[i] = ci + DT * (fb * (1.0 + sp * (rr[i] - 0.5)) + cpl + F * sin(TAU * (b - ci)) / TAU)
		cur = nx

func phase(i: int, t: float) -> float:
	if th.size() < 2: return 0.0
	var f := (t - SIM_T0) / DT; var k := clampi(int(floor(f)), 0, th.size() - 2); var u := clampf(f - k, 0.0, 1.0)
	return lerpf(th[k][i], th[k + 1][i], u)

## Kuramoto order parameter: 0 random .. 1 all in phase
func sync(t: float) -> float:
	_ensure()
	var cx := 0.0; var cy := 0.0
	for i in n: var p := TAU * phase(i, t); cx += cos(p); cy += sin(p)
	return sqrt(cx * cx + cy * cy) / n

# ------------------------------------------------------------------ per frame
func update(t: float, S) -> void:
	for id in covers(): S.set_visible(id, false)
	last = {}
	if src == "off" or t < T0 - 1e-6 or t >= T_END: return
	_ensure()
	var q: Array = S.cam["q"] if S.cam is Dictionary and S.cam.has("q") else _view_q()
	var b: float = beats.beat_at(t)
	var acc := 1.0 + 0.5 * exp(-maxf(0.0, fmod(b, 4.0)) / 0.25) * Cue.smooth(BARS["D"], BARS["D"] + 0.5, t)   # bar downbeat accent in D
	var dusk := 0.75 + 0.35 * Cue.smooth(T0, T_END, t)                                                          # brighter as the light falls
	var mh := PackedFloat32Array(); var mc := PackedFloat32Array(); var ch := PackedFloat32Array(); var cc := PackedFloat32Array()
	var sum := 0.0
	for i in n:
		var p: Array = pos[i]; var fr := fposmod(phase(i, t), 1.0)
		var fl := exp(-fr / 0.09) + 0.35 * exp(-(1.0 - fr) / 0.03)   # flash just after the wrap (+ a short rise before it)
		var bri := (0.07 + 0.93 * minf(1.0, fl)) * dusk * (acc if fl > 0.3 else 1.0)
		sum += bri
		var x: float = p[0] + 0.8 * sin(t * 0.9 + p[3] * 2.0); var y: float = p[1] + 1.2 * sin(t * 1.7 + p[3]); var z: float = p[2] + 0.8 * cos(t * 0.8 + p[3])
		var hs := HALO_S * (0.8 + 0.4 * bri); var cs := CORE_S * (0.7 + 0.5 * minf(1.0, bri))
		mh.append_array(PackedFloat32Array(M4.compose(x, y, z, q, hs, hs, hs)))
		mc.append_array(PackedFloat32Array(M4.compose(x, y, z, q, cs, cs, cs)))
		ch.append_array(PackedFloat32Array([GOLD[0] * 0.75 * bri, GOLD[1] * 0.75 * bri, GOLD[2] * 0.75 * bri]))
		cc.append_array(PackedFloat32Array([4.0 * bri, 3.2 * bri, 1.2 * bri]))
	S.set_visible("dbfx_crowd_halo", true); S.set_inst("dbfx_crowd_halo", {"n": n, "m": mh, "c": ch})
	S.set_visible("dbfx_crowd_core", true); S.set_inst("dbfx_crowd_core", {"n": n, "m": mc, "c": cc})
	last = {"mean_bri": sum / n}

var _sn := {}
## fallback billboard orientation when no camera module wrote S.cam (export-camera renders): the viewport's camera (last frame's)
func _view_q() -> Array:
	if _sn.is_empty(): _sn = ctx.get("smooth_nodes", {}) if ctx is Dictionary else {}
	for k in _sn:
		var N = _sn[k]
		if N is Node and N.is_inside_tree() and N.get_viewport().get_camera_3d() != null:
			var qq: Quaternion = N.get_viewport().get_camera_3d().global_transform.basis.get_rotation_quaternion(); return [qq.x, qq.y, qq.z, qq.w]
	return [0.0, 0.0, 0.0, 1.0]
