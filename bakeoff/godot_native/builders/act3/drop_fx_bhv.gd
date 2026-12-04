extends "res://addons/playthru/behaviour/behaviour.gd"
## Act-3 behaviour module "drop_fx_bhv" (unit FX, engine/checkpoints/native_drop_a2_fx.md): the HERO-COUPLED effects of act3.drop
## (engine/src/scenes/act3/drop_r5.js frame(), 88.05-93.0+), pure functions of song time + hero anchors. Runs after drop_bhv
## (act3_bhv.gd MODULES) so it can read the Room A state drop_bhv wrote (crystal centres) and S.cam (sprite billboards).
##   beam      R.beams[0] lens -> strut crystal -> receiver, drawn over HOP after FUNCTIONS!, heroBlock, width pulses, beamOff fade,
##             firefly flicker -> dropfx_beam_seg{0,1}_{core,glow}
##   glows     R.glowAt 0/1 (crystal / receiver meets), 4 (receiver lit), 5 (lens), 6 (hero hit), 7 (wave spark / lens flash) +
##             the two Crystal.glow sprites (strut, receiver: Crystal.lit) -> dropfx_glow*, dropfx_cglow_* (one canonical glow texture)
##   cable     R.setCable: plug in Max's hand (guitar -> hand, sag 5) from plugT0 89.06, guitar -> amp jack (sag 10) LZ.plug 89.69-93.8
##             -> rooma_cable0-13
##   wave      waveFx (v45 'wave'): sound-wave rings guitar -> lens on each stroke, the spark down the cable, the hot cable
##             -> rooma_fx45_ring0-8, rooma_fx45_hot0-13, glow 7
##   hat       PB.cap in Charlie's right hand (POP - .24 .. POP), Q.canopy bloom / glide / fold back to the head (POP .. LAND_T + .16),
##             Q.strings to both hands -> dropfx_cap, dropfx_canopy, rooma_string0-3
##   firefly   PB.bugs.firefly on the receiver lens (fireflyAt: hops on the heys, flies off on the third; blinks OFF the beat,
##             'bug' anim: body bob, wing flap, eye blink, antennae, tail glow) -> dropfx_ff_*. SOURCE OF TRUTH for its position:
##             static firefly_at(tc, recv_c, beats) (W's A4 camera reads it too).
## HERO ANCHORS (Jade decision round 8: beams / cables start at the Godot cast's guitar / hands, no engine-position parity):
##   anchor(hero, what, t): the live smooth cast (ctx.smooth_nodes, posed at t BEFORE the behaviour by native_main (dropfx)) via its
##   anchors API (node.anchor(what) -> Vector3 Godot m) or a child Node3D "anchor_<what>" or bones; else the engine's own points
##   (data/dropfx/anchors_engine.json, 120 Hz, tools/dropfx_data.py). what: hand_r, hand_l, head, strum. ctx.fx_src = "engine" forces
##   the engine points (state parity vs the engine dump); "off" hides every FX prop (A/B stills: the FX region mask).
## Hero STATES for world logic (heroBlock x/y/z, Charlie's heading h for the canopy) = the engine tracks (W: world_a2/hero_tracks.json),
## x/z of the blocking heroes from the smooth cast's hips when it is live.
const Cue = preload("res://addons/playthru/behaviour/cue.gd")
const Beam = preload("res://addons/playthru/behaviour/beam.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const Rng = preload("res://addons/playthru/world/rng.gd")
const RoomA = preload("res://builders/act3/rooma_w.gd")

const U := 44.375
const T0 := 86.385
const FUN := 89.95                                      # CUE.functions
const HOP := [0.1, 0.2]
const LZ := {"plug": 89.69, "up": 89.86, "hit": 89.933, "up2": 90.0, "hit2": 90.05, "fling": 90.1, "rehit": 91.11, "end": 91.4, "ins": [89.284, 90.105], "spark": 0.025}
const LZ_HITS := [89.933, 90.05, 91.11]
const HEY := [92.56, 93.18, 93.58]
const SWING0 := 91.11
const RESUME := 92.56
const SLAM := 92.86
const FUN_STOP := [90.375, 91.11]
const POP := 88.3
const LAND_T := 88.86
const HAT_OFF := [88.06, 89.02]                         # hatOff(t): POP - .24 <= t < LAND_T + .16 (Charlie's hatless variant + the prop)
const FF := {"on": 90.9, "hop": [92.56, 93.18], "off": 93.58, "gone": 94.3}
const PLUG_T0 := 89.06                                  # Max's 'clip' segment t0 (engine log: max plugs 89.060)
const CABLE_END := 93.8
const CAP_S := 1.3 * 1.3777325922929233                 # 1.3 * R.hs (heroH(W, 'jade') / 52, engine dump)
const CRYS := {"strut": {"r": 6.5, "glowK": 1.0}, "recv": {"r": 4.6, "glowK": 1.0}}
const RECV_GEM_Y := 4.6 * 1.35 + 0.6                    # fireflyAt: the bug sits on the receiver lens
const FF_RIG := "res://data/dropfx/firefly_rig.json"
const ANCH := "res://data/dropfx/anchors_engine.json"
const TAIL_EMI := [1.0, 0.6866853124288864, 0.06847816983662762]   # #ffd84a (linear)

var beats
var tab := {}            # anchors_engine.json
var tracks := {}         # world_a2/hero_tracks.json (engine hero states)
var nodes := {}          # smooth cast nodes {jade|charlie|max: PlaythruCharacter}
var src := "auto"
var lens := []
var jack := []
var plug_mode := "hand_r"
var rig := []            # firefly parts [{name, parent, p, q, s, mesh}] in parent-first order
var ids := []

func setup(c: Dictionary) -> void:
	super.setup(c)
	beats = c.get("beats")
	tab = JSON.parse_string(FileAccess.get_file_as_string(ANCH))
	lens = tab["lens"]; jack = tab["jack"]
	var ht := str(c.get("world", "")).path_join("hero_tracks.json")
	if FileAccess.file_exists(ht): tracks = JSON.parse_string(FileAccess.get_file_as_string(ht))
	else:
		var alt := ProjectSettings.globalize_path("res://../drop_oracle/world_a2/hero_tracks.json")
		if FileAccess.file_exists(alt): tracks = JSON.parse_string(FileAccess.get_file_as_string(alt))
	if tracks.is_empty(): push_warning("[drop_fx_bhv] no hero_tracks.json: heroBlock / canopy heading use the anchor table roots")
	nodes = c.get("smooth_nodes", {})
	if not nodes.is_empty(): print("[drop_fx_bhv] live anchors from the smooth cast: %s" % [nodes.keys()])
	src = str(c.get("fx_src", "auto"))
	plug_mode = str(c.get("max_plug", "hand_r"))   # (fm3) --max_plug hand_r (default) | hand_l (left hand plugs) | pre (cable already in the jack)
	var fj = JSON.parse_string(FileAccess.get_file_as_string(FF_RIG))
	rig = fj["parts"]
	ids = []
	for k in 2: ids.append_array(["dropfx_beam_seg%d_core" % k, "dropfx_beam_seg%d_glow" % k])
	for k in 8: ids.append("dropfx_glow%d" % k)
	ids.append_array(["dropfx_cglow_strut", "dropfx_cglow_recv", "dropfx_cap", "dropfx_canopy"])
	for p in rig: if p["mesh"] != null: ids.append("dropfx_ff_" + str(p["name"]))
	for k in 14: ids.append("rooma_cable%d" % k)
	for k in 4: ids.append("rooma_string%d" % k)
	for k in 9: ids.append("rooma_fx45_ring%d" % k)
	for k in 14: ids.append("rooma_fx45_hot%d" % k)

func covers() -> Array: return ids

# ------------------------------------------------------------------ anchors
func _tab_at(t: float) -> Array:
	var A: Array = tab["samples"]; var f := (t - float(tab["t0"])) * float(tab["rate"])
	var i := clampi(int(floor(f)), 0, A.size() - 2); return [A[i], A[i + 1], clampf(f - i, 0.0, 1.0)]

static func _lerp3(a: Array, b: Array, u: float) -> Array: return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]

## engine point (anchor table): hero what (hR, hL, head, strum, root) or a room key (crysC, recvC, camq)
func eng(hero: String, what: String, t: float):
	var r := _tab_at(t); var a: Dictionary = r[0]; var b: Dictionary = r[1]
	if hero == "":
		if what == "camq": return a[what] if r[2] < 0.5 else b[what]
		return _lerp3(a[what], b[what], r[2])
	var ha = a.get(hero, {}).get(what); var hb = b.get(hero, {}).get(what)
	if ha == null and hb == null:   # hero hidden in the engine here (Jade in the insert): nearest sample that has it
		var A: Array = tab["samples"]; var i := clampi(int(round((t - float(tab["t0"])) * float(tab["rate"]))), 0, A.size() - 1)
		for d in A.size():
			for j in [i - d, i + d]:
				if j >= 0 and j < A.size() and A[j].has(hero): return A[j][hero].get(what)
		return null
	if ha == null: return hb
	if hb == null: return ha
	return _lerp3(ha, hb, r[2])

const _KEY := {"hand_r": "hR", "hand_l": "hL", "head": "head", "strum": "strum", "root": "root"}
const _ALIAS := {"hand_r": ["hand_r", "hand_R", "palm_r", "palm_R", "plug_r"], "hand_l": ["hand_l", "hand_L", "palm_l", "palm_L"], "head": ["head", "cap"],
	"strum": ["strum", "guitar_strum", "strum_point"], "root": ["root", "hips"]}
const _BONE := {"hand_r": "RightHand", "hand_l": "LeftHand", "head": "Head", "root": "Hips"}

## the hero point the effect hangs on, engine units: the live smooth cast if posed, else the engine's (see header)
func anchor(hero: String, what: String, t: float):
	if src != "engine" and nodes.has(hero):
		var p: Variant = _live(nodes[hero], what)
		if p is Array: return p
	return eng(hero, _KEY[what], t)

func _live(N, what: String):
	if N == null or not N.visible: return null
	var v = null
	if N.has_method("anchor"):   # PlaythruCharacter.anchor(name) -> Node3D (config "anchors"), by the names below
		for nm in _ALIAS.get(what, [what]):
			var an = N.anchor(nm)
			if an is Node3D: v = an.global_position; break
			if an is Vector3: v = an; break
	if v == null:
		var c = N.find_child("anchor_" + what, true, false)
		if c is Node3D: v = c.global_position
	if v == null and what == "strum" and N.get("instrument") != null:
		var I = N.instrument
		if I.has_method("strum_point"): v = I.strum_point()
		elif I.get("strum_node") is Node3D: v = I.strum_node.global_position
	if v == null and _BONE.has(what) and N.get("skel") != null and N.get("bidx") != null and N.bidx.has(_BONE[what]):
		var sk: Skeleton3D = N.skel; v = sk.global_transform * sk.get_bone_global_pose(N.bidx[_BONE[what]]).origin
	if v is Vector3: return [v.x * U, v.y * U, v.z * U]
	return null

## engine hero state {x, y, z, h} (roomATracksR5 .state(t)) from W's hero_tracks.json (120 Hz, linear)
func state(hero: String, t: float) -> Dictionary:
	if tracks.is_empty():
		var r = eng(hero, "root", t); return {"x": r[0], "y": 0.0, "z": r[2], "h": 0.0} if r != null else {"x": 1e9, "y": 0.0, "z": 1e9, "h": 0.0}
	var A: Array = tracks["heroes"][hero]; var f := (t - float(tracks["from"])) * float(tracks["hz"])
	var i := clampi(int(floor(f)), 0, A.size() - 2); var u := clampf(f - i, 0.0, 1.0); var a: Array = A[i]; var b: Array = A[i + 1]
	var dh := wrapf(float(b[3]) - float(a[3]), -PI, PI)
	return {"x": a[0] + (b[0] - a[0]) * u, "y": a[1] + (b[1] - a[1]) * u, "z": a[2] + (b[2] - a[2]) * u, "h": a[3] + dh * u}

# ------------------------------------------------------------------ Room A points (drop_bhv's posed state when present, else the engine's)
func _crys(S, id: String, key: String, t: float) -> Array:
	var o: Dictionary = S.objs.get(id, {})
	if src != "engine" and o.has("m"): var m: Array = o["m"]; return [m[12], m[13], m[14]]
	return eng("", key, t)

# ------------------------------------------------------------------ closed forms (drop_r5.js)
static func beam_off(tc: float) -> float: return Cue.smooth(RESUME + 0.04, SLAM - 0.1, tc)

## T.beatPulse(t, s, d)
func beat_pulse(t: float, s: float = 1.0, d: float = 0.1) -> float:
	var b: float = beats.beat_at(t + 0.5 / 30.0) * s; var k := floorf(b)
	return exp(-maxf(0.0, t - Cue.snap(beats.beat(k / s))) / d)

## creatures/vox.js hash3 (int32 arithmetic as in JS)
static func hash3(x: int, y: int, z: int) -> float:
	var h := Rng.to_i32(float(x) * 374761393.0 + float(y) * 668265263.0 + float(z) * 2147483647.0)
	h = Rng.imul(h ^ (Rng.u32(h) >> 13), 1274126177)
	h = Rng.i32(h ^ (Rng.u32(h) >> 16))
	return float(Rng.u32(h)) / 4294967296.0

static func blink_at(t: float, period: float, phase: float, dur: float = 0.13) -> float:
	var u := fmod(fmod(t + phase, period) + period, period); return sin(PI * u / dur) if u < dur else 0.0

## fireflyAt(tc) (the position half): the bug on the receiver lens; hops on the first two heys, flies off on the third blinking ON the
## beat. tc = the scene clock (drop_r5 passes funStop[0] during the FUNCTIONS stop), recv_c = the receiver crystal centre NOW.
## -> {v, p: [x, y, z], yaw, anim, glow (null = the bug anim's own blink)}. SOURCE OF TRUTH (W's A4 camera: ffp = p if v else recv_c).
static func firefly_at(tc: float, recv_c: Array, beats_ = null) -> Dictionary:
	if tc < FF["on"] or tc >= FF["gone"]: return {"v": false, "p": recv_c, "yaw": 0.0, "anim": "", "glow": 0.0}
	var p := [recv_c[0], recv_c[1] + RECV_GEM_Y, recv_c[2]]; var yaw := -2.4
	var D := [[3.6, 0.6, -3.2], [7.2, -3.2, -6.4]]
	for k in FF["hop"].size():
		var th: float = FF["hop"][k]
		if tc < th: break
		var u := Cue.clamp01((tc - th) / 0.16); var d: Array = D[k]
		p = [p[0] + d[0] * u, p[1] + d[1] * u + 3.0 * sin(PI * u), p[2] + d[2] * u]; yaw += 0.6 * u
	var anim := "bug"; var glow = null
	if tc >= FF["off"]:
		var u := Cue.clamp01((tc - FF["off"]) / 0.72)
		p = [p[0] - 44.0 * u, p[1] + 36.0 * sin(PI * u) + 26.0 * u + 1.2 * sin(tc * 23.0), p[2] - 34.0 * u]
		yaw = -2.4 + 1.1 * u; anim = "idle"
		if beats_ != null:
			var b: float = beats_.beat_at(tc + 0.5 / 30.0); var k := floorf(b)
			glow = 1.0 if exp(-maxf(0.0, tc - Cue.snap(beats_.beat(k))) / 0.1) > 0.35 else 0.05
	return {"v": true, "p": p, "yaw": yaw, "anim": anim, "glow": glow}

## the bug's own glow (bugs.js firefly anim) for anim 'bug' / 'idle'
func ff_glow(tc: float, F: Dictionary) -> float:
	if F["glow"] != null: return float(F["glow"])
	var g := 0.75 + 0.25 * sin(tc * 3.0)
	if F["anim"] == "bug":
		var b: float = beats.beat_at(tc); var k := int(floor(b)); var off := 0.5 + (hash3(k, 7, 3) - 0.5) * 0.4; var ph := b - k
		var skip := hash3(k, 1, 9) < 0.25
		g = 1.0 if (not skip and ph > off and ph < off + 0.22) else 0.05
	return g

# ------------------------------------------------------------------ per frame
func update(t: float, S) -> void:
	for id in ids: S.set_visible(id, false)
	if t < T0 - 1e-6 or src == "off": return   # --fx_src off: every FX prop hidden (A/B stills)
	if t >= 94.204 - 1e-6: return   # (v2fx) verse 2 from 94.204 (engine PB.begin / R.begin hide all): v2_fx_bhv owns the reused dropfx ids
	var tc := t   # (v47 'drift': tau = identity)
	var camq: Array = S.cam["q"] if S.cam.has("q") else eng("", "camq", t)
	var recvC := _crys(S, "rooma_recv_gem", "recvC", t)
	var crysC := _crys(S, "rooma_strut_gem", "crysC", t)
	# ---- the firefly first (its glow flickers the receiver + the beam)
	var ffArg: float = FUN_STOP[0] if (tc >= FUN_STOP[0] and tc < FUN_STOP[1]) else tc
	var ffGlow := _firefly(S, ffArg, recvC)
	var flick := (0.45 - 0.38 * ffGlow) if (tc >= SWING0 and tc < RESUME) else 1.0
	var tR: float = FUN + HOP[1]
	var recvLit := Cue.smooth(tR, tR + 0.06, tc) * flick
	_crystal_glow(S, "recv", recvC, recvLit)
	# ---- the hat
	_hat(S, tc)
	# ---- the cable
	var cableAB = _cable(S, tc)
	# ---- the beam
	var off := beam_off(tc)
	if tc >= FUN and off < 0.999:
		var pts := [lens, crysC, recvC]
		var L := [0.0]
		for i in range(1, 3): L.append(L[i - 1] + _dist(pts[i], pts[i - 1]))
		var tt := tc - FUN; var d := 0.0; var H := [0.0, HOP[0], HOP[1]]
		for i in range(1, 3):
			if tt >= H[i]: d = L[i]
			else: d = L[i - 1] + (L[i] - L[i - 1]) * Cue.clamp01((tt - H[i - 1]) / (H[i] - H[i - 1])); break
		var drawn := [pts[0]]; var r := d
		for i in range(1, 3):
			if r <= 0.0: break
			var l: float = L[i] - L[i - 1]
			drawn.append(pts[i] if r >= l else _lerp3(pts[i - 1], pts[i], r / l)); r -= l
		var blk := hero_block(drawn, _blockers(t))
		var fl := (0.7 + 0.3 * (1.0 - ffGlow)) if (tc >= SWING0 and tc < RESUME) else 1.0
		var width := (1.0 - off) * fl * (1.0 + 0.35 * Cue.pulse(tc, [FUN] + HEY + LZ_HITS, 0.2) + 0.12 * sin(tc * 40.0))
		_beam(S, blk["pts"], width)
		if blk["hit"] != null: _glow(S, 6, blk["hit"], 16.0, 0.9 * (1.0 - off), camq)
		for i in 2:
			if tt >= H[i + 1] and i < int(blk["seg"]):
				_glow(S, i, pts[i + 1], (26.0 + 14.0 * Cue.pulse(tc, [FUN + H[i + 1]], 0.15)) * (fl if i == 1 else 1.0), 0.9 * (1.0 - off), camq)
		_glow(S, 5, lens, 22.0 * (1.0 + 1.4 * Cue.pulse(tc, LZ_HITS, 0.14)), 1.0 - off, camq)
	if recvLit > 0.02: _glow(S, 4, recvC, 24.0 * recvLit, 0.9 * recvLit, camq)
	# the strut crystal: Crystal.lit(lit * .7) from the beam's first hop
	var lit := Cue.smooth(FUN + HOP[0], FUN + HOP[0] + 0.04, tc) * (1.0 - off) if tc >= FUN + HOP[0] else 0.0
	_crystal_glow(S, "strut", crysC, lit * 0.7)
	# ---- waveFx (runs every frame in the engine; the rings / hot cable show whenever a stroke's window is live)
	_wave(S, tc, camq, cableAB)
	# billboards: every visible sprite faces this frame's camera
	_billboards(S, camq)

static func _dist(a: Array, b: Array) -> float: return Vector3(a[0] - b[0], a[1] - b[1], a[2] - b[2]).length()

## drop.js heroBlock(pts, heroes, r = 5.5): the first point along the polyline inside a hero's capsule (|xz| < r, y in (y + 4, y + 58))
static func hero_block(pts: Array, heroes: Array, r: float = 5.5) -> Dictionary: return Beam.block(pts, heroes, r, 4.0, 58.0)

## the beam's blockers: engine states (x, y, z); x / z from the live smooth cast's hips when posed (Jade decision: the Godot cast)
func _blockers(t: float) -> Array:
	var out := []
	for h in ["jade", "charlie", "max"]:
		var s := state(h, t)
		if src != "engine" and nodes.has(h):
			var p: Variant = _live(nodes[h], "root")
			if p is Array: s["x"] = p[0]; s["z"] = p[2]
		out.append(s)
	return out

func _beam(S, pts: Array, width: float) -> void:
	var segs := Beam.segments(pts, 1.0) if pts.size() > 1 else []
	for k in 2:
		var on: bool = k < segs.size() and segs[k]["v"]
		for part in [["core", 1.15], ["glow", 4.6]]:
			var id := "dropfx_beam_seg%d_%s" % [k, part[0]]
			S.set_visible(id, on)
			if on: S.set_matrix(id, Beam.matrix(segs[k], part[1] * width))

var _bb := {}   # sprite id -> [p, size] (billboarded at the end of update)
func _glow(S, k: int, p: Array, size: float, op: float, _q: Array) -> void:
	var id := "dropfx_glow%d" % k
	S.set_visible(id, true); S.set_mat(id, {"opacity": op}); _bb[id] = [p, size]

func _crystal_glow(S, who: String, c: Array, k: float) -> void:
	var C: Dictionary = CRYS[who]; var id := "dropfx_cglow_" + who
	var on: bool = k > 0.01 and C["glowK"] > 0.0
	S.set_visible(id, on)
	if on: S.set_mat(id, {"opacity": minf(1.0, k * 1.2)}); _bb[id] = [c, C["r"] * (5.0 + 2.5 * k) * k * C["glowK"]]

func _billboards(S, q: Array) -> void:
	for id in _bb:
		var p: Array = _bb[id][0]; var s: float = _bb[id][1]
		S.set_matrix(id, Beam.billboard(p, q, s))
	_bb.clear()

# ------------------------------------------------------------------ the cable
func _cable(S, tc: float):
	var gj = anchor("max", "strum", tc)
	if gj == null: gj = anchor("max", "hand_r", tc)
	var ab = null; var sag := 10.0
	var t_in: float = PLUG_T0 if plug_mode == "pre" else float(LZ["plug"])
	if tc >= t_in and tc < CABLE_END: ab = [gj, jack]
	elif tc >= PLUG_T0 and tc < LZ["plug"]: ab = [gj, anchor("max", "hand_l" if plug_mode == "hand_l" else "hand_r", tc)]; sag = 5.0
	if ab == null or ab[0] == null or ab[1] == null: return null
	var segs := Beam.sag_segments(ab[0], ab[1], sag, 14, 0.3)   # = R.setCable (rooma_w.cable_xf)
	for k in 14: S.set_visible("rooma_cable%d" % k, true); S.set_matrix("rooma_cable%d" % k, Beam.matrix(segs[k], 1.0))
	return ab if sag == 10.0 else null

# ------------------------------------------------------------------ the hat: in his hand, the canopy, back to a cap
func _hat(S, tc: float) -> void:
	var G := _gltf_cap()   # the live smooth Charlie's own cap (PlaythruCharacter worn_prop layer): ONE canonical look with his real cap
	if tc >= POP - 0.24 and tc < POP:
		if not G.is_empty(): return   # the worn_prop layer holds his real cap in the right hand (its "held" window): nothing to add
		var h = anchor("charlie", "hand_r", tc)
		if h == null: return
		S.set_visible("dropfx_cap", true)
		S.set_matrix("dropfx_cap", M4.compose(h[0], h[1], h[2], M4.quat_from_euler(0.2, 0.0, -0.3), CAP_S, CAP_S, CAP_S))
	elif tc >= POP and tc < LAND_T + 0.16:
		var u := (tc - POP) / (LAND_T - POP); var bloom := Cue.smooth(0.0, 0.14, tc - POP); var fold := Cue.smooth(LAND_T, LAND_T + 0.15, tc)
		var head = anchor("charlie", "head", tc); var hr = anchor("charlie", "hand_r", tc); var hl = anchor("charlie", "hand_l", tc)
		if head == null or hr == null: return
		var hh: float = state("charlie", tc)["h"]
		var up := [head[0] + 3.0 * cos(hh), head[1] + 24.0, head[2] + 3.0 * sin(hh)]
		var p := _lerp3(_lerp3(hr, up, bloom), [head[0], head[1] + 8.0, head[2]], fold)
		var b := bloom * (1.0 - fold)
		var sc := CAP_S * (1.0 + 3.4 * b)
		var rz := -0.22 * b - 0.12 * sin(u * 11.0) * sin(PI * Cue.clamp01(u))
		var m := M4.compose(p[0], p[1], p[2], M4.quat_from_euler(0.0, -hh, rz), sc, sc, sc)
		var rim := 1.0   # string anchors on the canopy rim, in engine capGeo units x the canopy's width ratio
		if G.is_empty():
			S.set_visible("dropfx_canopy", true); S.set_matrix("dropfx_canopy", m)
		else:
			# the real cap grows from its own size (b = 0: in the hand / back on the head) to the engine canopy's width at full bloom,
			# upright, brim along Charlie's heading, tilted like the engine canopy (rz about its side axis)
			var full: float = CAP_W * CAP_S * 4.4 / U          # engine canopy width at full bloom (m)
			var real: float = G["ext"] * G["gs"]                 # his cap's width on his head (m)
			var F: float = G["gs"] * (1.0 + (full / real - 1.0) * b)
			var Re := Basis.from_euler(Vector3(0.0, -hh, rz))    # XYZ order: Ry(-h) Rz(rz) (x, y = 0 terms vanish)
			var Bw: Basis = Re * ENG_FROM_CHAR * G["Bc"]
			var pm: MeshInstance3D = G["pm"]
			pm.visible = true; pm.global_transform = Transform3D(Bw * Basis.from_scale(Vector3(F, F, F)), Vector3(p[0], p[1], p[2]) / U)
			rim = (G["ext"] * F * U) / (CAP_W * sc)
		if bloom > 0.05 and fold < 0.95 and hl != null:
			var ends := [[6.0, 5.0, hr], [6.0, -5.0, hr], [-6.0, 5.0, hl], [-6.0, -5.0, hl]]
			for k in 4:
				var e: Array = ends[k]; var a := _xp(m, [e[0] * rim, -1.0, e[1] * rim])
				S.set_visible("rooma_string%d" % k, true); S.set_matrix("rooma_string%d" % k, RoomA.string_xf(a, e[2]))

const CAP_W := 15.6   # capGeo(0.52) width along x (brim to back, engine dump extents x -6.76..8.84)
## engine canopy local (x = brim / forward, y up, z side) from a glTF character's skeleton space (z forward, y up, x left)
const ENG_FROM_CHAR := Basis(Vector3(0, 0, -1), Vector3(0, 1, 0), Vector3(1, 0, 0))
var _gcap := {}
var _gwarn := false
## {pm (worn_prop prop_node), Bc (cap bone rest basis, skeleton space), gs (character scale), ext (cap width, mesh units)} or {}
func _gltf_cap() -> Dictionary:
	if src == "engine" or not nodes.has("charlie") or nodes["charlie"] == null or not nodes["charlie"].visible:
		if not _gwarn: _gwarn = true; print("[drop_fx_bhv] canopy = engine capGeo (no live Charlie: src %s, nodes %s)" % [src, nodes.keys()])
		return {}
	if not _gcap.is_empty(): return _gcap
	var N = nodes["charlie"]
	for L in N.get("layers") if N.get("layers") != null else []:
		if L != null and L.has_method("prop_node") and L.prop_node() != null:
			var pm: MeshInstance3D = L.prop_node(); var sk: Skeleton3D = N.skel
			var Bc: Basis = sk.get_bone_global_rest(L.bone).basis.orthonormalized()
			var lo := Vector3(INF, INF, INF); var hi := -lo   # extent of the cap's own (indexed) vertices: the surface arrays carry the whole body
			for si in pm.mesh.get_surface_count():
				var arr: Array = pm.mesh.surface_get_arrays(si); var V: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
				for ix in arr[Mesh.ARRAY_INDEX]: var c: Vector3 = Bc * V[ix]; lo = lo.min(c); hi = hi.max(c)
			_gcap = {"pm": pm, "Bc": Bc, "gs": sk.global_transform.basis.get_scale().x, "ext": maxf(hi.x - lo.x, hi.z - lo.z)}
			print("[drop_fx_bhv] canopy = Charlie's own glTF cap (worn_prop), width %.3f m x %.3f" % [_gcap["ext"], _gcap["gs"]])
			return _gcap
	return {}

static func _xp(m: Array, v: Array) -> Array:
	return [m[0] * v[0] + m[4] * v[1] + m[8] * v[2] + m[12], m[1] * v[0] + m[5] * v[1] + m[9] * v[2] + m[13], m[2] * v[0] + m[6] * v[1] + m[10] * v[2] + m[14]]

# ------------------------------------------------------------------ the firefly (fireflyAt + creatures firefly 'bug' anim)
func _firefly(S, tc: float, recvC: Array) -> float:
	var F := firefly_at(tc, recvC, beats)
	if not F["v"]: return 0.0
	var glow := ff_glow(tc, F)
	var G := M4.compose(F["p"][0], F["p"][1], F["p"][2], M4.quat_from_euler(0.0, F["yaw"], 0.0), 1.0, 1.0, 1.0)
	var s: float = 0.225; var seed := 5.0; var W := {}
	var bl := blink_at(tc, 3.1 + seed * 0.37, seed * 1.3)
	for p in rig:
		var n := str(p["name"]); var pp: Array = p["p"].duplicate(); var rx := 0.0; var rz := 0.0; var sy := 1.0
		if n == "body":
			if F["anim"] == "bug": pp[0] += s * 1.5 * sin(tc * 1.3); pp[1] += s * 1.2 * sin(tc * 3.1)
			else: pp[0] += s * 0.8 * sin(tc * 0.9); pp[1] += s * 1.4 * sin(tc * 2.2)
		elif n == "wingL": rx = 0.35 * sin(tc * 2.0 * PI * 7.3)
		elif n == "wingR": rx = -0.35 * sin(tc * 2.0 * PI * 7.3)
		elif n == "eyeL" or n == "eyeR": sy = maxf(0.08, 1.0 - 0.9 * bl)
		elif n == "antL" or n == "antR":
			var sd := 1.0 if n == "antL" else -1.0; rx = sd * 0.08 * sin(tc * 2.3 + seed); rz = 0.07 * sin(tc * 1.7 + seed * 2.0)
		var loc := M4.compose(pp[0], pp[1], pp[2], M4.quat_from_euler(rx, 0.0, rz), 1.0, sy, 1.0)
		var par = p["parent"]
		W[n] = M4.mul(W[par] if par != null else G, loc)
		if p["mesh"] != null:
			var id := "dropfx_ff_" + n
			S.set_visible(id, true); S.set_matrix(id, W[n])
			if n == "tail": var ei := 0.15 + 2.4 * glow; S.set_mat(id, {"emissive": [TAIL_EMI[0] * ei, TAIL_EMI[1] * ei, TAIL_EMI[2] * ei]})
	return glow

# ------------------------------------------------------------------ waveFx (v45_laser 'wave')
func _wave(S, tc: float, camq: Array, cableAB) -> void:
	var G = anchor("max", "strum", tc)
	if G == null: return
	var strokes := [LZ["hit"], LZ["hit2"], LZ["rehit"]]
	for i in 9:
		var s := i / 3; var k := i % 3; var t0: float = strokes[s] + 0.03 * k; var u := (tc - t0) / 0.3; var big := 1.0 if s == 0 else 0.6
		var id := "rooma_fx45_ring%d" % i
		if u < 0.0 or u >= 1.0 or (s == 2 and k > 0): continue
		var a := 0.27; var v := Cue.clamp01(u / a); var w := Cue.clamp01((u - a) / (1.0 - a))
		var p := _lerp3(G, lens, v * v * (3.0 - 2.0 * v))
		var sc := (3.0 + 7.0 * v + 34.0 * big * pow(w, 0.7)) * (0.8 if k == 1 else (0.62 if k == 2 else 1.0))
		S.set_visible(id, true); S.set_matrix(id, Beam.billboard(p, camq, sc))
		S.set_mat(id, {"opacity": big * (0.9 if u < a else 0.9 * pow(1.0 - w, 1.5))})
	var n := 14; var sp := Cue.clamp01((tc - LZ["hit"]) / LZ["spark"])
	var glowK := 0.0
	if tc >= LZ["hit"]: glowK = (0.35 + 0.65 * Cue.pulse(tc, LZ_HITS, 0.16)) if tc < LZ["rehit"] else 0.25 * Cue.pulse(tc, LZ_HITS, 0.2)
	for k in n:
		var u0 := float(k) / n; var u1 := float(k + 1) / n
		if cableAB == null or glowK < 0.02 or u0 > sp: continue
		var p0 := _sag(cableAB, u0); var p1 := _sag(cableAB, minf(u1, maxf(sp, u0 + 1e-3)))
		var d := [p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]]; var L := sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
		var id := "rooma_fx45_hot%d" % k
		S.set_visible(id, true)
		S.set_matrix(id, M4.compose((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5, (p0[2] + p1[2]) * 0.5, Beam.quat_from_y([d[0] / L, d[1] / L, d[2] / L]), 1.0, L + 0.3, 1.0))
		S.set_mat(id, {"opacity": glowK})
	if cableAB != null and tc >= LZ["hit"] and tc < LZ["hit"] + LZ["spark"] + 0.05:
		_glow(S, 7, _sag(cableAB, Cue.clamp01((tc - LZ["hit"]) / LZ["spark"])), 14.0, 1.0, camq)
	elif tc >= LZ["hit"] and tc < FUN + 0.2:
		_glow(S, 7, lens, 30.0 * Cue.pulse(tc, [FUN], 0.1), 0.9, camq)

static func _sag(ab: Array, u: float) -> Array:
	var p := _lerp3(ab[0], ab[1], u); p[1] -= 40.0 * u * (1.0 - u); return p
