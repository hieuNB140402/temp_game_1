extends SceneTree
## godot --path <proj> --resolution WxH --fixed-fps 30 -s hud_demo_shot.gd -- <out dir> <scenario>
## scenarios: idle | hold | enemy | lowap | ronin
func _snap(out: String, name: String) -> void:
	root.get_viewport().get_texture().get_image().save_png(out + "/" + name + ".png")

func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]; var scen: String = args[1]
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://hud_demo_tmp.dat"; sm.reset_save()
	var hero: String = "hero_ronin" if scen == "ronin" else "hero_hellfire_samurai"
	sm.data["roster"]["selectedHeroId"] = hero
	if hero == "hero_hellfire_samurai":
		var stm: Node = root.get_node("SkillTreeManager")
		sm.data["currencies"]["hellEmber"] = 9999; sm.data["currencies"]["gold"] = 99999
		var tdef: Dictionary = stm.call("get_tree_def", hero)
		for nd: Dictionary in (tdef.get("nodes", []) as Array):
			stm.call("unlock", hero, str(nd["id"]))
		for sid: String in ["sk_karma_wave", "sk_karma_rush", "sk_karma_guard", "sk_karma_step", "sk_karma_sever"]:
			if not bool(stm.call("is_equipped", hero, sid)): stm.call("toggle_equip", hero, sid)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	var fsm: BattleFSM = null
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var hud: Node = sc.get_node("HUD")
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 600: await process_frame; g += 1
	fsm._set_player_ap(1 if scen == "lowap" else (9 if scen == "live" else 5))
	if scen == "live":
		fsm.player_hp = int(fsm.player_max_hp * 0.25); root.get_node("EventBus").emit_signal("unit_hp_changed", true, fsm.player_hp, fsm.player_max_hp)
	for i: int in range(20): await process_frame
	match scen:
		"idle", "ronin", "lowap":
			_snap(out, scen)
		"live":
			for i: int in range(110):
				await process_frame
				_snap(out, "live_%03d" % i)
		"hold":
			var btns: Array = []
			for b: Node in hud.get("skill_buttons_box").find_children("*", "Button", true, false): btns.append(b)
			var b: Button = btns[1] as Button
			b.button_down.emit()
			for i: int in range(24): await process_frame
			_snap(out, "hold")
			for i: int in range(12):
				await process_frame
				_snap(out, "hold_%02d" % i)
			b.button_up.emit()
			b.pressed.emit()
			for i: int in range(12):
				await process_frame
				_snap(out, "rel_%02d" % i)
			print("HOLD state after release=", fsm.current_state, " (PLAYER_DECISION=", BattleFSM.State.PLAYER_DECISION, ")")
		"enemy":
			fsm.submit_player_action(str(fsm.hero_data.get("basicAttackId", "")))
			var g2: int = 0
			while fsm.current_state != BattleFSM.State.ENEMY_TELEGRAPH and g2 < 900: await process_frame; g2 += 1
			for i: int in range(20): await process_frame
			_snap(out, "enemy")
	print("HUDDEMO done")
	quit()
