extends SceneTree
func dump(n, d=0):
	var s = "  ".repeat(d) + n.name + " <" + n.get_class() + ">"
	if n is Node3D: s += " " + str(n.transform.origin) + " s=" + str(n.scale)
	print(s)
	if n is Skeleton3D:
		var names = []
		for i in n.get_bone_count(): names.append(n.get_bone_name(i))
		print("    bones:", names)
	if n is AnimationPlayer:
		for a in n.get_animation_list():
			var A = n.get_animation(a)
			print("    anim ", a, " len ", A.length, " tracks ", A.get_track_count(), " t0 ", A.track_get_path(0))
	for c in n.get_children(): dump(c, d+1)
func _init():
	for p in OS.get_cmdline_user_args():
		var doc = GLTFDocument.new(); var st = GLTFState.new()
		var err = doc.append_from_file(p, st)
		print("== ", p, " err ", err)
		var sc = doc.generate_scene(st)
		dump(sc)
	quit()
