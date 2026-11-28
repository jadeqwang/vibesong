extends RefCounted
## Port of engine/src/world.js (the prototype TALOS world, built in PROTO coordinates; act3 mirrors it with scale.x = -1).
## Same RNG order / formulas as the JS, so vertices and colours match the engine bit for bit (float32 storage).

const R = preload("res://addons/playthru/world/rng.gd")
const Geo = preload("res://addons/playthru/world/geo.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const Mat = preload("res://builders/act3/mat.gd")

const CLIFF_Z := 24.0
const STRIP := {"x0": -4400.0, "x1": 700.0, "zBack": -24.0, "zFront": 24.0, "depth": 44.0}
const PLASTER := {"stone": 0xf4efe6, "clay": 0xcfc0a4, "meadow": 0xd9c9aa, "rock": 0xcbbb9f, "ink": 0x202020}

static func fbm(x: float, z: float, o: int, s: float) -> float: return R.fbm(x, z, o, s)
static func vn(x: float, y: float, s: float = 0.0) -> float: return R.vnoise(x, y, s)

static func terrain_height(x: float, z: float) -> float:
	if z > CLIFF_Z: return -1e9
	var h := -0.6 - 3.0 * fbm(x * 0.012, z * 0.012, 3, 7) * minf(1.0, (CLIFF_Z - z) / 60.0)
	var back := maxf(0.0, -z - 450.0)
	var ramp := minf(1.0, back / 500.0)
	h += pow(back / 900.0, 1.5) * 150.0 * (0.5 + 0.7 * fbm(x * 0.0016, z * 0.0016, 3, 9))
	h += ramp * (70.0 * pow(1.0 - absf(2.0 * fbm(x * 0.0035, z * 0.0035, 3, 2) - 1.0), 2.2) + 10.0 * (fbm(x * 0.008, z * 0.008, 2, 3) - 0.5))
	return h

static func strip_drop(x: float) -> float:
	var d := minf(x - STRIP.x0, STRIP.x1 - x)
	return 0.0 if d <= 0 else minf(1.0, d / 60.0)

static func cliff_top(x: float, z: float) -> float:
	var d := z - CLIFF_Z
	var h := -10.0 - d * 2.2 - 70.0 * fbm(x * 0.02, z * 0.03, 3, 4)
	var near := maxf(h, -8.0 - 28.0 * vn(x * 0.05, z * 0.05, 3))
	if d < 40: h = near
	var s := strip_drop(x)
	return minf(h, h * (1 - s) + minf(h, -50.0 - 20.0 * vn(x * 0.04, z * 0.04, 8)) * s) if s > 0 else h

## boxesToMesh: InstancedMesh of s-boxes at the given centres -> native "inst" object fields
static func boxes(list_xyz: PackedFloat64Array, list_col: PackedFloat32Array, s: float) -> Dictionary:
	var n := list_xyz.size() / 3
	var xf := PackedFloat32Array(); xf.resize(n * 16)
	for i in n:
		var o := i * 16
		xf[o] = 1.0; xf[o + 5] = 1.0; xf[o + 10] = 1.0; xf[o + 15] = 1.0
		xf[o + 12] = list_xyz[i * 3]; xf[o + 13] = list_xyz[i * 3 + 1]; xf[o + 14] = list_xyz[i * 3 + 2]
	return {"kind": "inst", "geo": Geo.box(s, s, s), "inst_xf": xf, "inst_col": list_col}

# ------------------------------------------------------------------ meadow
static func meadow(x0: float = -6000.0, x1: float = 2000.0, z0: float = -4200.0, z1: float = CLIFF_Z, nx: int = 640, nz: int = 420) -> Dictionary:
	var g := Geo.plane(x1 - x0, z1 - z0, nx, nz)
	g.rotate_x(-PI / 2.0); g.translate((x0 + x1) / 2.0, 0.0, (z0 + z1) / 2.0)
	var n := g.count(); var col := PackedFloat32Array(); col.resize(n * 3)
	var grassA := C3.hex("#5f8a30"); var grassB := C3.hex("#8a9c3c"); var dry := C3.hex("#b49a58"); var far := C3.hex("#7f8f4a"); var rockC := C3.hex("#9a8f80")
	for i in n:
		var x: float = g.pos[i * 3]; var z: float = minf(g.pos[i * 3 + 2], CLIFF_Z - 0.01)
		var h := terrain_height(x, z); g.pos[i * 3 + 1] = h
		var nn := fbm(x * 0.01, z * 0.01, 4, 21)
		var c := C3.lerp(C3.lerp(grassA, grassB, nn), dry, maxf(0.0, fbm(x * 0.003, z * 0.003, 3, 5) - 0.42) * 1.8)
		c = C3.lerp(c, far, minf(1.0, maxf(0.0, -z - 500.0) / 2000.0) * 0.5)
		var slope := absf(terrain_height(x + 6.0, z) - h) + absf(terrain_height(x, z + 6.0) - h)
		c = C3.lerp(c, rockC, minf(1.0, maxf(0.0, slope - 5.0) / 6.0))
		c = C3.mul(c, 0.85 + 0.25 * vn(x * 0.08, z * 0.08, 33))
		col[i * 3] = c[0]; col[i * 3 + 1] = c[1]; col[i * 3 + 2] = c[2]
	g.col = col
	g.compute_vertex_normals()
	var mat := Mat.std({"tri": {"tex": "grass", "scale": 0.035, "bump": 0.6, "roughVar": 0.25}, "vertexColors": true, "roughness": 0.95, "plaster": PLASTER.meadow})
	return {"kind": "mesh", "geo": g, "mat": mat, "cast": true, "recv": true}

# ------------------------------------------------------------------ tufts
static func tufts(count: int = 55000, x0: float = -1700.0, x1: float = 600.0, z0: float = -800.0, z1: float = CLIFF_Z - 1.0, seed: int = 17) -> Dictionary:
	var rnd := R.new(seed)
	var greens := [C3.hex("#6f9a36"), C3.hex("#86a744"), C3.hex("#9aaf4c"), C3.hex("#5d8530")]
	var flowers := [C3.hex("#f4f0e2"), C3.hex("#f2d04a"), C3.hex("#e98a5a"), C3.hex("#b9a3e0")]
	var P := PackedFloat64Array(); var Cc := PackedFloat32Array()
	for i in count:
		var x := x0 + rnd.next() * (x1 - x0); var z := z0 + pow(rnd.next(), 0.6) * (z1 - z0)
		if z > STRIP.zBack - 2: continue
		if fbm(x * 0.01, z * 0.01, 2, 3) < 0.36: continue
		var y := terrain_height(x, z); var fl := rnd.next() < 0.07
		var h := 2 if fl else 1 + int(floorf(rnd.next() * 2))
		for k in h:
			P.append(roundf_js(x) + 0.5); P.append(y + k + 0.5); P.append(roundf_js(z) + 0.5)
			var c: Array
			if fl and k == h - 1: c = flowers[int(floorf(rnd.next() * 4))]
			else:
				var gi := int(floorf(rnd.next() * 4)); c = C3.mul(greens[gi], 0.9 + 0.25 * rnd.next())
			Cc.append(c[0]); Cc.append(c[1]); Cc.append(c[2])
	var o := boxes(P, Cc, 1.0)
	o["mat"] = Mat.std({"roughness": 0.9, "plaster": PLASTER.meadow}); o["cast"] = false; o["recv"] = true
	return o

## JS Math.round (half up toward +inf)
static func roundf_js(x: float) -> float:
	return floorf(x + 0.5)

# ------------------------------------------------------------------ boulders
static func boulder_geo(r: float, seed: float, flat: float) -> Geo:
	var g := Geo.icosahedron(r, 3)
	for i in g.count():
		var vx: float = g.pos[i * 3]; var vy: float = g.pos[i * 3 + 1]; var vz: float = g.pos[i * 3 + 2]
		var l := sqrt(vx * vx + vy * vy + vz * vz); var kk := 1.0 / (l if l != 0.0 else 1.0)
		var nx := vx * kk; var ny := vy * kk; var nz := vz * kk
		var k := 0.7 + 0.5 * fbm(nx * 2.0 + seed, ny * 2.0 + nz * 1.3, 4, seed) + 0.12 * absf(sin(ny * 9.0 + seed))
		vx *= k; vy *= k; vz *= k; vy *= flat
		g.pos[i * 3] = vx; g.pos[i * 3 + 1] = vy; g.pos[i * 3 + 2] = vz
	g.compute_vertex_normals()
	return g

static func boulders(seed: int = 31, count: int = 70) -> Dictionary:
	var rnd := R.new(seed); var geos := []
	for i in count:
		var x := -2600.0 + rnd.next() * 3000.0; var z := -1800.0 + rnd.next() * 1650.0
		if z > -60: continue
		var r := 6.0 + pow(rnd.next(), 2.5) * 40.0; var g := boulder_geo(r, i + seed, 0.5 + rnd.next() * 0.3)
		g.rotate_y(rnd.next() * 6.28); g.translate(x, terrain_height(x, z) + r * 0.15, z); geos.append(g)
	var mat := Mat.std({"tri": {"tex": "rock", "scale": 0.03, "bump": 1.2, "roughVar": 0.25}, "color": C3.hex(0xb9ab97), "roughness": 0.92, "plaster": PLASTER.rock})
	return {"kind": "mesh", "geo": Geo.merge(geos), "mat": mat, "cast": true, "recv": true}

# ------------------------------------------------------------------ architecture kit (world.js density pass)
const Shape = preload("res://addons/playthru/world/shape.gd")

static func place(g: Geo, x: float = 0.0, y: float = 0.0, z: float = 0.0, ry: float = 0.0, rx: float = 0.0, rz: float = 0.0, sx: float = 1.0, sy: float = 1.0, sz: float = 1.0) -> Geo:
	var o := g.clone().prep()
	o.apply_matrix4(M4.trs(x, y, z, rx, ry, rz, sx, sy, sz)); return o

static func bake(list: Array) -> Geo:
	if list.is_empty(): return Geo.new()
	var pl := []
	for g in list: pl.append(g.prep())
	return Geo.merge(pl)

static func box(w: float, h: float, d: float, x: float = 0.0, y: float = 0.0, z: float = 0.0, ry: float = 0.0) -> Geo:
	return place(Geo.box(w, h, d), x, y, z, ry)

static func cyl(rt: float, rb: float, h: float, seg: int, y: float, open: bool = false) -> Geo:
	return place(Geo.cylinder(rt, rb, h, seg, 1, open), 0.0, y, 0.0)

static func jsmod(a: float, b: float) -> float: return fmod(a, b)

## Doric column (base at y = 0) -> {geo, top}
static func column_geo(h: float = 160.0, r: float = 10.0, flutes: int = 20, broken: int = 0, seed: int = 1, plinth: bool = true) -> Dictionary:
	var rnd := R.new(seed); var parts := []; var y := 0.0
	if plinth: parts.append(box(r * 2.9, r * 0.55, r * 2.9, 0, r * 0.275)); y = r * 0.55
	parts.append(cyl(r * 1.26, r * 1.36, r * 0.32, 40, y + r * 0.16)); y += r * 0.32
	parts.append(cyl(r * 1.12, r * 1.18, r * 0.16, 40, y + r * 0.08)); y += r * 0.16
	parts.append(cyl(r * 1.12, r * 1.2, r * 0.18, 40, y + r * 0.09)); y += r * 0.18
	var sh := h * (0.25 + 0.5 * rnd.next()) if broken else h
	var seg := flutes * 8; var hs := maxi(4, int(roundf_js(sh / 8.0)))
	var shaft := Geo.cylinder(1, 1, sh, seg, hs, true)
	var drop_top := func(a: float) -> float: return r * (0.4 + 1.6 * fbm(cos(a) * 2.0 + seed, sin(a) * 2.0, 2, seed)) if broken else 0.0
	for i in shaft.count():
		var x: float = shaft.pos[i * 3]; var yy: float = shaft.pos[i * 3 + 1]; var z: float = shaft.pos[i * 3 + 2]
		var a := atan2(z, x); var t := (yy + sh / 2.0) / sh; var H := (t * sh) / h if h != 0.0 else t
		var RR := r * (1.0 - 0.13 * H + 0.035 * sin(PI * H)); var u := jsmod(jsmod((a / (PI * 2.0)) * flutes, 1.0) + 1.0, 1.0)
		var k := 1.0 - 0.07 * pow(sin(PI * u), 0.8)
		var yo := yy
		if broken and t > 0.999: yo -= drop_top.call(a)
		shaft.pos[i * 3] = cos(a) * RR * k; shaft.pos[i * 3 + 1] = yo; shaft.pos[i * 3 + 2] = sin(a) * RR * k
	shaft.compute_vertex_normals(); parts.append(place(shaft, 0, y + sh / 2.0, 0, rnd.next() * 6.28))
	if broken:
		var cap := Geo.circle(r * (1.0 - 0.13 * sh / h) * 0.93, 24); cap.rotate_x(-PI / 2.0)
		for i in cap.count():
			var cx: float = cap.pos[i * 3]; var cz: float = cap.pos[i * 3 + 2]; var a := atan2(cz, cx)
			cap.pos[i * 3 + 1] = -(drop_top.call(a) if sqrt(cx * cx + cz * cz) > 0.01 else r * 0.8)
		cap.compute_vertex_normals(); parts.append(place(cap, 0, y + sh, 0))
		return {"geo": bake(parts), "top": y + sh}
	y += sh; var rt := r * (1.0 - 0.13 + 0.0) * 1.0
	parts.append(cyl(rt * 0.98, rt, r * 0.3, 48, y + r * 0.15)); y += r * 0.3
	for k in 3: parts.append(cyl(rt * 1.03, rt * 1.03, r * 0.05, 48, y + r * (0.03 + 0.08 * k)))
	y += r * 0.24
	var prof := [[rt * 0.98, 0.0], [rt * 1.1, r * 0.1], [rt * 1.3, r * 0.24], [r * 1.42, r * 0.38], [r * 1.48, r * 0.46]]
	parts.append(place(Geo.lathe(prof, 48), 0, y, 0)); y += r * 0.46
	parts.append(box(r * 3.05, r * 0.5, r * 3.05, 0, y + r * 0.25)); y += r * 0.5
	return {"geo": bake(parts), "top": y}

static func entablature_geo(L: float, D: float, H: float, tri: float = 37.0, guttae: bool = true) -> Geo:
	var P := []; var a := H * 0.38; var f := H * 0.34; var c := H * 0.28
	P.append(box(L, a * 0.48, D - 2, 0, a * 0.24)); P.append(box(L + 0.8, a * 0.42, D - 1.2, 0, a * 0.48 + a * 0.21)); P.append(box(L + 1.6, a * 0.1, D - 0.4, 0, a * 0.95))
	P.append(box(L - 1, f, D - 3.2, 0, a + f / 2.0))
	if tri != 0.0:
		var n := maxi(1, int(roundf_js(L / tri))); var w := minf(tri * 0.42, D * 0.3)
		for k in n + 1:
			var x := -L / 2.0 + 1.0 + (L - 2.0) * k / n
			for zs in [1.0, -1.0]:
				var z: float = zs * (D / 2.0 - 1.2)
				for b in 3: P.append(box(w * 0.26, f, 1.6, x + (b - 1) * w * 0.36, a + f / 2.0, z))
				if guttae: P.append(box(w, a * 0.08, 1.4, x, a * 0.86, z + zs * 0.3))
	P.append(box(L + 6, c * 0.42, D + 6, 0, a + f + c * 0.21))
	P.append(box(L + 7.5, c * 0.3, D + 7.5, 0, a + f + c * 0.42 + c * 0.15))
	P.append(box(L + 6.6, c * 0.28, D + 6.6, 0, a + f + c * 0.72 + c * 0.14))
	if tri != 0.0:
		var n := maxi(1, int(roundf_js(L / tri))) * 2
		for k in n + 1:
			var x := -L / 2.0 + L * k / n
			for zs in [1.0, -1.0]: P.append(box(minf(5.0, tri * 0.3), 1.1, 2.6, x, a + f - 0.5, zs * (D / 2.0 + 1.8)))
	return bake(P)

static func pediment_geo2(W: float, Hp: float, D: float) -> Geo:
	var P := []; var s := Shape.new(); s.move_to(-W / 2.0, 0); s.line_to(W / 2.0, 0); s.line_to(0, Hp); s.close_path()
	var tri := Shape.extrude([s], {"depth": D - 4.0}); P.append(place(tri, 0, 0, -(D - 4.0) / 2.0))
	var ang := atan2(Hp, W / 2.0); var ln := sqrt(W / 2.0 * W / 2.0 + Hp * Hp) + 6.0
	for sg in [-1.0, 1.0]:
		P.append(place(Geo.box(ln, 4.5, D + 6), sg * W / 4.0, Hp / 2.0 + 2.4, 0, 0, 0, -sg * ang))
		P.append(place(Geo.box(ln, 2.2, D + 8), sg * W / 4.0, Hp / 2.0 + 5.6, 0, 0, 0, -sg * ang))
		P.append(box(7, 9, 7, sg * (W / 2.0 + 1.0), 4.5, D / 2.0 + 1.0)); P.append(box(7, 9, 7, sg * (W / 2.0 + 1.0), 4.5, -D / 2.0 - 1.0))
	P.append(box(8, 12, 8, 0, Hp + 8, D / 2.0)); P.append(box(8, 12, 8, 0, Hp + 8, -D / 2.0))
	return bake(P)

static func roof_geo(W: float, Len: float, Hp: float, ribs: float = 3.2) -> Geo:
	var P := []; var ang := atan2(Hp, W / 2.0); var sl := sqrt(W / 2.0 * W / 2.0 + Hp * Hp) + 4.0
	for sg in [-1.0, 1.0]:
		var cx: float = sg * W / 4.0; var cy := Hp / 2.0
		P.append(place(Geo.box(sl, 3, Len), cx, cy, 0, 0, 0, -sg * ang))
		var z := -Len / 2.0 + ribs / 2.0
		while z < Len / 2.0:
			P.append(place(Geo.box(sl, 1.2, ribs * 0.7), cx + sin(ang) * sg * 0.0, cy + 1.9, z, 0, 0, -sg * ang)); z += ribs * 2.0
	P.append(place(Geo.cylinder(2.4, 2.4, Len + 2, 8), 0, Hp + 1.5, 0, 0, PI / 2.0))
	return bake(P)

static func stair_geo(n: int, rise: float, run: float, w: float) -> Geo:
	var P := []
	for k in n: P.append(box(run * (n - k), rise, w, run * k + run * (n - k) / 2.0, rise * (k + 0.5), 0))
	return bake(P)

static func ashlar_geo(L: float, H: float, D: float, bw: float = 22.0, bh: float = 9.0, gap: float = 0.7, seed: int = 1, jitter: float = 0.6) -> Geo:
	var rnd := R.new(seed); var P := []; var rows := maxi(1, int(roundf_js(H / bh))); var rh := H / rows
	for r in rows:
		var x := -L / 2.0 - (bw / 2.0 if r % 2 else 0.0)
		while x < L / 2.0:
			var w := bw * (0.7 + 0.6 * rnd.next()); var x0 := maxf(-L / 2.0, x); var x1 := minf(L / 2.0, x + w)
			if x1 - x0 > 1:
				var dz := D + (rnd.next() - 0.5) * jitter; var oz := (rnd.next() - 0.5) * jitter * 0.5
				P.append(box(x1 - x0 - gap, rh - gap, dz, (x0 + x1) / 2.0, rh * (r + 0.5), oz))
			x += w
	P.append(box(L, gap * 1.5, D - 1.5, 0, H / 2.0))
	P.append(place(Geo.box(L - 0.5, H - 0.5, D - 1.4), 0, H / 2.0, 0))
	return bake(P)

# ------------------------------------------------------------------ ruins + monument
static func flute_column(h: float, r: float) -> Geo:
	var g := Geo.cylinder(r * 0.92, r, h, 32, maxi(1, int(roundf_js(h / 10.0))))
	for i in g.count():
		var x: float = g.pos[i * 3]; var z: float = g.pos[i * 3 + 2]; var a := atan2(z, x); var rr := sqrt(x * x + z * z)
		if rr < 0.01: continue
		var k := 1.0 - 0.06 * pow(absf(cos(a * 10.0)), 0.6)
		g.pos[i * 3] = x * k; g.pos[i * 3 + 2] = z * k
	g.compute_vertex_normals()
	return g

static func stone_mat(color: String) -> Dictionary:
	return Mat.std({"tri": {"tex": "stone", "scale": 0.025, "bump": 1.4, "roughVar": 0.25}, "color": C3.hex(color), "roughness": 0.82, "plaster": PLASTER.stone})

## -> {L: Geo, LD: Geo, monA: Geo, monB: Geo, mat, matD}
static func ruins(seed: int = 3) -> Dictionary:
	var rnd := R.new(seed)
	var L := []; var LD := []
	var col_top: float = column_geo(170, 10)["top"]
	var rows := [{"z": -78.0, "x0": -300.0, "x1": -1250.0, "step": 74.0}, {"z": -170.0, "x0": -330.0, "x1": -1200.0, "step": 74.0}]
	var runs := []
	for ri in rows.size():
		var row: Dictionary = rows[ri]; var run := []
		var x: float = row.x0; var k := 0
		while x > row.x1:
			var r := rnd.next()
			if r < 0.12 and k > 4:
				if run.size(): runs.append(run)
				run = []; x -= row.step; k += 1; continue
			var broken := 1 if (r < 0.38 and k > 4) else 0
			var h := 170.0 + ri * 10.0; var cg := column_geo(h, 10, 20, broken, seed * 100 + k + ri * 50); var geo: Geo = cg["geo"]; var top: float = cg["top"]
			var px: float = x + (rnd.next() - 0.5) * 4.0; var pz: float = row.z + (rnd.next() - 0.5) * 4.0; var py := terrain_height(x, row.z)
			geo.translate(px, py, pz)
			if k % 3: L.append(geo)
			else: LD.append(geo)
			if not broken and not (ri == 0 and k <= 4): run.append({"x": px, "y": py + top, "z": pz})
			else:
				if run.size(): runs.append(run)
				run = []
			if broken and rnd.next() < 0.7:
				var dx := x + 20.0 + rnd.next() * 20.0; var dry := rnd.next() * 3.0
				var dm := place(flute_column(26, 10), dx, 0, 0, dry, 0, PI / 2.0)
				dm.translate(0, terrain_height(x + 25.0, row.z) + 10.0, row.z + 18.0 + rnd.next() * 10.0); L.append(dm)
			x -= row.step; k += 1
		if run.size(): runs.append(run)
	for cols in runs:
		var xa := -INF; var xb := INF; var y := INF
		for c in cols: xa = maxf(xa, c.x); xb = minf(xb, c.x); y = minf(y, c.y)
		var z: float = cols[0].z
		var ln := xa - xb + 34.0; var e := entablature_geo(ln, 34, 34 if cols.size() > 1 else 22, 37); e.translate((xa + xb) / 2.0, y, z); L.append(e)
	var fy := terrain_height(-448, -78) + col_top
	var e1 := entablature_geo(334, 36, 38, 37); e1.translate(-448, fy, -78); L.append(e1)
	var pd := pediment_geo2(344, 62, 40); pd.translate(-448, fy + 38, -78); L.append(pd)
	L.append(place(Geo.box(300, 2, 4), -448, fy + 40, -78 + 18))
	var se := entablature_geo(120, 34, 38, 37); se.rotate_y(PI / 2.0); se.translate(-292, fy, -124); L.append(se)
	var rf := roof_geo(344, 100, 62); rf.translate(-448, fy + 38, -128); LD.append(rf)
	var fg := pediment_geo2(180, 34, 30); fg.apply_matrix4(M4.rot_euler(-1.25, 0.6, 0.15)); fg.translate(-905, terrain_height(-905, -125) + 8, -125); LD.append(fg)
	for q in [[-760.0, -128.0, 0.3], [-1010.0, -110.0, 1.2], [-640.0, -210.0, 2.0]]:
		var e := entablature_geo(70, 30, 18, 35); e.apply_matrix4(M4.rot_euler(0.05, q[2], 0.08)); e.translate(q[0], terrain_height(q[0], q[1]) - 1.0, q[1]); L.append(e)
	for s in 3:
		var st := ashlar_geo(1000 - s * 10, 4, 160 - s * 12, 40, 4, 0.6, 40 + s, 0)
		st.translate(-780, terrain_height(-780, -120) + s * 4 - 10, -124); LD.append(st)
	var gx := -1050.0; var gz := -330.0; var gy := terrain_height(gx, gz); var g_top := 0.0
	for dx in [-60, 60]:
		var cg := column_geo(300, 18, 20, 0, 900 + dx); cg["geo"].translate(gx + dx, gy, gz); L.append(cg["geo"]); g_top = cg["top"]
	var eg := entablature_geo(190, 56, 46, 40); eg.translate(gx, gy + g_top, gz); L.append(eg)
	var mon := monument()
	return {"L": bake(L), "LD": bake(LD), "monA": mon[0], "monB": mon[1]}

static func monument(x: float = -2650.0) -> Array:
	var A := []; var B := []
	var H := 640.0; var zA := -110.0; var zB := 104.0; var W := 96.0
	for z in [zA, zB]:
		var y0: float = -200.0 if z > 0 else terrain_height(x, z) - 10.0
		var body := ashlar_geo(W, H - y0, W, 34, 16, 0.9, 71 if z > 0 else 72, 0.8); body.translate(x, y0, z); A.append(body)
		var pb: float = y0 + (150.0 if z > 0 else 0.0)
		for k in 3:
			var g := ashlar_geo(W + 30 - k * 9, 10, W + 30 - k * 9, 40, 10, 0.7, 80 + k, 0); g.translate(x, pb + k * 10, z); B.append(g)
		for k in 5:
			var yy := H - 70 - k * 120; B.append(place(Geo.box(W + 7, 4, W + 7), x, yy, z)); B.append(place(Geo.box(W + 4, 2, W + 4), x, yy - 3, z))
		for sx in [-1, 1]:
			for sz in [-1, 1]: B.append(place(Geo.box(8, H - pb - 30, 8), x + sx * (W / 2.0 + 1.0), (H + pb + 30) / 2.0, z + sz * (W / 2.0 + 1.0)))
	var span := zB - zA + W + 40.0; var zc := (zA + zB) / 2.0
	var e := entablature_geo(span, W + 20, 70, 44); e.rotate_y(PI / 2.0); e.translate(x, H, zc); A.append(e)
	var c1 := ashlar_geo(span * 0.62, 36, W - 6, 36, 12, 0.7, 90); c1.rotate_y(PI / 2.0); c1.translate(x, H + 70, zc); A.append(c1)
	var c2 := ashlar_geo(span * 0.3, 28, W - 22, 30, 14, 0.7, 91); c2.rotate_y(PI / 2.0); c2.translate(x, H + 106, zc); A.append(c2)
	B.append(place(Geo.box(W + 2, 4, span * 0.64), x, H + 108, zc))
	for z in [-40, 40]:
		var cg := column_geo(176, 9, 20, 0, 950 + z); cg["geo"].translate(x + 10, -1, z); B.append(cg["geo"])
	var e2 := entablature_geo(104, 26, 24, 26); e2.rotate_y(PI / 2.0); e2.translate(x + 10, 196, 0); B.append(e2)
	return [bake(A), bake(B)]
