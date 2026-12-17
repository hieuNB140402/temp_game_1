extends SceneTree
## godot --path demo5 --resolution WxH -s shot2.gd -- <out dir> <scenario>
## scenarios: idle | pause | confirm | enemy | hp | ap | skip
func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]; var scen: String = args[1]
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://shot2_save_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var bus: Node = root.get_node("EventBus")
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(50): await process_frame
	var fsm: BattleFSM = null
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var hud: Node = sc.get_node("HUD")
	fsm.player_ap = 5; bus.emit_signal("player_ap_changed", 5, fsm.player_max_ap)
	var guard: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and guard < 600: await process_frame; guard += 1
	for i: int in range(40): await process_frame
	var frames: Array = []; var times: Array = []
	var t0: int = Time.get_ticks_msec()
	var snap := func() -> void:
		frames.append(root.get_viewport().get_texture().get_image()); times.append(frames.size() * 33)
	var run_for := func(sec: float) -> void:   # --fixed-fps 30: one frame is 1/30 s of game time
		for i: int in range(int(sec * 30.0)):
			await process_frame
			snap.call()
	match scen:
		"idle": snap.call()
		"pause":
			hud.get_node("PauseMenu").open()
			for i: int in range(6): await process_frame
			snap.call()
		"confirm":
			hud.get_node("PauseMenu").open()
			hud.get_node("PauseMenu")._show_confirm()
			for i: int in range(6): await process_frame
			snap.call()
		"enemy":
			fsm.submit_player_action("sk_hellfire_basic")
			var g2: int = 0
			while fsm.current_state != BattleFSM.State.ENEMY_TELEGRAPH and g2 < 900: await process_frame; g2 += 1
			for i: int in range(30): await process_frame
			snap.call()
		"hp":
			await run_for.call(0.25)
			fsm.player_hp -= 150; bus.emit_signal("unit_hp_changed", true, fsm.player_hp, fsm.player_max_hp)
			await run_for.call(1.1)
			fsm.player_hp = mini(fsm.player_max_hp, fsm.player_hp + 120); bus.emit_signal("unit_hp_changed", true, fsm.player_hp, fsm.player_max_hp)
			await run_for.call(1.0)
			fsm.enemy_hp -= 90; bus.emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)
			await run_for.call(1.1)
		"ap":
			await run_for.call(0.25)
			fsm._set_player_ap(2)
			await run_for.call(0.8)
			fsm._set_player_ap(6)
			await run_for.call(0.9)
		"skip":
			print("skip -> ", fsm.skip_turn(), " state=", fsm.current_state)
			await run_for.call(0.5)
			print("state after 0.5s=", fsm.current_state, " ap=", fsm.player_ap)
			snap.call()
	for i: int in range(frames.size()): (frames[i] as Image).save_png(out + "/f%03d.png" % i)
	var f := FileAccess.open(out + "/times.json", FileAccess.WRITE); f.store_string(JSON.stringify({"times": times})); f.close()
	print("SHOTDONE frames=", frames.size(), " vp=", root.get_viewport().get_visible_rect().size)
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://shot2_save_tmp.dat"))
	quit()
