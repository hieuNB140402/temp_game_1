extends SceneTree
## Plays a rig animation in real time (so particles simulate) and saves a PNG at each requested elapsed time. GPU window, --resolution 512x512.
## godot --path . --resolution 512x512 -s tools/rig/preview_play.gd -- <rig.json> <anim> <out_prefix> <t0,t1,...>

func _initialize() -> void:
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var bg := ColorRect.new()
	bg.color = Color(0.27, 0.27, 0.32)
	bg.size = Vector2(512, 512)
	root.add_child(bg)
	var rv := RigView.new()
	rv.position = Vector2(256, 488)
	root.add_child(rv)
	if not rv.setup(args[0]):
		print("RIG LOAD FAILED")
		quit()
		return
	var times: PackedStringArray = args[3].split(",")
	var k: int = 0
	rv.rig.play(args[1], 0.0)
	var t0: int = Time.get_ticks_msec()
	while k < times.size():
		await process_frame
		if float(Time.get_ticks_msec() - t0) / 1000.0 >= float(times[k]):
			root.get_viewport().get_texture().get_image().save_png("%s_%02d.png" % [args[2], k])
			k += 1
	print("PREVIEWDONE ", k)
	quit()
