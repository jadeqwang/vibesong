extends SceneTree
func _init():
	var r = PlaythruRng.new(77); print([r.next(), r.next(), r.next()])
	print(PlaythruRng.vnoise(3.7, -2.2, 5), " ", PlaythruRng.fbm(0.123, 4.56, 4, 21), " ", PlaythruRng.vnoise(1.5, 2.5, 0.75))
	quit()
