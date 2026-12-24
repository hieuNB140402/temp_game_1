extends SceneTree
## Demo capture of the space between the fighters. CASE=skill (Aldric's ram, then Malvok's claw), horn (Malvok's horn parried, the blow reflected),
## air (Vaelor's rift dodged, a second press in the air). godot ... -s tools/rig/space_shot.gd -- <out dir>
func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0]; DirAccess.make_dir_recursive_absolute(out)
	var kind: String = OS.get_environment("CASE")
	await process_frame
	var sm: Node = root.get_node("SaveManager"); sm.save_path = "user://space_shot.dat"; sm.reset_save()
	TranslationServer.set_locale("vi")
	var em: Node = root.get_node("ExpeditionManager"); em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); (em.get("nodes") as Array)[0]["enemyId"] = "enemy_vaelor" if kind == "air" else "enemy_malvok"
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate(); root.add_child(sc); current_scene = sc
	for i: int in range(50): await process_frame
	var hud: BattleHUD = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	var fsm: BattleFSM = hud.fsm
	fsm.enemy_max_hp = 9000; fsm.enemy_hp = 9000; fsm.enemy_max_break = 9000
	for a: Dictionary in fsm.enemy_data["attacks"] as Array: if str(a["id"]) == {"skill": "atk_malvok_claw", "horn": "atk_malvok_horn", "air": "atk_vaelor_rift"}[kind]: fsm.active_attack = a.duplicate(true)
	if kind == "skill": fsm.hero_data["skillIds"] = ["sk_aldric_ram"]; fsm.player_ap = 9; fsm.submit_player_action("sk_aldric_ram")
	else: fsm.skip_turn()
	var done: int = -1; var after: int = 0; var f: int = 0; var press: int = -1
	while after < 40 and f < 230:
		await process_frame
		root.get_viewport().get_texture().get_image().save_jpg(out + "/f_%04d.jpg" % f, 0.9); f += 1
		if fsm.current_state == BattleFSM.State.PLAYER_DECISION: after += 1
		if press >= 0 and f == press: hud._submit_defense("PARRY"); if fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE: hud.hero_actor.play_parry_dodge(true)
		if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and fsm.hit_index != done and fsm._state_elapsed_ms >= int((fsm.active_attack["hits"][fsm.hit_index] as Dictionary)["impactTimeMs"]):
			done = fsm.hit_index
			print("hit ", done, " frame ", f, " distance ", roundi(hud.enemy_actor.position.x - hud.hero_actor._home_pos.x))
			if kind == "skill": continue
			if kind == "air": hud._submit_defense("DODGE"); press = f + 4
			else:
				hud._submit_defense("PARRY" if done == 0 else "DODGE")
				if done == 0: fsm.enemy_hp -= 40; root.get_node("EventBus").emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)
	print("frames ", f, " hero in the air ", roundi(hud.hero_actor._home_pos.y - hud.hero_actor.position.y)); quit()
