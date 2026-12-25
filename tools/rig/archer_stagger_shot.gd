extends SceneTree
## Demo capture (copy only): chapter 1-6 ELITE node with the Sunpiercer. His Break gauge is set one blow short of full, the hero's basic attack
## breaks it: stagger -> stunned (he loses his turn) -> the hero hits him again inside the stagger (hurt_stunned) -> the turn ends -> recover.
## godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s <this> -- <out dir>

func _snap(out: String, name: String) -> void:
	if int(name.get_slice("_", 1)) % 2 == 1: return   # every other frame is enough for a 15 fps film
	root.get_viewport().get_texture().get_image().get_region(Rect2i(0, 200, 1080, 960)).save_png(out + "/" + name + ".png")


func _wait(fsm: BattleFSM, st: int, out: String, prefix: String, start: int, limit: int) -> int:
	var f: int = start
	while fsm.current_state != st and f < start + limit:
		await process_frame
		_snap(out, "%s_%03d" % [prefix, f]); f += 1
	return f


func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://archer_stagger_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_aldric_veyr"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	(em.get("nodes") as Array)[0]["enemyId"] = "enemy_sunpiercer"   # a normal node, forced to the Sunpiercer   # force the Sunpiercer at the 1-6 elite node
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	var fsm: BattleFSM = null
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 900:
		await process_frame
		g += 1
	for i: int in range(15): await process_frame
	fsm.enemy_break = fsm.enemy_max_break - 1
	var basic: String = str(fsm.hero_data.get("basicAttackId", ""))
	fsm.submit_player_action(basic)
	var f: int = 0
	for i: int in range(20):   # the blow lands
		await process_frame
		_snap(out, "f_%03d" % f); f += 1
	f = await _wait(fsm, BattleFSM.State.PLAYER_DECISION, out, "f", f, 400)   # stagger, his lost turn, back to the hero
	print("stunned ", fsm._stunned["enemy"], " at frame ", f)
	for i: int in range(30):   # the stunned loop
		await process_frame
		_snap(out, "f_%03d" % f); f += 1
	fsm.submit_player_action(basic)   # a hit inside the stagger, then the turn ends and he gets up
	for i: int in range(150):
		await process_frame
		_snap(out, "f_%03d" % f); f += 1
	print("frames ", f, " stunned ", fsm._stunned["enemy"], " state ", fsm.current_state)
	print("DONE")
	quit()
