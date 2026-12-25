extends "res://tests/test_fight_flow.gd"
## What the fight answers (2026-12-25): SKIP TURN always shows something, also when the staggered enemy has no turn; thorns name the gear they come from; a fight that is
## left takes its sounds with it, also those still waiting for their moment.
##   godot --headless --fixed-fps 60 --path . -s tests/test_fight_answers.gd        (prints ANSWERTEST pass=N fail=M)

const WARPLATE: String = "eq_warplate_s"


func _initialize() -> void: _go.call_deferred()


func _go() -> void:
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager")
	await _skips()
	await _thorns()
	for eid: String in ["enemy_malvok", "enemy_veyrath", "enemy_vaelor", "enemy_syzareth"]: await _leaves(eid)
	print("ANSWERTEST pass=%d fail=%d" % [checks - fails, fails])
	quit(1 if fails > 0 else 0)


func _fresh(eid: String, gear: String = "") -> void:
	sm.set("data", sm.call("create_default_save"))
	var im: Node = root.get_node("InventoryManager")
	if not gear.is_empty(): im.call("equip_item", str((im.call("add_equipment_instance", gear, 1, false) as Dictionary)["instanceId"]))
	em.call("start_stage_expedition", 1, 1)
	await _battle(0)
	fsm.start_expedition_node("hero_aldric_veyr", {"chapter": 0, "stage": 0, "rewards": {}}, {"type": "BATTLE", "role": "NORMAL", "enemyId": eid}, RunEffects.build([], {}, "NONE"), {})
	hud.sync_combat_actors()
	fsm.player_max_hp = 900000; fsm.player_hp = 900000; fsm.enemy_max_hp = 900000; fsm.enemy_hp = 900000
	ok(await _ready_to_act(), "%s: the first turn comes" % eid)


func _tag() -> ActTag: return hud.floating_layer.get_node_or_null("ActTag") as ActTag


## The word of the first plate within `n` frames, "" when none.
func _plate(n: int) -> String:
	for i: int in range(n):
		if hud._turn_plate.visible and hud._turn_plate._plate.visible: return hud._turn_plate._word.text
		await process_frame
	return ""


func _skips() -> void:
	await _fresh("enemy_gargoyle")
	var btn: Button = hud.decision_box.find_child("SkipTurnBtn", true, false) as Button
	btn.pressed.emit()
	ok(_tag() != null, "skip: the hourglass is over the hero")
	ok(await _plate(20) == "ENEMY TURN", "skip: ENEMY TURN comes")
	ok(await _ready_to_act(), "skip: the next turn comes")
	ok(_tag() == null, "the tag is gone by then")
	fsm.enemy_break = fsm.enemy_max_break; fsm.mech.stagger(fsm)
	btn.pressed.emit()
	ok(_tag() != null, "skip before a staggered enemy: the hourglass")
	ok(not hud.decision_box.visible, "skip before a staggered enemy: the skills go")
	ok(await _plate(20) == "YOUR TURN", "skip before a staggered enemy: YOUR TURN")
	await _frames(20)
	ok(hud._turn_plate._word.text == "YOUR TURN", "no ENEMY TURN over it")
	ok(await _ready_to_act(), "and the skills come back")
	btn.pressed.emit()   # he gets up now
	ok(await _plate(20) == "ENEMY TURN", "skip again: he is up and it is his turn")
	await _ready_to_act()
	fsm.change_state(BattleFSM.State.ENEMY_TELEGRAPH)
	ok(not ActTag.skip(hud), "no skip outside the hero's turn")


func _thorns() -> void:
	for gear: String in ["", WARPLATE]:
		await _fresh("enemy_gargoyle", gear)
		fsm.skip_turn()
		var seen: bool = false
		for g: int in range(1500):
			await process_frame
			if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and fsm.hit_index < (fsm.active_attack["hits"] as Array).size() \
				and fsm._state_elapsed_ms >= int(((fsm.active_attack["hits"] as Array)[fsm.hit_index] as Dictionary)["impactTimeMs"]): hud._submit_defense("PARRY")
			if _tag() != null: seen = true; break
			if g > 60 and fsm.current_state == BattleFSM.State.PLAYER_DECISION: break
		ok(seen != gear.is_empty(), "a parry %s the thorns' tag" % ("without the armour shows no" if gear.is_empty() else "in the armour shows"))
		if seen: ok(_tag()._key == "DEMON_THORNS", "it names the passive")
		ok(not GearHud.SHEETS.has("DEMON_THORNS"), "and draws no red thorns")


func _leaves(eid: String) -> void:
	await _fresh(eid)
	fsm.skip_turn()
	for g: int in range(1500):
		if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE: break
		await process_frame
	var am: Node = root.get_node("AudioManager")
	var was: Callable = am._enemy_sfx.play
	var heard: Array[String] = []
	am.play_key("sfx_hit_heavy", 0.4)   # a late layer of a skill
	hud._pause.open(); await _frames(3)
	hud._pause.close(); hud._pause.exit_confirmed.emit()
	am._enemy_sfx.play = func(k: String, _d: float = 0.0, _v: float = 0.0) -> void: heard.append(k)
	await _frames(30)
	var on: Array[String] = []
	for i: int in range(150):
		for p: Node in am.get_children():
			if p is AudioStreamPlayer and (p as AudioStreamPlayer).playing: on.append((p as AudioStreamPlayer).stream.resource_path.get_file())
		await process_frame
	ok(current_scene != null and current_scene.name == "MainHome", "%s: Home is open" % eid)
	ok(heard.is_empty(), "%s: no blow is heard at Home %s" % [eid, heard])
	ok(on.is_empty(), "%s: nothing of the fight plays on %s" % [eid, on.slice(0, 3)])
	ok((am._sfx_pool as Array).size() == 8 and (am._sfx_pool as Array).all(func(p: Node) -> bool: return is_instance_valid(p) and p.is_inside_tree()), "%s: the players are whole" % eid)
	am._enemy_sfx.play = was
