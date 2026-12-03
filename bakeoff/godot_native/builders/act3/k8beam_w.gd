extends RefCounted
## Act-3 world module "k8beam": k08b.js's art-directed SUNBEAM (engine/src/scenes/act3/world/k08b.js beamAt; engine/checkpoints/
## native_drop_a2_world.md): a soft additive open cone (fresnel core, streaked along its length) placed per frame from the camera and
## the shot's target, entering from the upper left. On in act3.drop only where the r5 shot asks for it (beam 1: the LZ insert on Max
## and A3 FUNCTIONS!, BEAMS [89.95, 91.085] ramps); the behaviour (drop_bhv.gd sunbeam()) writes its matrix + uAmt per frame.
## Oracle: bakeoff/drop_oracle/world_a2 record 2484 (k08b_ground/Mesh, ShaderMaterial sh3; not drawable by the oracle path).
const Geo = preload("res://addons/playthru/world/geo.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const GROUPS := ["k8beam"]

static func build(group: String) -> Array:
	if group != "k8beam": return []
	# CylinderGeometry(0.35, 1, 1, 40, 1, true).translate(0, -0.5, 0).rotateX(-PI / 2); uv.y = position.z (apex end at z = 0, axis +z)
	var g := Geo.cylinder(0.35, 1.0, 1.0, 40, 1, true).translate(0.0, -0.5, 0.0).rotate_x(-PI / 2.0)
	for i in g.pos.size() / 3: g.uv[i * 2 + 1] = g.pos[i * 3 + 2]
	var m := {"type": "ShaderMaterial", "side": 2, "transparent": true, "opacity": 1.0, "depthWrite": false, "blending": 2, "alphaTest": 0.0, "vertexColors": false,
		"toneMapped": false, "key": "k8beam", "shader": "k8beam", "shader_src": "res://builders/act3/k8beam.gdshader", "uniforms": {"uCol": [1.0, 0.9, 0.76], "uAmt": 0.0}}
	return [{"id": "k8beam", "oracle": -1, "oracle_drop": -1, "kind": "mesh", "geo": g, "matrix": M4.identity(), "mat": m, "cast": false, "recv": false,
		"noAO": true, "renderOrder": 5, "t_on": 86.385, "hidden": true, "anim": "k08b beamAt: matrix = lookAt cone from bs to be, scale (0.16 d, 0.16 d, L); uAmt 0.9 a"}]
