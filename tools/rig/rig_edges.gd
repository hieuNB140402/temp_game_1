extends SceneTree
## Which clips of a rig reach the edge of its own picture (RigView) and are cut there: -- <unit id> [form]. One line a clip that does: how much of each side, and when.
func _initialize() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	await process_frame
	var rv := RigView.new(); root.add_child(rv); rv.position = Vector2(540, 900)
	rv.setup("res://assets/sprites/units/%s/rig/rig.json" % a[0])
	var anims: Dictionary = rv.rig.meta["anims"] as Dictionary
	for c: String in anims.keys():
		if a.size() > 1: RigForm.wear(rv.rig, a[1])
		rv.rig.play(c, 0.0)
		var most: Array = [0, 0, 0, 0]; var when: Array = [0.0, 0.0, 0.0, 0.0]
		for i: int in range(int(float((anims[c] as Dictionary).get("duration", 1.0)) * 15.0)):
			await process_frame
			if rv.rig.current != c: break
			var im: Image = rv._vp.get_texture().get_image()
			var s: int = im.get_width()
			for e: int in range(4):
				var strip: Image = im.get_region([Rect2i(0, 0, s, 1), Rect2i(0, s - 1, s, 1), Rect2i(0, 0, 1, s), Rect2i(s - 1, 0, 1, s)][e])
				if strip.is_invisible(): continue
				var n: int = 0
				for k: int in range(0, s, 4): if strip.get_pixel(k if e < 2 else 0, 0 if e < 2 else k).a > 0.05: n += 4
				if n > int(most[e]): most[e] = n; when[e] = rv.rig.time
		if most.max() > 0: print("CUT %s %s: top %d (%.2f) bottom %d (%.2f) left %d (%.2f) right %d (%.2f)" % [a[0], c, most[0], when[0], most[1], when[1], most[2], when[2], most[3], when[3]])
	print("DONE ", anims.size())
	quit()
