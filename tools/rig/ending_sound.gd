extends SceneTree
## The ending of the campaign with its sounds, for a movie: HERO=<hero id> godot --path <copy> --resolution 540x960 --fixed-fps 30 --write-movie <file>.avi -s res://tools/rig/ending_sound.gd
## STILLS=<dir>: a picture every second as well. BLADE_LANG=vi for the captions.
func _initialize() -> void: _go.call_deferred()
func _go() -> void:
	Loc.apply_env()
	for _i: int in 3: await process_frame
	root.get_node("AudioManager").call("play_music", "theme")
	var e: Ending = Ending.play(root, OS.get_environment("HERO"))
	var over: Array[bool] = [false]
	e.over.connect(func() -> void: over[0] = true)
	var n: int = 0
	var dir: String = OS.get_environment("STILLS")
	if not dir.is_empty(): DirAccess.make_dir_recursive_absolute(dir)
	while not over[0] and n < 4000:
		await process_frame
		n += 1
		if not dir.is_empty() and n % 30 == 0: root.get_texture().get_image().save_png("%s/%03d.png" % [dir, n / 30])
	for _i: int in 14: await process_frame
	print("ENDING %s frames %d" % [OS.get_environment("HERO"), n])
	quit()
