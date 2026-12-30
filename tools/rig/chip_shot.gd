extends SceneTree
## The top bars with very large amounts and the Torch clock running: how much room each number has, and pictures of Home, the Shop, HERO and SKILLS.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 60 -s tools/rig/chip_shot.gd -- <out dir> [amount ...]
func _initialize() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(a[0])
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.set("save_path", "user://chip_shot.dat")
	Loc.apply_env()
	sm.call("reset_save")
	var d: Dictionary = sm.get("data")
	for k: String in ["1:1", "1:2", "1:3", "1:4", "1:5"]: ((d["progression"] as Dictionary)["clearedStages"] as Dictionary)[k] = true
	(d["progression"] as Dictionary)["highestStage"] = 6
	d["tutorial"] = {"step": "DONE", "seen": []}
	(d["torches"] as Dictionary)["left"] = 3
	(d["torches"] as Dictionary)["part"] = 30
	(d["torches"] as Dictionary)["seen"] = int(sm.call("get_now_unix"))
	for n: String in (a.slice(1) if a.size() > 1 else PackedStringArray(["88888888"])):
		for c: String in d["currencies"]: (d["currencies"] as Dictionary)[c] = int(n)
		var home: Control = (load("res://scenes/home/MainHome.tscn") as PackedScene).instantiate() as Control
		root.add_child(home)
		for i: int in 50: await process_frame
		look(home, "home " + n)
		await snap(a[0] + "/home_%s.png" % n)
		home.queue_free()
		for i: int in 5: await process_frame
	quit()

func look(home: Node, what: String) -> void:
	for c: Node in home.find_children("*", "PanelContainer", true, false):
		if not c is CurrencyChip or not (c as Control).is_visible_in_tree(): continue
		var l: Label = (c as CurrencyChip).value_label
		var w: float = l.get_theme_font("font").get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, l.get_theme_font_size("font_size")).x
		print("CHIP %s | %s | chip %d wide | text %d in %d | px %d" % [what, l.text, (c as Control).size.x, w, l.size.x, l.get_theme_font_size("font_size")])

func snap(path: String) -> void:
	if DisplayServer.get_name() == "headless": return
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)
