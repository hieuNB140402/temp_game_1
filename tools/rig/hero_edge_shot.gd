extends SceneTree
## How far each hero's body reaches towards the enemy from his place (points), at the heights a blow lands: the numbers of HeroEdge.EDGE. Under Xvfb: -s tools/rig/hero_edge_shot.gd
func _initialize() -> void:
	await process_frame
	root.size = Vector2i(1080, 2160)
	for id: String in ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]:
		var v := SubViewport.new(); v.size = Vector2i(700, 700); v.transparent_bg = true; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(v)
		var a: UnitActor = (load("res://scenes/battle/UnitActor.tscn") as PackedScene).instantiate() as UnitActor if ResourceLoader.exists("res://scenes/battle/UnitActor.tscn") else UnitActor.new()
		v.add_child(a); a.setup_unit(id, true); a.position = Vector2(300, 600)
		var far: Dictionary = {}
		for i: int in range(40):
			await process_frame
			if i < 10 or i % 5 != 0: continue
			await RenderingServer.frame_post_draw
			var im: Image = v.get_texture().get_image()
			for y: int in range(40, 360, 40):
				var xs: Array[int] = []
				for yy: int in range(y, y + 40, 4):
					for x: int in range(699, 0, -2):
						if im.get_pixel(x, 600 - yy).a > 0.4: xs.append(x - 300); break
				xs.sort()
				if not xs.is_empty(): far[y] = xs[xs.size() / 2]
			if i == 35: im.save_png("%s/%s.png" % [OS.get_cmdline_user_args()[0], id])
		print("EDGE ", id, " ", far)
		v.queue_free()
	quit()
