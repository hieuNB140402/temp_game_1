extends "res://tools/rig/home_trial_shot.gd"
## The hero trial by a finger: the button, the next hero, WATCH AD, he stands on Home, his board. Every second frame.
func _groups() -> Array[String]: return ["film"]


func g_film() -> void:
	mon.set("mock_ad_delay_sec", 0.8)
	rich_save()
	var home: MainHome = await make_home("HOME")
	await _wait(12)
	var b: Array = [null]
	var taps: Dictionary = {14: func() -> Control: return home.home_view.trial, 44: func() -> Control: return b[0]._arrows[1], 74: func() -> Control: return b[0].watch, 140: func() -> Control: return home.home_view.trial}
	var at: Vector2 = Vector2.ZERO
	for i: int in range(184):
		b[0] = home.popup_host.get_node_or_null("HeroTrialBoard")
		if taps.has(i) or taps.has(i - 3):
			if taps.has(i): at = ((taps[i] as Callable).call() as Control).get_global_rect().get_center()
			var e := InputEventScreenTouch.new()
			e.pressed = taps.has(i); e.position = root.get_final_transform() * at
			Input.parse_input_event(e)
		if i % 2 == 0: root.get_viewport().get_texture().get_image().save_png("%s/f_%03d.png" % [out, i / 2])
		await process_frame
