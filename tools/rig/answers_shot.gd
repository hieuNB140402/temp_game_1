extends "res://tools/rig/five_shot.gd"
## The answers of a fight (tests/test_fight_answers.gd): `skip`, `stag` (the enemy staggered), `thorns` (a parry in the Dreadspike Warplate).
##   godot --path <copy> --resolution 1080x2160 --fixed-fps 30 -s tools/rig/answers_shot.gd -- <out dir> <group>


func _groups() -> Array[String]: return ["skip", "stag", "thorns"]


func _open(gear: String = "", foe: String = "enemy_malvok") -> BattleHUD:
	rich_save()
	if not gear.is_empty():
		var im: Node = root.get_node("InventoryManager")
		im.call("equip_item", str((im.call("add_equipment_instance", gear, 1, false) as Dictionary)["instanceId"]))
	last_node(1, 4, foe)
	var hud: BattleHUD = await fight()
	hud.fsm.player_max_hp = 5000; hud.fsm.player_hp = 5000
	return hud


func _press(hud: BattleHUD) -> void: (hud.decision_box.find_child("SkipTurnBtn", true, false) as Button).pressed.emit()


func g_skip() -> void:
	var hud: BattleHUD = await _open()
	await film("skip_a", 10); _press(hud); await film("skip_b", 50)


func g_stag() -> void:
	var hud: BattleHUD = await _open()
	hud.fsm.enemy_break = hud.fsm.enemy_max_break; hud.fsm.mech.stagger(hud.fsm)
	await _wait(40)
	await film("stag_a", 10); _press(hud); await film("stag_b", 50)


func g_thorns() -> void:
	var hud: BattleHUD = await _open("eq_warplate_sss", "enemy_gargoyle")
	for a: Dictionary in hud.fsm.enemy_data["attacks"]:
		if (a["hits"] as Array).size() >= 2 and (a["hits"] as Array).all(func(h: Dictionary) -> bool: return bool(h["canParry"])) and not a.has("reactTo"): hud.fsm.active_attack = a.duplicate(true)
	hud.fsm.skip_turn()
	var hits: Array = hud.fsm.active_attack["hits"]
	var k: int = 0
	while hud.fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE or hud.fsm._state_elapsed_ms < int((hits[0] as Dictionary)["impactTimeMs"]) - 250: await process_frame
	for i: int in range(130):
		if k < hits.size() and hud.fsm.hit_index == k and hud.fsm._state_elapsed_ms >= int((hits[k] as Dictionary)["impactTimeMs"]) - 20: hud._submit_defense("PARRY"); k += 1
		await process_frame
		if i % 2 == 0 and DisplayServer.get_name() != "headless":
			var im: Image = root.get_viewport().get_texture().get_image()
			im.resize(360, 360 * im.get_height() / im.get_width(), Image.INTERPOLATE_LANCZOS); im.save_png("%s/thorns_%03d.png" % [out, i / 2])
