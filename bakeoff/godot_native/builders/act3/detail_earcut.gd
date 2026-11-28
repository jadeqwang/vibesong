extends RefCounted
## Faithful port of three.js r170 Earcut (mapbox earcut v2.2.4, engine/node_modules/three/src/extras/Earcut.js) +
## ShapeUtils.triangulateShape + an ExtrudeGeometry (no bevel) that triangulates its caps with it, so extruded shapes with
## holes (arcade bays, the triumphal arch) get the SAME cap triangles (count and layout) as the engine.
## Generic: candidate for the playthru addon (PlaythruShape.extrude could call triangulate_shape instead of Godot's ear clipping).
##   var g = Earcut.extrude([shape], {depth = 16, curveSegments = 14})   # shape: PlaythruShape (move_to/line_to/absarc/holes)

const Shape = preload("res://addons/playthru/world/shape.gd")
const Geo = preload("res://addons/playthru/world/geo.gd")

class EN:
	var i: int
	var x: float
	var y: float
	var prev = null
	var next = null
	var z: int = 0
	var prevZ = null
	var nextZ = null
	var steiner := false
	func _init(i_: int, x_: float, y_: float) -> void:
		i = i_; x = x_; y = y_

## data: flat [x0, y0, x1, y1, ...]; hole_indices: vertex index where each hole starts -> triangle vertex indices
static func triangulate(data: PackedFloat64Array, hole_indices: Array) -> PackedInt32Array:
	var dim := 2
	var has_holes := hole_indices.size() > 0
	var outer_len: int = hole_indices[0] * dim if has_holes else data.size()
	var outer = _linked_list(data, 0, outer_len, dim, true)
	var triangles := PackedInt32Array()
	if outer == null or outer.next == outer.prev: return triangles
	var min_x := 0.0; var min_y := 0.0; var inv_size := 0.0
	if has_holes: outer = _eliminate_holes(data, hole_indices, outer, dim)
	if data.size() > 80 * dim:
		min_x = data[0]; var max_x := data[0]; min_y = data[1]; var max_y := data[1]
		var i := dim
		while i < outer_len:
			var x := data[i]; var y := data[i + 1]
			if x < min_x: min_x = x
			if y < min_y: min_y = y
			if x > max_x: max_x = x
			if y > max_y: max_y = y
			i += dim
		inv_size = maxf(max_x - min_x, max_y - min_y)
		inv_size = 32767.0 / inv_size if inv_size != 0.0 else 0.0
	_earcut_linked(outer, triangles, dim, min_x, min_y, inv_size, 0)
	return triangles

static func _linked_list(data: PackedFloat64Array, start: int, end: int, dim: int, clockwise: bool):
	var last = null
	if clockwise == (_signed_area(data, start, end, dim) > 0):
		var i := start
		while i < end:
			last = _insert_node(i, data[i], data[i + 1], last); i += dim
	else:
		var i := end - dim
		while i >= start:
			last = _insert_node(i, data[i], data[i + 1], last); i -= dim
	if last != null and _equals(last, last.next):
		_remove_node(last); last = last.next
	return last

static func _filter_points(start, end = null):
	if start == null: return start
	if end == null: end = start
	var p = start
	var again := false
	while true:
		again = false
		if not p.steiner and (_equals(p, p.next) or _area(p.prev, p, p.next) == 0):
			_remove_node(p)
			p = p.prev; end = p
			if p == p.next: break
			again = true
		else:
			p = p.next
		if not (again or p != end): break
	return end

static func _earcut_linked(ear, triangles: PackedInt32Array, dim: int, min_x: float, min_y: float, inv_size: float, pass_: int) -> void:
	if ear == null: return
	if pass_ == 0 and inv_size != 0.0: _index_curve(ear, min_x, min_y, inv_size)
	var stop = ear
	while ear.prev != ear.next:
		var prev = ear.prev; var next = ear.next
		if (_is_ear_hashed(ear, min_x, min_y, inv_size) if inv_size != 0.0 else _is_ear(ear)):
			triangles.append(prev.i / dim); triangles.append(ear.i / dim); triangles.append(next.i / dim)
			_remove_node(ear)
			ear = next.next; stop = next.next
			continue
		ear = next
		if ear == stop:
			if pass_ == 0:
				_earcut_linked(_filter_points(ear), triangles, dim, min_x, min_y, inv_size, 1)
			elif pass_ == 1:
				ear = _cure_local_intersections(_filter_points(ear), triangles, dim)
				_earcut_linked(ear, triangles, dim, min_x, min_y, inv_size, 2)
			elif pass_ == 2:
				_split_earcut(ear, triangles, dim, min_x, min_y, inv_size)
			break

static func _is_ear(ear) -> bool:
	var a = ear.prev; var b = ear; var c = ear.next
	if _area(a, b, c) >= 0: return false
	var ax: float = a.x; var bx: float = b.x; var cx: float = c.x; var ay: float = a.y; var by: float = b.y; var cy: float = c.y
	var x0 := (ax if ax < cx else cx) if ax < bx else (bx if bx < cx else cx)
	var y0 := (ay if ay < cy else cy) if ay < by else (by if by < cy else cy)
	var x1 := (ax if ax > cx else cx) if ax > bx else (bx if bx > cx else cx)
	var y1 := (ay if ay > cy else cy) if ay > by else (by if by > cy else cy)
	var p = c.next
	while p != a:
		if p.x >= x0 and p.x <= x1 and p.y >= y0 and p.y <= y1 and _point_in_triangle(ax, ay, bx, by, cx, cy, p.x, p.y) and _area(p.prev, p, p.next) >= 0: return false
		p = p.next
	return true

static func _is_ear_hashed(ear, min_x: float, min_y: float, inv_size: float) -> bool:
	var a = ear.prev; var b = ear; var c = ear.next
	if _area(a, b, c) >= 0: return false
	var ax: float = a.x; var bx: float = b.x; var cx: float = c.x; var ay: float = a.y; var by: float = b.y; var cy: float = c.y
	var x0 := (ax if ax < cx else cx) if ax < bx else (bx if bx < cx else cx)
	var y0 := (ay if ay < cy else cy) if ay < by else (by if by < cy else cy)
	var x1 := (ax if ax > cx else cx) if ax > bx else (bx if bx > cx else cx)
	var y1 := (ay if ay > cy else cy) if ay > by else (by if by > cy else cy)
	var min_z := _z_order(x0, y0, min_x, min_y, inv_size); var max_z := _z_order(x1, y1, min_x, min_y, inv_size)
	var p = ear.prevZ; var n = ear.nextZ
	while p != null and p.z >= min_z and n != null and n.z <= max_z:
		if p.x >= x0 and p.x <= x1 and p.y >= y0 and p.y <= y1 and p != a and p != c and _point_in_triangle(ax, ay, bx, by, cx, cy, p.x, p.y) and _area(p.prev, p, p.next) >= 0: return false
		p = p.prevZ
		if n.x >= x0 and n.x <= x1 and n.y >= y0 and n.y <= y1 and n != a and n != c and _point_in_triangle(ax, ay, bx, by, cx, cy, n.x, n.y) and _area(n.prev, n, n.next) >= 0: return false
		n = n.nextZ
	while p != null and p.z >= min_z:
		if p.x >= x0 and p.x <= x1 and p.y >= y0 and p.y <= y1 and p != a and p != c and _point_in_triangle(ax, ay, bx, by, cx, cy, p.x, p.y) and _area(p.prev, p, p.next) >= 0: return false
		p = p.prevZ
	while n != null and n.z <= max_z:
		if n.x >= x0 and n.x <= x1 and n.y >= y0 and n.y <= y1 and n != a and n != c and _point_in_triangle(ax, ay, bx, by, cx, cy, n.x, n.y) and _area(n.prev, n, n.next) >= 0: return false
		n = n.nextZ
	return true

static func _cure_local_intersections(start, triangles: PackedInt32Array, dim: int):
	var p = start
	while true:
		var a = p.prev; var b = p.next.next
		if not _equals(a, b) and _intersects(a, p, p.next, b) and _locally_inside(a, b) and _locally_inside(b, a):
			triangles.append(a.i / dim); triangles.append(p.i / dim); triangles.append(b.i / dim)
			_remove_node(p); _remove_node(p.next)
			p = b; start = b
		p = p.next
		if p == start: break
	return _filter_points(p)

static func _split_earcut(start, triangles: PackedInt32Array, dim: int, min_x: float, min_y: float, inv_size: float) -> void:
	var a = start
	while true:
		var b = a.next.next
		while b != a.prev:
			if a.i != b.i and _is_valid_diagonal(a, b):
				var c = _split_polygon(a, b)
				a = _filter_points(a, a.next); c = _filter_points(c, c.next)
				_earcut_linked(a, triangles, dim, min_x, min_y, inv_size, 0)
				_earcut_linked(c, triangles, dim, min_x, min_y, inv_size, 0)
				return
			b = b.next
		a = a.next
		if a == start: break

static func _eliminate_holes(data: PackedFloat64Array, hole_indices: Array, outer, dim: int):
	var queue := []
	var n := hole_indices.size()
	for i in n:
		var start: int = hole_indices[i] * dim
		var end: int = hole_indices[i + 1] * dim if i < n - 1 else data.size()
		var list = _linked_list(data, start, end, dim, false)
		if list == list.next: list.steiner = true
		queue.append(_get_leftmost(list))
	# Array.prototype.sort(compareX) is stable (TimSort) in V8: insertion sort keeps equal keys in order
	for i in range(1, queue.size()):
		var e = queue[i]; var j := i - 1
		while j >= 0 and queue[j].x - e.x > 0:
			queue[j + 1] = queue[j]; j -= 1
		queue[j + 1] = e
	for i in queue.size(): outer = _eliminate_hole(queue[i], outer)
	return outer

static func _eliminate_hole(hole, outer):
	var bridge = _find_hole_bridge(hole, outer)
	if bridge == null: return outer
	var bridge_reverse = _split_polygon(bridge, hole)
	_filter_points(bridge_reverse, bridge_reverse.next)
	return _filter_points(bridge, bridge.next)

static func _find_hole_bridge(hole, outer):
	var p = outer; var qx := -INF; var m = null
	var hx: float = hole.x; var hy: float = hole.y
	while true:
		if hy <= p.y and hy >= p.next.y and p.next.y != p.y:
			var x: float = p.x + (hy - p.y) * (p.next.x - p.x) / (p.next.y - p.y)
			if x <= hx and x > qx:
				qx = x
				m = p if p.x < p.next.x else p.next
				if x == hx: return m
		p = p.next
		if p == outer: break
	if m == null: return null
	var stop = m; var mx: float = m.x; var my: float = m.y
	var tan_min := INF
	p = m
	while true:
		if hx >= p.x and p.x >= mx and hx != p.x and _point_in_triangle(hx if hy < my else qx, hy, mx, my, qx if hy < my else hx, hy, p.x, p.y):
			var tan: float = absf(hy - p.y) / (hx - p.x)
			if _locally_inside(p, hole) and (tan < tan_min or (tan == tan_min and (p.x > m.x or (p.x == m.x and _sector_contains_sector(m, p))))):
				m = p; tan_min = tan
		p = p.next
		if p == stop: break
	return m

static func _sector_contains_sector(m, p) -> bool:
	return _area(m.prev, m, p.prev) < 0 and _area(p.next, m, m.next) < 0

static func _index_curve(start, min_x: float, min_y: float, inv_size: float) -> void:
	var p = start
	while true:
		if p.z == 0: p.z = _z_order(p.x, p.y, min_x, min_y, inv_size)
		p.prevZ = p.prev; p.nextZ = p.next; p = p.next
		if p == start: break
	p.prevZ.nextZ = null; p.prevZ = null
	_sort_linked(p)

static func _sort_linked(list):
	var in_size := 1
	while true:
		var p = list; list = null; var tail = null; var num_merges := 0
		while p != null:
			num_merges += 1
			var q = p; var p_size := 0
			for i in in_size:
				p_size += 1; q = q.nextZ
				if q == null: break
			var q_size := in_size
			while p_size > 0 or (q_size > 0 and q != null):
				var e
				if p_size != 0 and (q_size == 0 or q == null or p.z <= q.z):
					e = p; p = p.nextZ; p_size -= 1
				else:
					e = q; q = q.nextZ; q_size -= 1
				if tail != null: tail.nextZ = e
				else: list = e
				e.prevZ = tail; tail = e
			p = q
		tail.nextZ = null
		in_size *= 2
		if num_merges <= 1: break
	return list

static func _to_i32(v: float) -> int:
	var t := int(v)
	return ((t & 0xFFFFFFFF) ^ 0x80000000) - 0x80000000

static func _z_order(x0: float, y0: float, min_x: float, min_y: float, inv_size: float) -> int:
	var x := _to_i32((x0 - min_x) * inv_size); var y := _to_i32((y0 - min_y) * inv_size)
	x = (x | (x << 8)) & 0x00FF00FF; x = (x | (x << 4)) & 0x0F0F0F0F; x = (x | (x << 2)) & 0x33333333; x = (x | (x << 1)) & 0x55555555
	y = (y | (y << 8)) & 0x00FF00FF; y = (y | (y << 4)) & 0x0F0F0F0F; y = (y | (y << 2)) & 0x33333333; y = (y | (y << 1)) & 0x55555555
	return x | (y << 1)

static func _get_leftmost(start):
	var p = start; var leftmost = start
	while true:
		if p.x < leftmost.x or (p.x == leftmost.x and p.y < leftmost.y): leftmost = p
		p = p.next
		if p == start: break
	return leftmost

static func _point_in_triangle(ax: float, ay: float, bx: float, by: float, cx: float, cy: float, px: float, py: float) -> bool:
	return (cx - px) * (ay - py) >= (ax - px) * (cy - py) and (ax - px) * (by - py) >= (bx - px) * (ay - py) and (bx - px) * (cy - py) >= (cx - px) * (by - py)

static func _is_valid_diagonal(a, b) -> bool:
	return a.next.i != b.i and a.prev.i != b.i and not _intersects_polygon(a, b) and \
		((_locally_inside(a, b) and _locally_inside(b, a) and _middle_inside(a, b) and (_area(a.prev, a, b.prev) != 0 or _area(a, b.prev, b) != 0)) or \
		(_equals(a, b) and _area(a.prev, a, a.next) > 0 and _area(b.prev, b, b.next) > 0))

static func _area(p, q, r) -> float:
	return (q.y - p.y) * (r.x - q.x) - (q.x - p.x) * (r.y - q.y)

static func _equals(p1, p2) -> bool:
	return p1.x == p2.x and p1.y == p2.y

static func _intersects(p1, q1, p2, q2) -> bool:
	var o1 := _sign(_area(p1, q1, p2)); var o2 := _sign(_area(p1, q1, q2)); var o3 := _sign(_area(p2, q2, p1)); var o4 := _sign(_area(p2, q2, q1))
	if o1 != o2 and o3 != o4: return true
	if o1 == 0 and _on_segment(p1, p2, q1): return true
	if o2 == 0 and _on_segment(p1, q2, q1): return true
	if o3 == 0 and _on_segment(p2, p1, q2): return true
	if o4 == 0 and _on_segment(p2, q1, q2): return true
	return false

static func _on_segment(p, q, r) -> bool:
	return q.x <= maxf(p.x, r.x) and q.x >= minf(p.x, r.x) and q.y <= maxf(p.y, r.y) and q.y >= minf(p.y, r.y)

static func _sign(n: float) -> int:
	return 1 if n > 0 else (-1 if n < 0 else 0)

static func _intersects_polygon(a, b) -> bool:
	var p = a
	while true:
		if p.i != a.i and p.next.i != a.i and p.i != b.i and p.next.i != b.i and _intersects(p, p.next, a, b): return true
		p = p.next
		if p == a: break
	return false

static func _locally_inside(a, b) -> bool:
	if _area(a.prev, a, a.next) < 0: return _area(a, b, a.next) >= 0 and _area(a, a.prev, b) >= 0
	return _area(a, b, a.prev) < 0 or _area(a, a.next, b) < 0

static func _middle_inside(a, b) -> bool:
	var p = a; var inside := false
	var px: float = (a.x + b.x) / 2.0; var py: float = (a.y + b.y) / 2.0
	while true:
		if ((p.y > py) != (p.next.y > py)) and p.next.y != p.y and (px < (p.next.x - p.x) * (py - p.y) / (p.next.y - p.y) + p.x): inside = not inside
		p = p.next
		if p == a: break
	return inside

static func _split_polygon(a, b):
	var a2 := EN.new(a.i, a.x, a.y); var b2 := EN.new(b.i, b.x, b.y)
	var an = a.next; var bp = b.prev
	a.next = b; b.prev = a
	a2.next = an; an.prev = a2
	b2.next = a2; a2.prev = b2
	bp.next = b2; b2.prev = bp
	return b2

static func _insert_node(i: int, x: float, y: float, last):
	var p := EN.new(i, x, y)
	if last == null:
		p.prev = p; p.next = p
	else:
		p.next = last.next; p.prev = last
		last.next.prev = p; last.next = p
	return p

static func _remove_node(p) -> void:
	p.next.prev = p.prev; p.prev.next = p.next
	if p.prevZ != null: p.prevZ.nextZ = p.nextZ
	if p.nextZ != null: p.nextZ.prevZ = p.prevZ

static func _signed_area(data: PackedFloat64Array, start: int, end: int, dim: int) -> float:
	var s := 0.0; var j := end - dim; var i := start
	while i < end:
		s += (data[j] - data[i]) * (data[i + 1] + data[j + 1]); j = i; i += dim
	return s

# ------------------------------------------------------------------ ShapeUtils + ExtrudeGeometry (no bevel)
static func _remove_dup_end(pts: Array) -> void:
	var l := pts.size()
	if l > 2 and pts[l - 1][0] == pts[0][0] and pts[l - 1][1] == pts[0][1]: pts.pop_back()

## ShapeUtils.triangulateShape -> faces (Array of [a, b, c]); removes duplicated end points in place like three.js
static func triangulate_shape(contour: Array, holes: Array) -> Array:
	var verts := PackedFloat64Array(); var hole_idx := []
	_remove_dup_end(contour)
	for p in contour: verts.append(p[0]); verts.append(p[1])
	var hi := contour.size()
	for h in holes: _remove_dup_end(h)
	for h in holes:
		hole_idx.append(hi); hi += h.size()
		for p in h: verts.append(p[0]); verts.append(p[1])
	var tri := triangulate(verts, hole_idx)
	var faces := []
	for t in range(0, tri.size(), 3): faces.append([tri[t], tri[t + 1], tri[t + 2]])
	return faces

## ExtrudeGeometry(shapes, {depth, steps = 1, curveSegments = 12}), bevelEnabled false; same vertex order as three.js
static func extrude(shapes: Array, opts: Dictionary) -> Geo:
	var g := Geo.new(); g.indexed = false
	var depth: float = opts.get("depth", 1.0); var steps: int = opts.get("steps", 1); var cs: int = opts.get("curveSegments", 12)
	for shape in shapes:
		var verts: Array = shape.get_points(cs)
		var hl := []
		for h in shape.holes: hl.append(h.get_points(cs))
		var reverse := not (Shape._area(verts) < 0)
		if reverse:
			verts.reverse()
			for k in hl.size():
				if Shape._area(hl[k]) < 0: hl[k].reverse()
		var faces := triangulate_shape(verts, hl)
		var contour := verts; var allv := verts.duplicate()
		for h in hl: allv.append_array(h)
		var vlen := allv.size()
		var P := PackedFloat64Array()
		for s in steps + 1:
			for v in allv: P.append(v[0]); P.append(v[1]); P.append(depth / steps * s)
		var f3 := func(a: int, b: int, c: int) -> void:
			for i in [a, b, c]: g.pos.append(P[i * 3]); g.pos.append(P[i * 3 + 1]); g.pos.append(P[i * 3 + 2])
		for f in faces: f3.call(f[2], f[1], f[0])
		for f in faces: f3.call(f[0] + vlen * steps, f[1] + vlen * steps, f[2] + vlen * steps)
		var lo := 0
		for ring in [contour] + hl:
			var i: int = ring.size()
			while true:
				i -= 1
				if i < 0: break
				var j := i; var k := i - 1
				if k < 0: k = ring.size() - 1
				for s in steps:
					var a := lo + j + vlen * s; var b := lo + k + vlen * s; var c := lo + k + vlen * (s + 1); var d := lo + j + vlen * (s + 1)
					f3.call(a, b, d); f3.call(b, c, d)
			lo += ring.size()
	g.compute_vertex_normals()
	return g
