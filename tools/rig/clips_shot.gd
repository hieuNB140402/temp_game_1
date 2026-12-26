extends SceneTree
## Every clip of a rig side by side, drawn by the game's own RigView: -- <out dir> <unit id> [clip,...]   (each clip once, then idle; a frame every 2 ticks)
func _initialize() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	await process_frame
	var bg := ColorRect.new(); bg.color = Color(0.36, 0.38, 0.41); bg.size = Vector2(4000, 4000); root.add_child(bg)
	var path: String = "res://assets/sprites/units/%s/rig/rig.json" % a[1]
	var names: PackedStringArray = a[2].split(",") if a.size() > 2 else PackedStringArray()
	var list: Array[RigView] = []
	for i: int in range(names.size()):
		var rv: RigView = RigView.attach(root, path)
		rv.position = Vector2(200 + 330 * (i % 4), 500 + 520 * (i / 4))
		if OS.has_environment("BARE"):
			for q: String in ["gown"]: rv.rig.sprite(q).self_modulate.a = 0.0
		list.append(rv); rv.rig.play("idle")
	for i: int in range(60): await process_frame
	for i: int in range(names.size()):
		list[i].rig.play(names[i])
		list[i].rig.animation_finished.connect(func(n: String) -> void: if n != "defeated": list[i].rig.play("idle"))
	for f: int in range(170):
		await process_frame
		if f % 2 == 0: root.get_viewport().get_texture().get_image().save_png("%s/f_%03d.png" % [a[0], f / 2])
	quit()
