extends RefCounted
## Port of engine/src/hanzi.js (loadHanzi + voxelizeHanzi): Make Me a Hanzi stroke outlines -> voxel grid with stroke index,
## median arc-length param and distance-to-silhouette per voxel. Same flattening / point-in-polygon / chamfer passes as the JS.
## Glyph data: builders/act3/props_hanzi.json (raw engine/data/graphics.txt lines, extracted by tools/props_hanzi.py).
## Candidate for the generic playthru addon (with the data file).
##   var vx := PropsHanzi.voxelize(PropsHanzi.load_hanzi("出"), 96)   # {cells, cellSize, voxels: [{gx, gy, stroke, param, edge}], strokeCount, bounds}

const DATA := "res://builders/act3/props_hanzi.json"
static var _db = null
static var _re: RegEx = null

static func load_hanzi(ch: String) -> Dictionary:
	if _db == null: _db = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	assert(_db.has(ch), "hanzi not found: " + ch)
	return JSON.parse_string(_db[ch])

## flattenPath(d, seg = 8)
static func flatten_path(d: String, seg: int = 8) -> Array:
	if _re == null:
		_re = RegEx.new(); _re.compile("(?i)[MLQCZ]|-?\\d*\\.?\\d+(?:e-?\\d+)?")
	var toks := []
	for m in _re.search_all(d): toks.append(m.get_string())
	var pts := []; var i := 0; var cx := 0.0; var cy := 0.0; var cmd := ""
	var is_cmd := func(t: String) -> bool: return t.length() == 1 and "MLQCZmlqcz".contains(t)
	while i < toks.size():
		if is_cmd.call(toks[i]): cmd = toks[i].to_upper(); i += 1
		if cmd == "M" or cmd == "L":
			cx = float(toks[i]); cy = float(toks[i + 1]); i += 2; pts.append([cx, cy])
		elif cmd == "Q":
			var x1 := float(toks[i]); var y1 := float(toks[i + 1]); var x2 := float(toks[i + 2]); var y2 := float(toks[i + 3]); i += 4
			for s in range(1, seg + 1):
				var t := float(s) / seg; var u := 1.0 - t
				pts.append([u * u * cx + 2.0 * u * t * x1 + t * t * x2, u * u * cy + 2.0 * u * t * y1 + t * t * y2])
			cx = x2; cy = y2
		elif cmd == "C":
			var x1 := float(toks[i]); var y1 := float(toks[i + 1]); var x2 := float(toks[i + 2]); var y2 := float(toks[i + 3]); var x3 := float(toks[i + 4]); var y3 := float(toks[i + 5]); i += 6
			for s in range(1, seg + 1):
				var t := float(s) / seg; var u := 1.0 - t
				pts.append([u * u * u * cx + 3.0 * u * u * t * x1 + 3.0 * u * t * t * x2 + t * t * t * x3, u * u * u * cy + 3.0 * u * u * t * y1 + 3.0 * u * t * t * y2 + t * t * t * y3])
			cx = x3; cy = y3
		elif cmd == "Z": pass
		else: i += 1
	return pts

static func _pip(x: float, y: float, xs: PackedFloat64Array, ys: PackedFloat64Array) -> bool:
	var inside := false; var n := xs.size(); var j := n - 1
	for i in n:
		var yi := ys[i]; var yj := ys[j]
		if (yi > y) != (yj > y):
			var xi := xs[i]; var xj := xs[j]
			if x < (xj - xi) * (y - yi) / (yj - yi) + xi: inside = not inside
		j = i
	return inside

## JS Math.hypot (V8: scaled, compensated sum) for 2 args
static func hypot(a: float, b: float) -> float:
	a = absf(a); b = absf(b)
	var mx := maxf(a, b)
	if mx == 0.0: return 0.0
	var sum := 0.0; var comp := 0.0
	for v in [a, b]:
		var r: float = v / mx; var s := r * r - comp; var p := sum + s
		comp = (p - sum) - s; sum = p
	return sqrt(sum) * mx

static func median_param(x: float, y: float, med: Array) -> float:
	var total := 0.0; var lens := []
	for i in range(1, med.size()):
		var l := hypot(float(med[i][0]) - float(med[i - 1][0]), float(med[i][1]) - float(med[i - 1][1])); lens.append(l); total += l
	var best := INF; var best_s := 0.0; var acc := 0.0
	for i in range(1, med.size()):
		var ax := float(med[i - 1][0]); var ay := float(med[i - 1][1]); var bx := float(med[i][0]); var by := float(med[i][1])
		var dx := bx - ax; var dy := by - ay; var L2 := dx * dx + dy * dy
		if L2 == 0.0: L2 = 1.0
		var t := ((x - ax) * dx + (y - ay) * dy) / L2; t = maxf(0.0, minf(1.0, t))
		var px := ax + dx * t; var py := ay + dy * t; var dd := (x - px) * (x - px) + (y - py) * (y - py)
		if dd < best: best = dd; best_s = acc + t * lens[i - 1]
		acc += lens[i - 1]
	return best_s / total if total > 0 else 0.0

static func voxelize(data: Dictionary, cells: int = 128) -> Dictionary:
	var cs := 1024.0 / cells
	var polys := []   # [xs, ys, minx, maxx, miny, maxy]
	for d in data["strokes"]:
		var p := flatten_path(d); var xs := PackedFloat64Array(); var ys := PackedFloat64Array()
		for q in p: xs.append(q[0]); ys.append(q[1])
		var bb := [INF, -INF, INF, -INF]
		for q in p: bb[0] = minf(bb[0], q[0]); bb[1] = maxf(bb[1], q[0]); bb[2] = minf(bb[2], q[1]); bb[3] = maxf(bb[3], q[1])
		polys.append([xs, ys, bb[0], bb[1], bb[2], bb[3]])
	var voxels := []; var minx := 1e9; var miny := 1e9; var maxx := -1e9; var maxy := -1e9
	for gy in cells:
		for gx in cells:
			var x := (gx + 0.5) * cs; var y := -124.0 + (gy + 0.5) * cs
			for s in polys.size():
				var P: Array = polys[s]
				# bbox reject: a point outside the outline's bbox has an even crossing count (identical result)
				if x < P[2] or x > P[3] or y < P[4] or y > P[5]: continue
				if _pip(x, y, P[0], P[1]):
					voxels.append({"gx": gx, "gy": gy, "stroke": s, "param": median_param(x, y, data["medians"][s])})
					minx = minf(minx, gx); maxx = maxf(maxx, gx); miny = minf(miny, gy); maxy = maxf(maxy, gy)
					break
	var occ := PackedByteArray(); occ.resize(cells * cells); occ.fill(0)
	for v in voxels: occ[v.gy * cells + v.gx] = 1
	var D := PackedFloat32Array(); D.resize(cells * cells)
	for i in D.size(): D[i] = 1e6 if occ[i] else 0.0
	for gy in cells:
		for gx in cells:
			var i := gy * cells + gx
			if D[i] == 0.0: continue
			D[i] = minf(D[i], minf((D[i - 1] if gx else 0.0) + 1.0, (D[i - cells] if gy else 0.0) + 1.0))
	for gy in range(cells - 1, -1, -1):
		for gx in range(cells - 1, -1, -1):
			var i := gy * cells + gx
			if D[i] == 0.0: continue
			D[i] = minf(D[i], minf((D[i + 1] if gx < cells - 1 else 0.0) + 1.0, (D[i + cells] if gy < cells - 1 else 0.0) + 1.0))
	for v in voxels: v["edge"] = D[v.gy * cells + v.gx]
	return {"cells": cells, "cellSize": cs, "voxels": voxels, "strokeCount": polys.size(), "bounds": {"minx": int(minx), "miny": int(miny), "maxx": int(maxx), "maxy": int(maxy)}}
