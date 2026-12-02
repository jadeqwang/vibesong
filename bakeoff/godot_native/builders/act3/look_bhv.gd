extends "res://addons/playthru/behaviour/behaviour.gd"
## Act-3 LOOK behaviour (81.36-86.385): the camera and the frame globals, native.
##  * S.cam  = engine/src/scenes/act3/turn.js frame() camera: rig(t) (the ortho -> perspective whip, u = (t - IMP) / (82.31 - IMP))
##             until 82.31, then the v44 'orbit' walk camera cam44 (CAM44 polar keys, Catmull-Rom, around the party anchor
##             0.4 Jade + 0.3 Charlie + 0.3 Max root x/z = walk_root.gd, the native port of the walkMix / r15 root paths).
##             Engine world units, three.js quaternion [x, y, z, w] (PlaythruThreeCam), fov (deg), near, far.
##  * S.glob = one tracks.json "glob" entry + "lights" {uuid: {i, c, g, tg, m}} (look_glob.gd: turnParams / LOOK / CRISP ->
##             W.applyLook -> post / final pass / colour script / paint globals / sun + fill + hemi), from the camera above,
##             its aim target and Jade's focus point.
## World objects: only the sea's uTime (engine envUniforms.uTime = the (sub-)frame time; oracle object 1, native id 'sea');
## the sky sphere (oracle 0) is Godot's own sky, not driven here.
const Cue = preload("res://addons/playthru/behaviour/cue.gd")
const Cam = preload("res://addons/playthru/behaviour/three_cam.gd")
const WalkRoot = preload("res://builders/act3/walk_root.gd")
const GLOB_PATH := "res://builders/act3/look_glob.gd"

const DEG := PI / 180.0
const ASPECT := 960.0 / 540.0
const H2D := 180.0
const T2 := [8.0, 46.0, 0.0]          # the u = 0 framing
const T3 := [252.0, 60.0, -30.0]
const T_FLY := 82.31                  # end of the whip = first cam44 key
## turn.js CAM44.orbit: [t, azimuth deg, dist, height, lag x, target x, y, z (rel. to the anchor), fov]
const CAM44 := [[83.0, 110, 205, 34, 0, 16, 34, 0, 44], [83.85, 44, 150, 22, 0, 6, 36, 0, 38], [85.15, 30, 136, 21, 0, 4, 37, 0, 35], [86.385, 96, 180, 72, 0, 62, 14, -16, 48]]
const R15_PULL := 0.15                # (motion_r15b, WALK_MIX && PH.r15) a.y *= 1 + 0.15 smooth(83.0, 83.85, t)

var WR          # walk_root instance
var Glob = null
var imp := 80.8
var kA := []; var kB := []; var kC := []
var gctx := {"fps": 30.0}   # look_glob ctx (target per call; r5 cached by look_glob)

func setup(c: Dictionary) -> void:
	super.setup(c)
	imp = Cue.snap(80.815, 30.0)
	var eng := ProjectSettings.globalize_path("res://").path_join("../../engine").simplify_path()
	WR = WalkRoot.new(c["beats"], eng.path_join("assets/mocap/mocapMix/mix_rig.json"))
	c["walk_root"] = WR   # shared with later modules
	if FileAccess.file_exists(GLOB_PATH): Glob = load(GLOB_PATH)
	# cam44 keys: the first = the whip's end pose relative to the anchor at 82.31
	var e := rig(T_FLY)
	var A0: Array = WR.anchor(T_FLY)
	var rel := [e["p"][0] - A0[0], e["p"][1] - A0[1], e["p"][2] - A0[2]]
	var tg := [e["target"][0] - A0[0], e["target"][1] - A0[1], e["target"][2] - A0[2]]
	var K := [[T_FLY, atan2(rel[2], rel[0]) / DEG, sqrt(rel[0] * rel[0] + rel[2] * rel[2]), rel[1], 0.0, tg[0], tg[1], tg[2], 50.0]]
	K.append_array(CAM44)
	for k in K:
		kA.append([float(k[0]), [float(k[1]), float(k[2]), float(k[3])]])
		kB.append([float(k[0]), [float(k[4]), float(k[8]), 0.0]])
		kC.append([float(k[0]), [float(k[5]), float(k[6]), float(k[7])]])

static func lerpf_(a: float, b: float, u: float) -> float: return a + (b - a) * u
static func sm(a: float, b: float, x: float) -> float: return Cue.smooth(a, b, x)

## turn.js rig(t) for u > 0 (t > IMP): {p, q, fov, near, far, target}
func rig(t: float) -> Dictionary:
	var tilt := sm(79.87, 80.805, t)
	var yaw0 := -4.0 * tilt; var pitch0 := 2.0 * tilt; var roll0 := 2.0 * tilt
	var u := Cue.clamp01((t - imp) / (T_FLY - imp))
	var eAz := 1.0 - pow(1.0 - u, 3.2); var eEl := sm(0.05, 0.9, u); var eF := 1.0 - pow(1.0 - u, 2.4); var eT := sm(0.0, 1.0, u)
	var az := lerpf_(yaw0, -60.0, eAz) * DEG; var el := lerpf_(pitch0, 7.0, eEl) * DEG
	var roll := (roll0 * (1.0 - sm(0.0, 0.45, u)) - 3.5 * sin(PI * minf(1.0, u * 1.3))) * DEG
	var fov := 0.25 + (50.0 - 0.25) * pow(eF, 1.5)
	var Hh := lerpf_(H2D, 300.0, eF)
	var tg := [T2[0] + (T3[0] - T2[0]) * eT, T2[1] + (T3[1] - T2[1]) * eT, T2[2] + (T3[2] - T2[2]) * eT]
	var dist := Hh / (2.0 * tan(fov * DEG / 2.0))
	var dir := [sin(az) * cos(el), sin(el), cos(az) * cos(el)]
	var p := [tg[0] + dir[0] * dist, tg[1] + dir[1] * dist, tg[2] + dir[2] * dist]
	var q := Cam.rotate_z(Cam.look_at(p, tg), roll)
	# far: the persp('turn') camera keeps its construction far (120000): turn.js's far sweep sits inside a comment
	return {"p": p, "q": q, "fov": fov, "near": maxf(1.0, dist - lerpf_(140.0, 900.0, sm(0.2, 0.75, u))), "far": 120000.0, "target": tg}

## turn.js cam44(t) + aim()
func cam44(t: float) -> Dictionary:
	var a := Cue.path_at_d(t, kA); var b := Cue.path_at_d(t, kB); var c := Cue.path_at_d(t, kC)
	var An: Array = WR.anchor(t)
	var O := [An[0] + b[0], 0.0, An[2]]
	a[1] *= 1.0 + R15_PULL * sm(83.0, 83.85, t)
	var pos := [O[0] + cos(a[0] * DEG) * a[1], O[1] + a[2], O[2] + sin(a[0] * DEG) * a[1]]
	var tgt := [O[0] + c[0], O[1] + c[1], O[2] + c[2]]
	var d := Cam.aim(pos, tgt, b[1]); d["target"] = tgt
	return d

func camera(t: float) -> Dictionary: return cam44(t) if t >= T_FLY else rig(t)

## turn.js frame() focus: Jade's figure x (her mocap root from her landing 81.62, before that the chute table: Charlie's chute x + 9)
func focus(t: float) -> Array:
	if t >= WalkRoot.LAND_J + 0.02 - 1e-6: return [WR.root("jade", t)[0], 20.0, 0.0]
	return [WR.chute_x(t) + 9.0, 20.0, 0.0]

func covers() -> Array: return ["sea"]

func update(t: float, S) -> void:
	if t >= 86.385 - 1e-6: return   # (drop) act3.drop from 86.385: drop_bhv.gd
	S.set_mat("sea", {"uTime": t})
	var c := camera(t)
	S.cam = {"p": c["p"], "q": c["q"], "fov": c["fov"], "near": c["near"], "far": c["far"]}
	if Glob != null:
		gctx["target"] = c["target"]
		S.glob = Glob.glob(t, S.cam, focus(t), gctx)
