extends SkeletonModifier3D
# Runs after the spring simulator (added as the skeleton's last modifier child): records the final, post-spring bone poses.
var poses: Array = []
var calls := 0
func _process_modification_with_delta(_delta: float) -> void:
	_grab()
func _process_modification() -> void:
	_grab()
func _grab() -> void:
	calls += 1
	var skel := get_skeleton()
	if skel == null: return
	var out := []
	for i in skel.get_bone_count():
		var t := skel.global_transform * skel.get_bone_global_pose(i)
		var b := t.basis
		out.append([b.x.x, b.x.y, b.x.z, b.y.x, b.y.y, b.y.z, b.z.x, b.z.y, b.z.z, t.origin.x, t.origin.y, t.origin.z])
	poses = out
