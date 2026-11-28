extends RefCounted
## Act-3 world module "chute_w": the voxelised sprite actors of engine/src/scenes/act3/turn_props.js buildTurnProps
## (Charlie's hat parachute + the dangling chain): voxActor(strip, name, scale) = new Actor(lib, {pose: strip}).voxel({scale,
## material: heroMat(), depth: DEPTH, figure: false, pl: true}) under --art2d pl, i.e. core/sprites.js Actor.voxel's PixelLab
## path: the PixelLab frame at texel resolution (core/art2d.js loadEntry/stripOf: hard alpha, manifest anchor) -> distToEdge8 ->
## pillow (DEPTH) -> meshVoxelGrid (ao 0.32), voxel size scale / 2. The voxeliser itself is generic:
## addons/playthru/world/sprite_voxel.gd (PlaythruSpriteVoxel); this file only resolves the art2d manifests and the frame list.
##
##   group "turn_chute" = oracle 2224-2232:
##     canopy  charlie_prop_parachute  (props_hi strip, scale 1.25)  frames 1, 0     -> 2224, 2225
##     charlie charlie_parachute_carry (anim_manifest, charlie_v3)    frames 2, 0, 1  -> 2226-2228
##     jade    jade_dangle             (anim_manifest, jade_v4)       frames 0, 1     -> 2229, 2230
##     max     max_dangle              (anim_manifest, max_v2)        frames 1, 0     -> 2231, 2232
##   Frames are built lazily by the scene (g.set from turn.js); the export holds them in creation order. Which frame each oracle
##   mesh is was matched once by vertex count (FRAMES below). The carry's art2d FX (the canopy at 'hands') is skipped by
##   Actor.voxel (fx.spec.at === 'hands': the canopy is the scene's own voxActor above). Group matrices = turn.js (dyn).
## Verify: build_world.gd --groups turn_chute --dump out/geo/chute ; tools/props_geodiff.py out/geo/chute

const SV = preload("res://addons/playthru/world/sprite_voxel.gd")
const Mat = preload("res://builders/act3/mat.gd")

const GROUPS := ["turn_chute"]
const PL := "res://../../assets/sprites/pixellab/"
const DEPTH := {"baseDepth": 3.0, "depthPerPixel": 2.2, "maxDepth": 18.0}
const IDENT := [1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0]
## [actor, strip, scale, [[frame, oracle], ...]]
const FRAMES := [
	["canopy", "charlie_prop_parachute", 1.25, [[1, 2224], [0, 2225]]],
	["charlie", "charlie_parachute_carry", 1.0, [[2, 2226], [0, 2227], [1, 2228]]],
	["jade", "jade_dangle", 1.0, [[0, 2229], [1, 2230]]],
	["max", "max_dangle", 1.0, [[1, 2231], [0, 2232]]],
]

static func _abs(p: String) -> String: return ProjectSettings.globalize_path(PL + p)

## art2d loadPixelLab, reduced to the primary (east) entry of one old strip: layers BUILTIN < props_hi < anim_manifest, a later
## layer naming the strip replaces the earlier ones. (BUILTIN / eraser layers hold none of the chute strips.)
static func pl_entry(strip: String) -> Dictionary:
	var hit := {}
	var pj = JSON.parse_string(FileAccess.get_file_as_string(_abs("props_hi/props_manifest.json")))
	if pj is Dictionary:
		for p in pj.get("props", []):
			if p is Dictionary and p.get("file") and str(p.get("old_strip", p.get("name", ""))) == strip:
				hit = {"strip": "props_hi/" + str(p.file), "frames": p.get("frames"), "frame_w": p.get("frame_w"), "anchor": p.get("anchor")}
	var aj = JSON.parse_string(FileAccess.get_file_as_string(_abs("anim_manifest.json")))
	var ents: Array = aj if aj is Array else aj.get("entries", [])
	var found := {}
	for e in ents:
		if e is Dictionary and str(e.get("old_strip", "")) == strip and (e.has("src") or e.has("files") or e.has("strip")): found[str(e.get("dir", ""))] = e
	if not found.is_empty():
		var prim: Dictionary = found.get("east", found.get("north", found.get("south", found.values()[0])))
		hit = prim
	return hit

## loadEntry + stripOf: one strip image, a file list, or src/frame_NNN.png
static func load_pl(strip: String) -> Dictionary:
	var e := pl_entry(strip)
	if e.is_empty(): push_error("chute_w: no PixelLab entry for " + strip); return {}
	var files := []
	if e.get("strip"): files = [_abs(str(e.strip))]
	elif e.get("files"): for f in e.files: files.append(_abs(str(f)))
	else: for i in int(e.frames): files.append(_abs("%s/frame_%03d.png" % [e.src, i]))
	var o := {"anchor": e.get("anchor")}
	if e.get("strip"):
		o["strip"] = true
		if e.get("frames"): o["frames"] = int(e.frames)
		if e.get("frame_w"): o["frame_w"] = int(e.frame_w)
	return SV.load_strip(files, o)

## turn_props heroMat(): MeshStandardMaterial white, roughness 0.75, patchPaint(noPaint, hero); Actor.voxel sets vertexColors
static func hero_mat() -> Dictionary:
	var m := Mat.std({"roughness": 0.75, "noPaint": true, "hero": true, "vertexColors": true})
	m["key"] += "|r5hero"; m["ud"] = {"noPaint": true}
	return m

static func build(group: String) -> Array:
	if group != "turn_chute": return []
	var out := []
	for a in FRAMES:
		var rec := load_pl(a[1]); var mat := hero_mat()
		for fo in a[3]:
			var geo := SV.frame_mesh(SV.strip_frame(rec, fo[0]), null, {"scale": a[2], "den": 2, "depth": DEPTH, "ao": 0.32})
			out.append({"id": "%s_f%d" % [a[0], fo[0]], "oracle": fo[1], "kind": "mesh", "geo": geo, "matrix": IDENT.duplicate(),
				"mat": mat, "cast": true, "recv": true, "dyn": true})
	return out
