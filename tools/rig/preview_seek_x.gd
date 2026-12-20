extends SceneTree
## Deterministic rig preview: seeks an animation to each time and saves a PNG (window must match W x H).
## godot --path <project> --resolution 720x640 -s preview_seek.gd -- <res rig.json> <anim> <out_prefix> <t0,t1,...|fps:N>

const W: int = 720
const H: int = 640
const GROUND: float = 600.0

func _initialize() -> void:
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var keyed: bool = args.size() > 4 and args[4] == "keyed"   # flat magenta everywhere (floor too): for automatic hole checks
	var bg := ColorRect.new()
	bg.color = Color(1.0, 0.0, 1.0) if keyed else Color(0.20, 0.19, 0.23)
	bg.size = Vector2(W, H)
	root.add_child(bg)
	var floor_rect := ColorRect.new()
	floor_rect.color = Color(1.0, 0.0, 1.0) if keyed else Color(0.13, 0.12, 0.15)
	floor_rect.position = Vector2(0, GROUND)
	floor_rect.size = Vector2(W, H - GROUND)
	root.add_child(floor_rect)
	var rv := RigView.new()
	rv.position = Vector2(float(OS.get_environment("PREVIEW_X")) if OS.get_environment("PREVIEW_X") != "" else 400.0, GROUND)
	root.add_child(rv)
	if not rv.setup(args[0]):
		print("RIG LOAD FAILED")
		quit()
		return
	var times: Array[float] = []
	if args[3].begins_with("fps:"):
		var fps: float = float(args[3].substr(4))
		var n: int = int(ceil(rv.rig.duration(args[1]) * fps)) + 1
		for i: int in range(n):
			times.append(minf(float(i) / fps, rv.rig.duration(args[1])))
	else:
		for s: String in args[3].split(","):
			times.append(float(s))
	for k: int in range(times.size()):
		rv.rig.seek(args[1], times[k])
		await process_frame
		await process_frame
		root.get_viewport().get_texture().get_image().save_png("%s_%03d.png" % [args[2], k])
	print("PREVIEWDONE ", times.size())
	quit()
