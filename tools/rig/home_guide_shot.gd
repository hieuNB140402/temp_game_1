extends SceneTree
## The tutorial on Home, pressed through by finger, the language board, what SKIP asks, the settings and the first looks: a still each (every FILM-th frame too).
##   BLADE_LANG=vi godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/home_guide_shot.gd -- <out dir>
var out: String
var n: int = 0
var f: int = 0


func _initialize() -> void: _go.call_deferred()


func _wait(k: int) -> void:
	for i: int in range(k):
		await process_frame
		f += 1
		var film: int = int(OS.get_environment("FILM"))
		if film > 0 and f % film == 0: root.get_viewport().get_texture().get_image().save_png("%s/f_%04d.png" % [out, f / film])


func _snap(what: String) -> void:
	n += 1
	root.get_viewport().get_texture().get_image().save_png("%s/s%02d_%s.png" % [out, n, what])


func _tap(at: Vector2) -> void:
	for down: bool in [true, false]:
		var e := InputEventScreenTouch.new()
		e.pressed = down; e.position = root.get_final_transform() * at
		Input.parse_input_event(e)
		await _wait(3)


func _go() -> void:
	out = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	var sm: Node = root.get_node("SaveManager")
	sm.set("save_path", "user://guide_shot.dat"); sm.call("reset_save"); Loc.apply_env()
	change_scene_to_file(TutorialFlow.STORY)
	await _wait(50)
	_snap("language")
	TutorialFlow.give(); TutorialFlow.to("NIGHT")
	(current_scene as Story).board.queue_free(); (current_scene as Story)._next()
	await _wait(120)
	(current_scene as Story).scene.skip_pressed.emit()
	await _wait(20)
	_snap("skip")
	TutorialFlow.to("GEAR")
	change_scene_to_file(TutorialFlow.HOME)
	await _wait(60)
	var last: String = ""
	for i: int in range(12):
		var g: HomeGuide = current_scene.get_node_or_null("HomeGuide") as HomeGuide
		if g == null or not is_instance_valid(g): break
		await _wait(35)
		_snap("%s_%d" % [TutorialFlow.step(), i])
		if g.veil.holes.is_empty(): print("no hole at ", TutorialFlow.step()); break
		var at: Vector2 = g.veil.holes[0].get_center()
		if TutorialFlow.step() == "PLAY" and (current_scene as MainHome)._active_tab == "HOME": break
		await _tap(at)
		await _wait(20)
	TutorialFlow.to("DONE")
	change_scene_to_file(TutorialFlow.HOME)
	await _wait(30)
	var h: MainHome = current_scene as MainHome
	HomeModals.open(h.settings_modal); await _wait(25); _snap("settings"); HomeModals.close(h.settings_modal); await _wait(15)
	h.switch_tab("SHOP"); await _wait(25); _snap("shop"); await _tap(Vector2(540.0, 1500.0)); await _wait(10)
	h.switch_tab("ARCHIVE"); await _wait(25); _snap("archive"); await _tap(Vector2(540.0, 1500.0)); await _wait(10)
	h.switch_tab("HOME"); h._open_quests("TODAY"); await _wait(25); _snap("quests"); await _tap(Vector2(540.0, 1500.0)); await _wait(10)
	(h._popups["quests"] as Control).visible = false
	h.switch_tab("HERO"); (h.hero_tab_host.get_child(0) as HeroGearTab)._open_upgrade(""); await _wait(25); _snap("upgrade")
	print("GUIDE %d stills" % n)
	quit()
