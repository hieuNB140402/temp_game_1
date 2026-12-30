extends SceneTree
## The game's name on the splash: -- <out png>
func _initialize() -> void:
	await process_frame
	var s: Control = (load("res://scenes/boot/Splash.tscn") as PackedScene).instantiate() as Control
	root.add_child(s); s.call("show_part", 0.6)
	for _i: int in 10: await process_frame
	root.get_texture().get_image().save_png(OS.get_cmdline_user_args()[0]); quit()
