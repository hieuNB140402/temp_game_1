extends SceneTree
## Demo capture of the enemy walking home: Aldric takes or dodges the first hit of the Gargoyle's combo and parries the last. godot ... -s tools/rig/stand_shot.gd -- <out dir>
func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0]; DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	var sm: Node = root.get_node("SaveManager"); sm.save_path = "user://stand_shot.dat"; sm.reset_save()
	TranslationServer.set_locale("vi")
	var em: Node = root.get_node("ExpeditionManager"); em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); (em.get("nodes") as Array)[0]["enemyId"] = "enemy_gargoyle"
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate(); root.add_child(sc); current_scene = sc
	for i: int in range(50): await process_frame
	var hud: BattleHUD = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	var fsm: BattleFSM = hud.fsm
	fsm.active_attack = {}
	for a: Dictionary in fsm.enemy_data["attacks"] as Array: if str(a["id"]) == "atk_gargoyle_combo": fsm.active_attack = a.duplicate(true)
	fsm.skip_turn()
	var done: int = -1
	var after: int = 0
	var f: int = 0
	while after < 50 and f < 260:
		await process_frame
		root.get_viewport().get_texture().get_image().save_jpg(out + "/f_%04d.jpg" % f, 0.9); f += 1
		if fsm.current_state == BattleFSM.State.PLAYER_DECISION: after += 1
		if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and fsm.hit_index != done and fsm._state_elapsed_ms >= int((fsm.active_attack["hits"][fsm.hit_index] as Dictionary)["impactTimeMs"]):
			done = fsm.hit_index; hud._submit_defense("PARRY" if done == 1 else "DODGE")
	print("frames ", f, " enemy ", hud.enemy_actor.position.x, " home ", hud.enemy_actor._home_pos.x); quit()
