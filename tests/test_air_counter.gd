extends SceneTree
## The counter from the air (AirCounter, 2026-12-25): the last blow of the combo is dodged off the ground and the counter is earned, so the Samurai strikes from above.
##   godot --headless --fixed-fps 60 --path . -s tests/test_air_counter.gd

var ok: int = 0
var bad: int = 0


func chk(what: String, good: bool) -> void:
	if good: ok += 1
	else: bad += 1; print("FAIL ", what)


func _initialize() -> void:
	await process_frame
	await process_frame
	root.get_node("SaveManager").set("save_path", "user://test_air_counter.dat")
	const SAM: String = "hero_hellfire_samurai"
	await _one("over a wall of water", SAM, "enemy_eclipse_cantor", "atk_cantor_eclipse", "DODGE", 0, "counter_air")
	await _one("over an arrow", SAM, "enemy_sunpiercer", "atk_sunpiercer_homing", "DODGE", 0, "counter_air")
	await _one("Althea, over an arrow", "hero_althea_cineris", "enemy_sunpiercer", "atk_sunpiercer_homing", "DODGE", 0, "counter_air")
	await _one("Valeria, over an arrow", "hero_valeria_veyr", "enemy_sunpiercer", "atk_sunpiercer_homing", "DODGE", 0, "counter_air")
	await _one("a leap clear of the gate", SAM, "enemy_lantern_warlock", "atk_warlock_gate", "DODGE", 0, "counter_air")
	await _one("pressed early", SAM, "enemy_sunpiercer", "atk_sunpiercer_homing", "DODGE", 200, "counter_air")
	await _one("a dodge of a red blow on the ground keeps the run", SAM, "enemy_malvok", "atk_malvok_horn", "DODGE", 0, "counter")
	await _one("a parry last keeps the run", SAM, "enemy_gargoyle", "atk_gargoyle_combo", "PARRY", 0, "counter")
	await _one("a gold blow dodged on the ground earns none", SAM, "enemy_malvok", "atk_malvok_ripper", "DODGE", 0, "")
	await _one("a leap over the last imp, gold or not", SAM, "enemy_lantern_warlock", "atk_warlock_imps", "DODGE", 0, "counter_air")
	await _one("Aldric, over an arrow", "hero_aldric_veyr", "enemy_sunpiercer", "atk_sunpiercer_homing", "DODGE", 0, "counter_air")
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_air_counter.dat"))
	print("RESULT pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _one(what: String, hero: String, foe: String, attack: String, last: String, early: int, want: String) -> void:
	var sm: Node = root.get_node("SaveManager")
	var em: Node = root.get_node("ExpeditionManager")
	sm.call("reset_save")
	var roster: Dictionary = (sm.get("data") as Dictionary)["roster"] as Dictionary
	if not (roster["unlockedHeroes"] as Array).has(hero): (roster["unlockedHeroes"] as Array).append(hero)
	roster["selectedHeroId"] = hero
	SaveMigration.sync_roster(sm.get("data"), root.get_node("DataManager"))
	em.call("start_stage_expedition", 1, 1)
	(em.get("nodes") as Array)[0]["enemyId"] = foe
	var sc: Node = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate()
	root.add_child(sc)
	current_scene = sc
	var fsm: BattleFSM = sc.find_children("*", "BattleFSM", true, false)[0] as BattleFSM
	var hud: BattleHUD = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	var guard: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and guard < 600: await process_frame; guard += 1
	while (UnitEntrance.of(hud.hero_actor) != null or UnitEntrance.of(hud.enemy_actor) != null) and guard < 1200: await process_frame; guard += 1   # both have come in: nobody fights from where his entrance has him
	fsm.enemy_max_hp = 90000; fsm.enemy_hp = 90000
	fsm.moves.pending = {}
	for a: Variant in fsm.enemy_data["attacks"]:
		if str((a as Dictionary)["id"]) == attack: fsm.active_attack = fsm.moves.shaped(fsm, a as Dictionary)
	fsm.skip_turn()
	var act: UnitActor = hud.hero_actor
	var pose: String = ""
	var skill: String = ""
	var top: float = 0.0
	var gap: float = 0.0
	var floor_off: float = 0.0
	var hp: int = fsm.enemy_hp
	var tapped: Dictionary = {}
	guard = 0
	var turn: bool = false
	while guard < 1500 and not (turn and fsm.current_state == BattleFSM.State.PLAYER_DECISION):
		await process_frame
		guard += 1
		turn = turn or fsm.current_state == BattleFSM.State.ENEMY_TELEGRAPH
		if fsm.current_state == BattleFSM.State.PLAYER_COUNTERATTACK:
			skill = str(fsm._active_skill.get("id", ""))
			if act.current_pose.begins_with("counter"): pose = act.current_pose
			top = maxf(top, act._home_pos.y - act.position.y)
			if fsm.enemy_hp < hp:
				hp = 0; gap = hud.enemy_actor.position.x - act.position.x; floor_off = absf(act.position.y - act._home_pos.y)
		if fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
		var hits: Array = fsm.active_attack.get("hits", []) as Array
		var i: int = fsm.hit_index
		if i >= hits.size() or tapped.has(i): continue
		var is_last: bool = i == hits.size() - 1
		if fsm._state_elapsed_ms >= int((hits[i] as Dictionary)["impactTimeMs"]) - 20 - (early if is_last else 0):
			tapped[i] = true
			hud._submit_defense(last if is_last else "PARRY")
	chk("%s: %s (was %s)" % [what, want if want != "" else "no counter", pose], pose == want)
	chk("%s: the same counter skill" % what, skill == (str(fsm.hero_data["counterAttackId"]) if want != "" else ""))
	if want == "counter_air":
		chk("%s: up in the air first (%d)" % [what, int(top)], top > 280.0 and top < 420.0)
		if act.rig_view().rig.meta.has("ranged"): chk("%s: she stays up there for the blow (%d)" % [what, int(floor_off)], floor_off > 300.0)
		else: chk("%s: on the floor before it as the blow lands (%d, %d)" % [what, int(gap), int(floor_off)], gap > 150.0 and gap < 260.0 and floor_off < 1.0)
	for k: int in range(120): await process_frame
	var sh: Node2D = act.get_node_or_null("VisualRoot/Shadow") as Node2D
	chk("%s: home again (%s %s z %d)" % [what, act.position - act._home_pos, act.current_pose, act.z_index], act.position.distance_to(act._home_pos) < 1.0 and act.current_pose == "idle" and act.z_index == 0)
	chk("%s: his shadow under his feet" % what, sh == null or absf(sh.position.y) < 60.0)
	sc.queue_free()
	current_scene = null
	Engine.time_scale = 1.0
	for k: int in range(5): await process_frame
