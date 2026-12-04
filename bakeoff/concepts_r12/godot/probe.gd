extends SceneTree
# headless: hips positions of the battle cast + bug dancers at a few song times (to lay the set out round them)
func _init():
	var C = load("res://addons/playthru/character/character.gd")
	var root := Node3D.new(); get_root().add_child(root)
	var cfgs := []
	for h in ["max", "charlie", "jade"]: cfgs.append("/home/jade/Documents/vibesong/bakeoff/act3_cast/cast_db1/%s.json" % h)
	for b in ["firefly", "ladybug", "beetle", "moth", "caterpillar", "cat1", "cat4"]: cfgs.append("/home/jade/Documents/vibesong/bakeoff/act3_cast/cast_db1_bugs/%s.json" % b)
	var S := []
	for c in cfgs:
		var s = C.new(); root.add_child(s); s.load_config(c); S.append(s)
	await process_frame
	for t in [110.5, 112.0, 113.7, 115.3, 116.9, 118.0, 118.9]:
		var line := "t %.1f:" % t
		for s in S:
			s.pose_at(t)
			var hp: Vector3 = s.skel.global_transform * s.skel.get_bone_global_pose(s.skel.find_bone("Hips")).origin
			line += "  %s(%.2f,%.2f,%.2f)" % [s.id, hp.x, hp.y, hp.z]
		print(line)
	quit()
