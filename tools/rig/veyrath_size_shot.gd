extends SceneTree
## Size and style check (no game file changes): the real chapter 1-1 ELITE node with Malvok, one shot; then Malvok's rig is hidden and Veyrath's 128 grid
## image stands in his place (same feet line, same art pixel size), a second shot.
## godot --path <proj> --resolution 1080x1920 --fixed-fps 30 -s <this> -- <out dir> <veyrath grid128.png>

func _snap(out: String, name: String) -> void:
	root.get_viewport().get_texture().get_image().save_png(out + "/" + name + ".png")


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://veyrath_size_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 2); em.set("contract_prompted_for_node", 2); em.set("battles_cleared", 2)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	var fsm: BattleFSM = null
	for i: int in range(45): await process_frame
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 900:
		await process_frame
		g += 1
	for i: int in range(30): await process_frame
	_snap(out, "a_malvok")
	var rv: RigView = null
	for n: Node in sc.find_children("*", "RigView", true, false):
		var r: RigView = n as RigView
		if r.view.global_position.x > 540.0: rv = r
	var vp_img: Image = rv.view.texture.get_image()
	var used: Rect2i = vp_img.get_used_rect()
	print("MALVOK viewport bbox ", used, " view scale ", rv.view.scale, " offset ", rv.view.offset, " global scale ", rv.view.global_scale)
	var vimg: Image = Image.load_from_file(args[1])
	var kused: Rect2i = vimg.get_used_rect()
	var k := Sprite2D.new()
	k.texture = ImageTexture.create_from_image(vimg)
	k.centered = false
	k.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var art: float = 4.0   # rig px per art px (rig.json grid)
	# feet on Malvok's lowest pixel, centre x on his centre x, in viewport px
	var feet_cx: float = float(args[2]) if args.size() > 2 else kused.position.x + kused.size.x * 0.5
	var x0: float = 340.0 - (feet_cx + 0.5) * art   # rig origin = between the feet
	var y0: float = used.end.y - kused.end.y * art
	k.scale = rv.view.scale * art
	k.position = rv.view.position + (rv.view.offset + Vector2(x0, y0)) * rv.view.scale
	k.flip_h = rv.view.flip_h
	rv.add_child(k)
	rv.view.visible = false
	for i: int in range(6): await process_frame
	_snap(out, "b_veyrath")
	rv.view.visible = true
	k.modulate = Color(1, 1, 1, 0.55)
	for i: int in range(3): await process_frame
	_snap(out, "c_both")
	print("DONE")
	quit()
