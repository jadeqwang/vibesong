extends "res://addons/playthru/behaviour/behaviour.gd"
## Act-3 turn FX behaviour, 81.367-86.385: native port of these parts of engine/src/scenes/act3/turn.js frame()
## (game-design "THE TURN": Jade's whistle flicks, Max's accent chords, Charlie's boomerang hat), as pure functions of song time:
##   burst_burst / burst_sparks   P.burst.run / P.sparks.run emitter lists (props.js Burst -> PlaythruBurst): landing dust
##                                (chuteAt), footfall puffs (puffs44), causeway segment dust, cypress sparks, switch sparks,
##                                the boomerang's spark trail. (Drum-block dust / hi-hat chings are t < 80.8 only: dead here.)
##   boomer_f0..f2                Charlie's boomerang hat (hatPos arc + W.put(P.boomer, {anim: 'spin', t: 2t}) frame pick, scale 2)
##   beam_seg0_core/glow          Max's chord beam, guitar strum point -> switch (P.beam.set, width 0.8)
##   beam2_seg0_core/glow         Jade's flick, pencil hand -> cypress tip (P.beam2.set, width 0.9, rainbow colours[0])
##   avenue_0..4                  the paint ledger's cypress wipe (paintlog.js: tip-down uLY on each flick)
## Hero inputs (beam origins, Charlie's hand, footfalls) come from builders/act3/heroes_src.gd (live Godot cast or the engine table).
const Cue = preload("res://addons/playthru/behaviour/cue.gd")
const Burst = preload("res://addons/playthru/behaviour/burst.gd")
const Beam = preload("res://addons/playthru/behaviour/beam.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const Rng = preload("res://addons/playthru/world/rng.gd")
const B = preload("res://builders/act3/act3_bhv.gd")
const Heroes = preload("res://builders/act3/heroes_src.gd")
const NW = preload("res://builders/native_world.gd")

const IMP_E := 80.815                       # CUE.impact (snapped: 80.8)
const LAND_J := 81.6
const LAND_C := 81.8
const ZOF := {"jade": 0.0, "charlie": -7.0, "max": 7.0}
const GO := {"jade": 82.294, "max": 82.294, "charlie": 82.706}   # V44.go (max(go, tF + 0.14): the landings end earlier)
const SEGS3 := [[240.0, 352.0, 82.265], [352.0, 552.0, 83.09], [552.0, 664.0, 85.56]]   # turn_props.js SEGS.slice(1, 4)
const HATLIFT := [210.0, 190.0]             # (motion_r15b, walk=mix + phys=r15: the oracle's config)
const RAINBOW := ["#ff4d6d", "#ffb02e", "#ffe14d", "#4fd06a", "#2bb4e8", "#a35cff"]
const SPARK5 := ["#ff4d6d", "#ffe14d", "#4fd06a", "#2bb4e8", "#a35cff"]
const SW3 := ["#ffb02e", "#ffffff", "#3ad06a"]
const HAT2 := ["#ffb02e", "#ffe14d"]
const BOOMER := ["boomer_f0", "boomer_f1", "boomer_f2"]
const BOOMER_FPS := 12.0                    # assets/sprites/sprites.json charlie_hat_boomerang: 3 frames, 12 fps, loop

var H                                       # heroes_src
var IMP := 0.0
var CLICKS := []
var sw := []                                # switch group positions [x, y, z] (turn_switch<n>_ped build matrix)
var tips := []                              # cypress tips (Box3.setFromObject of avenue k)
var av := []                                # avenue {h, base}
var burst: Burst
var sparks: Burst
var puffs := []
var beam_col := {}

func covers() -> Array:
	return ["burst_burst", "burst_sparks"] + BOOMER + ["beam_seg0_core", "beam_seg0_glow", "beam2_seg0_core", "beam2_seg0_glow",
		"avenue_0", "avenue_1", "avenue_2", "avenue_3", "avenue_4"]

func setup(c: Dictionary) -> void:
	ctx = c; H = Heroes.new(c)
	IMP = Cue.snap(IMP_E)
	CLICKS = [B.CUE["pairs"][0], B.CUE["pairs"][1], B.CUE["pairs"][2], B.CUE["pairs"][3]]
	var O: Dictionary = c["objs"]
	sw = []
	for n in 4:
		var m: Array = O["turn_switch%d_ped" % (n + 1)]["matrix"]; sw.append([float(m[12]), float(m[13]), float(m[14])])
	_avenue(O)
	burst = Burst.new(260, C3.hex("#e8dcc6")); sparks = Burst.new(120, C3.hex("#ffffff"))
	# footfall dust (puffs44): one 5-particle puff per footfall after the step-off, seed 300 + 40 j + i
	puffs = []
	var hs := ["jade", "charlie", "max"]
	for j in 3:
		var n: String = hs[j]; var i := 0
		for f in H.footfalls(n):
			if not (f["t"] > GO[n] - 0.05 and f["t"] < 86.5): continue
			var side := (1.0 if f["foot"] == "R" else -1.0) * 4.5; var h: float = f["h"]
			puffs.append({"t0": f["t"], "x": f["x"] + cos(h) * 7.0 - sin(h) * side, "y": 0.5, "z": f["z"] + sin(h) * 7.0 + cos(h) * side,
				"n": 5, "speed": 26.0, "up": 9.0, "g": 90.0, "dur": 0.42, "seed": 300 + 40 * j + i, "size": 0.75, "cone": 0.25, "tag": "puff_" + n})
			i += 1
	# beam materials (props.js Beam: core = colour x intensity, glow = colour x 1.2 @ 0.35; with colours: x 1.4 @ 0.4)
	beam_col = {"beam_seg0_core": {"color": C3.mul(C3.hex("#fff0d0"), 7.0), "opacity": 1.0}, "beam_seg0_glow": {"color": C3.mul(C3.hex("#fff0d0"), 1.2), "opacity": 0.35},
		"beam2_seg0_core": {"color": C3.mul(C3.hex(RAINBOW[0]), 6.0), "opacity": 1.0}, "beam2_seg0_glow": {"color": C3.mul(C3.hex(RAINBOW[0]), 1.4), "opacity": 0.4}}

## cypress avenue: h (build.js rnd 77) + base y, and the flick target = the tip of each tree's world bounding box
## (turn.js: Box3.setFromObject = the geometry's box corners through the world matrix; x/z centre, min.y + min(110, 0.8 height))
func _avenue(O: Dictionary) -> void:
	var rnd := Rng.new(77); av = []
	for k in 9:
		rnd.next(); rnd.next(); var h := 125.0 + rnd.next() * 45.0; rnd.next()
		av.append({"h": h, "base": float(O["avenue_%d" % k]["matrix"][13])})
	var geo := {}
	for o in NW.objects(["avenue"]):
		if str(o["id"]).begins_with("avenue_"): geo[str(o["id"])] = o
	tips = []
	for k in 5:
		var o: Dictionary = geo["avenue_%d" % k]; var bb: AABB = _geo_box(o["geo"]); var m: Array = o["matrix"]
		var lo := [1e30, 1e30, 1e30]; var hi := [-1e30, -1e30, -1e30]
		for cx in 2:
			for cy in 2:
				for cz in 2:
					var p := [bb.position.x + bb.size.x * cx, bb.position.y + bb.size.y * cy, bb.position.z + bb.size.z * cz]
					for a in 3:
						var w: float = m[a] * p[0] + m[4 + a] * p[1] + m[8 + a] * p[2] + m[12 + a]
						lo[a] = minf(lo[a], w); hi[a] = maxf(hi[a], w)
		tips.append([(lo[0] + hi[0]) / 2.0, lo[1] + minf(110.0, (hi[1] - lo[1]) * 0.8), (lo[2] + hi[2]) / 2.0])

static func _geo_box(g) -> AABB:
	var P: PackedFloat32Array = g.pos; var lo := Vector3(INF, INF, INF); var hi := -lo
	var a := [INF, INF, INF]; var b := [-INF, -INF, -INF]
	for i in range(0, P.size(), 3):
		for c in 3:
			var v: float = P[i + c]; a[c] = minf(a[c], v); b[c] = maxf(b[c], v)
	return AABB(Vector3(a[0], a[1], a[2]), Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]))

# ------------------------------------------------------------------ closed forms (turn.js)
func chute_x(t: float) -> float: return 68.0 + (205.0 - 68.0) * Cue.smooth(IMP, LAND_C, t)

func charlie_at(ts: float):
	var p = H.point("charlie", "root", ts)
	return p

## Charlie's boomerang hat i at time ts (turn.js hatPos, HATLIFT variant)
func hat_pos(i: int, ts: float):
	var a: float = B.HAT[i][0]; var tag: float = B.HAT[i][1]; var c: float = B.HAT[i][2]
	var ch = charlie_at(ts)
	if ch == null: return null
	var hand := [ch[0] + 2.0, 40.0, ch[2] + 14.0]; var s: Array = sw[i]; var sp := [s[0], s[1] + 44.0, s[2]]
	if ts < tag:
		var u := (ts - a) / (tag - a)
		var mid := [(hand[0] + sp[0]) * 0.5, (hand[1] + sp[1]) * 0.5 + HATLIFT[0], (hand[2] + sp[2]) * 0.5 + 40.0]
		return _bez(hand, mid, sp, u)
	var u := (ts - tag) / (c - tag); var loop := clampf(u / 0.3, 0.0, 1.0) * PI * 2.0
	if u < 0.3: return [sp[0] + cos(loop) * 13.0 - 13.0, sp[1] + 7.0 * sin(loop), sp[2] + sin(loop) * 13.0]
	var v := clampf((u - 0.3) / 0.7, 0.0, 1.0)
	var mid2 := [(sp[0] + hand[0]) * 0.5, (sp[1] + hand[1]) * 0.5 + HATLIFT[1], (sp[2] + hand[2]) * 0.5 + 44.0]
	return _bez(sp, mid2, hand, v)

## p0 (1-u)^2 + m 2u(1-u) + p1 u^2, in three.js operation order (clone().multiplyScalar().addScaledVector().addScaledVector())
static func _bez(p0: Array, m: Array, p1: Array, u: float) -> Array:
	var a := (1.0 - u) * (1.0 - u); var b := 2.0 * u * (1.0 - u); var c := u * u
	return [p0[0] * a + m[0] * b + p1[0] * c, p0[1] * a + m[1] * b + p1[1] * c, p0[2] * a + m[2] * b + p1[2] * c]

static func _hat_idx(t: float) -> int:
	for i in B.HAT.size():
		if t >= B.HAT[i][0] and t < B.HAT[i][2]: return i
	return -1

# ------------------------------------------------------------------ per frame
func update(t: float, S) -> void:
	if t >= B.DROP_T0 - 1e-6: return   # (drop) act3.drop from 86.385: drop_bhv.gd
	_boomer_and_sparks(t, S)
	_bursts(t, S)
	_beams(t, S)
	_paint(t, S)

func _boomer_and_sparks(t: float, S) -> void:
	var hi := _hat_idx(t) if t >= IMP else -1
	var trail := []
	var frame := -1
	if hi >= 0:
		var p = hat_pos(hi, t)
		if p != null:
			frame = int(floor(maxf(0.0, t * 2.0) * BOOMER_FPS + 1e-6)) % 3
			S.set_matrix(BOOMER[frame], [2.0, 0.0, 0.0, 0.0, 0.0, 2.0, 0.0, 0.0, 0.0, 0.0, 2.0, 0.0, p[0], p[1], p[2], 1.0])
		var ts: float = B.HAT[hi][0]
		while ts < t:   # (float accumulation as in JS: ts += 0.035)
			if t - ts < 0.3:
				var q = hat_pos(hi, ts)
				if q != null: trail.append({"t0": ts, "x": q[0], "y": q[1], "z": q[2], "n": 2, "speed": 6.0, "up": 2.0, "g": 10.0, "dur": 0.3, "seed": int(Cue.frame_of(ts, 1000.0)), "colors": HAT2, "tag": "hat_trail"})
			ts += 0.035
	for f in 3: S.set_visible(BOOMER[f], f == frame)
	var ev := trail
	for i in B.TREE_HITS.size():
		var te: float = B.TREE_HITS[i][0]; var p: Array = tips[int(B.TREE_HITS[i][1])]
		ev.append({"t0": te + 0.08, "x": p[0], "y": p[1], "z": p[2], "n": 14, "speed": 50.0, "up": 20.0, "g": 60.0, "dur": 0.6, "seed": 10 + i, "colors": SPARK5, "tag": "tree_sparks"})
	for i in 3:
		var s: Array = sw[i]
		ev.append({"t0": CLICKS[i], "x": s[0], "y": s[1] + 43.0, "z": s[2], "n": 22, "speed": 60.0, "up": 30.0, "g": 90.0, "dur": 0.5, "seed": 70 + i, "colors": SW3, "tag": "switch_sparks"})
	if t < IMP:
		for i in B.CUE["roll"].size():
			ev.append({"t0": B.CUE["roll"][i], "x": -96.0 + (22.0 if i % 2 else -22.0), "y": 7.0, "z": 4.0, "n": 4, "speed": 34.0, "up": 30.0, "g": 120.0, "dur": 0.22, "seed": 90 + i, "colors": ["#ffe14d", "#ffffff"], "tag": "chings"})
	_inst(S, "burst_sparks", sparks.run(t, ev), ev, [1.0, 1.0, 1.0], 2.5)

func _bursts(t: float, S) -> void:
	var ev := []
	var hs := ["jade", "max", "charlie"]
	for i in 3:
		var n: String = hs[i]; var tl := LAND_C if n == "charlie" else LAND_J; var x := chute_x(tl)
		ev.append({"t0": tl, "x": x + (9.0 if n == "jade" else (-10.0 if n == "max" else 0.0)), "y": 0.0, "z": ZOF[n], "n": 12, "speed": 40.0, "up": 18.0, "g": 120.0, "dur": 0.6, "seed": 3 + i, "size": 1.2, "tag": "landing"})
	if t >= 82.2: ev.append_array(puffs)
	# (drum-block dust: TP.bricks at CUE.roll times + 0.3 s, all dead after 79.6)
	for i in 3:
		var q: Array = SEGS3[i]
		ev.append({"t0": q[2] + 0.05, "x": (q[0] + q[1]) / 2.0, "y": 0.0, "z": 0.0, "n": 40, "speed": 70.0, "up": 26.0, "g": 140.0, "dur": 0.7, "seed": 120 + i, "size": 1.6, "spread": (q[1] - q[0]) / 2.0, "tag": "segment_dust"})
	_inst(S, "burst_burst", burst.run(t, ev), ev, C3.hex("#e8dcc6"), 0.0)

func _inst(S, id: String, r: Dictionary, ev: Array, em: Array, ei: float) -> void:
	var tags := []
	for e in ev: tags.append(e.get("tag", ""))
	S.set_inst(id, {"n": r["n"], "m": r["m"], "c": r["c"], "e": r["e"], "tags": tags, "em": em, "ei": ei, "col": [1.0, 1.0, 1.0]})
	S.set_visible(id, r["n"] > 0)

func _beams(t: float, S) -> void:
	# ---- Max's chord: guitar -> switch on the click (CLICKS = pairs 0..2)
	var ci := -1
	for i in 3:
		if t >= Cue.snap(CLICKS[i]) - 1e-6 and t < CLICKS[i] + 0.2: ci = i; break
	var on := false
	if ci >= 0 and t >= IMP:
		var a = H.point("max", "guitar_strum", t)
		if a == null:
			var r = H.point("max", "root", t)
			if r != null: a = [r[0] + 16.0, 25.0, r[2]]
		if a != null:
			var s: Array = sw[ci]
			on = _beam(S, "beam", [a, [s[0], s[1] + 43.0, s[2]]], clampf((t - CLICKS[ci] + 0.034) / 0.08, 0.0, 1.0), 0.9 * 0.8, 0.9 * 4.0 * 0.8)
	if not on: S.set_visible("beam_seg0_core", false); S.set_visible("beam_seg0_glow", false)
	# ---- Jade's flick: pencil hand -> cypress tip (the tree colours from the tip down)
	var fl := -1
	for i in B.TREE_HITS.size():
		var te: float = B.TREE_HITS[i][0]
		if t >= te - 0.02 and t < te + 0.16: fl = i; break
	on = false
	if fl >= 0 and t >= IMP:
		var te: float = B.TREE_HITS[fl][0]; var a = H.point("jade", "pencil_tip", t)
		if a != null: on = _beam(S, "beam2", [a, tips[int(B.TREE_HITS[fl][1])]], clampf((t - te + 0.02) / 0.1, 0.0, 1.0), 1.1 * 0.9, 1.1 * 4.0 * 0.9)
	if not on: S.set_visible("beam2_seg0_core", false); S.set_visible("beam2_seg0_glow", false)

func _beam(S, key: String, pts: Array, p: float, rc: float, rg: float) -> bool:
	var seg: Dictionary = Beam.segments(pts, p)[0]
	var vis: bool = p > 0.0 and seg["v"]
	for part in [["_seg0_core", rc], ["_seg0_glow", rg]]:
		var id: String = key + part[0]
		S.set_visible(id, vis)
		if vis: S.set_matrix(id, Beam.matrix(seg, part[1])); S.set_mat(id, beam_col[id])
	return vis

func _paint(t: float, S) -> void:
	for hit in B.TREE_HITS:
		var k: int = int(hit[1]); var s := Cue.since(t, float(hit[0])); var ly := [0.0, 0.0]
		if s >= 0.0:
			var u := 1.0 - pow(1.0 - clampf((s - 0.08) / 0.55, 0.0, 1.0), 2.0)
			var h: float = av[k]["h"]; ly = [av[k]["base"] + h + 40.0 - (h + 80.0) * u, 28.0]
		S.set_mat("avenue_%d" % k, {"uLY": ly})
