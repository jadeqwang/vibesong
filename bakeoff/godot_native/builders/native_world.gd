extends RefCounted
## Native world front door: builds world groups with the GDScript builders and caches the result (cache/world/<group>.bin +
## .json), keyed by a hash of every builder source file, so renders load in seconds and rebuild only when a builder changes.
##   NW.objects(["meadow", "tufts"]) -> Array of object dicts (see builders/act3/act3_world.gd)
##   NW.save_dump(objs, path)        -> raw geometry dump for tools/geodiff.py (parity vs the engine)

const Geo = preload("res://addons/playthru/world/geo.gd")
const W3 = preload("res://builders/act3/act3_world.gd")

static var _hash := {}

## cache key of a group: the generic addon helpers + the shared act-3 files + the group's module file
static func src_hash(group: String = "") -> String:
	var mod := W3.module_of(group) if group != "" else ""
	if _hash.has(mod): return _hash[mod]
	var ctx := HashingContext.new(); ctx.start(HashingContext.HASH_MD5)
	var files := []
	for f in Array(DirAccess.get_files_at("res://addons/playthru/world")):
		if f.ends_with(".gd"): files.append("res://addons/playthru/world".path_join(f))
	files.sort(); files.append_array(W3.SHARED); files.append("res://builders/native_world.gd")
	if mod != "":
		files.append("res://builders/act3/%s.gd" % mod)
		var pres := [mod.split("_")[0] + "_"]   # module helpers (turn_canvas.gd, props_*.gd, ...)
		if mod == "compose_w": pres.append("detail_")   # compose.js imports detail.js
		var extra := []
		for f in Array(DirAccess.get_files_at("res://builders/act3")):
			for pre in pres:
				if f.begins_with(pre) and (f.ends_with(".gd") or f.ends_with(".json")) and f != mod + ".gd": extra.append("res://builders/act3/" + f)
		extra.sort(); files.append_array(extra)
	for f in files: ctx.update(FileAccess.get_file_as_bytes(f))
	_hash[mod] = ctx.finish().hex_encode().substr(0, 12)
	return _hash[mod]

static func all_groups() -> Array:
	return W3.groups()

static func objects(groups: Array, use_cache: bool = true) -> Array:
	var out := []
	for g in groups:
		var t0 := Time.get_ticks_msec()
		var path := ProjectSettings.globalize_path("res://cache/world/%s" % g)
		var objs = null
		if use_cache: objs = _load(path, src_hash(g))
		var how := "cache"
		if objs == null:
			objs = W3.build(g); how = "built"
			DirAccess.make_dir_recursive_absolute(path.get_base_dir())
			if objs.size() > 0: _save(objs, path, src_hash(g))
		print("[native] group %s: %d objects, %s in %d ms" % [g, objs.size(), how, Time.get_ticks_msec() - t0])
		out.append_array(objs)
	return out

# ------------------------------------------------------------------ serialisation
const ARRS := ["pos", "nrm", "uv", "col"]

static func _save(objs: Array, path: String, h: String) -> void:
	var meta := []; var f := FileAccess.open(path + ".bin", FileAccess.WRITE); var off := 0
	for o in objs:
		var m := {}
		for k in o.keys():
			if k in ["geo", "inst_xf", "inst_col"]: continue
			m[k] = o[k]
		var g: Geo = o["geo"]; var sec := {}
		for a in ARRS:
			var b: PackedByteArray = g.get(a).to_byte_array(); sec[a] = [off, b.size()]; f.store_buffer(b); off += b.size()
		var bi := g.idx.to_byte_array(); sec["idx"] = [off, bi.size()]; f.store_buffer(bi); off += bi.size()
		for a in ["inst_xf", "inst_col"]:
			if o.has(a):
				var b: PackedByteArray = o[a].to_byte_array(); sec[a] = [off, b.size()]; f.store_buffer(b); off += b.size()
		m["sec"] = sec; m["indexed"] = g.indexed; m["nrm_i8"] = g.nrm_i8
		meta.append(m)
	f.close()
	var jf := FileAccess.open(path + ".json", FileAccess.WRITE); jf.store_string(JSON.stringify({"hash": h, "objs": meta})); jf.close()

static func _load(path: String, h: String):
	if not FileAccess.file_exists(path + ".json") or not FileAccess.file_exists(path + ".bin"): return null
	var j = JSON.parse_string(FileAccess.get_file_as_string(path + ".json"))
	if j == null or j.get("hash", "") != h: return null
	var bytes := FileAccess.get_file_as_bytes(path + ".bin"); var out := []
	for m in j["objs"]:
		var o: Dictionary = m.duplicate(); var sec: Dictionary = o["sec"]; o.erase("sec")
		var g := Geo.new(); g.indexed = o["indexed"]; g.nrm_i8 = o["nrm_i8"]
		for a in ARRS:
			g.set(a, bytes.slice(sec[a][0], sec[a][0] + sec[a][1]).to_float32_array())
		g.idx = bytes.slice(sec["idx"][0], sec["idx"][0] + sec["idx"][1]).to_int32_array()
		o["geo"] = g
		for a in ["inst_xf", "inst_col"]:
			if sec.has(a): o[a] = bytes.slice(sec[a][0], sec[a][0] + sec[a][1]).to_float32_array()
		o["oracle"] = int(o.get("oracle", -1))
		out.append(o)
	return out

## parity dump: same layout as the cache (tools/geodiff.py reads <path>.json + <path>.bin)
static func save_dump(objs: Array, path: String) -> void:
	_save(objs, path, "dump")
