extends RefCounted
## (db) DANCE BATTLE world-side stand-ins (engine/checkpoints/native_battle_world.md "DANCE"): the menu battle's world_bt export draws the
## giant pencil (props.js P.pencil, 5 meshes, from 118.40), the flowers on 开 (P.petals) and the conversion sparks (P.sparks) from its tracks /
## bursts.json. The dance battle has none of them before 119.0: these native objects are mapped onto those export records
## (tools/db_maps.sh -> out/native_map_world_bt.json) so the export's own copies are replaced, and db_bhv keeps them hidden.
## Geometry is a placeholder (never shown). Not in an export ("t_on"): hidden.
const Geo = preload("res://addons/playthru/world/geo.gd")
const M4 = preload("res://addons/playthru/world/m4.gd")
const Mat = preload("res://builders/act3/mat.gd")

const GROUPS := ["db_hide"]
const IDS := ["db_hide_pencil0", "db_hide_pencil1", "db_hide_pencil2", "db_hide_pencil3", "db_hide_pencil4", "db_hide_petals", "db_hide_sparks"]

static func build(group: String) -> Array:
	if group != "db_hide": return []
	var out := []
	for id in IDS:
		out.append({"id": id, "oracle": -1, "kind": "mesh", "geo": Geo.box(0.01, 0.01, 0.01), "matrix": M4.identity(), "mat": Mat.basic({"color": [1.0, 1.0, 1.0]}),
			"cast": false, "recv": false, "t_on": true})
	return out
