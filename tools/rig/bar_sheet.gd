extends SceneTree
## Every kind of progress bar at several values, on one picture. godot --path <copy> --resolution 1080x1920 -s tools/rig/bar_sheet.gd -- <out png>

func _initialize() -> void: _run.call_deferred()

func _run() -> void:
	var bg := ColorRect.new(); bg.color = Color("1b1e21"); bg.size = Vector2(1080, 1920); root.add_child(bg)
	var y: float = 40.0
	for k: Array in [[52.0, 6.0, UiTokens.JADE_LIGHT, UiTokens.JADE, false, 460.0], [52.0, 6.0, UiTokens.GOLD_LIGHT, UiTokens.GOLD_DARK, false, 460.0], [52.0, 6.0, UiTokens.BLOOD_LIGHT, UiTokens.BLOOD, true, 460.0],
			[12.0, 2.0, UiTokens.ICE_LIGHT, UiTokens.ICE, true, 460.0], [36.0, 3.0, UiTokens.EMBER_LIGHT, UiTokens.EMBER_MID, false, 460.0], [30.0, 3.0, Color("ff3b30").lightened(0.12), Color("ff3b30").darkened(0.18), false, 460.0]]:
		for v: Array in [[1.0, 0.75], [0.4, 0.08], [0.02, 0.0]]:
			for i: int in 2:
				var b := ProgressBar.new(); b.show_percentage = false; b.max_value = 1.0; b.step = 0.001; b.value = v[i]
				StoneBar.dress(b, k[2], k[3], k[1], k[4])
				if k[4]: b.fill_mode = ProgressBar.FILL_END_TO_BEGIN
				b.position = Vector2(40.0 + 520.0 * i, y); b.custom_minimum_size = Vector2(k[5], k[0]); b.size = b.custom_minimum_size; root.add_child(b)
			y += float(k[0]) + 34.0
	for i: int in 10: await process_frame
	root.get_texture().get_image().save_png(OS.get_cmdline_user_args()[0])
	quit()
