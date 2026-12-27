extends SceneTree
## The board of languages at the first start, one picture for each language lit:  godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/lang_board_shot.gd -- <out dir>


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	await process_frame
	var out: String = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	var loc: GDScript = load("res://autoload/Loc.gd")
	for code: String in loc.get("LANGS"):
		loc.call("set_language", code)
		var b: Control = (load("res://scenes/tutorial/StoryBoard.gd") as GDScript).new()
		root.add_child(b)
		b.call("languages", code)
		for i: int in range(20): await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/board_%s.png" % [out, code])
		b.queue_free()
		await process_frame
	quit()
