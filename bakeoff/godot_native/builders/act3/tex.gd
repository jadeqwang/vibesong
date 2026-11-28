extends RefCounted
## Procedural tileable detail textures (ports of engine/src/materials.js stone/rock/grass + act3/world/props.js marble).
## Pure maths, identical bytes to the engine's DataTextures; cached as PNG in cache/tex/<name>.png.
##   Tex.get_texture("rock") -> ImageTexture (mipmapped, sRGB data like the engine's)

const R = preload("res://addons/playthru/world/rng.gd")
static var _cache := {}

static func _hashP(x: float, y: float, s: float) -> float:
	var h := R.to_i32(x * 374761393.0 + y * 668265263.0 + s * 982451653.0)
	h = R.imul(h ^ (R.u32(h) >> 13), 1274126177)
	return float(R.u32(h ^ (R.u32(h) >> 16))) / 4294967296.0

static func _m(a: float, P: float) -> float:
	return fmod(fmod(a, P) + P, P)

static func tnoise(x: float, y: float, P: float, s: float) -> float:
	var xi := floorf(x); var yi := floorf(y); var xf := x - xi; var yf := y - yi
	var u := xf * xf * (3.0 - 2.0 * xf); var v := yf * yf * (3.0 - 2.0 * yf)
	var a := _hashP(_m(xi, P), _m(yi, P), s); var b := _hashP(_m(xi + 1.0, P), _m(yi, P), s)
	var c := _hashP(_m(xi, P), _m(yi + 1.0, P), s); var d := _hashP(_m(xi + 1.0, P), _m(yi + 1.0, P), s)
	return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v

static func tfbm(x: float, y: float, P: float, oct: int, s: float) -> float:
	var a := 0.5; var f := 1.0; var sum := 0.0; var n := 0.0
	for i in oct:
		sum += a * tnoise(x * f, y * f, P * f, s + i * 31); n += a; a *= 0.5; f *= 2.0
	return sum / n

static func _b(v: float) -> int:
	return int(maxf(0.0, minf(255.0, v * 255.0)))

static func _make(N: int, fn: Callable) -> Image:
	var data := PackedByteArray(); data.resize(N * N * 4)
	for y in N:
		for x in N:
			var c: Array = fn.call(float(x) / N, float(y) / N)
			var i := (y * N + x) * 4
			data[i] = _b(c[0]); data[i + 1] = _b(c[1]); data[i + 2] = _b(c[2]); data[i + 3] = _b(c[3])
	return Image.create_from_data(N, N, false, Image.FORMAT_RGBA8, data)

static func _stone(u: float, v: float) -> Array:
	var P := 8.0; var x := u * P; var y := v * P
	var n := tfbm(x, y, P, 5, 1); var n2 := tfbm(x * 2, y * 2, P * 2, 4, 2)
	var band := 0.5 + 0.5 * sin((y + 0.6 * tfbm(x * 0.5, y * 0.5, P / 2, 3, 3)) * 9.0)
	var pit := maxf(0.0, tfbm(x * 4, y * 4, P * 4, 2, 4) - 0.62) * 4.0
	var lich := maxf(0.0, tfbm(x * 1.5, y * 1.5, P * 1.5, 4, 5) - 0.6) * 3.2
	var r := 0.80 + 0.10 * (n - 0.5) + 0.03 * band - 0.25 * pit; var g := 0.75 + 0.09 * (n - 0.5) + 0.025 * band - 0.25 * pit; var b := 0.64 + 0.08 * (n2 - 0.5) + 0.02 * band - 0.22 * pit
	var gray := maxf(0.0, n2 - 0.55) * 0.6; r -= gray * 0.5; g -= gray * 0.45; b -= gray * 0.35
	r = r * (1 - lich) + 0.78 * lich; g = g * (1 - lich) + 0.60 * lich; b = b * (1 - lich) + 0.30 * lich
	return [r, g, b, 0.55 * n + 0.25 * n2 + 0.1 * band - 0.5 * pit]

static func _rock(u: float, v: float) -> Array:
	var P := 6.0; var x := u * P; var y := v * P
	var n := tfbm(x, y, P, 5, 11)
	var cr := 1.0 - absf(tfbm(x * 1.7, y * 1.7, P * 1.7, 3, 12) * 2.0 - 1.0); var crack := pow(cr, 12.0)
	var strata := 0.5 + 0.5 * sin(y * 14.0 + n * 6.0)
	var k := 0.62 + 0.25 * (n - 0.5) + 0.06 * strata - 0.45 * crack
	var moss := maxf(0.0, tfbm(x * 2, y * 2, P * 2, 3, 13) - 0.6) * 2.5
	return [k * 1.0 * (1 - moss) + 0.36 * moss, k * 0.92 * (1 - moss) + 0.42 * moss, k * 0.82 * (1 - moss) + 0.20 * moss, n * 0.8 + 0.2 * strata - crack]

static func _grass(u: float, v: float) -> Array:
	var P := 16.0; var x := u * P; var y := v * P
	var n := tfbm(x, y, P, 5, 21); var m := tfbm(x * 3, y * 3, P * 3, 3, 22); var blade := tfbm(x * 8, y * 8, P * 8, 2, 23)
	var dirt := maxf(0.0, tfbm(x * 0.5, y * 0.5, P / 2, 3, 24) - 0.63) * 3.0
	var k := 0.78 + 0.35 * (n - 0.5) + 0.25 * (blade - 0.5)
	return [k * (1 - dirt) + 0.95 * dirt, k * (1 - dirt) + 0.75 * dirt, k * 0.9 * (1 - dirt) + 0.5 * dirt, 0.5 * blade + 0.5 * m]

static func _marble() -> Image:
	var N := 256; var d := PackedByteArray(); d.resize(N * N * 4)
	var P := 8.0
	for y in N:
		for x in N:
			var u := float(x) / N * 8.0; var v := float(y) / N * 8.0
			var n := 0.0; var w := 0.5; var s := 1.0
			for k in 4:
				n += w * R.vnoise(fmod(u * s, P * s), fmod(v * s, P * s), 3 + k); w *= 0.5; s *= 2.0
			var vein := pow(1.0 - absf(sin((u + v * 0.6 + 2.5 * n) * 2.2)), 18.0)
			var kk := 0.93 + 0.07 * (n - 0.5) - 0.08 * vein; var i := (y * N + x) * 4
			d[i] = int(255.0 * minf(1.0, kk)) & 255; d[i + 1] = int(255.0 * minf(1.0, kk * 0.975)) & 255; d[i + 2] = int(255.0 * minf(1.0, kk * 0.94)) & 255
			d[i + 3] = int(255.0 * (0.5 + 0.4 * (n - 0.5))) & 255
	return Image.create_from_data(N, N, false, Image.FORMAT_RGBA8, d)

## register a texture made by a builder (canvas ports etc.): written to cache/tex/<name>.png + .json at build time, so a
## render that loads geometry from the cache finds it too. rec (oracle texture record keys): mag "nearest"|"linear", mip bool,
## matrix [9] = three's Texture.matrix (repeat / offset / rotation, column-major 3x3), wrap "repeat"|"clamp".
static func put(name: String, im: Image, rec: Dictionary = {}) -> void:
	var path := ProjectSettings.globalize_path("res://cache/tex/%s.png" % name)
	DirAccess.make_dir_recursive_absolute(path.get_base_dir()); im.save_png(path)
	var f := FileAccess.open(path.get_basename() + ".json", FileAccess.WRITE); f.store_string(JSON.stringify(rec)); f.close()
	_cache.erase(name)

static func image(name: String) -> Image:
	var path := ProjectSettings.globalize_path("res://cache/tex/%s.png" % name)
	if FileAccess.file_exists(path): return Image.load_from_file(path)
	var im: Image
	match name:
		"stone": im = _make(512, _stone)
		"rock": im = _make(512, _rock)
		"grass": im = _make(512, _grass)
		"marble": im = _marble()
		_: push_error("unknown texture " + name); return null
	DirAccess.make_dir_recursive_absolute(path.get_base_dir()); im.save_png(path)
	return im

static func get_texture(name: String) -> Texture2D:
	if _cache.has(name): return _cache[name]
	var im := image(name)
	if texrec(name).get("mip", true): im.generate_mipmaps()
	var t := ImageTexture.create_from_image(im); _cache[name] = t; return t

static func texrec(name: String) -> Dictionary:
	var d := {"mag": "linear", "mip": true, "matrix": [1, 0, 0, 0, 1, 0, 0, 0, 1]}
	var path := ProjectSettings.globalize_path("res://cache/tex/%s.json" % name)
	if FileAccess.file_exists(path):
		var j = JSON.parse_string(FileAccess.get_file_as_string(path))
		if j is Dictionary: d.merge(j, true)
	return d
