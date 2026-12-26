extends SceneTree
## Demo capture of King Auremont's states in a real fight: -- <out dir> <hurt|stagger|defeated>

var out: String
var n: int = 0


func _snap() -> void:
	await process_frame
	root.get_viewport().get_texture().get_image().get_region(Rect2i(0, 330, 1080, 700)).save_png(out + "/f_%03d.png" % n)
	n += 1


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	var what: String = args[1]
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://auremont_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 5, 5)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	(em.get("nodes") as Array)[0]["enemyId"] = "enemy_auremont"
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	var fsm: BattleFSM = null
	for x: Node in sc.find_children("*", "BattleFSM", true, false): fsm = x as BattleFSM
	var g: int = 0
	fsm.player_max_hp = 99999; fsm.player_hp = 99999
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 900:
		await process_frame
		g += 1
	for i: int in range(20): await process_frame
	var rv: RigView = null
	for x: Node in sc.find_children("*", "RigView", true, false):
		if (x as RigView).view.global_position.x > 540.0: rv = x as RigView
	var basic: String = str(fsm.hero_data.get("basicAttackId", ""))
	print("ENEMY RIG ", rv != null, " parts ", rv.rig._sprites.size())
	match what:
		"idle":
			for i: int in range(192): await _snap()
		"hurt":
			fsm.submit_player_action(basic)
			for i: int in range(50): await _snap()
		"defeated":
			fsm.enemy_hp = 1
			fsm.submit_player_action(basic)
			for i: int in range(262): await _snap()
		"stagger":
			fsm.enemy_shield = 0; fsm.enemy_break = fsm.enemy_max_break - 1
			fsm.submit_player_action(basic)
			for i: int in range(20): await _snap()
			g = 0
			while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 200:
				await _snap()
				g += 1
			for i: int in range(20): await _snap()
			fsm.submit_player_action(basic)
			for i: int in range(120): await _snap()
	print("frames ", n, " clip ", rv.rig.current if is_instance_valid(rv) else "-")
	print("DONE")
	quit()
