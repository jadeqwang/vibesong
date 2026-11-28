extends RefCounted
## Native material specs for the act-3 world, in the same dict format as the oracle export's material records
## (bakeoff/godot_look/tools/export_world.mjs matRec) so native_main.gd builds both through one path.
## Mirrors three.js MeshStandardMaterial defaults + materials.js triplanarMaterial + paint.js patchPaint (with the
## engine's --look k08b --r5 flags on: key gets |act3paint|k8 and |r5cull for paintable world materials).
##   Mat.std({tri = {tex = "rock", scale, bump, roughVar}, color = [r,g,b] linear, roughness, vertexColors, plaster = 0xRRGGBB, noPaint})

const C3 = preload("res://addons/playthru/world/color3.gd")

static func paint_uniforms(plaster: int, no_paint: bool) -> Dictionary:
	var ls := []
	for i in 8: ls.append([0.0, 0.0, 0.0, -1.0])
	return {"uPlaster": C3.hex(plaster), "uNoPaint": 1 if no_paint else 0, "uLS": ls, "uLSW": 30, "uLY": [0, 0], "uLAll": 0,
		"uCapA": [0, 0, 0, -1], "uCapB": [0, 0, 0], "uGlow": 0, "uGlowC": [1, 1, 1]}

## MeshStandardMaterial (+ triplanar when o.tri) + patchPaint
static func std(o: Dictionary) -> Dictionary:
	var vc: bool = o.get("vertexColors", false)
	var no_paint: bool = o.get("noPaint", false)
	var base := "obc"
	if o.has("tri"): base = "triplanarvc" if vc else "triplanar"
	if o.has("key"): base = o["key"]
	var key := base + "|act3paint" + ("|hero" if o.get("hero", false) else "") + "|k8" + ("" if no_paint or o.get("hero", false) else "|r5cull")
	var m := {"type": "MeshStandardMaterial", "side": o.get("side", 0), "transparent": o.get("transparent", false), "opacity": o.get("opacity", 1.0),
		"alphaTest": o.get("alphaTest", 0.0), "blending": 1, "vertexColors": vc, "key": key,
		"color": o.get("color", [1.0, 1.0, 1.0]), "emissive": o.get("emissive", [0.0, 0.0, 0.0]), "emissiveIntensity": 1.0,
		"roughness": o.get("roughness", 1.0), "metalness": o.get("metalness", 0.0),
		"paint": paint_uniforms(o.get("plaster", 0xe9e3d6), no_paint)}
	if o.has("tri"): m["tri"] = o["tri"].duplicate()
	if o.has("map"): m["map"] = o["map"]
	return m

## MeshBasicMaterial (unlit; no paint patch)
static func basic(o: Dictionary) -> Dictionary:
	var m := {"type": "MeshBasicMaterial", "side": o.get("side", 0), "transparent": o.get("transparent", false), "opacity": o.get("opacity", 1.0),
		"alphaTest": o.get("alphaTest", 0.0), "blending": o.get("blending", 1), "vertexColors": o.get("vertexColors", false), "key": "obc",
		"color": o.get("color", [1.0, 1.0, 1.0])}
	if o.has("map"): m["map"] = o["map"]
	return m
