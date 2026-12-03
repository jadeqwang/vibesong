extends "res://addons/playthru/behaviour/behaviour.gd"
## Act-3 behaviour module "v2_fx_bhv" (unit FX, engine/checkpoints/native_verse2_fx.md): the HERO-COUPLED effects of act3 verse 2
## (engine/src/scenes/act3/verse2_r5.js frame(), 94.204-107.15), pure functions of song time + hero anchors + the room state.
## Runs after W's verse-2 behaviour (act3_bhv.gd MODULES) so it reads the posed Room B props (tripod / receiver gems) and S.cam.
## ROOM 2 (t < 101.0):
##   cap       PB.cap: Charlie throws his cap to the trampoline spot (in hand from CH.throw - .15), it squashes on his two bounces, is
##             flung back and caught (CH.caught). Live smooth Charlie: his OWN glTF cap (worn_prop prop_node; the cast hides the worn
##             cap in its "external" window) at real size; else dropfx_cap (engine capGeo, tan). One canonical cap look.
##   ladybug   Q.ladybug rides the cap: on the free cap while it flies, else Q.rideCap (the crown + (-3, -1.5, 0)), 'idle' crawl
##   beetle    PB.bugs.beetle 'bug' (rolling in circles, ringR 7) inside the gear housing, out and away after the poke (BEETLE.out)
##   firefly   PB.bugs.firefly on the cypress avenue[1] (C2 cutaway), glow 0.1 / glitch 1 / 0.9; PB.glitchOn -> v2fx_glitch (checker)
## ROOM B (t >= 101.0):
##   beam      R.beams[0]: amp lens -> sea-stack splash (before the plant), lens -> tripod crystal -> receiver 2 (curtain open) or stopped
##             at the curtain; grow over .12 s, width pulses, moth-bonk stall flicker, screen-thin in first person (camera distance)
##   glows     R.glowAt 0 (lens), 1 (stack / curtain end), 2 / 5 (tripod crystal meets), 4 (receiver lit), 6 / 7 (first person: receiver
##             behind its curtain, the socket) -> dropfx_glow*; receiver 2's Crystal.glow -> v2fx_cglow_recv; Crystal.lit emissive + spin
##             on W's gems roomb_tp_gem / roomb_recv_gem; Crystal.pulse ring -> roomb_recv_pulse
##   moth      PB.bugs.moth 'dance' on the tripod -> receiver line, two bonks (RB.MOTH), leaves 105.55-106.0 -> v2fx_mo_*
##   cap2      the spare cap pulled from his cap (tPull) and placed on the plate (TB.hatDrop): a copy of his glTF cap, else v2fx_cap2
##   ladybug   Q.rideCap the whole room (incl. the k08b frame)
##   crosshair R.cross (first person 103.581-104.803): ring + dot snapping onto the socket, pop, dot fade after the plant ->
##             cross_state() (native_main (v2fx) composites it with playthru PlaythruReticleLayer after the post chain)
## HERO ANCHORS: as drop_fx_bhv (live smooth cast via PlaythruCharacter.anchor(), else the engine's points: data/v2fx/anchors_engine.json,
## 120 Hz, tools/v2fx_data.py). ctx.fx_src = "engine" forces the engine points + engine room points (state parity); "off" hides all.
## ROOM STATE (open / lit / stall / tLit / Charlie's heading): W's hero_tracks.json (world_v2a) when present, else the anchors table.
const Cue = preload("res://addons/playthru/behaviour/cue.gd")
const Beam = preload("res://addons/playthru/behaviour/beam.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const Reticle = preload("res://addons/playthru/behaviour/reticle_layer.gd")

const U := 44.375
const T0 := 94.204
const TB0 := 101.0                                       # Room B
const HS := 1.3777325922929233                           # R.hs
const VOXEL := 0.45
# talos_plan.js R2 / R2_5
const TOP2 := 10.0
const CAPSPOT := [608.0, 392.0]
const CH := {"throw": 94.97, "hatDown": 95.06, "on": 95.16, "boing": 95.255, "land": 95.6, "caught": 95.8}
const HOUSING := [668.0, 44.0, 329.0]
const BEETLE := {"out": 96.26, "gone": 97.2}
const FFW := [96.7, 98.25]
const GLITCH := [97.45, 97.55]
const C4 := 100.735                                      # R2_5.SHOT4: the ladybug close-up
# talos_plan.js RB5
const TOPB := 10.0
const SOCKET := [990.0, 468.0]
const RECV := [1118.0, 392.0]
const CURTAIN := [1101.0, 402.0]
const PLATE := [936.0, 510.0]
const TB := {"amp": 101.36, "plate": 103.45, "plant": 104.7, "pull": 105.2, "hatDrop": 105.52, "tip": 105.68, "snap": [104.35, 104.45]}
const MOTH := [104.9, 105.3]
const FP := [103.581, 104.803]                           # SHOT_B[2], SHOT_B[3]
const CRYS := {"recv": {"r": 4.6, "glowK": 1.0, "emiK": 1.0}, "tp": {"r": 1.9, "glowK": 0.0, "emiK": 0.12}}
const GEM_EMI := "#ff5fd2"
const ANCH := "res://data/v2fx/anchors_engine.json"
const RIGS := "res://data/v2fx/rigs.json"
const TREE := "res://data/v2fx/glitch_tree.json"
const TAIL_EMI := [1.0, 0.6866853124288864, 0.06847816983662762]   # firefly tail #ffd84a (linear)
const CAP_S2 := 1.15 * HS * 1.3                         # Room 2 free cap scale (cs * 1.3)
const CAP_FREE_K := 1.3                                 # (st, Jade 12-03 "like the master") glTF thrown cap in flight: 1.3x its real size (eased in/out at release/catch)
const V2_END := 107.22                                  # (st) last verse-2 frame rendered natively: s2 = 107.2
const CAP2_K := 2.0                                     # (st, Jade 12-03) the spare cap: 2x his worn cap, as the master
const SEEDS := {"ladybug": 1.0, "beetle": 2.0, "moth": 3.0, "firefly": 5.0}

var beats
var tab := {}
var tracks := {}
var nodes := {}
var src := "auto"
var rigs := {}
var tree := {}           # {c: [x,y,z], r, ymin, ymax, m}
var ids := []
var cross_st := {"on": false}
var tPlant := TB["plant"]
var tLit := 105.0
var aspect := 16.0 / 9.0
## crosshair soft-clamp (NDC) to the master's observed envelope f0284-f0318 (|x| <= .25, y in [-.55, .45]): the engine formula aims at a
## point ~28 cm below the eye, so small eye differences throw the ring off screen (headless -1.67 at 104.5). ctx "v2fx_cross_clamp":
## {} = the engine formula exactly (parity tests), else {x: [lo, hi], y: [lo, hi]}.
var cross_clamp := {"x": [-0.25, 0.25], "y": [-0.55, 0.45]}
## smooth saturation into [lo, hi]: identity-like near the middle, tanh toward the bounds (never reaches them)
static func soft_clamp(v: float, lo: float, hi: float) -> float:
	var c := (lo + hi) * 0.5; var h := (hi - lo) * 0.5
	return c + h * tanh((v - c) / h)
var gem_fx := false      # W's v2_bhv owns the crystal GEOMETRY (gem emissive + spin, receiver pulse ring); true = this module writes them (tests)

func setup(c: Dictionary) -> void:
	super.setup(c)
	beats = c.get("beats")
	tab = JSON.parse_string(FileAccess.get_file_as_string(ANCH))
	rigs = JSON.parse_string(FileAccess.get_file_as_string(RIGS))
	var tj = JSON.parse_string(FileAccess.get_file_as_string(TREE)); tree = tj["box"]; tree["m"] = tj["m"]
	tLit = float(tab.get("tLit", 105.0))
	for p in [str(c.get("world", "")).path_join("hero_tracks.json"), ProjectSettings.globalize_path("res://../drop_oracle/world_v2a/hero_tracks.json")]:
		if FileAccess.file_exists(p):
			var tr = JSON.parse_string(FileAccess.get_file_as_string(p))
			if tr is Dictionary and tr.has("room"): tracks = tr; break   # W's verse-2 schema (rooms '2' / 'B')
	if not tracks.is_empty() and tracks.has("roomB") and tracks["roomB"].has("tLit"): tLit = float(tracks["roomB"]["tLit"])
	if tracks.is_empty(): print("[v2_fx_bhv] no verse-2 hero_tracks.json: room state from the anchors table (tLit %.3f)" % tLit)
	nodes = c.get("smooth_nodes", {})
	src = str(c.get("fx_src", "auto"))
	gem_fx = bool(c.get("v2fx_gems", false))
	if c.has("v2fx_cross_clamp"): cross_clamp = c["v2fx_cross_clamp"]
	if c.has("width") and c.has("height"): aspect = float(c["width"]) / float(c["height"])
	ids = []
	for k in 2: ids.append_array(["dropfx_beam_seg%d_core" % k, "dropfx_beam_seg%d_glow" % k])
	for k in 8: ids.append("dropfx_glow%d" % k)
	ids.append_array(["dropfx_cap", "v2fx_cap2", "v2fx_cglow_recv", "v2fx_glitch"])
	for p in rigs["firefly"]["parts"]: if p["mesh"] != null: ids.append("dropfx_ff_" + str(p["name"]))
	for pre in {"lb": "ladybug", "bt": "beetle", "mo": "moth"}.keys():
		for p in rigs[{"lb": "ladybug", "bt": "beetle", "mo": "moth"}[pre]]["parts"]: if p["mesh"] != null: ids.append("v2fx_%s_%s" % [pre, p["name"]])

func covers() -> Array: return ids

## native_main (v2fx): the crosshair overlay state for the frame being finished (PlaythruReticleLayer.apply): the engine draws the
## ui2d every motion-blur sub-frame (accumulated): the reticle is drawn once at the MEAN of this frame's sub-frame states (shutter .33 / 30)
var _ch := []
func cross_state() -> Dictionary:
	if _ch.is_empty() or not cross_st.get("on", false): return cross_st
	var t1: float = _ch[-1][0]; var n := 0; var acc := {}
	for e in _ch:
		if e[0] < t1 - 0.34 / 30.0 or not e[1].get("on", false): continue
		n += 1
		for k in ["x", "y", "ring_op", "ring_scale", "dot_op", "rim_op"]: acc[k] = acc.get(k, 0.0) + float(e[1][k])
	var out := {"on": true}
	for k in acc: out[k] = acc[k] / n
	return out

# ------------------------------------------------------------------ tables
func _tab_at(t: float) -> Array:
	var A: Array = tab["samples"]; var f := (t - float(tab["t0"])) * float(tab["rate"])
	var i := clampi(int(floor(f)), 0, A.size() - 2); return [A[i], A[i + 1], clampf(f - i, 0.0, 1.0)]

static func _lerp3(a: Array, b: Array, u: float) -> Array: return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]
static func _add(a: Array, b: Array) -> Array: return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
static func _sub(a: Array, b: Array) -> Array: return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
static func _mul(a: Array, k: float) -> Array: return [a[0] * k, a[1] * k, a[2] * k]
static func _dot(a: Array, b: Array) -> float: return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
static func _len(a: Array) -> float: return sqrt(_dot(a, a))
static func _norm(a: Array) -> Array: var l := _len(a); return _mul(a, 1.0 / l) if l > 0.0 else a

## engine table value: hero what (hR, hL, head, root, capJ, capUp) or a room key (camq, camp, crys, lit, open5)
func eng(hero: String, what: String, t: float):
	var r := _tab_at(t); var a: Dictionary = r[0]; var b: Dictionary = r[1]
	if hero == "":
		var va = a.get(what); var vb = b.get(what)
		if va == null or vb == null: return va if vb == null else vb
		if what == "camq" or not (va is Array) or va.size() != 3: return va if r[2] < 0.5 else vb
		return _lerp3(va, vb, r[2])
	var ha = a.get(hero, {}).get(what); var hb = b.get(hero, {}).get(what)
	if ha == null: return hb
	if hb == null or not (ha is Array) or ha.size() != 3: return ha
	return _lerp3(ha, hb, r[2])

const _ALIAS := {"hand_r": ["hand_r", "hand_R", "palm_r", "palm_R"], "hand_l": ["hand_l", "hand_L", "palm_l", "palm_L"], "head": ["head"], "root": ["root", "hips"]}
const _KEY := {"hand_r": "hR", "hand_l": "hL", "head": "head", "root": "root"}
const _BONE := {"hand_r": "RightHand", "hand_l": "LeftHand", "head": "Head", "root": "Hips"}

func live(hero: String) -> bool: return src != "engine" and src != "off" and nodes.has(hero) and nodes[hero] != null and nodes[hero].visible

## the hero point (engine units): the live smooth cast if posed, else the engine's
func anchor(hero: String, what: String, t: float):
	if live(hero):
		var p: Variant = _live(nodes[hero], what)
		if p is Array: return p
	return eng(hero, _KEY[what], t)

func _live(N, what: String):
	var v = null
	if N.has_method("anchor"):
		for nm in _ALIAS.get(what, [what]):
			var an = N.anchor(nm)
			if an is Node3D: v = an.global_position; break
			if an is Vector3: v = an; break
	if v == null and _BONE.has(what) and N.get("skel") != null and N.get("bidx") != null and N.bidx.has(_BONE[what]):
		var sk: Skeleton3D = N.skel; v = sk.global_transform * sk.get_bone_global_pose(N.bidx[_BONE[what]]).origin
	if v is Vector3: return [v.x * U, v.y * U, v.z * U]
	return null

## engine hero heading h (roomXTracksR5 .state(t).h): W's tracks, else the table
func heading(hero: String, t: float) -> float:
	if not tracks.is_empty():
		var A: Array = tracks["heroes"][hero]; var f := (t - float(tracks["from"])) * float(tracks["hz"])
		var i := clampi(int(floor(f)), 0, A.size() - 2); var u := clampf(f - i, 0.0, 1.0)
		return float(A[i][3]) + wrapf(float(A[i + 1][3]) - float(A[i][3]), -PI, PI) * u
	var h = eng(hero, "h", t); return float(h) if h != null else 0.0

## Room B state at t: {open (bool open > .5), lit} from W's s[] (120 Hz, nearest) or the table
func room_b(t: float) -> Dictionary:
	if not tracks.is_empty() and tracks.has("s"):
		var f := (t - float(tracks["from"])) * float(tracks["hz"]); var i := clampi(int(round(f)), 0, tracks["s"].size() - 1)
		var s: Dictionary = tracks["s"][i]
		if s.has("open"): var o := float(s["open"]) > 0.5; return {"open": o, "lit": t >= tPlant + 0.03 and o and not stall(t)}
	var A: Array = tab["samples"]; var s0: Dictionary = A[clampi(int(round((t - float(tab["t0"])) * float(tab["rate"]))), 0, A.size() - 1)]
	# litAt (verse2_r5.js): t >= tPlant + .03 && openAt(t) > .5 && !stall(t); the table's lit flag stands in for openAt after the plant
	return {"open": bool(s0.get("open5", false)), "lit": t >= tPlant + 0.03 and bool(s0.get("lit", false) or s0.get("open5", false)) and not stall(t)}

static func stall(t: float) -> bool:
	for tb in MOTH: if t >= tb and t < tb + 0.2: return true
	return false

## a Room B gem's posed world matrix (W's roomb_* objects) or null; centre = its translation
func _gem(S, who: String) -> Variant:
	var o: Dictionary = S.objs.get("roomb_%s_gem" % who, {})
	if src != "engine" and o.has("m"): return o["m"]
	return null

func crys_c(S, t: float) -> Array: return _centre(_gem(S, "tp"), "crys", t)
func recv_c(S, t: float) -> Array: return _centre(_gem(S, "recv"), "recvC", t)
func _centre(m: Variant, key: String, t: float) -> Array:
	if m is Array: return [m[12], m[13], m[14]]
	return eng("", key, t)
func cam_q(S, t: float) -> Array: return S.cam["q"] if S.cam.has("q") else eng("", "camq", t)
func cam_p(S, t: float) -> Array: return S.cam["p"] if S.cam.has("p") else eng("", "camp", t)

# ------------------------------------------------------------------ per frame
func update(t: float, S) -> void:
	cross_st = {"on": false}
	if t < T0 - 1e-6: return
	for id in ids: S.set_visible(id, false)
	_bb.clear()
	var G := _cast_cap()
	if not G.is_empty():   # the cast poses its prop node; its mask twin follows it (then the effects below may re-place both)
		var pm: MeshInstance3D = G["pm"]
		for tw in G["tw"]: tw.top_level = true; tw.visible = pm.visible; tw.global_transform = pm.global_transform
		if _c2 != null: for n in _c2: n.visible = false
	if src == "off" or t >= V2_END: return   # (st) verse 2 ends with the swirl frames (s1-s2 107.1667-107.2); the battle scene from 109.6 is stage_fx_bhv's
	if t < TB0: _room2(t, S)
	else: _roomb(t, S)
	_billboards(S, cam_q(S, t))

# ================================================================== ROOM 2
func _room2(t: float, S) -> void:
	# ---- the cap: thrown to the trampoline spot, squashed, flung back, caught
	var capRest := [CAPSPOT[0], TOP2 + 0.5, CAPSPOT[1]]
	var cap = null   # [p, euler, sy] of the free cap this frame
	if t >= CH["throw"] - 0.15 and t < CH["hatDown"] and not (t < CH["throw"] and not _cast_cap().is_empty()):   # live cast: its worn_prop holds the cap in his hand until the throw
		var h = anchor("charlie", "hand_r", t); var u := Cue.clamp01((t - CH["throw"]) / (CH["hatDown"] - CH["throw"]))
		if h != null: var p := _lerp3(h, capRest, u); p[1] += 6.0 * sin(PI * u); cap = [p, [0.0, -0.4, 0.0], 1.0]
	elif t >= CH["hatDown"] and t < CH["boing"] + 0.08:
		cap = [capRest, [0.0, -0.4, 0.0], 1.0 - 0.5 * Cue.pulse(t, [CH["on"], CH["boing"]], 0.12)]
	elif t >= CH["boing"] + 0.08 and t < CH["caught"]:
		var u := Cue.clamp01((t - CH["boing"] - 0.08) / (CH["caught"] - CH["boing"] - 0.08)); var h = anchor("charlie", "hand_r", t)
		if h != null: var p := _lerp3(capRest, h, u); p[1] += 34.0 * sin(PI * u); cap = [p, [0.4, t * 12.0, 0.0], 1.0]
	var crown = null   # world point the ladybug rides on (engine units)
	if cap != null:
		var G := _cast_cap()
		if G.is_empty():
			var m := M4.trs(cap[0][0], cap[0][1], cap[0][2], cap[1][0], cap[1][1], cap[1][2], CAP_S2, CAP_S2 * cap[2], CAP_S2)
			S.set_visible("dropfx_cap", true); S.set_matrix("dropfx_cap", m)
			crown = _add(cap[0], [0.0, 5.0 * HS, 0.0])   # engine: cap.position + (-3, 5 hs - 1.5, 0)
		else:
			var fk := 1.0 + (CAP_FREE_K - 1.0) * Cue.smooth(CH["throw"], CH["throw"] + 0.1, t) * (1.0 - Cue.smooth(CH["caught"] - 0.1, CH["caught"], t))   # (st) no size pop in his hand
			var xf := _place_cap(G, [G["pm"]] + G["tw"], cap[0], cap[1], cap[2], fk)
			crown = _xfp(xf, G["top"])
		var lb := _add(crown, [-3.0, -1.5, 0.0])
		if t >= CH["on"] and t < CH["land"]: lb[1] += 4.0 * HS * absf(sin((t - CH["on"]) * 18.0))
		_ladybug(S, t, lb)
	else: _ride_cap(S, t)
	# C4 close-up (100.735-101.0): W's camera frames the ENGINE rider (dump); with the live cast the rider sits on the smooth cap ->
	# move the camera by the same offset (rigid shift: same view of the rider, same orientation)
	if t >= C4 and live("charlie") and S.cam.has("p"):
		var h = eng("charlie", "head", t); var cu = eng("charlie", "capUp", t)
		if h != null:
			var d := _sub(ladybug_p, [h[0] - 3.0, h[1] + (float(cu) if cu != null else 10.0) - 1.5, h[2]])
			S.cam["p"] = _add(S.cam["p"], d)
			if S.cam.has("target"): S.cam["target"] = _add(S.cam["target"], d)
			if S.cam.has("focus") and S.cam["focus"] is Array: S.cam["focus"] = _add(S.cam["focus"], d)
	# ---- the beetle: in the housing, then out and away still circling
	if t >= 94.3 and t < BEETLE["gone"]:
		var u := Cue.clamp01((t - BEETLE["out"]) / (BEETLE["gone"] - BEETLE["out"]))
		var c := [HOUSING[0], HOUSING[1] + 1.2, HOUSING[2]]
		var p := c if u <= 0.0 else [c[0] + 8.0 + 110.0 * u * u, c[1], c[2] - 10.0 * u + 6.0 * sin(u * 9.0)]
		var b: float = beats.beat_at(t) * 1.5
		var A := anim_beetle(t, b, rigs["beetle"]["s"], 7.0 if u <= 0.0 else 12.0)
		_pose_bug(S, "v2fx_bt_", rigs["beetle"], M4.trs(p[0], p[1], p[2]), A)
	# ---- the firefly on the cypress (C2) + the glitch
	if t >= FFW[0] and t < FFW[1]:
		var F := firefly_v2_at(t, tree)
		var gl := t >= GLITCH[0] and t < GLITCH[1]
		var glow := 1.0 if gl else (0.9 if t > 97.7 else 0.1)
		var A := anim_firefly(t, rigs["firefly"]["s"], glow)
		_pose_bug(S, "dropfx_ff_", rigs["firefly"], M4.trs(F["p"][0], F["p"][1], F["p"][2], 0.0, F["yaw"], 0.9), A)
		var ei := 0.15 + 2.4 * glow; S.set_mat("dropfx_ff_tail", {"emissive": [TAIL_EMI[0] * ei, TAIL_EMI[1] * ei, TAIL_EMI[2] * ei]})
		if gl:
			S.set_visible("v2fx_glitch", true); S.set_matrix("v2fx_glitch", tree["m"])
			S.set_mat("v2fx_glitch", {"uC": F["p"], "uR": 16.0 * HS})

## SOURCE OF TRUTH for the C2 firefly (W's C2 camera reads its y): the bug on the cypress avenue[1] at t in FFW.
## tree box = {c, r, ymin, ymax} (engine units). -> {v, p, yaw}
static func firefly_v2_at(t: float, box: Dictionary) -> Dictionary:
	if t < FFW[0] or t >= FFW[1]: return {"v": false, "p": box["c"], "yaw": 0.0}
	var u := (t - FFW[0]) / (FFW[1] - FFW[0]); var H: float = box["ymax"] - box["ymin"]
	var y: float = box["ymin"] + (0.35 + 0.2 * u) * H
	var rr: float = box["r"] * (1.0 - 0.35 * ((y - box["ymin"]) / H)) + 1.5; var ang := 0.9 + 0.6 * u
	return {"v": true, "p": [box["c"][0] + rr * cos(ang) * 0.6, y, box["c"][2] + rr * sin(ang)], "yaw": -ang + PI / 2.0}

## SOURCE OF TRUTH for the ladybug (W's C4 close-up camera: Q.ladybug.position): the last posed rider position (engine units)
var ladybug_p := [0.0, 0.0, 0.0]

func _ladybug(S, t: float, p: Array) -> void:
	ladybug_p = p
	_pose_bug(S, "v2fx_lb_", rigs["ladybug"], M4.trs(p[0], p[1], p[2], 0.0, 0.4, 0.0), anim_ladybug(t, rigs["ladybug"]["s"]))
	for n in ["spotsL", "spotsR"]: S.set_mat("v2fx_lb_" + n, {"emissive": [0.0, 0.0, 0.0]})   # 'idle': flash 0 (the export's material track carries a flashing frame)

## Q.rideCap(fig, t): (head.x - 3, head.y + capUp - 1.5, head.z); live cast: the worn cap's crown + (-3, -1.5, 0)
func _ride_cap(S, t: float) -> void:
	var G := _cast_cap()
	if not G.is_empty():
		var L = G["L"]; var c := _xfp(L.prop_xf, G["top"]); _ladybug(S, t, _add(c, [-3.0, -1.5, 0.0])); return
	var h = eng("charlie", "head", t); var cu = eng("charlie", "capUp", t)
	if h == null: return
	_ladybug(S, t, [h[0] - 3.0, h[1] + (float(cu) if cu != null else 10.0) - 1.5, h[2]])

# ================================================================== ROOM B
func _roomb(t: float, S) -> void:
	var lens: Array = tab["lens0"]; var stackHit: Array = tab["stackHit"]
	var rc := recv_c(S, t); var c := crys_c(S, t)
	var st := room_b(t); var open: bool = st["open"]; var lit: bool = st["lit"]
	var fp := t >= FP[0] and t < FP[1]
	var ampOn := t >= TB["amp"] + 0.04
	var camq := cam_q(S, t)
	var tpK := 0.0
	if ampOn:
		var pts := [lens]; var end = null
		if t >= tPlant:
			pts.append(c)
			if open: pts.append(rc)
			else:
				var d := _sub(rc, c); var n := _norm([RECV[0] - SOCKET[0], 0.0, RECV[1] - SOCKET[1]])
				end = _add(c, _mul(d, (_dot(_sub([CURTAIN[0], 0.0, CURTAIN[1]], c), n) - 3.0) / _dot(d, n))); pts.append(end)
		else: pts.append(stackHit); end = stackHit
		var wk := 1.0
		if fp:
			var cp := cam_p(S, t); var dmin := 1e9
			for i in range(1, pts.size()):
				var a: Array = pts[i - 1]; var ab := _sub(pts[i], a); var u := Cue.clamp01(_dot(_sub(cp, a), ab) / maxf(1e-6, _dot(ab, ab)))
				dmin = minf(dmin, _len(_sub(cp, _add(a, _mul(ab, u)))))
			wk = minf(1.0, maxf(0.08, dmin / 220.0))
		var grow := Cue.clamp01((t - TB["amp"]) / 0.12); var bonk := (0.6 + 0.4 * absf(sin(t * 60.0))) if stall(t) else 1.0
		_beam(S, pts, grow, wk * bonk * (1.0 + 0.3 * Cue.pulse(t, [TB["amp"], tPlant, tLit], 0.2) + 0.1 * sin(t * 40.0)))
		_glow(S, 0, lens, 10.0 if fp else 22.0, 1.0)
		if end != null: _glow(S, 1, end, 30.0 + 8.0 * sin(t * 30.0), 0.95)
		if t >= tPlant:
			tpK = 0.0 if fp else 0.7; var gk := 0.3 if fp else 1.0
			_glow(S, 2, _add(c, _mul(_norm(_sub(lens, c)), 2.6)), 7.0 * gk, 0.9); _glow(S, 5, _add(c, _mul(_norm(_sub(rc, c)), 2.6)), 7.0 * gk, 0.9)
	_crystal_lit(S, "tp", c, tpK, t)
	var rk := 1.0 if lit else (0.3 if t >= tLit and stall(t) else 0.0)
	_crystal_lit(S, "recv", rc, rk, t)
	if lit: _glow(S, 4, rc, 30.0, 1.0)
	if gem_fx: _pulse(S, rc, t - tLit, _norm([SOCKET[0] - RECV[0], 0.0, SOCKET[1] - RECV[1]]), 0.7, 1.6)
	# ---- the spare cap: out of his cap, onto the plate
	var tPull: float = TB["pull"] + 0.06
	if t >= tPull - 0.02:
		var p: Array; var e: Array; var k: float
		if t < TB["hatDrop"]:
			var h = anchor("charlie", "hand_r", t); if h == null: h = [0.0, -1e4, 0.0]
			p = _add(h, [0.0, -2.0, 0.0]); e = [0.0, -heading("charlie", t), 0.2]; k = 0.5 + 0.5 * Cue.smooth(tPull - 0.02, tPull + 0.12, t)
		else: p = [PLATE[0] - 4.0, TOPB + 2.5, PLATE[1] + 4.0]; e = [0.0, 0.6, 0.0]; k = 1.0
		var G := _cast_cap()
		if G.is_empty():
			var cs := HS * k; S.set_visible("v2fx_cap2", true); S.set_matrix("v2fx_cap2", M4.trs(p[0], p[1], p[2], e[0], e[1], e[2], cs, cs, cs))
		else: _place_cap(G, _cap2_nodes(G), p, e, 1.0, k * CAP2_K)   # (st) 2x
	# ---- the moth: drawn to the tripod -> receiver line, bonks twice, leaves
	if t >= 104.55 and t < 106.0:
		var k := 0.42 + 0.06 * sin((t - 104.0) * 1.3); var onBeam := _lerp3(c, rc, k)
		var off := [0.0, 9.0 * HS + 3.0 * sin(t * 7.0), 7.0 * HS + 4.0 * sin(t * 4.3)]; var spin := 0.0
		for tb in MOTH:
			var s: float = t - tb
			if s > -0.18 and s < 0.0: var u := (s + 0.18) / 0.18; off = _mul(off, 1.0 - 0.85 * u * u)
			elif s >= 0.0 and s < 0.4:
				var u := s / 0.4; off = _mul([0.0, 9.0 * HS, 7.0 * HS], 0.15 + 1.1 * sin(PI * minf(1.0, u * 1.4)) + 0.2 * u)
				off[1] -= 6.0 * HS * sin(PI * u); spin = 7.0 * (1.0 - u) * sin(u * 20.0)
		var lv := Cue.smooth(105.55, 106.0, t); off = _add(off, [-30.0 * lv, 40.0 * lv, 30.0 * lv])
		var p := _add(onBeam, off); p[1] -= 5.0 * HS
		_pose_bug(S, "v2fx_mo_", rigs["moth"], M4.trs(p[0], p[1], p[2], spin * 0.3, -2.2 + 0.4 * sin(t * 2.0), spin * 0.2), anim_moth(t, beats.beat_at(t) * 2.0, rigs["moth"]["s"]))
	# ---- the ladybug rides his cap
	_ride_cap(S, t)
	# ---- first person: the crosshair; receiver 2 behind its curtain, the socket under the crosshair
	if fp:
		var fov = S.cam.get("fov", eng("", "camfov", t)); var cam := {"p": cam_p(S, t), "q": camq, "fov": float(fov) if fov != null else 80.0}
		var sp := Reticle.project([SOCKET[0], TOPB + 50.0, SOCKET[1]], cam, aspect)
		var snap := Cue.smooth(TB["snap"][0], TB["snap"][1], t) * (1.0 - Cue.smooth(tPlant - 0.02, tPlant + 0.1, t))
		var pop := Cue.pulse(t, [TB["snap"][1] - 0.05], 0.12)
		var cx: float = sp[0] * snap; var cy: float = sp[1] * snap
		if not cross_clamp.is_empty():   # DELIBERATE DEVIATION from verse2_r5.js (coordinator / Jade): keep the ring inside the master's envelope
			cx = soft_clamp(cx, cross_clamp["x"][0], cross_clamp["x"][1]); cy = soft_clamp(cy, cross_clamp["y"][0], cross_clamp["y"][1])
		cross_st = {"on": true, "x": cx, "y": cy, "ring_op": 0.75 * snap, "ring_scale": 1.0 + 0.6 * pop,
			"dot_op": 0.95 * (1.0 - 0.6 * Cue.smooth(tPlant + 0.1, tPlant + 0.4, t)), "rim_op": 0.45}
		_ch.append([t, cross_st]); if _ch.size() > 16: _ch.pop_front()
		if t < tPlant: _glow(S, 6, rc, 30.0, 0.55); _glow(S, 7, [SOCKET[0], TOPB + 3.0, SOCKET[1]], 26.0 + 4.0 * sin(t * 9.0), 0.8)

func _beam(S, pts: Array, grow: float, width: float) -> void:
	var segs := Beam.segments(pts, grow)
	for k in 2:
		var on: bool = k < segs.size() and segs[k]["v"]
		for part in [["core", 1.15], ["glow", 4.6]]:
			var id := "dropfx_beam_seg%d_%s" % [k, part[0]]
			S.set_visible(id, on)
			if on: S.set_matrix(id, Beam.matrix(segs[k], part[1] * width))

var _bb := {}
func _glow(S, k: int, p: Array, size: float, op: float) -> void:
	var id := "dropfx_glow%d" % k
	S.set_visible(id, true); S.set_mat(id, {"opacity": op}); _bb[id] = [p, size]

func _billboards(S, q: Array) -> void:
	for id in _bb: S.set_matrix(id, Beam.billboard(_bb[id][0], q, _bb[id][1]))
	_bb.clear()

## Crystal.lit(k, t): gem emissiveIntensity 3.5 k emiK, gem.rotation.y = 1.6 t k (on W's posed gem), glow sprite (glowK > 0)
func _crystal_lit(S, who: String, c: Array, k: float, t: float) -> void:
	var C: Dictionary = CRYS[who]; var gid := "roomb_%s_gem" % who
	var m = _gem(S, who)
	if gem_fx and m != null:
		S.set_matrix(gid, M4.mul(m, M4.rot_y(t * 1.6 * k)))
		var e := C3.hex(GEM_EMI); var ei: float = 3.5 * k * C["emiK"]; S.set_mat(gid, {"emissive": [e[0] * ei, e[1] * ei, e[2] * ei]})
	if who == "recv" and k > 0.01 and C["glowK"] > 0.0:
		S.set_visible("v2fx_cglow_recv", true); S.set_mat("v2fx_cglow_recv", {"opacity": minf(1.0, k * 1.2)})
		_bb["v2fx_cglow_recv"] = [c, C["r"] * (5.0 + 2.5 * k) * k * C["glowK"]]

## Crystal.pulse(age, axis, dur, size) on receiver 2: ring scale r size (1.4 + 5u), opacity (1 - u)^2, facing c + axis (lookAt)
func _pulse(S, c: Array, age: float, axis: Array, dur: float, size: float) -> void:
	if age < 0.0 or age > dur: return
	var u := age / dur; var s: float = CRYS["recv"]["r"] * size * (1.4 + 5.0 * u)
	var z := Vector3(axis[0], axis[1], axis[2]).normalized(); var x := Vector3.UP.cross(z).normalized(); var y := z.cross(x)
	S.set_visible("roomb_recv_pulse", true); S.set_mat("roomb_recv_pulse", {"opacity": (1.0 - u) * (1.0 - u)})
	S.set_matrix("roomb_recv_pulse", [x.x * s, x.y * s, x.z * s, 0.0, y.x * s, y.y * s, y.z * s, 0.0, z.x * s, z.y * s, z.z * s, 0.0, c[0], c[1], c[2], 1.0])

# ================================================================== bugs (creatures/bugs.js ANIMS + feature_anims.js commonAnim)
## part deltas: {name: {p: [dx, dy, dz], r: [rx, ry, rz], s: [sx, sy, sz]}} on top of the rest offsets (rest rotations are identity),
## "_root": the inner group's {p, r} (beetle 'bug'). Pure functions of (t, beat).
static func _J(A: Dictionary, n: String) -> Dictionary:
	if not A.has(n): A[n] = {"p": [0.0, 0.0, 0.0], "r": [0.0, 0.0, 0.0], "s": [1.0, 1.0, 1.0]}
	return A[n]

static func blink_at(t: float, period: float, phase: float, dur: float = 0.13) -> float:
	var u := fmod(fmod(t + phase, period) + period, period); return sin(PI * u / dur) if u < dur else 0.0

static func _common(A: Dictionary, t: float, seed: float) -> void:
	var bl := blink_at(t, 3.1 + seed * 0.37, seed * 1.3)
	for n in ["eyeL", "eyeR"]: _J(A, n)["s"][1] = maxf(0.08, 1.0 - 0.9 * bl)
	for n in ["antL", "antR"]:
		var sd := 1.0 if n == "antL" else -1.0; var j := _J(A, n); j["r"][0] += sd * 0.08 * sin(t * 2.3 + seed); j["r"][2] += 0.07 * sin(t * 1.7 + seed * 2.0)

static func _legs(A: Dictionary, ph: float, amp: float, lift: float) -> void:
	for s in [1.0, -1.0]:
		for i in 3:
			var p := ph * PI * 2.0 + float((i + (0 if s > 0.0 else 1)) % 2) * PI; var j := _J(A, "leg%s%d" % ["L" if s > 0.0 else "R", i])
			j["r"][1] += s * amp * sin(p); j["r"][0] += -s * lift * maxf(0.0, cos(p))

static func _wings(A: Dictionary, a: float, names: Array = ["wingL", "wingR"]) -> void:
	for n in names: _J(A, n)["r"][0] += (1.0 if str(n).ends_with("L") else -1.0) * a

static func anim_ladybug(t: float, s: float) -> Dictionary:   # 'idle'
	var A := {}; _common(A, t, SEEDS["ladybug"])
	_J(A, "body")["p"][1] += s * 0.25 * sin(t * 2.6); _J(A, "head")["r"][1] = 0.12 * sin(t * 0.8 + 1.0); _legs(A, t * 0.15, 0.06, 0.05)
	return A

static func anim_beetle(t: float, b: float, s: float, ringR: float) -> Dictionary:   # 'bug': the infinite loop
	var A := {}; _common(A, t, SEEDS["beetle"])
	var R := ringR * s; var a := (b / 2.0) * PI * 2.0
	A["_root"] = {"p": [R * sin(a), 0.0, R * (1.0 - cos(a)) - R], "r": [0.0, -a, 0.0]}
	_J(A, "body")["r"][0] = -0.12; _legs(A, b * 2.0, 0.45, 0.35); _J(A, "head")["r"][2] = 0.05 * sin(b * 12.0)
	return A

static func anim_moth(t: float, b: float, s: float) -> Dictionary:   # 'dance'
	var A := {}; _common(A, t, SEEDS["moth"])
	var B := _J(A, "body"); B["p"][1] += s * 3.0 * absf(sin(PI * b)); B["r"][2] += 0.1 * sin(PI * b)
	_wings(A, 0.5 * sin(PI * 2.0 * b), ["wingL", "wingR", "hwingL", "hwingR"]); _J(A, "head")["r"][2] = 0.15 * sin(2.0 * PI * b)
	_legs(A, b * 0.5, 0.25, 0.3)
	return A

static func anim_firefly(t: float, s: float, _glow: float) -> Dictionary:   # 'bug' with the glow given
	var A := {}; _common(A, t, SEEDS["firefly"])
	_wings(A, 0.35 * sin(t * 2.0 * PI * 7.3))
	var B := _J(A, "body"); B["p"][1] += s * 1.2 * sin(t * 3.1); B["p"][0] += s * 1.5 * sin(t * 1.3)
	return A

## world matrices of a rig's parts: group G * inner (_root) * rig root * parent chain * trs(rest + dp, r, s); sets prefix<part> ids
func _pose_bug(S, prefix: String, rig: Dictionary, G: Array, A: Dictionary) -> void:
	var rt: Dictionary = A.get("_root", {"p": [0.0, 0.0, 0.0], "r": [0.0, 0.0, 0.0]})
	var inner := M4.mul(G, M4.trs(rt["p"][0], rt["p"][1], rt["p"][2], rt["r"][0], rt["r"][1], rt["r"][2]))
	var rp: Array = rig.get("rootP", [0.0, 0.0, 0.0])
	var W := {"": M4.mul(inner, M4.translation(rp[0], rp[1], rp[2]))}
	if not rig.has("_order"):   # parent-first order (the dump lists parts in build order, children may come first)
		var by := {}; var order := []
		for p in rig["parts"]: by[str(p["name"])] = p
		var visit := func(n: String, f: Callable) -> void:
			if order.has(n): return
			var par = by[n]["parent"]
			if par != null: f.call(str(par), f)
			order.append(n)
		for p in rig["parts"]: visit.call(str(p["name"]), visit)
		rig["_order"] = order.map(func(n): return by[n])
	for p in rig["_order"]:
		var n := str(p["name"]); var d: Dictionary = A.get(n, {"p": [0.0, 0.0, 0.0], "r": [0.0, 0.0, 0.0], "s": [1.0, 1.0, 1.0]})
		var pp: Array = p["p"]
		var loc := M4.trs(pp[0] + d["p"][0], pp[1] + d["p"][1], pp[2] + d["p"][2], d["r"][0], d["r"][1], d["r"][2], d["s"][0], d["s"][1], d["s"][2])
		W[n] = M4.mul(W[str(p["parent"]) if p["parent"] != null else ""], loc)
		if p["mesh"] != null:
			S.set_visible(prefix + n, true); S.set_matrix(prefix + n, W[n] if not p["mesh"].has("local") else M4.mul(W[n], p["mesh"]["local"]))

# ================================================================== Charlie's own glTF cap (smooth cast worn_prop)
const ENG_FROM_CHAR := Basis(Vector3(0, 0, -1), Vector3(0, 1, 0), Vector3(1, 0, 0))   # engine capGeo frame (x brim) from the skeleton frame (z fwd)
var _gcap := {}
var _gtried := false
## {L (worn_prop layer), pm, Bc (cap bone rest basis), gs (character scale), bot / top (prop-local bottom-centre / crown)} or {}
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
			_gcap = {"L": L, "pm": pm, "Bc": Bc, "gs": sk.global_transform.basis.get_scale().x,
				"bot": Bc.inverse() * Vector3(mid.x, lo.y, mid.z), "top": Bc.inverse() * Vector3(mid.x, hi.y, mid.z), "ext": maxf(hi.x - lo.x, hi.z - lo.z), "tw": _twins(pm)}
			print("[v2_fx_bhv] free caps = Charlie's own glTF cap (worn_prop), width %.3f m x %.3f" % [_gcap["ext"], _gcap["gs"]])
			return _gcap
	print("[v2_fx_bhv] live Charlie has no worn_prop cap: engine capGeo caps")
	return {}

## place a cap node (and its colour-script MASK twin) with its bottom centre at p (engine units), engine Euler e, squash sy, size k
func _place_cap(G: Dictionary, ns: Array, p: Array, e: Array, sy: float, k: float) -> Transform3D:
	var F: float = G["gs"] * k
	var Bw: Basis = Basis.from_euler(Vector3(e[0], e[1], e[2])) * Basis.from_scale(Vector3(1.0, sy, 1.0)) * ENG_FROM_CHAR * G["Bc"] * Basis.from_scale(Vector3(F, F, F))
	var xf := Transform3D(Bw, Vector3(p[0], p[1], p[2]) / U - Bw * (G["bot"] as Vector3))
	for n in ns: n.top_level = true; n.visible = true; n.global_transform = xf
	return xf

## mask-pass twins of a mesh node (native_main _hero_look: a sibling with the same mesh on layer 2)
func _twins(pm: MeshInstance3D) -> Array:
	var out := []
	if pm.get_parent() == null: return out
	for c in pm.get_parent().get_children():
		if c != pm and c is MeshInstance3D and c.mesh == pm.mesh and c.layers == 2: out.append(c)
	return out

var _c2 = null   # [cap2 node, its mask twin]
func _cap2_nodes(G: Dictionary) -> Array:
	if _c2 == null:
		var pm: MeshInstance3D = G["pm"]; var a := MeshInstance3D.new(); a.name = "v2fx_cap2"; a.mesh = pm.mesh; a.top_level = true; a.layers = pm.layers
		for k in pm.mesh.get_surface_count(): a.set_surface_override_material(k, pm.get_active_material(k))
		var b := MeshInstance3D.new(); b.name = "v2fx_cap2_mask"; b.mesh = pm.mesh; b.top_level = true; b.layers = 2
		b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var tw: Array = G["tw"]
		for k in pm.mesh.get_surface_count(): b.set_surface_override_material(k, tw[0].get_active_material(k) if not tw.is_empty() else pm.get_active_material(k))
		pm.get_parent().add_child(a); pm.get_parent().add_child(b); _c2 = [a, b] if not tw.is_empty() else [a]
	return _c2

static func _xfp(xf: Transform3D, local: Vector3) -> Array:
	var v := xf * local; return [v.x * U, v.y * U, v.z * U]
