extends SceneTree
## godot --path demo6 --resolution WxH --fixed-fps 30 -s ui_demo_shot.gd -- <out dir> <scenario>
## home scenarios: stills | press | settings | daily | tab | iap ; battle scenarios: victory | defeat | revive
func _snap(out: String, name: String) -> void:
	root.get_viewport().get_texture().get_image().save_png(out + "/" + name + ".png")

func _frames(out: String, prefix: String, n: int) -> void:
	for i: int in range(n):
		await process_frame
		_snap(out, "%s_%02d" % [prefix, i])

func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]; var scen: String = args[1]
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://ui_demo_tmp.dat"; sm.reset_save()
	if scen in ["victory", "defeat", "revive"]:
		sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
		var bs: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
		root.add_child(bs); current_scene = bs
		for i: int in range(40): await process_frame
		var fsm: BattleFSM = null
		for n: Node in bs.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
		var st: int = {"victory": BattleFSM.State.BATTLE_VICTORY, "defeat": BattleFSM.State.BATTLE_DEFEAT, "revive": BattleFSM.State.REVIVE_PROMPT}[scen]
		fsm.change_state(st)
		await _frames(out, scen, 45)
		for i: int in range(20): await process_frame
		_snap(out, scen + "_end")
		print("UIDEMO done"); quit(); return
	var sc: Node = load("res://scenes/home/MainHome.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(40): await process_frame
	match scen:
		"stills":
			for t: String in ["HOME", "SHOP", "HERO", "MODES", "TALENTS"]:
				sc.switch_tab(t)
				for i: int in range(20): await process_frame
				_snap(out, t)
			sc.switch_tab("HOME")
			for i: int in range(10): await process_frame
			HomeModals.open(sc.get_node("SettingsModal"))
			for i: int in range(20): await process_frame
			_snap(out, "settings")
			HomeModals.close(sc.get_node("SettingsModal"))
			for i: int in range(20): await process_frame
			HomeModals.open(sc.get_node("IAPModal"))
			for i: int in range(20): await process_frame
			_snap(out, "iap")
			HomeModals.close(sc.get_node("IAPModal"))
			for i: int in range(20): await process_frame
			sc._open_popup("daily", "res://scenes/home/DailyLoginPopup.tscn")
			for i: int in range(20): await process_frame
			_snap(out, "daily")
		"press":
			var play: Button = sc.find_child("*PlayBtn*", true, false) as Button
			if play == null:
				for b: Node in sc.find_children("*", "Button", true, false):
					if (b as Button).theme_type_variation == "BtnPrimary": play = b as Button
			print("play btn ", play)
			await _frames(out, "press", 3)
			play.button_down.emit()
			play.add_theme_stylebox_override("normal", play.get_theme_stylebox("pressed"))
			await _frames(out, "press_d", 6)
			play.button_up.emit()
			play.remove_theme_stylebox_override("normal")
			await _frames(out, "press_u", 10)
		"idle":
			await _frames(out, "idle", 66)
		"settings":
			await _frames(out, "set0", 2)
			HomeModals.open(sc.get_node("SettingsModal"))
			await _frames(out, "set", 12)
		"daily":
			await _frames(out, "day0", 2)
			sc._open_popup("daily", "res://scenes/home/DailyLoginPopup.tscn")
			await _frames(out, "day", 45)
		"tab":
			await _frames(out, "tab0", 2)
			sc.switch_tab("SHOP")
			await _frames(out, "tab", 8)
	print("UIDEMO done")
	quit()
