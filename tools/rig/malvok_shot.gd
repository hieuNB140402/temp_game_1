extends SceneTree
## Malvok pilot capture in a battle: godot --path <proj> --resolution 540x960 --fixed-fps 30 -s malvok_shot.gd -- <out dir>
## layout -> the hero's basic attack (hurt) -> Trọng Trảm landing (HIT) -> Trọng Trảm dodged -> the killing blow and the death clip.

func _snap(out: String, name: String) -> void:
	root.get_viewport().get_texture().get_image().save_png(out + "/" + name + ".png")


func _frames(out: String, prefix: String, n: int, every: int = 1) -> void:
	for i: int in range(n):
		await process_frame
		if i % every == 0:
			_snap(out, "%s_%03d" % [prefix, i / every])


func _wait_state(fsm: BattleFSM, st: int, limit: int = 900) -> void:
	var g: int = 0
	while fsm.current_state != st and g < limit:
		await process_frame
		g += 1


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://malvok_demo_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	sm.data["progression"]["selectedChapter"] = 1; sm.data["progression"]["selectedStage"] = 1
	var em: Node = root.get_node("ExpeditionManager")   # the real flow: chapter 1-1, node 3 is the ELITE node, Malvok
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 2); em.set("contract_prompted_for_node", 2); em.set("battles_cleared", 2)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	var fsm: BattleFSM = null
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	await _wait_state(fsm, BattleFSM.State.PLAYER_DECISION)
	for i: int in range(20): await process_frame
	print("ENEMY ", fsm.enemy_data.get("id"), " hp ", fsm.enemy_hp, " attack ", fsm.active_attack.get("id"))
	_snap(out, "layout")
	var basic: String = str(fsm.hero_data.get("basicAttackId", ""))
	fsm.submit_player_action(basic)
	var f: int = 0
	var seen_enemy: bool = false
	while f < 400:   # the hero's blow (Malvok's hurt), then his whole turn: Trọng Trảm lands on the hero
		await process_frame
		_snap(out, "b_hit_%03d" % f)
		if fsm.current_state == BattleFSM.State.ENEMY_TELEGRAPH and not seen_enemy: print("TELEGRAPH at frame ", f); seen_enemy = true
		if seen_enemy and fsm.current_state == BattleFSM.State.PLAYER_DECISION: break
		f += 1
	print("hit frames ", f)
	await _wait_state(fsm, BattleFSM.State.PLAYER_DECISION)
	for i: int in range(10): await process_frame
	fsm.submit_player_action(basic)
	await _wait_state(fsm, BattleFSM.State.ENEMY_TELEGRAPH)
	var k: int = 0
	var dodged: bool = false
	while k < 100:
		await process_frame
		if not dodged and fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and fsm._state_elapsed_ms >= 1350:
			print("DODGE ", fsm.submit_defense_tap("DODGE").get("result"))
			dodged = true
		_snap(out, "c_dodge_%03d" % k)
		k += 1
	await _wait_state(fsm, BattleFSM.State.PLAYER_DECISION)
	for i: int in range(10): await process_frame
	fsm.enemy_hp = 1
	fsm.submit_player_action(basic)
	await _frames(out, "d_death", 120)
	print("END state ", fsm.current_state)
	quit()
