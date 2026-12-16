extends SceneTree
## Renders poses of a rig animation to PNGs for review (GPU window, --resolution 512x512).
## godot --path . --resolution 512x512 -s tools/rig/preview_rig.gd -- <rig.json> <anim> <out_prefix> <t0,t1,...>

func _initialize() -> void:
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED   # the project stretches 1080x1920; previews use raw pixels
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
	var k: int = 0
	for ts: String in args[3].split(","):
		rv.rig.seek(args[1], float(ts))
		for i: int in range(3):
			await process_frame
		root.get_viewport().get_texture().get_image().save_png("%s_%02d.png" % [args[2], k])
		k += 1
	print("PREVIEWDONE ", k)
	quit()
