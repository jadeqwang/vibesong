extends RefCounted
## Port of engine/src/scenes/act3/carved_slab.js buildSlab (M3): the carved FIXTURES / FUNCTIONS leaf as one chipped voxel-stone
## solid. The chipped silhouette (bites + broken top corners) replays the engine's mulberry32(seed * 7919 + 13) stream exactly;
## the word mask (an engine canvas text raster in InterVar, not reproducible in Godot) is the CANONICAL engine mask:
## data/rooma/carve_<word>_mask.png (cells nx x ny, row 0 = top, white = letter; extracted from the engine's own SD DataTexture
## by bakeoff/drop_oracle/tools/dump_carve.mjs, i.e. letter AND silhouette, which is all buildSlab uses).
## Outputs: geometry (merged quads, same order as the engine), the SD texture (R = signed distance, G = groove, B = stone),
## the silhouette outline texture (the hatch-back's alphaMap), material records with the carve uniforms.
##   Carve.build("FIXTURES", 196.0, 183.097) -> {geo, mat, info, [floor_geo, floor_mat]}

const Geo = preload("res://addons/playthru/world/geo.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const R = preload("res://addons/playthru/world/rng.gd")
const Mat = preload("res://builders/act3/mat.gd")
const Tex = preload("res://builders/act3/tex.gd")

# drop_r5.js setup() mk(): makeCarvedFace({w: S.wl, h: S.len, depth: CARVE.depth, thick: S.d, cell .6, letterH .24, yC .6, color '#ff5a4e',
# chip 3, seed 1, key CARVE.key, backK 1}) + buildSlab defaults
const OPT := {"depth": 4.5, "thick": 9.0, "cell": 0.6, "chip": 3.0, "seed": 1, "key": 1.5, "backK": 1.0, "color": "#ff5a4e",
	"keyDir": [-0.62, 0.52, 0.58], "keyCol": "#ffe2c4", "bev": 1.3, "vox": 1.2, "hatchK": 0.55, "SDR": 6.0, "k": 2}

class Buf:
	var P := PackedFloat32Array(); var N := PackedFloat32Array(); var UV := PackedFloat32Array(); var I0 := PackedInt32Array(); var I1 := PackedInt32Array()
	var w := 1.0; var h := 1.0
	func quad(a: Array, b: Array, c: Array, d: Array, n: Array, to1: bool) -> void:
		var v0 := P.size() / 3
		for p in [a, b, c, d]:
			P.append(p[0]); P.append(p[1]); P.append(p[2]); N.append(n[0]); N.append(n[1]); N.append(n[2])
			UV.append((p[0] + w / 2.0) / w); UV.append(p[1] / h)
		var tri := [v0, v0 + 1, v0 + 2, v0, v0 + 2, v0 + 3]
		if to1: I1.append_array(tri)
		else: I0.append_array(tri)

static func jsround(x: float) -> int: return int(floorf(x + 0.5))
static func f32(x: float) -> float: return PackedFloat32Array([x])[0]

## the chipped silhouette O (1 = stone), nx x ny, row j = 0 at the top
static func silhouette(nx: int, ny: int, cw: float, ch: float) -> PackedByteArray:
	var cell: float = OPT.cell; var chip: float = OPT.chip
	var rng := R.new(int(OPT.seed) * 7919 + 13)
	var bites := func(n: int) -> PackedFloat32Array:
		var a := PackedFloat32Array(); a.resize(n); var i := 0; var cd := chip / minf(cw, ch)
		while i < n:
			i += jsround((8.0 + rng.next() * 22.0) / cell)
			if i >= n: break
			var ln := maxi(3, jsround((4.0 + rng.next() * 12.0) / cell)); var dp := cd * (0.35 + 0.65 * rng.next()); var pk := 0.15 + 0.3 * rng.next()
			for k in ln:
				if i + k >= n: break
				var u := (k + 0.5) / ln; var s := u / pk if u < pk else (1.0 - u) / (1.0 - pk)
				a[i + k] = maxf(a[i + k], dp * s)
			i += ln
		return a
	var inL: PackedFloat32Array = bites.call(ny); var inR: PackedFloat32Array = bites.call(ny); var inT: PackedFloat32Array = bites.call(nx)
	var corners := []
	for c in [[0, 0], [nx - 1, 0]]:
		corners.append([c[0], c[1], (chip * (1.2 + rng.next() * 1.0)) / cell])
	var O := PackedByteArray(); O.resize(nx * ny)
	for j in ny:
		for i in nx:
			var s := i >= jsround(inL[j]) and i < nx - jsround(inR[j]) and j >= jsround(inT[i]) and j < ny
			for c in corners:
				var dx := float(i - c[0]); var dy := float(j - c[1]); var a := atan2(dy, dx); var r: float = c[2]
				if dx * dx + dy * dy < r * r * (0.75 + 0.35 * sin(a * 5.0 + r)): s = false
			O[j * nx + i] = 1 if s else 0
	return O

static func _mask(word: String, nx: int, ny: int) -> PackedByteArray:
	var im := Image.load_from_file(ProjectSettings.globalize_path("res://data/rooma/carve_%s_mask.png" % word.to_lower()))
	im.convert(Image.FORMAT_L8)
	assert(im.get_width() == nx and im.get_height() == ny)
	var d := im.get_data(); var L := PackedByteArray(); L.resize(nx * ny)
	for q in nx * ny: L[q] = 1 if d[q] > 127 else 0
	return L

## Felzenszwalb squared EDT of a binary grid (0 at feature cells), the engine's edt()
static func edt(feat: PackedByteArray, W: int, H: int) -> PackedFloat64Array:
	var INF := 1e20; var n := maxi(W, H)
	var f := PackedFloat64Array(); f.resize(n); var d := PackedFloat64Array(); d.resize(n); var v := PackedInt32Array(); v.resize(n)
	var z := PackedFloat64Array(); z.resize(n + 1)
	var out := PackedFloat64Array(); out.resize(W * H)
	for i in W * H: out[i] = 0.0 if feat[i] else INF
	for pass_ in 2:
		var cnt := H if pass_ == 0 else W; var lines := W if pass_ == 0 else H
		for line in lines:
			for q in cnt: f[q] = out[q * W + line] if pass_ == 0 else out[line * W + q]
			var k := 0; v[0] = 0; z[0] = -INF; z[1] = INF
			for q in range(1, cnt):
				var s := 0.0
				while true:
					var p := v[k]; s = ((f[q] + q * q) - (f[p] + p * p)) / (2 * q - 2 * p)
					if s <= z[k]:
						k -= 1
						if k < 0: break
					else: break
				k += 1; v[k] = q; z[k] = s; z[k + 1] = INF
			k = 0
			for q in cnt:
				while z[k + 1] < q: k += 1
				var p := v[k]; d[q] = (q - p) * (q - p) + f[p]
			for q in cnt:
				if pass_ == 0: out[q * W + line] = d[q]
				else: out[line * W + q] = d[q]
	return out

## outline alpha texture (fx.outlineTex(flipX)) -> Tex name (png rows = canvas rows flipped, like the export's prep)
static func outline_tex(word: String, flip: bool, w: float = 196.0, h: float = 183.09674903124986) -> String:
	var nx := jsround(w / OPT.cell); var ny := jsround(h / OPT.cell)
	var O := silhouette(nx, ny, w / nx, h / ny)
	var data := PackedByteArray(); data.resize(nx * ny * 4)
	for r in ny:
		var j := ny - 1 - r
		for i in nx:
			var v := 255 if O[j * nx + i] else 0; var q := (r * nx + i) * 4
			data[q] = v; data[q + 1] = v; data[q + 2] = v; data[q + 3] = 255
	var name := "rooma_outline%s" % ("_flip" if flip else "")
	Tex.put(name, Image.create_from_data(nx, ny, false, Image.FORMAT_RGBA8, data), {"mag": "nearest", "mip": false, "wrap": "repeat" if flip else "clamp",
		"matrix": [-1, 0, 0, 0, 1, 0, 1, 0, 1] if flip else [1, 0, 0, 0, 1, 0, 0, 0, 1]})
	return name

static func build(word: String, w: float, h: float) -> Dictionary:
	var cell: float = OPT.cell; var depth: float = OPT.depth; var thick: float = OPT.thick
	var nx := jsround(w / cell); var ny := jsround(h / cell); var cw := w / nx; var ch := h / ny
	var L := _mask(word, nx, ny); var O := silhouette(nx, ny, cw, ch)
	var S := PackedByteArray(); S.resize(nx * ny)
	for k in nx * ny: S[k] = (1 if L[k] else 2) if O[k] else 0
	var st := func(i: int, j: int) -> int: return 0 if (i < 0 or j < 0 or i >= nx or j >= ny) else S[j * nx + i]
	var rainbow := word == "FUNCTIONS"
	# ---- mesh: merged quads
	var B := Buf.new(); B.w = w; B.h = h
	var quad := Callable(B, "quad")
	var X := func(i: int) -> float: return -w / 2.0 + i * cw
	var Y := func(j: int) -> float: return h - j * ch
	# rects(pred) (merged horizontal runs, JS Map insertion-order semantics)
	var rects := func(want: int) -> Array:   # want: 2 = full stone, 1 = groove, -1 = any stone (> 0)
		var out := []; var open := {}
		for j in ny + 1:
			var runs := {}
			if j < ny:
				var i := 0
				while i < nx:
					var s: int = st.call(i, j); var ok := s > 0 if want < 0 else s == want
					if not ok: i += 1; continue
					var k := i
					while k < nx:
						var s2: int = st.call(k, j)
						if not (s2 > 0 if want < 0 else s2 == want): break
						k += 1
					runs["%d:%d" % [i, k]] = [i, k]; i = k
			for key in open.keys():
				if not runs.has(key):
					var r: Array = open[key]; out.append([r[0], r[1], r[2], j]); open.erase(key)
			for key in runs.keys():
				if not open.has(key): open[key] = [runs[key][0], runs[key][1], j]
		return out
	for r in rects.call(2): quad.call([X.call(r[0]), Y.call(r[3]), 0.0], [X.call(r[1]), Y.call(r[3]), 0.0], [X.call(r[1]), Y.call(r[2]), 0.0], [X.call(r[0]), Y.call(r[2]), 0.0], [0, 0, 1], false)
	for r in rects.call(1): quad.call([X.call(r[0]), Y.call(r[3]), -depth], [X.call(r[1]), Y.call(r[3]), -depth], [X.call(r[1]), Y.call(r[2]), -depth], [X.call(r[0]), Y.call(r[2]), -depth], [0, 0, 1], rainbow)
	for r in rects.call(-1): quad.call([X.call(r[1]), Y.call(r[3]), -thick], [X.call(r[0]), Y.call(r[3]), -thick], [X.call(r[0]), Y.call(r[2]), -thick], [X.call(r[1]), Y.call(r[2]), -thick], [0, 0, -1], false)
	var span := func(a: int, b: int):   # wallSpan -> [zt, zb] or null
		if a == 0: return null
		var za := 0.0 if a == 2 else -depth
		var zb := -thick if b == 0 else (0.0 if b == 2 else -depth)
		return [za, zb] if zb < za - 1e-6 else null
	# vertical walls, merged down the column
	for side in [-1, 1]:
		for i in nx:
			var j0 := -1; var cur = null
			for j in ny + 1:
				var sp = span.call(st.call(i, j), st.call(i + side, j)) if j < ny else null
				if cur != null and sp != null and cur == sp: continue
				if cur != null:
					var x: float = X.call(i) if side < 0 else X.call(i + 1); var zt: float = cur[0]; var zb: float = cur[1]
					if side < 0: quad.call([x, Y.call(j), zb], [x, Y.call(j), zt], [x, Y.call(j0), zt], [x, Y.call(j0), zb], [-1, 0, 0], false)
					else: quad.call([x, Y.call(j), zt], [x, Y.call(j), zb], [x, Y.call(j0), zb], [x, Y.call(j0), zt], [1, 0, 0], false)
				cur = null
				if sp != null: cur = sp; j0 = j
	# horizontal walls, merged along the row (side -1: the neighbour above -> normal +y)
	for side in [-1, 1]:
		for j in ny:
			var i0 := -1; var cur = null
			for i in nx + 1:
				var sp = span.call(st.call(i, j), st.call(i, j + side)) if i < nx else null
				if cur != null and sp != null and cur == sp: continue
				if cur != null:
					var y: float = Y.call(j) if side < 0 else Y.call(j + 1); var zt: float = cur[0]; var zb: float = cur[1]
					if side < 0: quad.call([X.call(i0), y, zt], [X.call(i), y, zt], [X.call(i), y, zb], [X.call(i0), y, zb], [0, 1, 0], false)
					else: quad.call([X.call(i0), y, zb], [X.call(i), y, zb], [X.call(i), y, zt], [X.call(i0), y, zt], [0, -1, 0], false)
				cur = null
				if sp != null: cur = sp; i0 = i
	# ---- SD texture (k texels per cell): R = signed distance (stone > 0), G = groove, B = stone; rows flipped like the engine's data
	var k: int = OPT.k; var TW := nx * k; var TH := ny * k
	var cut := PackedByteArray(); cut.resize(TW * TH); var stone := PackedByteArray(); stone.resize(TW * TH)
	for y in TH:
		for x in TW:
			var s := S[(y / k) * nx + (x / k)]; cut[y * TW + x] = 1 if s != 2 else 0; stone[y * TW + x] = 1 if s == 2 else 0
	var dOut := edt(cut, TW, TH); var dIn := edt(stone, TW, TH); var SDR: float = OPT.SDR; var pxU := k / minf(cw, ch)
	var data := PackedByteArray(); data.resize(TW * TH * 4)
	for y in TH:
		for x in TW:
			var src := y * TW + x; var dst := ((TH - 1 - y) * TW + x) * 4; var s := S[(y / k) * nx + (x / k)]
			var sd := (sqrt(dOut[src]) - 0.5 if s == 2 else -(sqrt(dIn[src]) - 0.5)) / pxU
			data[dst] = clampi(jsround((sd / SDR * 0.5 + 0.5) * 255.0), 0, 255); data[dst + 1] = 255 if s == 1 else 0; data[dst + 2] = 255 if s else 0; data[dst + 3] = 255
	var sd_name := "rooma_carve_sd_%s" % word.to_lower()
	Tex.put(sd_name, Image.create_from_data(TW, TH, false, Image.FORMAT_RGBA8, data), {"mag": "linear", "mip": false, "wrap": "clamp", "data": true, "matrix": [1, 0, 0, 0, 1, 0, 0, 0, 1]})
	# the word's x extent (the rainbow runs across the word)
	var ix0 := nx; var ix1 := 0
	for j in ny:
		for i in nx:
			if L[j * nx + i]: ix0 = mini(ix0, i); ix1 = maxi(ix1, i + 1)
	var hx := [X.call(ix0), X.call(ix1)]
	# ---- geometry: stone part (I0) and, for the rainbow, the groove floor (I1) as its own object (compacted)
	var geo := _sub(B.P, B.N, B.UV, B.I0); var res := {"geo": geo}
	var kd: Array = OPT.keyDir; var kl := sqrt(kd[0] * kd[0] + kd[1] * kd[1] + kd[2] * kd[2])
	var hatch := "rooma_hatch"
	var im := Image.load_from_file(ProjectSettings.globalize_path("res://data/rooma/hatch.png")); Tex.put(hatch, im, {"mag": "linear", "mip": true, "wrap": "repeat", "matrix": [1, 0, 0, 0, 1, 0, 0, 0, 1]})
	var U := {"uCvSD": sd_name, "uCvHatch": hatch, "uCvWH": [w, h], "uCvHX": hx, "uCvBackK": OPT.backK, "uCvDepth": depth, "uCvBev": OPT.bev, "uCvKey": OPT.key,
		"uCvGlow": 1.0, "uCvGain": 1.8, "uCvRain": 1.0 if rainbow else 0.0, "uCvVox": OPT.vox, "uCvSDR": SDR, "uCvHatchK": OPT.hatchK,
		"uCvKeyDir": [kd[0] / kl, kd[1] / kl, kd[2] / kl], "uCvKeyCol": C3.hex(OPT.keyCol)}
	# faceMaterial (MeshStandard roughness .82) + drop_r5 setup: noPaint false, patchPaint plaster 0x6e6e78 (the leaf's paint uniforms, shared), csTag
	var m := Mat.std({"color": C3.hex(OPT.color), "roughness": 0.82, "metalness": 0.0, "plaster": 0x6e6e78, "key": "carvedM3"})
	m["key"] = str(m["key"]) + "|csTag"; m["ud"] = {"csTag": true, "flatPatched": true, "noPaint": false}; m["k8kind"] = 8; m["toneMapped"] = true; m["depthWrite"] = true
	m["carveU"] = U; m["shader_src"] = "res://builders/act3/rooma_carve.gdshaderinc"
	res["mat"] = m
	res["info"] = {"nx": nx, "ny": ny, "nquads_stone": B.I0.size() / 6, "nquads_floor": B.I1.size() / 6, "hx": hx}
	if rainbow:
		res["floor_geo"] = _sub(B.P, B.N, B.UV, B.I1)
		res["floor_mat"] = {"type": "ShaderMaterial", "side": 0, "transparent": false, "opacity": 1.0, "depthWrite": true, "blending": 1, "alphaTest": 0.0, "vertexColors": false,
			"toneMapped": false, "key": "obc", "shader": "rooma_carve_floor", "shader_src": "res://builders/act3/rooma_carve_floor.gdshader", "ud": {"noPaint": true},
			"uniforms": {"uGlow": 1.0, "uGain": 1.8, "uSDR": SDR, "uHX": hx, "uWH": [w, h], "uSD": sd_name}}
	return res

## compact sub-geometry of the quads referenced by I (indexed)
static func _sub(P: PackedFloat32Array, N: PackedFloat32Array, UV: PackedFloat32Array, I: PackedInt32Array) -> Geo:
	var g := Geo.new(); g.indexed = true; var remap := {}
	for v in I:
		if not remap.has(v):
			remap[v] = remap.size()
			g.pos.append(P[v * 3]); g.pos.append(P[v * 3 + 1]); g.pos.append(P[v * 3 + 2])
			g.nrm.append(N[v * 3]); g.nrm.append(N[v * 3 + 1]); g.nrm.append(N[v * 3 + 2])
			g.uv.append(UV[v * 2]); g.uv.append(UV[v * 2 + 1])
		g.idx.append(remap[v])
	return g
