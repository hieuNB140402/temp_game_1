extends SceneTree
## The Welltaster in a chapter 2 fight, a clip shown frame by frame (30 a second). STAGE=<chapter-stage> picks another place.
## godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s res://tools/rig/wt_idle_shot.gd -- <out dir> [clip] [seconds]

func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var clip: String = args[1] if args.size() > 1 else "idle"
	var secs: float = float(args[2]) if args.size() > 2 else 4.8
	DirAccess.make_dir_recursive_absolute(args[0])
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://wt_idle_tmp.dat"; sm.reset_save()
	var em: Node = root.get_node("ExpeditionManager")
	var at: PackedStringArray = (OS.get_environment("STAGE") if OS.has_environment("STAGE") else "2-1").split("-")
	em.call("start_stage_expedition", int(at[0]), int(at[1]))
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	var node: Dictionary = (em.get("nodes") as Array)[0] as Dictionary
	node["enemyId"] = "enemy_welltaster"; node.erase("enemyPool")
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	var fsm: BattleFSM = null
	for i: int in range(45): await process_frame
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 900:
		await process_frame
		g += 1
	for i: int in range(20): await process_frame
	var rv: RigView = null
	for n: Node in sc.find_children("*", "RigView", true, false):
		if (n as RigView).view.global_position.x > 540.0: rv = n as RigView
	print("ENEMY RIG ", rv != null, " head ", rv.point_world("head_top"), " feet ", rv.view.global_position)
	rv.rig.play(clip, 0.0)
	var a: int = int(OS.get_environment("FROM")) if OS.has_environment("FROM") else 0
	var b: int = int(OS.get_environment("TO")) if OS.has_environment("TO") else 99999
	for k: int in range(48 if a > 0 else 0): await process_frame   # the loops of effects run on
	for i: int in range(a, mini(b, int(secs * 30.0))):
		rv.rig.seek(clip, float(i) / 30.0)
		await process_frame
		root.get_viewport().get_texture().get_image().save_png(args[0] + "/f_%03d.png" % i)
	print("DONE")
	quit()
