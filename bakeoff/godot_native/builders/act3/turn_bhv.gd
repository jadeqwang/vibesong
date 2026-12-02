extends "res://addons/playthru/behaviour/behaviour.gd"
## Act-3 behaviour module "turn_bhv": native port of engine/src/scenes/act3/turn.js frame() for the act3.turn scene-local props
## and the shared props it places, t >= the impact (80.8): roadState (causeway chunks raised on Max's clicks, plaster lips, far
## switches off -> hit -> on + sink, Charlie's waypoint pings), the hat parachute (chuteAt: canopy, Charlie / Jade / Max sprite
## figures with their PixelLab frame picks, strings), the 2D gizmo cubes tumbling away, the void wall shatter (uT), and the
## objects turn.js parks every frame (drum bricks, the bent 一 stroke, the chant characters, the trampoline).
## Writes PlaythruSceneState objs keyed by native world ids (builders/act3/turn_w.gd, chute_w.gd, props_w.gd).
## Matrices = three.js Object3D compose (PlaythruM4, doubles), world = parent (turnProps root at the origin) * local.
## Not here: particles / beams / boomerang / cypress paint (fx_bhv.gd), look + camera (look_bhv.gd), the 2D HUD (oracle plates).
## Verify: tools/bhv_dump.gd + tools/bhv_diff.py (state parity vs the oracle tracks.json / maps.json).
const M4 = preload("res://addons/playthru/world/m4.gd")
const Cue = preload("res://addons/playthru/behaviour/cue.gd")
const B = preload("res://builders/act3/act3_bhv.gd")
const Hz = preload("res://builders/act3/props_hanzi.gd")
const PropsW = preload("res://builders/act3/props_w.gd")
const ChuteW = preload("res://builders/act3/chute_w.gd")

const DEG := PI / 180.0
const LAND_J := 81.6
const LAND_C := 81.8
const APEX := {"jade": [100.0, 76.0], "charlie": [68.0, 68.0], "max": [40.0, 60.0]}
const STAND := {"jade": 236.0, "charlie": 205.0, "max": 166.0}
const SEGS := [[-408.0, 240.0, null], [240.0, 352.0, 82.265], [352.0, 552.0, 83.09], [552.0, 664.0, 85.56], [664.0, 1400.0, 86.385]]
const STEP := {"x0": -26.0, "dx": 12.0, "w": 12.0, "bh": 5.0}
const STROKE := {"len": 54.0, "maxAng": 58.0, "n": 18}
const CUBES := [[40, 118, 20], [300, 112, 16], [340, 140, 24], [-20, 110, 18]]   # turn_props.js cubes2D: home x, y, size
const CH := [[-124.0, 98.0], [-84.0, 98.0], [-44.0, 98.0], [-4.0, 98.0]]       # chant centres
const TRAMP_X := -96.0
## art2d PixelLab entries of the chute actors (fps / frames / loop / anchor / attach from assets/sprites/pixellab manifests)
var pl := {}
var k_pl := 0.5           # PL texel -> world (art2d q.k at density 2)
var boot := {}            # chute.boot: where Jade (front) / Max (back) grab, world offsets from Charlie's anchor
var canopy_h := 0.0       # chute.canopyH
var chant_box := []       # [w, h] per chant character (BlockHanzi widthWorld / heightWorld)
var keys := []

static func clamp01(x: float) -> float: return Cue.clamp01(x)
static func smooth(a: float, b: float, x: float) -> float: return Cue.smooth(a, b, x)
static func imp() -> float: return Cue.snap(B.CUE["impact"])
static func colx(c: int) -> float: return STEP["x0"] + c * STEP["dx"]

func setup(c: Dictionary) -> void:
	super.setup(c)
	# PixelLab entries (same resolution as the chute_w builder: props_hi < anim_manifest)
	for s in ["charlie_prop_parachute", "charlie_parachute_carry", "jade_dangle", "max_dangle"]:
		var e: Dictionary = ChuteW.pl_entry(s)
		if not e.has("fps"):   # a props_hi entry: pl_entry keeps only the image fields; fps / loop come from the props manifest
			var pj = JSON.parse_string(FileAccess.get_file_as_string(ChuteW._abs("props_hi/props_manifest.json")))
			for p in pj.get("props", []):
				if str(p.get("old_strip", p.get("name", ""))) == s: e = e.duplicate(); e["fps"] = p.get("fps", 8); e["loop"] = p.get("loop", true)
		pl[s] = {"fps": float(e.get("fps", 8)), "n": int(e.get("frames", 1)), "loop": bool(e.get("loop", true)), "map": e.get("frame_map"),
			"anchor": e.get("anchor"), "attach": e.get("attach")}
	var car: Dictionary = pl["charlie_parachute_carry"]; var ax: float = car["anchor"][0]; var ay: float = car["anchor"][1]
	# canopyH = mean hands height (attachPairWorld 'hands', frame 0) - 12;  boot: no boot_l / boot_r keys -> the 'boots' pair (frame 0)
	var hands: Array = car["attach"]["hands"][0]; var boots: Array = car["attach"]["boots"][0]
	canopy_h = ((ay - float(hands[0][1])) * k_pl + (ay - float(hands[1][1])) * k_pl) / 2.0 - 12.0
	boot = {"max": [(float(boots[0][0]) - ax) * k_pl, (ay - float(boots[0][1])) * k_pl], "jade": [(float(boots[1][0]) - ax) * k_pl, (ay - float(boots[1][1])) * k_pl]}
	# chant boxes (props.js: g.box = BlockHanzi width / height in voxels of 1 u)
	for ch in ["一", "笔", "一", "画"]:
		var hz: Dictionary = PropsW.dilate_hanzi(Hz.voxelize(Hz.load_hanzi(ch), 52), 1, 52)
		var bd: Dictionary = hz["bounds"]
		chant_box.append([float(bd.maxx - bd.minx + 1), float(bd.maxy - bd.miny + 1)])
	keys = []
	for o in ctx.get("objs", {}).keys():
		if _mine(o): keys.append(o)

func _mine(id: String) -> bool:
	for p in ["turn_seg", "turn_lip", "turn_switch", "turn_ping", "turn_string", "turn_cube2d_", "turn_brick_", "turn_stroke_", "canopy_f", "charlie_f", "jade_f", "max_f", "chant_", "tramp_f"]:
		if id.begins_with(p): return true
	return id == "void_wall"

func covers() -> Array: return keys

func _bm(id: String) -> Array: return ctx["objs"][id]["matrix"]

func update(t: float, S) -> void:
	if t >= B.DROP_T0 - 1e-6: return   # (drop) act3.drop from 86.385: drop_bhv.gd
	var I := imp(); var ut := t - I
	if t < I: return   # the 2D phase (pre-impact) stays in the old engine (scope: Godot from the 81.367 join)
	_road(t, S)
	_chute(t, S)
	# ---- Act II's gizmo cubes tumbling away (camera is perspective after the impact: camLeftG = T2.x - 160 + 200)
	var cam_left_g := 8.0 - 160.0 + 200.0
	for i in 4:
		var id := "turn_cube2d_%d" % i; var s := maxf(0.0, ut)
		S.set_visible(id, s < 2.0)
		var sz: int = CUBES[i][2]; var wh := float(sz + int(floor(sz * 0.45 + 0.5)) + 1)
		var gx: float = CUBES[i][0] + (minf(cam_left_g, 1e9) - 32.0) * 0.6
		var gy: float = CUBES[i][1] + floor(3.0 * sin(t * 1.1 + i) + 0.5)
		S.set_matrix(id, M4.trs(gx - 200.0 + wh / 2.0 + 40.0 * s, gy - 60.0 + wh / 2.0 + 60.0 * s - 200.0 * s * s, -20.0 - 160.0 * s, 3.0 * s, 2.0 * s, 4.0 * s))
	# ---- void wall: shatters from the impact (uT = time since), gone after 2.4 s
	S.set_visible("void_wall", ut < 2.4); S.set_mat("void_wall", {"uT": ut})
	# ---- objects the scene parks every frame (static after the impact)
	for c in 3:   # Jade's drum bricks: pillar c, block k (pop = 1 long after the roll)
		for k in 3 * (c + 1):
			var id := "turn_brick_%d_%d" % [c, k]; S.set_visible(id, true); S.set_matrix(id, M4.translation(colx(c), (k + 0.5) * STEP["bh"], 0.0))
	var pts := stroke_curve(smooth(79.0, 79.5, t))   # Max's note has bent the 一 fully up
	for i in pts.size():
		var id := "turn_stroke_%d" % i; S.set_visible(id, true); S.set_matrix(id, M4.trs(pts[i][0], pts[i][1], 0.0, 0.0, 0.0, pts[i][2]))
	for i in 4:   # the chant characters hang in the 3D sky (punch 0.8 after the slam)
		var id := "chant_%d" % i; var te: float = B.CUE["chant"][i]
		if t < Cue.snap(te) - 1e-6: S.set_visible(id, false); continue
		var s2 := t - te; var punch := (1.25 - 0.25 * (s2 / 0.12) if s2 < 0.12 else 1.0) * 0.8
		S.set_visible(id, true)
		S.set_matrix(id, M4.trs(CH[i][0] - chant_box[i][0] * punch / 2.0, CH[i][1] - chant_box[i][1] * punch / 2.0, 2.0, 0, 0, 0, punch, punch, punch))
	# the hat trampoline: W.put(P.tramp, {x: TRAMP_X, y: 0, z: 0, anim: 'rest', frame: 0}) (frame 0 after the impact)
	S.set_visible("tramp_f0", true); S.set_matrix("tramp_f0", M4.translation(TRAMP_X, 0.0, 0.0))

## turn.js roadState
func _road(t: float, S) -> void:
	var I := imp()
	var clicks: Array = B.CUE["pairs"].slice(0, 4)
	for i in SEGS.size():
		var te = SEGS[i][2]; var y := 0.0
		if te != null:
			var s := t - Cue.snap(te); var u := clamp01(s / 0.16)
			y = -40.0 if s < 0.0 else -40.0 * (1.0 - (1.0 + 2.2 * pow(u - 1.0, 3) + 1.2 * pow(u - 1.0, 2)))
		var vis := t >= I or i == 0
		for part in ["front", "back", "top", "end", "cap", "captop"]:
			var id := "turn_seg%d_%s" % [i, part]
			S.set_visible(id, vis); S.set_matrix(id, M4.mul(M4.translation(0.0, y, 0.0), _bm(id)))
		if i > 0:
			for part in ["-27", "27", "floor"]: S.set_visible("turn_lip%d_%s" % [i, part], t >= I)
	for i in 4:   # far switches: off -> (tag) -> click: hit -> on -> sinks back
		var n := i + 1; var s := t - Cue.snap(float(clicks[i]))
		var face := "off" if s < 0.0 else ("hit" if s < 0.1 else "on")
		var sc := 1.18 - 1.5 * s if s >= 0.0 and s < 0.12 else 1.0
		var y := -64.0 * smooth(0.55, 0.95, s)
		for part in ["ped", "cap", "cube"]:
			var id := "turn_switch%d_%s" % [n, part]; S.set_visible(id, t >= I)
			var loc := M4.trs(0.0, y, 0.0, 0, 0, 0, sc, sc, sc) if part == "cube" else M4.translation(0.0, y, 0.0)
			S.set_matrix(id, M4.mul(_bm(id), loc))
		S.set_map("turn_switch%d_cube" % n, "turn_switch%d_%s" % [n, face])
	for i in 4:   # Charlie's waypoint pings: from the hat's tag until just after Max's click
		var tag: float = B.HAT[i][1]; var s := t - tag
		var vis := s >= 0.0 and t < Cue.snap(float(clicks[i])) + 0.06
		var sw: Array = _bm("turn_switch%d_ped" % (i + 1)); var px: float = sw[12]; var py: float = sw[13]; var pz: float = sw[14]
		for part in ["dia", "ring", "pil"]: S.set_visible("turn_ping%d_%s" % [i, part], vis)
		if not vis: continue
		var pop := 0.4 + 5.0 * s if s < 0.12 else 1.0
		S.set_matrix("turn_ping%d_dia" % i, M4.trs(px, py + 72.0 + 2.0 * sin(s * 9.0), pz, 0.0, s * 4.0, 0.0, pop, 1.5 * pop, pop))
		var rp := fmod(s, 0.4) / 0.4
		S.set_matrix("turn_ping%d_ring" % i, M4.trs(px, py + 1.0, pz, PI / 2.0, 0.0, 0.0, 0.6 + 1.6 * rp, 0.6 + 1.6 * rp, 0.6 + 1.6 * rp))
		S.set_mat("turn_ping%d_ring" % i, {"opacity": 1.0 - rp})
		S.set_matrix("turn_ping%d_pil" % i, M4.trs(px, py, pz, 0, 0, 0, 1.0, 110.0 * minf(1.0, s / 0.1), 1.0))

## turn.js chuteAt: the parachute rig (Charlie's feet) after the impact
static func chute_at(t: float) -> Dictionary:
	var I := imp(); var s := t - I; var C0: Array = APEX["charlie"]
	var x := lerpf(C0[0], STAND["charlie"], smooth(I, LAND_C, t)); var y := 0.0
	if t < LAND_J:
		var u := clamp01((t - I) / (LAND_J - I)); y = lerpf(C0[1], 41.0, u * (0.55 + 0.45 * u)) + 5.0 * sin(PI * clamp01(s / 0.35))
	else: y = lerpf(41.0, 0.0, smooth(LAND_J, LAND_C, t))
	var open := smooth(I + 0.03, I + 0.13, t) * (1.0 + 0.18 * sin(PI * clamp01((s - 0.03) / 0.22))) * (1.0 - smooth(LAND_C - 0.02, LAND_C + 0.1, t))
	var sway := 7.0 * sin((t - I) * 5.2) * (1.0 - smooth(LAND_J - 0.1, LAND_J, t))
	return {"x": x, "y": y, "open": open, "sway": sway}

## art2d frameAt(q, t) (+ frame_map)
func _frame_at(strip: String, t: float) -> int:
	var q: Dictionary = pl[strip]; var k := int(floor(maxf(0.0, t) * q["fps"] + 1e-6)); var n: int = q["n"]
	if q["map"] is Array:
		var m: int = q["map"].size(); k = int(q["map"][((k % m) + m) % m]); return ((k % n) + n) % n
	return k % n if q["loop"] else mini(n - 1, k)

## show one frame mesh of a voxel actor (the others hidden), placed at the actor group's matrix
func _actor(S, prefix: String, frames: Array, f: int, m: Array) -> void:
	for fr in frames:
		var id := "%s_f%d" % [prefix, fr]; S.set_visible(id, fr == f)
		if fr == f: S.set_matrix(id, m)

func _chute(t: float, S) -> void:
	var I := imp()
	var chute_on := t >= I and t < LAND_C + 0.12
	var ch := chute_at(t); var rz: float = ch["sway"] * DEG; var k := smooth(I, I + 0.24, t)
	var zc := lerpf(24.0, -7.0, smooth(81.25, LAND_J, t))
	var yaw := -30.0 * DEG * smooth(I, 81.5, t)
	var show_c := chute_on and t < LAND_C
	var show_can := show_c and float(ch["open"]) > 0.01
	var hy: float = float(ch["y"]) + canopy_h
	# turn_props chute.pop (setup in turn.js): the canopy blooms
	var sp := t - I; var pop := 0.5 + 0.5 * smooth(0.0, 0.12, sp) + 0.1 * sin(PI * clamp01((sp - 0.06) / 0.2))
	_actor(S, "charlie", [0, 1, 2], _frame_at("charlie_parachute_carry", t) if show_c else -1,
		M4.trs(ch["x"], ch["y"], zc, 0.0, yaw, rz * 0.5, pop, pop, pop))
	_actor(S, "canopy", [0, 1], _frame_at("charlie_prop_parachute", t) if show_can else -1,
		M4.trs(ch["x"], hy + 10.0, zc, 0.0, yaw, rz * 0.5, ch["open"], ch["open"], 1.0))
	for i in 4:
		var id := "turn_string%d" % i; S.set_visible(id, show_can)
		if not show_can: continue
		var ox: float = [-30.0, -12.0, 12.0, 30.0][i] * 1.25 * float(ch["open"])
		var a := [float(ch["x"]) + ox, hy + 10.0 + 2.0, zc]; var b := [float(ch["x"]) + (-3.0 if i < 2 else 3.0), hy - 1.0, zc]
		var d := [b[0] - a[0], b[1] - a[1], b[2] - a[2]]; var L := sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
		S.set_matrix(id, M4.compose(a[0], a[1], a[2], quat_from_up([d[0] / L, d[1] / L, d[2] / L]), 1.0, L, 1.0))
	for n in ["jade", "max"]:
		var show := chute_on and t < LAND_J + 0.02
		var strip := "jade_dangle" if n == "jade" else "max_dangle"; var frames := [0, 1]
		if not show: _actor(S, n, frames, -1, []); continue
		var ox: float = boot[n][0]; var oy: float = boot[n][1]
		var bx := ox * pop * cos(yaw); var bz := -ox * pop * sin(yaw)
		var fx: float = APEX[n][0]; var fy: float = APEX[n][1] - 60.0 * pow(maxf(0.0, t - I), 2)
		var hx: float = float(ch["x"]) + bx; var hyy: float = float(ch["y"]) + oy * pop
		var tt := t + (0.3 if n == "jade" else 0.0)
		_actor(S, n, frames, _frame_at(strip, tt), M4.trs(lerpf(fx, hx, k), lerpf(fy + 41.0, hyy, k), zc + bz + (2.0 if n == "jade" else -2.0),
			0.0, yaw, rz + (-4.0 if n == "jade" else 4.0) * DEG * k))

## Quaternion.setFromUnitVectors((0, 1, 0), v) -> [x, y, z, w]
static func quat_from_up(v: Array) -> Array:
	var r: float = v[1] + 1.0
	var q := [0.0, 0.0, 0.0, 0.0]
	if r < 2.220446049250313e-16: q = [-1.0, 0.0, 0.0, 0.0]   # |from.x| > |from.z| is false for (0,1,0): x = 0, y = -from.z, z = from.y
	else: q = [v[2], 0.0, -v[0], r]
	if r < 2.220446049250313e-16: q = [0.0, 0.0, 1.0, 0.0]
	var l := sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2] + q[3] * q[3])
	return [q[0] / l, q[1] / l, q[2] / l, q[3] / l]

## turn_props.js strokeCurve(b): centre points + angles of the 一 segments
static func stroke_curve(b: float) -> Array:
	var n: int = STROKE["n"]; var ds: float = STROKE["len"] / n; var pts := []
	var x: float = colx(2) + STEP["w"] / 2.0; var y: float = 3.0 * 3.0 * STEP["bh"]
	for i in n:
		var s := (i + 0.5) / n; var a := (b * STROKE["maxAng"] * pow(s, 1.8)) * PI / 180.0
		pts.append([x + cos(a) * ds / 2.0, y + sin(a) * ds / 2.0, a]); x += cos(a) * ds; y += sin(a) * ds
	return pts
