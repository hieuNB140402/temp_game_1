extends SceneTree
## Demo capture (copy only): the chapter 1-10 BOSS node with Veyrath (the chapter-final boss), one frame per tick through his idle (3.2 s at 30 fps), plus the rest frame.
## godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s res://tools/rig/veyrath_idle_shot.gd -- <out dir> [frames]

func _snap(out: String, name: String) -> void:
	root.get_viewport().get_texture().get_image().save_png(out + "/" + name + ".png")


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]
	var frames: int = int(args[1]) if args.size() > 1 else 97
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://veyrath_boss_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 10)
	em.set("node_index", 6); em.set("contract_prompted_for_node", 6); em.set("battles_cleared", 4)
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
		var r: RigView = n as RigView
		print("rigview ", r.get_path(), " x ", r.view.global_position.x, " rig ", r.rig.meta.get("display", 0) if r.rig else -1)
		if r.view.global_position.x > 540.0: rv = r
	print("enemy ", fsm.enemy_data.get("id", ""), " state ", fsm.current_state)
	print("ENEMY RIG ", rv != null, " anim ", rv.rig.current if rv else "-")
	rv.rig.play("idle", 0.0)
	await process_frame
	for i: int in range(frames):
		rv.rig.seek("idle", float(i) / 30.0)
		await process_frame
		_snap(out, "f_%03d" % i)
	print("DONE")
	quit()
