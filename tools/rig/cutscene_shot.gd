extends SceneTree
## A cutscene of data/cutscenes.json as frames (every second one), TAP=<n>: a tap n frames into each beat.
##   godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/cutscene_shot.gd -- <out dir> <night | legion | gate>
func _initialize() -> void: _go.call_deferred()
func _go() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(a[0])
	Loc.apply_env()
	await process_frame
	var c: Control = (load("res://scenes/tutorial/Cutscene.gd") as GDScript).new()
	c.call("open", a[1])
	root.add_child(c)
	var over: Array = []
	c.connect("finished", func(s: bool) -> void: over.append(s))
	var i: int = 0
	var step: int = int(OS.get_environment("STEP")) if OS.has_environment("STEP") else 2
	while over.is_empty() and i < 1500:
		await process_frame
		if c.get("stage") == null: continue
		i += 1
		if step > 0 and i % step == 0:
			var im: Image = root.get_viewport().get_texture().get_image()
			im.save_png("%s/%s_%04d.png" % [a[0], a[1], i / step])
	print("CUTSCENE %s %.1f s" % [a[1], i / 30.0])
	quit()
