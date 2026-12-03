extends "res://addons/playthru/behaviour/behaviour.gd"
## Act-3 behaviour module "bt_fxp_bhv" (unit FXP, engine/checkpoints/native_battle_fxp.md): the battle's non-bug effect props from the
## RAP_FIRE cut to the flood cut (112.4667-119.0333) - engine battle.js (r5, RAP_V48 'face', k09 flood path) fxAt(tw, ...) + P.petals +
## k9Frame's rainbow tip. Pure functions of song time + hero anchors:
##   checker   battle_fx F.checker (the stage's stfx_checker): flickers on the 8ths, fades out after the ladybug's conversion
##   eh rings  F.rings[0-2] (the stage's stfx_ring0-2): Max's metronome rings, tails of 112.33 + 112.56 / 112.78
##   cap0      F.caps[0]: Charlie's cap arcs from his RIGHT HAND onto the firefly 112.95-113.2, sits on it to the LAMP 113.28
##   updraft   F.updraft: 60 streaks on a rising helix around the moth 114.5-114.97 (r5: half strength, off from the conversion)
##   lring0-2  F.loopRings: the beetle's glitch rings 115.3-116.76 (pulled straight by the boomerang)
##   axle      F.axle: Jade's graphite 丨 drawn top-down at the loop 115.55-116.56, tilted as the boomerang hooks it
##   boomer    F.boomer: the boomerang cap out of his RIGHT HAND around the loop, hooked, and back into his hand 116.11-116.78
##   wave      F.wave + F.waveBits: the boss's glitch wall rolls at the party 116.93-117.23 and shatters on the shield
##   shield    F.shield: GUARD bubble in front of Charlie 117.18-117.68
##   ring3     F.rings[3]: Max's run ring 118.175-118.575
##   cap1/2    F.caps[1-2]: caps drop on the two drafts (ladybug / caterpillar) 118.26 and pop off at the redraw
##   petals    P.petals: three flower bursts on 开 (KAI + .12 + .1 k)
##   tip       the k09 giant pencil's rainbow tip (k9Pencil: falls from 118.40) - the pencil itself is unit W's P.pencil
## fxAt runs on the hit-stop time tw (r5: the two frames before each conversion hold); beat (checker flicker) on the frame time.
## HERO ANCHORS: Charlie's hand from the live smooth cast (PlaythruCharacter.anchor 'hand_r'), else the engine table
## (data/btfxp/anchors.json, 60 Hz); hero roots (rings, shield) and the bug anchors (firefly / drafts / moth) from the engine table.
## FREE CAPS: copies of Charlie's own glTF cap (his worn_prop prop node; mask twins) at CAP_K x his worn size when the live cast has
## one (ctx btfxp_cap_k: a number, or "eng" = the engine capGeo size), else the engine capGeo objects btfxp_cap0-2 / btfxp_boomer.
## ctx.fx_src = "engine" forces the engine anchors + capGeo objects (state parity); "off" hides all.
const Cue = preload("res://addons/playthru/behaviour/cue.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const Burst = preload("res://addons/playthru/behaviour/burst.gd")

const T0 := 112.4667                                       # s160, the RAP_FIRE cut (the stage FX own t < T0)
const T_END := 119.0333                                    # s357, the flood cut (out of scope)
const U := 44.375
const ANCH := "res://data/btfxp/anchors.json"
const STAT := "res://data/btfxp/static.json"
const TOP := 10.0
const DISC := 16.0
const LOOP := [1430.0, 10.0, 542.0]
const CFRONT := [1422.0, 10.0, 514.0]
const BOSS := {"ladybug": [1298.0, 10.0, 534.0], "caterpillar": [1352.0, 10.0, 538.0]}
const PENCIL := [1354.0, 10.0, 454.0]
const TAUNT := 109.14
const T1 := 110.41
const EH := [112.33, 112.56, 112.78]
const KAI := 114.998
const T4 := 115.30
const AXLE := 115.6
const BOOM := [116.11, 116.51]
const T5 := 116.88
const GUARD := 117.23
const RUN_RING := 118.175
const HATS := 118.38
const FLOOD := 119.02
const CONV := {"firefly": 113.28, "moth": 114.95, "beetle": 116.51, "caterpillar": 118.469, "ladybug": 118.659}
const R5_HOLD := 2
const MISS_A := "#b028c8"
const PETAL_COLS := ["#ff4d6d", "#ffb02e", "#ffe14d", "#e858d0", "#a35cff", "#ffffff", "#4fd06a"]
const CAP_K := 1.3                                         # (Jade 12-03 canon) a thrown cap = 1.3x his worn glTF cap
const SHARED := ["stfx_checker", "stfx_ring0", "stfx_ring1", "stfx_ring2"]
const OWN := ["btfxp_lring0", "btfxp_lring1", "btfxp_lring2", "btfxp_cap0", "btfxp_cap1", "btfxp_cap2", "btfxp_boomer", "btfxp_axle", "btfxp_ring3",
	"btfxp_updraft", "btfxp_wave", "btfxp_wbits", "btfxp_shield", "btfxp_petals", "btfxp_tip"]

var beats
var tab := {}
var push := [0.0, 1.0]
var cap_w := 15.7248
var nodes := {}
var src := "auto"
var cap_k = CAP_K
var petals: Burst
var wbits_col := PackedFloat32Array()
var last := {}            # tests: tw, which caps flew from which hand point

func setup(c: Dictionary) -> void:
	super.setup(c)
	beats = c.get("beats")
	tab = JSON.parse_string(FileAccess.get_file_as_string(ANCH))
	var st = JSON.parse_string(FileAccess.get_file_as_string(STAT))
	if st.get("push") != null: push = st["push"]
	cap_w = float(st.get("cap_w", cap_w))
	nodes = c.get("smooth_nodes", {})
	src = str(c.get("fx_src", "auto"))
	if c.has("btfxp_cap_k"): cap_k = c["btfxp_cap_k"]
	petals = Burst.new(320, [1.0, 1.0, 1.0])
	for i in 80: var cc := C3.hex(MISS_A if i % 2 == 1 else "#2a0a30"); wbits_col.append_array(PackedFloat32Array(cc))

func covers() -> Array: return OWN + SHARED

# ------------------------------------------------------------------ helpers
static func ease_(u: float) -> float: var v := Cue.clamp01(u); return 1.0 - (1.0 - v) * (1.0 - v)
static func _lerp3(a: Array, b: Array, u: float) -> Array: return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]
static func frame_of(e: float) -> int: return Cue.frame_of(e, 30.0)
## battle.js hitStop (r5): the R5_HOLD frames before each conversion frame hold the first of them
static func hit_stop(t: float) -> float:
	var f := int(round(t * 30.0))
	for b in CONV:
		var fc := frame_of(CONV[b])
		if f >= fc - R5_HOLD and f < fc: return float(fc - R5_HOLD) / 30.0
	return t
func beat_at(t: float) -> float: return beats.beat_at(t)

## engine table: hero (jade / charlie / max) {p, hR, hL} or bug {g, a}, linear between the 60 Hz samples
func eng(kind: String, who: String, what: String, t: float) -> Array:
	var A: Array = tab["samples"]; var f := (t - float(tab["t0"])) * float(tab["rate"])
	var i := clampi(int(floor(f)), 0, A.size() - 2); var u := clampf(f - i, 0.0, 1.0)
	var a: Array = A[i][kind][who][what]; var b: Array = A[i + 1][kind][who][what]
	return _lerp3(a, b, u)

const _ALIAS := {"hand_r": ["hand_r", "hand_R", "palm_r", "palm_R"], "hand_l": ["hand_l", "hand_L", "palm_l", "palm_L"]}
const _BONE := {"hand_r": "RightHand", "hand_l": "LeftHand"}
func live(hero: String) -> bool: return src != "engine" and src != "off" and nodes.has(hero) and nodes[hero] != null and nodes[hero].visible
## a hero's hand (engine units): the live smooth cast if posed, else the engine's
func hand(hero: String, what: String, t: float) -> Array:
	if live(hero):
		var N = nodes[hero]; var v = null
		if N.has_method("anchor"):
			for nm in _ALIAS[what]:
				var an = N.anchor(nm)
				if an is Node3D: v = an.global_position; break
				if an is Vector3: v = an; break
		if v == null and N.get("skel") != null and N.get("bidx") != null and N.bidx.has(_BONE[what]):
			var sk: Skeleton3D = N.skel; v = sk.global_transform * sk.get_bone_global_pose(N.bidx[_BONE[what]]).origin
		if v is Vector3: return [v.x * U, v.y * U, v.z * U]
	return eng("H", hero, "hR" if what == "hand_r" else "hL", t)

# ------------------------------------------------------------------ per frame
func update(t: float, S) -> void:
	for id in OWN: S.set_visible(id, false)
	_hide_caps()
	last = {}
	if src == "off" or t < T0 - 1e-6 or t >= T_END: return
	for id in SHARED: S.set_visible(id, false)
	var tw := hit_stop(t); last["tw"] = tw
	var beat := beat_at(t)
	_checker(S, tw, beat)
	_rings(S, t, tw)
	_cap0(S, t, tw)
	_updraft(S, t, tw)
	_loop(S, t, tw)
	_wave(S, t, tw)
	_hats(S, t, tw)
	_petals(S, t)
	_tip(S, t)

func _checker(S, t: float, beat: float) -> void:
	if t < TAUNT or t >= FLOOD: return
	var e8 := int(floor(beat * 2.0)); var flick := (1.0 if e8 % 2 == 0 else 0.35) if t < T1 else 0.55 + 0.25 * float(e8 % 2)
	var fade := 1.0 - Cue.smooth(CONV["ladybug"], CONV["ladybug"] + 0.3, t)
	var on := (int(floor(t * 30.0)) * 13) % 7 != 0; var k := flick * fade * (1.0 if on else 0.2)
	if k <= 0.02: return
	S.set_visible("stfx_checker", true); S.set_mat("stfx_checker", {"opacity": k})
	S.set_matrix("stfx_checker", M4.trs(1358.0, TOP + 0.25, 496.0, -PI / 2.0, 0.0, 0.0, 1.45, 0.55 + 0.02 * float(e8 % 2), 1.0))

func _rings(S, t: float, tw: float) -> void:
	for i in 3:   # eh eh eh (F.rings[0-2])
		var se: float = tw - EH[i]
		if se < 0.0 or se > 0.45: continue
		var mp := eng("H", "max", "p", t); var Rr := 8.0 + 90.0 * se; var rid := "stfx_ring%d" % i
		S.set_visible(rid, true); S.set_mat(rid, {"opacity": 1.0 - se / 0.45})
		S.set_matrix(rid, M4.trs(mp[0] - 6.0, mp[1] + 24.0, mp[2], 0.0, PI / 2.0, 0.0, Rr, Rr, Rr))
	var s := tw - RUN_RING   # the run ring (F.rings[3])
	if s >= 0.0 and s < 0.4:
		var mp := eng("H", "max", "p", t); var Rr := 10.0 + 420.0 * s
		S.set_visible("btfxp_ring3", true); S.set_mat("btfxp_ring3", {"opacity": 1.0 - s / 0.4})
		S.set_matrix("btfxp_ring3", M4.trs(mp[0] - 6.0, mp[1] + 22.0, mp[2], PI / 2.0, 0.0, 0.0, Rr, Rr, Rr))

## T2: the cap leaves Charlie's right hand at 112.95 and arcs onto the firefly (lands 113.2, ON TOP of it) until the LAMP
func _cap0(S, t: float, tw: float) -> void:
	if tw < 112.95 or tw >= CONV["firefly"]: return
	var u := Cue.clamp01((tw - 112.95) / 0.25)
	var a := hand("charlie", "hand_r", t); var b := eng("B", "firefly", "a", t); b[1] -= 3.0
	var p := _lerp3(a, b, ease_(u)); p[1] += 30.0 * sin(PI * u)
	last["cap0_from"] = a
	_cap(S, 0, p, 0.5 if u < 1.0 else 0.0, tw * 14.0 if u < 1.0 else -0.6)

func _updraft(S, t: float, tw: float) -> void:
	if tw < 114.5 or tw >= 115.6: return
	var u := Cue.smooth(114.5, 114.8, tw) * (1.0 - Cue.smooth(115.25, 115.6, tw)) * (0.5 * (1.0 - Cue.smooth(114.9, 114.97, tw)))
	if u <= 0.0: return
	var c := eng("B", "moth", "g", t); var s := tw - 114.5
	var m := PackedFloat32Array()
	for i in 60:
		var ph := fmod(i * 0.61803, 1.0); var a := i * 2.4 + s * 7.0; var h := fmod(ph + s * 1.4, 1.0)
		var r := 10.0 + 14.0 * h; var y: float = c[1] - 30.0 + 70.0 * h; var k := u * sin(PI * h)
		m.append_array(PackedFloat32Array(M4.trs(c[0] + cos(a) * r, y, c[2] + sin(a) * r, 0.0, -a, 0.5, k, k * (0.6 + ph), k)))
	S.set_visible("btfxp_updraft", true); S.set_inst("btfxp_updraft", {"n": 60, "m": m})

## T4: the glitch rings, the axle, the boomerang
func _loop(S, t: float, tw: float) -> void:
	if tw >= T4 and tw < BOOM[1] + 0.25:
		var k := Cue.smooth(T4, T4 + 0.5, tw); var stt := Cue.smooth(BOOM[0] + 0.22, BOOM[1], tw); var gone := Cue.smooth(BOOM[1], BOOM[1] + 0.25, tw)
		for i in 3:
			if k * (i + 1) / 3.0 < 0.05: continue
			var Rr := 17.0 + (i - 1) * 4.5; var id := "btfxp_lring%d" % i
			S.set_visible(id, true)
			S.set_matrix(id, M4.trs(LOOP[0] - 6.0 * stt, DISC + 0.3 + 0.02 * i, LOOP[2], -PI / 2.0, 0.0, 0.0, Rr * (1.0 + 0.6 * stt), Rr * (1.0 - 0.97 * stt), 1.0))
			S.set_mat(id, {"opacity": (0.5 + 0.5 * k) * (1.0 - gone) * (0.3 if (int(floor(tw * 30.0)) + i) % 4 == 0 else 1.0)})
	if tw >= AXLE - 0.05 and tw < BOOM[1] + 0.05:
		var d := Cue.smooth(AXLE - 0.05, AXLE + 0.12, tw)
		S.set_visible("btfxp_axle", true)
		S.set_matrix("btfxp_axle", M4.trs(LOOP[0], DISC + 46.0, LOOP[2], 0.0, 0.0, -0.5 * Cue.smooth(BOOM[0] + 0.22, BOOM[1], tw), 1.0, maxf(1e-6, 46.0 * d), 1.0))
	if tw >= BOOM[0] and tw < 116.78:
		var h := hand("charlie", "hand_r", t); var p: Array
		var hook := [LOOP[0] - 4.0, LOOP[1] + 26.0, LOOP[2]]
		if tw < BOOM[0] + 0.22:
			var u := (tw - BOOM[0]) / 0.22; var a := PI * 0.1 + u * PI * 1.3
			p = _lerp3(h, [LOOP[0] + 30.0 * cos(a), LOOP[1] + 30.0, LOOP[2] + 30.0 * sin(a)], minf(1.0, u * 1.6))
		elif tw < BOOM[1]: p = hook
		else:
			var u := Cue.clamp01((tw - BOOM[1]) / 0.27); p = _lerp3(hook, h, u); p[1] += 20.0 * sin(PI * u)
		last["boomer_hand"] = h
		_cap(S, 3, p, 0.25, tw * 22.0)

## T5: the glitch wave + its debris, the GUARD bubble
func _wave(S, t: float, tw: float) -> void:
	if tw >= T5 + 0.05 and tw < GUARD:
		var u := Cue.clamp01((tw - T5 - 0.05) / (GUARD - T5 - 0.05))
		S.set_visible("btfxp_wave", true); S.set_mat("btfxp_wave", {"opacity": 0.55 + 0.3 * float(int(floor(tw * 30.0)) % 2)})
		S.set_matrix("btfxp_wave", M4.trs(lerpf(1310.0, CFRONT[0] - 10.0, u * u), TOP, 522.0, 0.0, PI / 2.0, 0.0, 1.0, 0.6 + 0.4 * u, 1.0))
	if tw >= GUARD:
		var s := tw - GUARD; var cx: float = CFRONT[0] - 10.0; var cy := TOP; var cz := 522.0
		var m := PackedFloat32Array(); var vis := false
		for i in 80:
			var r1 := fmod(sin(i * 12.9898) * 43758.5453, 1.0); var r2 := fmod(sin(i * 78.233) * 12543.123, 1.0); var r3 := fmod(sin(i * 39.425) * 9131.77, 1.0)
			var vx := -30.0 - 50.0 * absf(r1); var vy := 25.0 + 50.0 * absf(r2); var vz := 120.0 * r3
			var k := maxf(0.0, 1.0 - s / 0.6)
			m.append_array(PackedFloat32Array(M4.trs(cx + vx * s, maxf(10.5, cy + 4.0 + 30.0 * absf(r3) + vy * s - 140.0 * s * s), cz + vz * s * 0.6 + 50.0 * r3,
				s * 9.0 * r1, s * 7.0 * r2, 0.0, k, k, k)))
			vis = vis or k > 0.0
		if vis: S.set_visible("btfxp_wbits", true); S.set_inst("btfxp_wbits", {"n": 80, "m": m, "c": wbits_col})
	if tw >= GUARD - 0.05 and tw < GUARD + 0.45:
		var s := tw - GUARD + 0.05; var cp := eng("H", "charlie", "p", t); var sc := 26.0 * (0.8 + 0.4 * ease_(s / 0.1))
		S.set_visible("btfxp_shield", true); S.set_mat("btfxp_shield", {"opacity": 0.45 * (1.0 - s / 0.5)})
		S.set_matrix("btfxp_shield", M4.trs(cp[0] - 10.0, cp[1] + 22.0, cp[2], 0.0, -PI / 2.0, 0.0, sc, sc, sc))

## the triple tech: caps drop ON TOP of the two drafts and pop off as the redraw flies
func _hats(S, t: float, tw: float) -> void:
	for e in [["ladybug", 1], ["caterpillar", 2]]:
		var b: String = e[0]; var i: int = e[1]
		var tl := HATS + 0.04; var tc: float = CONV[b] - 0.02
		if tw < HATS - 0.12 or tw > tc + 0.18: continue
		var topY: float = eng("B", b, "a", t)[1] - 3.0; var bp: Array = BOSS[b]
		var y := topY + 70.0 * pow((tl - tw) / 0.16, 2.0) if tw < tl else (topY if tw < tc else topY + 90.0 * pow((tw - tc) / 0.18, 1.5))
		_cap(S, i, [bp[0], y, bp[2]], 0.0, tw * 10.0 if tw < tl else -0.6)

func _petals(S, t: float) -> void:
	var ev := []
	for k in 3: ev.append({"t0": KAI + 0.12 + k * 0.1, "x": 1474.0 + (k - 1) * 22.0, "y": TOP + 70.0, "z": 522.0, "n": 34, "speed": 40.0, "up": 30.0, "size": 0.55, "g": 120.0,
		"dur": 1.8, "seed": 300 + k, "floor": TOP + 0.4, "sz": 1.3, "cone": 0.9, "colors": PETAL_COLS})
	var r := petals.run(t, ev)
	if int(r["n"]) <= 0: return
	S.set_visible("btfxp_petals", true); S.set_inst("btfxp_petals", {"n": r["n"], "m": r["m"], "c": r["c"]})

## k09 giant pencil (k9Pencil) -> the rainbow tip at its apex, leaning along pushDir()
static func pencil_at(t: float) -> Variant:
	if t < 118.40: return null
	var H0 := DISC + 14.0; var UP := 26.0; var y: float; var tilt := 0.0
	if t < 118.74: var u := (t - 118.40) / 0.34; y = H0 + 300.0 * (1.0 - u) * (1.0 - u); tilt = -0.25 * (1.0 - u)
	elif t < 118.99: y = H0 + UP * pow(Cue.smooth(118.75, 118.99, t), 0.8) - 2.0 * exp(-(t - 118.74) * 30.0)
	elif t < FLOOD: var u := Cue.clamp01((t - 118.99) / (FLOOD - 118.99)); y = H0 + UP + (TOP - 6.0 - H0 - UP) * u * u
	else: y = TOP - 6.0   # (after the plant: out of this window)
	return {"x": PENCIL[0], "y": y, "z": PENCIL[2], "tilt": tilt}
func _tip(S, t: float) -> void:
	var pp = pencil_at(t)
	if pp == null: return
	var tl: float = pp["tilt"]; var ax := Vector3(float(push[0]) * sin(tl), cos(tl), float(push[1]) * sin(tl))
	var q := _quat_unit(Vector3(0, 1, 0), ax)
	S.set_visible("btfxp_tip", true); S.set_matrix("btfxp_tip", M4.compose(pp["x"], pp["y"], pp["z"], q))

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

# ================================================================== the free caps
const CAP_IDS := ["btfxp_cap0", "btfxp_cap1", "btfxp_cap2", "btfxp_boomer"]
## placeCap(cap, p, yaw, tilt): cap.position = p (its bottom centre), rotation.set(tilt, yaw, 0) (Euler XYZ)
func _cap(S, slot: int, p: Array, tilt: float, yaw: float) -> void:
	var G := _cast_cap()
	if G.is_empty():
		S.set_visible(CAP_IDS[slot], true); S.set_matrix(CAP_IDS[slot], M4.trs(p[0], p[1], p[2], tilt, yaw, 0.0))
		return
	var k: float = (cap_w / (float(G["ext"]) * float(G["gs"]) * U)) if str(cap_k) == "eng" else float(cap_k)
	_place_cap(G, _cap_nodes(G, slot), p, tilt, yaw, k)

func _hide_caps() -> void:
	for pr in _cn: if pr != null: for n in pr: n.visible = false

const ENG_FROM_CHAR := Basis(Vector3(0, 0, -1), Vector3(0, 1, 0), Vector3(1, 0, 0))   # engine capGeo frame (x brim) from the skeleton frame (z fwd)
var _gcap := {}
var _gtried := false
## (v2_fx_bhv) {pm (the worn_prop's prop node), Bc (cap bone rest basis), gs (character scale), bot / top (prop-local bottom-centre /
## crown), ext (its brim-to-back size in rest space), tw (mask twins)} or {}
func _cast_cap() -> Dictionary:
	if not live("charlie"): return {}
	if not _gcap.is_empty() or _gtried: return _gcap
	_gtried = true
	var N = nodes["charlie"]
	for L in N.get("layers") if N.get("layers") != null else []:
		if L != null and L.has_method("prop_node") and L.prop_node() != null:
			var pm: MeshInstance3D = L.prop_node(); var sk: Skeleton3D = N.skel
			var Bc: Basis = sk.get_bone_global_rest(L.bone).basis.orthonormalized()
			var lo := Vector3(INF, INF, INF); var hi := -lo
			for si in pm.mesh.get_surface_count():
				var arr: Array = pm.mesh.surface_get_arrays(si); var V: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
				for ix in arr[Mesh.ARRAY_INDEX]: var c: Vector3 = Bc * V[ix]; lo = lo.min(c); hi = hi.max(c)
			var mid := (lo + hi) * 0.5
			_gcap = {"pm": pm, "Bc": Bc, "gs": sk.global_transform.basis.get_scale().x, "bot": Bc.inverse() * Vector3(mid.x, lo.y, mid.z),
				"ext": maxf(hi.x - lo.x, hi.z - lo.z), "tw": _twins(pm)}
			var keng := cap_w / (float(_gcap["ext"]) * float(_gcap["gs"]) * U)
			print("[bt_fxp_bhv] free caps = Charlie's own glTF cap (worn_prop), %.3f m; engine capGeo = %.2fx it; using %s" % [float(_gcap["ext"]) * float(_gcap["gs"]), keng, str(cap_k)])
			return _gcap
	print("[bt_fxp_bhv] live Charlie has no worn_prop cap: engine capGeo caps")
	return {}

func _place_cap(G: Dictionary, ns: Array, p: Array, tilt: float, yaw: float, k: float) -> void:
	var F: float = float(G["gs"]) * k
	var R := Basis(Vector3(1, 0, 0), tilt) * Basis(Vector3(0, 1, 0), yaw)   # three Euler XYZ (z = 0)
	var Bw: Basis = R * ENG_FROM_CHAR * (G["Bc"] as Basis) * Basis.from_scale(Vector3(F, F, F))
	var xf := Transform3D(Bw, Vector3(p[0], p[1], p[2]) / U - Bw * (G["bot"] as Vector3))
	for n in ns: n.top_level = true; n.visible = true; n.global_transform = xf

static func _twins(pm: MeshInstance3D) -> Array:
	var out := []
	if pm.get_parent() == null: return out
	for c in pm.get_parent().get_children():
		if c != pm and c is MeshInstance3D and c.mesh == pm.mesh and c.layers == 2: out.append(c)
	return out

var _cn := [null, null, null, null]   # per slot [copy of his cap, its mask twin]
func _cap_nodes(G: Dictionary, slot: int) -> Array:
	if _cn[slot] == null:
		var pm: MeshInstance3D = G["pm"]; var a := MeshInstance3D.new(); a.name = "btfxp_gcap%d" % slot; a.mesh = pm.mesh; a.top_level = true; a.layers = pm.layers
		for k in pm.mesh.get_surface_count(): a.set_surface_override_material(k, pm.get_active_material(k))
		var tw: Array = G["tw"]; var pr := [a]
		pm.get_parent().add_child(a)
		if not tw.is_empty():
			var b := MeshInstance3D.new(); b.name = "btfxp_gcap%d_mask" % slot; b.mesh = pm.mesh; b.top_level = true; b.layers = 2
			b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			for k in pm.mesh.get_surface_count(): b.set_surface_override_material(k, tw[0].get_active_material(k))
			pm.get_parent().add_child(b); pr.append(b)
		_cn[slot] = pr
	return _cn[slot]
