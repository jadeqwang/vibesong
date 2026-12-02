extends "res://addons/playthru/behaviour/behaviour.gd"
## k08b GROUND layer behaviour (engine/src/scenes/act3/world/k08b.js post() for the ground; objects from k8ground_w.gd):
##  * t < 86.385 (k8On false): every k8g_* chunk hidden (the engine hides the whole k08b_ground root).
##  * t >= 86.385: chunk show/hide by camera distance = scatter().update(cam), a pure function of the camera position:
##      d = hypot(cx - cam.x, cz - cam.z) - chunk * 0.72; dd = hypot(max(0, d), |cam.y| * 0.5)
##      visible = dd < far and (near <= 0 or dd >= near - chunk)
##    the camera is S.cam (engine world units), so a camera module must run BEFORE this one in act3_bhv.gd MODULES.
##    No S.cam -> chunks left unset (native_main falls back to the oracle tracks / the build-time visibility).
##  * t >= 86.385: the prototype mesa-A blades (native 'mesa_grass') hidden: "replaced by the voxel tufts".
##  * t >= 86.385: copyLP mirror: the paint-coverage uniforms of mesa_grass / mesaB_tops / meadow (when another module drives
##    them this frame) are copied to the mesaA / mesaB / meadow + meadowFlower chunk materials (k8grow coverage).
## The sunbeam cone (beamAt) is not ported yet (no beam object; off in A1/A1F).
const T_ON := 86.385
const LP_KEYS := ["uLS", "uLSW", "uLY", "uLAll", "uCapA", "uCapB"]
const MIRROR := {"mesaA": "mesa_grass", "mesaB": "mesaB_tops", "meadow": "meadow", "meadowFlower": "meadow"}

var chunks := []   # [id, cx, cz, chunk, near, far, k8mat]

func setup(c: Dictionary) -> void:
	super.setup(c)
	chunks.clear()
	for id in c["objs"]:
		if not str(id).begins_with("k8g_"): continue
		var o: Dictionary = c["objs"][id]
		var k = o.get("k8", null)
		if k == null: continue
		chunks.append([str(id), float(k["cx"]), float(k["cz"]), float(k["chunk"]), float(k["near"]), float(k["far"]), str(o.get("mat", {}).get("k8mat", ""))])

## (setup reads ctx.objs[id].k8: act3_bhv.make_ctx passes the k8ground_w.gd chunk record through)
static func chunk_visible(cam_p: Array, cx: float, cz: float, chunk: float, near: float, far: float) -> bool:
	var d := hypot(cx - float(cam_p[0]), cz - float(cam_p[2])) - chunk * 0.72
	var dd := hypot(maxf(0.0, d), absf(float(cam_p[1])) * 0.5)
	return dd < far and (near <= 0.0 or dd >= near - chunk)

static func hypot(a: float, b: float) -> float:
	a = absf(a); b = absf(b); var m := maxf(a, b)
	if m == 0.0: return 0.0
	var n0 := a / m; var n1 := b / m
	return sqrt(n0 * n0 + n1 * n1) * m

func update(t: float, S) -> void:
	if t < T_ON:
		for c in chunks: S.set_visible(c[0], false)
		return
	S.set_visible("mesa_grass", false)
	var lp := {}
	for m in MIRROR:
		var src: String = MIRROR[m]
		if S.objs.has(src) and S.objs[src].has("mat"):
			var d := {}
			for k in LP_KEYS:
				if S.objs[src]["mat"].has(k): d[k] = S.objs[src]["mat"][k]
			if not d.is_empty(): lp[m] = d
	var has_cam: bool = not S.cam.is_empty() and S.cam.has("p")
	for c in chunks:
		if has_cam: S.set_visible(c[0], chunk_visible(S.cam["p"], c[1], c[2], c[3], c[4], c[5]))
		if lp.has(c[6]): S.set_mat(c[0], lp[c[6]])

func covers() -> Array:
	var out := ["mesa_grass"]
	for c in chunks: out.append(c[0])
	return out
