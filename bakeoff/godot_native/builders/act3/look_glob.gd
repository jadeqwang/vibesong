extends RefCounted
## Act 3 frame GLOBALS + LIGHTS for 81.36 <= t < 86.385 (the turn's look ramp and the v44 walk), native port of what the engine
## does per frame before post.render (engine/src/scenes/act3/common.js make3D.update -> turn.js frame() -> build.js applyLook,
## k08b.js pre/post, look.js LookPass.begin, post.js render/_chain/_csFrame, core/colorscript.js csAt).
## Returns ONE entry of bakeoff/godot_look/world/tracks.json "glob" + "lights" ({uuid: {i, c, g, tg, m}}).
##
##   glob(t, cam, focus, ctx)
##     t      song time (s)
##     cam    {p:[x,y,z], q:[x,y,z,w], fov, near, far, target?:[x,y,z]} engine world units: the camera at t
##     focus  [x,y,z] turn.js frame()'s focus point (Jade's figure x, 20, 0); only feeds params.focus
##     ctx    optional: target [x,y,z] (camera aim target; else cam.target; else derived, see _target), W/H (960/540),
##            fps (30), mblur (8) + shutter (0.33) (the oracle's sub-frame accumulation, see bloom.s), pix2D (1.5),
##            r5 ({n, a, h} column-cull data; else loaded once from the oracle tracks.json, see _r5)
## Doubles everywhere (Arrays, not Vector3) so values match the JS engine to float rounding.

const DEG := PI / 180.0
const H2_T0 := 86.385          # env.js: the k08b look / r5 preset only switch on from here (both OFF in this window)
const IMPACT := 80.815         # common.js CUE.impact; IMP = T.snap(80.815) = 80.8
const FLY_T := 82.31           # turn.js: the fly / v44 walk camera + LOOK({rays: 0.35, dofAmount: 0.15}) from here
const SUN_DIR_RAW := [0.97, 0.13, -0.2]   # build.js SUN_DIR (normalised); k08b's sunXform is identity while k8On(t) is false
# common.js CRISP (spread into every act-3 look)
const CRISP := {"heroFill": 0.42, "heroRim": 0.55, "fill": 0.95, "atmos": 0.5, "hazeStart": 650.0, "envInt": 0.55, "hemiLo": 0.3, "sunWarm": 1.0, "coolShadows": 1.0, "contrast": 1.13, "aoRadius": 11.0, "aoScale": 1.8, "accent": 1.3}
const T2 := [8.0, 46.0, 0.0]; const T3 := [252.0, 60.0, -30.0]   # turn.js rig(): the u = 0 framing -> the 3D target
# light uuids of the oracle recording (keys of tracks.json "lights"): roles from build.js makeLook + props.js P.spots
const SUN_ID := "fc49ad4f-080f-46d6-b46f-8c35ad940af9"
const HEMI_ID := "1fde3d24-453e-48f0-9f68-f5e6f2f4da85"
const FILL_ID := "940daf4a-b05e-451e-844e-76da6d17f702"
const SPOT_IDS := {"f1f6a348-1800-43c1-bd05-a4713b035ab8": "fff2d8", "706df030-49ef-487d-bde3-d03546a471ca": "ff4fb8", "bc116f4f-b9b1-417b-99e4-f2009880da38": "3fd8ff"}
const ORACLE_TRACKS := "res://../godot_look/world/tracks.json"

static var _r5_cache = null

static func _c01(x: float) -> float: return maxf(0.0, minf(1.0, x))
static func _lerp(a: float, b: float, u: float) -> float: return a + (b - a) * u
static func _ss(a: float, b: float, x: float) -> float:
	var u := _c01((x - a) / (b - a)); return u * u * (3.0 - 2.0 * u)
static func _sss(a: float, b: float, x: float) -> float:   # util.js smootherstep
	var u := _c01((x - a) / (b - a)); return u * u * u * (u * (u * 6.0 - 15.0) + 10.0)
static func _snap(e: float, fps: float) -> float: return floor(e * fps + 0.5) / fps

## turn.js rig(t)'s u (the turn's single parameter)
static func turn_u(t: float, fps: float = 30.0) -> float:
	var imp := _snap(IMPACT, fps); return _c01((t - imp) / (FLY_T - imp))

## the frame's LOOK dictionary L (turn.js frame(): turnParams(u) + CRISP before 82.31, LOOK({rays .35, dofAmount .15}) after)
static func look(t: float, fps: float = 30.0, pix2D: float = 1.5) -> Dictionary:
	var L := CRISP.duplicate()
	if t >= FLY_T:
		L.merge({"flat": 0.0, "light": 1.0, "shadow": 1.0, "tone": 1.0, "palette": 0.0, "pix": 1.0, "outline": 0.0, "bloom": 1.0, "dof": 1.0, "grade": 1.0,
			"rays": 0.35, "ao": 1.0, "dofAmount": 0.15}, true)
		L["atmos"] = CRISP["atmos"] * 1.0
		return L
	var u := turn_u(t, fps)
	# engine/src/turn.js turnParams(u) (only the fields the look reads)
	var P := {"palette": 1.0 - _ss(0.05, 0.5, u), "outline": 1.0 - _ss(0.0, 0.35, u), "flat": 1.0 - _ss(0.12, 0.6, u), "light": _ss(0.15, 0.75, u),
		"shadow": _ss(0.25, 0.8, u), "tone": _ss(0.1, 0.65, u), "bloom": _ss(0.35, 0.9, u), "dof": _ss(0.55, 1.0, u), "grade": _ss(0.3, 1.0, u)}
	var pix := maxf(1.0, _lerp(pix2D, 1.0, _ss(0.04, 0.55, u)))   # rig(): r.pix (u > 0)
	if u <= 0.0: pix = pix2D
	L.merge({"flat": P["flat"], "light": P["light"], "shadow": P["shadow"], "tone": P["tone"], "palette": P["palette"], "pix": pix, "outline": P["outline"],
		"bloom": P["bloom"], "dof": P["dof"] * 0.6, "grade": P["grade"], "rays": 0.3 * _ss(0.45, 1.0, u), "ao": _ss(0.3, 0.8, u), "dofAmount": 0.2}, true)
	L["atmos"] = CRISP["atmos"] * _ss(0.12, 0.7, u); L["hazeStart"] = CRISP["hazeStart"] * u
	L["contrast"] = 1.0 + (CRISP["contrast"] - 1.0) * u; L["accent"] = 1.0 + (CRISP["accent"] - 1.0) * u
	return L

## post.params from applyLook (before the k08b / r5 nudges, which are off in this window); focus_d = |cam - focus|
static func params_of(L: Dictionary, focus_d: float) -> Dictionary:
	return {"dof": L["dofAmount"] * L["dof"], "focus": focus_d, "bloom": 0.35 * L["bloom"], "ao": L["ao"], "atmos": L["atmos"], "distOffset": L.get("hazeStart", 0.0), "rays": L["rays"]}

static func _norm(v: Array) -> Array:
	var n := sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]); return [v[0] / n, v[1] / n, v[2] / n]
static func _dist(a: Array, b: Array) -> float:
	return sqrt((a[0] - b[0]) * (a[0] - b[0]) + (a[1] - b[1]) * (a[1] - b[1]) + (a[2] - b[2]) * (a[2] - b[2]))
static func _xlate(p: Array) -> Array: return [1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, p[0], p[1], p[2], 1.0]
static func _srgb_hex_lin(h: String) -> Array:   # THREE.Color('#rrggbb') (sRGB) -> linear working space
	var out := []
	for i in 3:
		var x := float(h.substr(i * 2, 2).hex_to_int()) / 255.0
		out.append(x / 12.92 if x <= 0.04045 else pow((x + 0.055) / 1.055, 2.4))
	return out

## camera forward (-Z of the quaternion)
static func cam_fwd(q: Array) -> Array:
	var x: float = q[0]; var y: float = q[1]; var z: float = q[2]; var w: float = q[3]
	return [-(2.0 * (x * z + w * y)), -(2.0 * (y * z - w * x)), -(1.0 - 2.0 * (x * x + y * y))]

## the camera's aim target: ctx.target > cam.target > derived: rig() before 82.31 (T2 -> T3, a pure function of t);
## from 82.31 common.js aim() sets near = max(0.5, 0.02 * |pos - target|) so target = pos + fwd * near / 0.02 (approximate:
## exact to the rounding of the recorded near; pass the real target when you have it)
static func _target(t: float, cam: Dictionary, ctx: Dictionary, fps: float) -> Array:
	if ctx.has("target"): return ctx["target"]
	if cam.has("target"): return cam["target"]
	if t < FLY_T:
		var e := _ss(0.0, 1.0, turn_u(t, fps)); return [_lerp(T2[0], T3[0], e), _lerp(T2[1], T3[1], e), _lerp(T2[2], T3[2], e)]
	var f := cam_fwd(cam["q"]); var d := float(cam["near"]) / 0.02; var p: Array = cam["p"]
	return [p[0] + f[0] * d, p[1] + f[1] * d, p[2] + f[2] * d]

## r5 column-cull uniforms (K8M.uR5CullN/A/H): WORLD DATA written by r5cols.js from the column registry at setup (positions /
## heights of the culled colonnade columns) and constant through this window (k08b.post returns before r5cols.apply while
## k8On(t) is false). Taken from ctx.r5 or loaded once from the oracle tracks.json (glob[0].r5).
static func _r5(ctx: Dictionary) -> Dictionary:
	if ctx.has("r5"): return ctx["r5"]
	if _r5_cache == null:
		var path := ProjectSettings.globalize_path(ORACLE_TRACKS).simplify_path()
		var d = JSON.parse_string(FileAccess.get_file_as_string(path))
		_r5_cache = d["glob"][0]["r5"] if d else {"n": 0, "a": [], "h": []}
	return _r5_cache

## (k8) t >= 86.385 with a camera dict carrying the shot ({..., focus, look (LOOK() overrides incl. r5), target}, e.g. drop_bhv's
## S.cam): the half-2 globals from look_k8.gd (keys = the old ones + k8 + fin8). Without "look" in cam the old formulas run as before.
static func glob(t: float, cam: Dictionary, focus: Array, ctx: Dictionary = {}) -> Dictionary:
	if t >= H2_T0 - 1e-6 and cam.has("look"):
		var lo: Dictionary = cam["look"].duplicate(true); var r5o: Dictionary = lo.get("r5", {}); lo.erase("r5")
		var tgt = ctx.get("target", cam.get("target", null))
		if tgt == null: tgt = _target(t, cam, ctx, float(ctx.get("fps", 30.0)))
		var fp = cam.get("focus", focus if focus.size() == 3 else tgt)
		return load("res://builders/act3/look_k8.gd").glob(t, cam, {"target": tgt, "focus": fp, "look": lo, "r5": r5o, "shadowExtent": float(ctx.get("shadowExtent", cam.get("shadowExtent", 650.0)))}, ctx)
	var fps := float(ctx.get("fps", 30.0)); var W := float(ctx.get("W", 960.0)); var H := float(ctx.get("H", 540.0))
	var pix2D := float(ctx.get("pix2D", H / (180.0 * 2.0)))   # turn.js: height / (180 * densFor) with art2d 'pl' (DENS 2)
	var L := look(t, fps, pix2D)
	var light: float = L["light"]; var grade: float = L["grade"]; var dim := 1.0
	var p: Array = cam["p"]; var tg := _target(t, cam, ctx, fps)
	var sd := _norm(SUN_DIR_RAW)
	var k8 := t >= H2_T0 - 1e-6
	var par := params_of(L, _dist(p, focus if focus.size() == 3 else tg))
	# bloom.strength and the atmosphere's uDistOffset are only written inside post._chain, which runs in the motion-blur SUB passes
	# (ENGINE._renderMB: sub-frames t + i/N * shutter/fps, then a 'final' pass at t that skips _chain). The recorded values are
	# therefore those of the LAST sub-frame (assumes no sub-frame was dropped as a cut, and bloom > 0.001 / atmos > 0.001 there,
	# true throughout 81.36-86.385). mblur <= 1: the plain pass at t.
	var nmb := int(ctx.get("mblur", 8)); var shutter := float(ctx.get("shutter", 0.33))
	var t_sub := t + (float(nmb - 1) / nmb * shutter / fps if nmb > 1 else 0.0)
	var par_sub := params_of(look(t_sub, fps, pix2D), 0.0)
	# post.js nearFar() under r5 (LOOKCFG.r5 default on): from the projection matrix (three.js makePerspective, WebGL clip)
	var n := float(cam["near"]); var f := float(cam["far"])
	var pa := -(f + n) / (f - n); var pb := (-2.0 * f * n) / (f - n)
	# core/colorscript.js csAt(t) (default variant): 72.17 <= t < 86.385 -> sat3d 0.3, plaster tint 0.75, protSat 0.8
	var tint_s := []   # csTintVec('plaster') (sRGB, not linearised), luma-normalised
	for i in 3: tint_s.append(float(("f0d9b5").substr(i * 2, 2).hex_to_int()) / 255.0)
	var lu: float = 0.2126 * tint_s[0] + 0.7152 * tint_s[1] + 0.0722 * tint_s[2]
	var cs_tint := [tint_s[0] / lu, tint_s[1] / lu, tint_s[2] / lu]
	var r5 := _r5(ctx)
	var cool := float(L["coolShadows"]); var warm := float(L["sunWarm"])
	var out := {
		"G": {"uFlat": L["flat"], "uPaintC": [0.0, 0.0, 0.0], "uPaintR": -1.0, "uPaintW": 160.0, "uValueKeep": _lerp(0.9, 0.35, light)},   # paint: W.reset() defaults (no ledger paint on G here)
		"PAINT_U": {"uAccent": L["accent"]},
		"HERO_U": {"uHeroFill": L["heroFill"] * light, "uHeroRim": L["heroRim"] * light, "uRimCol": [1.0, 0.72, 0.42]},   # uRimCol: paint.js constant
		"K8M_on": 1 if k8 else 0, "R5cull": int(r5["n"]),
		"env": {"uSunDir": sd, "uTime": t, "uSkyWarm": 1.0},   # uSkyWarm: env.js constant
		"K8U": 1 if (k8 and t < 173.02) else 0,
		"params": par,
		"fin": {"uRes": [W, H], "uNear": pb / (pa - 1.0), "uFar": pb / (pa + 1.0), "uOrtho": 0, "uPix": L["pix"], "uPalMix": L["palette"], "uDither": 0.35,
			"uOutline": L["outline"], "uOutlineDepth": 6.0, "uTone": L["tone"], "uExposure": L.get("exposure", _lerp(0.82, 0.6, light)) * (0.35 + 0.65 * dim),
			"uFlatGain": 1.0, "uVignette": 0.38 * grade, "uGrain": 0.016 * grade, "uTime": t, "uGrade": grade, "uSat": _lerp(1.0, 1.12, grade),
			"uContrast": _lerp(1.0, L["contrast"], grade), "uCsOn": 1, "uCsSat": 0.3, "uCsTintAmt": 0.75, "uCsKeepAmt": 1.0, "uCsTint": cs_tint,
			"uCsProtL": 2.0, "uCsProtSat": 0.8, "uK8Lift": 0.0},
		"bloom": {"s": par_sub["bloom"], "r": 0.6, "th": 1.2},
		"envInt": _lerp(0.0, L["envInt"], light) * (0.2 + 0.8 * dim), "bgInt": 1.0,
		"atmos": {"uDensity": 0.00035, "uHeightFall": 0.004, "uSeaY": -200.0, "uDistOffset": par_sub["distOffset"]},   # post.js atmosMat constants
		"r5": r5,
	}
	# lights (build.js makeLook; the three stage spots of props.js stay at intensity 0, default pose, until the stage at 107)
	var sun_pos := [tg[0] + sd[0] * 3000.0, tg[1] + sd[1] * 3000.0, tg[2] + sd[2] * 3000.0]
	var lights := {
		SUN_ID: {"i": _lerp(0.0, 3.6, light) * dim, "c": [1.0, 0.74 - 0.06 * warm, 0.46 - 0.07 * warm], "g": null, "tg": tg.duplicate(), "m": _xlate(sun_pos)},
		HEMI_ID: {"i": _lerp(1.0, L["hemiLo"], light) * (0.25 + 0.75 * dim), "c": [0.50 - 0.08 * cool, 0.60 - 0.04 * cool, 0.90 + 0.1 * cool],
			"g": [0.80 - 0.16 * cool, 0.58 - 0.06 * cool, 0.36 + 0.06 * cool], "tg": null, "m": _xlate([0.0, 1.0, 0.0])},
		FILL_ID: {"i": L["fill"] * light * dim, "c": [1.0, 0.85, 0.7], "g": null, "tg": tg.duplicate(), "m": _xlate([p[0], p[1] + 200.0, p[2]])},
	}
	for u in SPOT_IDS: lights[u] = {"i": 0.0, "c": _srgb_hex_lin(SPOT_IDS[u]), "g": null, "tg": [0.0, 0.0, 0.0], "m": _xlate([0.0, 1.0, 0.0])}
	out["lights"] = lights
	return out
