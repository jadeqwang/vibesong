extends SceneTree
func _init():
	for h in ["max", "charlie"]:
		var doc = GLTFDocument.new(); var st = GLTFState.new()
		doc.append_from_file(ProjectSettings.globalize_path("res://") + "../common/characters/%s.glb" % h, st)
		var sc = doc.generate_scene(st)
		var sk: Skeleton3D = sc.find_children("*", "Skeleton3D", true, false)[0]
		print("== ", h, " skel xform ", sk.global_transform if sk.is_inside_tree() else sk.transform)
		for s in ["Left", "Right"]:
			var g = func(n): return sk.get_bone_global_rest(sk.find_bone(s + n))
			var w = g.call("Hand").origin; var i1 = g.call("HandIndex1").origin; var m1 = g.call("HandMiddle1").origin; var p1 = g.call("HandPinky1").origin
			var d = (m1 - w).normalized(); var a = (i1 - p1).normalized()
			var n = a.cross(d) if s == "Right" else d.cross(a)
			print(s, " wrist ", w, " d ", d, " a ", a, " palm n ", n.normalized(), " handlen ", (m1 - w).length(), " T1 ", g.call("HandThumb1").origin, " T3 ", g.call("HandThumb3").origin, " I3 ", g.call("HandIndex3").origin)
			print("   arm ", g.call("Arm").origin, " fore ", g.call("ForeArm").origin, " hand basis ", g.call("Hand").basis)
		for n in ["Hips", "Spine", "Spine1", "Spine2", "Neck", "LeftShoulder", "LeftArm", "Spring_Cap1"]:
			if sk.find_bone(n) >= 0: print("  ", n, " ", sk.get_bone_global_rest(sk.find_bone(n)).origin)
	quit()
