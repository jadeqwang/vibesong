extends RefCounted
## Minimal HTML-canvas 2D emulator for the engine's pixel-art canvases (core/gfx.js pixelCanvas: integer fillRect with opaque
## CSS colours, imageSmoothing off; drawImage of another canvas at integer offsets; getImageData). Byte-identical to Chrome for
## that subset (opaque fills replace the pixel; drawImage composites source-over, exact for alpha 0 / 255 sources).
## Not supported (asserts): fractional rects, translucent fills, text, paths. Candidate for the generic playthru addon.
##   var cv := PropsCanvas.new(16, 34); cv.fill_rect(0, 0, 16, 26, "#14121c"); var d: PackedByteArray = cv.data (RGBA rows)

var w: int
var h: int
var data := PackedByteArray()   # RGBA8, row 0 = canvas top (getImageData order)

func _init(width: int, height: int) -> void:
	w = width; h = height; data.resize(w * h * 4); data.fill(0)

## '#rgb' / '#rrggbb' -> [r, g, b] bytes
static func css(c: String) -> Array:
	var s := c.strip_edges().trim_prefix("#")
	assert(s.is_valid_hex_number(), "css colour " + c)
	if s.length() == 3: s = s[0] + s[0] + s[1] + s[1] + s[2] + s[2]
	var n := s.hex_to_int()
	return [(n >> 16) & 255, (n >> 8) & 255, n & 255]

## fillRect(x, y, ww, hh) with fillStyle = c (canvas clips to the bitmap; negative sizes flip like the canvas spec)
func fill_rect(x: float, y: float, ww: float, hh: float, c: String) -> void:
	if ww < 0: x += ww; ww = -ww
	if hh < 0: y += hh; hh = -hh
	assert(x == floorf(x) and y == floorf(y) and ww == floorf(ww) and hh == floorf(hh), "fractional fillRect")
	var rgb := css(c)
	var x0 := maxi(0, int(x)); var y0 := maxi(0, int(y)); var x1 := mini(w, int(x + ww)); var y1 := mini(h, int(y + hh))
	for yy in range(y0, y1):
		for xx in range(x0, x1):
			var i := (yy * w + xx) * 4
			data[i] = rgb[0]; data[i + 1] = rgb[1]; data[i + 2] = rgb[2]; data[i + 3] = 255

## drawImage(src, dx, dy) (source-over; exact for fully opaque / fully transparent source pixels)
func draw_image(src, dx: int, dy: int) -> void:
	var sw: int = src.w; var shh: int = src.h; var sd: PackedByteArray = src.data
	for y in shh:
		var ty: int = dy + y
		if ty < 0 or ty >= h: continue
		for x in sw:
			var tx: int = dx + x
			if tx < 0 or tx >= w: continue
			var si := (y * sw + x) * 4; var a: int = sd[si + 3]
			if a == 0: continue
			assert(a == 255, "translucent drawImage source")
			var ti: int = (ty * w + tx) * 4
			data[ti] = sd[si]; data[ti + 1] = sd[si + 1]; data[ti + 2] = sd[si + 2]; data[ti + 3] = 255

## getImageData(0, 0, w, h).data
func get_image_data() -> PackedByteArray:
	return data.duplicate()

## Godot Image (row 0 = top). For a CanvasTexture (flipY) store image().flip_y()'d, like prep_godot.py does for the oracle.
func image() -> Image:
	return Image.create_from_data(w, h, false, Image.FORMAT_RGBA8, data)
