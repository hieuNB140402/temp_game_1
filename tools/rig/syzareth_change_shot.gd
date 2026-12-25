extends SceneTree
## Demo capture of Syzareth's change of form in a real fight, the whole screen: a blow takes him under half his life, he changes (no attack), "ENEMY TURN", then the attacks named.
##   -- <out dir> [attack ids after the change, default atk_syzareth_hands,atk_syzareth_syzygy]

var out: String
var n: int = 0
var last: String = ""


func _snap(fsm: BattleFSM, plate: TurnPlate) -> void:
	await process_frame
	root.get_viewport().get_texture().get_image().save_png(out + "/f_%04d.png" % n)
	var now: String = "%s atk=%s change=%s plate=%s" % [BattleFSM.State.keys()[fsm.current_state], fsm.active_attack.get("id", "-"), not fsm.moves.change.is_empty(), plate.visible and plate._plate.visible]
	if now != last: print("f ", n, " ", now)
	last = now
	n += 1


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	var ids: PackedStringArray = (args[1] if args.size() > 1 else "atk_syzareth_hands,atk_syzareth_syzygy").split(",")
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://syzareth_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	(em.get("nodes") as Array)[0]["enemyId"] = "enemy_syzareth"
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	var fsm: BattleFSM = sc.find_children("*", "BattleFSM", true, false)[0] as BattleFSM
	var plate: TurnPlate = sc.find_children("*", "TurnPlate", true, false)[0] as TurnPlate
	var g: int = 0
	while (fsm.current_state != BattleFSM.State.PLAYER_DECISION or plate._on) and g < 900:
		await process_frame
		g += 1
	for i: int in range(10): await process_frame
	fsm.player_max_hp = 9999; fsm.player_hp = 9999
	fsm.enemy_max_hp = 9000; fsm.enemy_hp = 4501; fsm.enemy_shield = 0
	fsm.submit_player_action(str(fsm.hero_data.get("basicAttackId", "")))
	var turn: int = 0
	var was: int = -1
	while n < 1100 and turn < ids.size() + 1:
		await _snap(fsm, plate)
		var st: int = fsm.current_state
		if fsm.enemy_phase == 2 and st == BattleFSM.State.TURN_START and turn < ids.size() and str(fsm.active_attack["id"]) != ids[turn]:
			for a: Variant in fsm.enemy_data["attacks"]: if str((a as Dictionary)["id"]) == ids[turn]: fsm.active_attack = fsm.moves.shaped(fsm, a as Dictionary)
		if was == BattleFSM.State.ENEMY_TELEGRAPH and st != was: turn += 1
		if st == BattleFSM.State.PLAYER_DECISION and turn > 0 and not plate._on:
			if turn >= ids.size(): break
			for i: int in range(8): await _snap(fsm, plate)
			fsm.skip_turn()
		was = st
	for i: int in range(12): await _snap(fsm, plate)
	print("frames ", n, " DONE")
	quit()
