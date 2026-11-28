extends RefCounted
## Minimal HTML-canvas 2D emulator for pixel-art canvases (module turn_w; candidate for the generic playthru addon).
## Covers what engine pixelCanvas() art uses: fillRect with CSS '#rgb' / '#rrggbb' colours (integer rects, clipped, source-over
## of opaque colours = replace), drawImage(canvas, dx, dy) at integer offsets (source-over: opaque source pixels replace,
## transparent ones keep the destination; partial alpha blended like a canvas, un-premultiplied), clearRect, getImageData.
##   var cv = TurnCanvas.new(w, h); cv.fill_rect(x, y, w, h, "#2e2e33"); cv.draw_canvas(other, dx, dy)
##   cv.image(flip_y) -> Image RGBA8 (flip_y = true: row 0 = canvas bottom, as three's CanvasTexture flipY / prep_godot.py)

var w: int
var h: int
var data: PackedByteArray   # RGBA, row 0 = canvas top (getImageData order)

func _init(width: int, height: int) -> void:
	w = width; h = height; data = PackedByteArray(); data.resize(w * h * 4)   # transparent black

static func css(c: String) -> PackedByteArray:
	var s := c.strip_edges().trim_prefix("#")
	if s.length() == 3: s = s[0] + s[0] + s[1] + s[1] + s[2] + s[2]
	return PackedByteArray([s.substr(0, 2).hex_to_int(), s.substr(2, 2).hex_to_int(), s.substr(4, 2).hex_to_int(), 255])

## fillRect: canvas rects with negative size extend the other way; integer coordinates only (pixel art)
func fill_rect(x: float, y: float, rw: float, rh: float, color: String) -> void:
	if rw < 0: x += rw; rw = -rw
	if rh < 0: y += rh; rh = -rh
	var c := css(color)
	var x0 := maxi(0, int(floorf(x))); var y0 := maxi(0, int(floorf(y)))
	var x1 := mini(w, int(floorf(x + rw))); var y1 := mini(h, int(floorf(y + rh)))
	for yy in range(y0, y1):
		for xx in range(x0, x1):
			var i := (yy * w + xx) * 4
			data[i] = c[0]; data[i + 1] = c[1]; data[i + 2] = c[2]; data[i + 3] = 255

func clear_rect(x: int, y: int, rw: int, rh: int) -> void:
	for yy in range(maxi(0, y), mini(h, y + rh)):
		for xx in range(maxi(0, x), mini(w, x + rw)):
			var i := (yy * w + xx) * 4
			data[i] = 0; data[i + 1] = 0; data[i + 2] = 0; data[i + 3] = 0

func draw_canvas(src, dx: int, dy: int) -> void:
	for sy in src.h:
		var yy: int = dy + sy
		if yy < 0 or yy >= h: continue
		for sx in src.w:
			var xx: int = dx + sx
			if xx < 0 or xx >= w: continue
			var si: int = (sy * src.w + sx) * 4; var di := (yy * w + xx) * 4
			var a: int = src.data[si + 3]
			if a == 0: continue
			if a == 255:
				data[di] = src.data[si]; data[di + 1] = src.data[si + 1]; data[di + 2] = src.data[si + 2]; data[di + 3] = 255
			else:
				var sa := a / 255.0; var da := data[di + 3] / 255.0; var oa := sa + da * (1.0 - sa)
				for k in 3: data[di + k] = int(roundf((src.data[si + k] * sa + data[di + k] * da * (1.0 - sa)) / oa))
				data[di + 3] = int(roundf(oa * 255.0))

func get_image_data() -> PackedByteArray:
	return data.duplicate()

func image(flip_y: bool = true) -> Image:
	var d := data
	if flip_y:
		d = PackedByteArray(); d.resize(data.size())
		var row := w * 4
		for y in h:
			for k in row: d[(h - 1 - y) * row + k] = data[y * row + k]
	return Image.create_from_data(w, h, false, Image.FORMAT_RGBA8, d)
