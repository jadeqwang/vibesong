extends RefCounted
## Act-3 STAGE world props, native (engine/checkpoints/native_stage_world.md): props.js "rap: SYNTAX books" (P.books, six textbooks the
## bugs cast at 110.41). Each book group = a box body (BoxGeometry(44, h, 14).translate(-22, h / 2, 0), materials [pages, cover, pages,
## pages, cover, cover] -> two native objects: _cover (faces -x, +z, -z) and _pages (+x, +y, -y)) + two title labels (PlaneGeometry(36, 9),
## MeshBasic, the props.js textTexture canvas: data/st/book_label_<i>.png, read back from the world_st export by tools/st_maps.sh).
## Object matrices = the part's LOCAL matrix in its book group (st_bhv.gd poses the group: placeBooks / bookPose). Not in any export
## but world_st (tools/st_maps.sh maps _cover / _lab0 / _lab1 onto the oracle book records): "t_on" = hidden unless a behaviour shows it.
const Geo = preload("res://addons/playthru/world/geo.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const C3 = preload("res://addons/playthru/world/color3.gd")
const Mat = preload("res://builders/act3/mat.gd")
const Tex = preload("res://builders/act3/tex.gd")

const GROUPS := ["st_books"]
const TITLES := [["SYNTAX", "#b8442e"], ["语法", "#2e5ab8"], ["{ ; }", "#3c8a4a"], ["GRAMMAR", "#8a3cb8"], ["语法书", "#b88a2e"], ["MANUAL", "#2e8ab8"]]
const W := 44.0
const D := 14.0
const LABEL_REC := {"srgb": true, "flipY": true, "wrapS": "clamp", "wrapT": "clamp", "mag": "linear", "min": "linear", "mip": true, "matrix": [1, 0, 0, 0, 1, 0, 0, 0, 1]}

static func book_h(i: int) -> float: return 66.0 - (i % 3) * 6.0

static func build(group: String) -> Array:
	if group != "st_books": return []
	var out := []
	for i in 6:
		var h := book_h(i)
		var cover := Mat.std({"color": C3.hex(TITLES[i][1]), "roughness": 0.7, "plaster": 0xefe7d6}); cover["ud"] = {"plaster": 0xefe7d6}
		var pages := Mat.std({"color": C3.hex("#f7f0de"), "roughness": 0.9, "plaster": 0xf7f2e8}); pages["ud"] = {"plaster": 0xf7f2e8}
		out.append(_obj("st_book%d_cover" % i, _faces(Geo.box(W, h, D).translate(-W / 2.0, h / 2.0, 0.0), [1, 4, 5]), M4.identity(), cover, true, true))
		out.append(_obj("st_book%d_pages" % i, _faces(Geo.box(W, h, D).translate(-W / 2.0, h / 2.0, 0.0), [0, 2, 3]), M4.identity(), pages, true, true))
		var tex := _label_tex(i)
		for s in 2:
			var lab := Mat.basic({"map": tex, "transparent": true}); lab["depthWrite"] = false
			var m := M4.translation(-W / 2.0, h * 0.62, D / 2.0 + 0.3) if s == 0 else M4.mul(M4.translation(-W / 2.0, h * 0.62, -D / 2.0 - 0.3), M4.rot_y(PI))
			var o := _obj("st_book%d_lab%d" % [i, s], Geo.plane(36.0, 9.0), m, lab, false, false); o["noAO"] = true
			out.append(o)
	return out

static func _obj(id: String, geo: Geo, matrix: Array, mat: Dictionary, cast: bool, recv: bool) -> Dictionary:
	return {"id": id, "oracle": -1, "kind": "mesh", "geo": geo, "matrix": matrix, "mat": mat, "cast": cast, "recv": recv, "t_on": true}

## keep only the given box faces (BoxGeometry order px, nx, py, ny, pz, nz: 6 indices each)
static func _faces(g: Geo, keep: Array) -> Geo:
	var idx := PackedInt32Array()
	for f in keep: idx.append_array(g.idx.slice(f * 6, f * 6 + 6))
	g.idx = idx
	return g

static func _label_tex(i: int) -> String:
	var name := "st_book_label%d" % i
	var p := ProjectSettings.globalize_path("res://data/st/book_label%d.png" % i)
	if FileAccess.file_exists(p): Tex.put(name, Image.load_from_file(p), LABEL_REC)
	else: push_error("[st_w] missing %s (tools/st_maps.sh)" % p)
	return name
