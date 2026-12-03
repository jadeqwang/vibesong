extends RefCounted
## (k8) the HALF-2 LOOK (engine --look k08b+cs with the r5 preset, song time t >= 86.385): native per-frame globals for the Godot
## renderer (look/native_main.gd _set_k8), the counterpart of look_glob.gd (t < 86.385). Engine sources: src/look.js (TOD / todAt /
## applyTod, LookPass.begin + _beginR5 + render, R5_RANGES / R5_DEFAULTS / r5Frame), src/env.js (K8U), src/scenes/act3/world/paint.js
## (K8M, k8KindOf), src/scenes/act3/world/k08b.js (pre / post: sun elevation, TOD lights, rim, PCSS), src/post.js (_chain, the r5 DOF),
## src/scenes/act3/common.js (LOOK, CRISP, capDof), src/core/colorscript.js (csAt). Doubles everywhere (Arrays, not Vector3).

const H2_T0 := 86.385

## paint.js K8_KIND (plaster tag -> kind) + k8KindOf: explicit k8kind wins, else the plaster colour, else 8 (generic)
const K8_KIND := {0xf4efe6: 1, 0xf7f2e8: 1, 0xd9ccb4: 2, 0xe6dcc8: 3, 0xe2d6c0: 4, 0xeee5d4: 5, 0xe9dcc6: 6, 0xece4d4: 7}

static func _lin(x: float) -> float: return x / 12.92 if x <= 0.04045 else pow((x + 0.055) / 1.055, 2.4)
static func hex_lin(h: int) -> Array: return [_lin(((h >> 16) & 255) / 255.0), _lin(((h >> 8) & 255) / 255.0), _lin((h & 255) / 255.0)]

## the material's k8 kind from an export / native material dict ({k8kind?, ud: {k8kind?, plaster?}, paint: {uPlaster?}})
static func kind_of(M: Dictionary) -> float:
	if M.get("k8kind", null) != null: return float(M["k8kind"])
	var ud: Dictionary = M.get("ud", {})
	if ud.get("k8kind", null) != null: return float(ud["k8kind"])
	if ud.get("plaster", null) != null: return float(K8_KIND.get(int(ud["plaster"]), 8))
	var pl = M.get("paint", {}).get("uPlaster", null)
	if pl != null:
		for h in K8_KIND:
			var c := hex_lin(h)
			if absf(c[0] - float(pl[0])) < 2e-4 and absf(c[1] - float(pl[1])) < 2e-4 and absf(c[2] - float(pl[2])) < 2e-4: return float(K8_KIND[h])
	return 8.0

const LG = preload("res://builders/act3/look_glob.gd")
const DEG := PI / 180.0
const SUN_DIR_RAW := [0.97, 0.13, -0.2]   # build.js SUN_DIR (the scene azimuth; k08b.js sunX keeps it and sets the elevation)
const DROP_ORACLE_TRACKS := "res://../drop_oracle/world/tracks.json"   # r5 column-cull data fallback (world data, see _r5)

# ------------------------------------------------------------------ look.js tables
const LOOK_K08B := {"warm": 0.22, "sand": [1.50, 0.90, 0.52], "split": 0.22, "key": [1.06, 1.01, 0.90], "fill": [0.90, 0.96, 1.10],
	"rays": 0.45, "bloom": 0.38, "vignette": 0.30, "grain": 0.03, "sat": 1.13, "contrast": 1.04, "grade": 1.0, "streak": 0.10, "streakThr": 3.2}
const TOD_PRESETS := {
	"golden": {"sunElev": 13.0, "expo": 1.45, "lift": 0.07,
		"zen": [0.26, 0.22, 0.40], "hi": [0.44, 0.32, 0.46], "midSun": [0.95, 0.46, 0.27], "midAway": [0.62, 0.40, 0.48], "hzSun": [1.25, 0.84, 0.42], "hzAway": [0.86, 0.64, 0.58],
		"cloudLit": [1.30, 0.92, 0.70], "cloudShade": [0.48, 0.40, 0.56], "cloudCov": 0.5, "sunCol": [1.0, 0.70, 0.40], "halo": 0.8,
		"sunLight": [1.0, 0.80, 0.56], "sunGain": 1.2, "hemiSky": [0.62, 0.74, 1.05], "hemiGround": [0.86, 0.75, 0.60], "hemiGain": 1.05, "envGain": 0.42,
		"rim": 0.6, "rimCol": [1.0, 0.78, 0.52], "skyRim": [0.55, 0.65, 1.0],
		"fogCol": [0.95, 0.88, 0.82], "fogDens": 0.0016, "fogFall": 0.011, "haze": 0.000016, "shaft": 0.5, "fogAmb": 0.55, "fogStart": 500.0},
	"dusk": {"sunElev": 3.5, "expo": 1.15, "lift": 0.06,
		"zen": [0.11, 0.10, 0.17], "hi": [0.24, 0.17, 0.27], "midSun": [0.75, 0.30, 0.19], "midAway": [0.38, 0.26, 0.31], "hzSun": [1.05, 0.44, 0.15], "hzAway": [0.48, 0.26, 0.29],
		"cloudLit": [1.05, 0.58, 0.45], "cloudShade": [0.26, 0.20, 0.32], "cloudCov": 0.5, "sunCol": [1.0, 0.52, 0.26], "halo": 0.9,
		"sunLight": [1.0, 0.62, 0.38], "sunGain": 0.95, "hemiSky": [0.56, 0.62, 0.86], "hemiGround": [0.70, 0.58, 0.48], "hemiGain": 1.0, "envGain": 0.42,
		"rim": 1.2, "rimCol": [1.0, 0.58, 0.34], "skyRim": [0.45, 0.52, 1.0],
		"fogCol": [0.62, 0.55, 0.62], "fogDens": 0.0016, "fogFall": 0.011, "haze": 0.000016, "shaft": 1.0, "fogAmb": 0.7, "fogStart": 500.0},
	"afterglow": {"sunElev": 5.5, "expo": 1.3, "lift": 0.06,
		"zen": [0.17, 0.15, 0.27], "hi": [0.34, 0.24, 0.36], "midSun": [0.90, 0.38, 0.22], "midAway": [0.48, 0.30, 0.38], "hzSun": [1.25, 0.64, 0.25], "hzAway": [0.70, 0.46, 0.44],
		"cloudLit": [1.25, 0.80, 0.60], "cloudShade": [0.38, 0.30, 0.44], "cloudCov": 0.5, "sunCol": [1.0, 0.62, 0.32], "halo": 1.0,
		"sunLight": [1.0, 0.74, 0.50], "sunGain": 1.1, "hemiSky": [0.56, 0.66, 1.0], "hemiGround": [0.80, 0.66, 0.52], "hemiGain": 1.0, "envGain": 0.45,
		"rim": 1.1, "rimCol": [1.0, 0.68, 0.42], "skyRim": [0.5, 0.6, 1.0],
		"fogCol": [0.82, 0.72, 0.72], "fogDens": 0.0016, "fogFall": 0.011, "haze": 0.000016, "shaft": 1.0, "fogAmb": 0.6, "fogStart": 500.0},
	"sunset": {"sunElev": 7.5, "expo": 1.35, "lift": 0.06,
		"zen": [0.24, 0.21, 0.32], "hi": [0.42, 0.30, 0.40], "midSun": [0.90, 0.42, 0.24], "midAway": [0.60, 0.42, 0.44], "hzSun": [1.20, 0.68, 0.30], "hzAway": [0.76, 0.52, 0.50],
		"cloudLit": [1.25, 0.84, 0.64], "cloudShade": [0.42, 0.34, 0.48], "cloudCov": 0.5, "sunCol": [1.0, 0.64, 0.34], "halo": 0.9,
		"sunLight": [1.0, 0.76, 0.54], "sunGain": 1.1, "hemiSky": [0.58, 0.70, 1.02], "hemiGround": [0.82, 0.70, 0.56], "hemiGain": 1.0, "envGain": 0.45,
		"rim": 1.0, "rimCol": [1.0, 0.70, 0.45], "skyRim": [0.52, 0.62, 1.0],
		"fogCol": [0.86, 0.76, 0.74], "fogDens": 0.0016, "fogFall": 0.011, "haze": 0.000016, "shaft": 0.9, "fogAmb": 0.6, "fogStart": 500.0},
}
const TOD := [[86.385, "golden"], [123.18, "golden"], [124.9, "dusk"], [139.70, "dusk"], [140.4, "afterglow"], [149.22, "afterglow"], [151.0, "sunset"], [173.02, "sunset"]]
const K8_SKY_END := 173.02
const R5_T1 := 173.02
const R5_TOD := {"dusk": {"expo": 1.32, "lift": 0.08, "fogCol": [0.80, 0.70, 0.74], "fogAmb": 0.5, "hemiSky": [0.60, 0.66, 0.90], "hemiGround": [0.84, 0.68, 0.54], "hemiGain": 1.15, "envGain": 0.48}}
const R5_RANGES := [
	[86.385, 94.204, {"dof": 0.7, "tilt": 0.4, "pair": ["#f0cf9a", "#8a7fb8"], "pairAmt": 0.7, "columns": {"keep": ["A4", "A5", "C88a"]}}],
	[94.204, 101.0, {"dof": 0.7, "tilt": 0.4, "pair": ["#f0cf9a", "#8a7fb8"], "pairAmt": 0.7, "columns": {"keep": ["A4", "C101", "M2"]}}],
	[101.0, 107.15, {"dof": 0.7, "tilt": 0.4, "pair": ["#f0cf9a", "#8a7fb8"], "pairAmt": 0.7, "columns": {"keep": ["M1", "M2", "C101"]}}],
	[107.15, 119.02, {"dof": 0.55, "tilt": 0.3, "pair": ["#f0cf9a", "#7d6cb0"], "pairAmt": 0.7, "columns": {"keep": ["R0", "R1", "C108"]}}],
	[119.02, 123.354, {"dof": 0.45, "tilt": 0.2, "pair": ["#f0cf9a", "#7d6cb0"], "pairAmt": 0.0, "columns": {"keep": ["R0", "R1", "C108"]}}],
	[123.354, 129.34, {"dof": 0.4, "tilt": 0.2, "pair": ["#efe2d2", "#e8905a"], "pairAmt": 0.75, "columns": {"keep": ["R0", "R1", "M1"]}, "skyGain": 1.3, "lift": 0.12, "hemiGain": 1.3, "protectSat": 1.6}],
	[129.34, 135.6, {"dof": 0.4, "tilt": 0.2, "pair": ["#efe2d2", "#e8905a"], "pairAmt": 0.75, "columns": {"keep": ["R0", "R1", "M1"]}, "protectSat": 1.6}],
	[135.6, 143.48, {"dof": 0.3, "tilt": 0.0, "pair": ["#efe2d2", "#e8905a"], "pairAmt": 0.75, "columns": {"keep": ["R0", "R1", "M1"]}, "flare": 0.0, "beam": 0.0, "protectL": 0.9, "protectSat": 1.6}],
	[143.48, 149.22, {"dof": 0.5, "tilt": 0.2, "pair": ["#efe2d2", "#f0b060"], "pairAmt": 0.75, "columns": {"keep": ["R0", "R1", "M1"]}, "protectL": 0.9, "protectSat": 1.6}],
	[149.22, 154.26, {"dof": 0.55, "tilt": 0.3, "pair": ["#f3e4c8", "#4f9fb0"], "pairAmt": 0.65, "columns": {"keep": ["R0", "M1", "M2"]}}],
	[154.26, 160.83, {"dof": 0.55, "tilt": 0.3, "pair": ["#f3e4c8", "#4f9fb0"], "pairAmt": 0.65, "columns": {"keep": ["R0", "M1", "M2"]}, "flare": 0.0, "beam": 0.0}],
	[160.83, 173.02, {"dof": 0.55, "tilt": 0.3, "pair": ["#f3e4c8", "#4f9fb0"], "pairAmt": 0.65, "columns": {"keep": ["R0", "M1", "M2"]}}],
]
const R5_DEFAULTS := {"dofMaxPx": 24.0, "tilt": 0.0, "rim": 1.4, "vignette": 0.34, "grain": 0.03, "sunGain": 1.1, "hemiGain": 0.9, "flare": 1.0, "protectL": 2.0, "protectSat": 2.2, "skyGain": 1.0, "warm": 0.45}
# k08b.js
const SUN_ELEV_R5 := [[86.385, 94.204, 9.5], [94.204, 101.0, 11.0], [101.0, 107.15, 12.0], [107.15, 123.18, 12.5]]
const BEATS := [[89.95, 91.085, 0.42], [101.0, 107.13, 0.36], [123.18, 125.6, 0.4], [143.48, 149.2, 0.38]]
const DOF_CAP_PX := 8.0   # common.js capDof (v4b stage_3d)
# common.js CRISP + LOOK()
const CRISP := {"heroFill": 0.42, "heroRim": 0.55, "fill": 0.95, "atmos": 0.5, "hazeStart": 650.0, "envInt": 0.55, "hemiLo": 0.3, "sunWarm": 1.0, "coolShadows": 1.0, "contrast": 1.13, "aoRadius": 11.0, "aoScale": 1.8, "accent": 1.3}

static func LOOK(o: Dictionary = {}) -> Dictionary:
	var L := {"flat": 0.0, "light": 1.0, "shadow": 1.0, "tone": 1.0, "palette": 0.0, "pix": 1.0, "outline": 0.0, "bloom": 1.0, "dof": 1.0, "grade": 1.0, "rays": 0.3, "ao": 1.0, "dofAmount": 0.25}
	L.merge(CRISP, true); L.merge(o, true); L["atmos"] = CRISP["atmos"] * float(o.get("atmos", 1.0)); return L

static func r5_on(t: float) -> bool: return t >= H2_T0 - 1e-6 and t < R5_T1
static func k8_on(t: float) -> bool: return t >= H2_T0 - 1e-6
static func r5_at(t: float) -> Dictionary:
	for r in R5_RANGES:
		if t >= r[0] and t < r[1]: return r[2]
	return R5_RANGES[R5_RANGES.size() - 1][2]
## look.js r5Frame: defaults < range < the shot's r5Shot (+ common.js capDof: dofMaxPx <= 8)
static func r5_frame(t: float, shot_r5: Dictionary) -> Dictionary:
	var R := R5_DEFAULTS.duplicate(true); R.merge(r5_at(t).duplicate(true), true); R.merge(shot_r5.duplicate(true), true)
	if not shot_r5.has("dofMaxPx") or float(shot_r5["dofMaxPx"]) > DOF_CAP_PX: R["dofMaxPx"] = DOF_CAP_PX
	return R
static func r5_lin(c) -> Array:
	if c is String: return hex_lin(str(c).substr(1).hex_to_int())
	return [_lin(float(c[0])), _lin(float(c[1])), _lin(float(c[2]))]

## look.js todAt(t) (with the r5 re-graded presets)
static func tod_at(t: float) -> Dictionary:
	var a = TOD[0]; var b = TOD[0]
	for i in TOD.size():
		if t >= TOD[i][0]: a = TOD[i]; b = TOD[mini(i + 1, TOD.size() - 1)]
	var u := clampf((t - a[0]) / (b[0] - a[0]), 0.0, 1.0) if b[0] > a[0] else 0.0
	var s := u * u * (3.0 - 2.0 * u)
	var PA := _preset(a[1], t); var PB := _preset(b[1], t); var out := {}
	for k in PA:
		if PA[k] is Array: out[k] = [PA[k][0] + (PB[k][0] - PA[k][0]) * s, PA[k][1] + (PB[k][1] - PA[k][1]) * s, PA[k][2] + (PB[k][2] - PA[k][2]) * s]
		else: out[k] = float(PA[k]) + (float(PB[k]) - float(PA[k])) * s
	out["key"] = "%s>%s:%.3f%s" % [a[1], b[1], s, "|r5" if r5_on(t) else ""]
	return out
static func _preset(n: String, t: float) -> Dictionary:
	var P: Dictionary = TOD_PRESETS[n].duplicate(true)
	if r5_on(t) and R5_TOD.has(n): P.merge(R5_TOD[n].duplicate(true), true)
	return P

## k08b.js sunX: the scene azimuth, the elevation per range (r5 keyElev > LOOK k8SunElev > SUN_ELEV_R5 > TOD), quantised to 0.05 deg
static func sun_dir(t: float, L: Dictionary, R: Dictionary) -> Array:
	var el: float
	if R.has("keyElev"): el = float(R["keyElev"])
	elif L.has("k8SunElev"): el = float(L["k8SunElev"])
	else:
		el = tod_at(t)["sunElev"]
		for r in SUN_ELEV_R5:
			if t >= r[0] and t < r[1]: el = r[2]; break
	el = round(el * 20.0) / 20.0 * DEG
	var cs := LG._norm(SUN_DIR_RAW); var ax: float = cs[0]; var az: float = cs[2]
	if R.has("keyAz"): ax = cos(float(R["keyAz"]) * DEG); az = sin(float(R["keyAz"]) * DEG)
	var rot := (float(L.get("k8SunAz", 0.0)) + float(R.get("keyTurn", 0.0))) * DEG
	if rot != 0.0:
		var c := cos(rot); var s2 := sin(rot); var nx := ax * c + az * s2; az = -ax * s2 + az * c; ax = nx
	var h := sqrt(ax * ax + az * az); if h == 0.0: h = 1.0
	return [ax / h * cos(el), sin(el), az / h * cos(el)]

# ------------------------------------------------------------------ camera helpers (three.js conventions, doubles)
static func _qrot(q: Array, v: Array) -> Array:   # rotate v by quaternion q (x,y,z,w)
	var x: float = q[0]; var y: float = q[1]; var z: float = q[2]; var w: float = q[3]
	var vx: float = v[0]; var vy: float = v[1]; var vz: float = v[2]
	var tx := 2.0 * (y * vz - z * vy); var ty := 2.0 * (z * vx - x * vz); var tz := 2.0 * (x * vy - y * vx)
	return [vx + w * tx + (y * tz - z * ty), vy + w * ty + (z * tx - x * tz), vz + w * tz + (x * ty - y * tx)]
static func _qinv(q: Array) -> Array: return [-q[0], -q[1], -q[2], q[3]]
## Vector3.project(camera).y for a perspective camera (fov deg, near/far): NDC y of world point P
static func project_y(P: Array, cam: Dictionary) -> float:
	var p: Array = cam["p"]; var v := _qrot(_qinv(cam["q"]), [P[0] - p[0], P[1] - p[1], P[2] - p[2]])
	var f := 1.0 / tan(float(cam["fov"]) * DEG * 0.5)
	return (f * v[1]) / -v[2]

# ------------------------------------------------------------------ the frame globals
## glob(t, cam, shot, ctx) -> one tracks.json "glob" entry (+ "lights") for t >= 86.385, keys as the oracle export's:
##   the OLD keys (G, PAINT_U, HERO_U, K8M_on, R5cull, env, K8U, params, fin, bloom, envInt, bgInt, atmos, r5) carry the after-frame
##   values the old snapshot saw (post.params / final uniforms RESTORED by the look), + k8 (the look in effect, see dump_frames.mjs)
##   + fin8 (the final pass as drawn).
##   cam   {p, q, fov, near, far}: the camera of THIS pass (a motion-blur sub-frame or the frame)
##   shot  {target: [x,y,z] (aim; sun / fill target), focus: [x,y,z] (the frame's focus point, else target), look: LOOK() overrides,
##          r5: the shot's r5 overrides (focus = a distance or [x,y,z]), shadowExtent (700)}
##   ctx   W, H (960, 540), fps (30), mblur (8), shutter (0.33), r5 ({n, a, h} cull data; else loaded from the drop oracle),
##         final_t (the frame time for fin8; default t), final_cam (the frame's camera for fin8's near/far; default cam)
static func glob(t: float, cam: Dictionary, shot: Dictionary, ctx: Dictionary = {}) -> Dictionary:
	var W := float(ctx.get("W", 960.0)); var H := float(ctx.get("H", 540.0))
	var L := LOOK(shot.get("look", {})); var dim := float(L.get("dim", 1.0)); var light: float = L["light"]; var grade: float = L["grade"]
	var p: Array = cam["p"]; var tg: Array = shot["target"]; var fpt: Array = shot.get("focus", tg)
	var R := r5_frame(t, shot.get("r5", {})); var P := tod_at(t); var Pk := LOOK_K08B
	var sd := sun_dir(t, L, R)
	var k8 := k8_on(t); var r5 := r5_on(t)
	# build.js applyLook (base) -> k08b.js post (TOD lights, rim) -> look.js LookPass.begin / _beginR5 (in effect during the chain)
	var par := {"dof": float(L["dofAmount"]) * float(L["dof"]), "focus": LG._dist(p, fpt), "bloom": float(L.get("bloomAmt", 0.35)) * float(L["bloom"]), "ao": L["ao"], "atmos": L["atmos"], "distOffset": float(L.get("hazeStart", 0.0)), "rays": L["rays"]}
	var dofB := 0.0   # (st) params.bloom = (L.bloomAmt ?? 0.35) * L.bloom (build.js applyLook; the battle passes bloomAmt)
	for b in BEATS:
		if t >= b[0] and t < b[1]: dofB = maxf(dofB, b[2] * minf(1.0, minf((t - b[0]) / 0.25, (b[1] - t) / 0.25)))
	if dofB > 0.0 and float(L["dof"]) > 0.0: par["dof"] = maxf(par["dof"], dofB * float(L["dof"]))
	var sun_i := lerpf(0.0, 3.6, light) * dim * float(L.get("sunGain", 1.0)) * float(P["sunGain"]) * (float(R["sunGain"]) if r5 else 1.0)
	var hemi_i := lerpf(1.0, float(L.get("hemiLo", 0.45)), light) * float(L.get("hemi", 1.0)) * (0.25 + 0.75 * dim) * float(P["hemiGain"]) * (float(R["hemiGain"]) if r5 else 1.0)
	var env_i := lerpf(0.0, float(L.get("envInt", 0.75)), light) * (0.2 + 0.8 * dim) * float(P["envGain"])
	var rim := float(P["rim"]) * light * (0.4 + 0.6 * dim) * (float(R["rim"]) if r5 else 1.0)
	var expo := float(L.get("exposure", lerpf(0.82, 0.6, light))) * (0.35 + 0.65 * dim) * float(P["expo"])
	var fin := {"uRes": [W, H], "uOrtho": 0, "uPix": L["pix"], "uPalMix": L["palette"], "uDither": 0.35, "uOutline": L["outline"], "uOutlineDepth": 6.0, "uTone": L["tone"],
		"uExposure": expo, "uFlatGain": 1.0, "uVignette": 0.38 * grade + float(L.get("vignette", 0.0)), "uGrain": 0.016 * grade, "uTime": t, "uGrade": grade,
		"uSat": lerpf(1.0, float(L.get("sat", 1.12)), grade), "uContrast": lerpf(1.0, float(L.get("contrast", 1.07)), grade)}
	# core/colorscript.js csAt (default variant) 86.385 <= t < 107.15: sat3d 0.3, plaster tint 0.75, protSat 0 (other ranges: see csAt)
	var cs := _cs_at(t)
	fin.merge({"uCsOn": 1 if cs["on"] else 0, "uCsSat": cs["sat3d"], "uCsTintAmt": cs["tintAmt"], "uCsKeepAmt": cs["keepAmt"], "uCsTint": cs["tint"], "uCsProtL": cs["protL"], "uCsProtSat": cs["protSat"], "uK8Lift": 0.0}, true)
	# near / far from the projection (post.js nearFar under r5)
	var n := float(cam["near"]); var f := float(cam["far"]); var pa := -(f + n) / (f - n); var pb := (-2.0 * f * n) / (f - n)
	fin["uNear"] = pb / (pa - 1.0); fin["uFar"] = pb / (pa + 1.0)
	# --- in effect (LookPass.begin + _beginR5)
	var pe := par.duplicate()
	pe["rays"] = maxf(float(par["rays"]), Pk["rays"]); pe["bloom"] = maxf(float(par["bloom"]), Pk["bloom"])
	var fe := fin.duplicate(true)
	fe["uVignette"] = maxf(fin["uVignette"], Pk["vignette"]); fe["uGrain"] = maxf(fin["uGrain"], Pk["grain"]); fe["uSat"] = fin["uSat"] * Pk["sat"]; fe["uContrast"] = fin["uContrast"] * Pk["contrast"]
	fe["uGrade"] = maxf(fin["uGrade"], Pk["grade"]); fe["uK8Lift"] = P["lift"]
	var lk := {"uOn": 1, "uWarm": Pk["warm"], "uSplit": Pk["split"], "uSand": Pk["sand"], "uKey": Pk["key"], "uFill": Pk["fill"], "uVolMax": 2600.0, "uFogStart": P["fogStart"], "uLift": 0.0,
		"uFogDens": P["fogDens"], "uFogFall": P["fogFall"], "uFogBase": -200.0, "uHaze": P["haze"], "uShaft": P["shaft"], "uFogAmb": P["fogAmb"], "uFogCol": P["fogCol"],
		"uSunC": [P["sunCol"][0] * 2.2, P["sunCol"][1] * 2.2, P["sunCol"][2] * 2.2], "uStreak": Pk["streak"], "uStreakThr": Pk["streakThr"], "uPairOn": 0, "uPairAmt": 0.0,
		"uPairA": [1.0, 0.8, 0.55], "uPairB": [0.3, 0.25, 0.5], "uProtL": 2.0, "uProtSat": 2.2, "uSkyGain": 1.0, "uShadowOn": 1, "uCamPos": p.duplicate(), "uRes": [W, H]}
	var halo := float(P["halo"])
	var dof := {"uRes": [W, H], "uNear": fin["uNear"], "uFar": fin["uFar"], "uOrtho": 0, "uMaxR": 7.0}
	if r5:
		pe["dof"] = 2.2 * float(R["dof"]) if float(R.get("dof", 0.0)) > 0.0 else 0.0
		if R.has("focus") and R["focus"] != null: pe["focus"] = LG._dist(p, R["focus"]) if R["focus"] is Array else float(R["focus"])
		dof["uMaxR"] = float(R["dofMaxPx"]) * H / 1080.0; dof["uTilt"] = float(R.get("tilt", 0.0)); dof["uProtL"] = float(R["protectL"])
		var fy := 0.5; var fp = R["focus"] if R.get("focus", null) is Array else fpt
		if float(R.get("tilt", 0.0)) > 0.0 and fp != null: fy = clampf(project_y(fp, cam) * 0.5 + 0.5, 0.05, 0.95)
		dof["uTiltY"] = fy
		var fl := float(R["flare"])
		pe["rays"] = pe["rays"] * fl; halo *= fl; lk["uStreak"] = Pk["streak"] * fl; lk["uWarm"] = R["warm"]; lk["uSkyGain"] = R["skyGain"]
		lk["uProtL"] = R["protectL"]; lk["uProtSat"] = R["protectSat"]
		if R.get("lift", null) != null: fe["uK8Lift"] = R["lift"]
		var amt := float(R.get("pairAmt", 0.0)); var pair: Array = R.get("pair", ["#f0cf9a", "#8a7fb8"])
		lk["uPairOn"] = 1 if amt > 0.0 else 0; lk["uPairAmt"] = amt
		var A := r5_lin(pair[0]); var B := r5_lin(pair[1]); lk["uPairA"] = A; lk["uPairB"] = B
		if amt > 0.0:
			var nA := _nl(A); var nB := _nl(B); var ky: Array = Pk["key"]; var fl2: Array = Pk["fill"]
			lk["uKey"] = [ky[0] + (nA[0] - ky[0]) * 0.5, ky[1] + (nA[1] - ky[1]) * 0.5, ky[2] + (nA[2] - ky[2]) * 0.5]
			lk["uFill"] = [fl2[0] + (nB[0] - fl2[0]) * 0.3, fl2[1] + (nB[1] - fl2[1]) * 0.3, fl2[2] + (nB[2] - fl2[2]) * 0.3]
		fe["uVignette"] = maxf(fe["uVignette"], float(R["vignette"])); fe["uGrain"] = maxf(fe["uGrain"], float(R["grain"]))
	var on_sky := k8 and t < K8_SKY_END
	var K8U := {"uK8": 1 if on_sky else 0, "uK8Zen": P["zen"], "uK8Hi": P["hi"], "uK8MidSun": P["midSun"], "uK8MidAway": P["midAway"], "uK8HzSun": P["hzSun"], "uK8HzAway": P["hzAway"],
		"uK8CloudLit": P["cloudLit"], "uK8CloudShade": P["cloudShade"], "uK8CloudCov": P["cloudCov"], "uK8SunCol": P["sunCol"], "uK8Halo": halo}
	var ext := float(shot.get("shadowExtent", 700.0))
	var sv := _qrot(_qinv(cam["q"]), sd)
	var r5c := _r5(ctx)
	var K8M := {"uK8On": 1 if k8 else 0, "uK8TealAmt": 1.0, "uK8Grain": 1.0, "uK8ColOn": 0, "uK8ColBox": [-600.0, -1400.0, 1.0 / 4400.0, 1.0 / 2600.0],
		"uK8Sand": hex_lin(0xecdcc4), "uK8Paper": hex_lin(0xefe5d4), "uK8Stone": hex_lin(0xeec79a), "uK8Terra": hex_lin(0xc2603e), "uK8Teal": hex_lin(0x3aa89e),
		"uK8Moss": hex_lin(0x6f8f3a), "uK8Rock": hex_lin(0xd9bc98), "uK8RockF": hex_lin(0xd29a68), "uK8PenK": 5990.0 * 0.03 / (2.0 * ext), "uK8Search": 9.0 / (2.0 * ext), "uK8PenMin": 1.0 / 4096.0,
		"uK8SunView": sv, "uK8RimCol": P["rimCol"], "uK8Rim": rim, "uK8SkyRimCol": P["skyRim"], "uR5CullN": int(r5c["n"])}
	var r5out := R.duplicate(true)
	if r5out.has("focus") and r5out["focus"] is Array: r5out["focus"] = {"v3": r5out["focus"]}
	if r5 and R.has("focus"): r5out["focus"] = pe["focus"] if not (R["focus"] is Array) else r5out["focus"]
	var out := {
		"G": {"uFlat": L["flat"], "uPaintC": [0.0, 0.0, 0.0], "uPaintR": -1.0, "uPaintW": 160.0, "uValueKeep": lerpf(0.9, 0.35, light)},
		"PAINT_U": {"uAccent": L.get("accent", 1.0)},
		"HERO_U": {"uHeroFill": float(L.get("heroFill", 0.0)) * light, "uHeroRim": float(L.get("heroRim", 0.0)) * light, "uRimCol": [1.0, 0.72, 0.42]},
		"K8M_on": 1 if k8 else 0, "R5cull": int(r5c["n"]),
		"env": {"uSunDir": sd, "uTime": t, "uSkyWarm": 1.0}, "K8U": 1 if on_sky else 0,
		"params": par, "fin": fin, "bloom": {"s": pe["bloom"], "r": 0.6, "th": float(L.get("bloomThr", 1.2))},
		"envInt": env_i, "bgInt": 1.0,
		"atmos": {"uDensity": 0.00035, "uHeightFall": 0.004, "uSeaY": -200.0, "uDistOffset": par["distOffset"]},
		"r5": r5c,
		"k8": {"t": t, "on": 1, "tod": P["key"], "look": lk, "params": pe, "dof": dof, "dofR5": 1 if r5 else 0, "K8U": K8U, "K8M": K8M, "r5": r5out, "sun": {"i": sun_i}},
		"fin8": fe,
	}
	# lights (build.js makeLook + k08b.js post): uuids of the oracle recordings (look_glob.gd)
	var warm := float(L.get("sunWarm", 0.0)); var cool := float(L.get("coolShadows", 0.0))
	var sun_pos := [tg[0] + sd[0] * 3000.0, tg[1] + sd[1] * 3000.0, tg[2] + sd[2] * 3000.0]
	var lights := {
		LG.SUN_ID: {"i": sun_i, "c": P["sunLight"], "g": null, "tg": tg.duplicate(), "m": LG._xlate(sun_pos)},
		LG.HEMI_ID: {"i": hemi_i, "c": P["hemiSky"], "g": P["hemiGround"], "tg": null, "m": LG._xlate([0.0, 1.0, 0.0])},
		LG.FILL_ID: {"i": float(L.get("fill", 0.55)) * light * dim, "c": [1.0, 0.85, 0.7], "g": null, "tg": tg.duplicate(), "m": LG._xlate([p[0], p[1] + 200.0, p[2]])},
	}
	for u in LG.SPOT_IDS: lights[u] = {"i": 0.0, "c": LG._srgb_hex_lin(LG.SPOT_IDS[u]), "g": null, "tg": [0.0, 0.0, 0.0], "m": LG._xlate([0.0, 1.0, 0.0])}
	out["lights"] = lights
	if warm < 0.0 or cool < 0.0: pass   # (the base sun / hemi colours are overwritten by the TOD ones under k08b)
	# fin8's near/far and grain seed are the FINAL pass's (frame time, frame camera)
	if ctx.has("final_cam"):
		var fc: Dictionary = ctx["final_cam"]; var n2 := float(fc["near"]); var f2 := float(fc["far"]); var pa2 := -(f2 + n2) / (f2 - n2); var pb2 := (-2.0 * f2 * n2) / (f2 - n2)
		out["fin8"]["uNear"] = pb2 / (pa2 - 1.0); out["fin8"]["uFar"] = pb2 / (pa2 + 1.0)
	out["fin8"]["uTime"] = float(ctx.get("final_t", t))
	return out

static func _nl(c: Array) -> Array:
	var l: float = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; var d := maxf(l, 1e-4)
	return [minf(1.6, c[0] / d), minf(1.6, c[1] / d), minf(1.6, c[2] / d)]

static func _sm(u: float) -> float:
	u = clampf(u, 0.0, 1.0); return u * u * (3.0 - 2.0 * u)
static func _tint_of(name: String) -> Array:   # colorscript.js csTintVec (sRGB, luma-normalised)
	var h: String = {"paper": "efe2c8", "plaster": "f0d9b5", "dusk": "b9aecb", "none": "ffffff"}[name]
	var c := [h.substr(0, 2).hex_to_int() / 255.0, h.substr(2, 2).hex_to_int() / 255.0, h.substr(4, 2).hex_to_int() / 255.0]
	var l: float = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; return [c[0] / l, c[1] / l, c[2] / l]
## core/colorscript.js csAt(t) (default variant) for the second half (t >= 86.385)
static func _cs_at(t: float) -> Dictionary:
	var o := {"on": true, "sat3d": 0.30, "tint": _tint_of("plaster"), "tintAmt": 0.75, "keepAmt": 1.0, "protL": 2.0, "protSat": 0.0}
	if t >= 107.15 and t < 110.41: o["protSat"] = 0.42; return o
	if t < 119.02: return o
	if t < 123.354:
		var u: float = _sm((t - 119.02) / (119.6 - 119.02)); o["sat3d"] = lerpf(0.30, 1.15, u); o["tintAmt"] = lerpf(0.75, 0.0, u); return o
	if t < 139.395:
		var u: float = _sm((t - 123.354) / (125.769 - 123.354)); o["sat3d"] = lerpf(1.15, 0.14, u); o["tint"] = _tint_of("dusk"); o["tintAmt"] = lerpf(0.0, 0.6, u)
		o["protSat"] = 0.62 if t >= 129.34 else 0.0; return o
	o["on"] = false; o["sat3d"] = 1.0; o["tintAmt"] = 0.0; return o

static var _r5_cache = null
## r5 column-cull uniforms (world data from the r5cols.js registry): ctx.r5 or the drop oracle's tracks.json glob[0].r5 (the A1 / A1F
## selection keep: [] = every registered column culled)
static func _r5(ctx: Dictionary) -> Dictionary:
	if ctx.has("r5"): return ctx["r5"]
	if _r5_cache == null:
		var d = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path(DROP_ORACLE_TRACKS).simplify_path()))
		_r5_cache = d["glob"][0]["r5"] if d else {"n": 0, "a": [], "h": []}
	return _r5_cache

## act3.drop shot A1 (drop_r5.js cameraA5, 86.385 <= t < CUT_FIX 86.833): the shot's look inputs from its camera position / target.
## holdClock(t) = t before the FIXTURES! stop (87.26). Returns the `shot` dict glob() takes.
const STELE := [830.0, -56.0]
static func shot_a1(t: float, pos: Array, target: Array) -> Dictionary:
	var c := t; var rack := LG._ss(86.6, 86.9, c); var stele := [STELE[0], 18.0, STELE[1]]
	var fd := LG._dist(pos, stele) * (1.0 - rack) + 240.0 * rack
	return {"target": target, "focus": stele if rack < 0.5 else [780.0, 4.0, 120.0], "look": {"rays": 0.3, "dofAmount": 0.22}, "r5": {"columns": {"keep": []}, "dof": 0.1, "focus": fd, "beam": 0.0}, "shadowExtent": 650.0}
