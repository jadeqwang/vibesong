extends RefCounted
## Act-3 world module "turn_w": port of engine/src/scenes/act3/turn_props.js buildTurnProps (the act3.turn scene-local props,
## root group 'turnProps' at the origin) + makeDrawnStrip (act3/world/props.js) + act2/art.js grassTile / dirtTile +
## act1/kaizo_art.js cubeCanvas, with canvas textures through builders/act3/turn_canvas.gd (byte-identical to the oracle).
## Objects are at their BUILD-TIME transforms; turn.js moves / raises / scales them per frame (replayed from the oracle tracks).
##
## CHECKPOINT (status, verified): group "turn_props" = 116 objects = oracle 2122-2223 + 2233-2246 (every used turnProps object except
##   the voxelised sprite actors 2224-2232 = chute canopy / charlie / jade / max: PixelLab sprite frames picked at play time by turn.js
##   through Actor.voxel({pl: true}): not ported). geodiff ok for the 44 static objects; tools/turn_localdiff.py: all 116 bit-exact in
##   local space (pos / nrm / uv / index), materials match, all 25 canvas textures byte-identical to the oracle (switch faces: the
##   oracle holds the export-time state on / hit, the build-time 'off' face is native, all 12 faces built). Build ~70 ms.
##   NOTE: turn_canvas.gd is not part of the cache hash (native_world.gd hashes only the module file): after editing it, build
##   with --nocache or bump CANVAS_REV below.
const CANVAS_REV := 1

const Geo = preload("res://addons/playthru/world/geo.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const R = preload("res://addons/playthru/world/rng.gd")
const Proto = preload("res://builders/act3/proto.gd")
const Mat = preload("res://builders/act3/mat.gd")
const Tex = preload("res://builders/act3/tex.gd")
const Canvas = preload("res://builders/act3/turn_canvas.gd")

const GROUPS := ["turn_props"]

const STEP := {"x0": -26.0, "dx": 12.0, "w": 12, "bh": 5, "depth": 14.0}
const STROKE := {"len": 54.0, "n": 18, "th": 6}
const SEGS := [[-408.0, 240.0], [240.0, 352.0], [352.0, 552.0], [552.0, 664.0], [664.0, 1400.0]]
const SWITCH_X := [352.0, 552.0, 664.0, 720.0]
const SWITCH_Z := -36.0
const OUT := "#14121c"
const LAUNCH_PARTY := [54, 96, 138]   # act2/launch_set.js LAUNCH.party (max, charlie, jade), insertion order
const PW := 26
const GIZMO_BLUE := "#3d7bff"        # core/palette.js PAL.gizmoBlue
const DIG := {1: ["010", "110", "010", "010", "111"], 2: ["110", "001", "010", "100", "111"], 3: ["110", "001", "010", "001", "110"], 4: ["101", "101", "111", "001", "001"]}

# ------------------------------------------------------------------ canvases
static func graphite_brick(w: int, h: int, seed: int) -> Canvas:
	var c := Canvas.new(w, h)
	c.fill_rect(0, 0, w, h, "#2e2e33"); c.fill_rect(1, 1, w - 2, h - 2, "#6b6b72")
	c.fill_rect(1, 1, w - 2, 1, "#a4a4ac"); c.fill_rect(1, h - 2, w - 2, 1, "#55555c")
	var x := 2 + (seed % 3)
	while x < w - 2:
		c.fill_rect(x, 2 + ((x + seed) % 2), 1, maxi(1, h - 4), "#7e7e86"); x += 3
	return c

static func grass_tile(v: int) -> Canvas:
	var r := R.new(v + 3); var c := Canvas.new(16, 16)
	c.fill_rect(0, 0, 16, 16, "#5a3418"); c.fill_rect(0, 5, 16, 11, "#8a5428"); c.fill_rect(0, 15, 16, 1, "#5a3418")
	for i in 6:
		var x := floorf(r.next() * 14) + 1; var y := 7 + floorf(r.next() * 7)
		c.fill_rect(x, y, 2, 1, "#a8703a" if i % 2 else "#6e4220")
	c.fill_rect(0, 0, 16, 5, "#2f7a2a"); c.fill_rect(0, 0, 16, 2, "#5cc04a"); c.fill_rect(0, 2, 16, 1, "#3f9a36")
	for x in range(0, 16, 3): c.fill_rect(x + (v % 2), 5, 1, 1 + ((x + v) % 2), "#2f7a2a")
	c.fill_rect(0, 0, 16, 1, OUT)
	return c

static func dirt_tile(v: int) -> Canvas:
	var r := R.new(v + 11); var c := Canvas.new(16, 16)
	c.fill_rect(0, 0, 16, 16, "#8a5428")
	for i in 7:
		var x := floorf(r.next() * 14) + 1; var y := floorf(r.next() * 14) + 1
		c.fill_rect(x, y, 2, 1, "#a8703a" if i % 2 else "#6e4220")
	return c

static func strip_face() -> Canvas:
	var cv := Canvas.new(96, 64)
	for col in 6:
		var gx := col * 16; var k := ((int(floorf(gx / 16.0)) % 3) + 3) % 3
		cv.draw_canvas(grass_tile(k), gx, 0)
		for row in range(1, 4): cv.draw_canvas(dirt_tile((int(floorf(gx / 16.0)) + row) & 1), gx, row * 16)
	return cv

static func strip_top() -> Canvas:
	var top := Canvas.new(32, 32); var r := R.new(5)
	var pal := ["#5cc04a", "#3f9a36", "#4cae40", "#2f7a2a"]
	for y in 32:
		for x in 32:
			var a := r.next() * 4; var b := r.next()
			top.fill_rect(x, y, 1, 1, pal[int(floorf(a * b))])
	return top

static func switch_face(n: int, state: String) -> Canvas:
	var c := Canvas.new(18, 18)
	var face: Array = ["#3ad06a", "#8cffb0", "#1e8a43"] if state == "on" else (["#ffffff", "#ffffff", "#ffe14d"] if state == "hit" else ["#c42a3a", "#ff6a7a", "#7a1020"])
	c.fill_rect(0, 0, 18, 18, OUT); c.fill_rect(1, 1, 16, 16, face[0]); c.fill_rect(1, 1, 16, 2, face[1]); c.fill_rect(1, 15, 16, 2, face[2]); c.fill_rect(15, 1, 2, 16, face[2])
	for y in range(-4, 5): c.fill_rect(7, 9 + y, Proto.roundf_js((4 - absi(y)) * 1.3) + 1, 1, "#ff7a1a" if state == "hit" else "#ffffff")
	var rows: Array = DIG.get(n, DIG[1])
	for j in rows.size():
		var row: String = rows[j]
		for i in row.length():
			if row[i] == "1": c.fill_rect(2 + i, 3 + j, 1, 1, "#7a4a00" if state == "hit" else "#ffffff")
	return c

static func plate_on() -> Canvas:
	var c := Canvas.new(PW, 6)
	c.fill_rect(0, 2, PW, 4, OUT); c.fill_rect(1, 3, PW - 2, 3, "#6b6b72"); c.fill_rect(1, 3, PW - 2, 1, "#9a9aa2")
	c.fill_rect(3, 2, PW - 6, 2, "#ffe14d"); c.fill_rect(4, 2, 4, 1, "#ffffff")
	return c

static func wire_strip(width: int, n: int) -> Canvas:
	var c := Canvas.new(width, 1)
	for k in n: c.fill_rect(k * 3, 0, 2, 1, "#ffe14d")
	return c

## act1/kaizo_art.js cubeCanvas: isometric wireframe cube gizmo
static func cube_canvas(s: int, col: String, dashed: bool) -> Canvas:
	var o := int(Proto.roundf_js(s * 0.45))
	var c := Canvas.new(s + o + 1, s + o + 1)
	var F := [[0, o], [s, o], [s, o + s], [0, o + s]]; var B := []
	for p in F: B.append([p[0] + o, p[1] - o])
	var line := func(x0: float, y0: float, x1: float, y1: float) -> void:
		var n := maxf(absf(x1 - x0), absf(y1 - y0))
		for i in int(n) + 1:
			if dashed and (i >> 1) % 2: continue
			c.fill_rect(Proto.roundf_js(x0 + (x1 - x0) * i / n), Proto.roundf_js(y0 + (y1 - y0) * i / n), 1, 1, col)
	for i in 4:
		var j := (i + 1) % 4
		line.call(F[i][0], F[i][1], F[j][0], F[j][1]); line.call(B[i][0], B[i][1], B[j][0], B[j][1]); line.call(F[i][0], F[i][1], B[i][0], B[i][1])
	return c

# ------------------------------------------------------------------ helpers
const NEAREST := {"mag": "nearest", "mip": false, "wrap": "clamp", "matrix": [1, 0, 0, 0, 1, 0, 0, 0, 1]}

static func _tex(name: String, cv: Canvas, rec: Dictionary = NEAREST) -> String:
	Tex.put(name, cv.image(true), rec); return name

static func _obj(id: String, oracle: int, geo: Geo, matrix: Array, mat: Dictionary, cast: bool, recv: bool) -> Dictionary:
	return {"id": id, "oracle": oracle, "kind": "mesh", "geo": geo, "matrix": matrix, "mat": mat, "cast": cast, "recv": recv}

static func _std(o: Dictionary) -> Dictionary:   # turn_props.js std(): MeshStandard roughness 0.8 + patchPaint noPaint
	var d := {"roughness": 0.8, "noPaint": true}; d.merge(o, true); return Mat.std(d)

static func _basic(o: Dictionary) -> Dictionary:
	var m := Mat.basic(o); m["toneMapped"] = false; m["depthWrite"] = o.get("depthWrite", true); return m

static func ground_y(x: float, z: float) -> float:   # act3 build.js groundY = terrainHeight(-x, z)
	return Proto.terrain_height(-x, z)

# ------------------------------------------------------------------ build
static func build(group: String) -> Array:
	if group != "turn_props": push_error("unknown group " + group); return []
	var out := []; var I := M4.identity(); var k := 2122
	# ---- Jade's graphite steps (18 bricks) + the 一 stroke (18 segments); turn.js places them (build-time: origin)
	var brick_mat := _std({"map": _tex("turn_brick", graphite_brick(STEP.w, STEP.bh, 1)), "roughness": 0.55, "metalness": 0.15})
	var brick_geo := Geo.box(STEP.w, STEP.bh, STEP.depth)
	for c in 3:
		for j in 3 * (c + 1):
			out.append(_obj("turn_brick_%d_%d" % [c, j], k, brick_geo, I, brick_mat, true, true)); k += 1
	var seg_len: float = STROKE.len / STROKE.n
	var stroke_mat := _std({"map": _tex("turn_stroke", graphite_brick(6, STROKE.th, 2)), "roughness": 0.5, "metalness": 0.15})
	var stroke_geo := Geo.box(seg_len + 0.8, STROKE.th, STEP.depth)
	for i in STROKE.n:
		out.append(_obj("turn_stroke_%d" % i, k, stroke_geo, I, stroke_mat, true, true)); k += 1
	# (Max's 8 sound-wave planes: not used by the oracle export -> not built)
	# ---- causeway segments: makeDrawnStrip({x0, x1}) + far-end cap + cap top
	var face_name := _tex("turn_strip_face", strip_face(), {"mag": "nearest", "mip": true, "wrap": "repeat", "matrix": [1, 0, 0, 0, 1, 0, 0, 0, 1]})
	var top_cv := strip_top()
	var cap_mat := _std({"color": C3.hex("#6e4426"), "roughness": 0.95}); var ct_mat := _std({"color": C3.hex("#4cae40"), "roughness": 0.9})
	var depth := 64.0; var zf := 24.0; var zb := -24.0
	for s in SEGS.size():
		var x0: float = SEGS[s][0]; var x1: float = SEGS[s][1]; var L := x1 - x0; var cx := (x0 + x1) / 2.0
		var G := I   # segment group: build-time at the origin (turn.js raises / sinks it: y = 0 / -40)
		var mk := func(map: String) -> Dictionary: return Mat.std({"key": "drawnstrip", "noPaint": true, "roughness": 0.92, "map": map})
		for f in 2:
			var flip := f == 1; var geo := Geo.plane(L, depth)
			for i in geo.count(): geo.uv[i * 2] = ((geo.uv[i * 2] * L + x0 + 200.0) / 96.0) * (-1.0 if flip else 1.0)
			out.append(_obj("turn_seg%d_%s" % [s, "back" if flip else "front"], k, geo, M4.mul(G, M4.trs(cx, -depth / 2.0, zb if flip else zf, 0.0, PI if flip else 0.0, 0.0)), mk.call(face_name), true, true)); k += 1
		var rep := [L / 32.0, (zf - zb) / 32.0]
		var top_name := _tex("turn_strip_top_%d" % s, top_cv, {"mag": "nearest", "mip": true, "wrap": "repeat", "matrix": [rep[0], 0, 0, 0, rep[1], 0, 0, 0, 1]})
		out.append(_obj("turn_seg%d_top" % s, k, Geo.plane(L, zf - zb), M4.mul(G, M4.trs(cx, 0.0, (zf + zb) / 2.0, -PI / 2.0, 0.0, 0.0)), mk.call(top_name), false, true)); k += 1
		out.append(_obj("turn_seg%d_end" % s, k, Geo.plane(zf - zb, depth), M4.mul(G, M4.trs(x0, -depth / 2.0, 0.0, 0.0, -PI / 2.0, 0.0)), mk.call(face_name), false, false)); k += 1
		out.append(_obj("turn_seg%d_cap" % s, k, Geo.box(1, 64, 48), M4.mul(G, M4.translation(x1 - 0.5, -32.0, 0.0)), cap_mat, false, false)); k += 1
		out.append(_obj("turn_seg%d_captop" % s, k, Geo.box(1.4, 3, 48), M4.mul(G, M4.translation(x1 - 0.5, -1.5, 0.0)), ct_mat, false, false)); k += 1
	# ---- plaster lips around each sunken bay
	var lip_mat := _std({"color": C3.hex("#efe6d6"), "roughness": 0.9})
	for s in range(1, SEGS.size()):
		var x0: float = SEGS[s][0]; var x1: float = SEGS[s][1]
		for z in [-27.0, 27.0]:
			out.append(_obj("turn_lip%d_%d" % [s, int(z)], k, Geo.box(x1 - x0, 6, 6), M4.translation((x0 + x1) / 2.0, -3.0, z), lip_mat, true, true)); k += 1
		out.append(_obj("turn_lip%d_floor" % s, k, Geo.box(x1 - x0, 2, 60), M4.translation((x0 + x1) / 2.0, -64.0, 0.0), lip_mat, true, true)); k += 1
	# ---- far switches: pedestal + cap + ▶ cube (face texture per state: off at build time; hit / on built for the swaps)
	var ped_mat := _std({"color": C3.hex("#efe6d6"), "roughness": 0.85})
	for i in SWITCH_X.size():
		var n := i + 1
		for st in ["off", "hit", "on"]: _tex("turn_switch%d_%s" % [n, st], switch_face(n, st))
		var x: float = SWITCH_X[i]
		var G := M4.trs(x, maxf(-2.0, ground_y(x, SWITCH_Z)), SWITCH_Z, 0.0, -0.35, 0.0)
		out.append(_obj("turn_switch%d_ped" % n, k, Geo.box(12, 30, 12).translate(0, 15, 0), G, ped_mat, true, true)); k += 1
		out.append(_obj("turn_switch%d_cap" % n, k, Geo.box(17, 2, 17).translate(0, 31, 0), G, ped_mat, true, true)); k += 1
		out.append(_obj("turn_switch%d_cube" % n, k, Geo.box(21, 21, 21).translate(0, 43, 0), G, _basic({"map": "turn_switch%d_off" % n}), true, true)); k += 1
	# ---- Charlie's waypoint pings (group at the origin at build time; turn.js moves it onto its switch)
	var ping := C3.hex("#ffb02e")
	for i in SWITCH_X.size():
		out.append(_obj("turn_ping%d_dia" % i, k, Geo.octahedron(9, 0), M4.trs(0, 0, 0, 0, 0, 0, 1, 1.5, 1), _basic({"color": C3.mul(ping, 2.2)}), false, false)); k += 1
		out.append(_obj("turn_ping%d_ring" % i, k, Geo.torus(14, 1.3, 6, 32), M4.trs(0, 0, 0, PI / 2.0, 0, 0), _basic({"color": C3.mul(ping, 1.8), "transparent": true, "depthWrite": false}), false, false)); k += 1
		out.append(_obj("turn_ping%d_pil" % i, k, Geo.cylinder(1.3, 1.3, 1, 8, 1, true).translate(0, 0.5, 0), I, _basic({"color": C3.mul(ping, 1.5), "transparent": true, "opacity": 0.55, "blending": 2, "depthWrite": false}), false, false)); k += 1
	# ---- 2224-2232: chute canopy / charlie / jade / max voxel actors (PixelLab sprite frames): NOT ported
	k = 2233
	for i in 4:
		out.append(_obj("turn_string%d" % i, k, Geo.cylinder(0.35, 0.35, 1, 4).translate(0, 0.5, 0), I, _std({"color": C3.hex("#5a3a18")}), false, false)); k += 1
	# ---- Act II launch set: pressed plates + yellow-tick wire strips (flat alpha-tested cards on the strip's front face)
	var flat_mat := func(map: String) -> Dictionary: return _basic({"map": map, "transparent": true, "alphaTest": 0.5, "depthWrite": false})
	for i in LAUNCH_PARTY.size():
		var gx: int = LAUNCH_PARTY[i]
		var pn := _tex("turn_plate%d" % i, plate_on())
		out.append(_obj("turn_plate%d" % i, k, Geo.plane(PW, 6), M4.translation(gx - 200.0, -4.0 + 3.0, 24.6), flat_mat.call(pn), false, false)); k += 1
		var x0 := gx + PW / 2; var x1 := 186; var n := maxi(1, int(floorf((x1 - x0) / 3.0)))
		var wn := _tex("turn_wire%d" % i, wire_strip(x1 - x0, n))
		out.append(_obj("turn_wire%d" % i, k, Geo.plane(x1 - x0, 1), M4.translation((x0 + x1) / 2.0 - 200.0, -2.0 - i + 0.5, 24.6), flat_mat.call(wn), false, false)); k += 1
	# ---- the four 2D wireframe gizmo cubes (turn.js places them)
	var sizes := [20, 16, 24, 18]
	for i in 4:
		var cv := cube_canvas(sizes[i], GIZMO_BLUE, i % 2 == 1)
		out.append(_obj("turn_cube2d_%d" % i, k, Geo.plane(cv.w, cv.h), I, flat_mat.call(_tex("turn_cube2d_%d" % i, cv)), false, false)); k += 1
	return out
