extends SceneTree
## Draws the standing picture of every enemy for the ARCHIVE cells: the rig at its own size, one PNG a unit, trimmed, transparent.
##   VK_ICD_FILENAMES=... xvfb-run ... godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/archive_portraits.gd -- <out dir>
## Then art_src/ui_archive/make_portraits.py brings each to its art grid.

const ACTOR: PackedScene = preload("res://scenes/battle/UnitActor.tscn")
const DISPLAY: float = 0.8271   # rig px * this = points on screen


func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	for id: String in ArchiveBook.ids("MONSTERS"):
		var vp := SubViewport.new()
		vp.size = Vector2i(1400, 1400)
		vp.transparent_bg = true
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		root.add_child(vp)
		var a: UnitActor = ACTOR.instantiate() as UnitActor
		vp.add_child(a)
		a.position = Vector2(700.0, 1200.0)
		a.scale = Vector2.ONE / DISPLAY
		a.setup_unit(id, false, false)
		(a.get_node("VisualRoot/Shadow") as Node2D).visible = false
		for i: int in range(4): await process_frame
		var img: Image = vp.get_texture().get_image()
		var r: Rect2i = img.get_used_rect()
		img.save_png("%s/%s.png" % [out, id])
		print(id, " ", r)
		vp.queue_free()
		await process_frame
	quit()
