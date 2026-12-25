extends "res://tools/rig/buttons_screens_base.gd"
## The battle screen's bottom panel (SkillDeck): a full hand, EXECUTE, the enemy's turn, short hands, each hero, practice.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/deck_shot.gd -- <out dir> [aldric few samurai althea valeria practice]

func _groups() -> Array[String]: return ["aldric", "few", "samurai", "althea", "valeria", "practice"]
func _tag() -> String: return "deck"


## A fight of stage 1-1 with `n` skills equipped.
func _fight(hero: String, n: int, ap: int = 4) -> BattleHUD:
	rich_save()
	var d: Dictionary = sm.data
	(d["currencies"] as Dictionary)["hellEmber"] = 99999; (d["currencies"] as Dictionary)["gold"] = 999999
	(d["roster"] as Dictionary)["unlockedHeroes"] = ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]
	(d["roster"] as Dictionary)["selectedHeroId"] = hero
	var stm: Node = root.get_node("SkillTreeManager")
	for i: int in range(5):
		for node: Dictionary in (stm.call("get_tree_def", hero) as Dictionary).get("nodes", []):
			if (stm.call("get_loadout", hero) as Array).size() < n: stm.call("unlock", hero, str(node["id"]))
	var on: Array = (stm.call("get_loadout", hero) as Array).duplicate()
	for sid: Variant in on.slice(n): stm.call("toggle_equip" if stm.has_method("toggle_equip") else "toggle", hero, str(sid))
	em.call("start_stage_expedition", 1, 1)
	((em.get("nodes") as Array)[0] as Dictionary)["enemyId"] = "enemy_gargoyle"
	var sc: Node = await make_battle(48)
	var hud: BattleHUD = battle_hud(sc)
	hud.fsm.player_ap = ap; bus.emit_signal("player_ap_changed", ap, hud.fsm.player_max_ap)
	await _wait(30)
	return hud


func g_aldric() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", 6)
	var fsm: BattleFSM = hud.fsm
	snap(0, "six")
	var held: Button = (hud._skill_btn_map.values()[2] as Dictionary)["btn"] as Button
	held.button_down.emit(); await create_timer(1.2).timeout; await _wait(6); snap(1, "hold")
	held.button_up.emit(); held.pressed.emit(); await _wait(12)
	fsm._stunned["enemy"] = true; (hud.get_node("CombatMechHud") as CombatMechHud)._refresh_execute(); await _wait(16); snap(2, "execute")
	fsm._stunned["enemy"] = false; (hud.get_node("CombatMechHud") as CombatMechHud)._refresh_execute()
	fsm.submit_player_action(str(fsm.hero_data["basicAttackId"]))
	await run_state(fsm, BattleFSM.State.PLAYER_ACTION, 60); await _wait(4); snap(3, "action")
	await run_state(fsm, BattleFSM.State.ENEMY_TELEGRAPH); await _wait(6); snap(4, "enemy_turn")
	await run_state(fsm, BattleFSM.State.ENEMY_HIT_RESOLVE); await _wait(4); snap(5, "cue")
	var g: int = 0
	while not hud._turn_plate.visible and g < 900: await process_frame; g += 1
	await _wait(14); snap(6, "your_turn")


func g_few() -> void:
	for n: int in [3, 4, 5]:
		await _fight("hero_aldric_veyr", n)
		snap(10 + n, "few_%d" % n)
		_clean(); await _wait(4)


func g_samurai() -> void: await _fight("hero_hellfire_samurai", 6, 9); snap(20, "samurai")
func g_althea() -> void: await _fight("hero_althea_cineris", 6, 6); snap(21, "althea")
func g_valeria() -> void: await _fight("hero_valeria_veyr", 6, 0); snap(22, "valeria")


func g_practice() -> void:
	rich_save()
	em.call("start_practice", PracticeCoach.node("enemy_malvok", "Ripper Combo"))
	var hud: BattleHUD = battle_hud(await make_battle(60))
	snap(30, "practice")
