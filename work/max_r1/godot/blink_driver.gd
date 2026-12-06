extends RefCounted
# Reusable in-between (corrective) shape-key driver for game-style characters (r8b, 2026-12-05).
# A base key K (e.g. "u_eye-left-closure") may come with in-between keys "K_qNN" (NN = knot in percent: K_q25, K_q50, K_q75, K_q90 ...).
# Animate only K; call BlinkDriver.drive(mesh_instance) after setting it (every frame you change K) and each K_qNN gets the
# piecewise-linear hat weight that is 1 at NN/100 and 0 at the neighbouring knots (0 and 1 are implicit knots).
# Meshes without q keys are untouched. Usage: const BlinkDriver = preload("res://blink_driver.gd"); BlinkDriver.drive(mi)
static func groups(mi: MeshInstance3D) -> Dictionary:
	# base shape index -> [[knot, shape index], ...] sorted by knot
	var out := {}
	if mi.mesh == null: return out
	for i in mi.mesh.get_blend_shape_count():
		var nm := str(mi.mesh.get_blend_shape_name(i))
		var p := nm.rfind("_q")
		if p < 1: continue
		var t := nm.substr(p + 2)
		if not t.is_valid_float(): continue
		var bi := mi.find_blend_shape_by_name(StringName(nm.substr(0, p)))
		if bi < 0: continue
		if not out.has(bi): out[bi] = []
		out[bi].append([t.to_float() / 100.0, i])
	for bi in out: out[bi].sort_custom(func(a, b): return a[0] < b[0])
	return out

static func hat(w: float, lo: float, t: float, hi: float) -> float:
	if w <= lo or w >= hi: return 0.0
	if w <= t: return (w - lo) / maxf(t - lo, 1e-6)
	return (hi - w) / maxf(hi - t, 1e-6)

static func drive(mi: MeshInstance3D, g: Dictionary = {}) -> void:
	if g.is_empty(): g = groups(mi)
	for bi in g:
		var w: float = mi.get_blend_shape_value(bi)
		var ks: Array = g[bi]
		for j in ks.size():
			var lo: float = 0.0 if j == 0 else ks[j - 1][0]
			var hi: float = 1.0 if j == ks.size() - 1 else ks[j + 1][0]
			mi.set_blend_shape_value(ks[j][1], hat(w, lo, ks[j][0], hi))
