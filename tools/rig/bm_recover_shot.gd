extends SceneTree
## Demo capture (copy only): the chapter 1-6 ELITE node forced to the Black Tide Caller, one frame per tick through his idle (3.0 s at 30 fps), plus the rest frame.
## godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s res://tools/rig/bm_idle_shot.gd -- <out dir> [frames]

func _snap(out: String, name: String) -> void:
	root.get_viewport().get_texture().get_image().save_png(out + "/" + name + ".png")


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]
	var frames: int = int(args[1]) if args.size() > 1 else 73
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://bm_idle_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	(em.get("nodes") as Array)[0]["enemyId"] = "enemy_bloodmail"   # a normal node, forced to the Black Tide Caller   # the 1-6 elite node draws Malvok or Veyrath in the game: force the Black Tide Caller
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
		if r.view.global_position.x > 540.0: rv = r
	print("ENEMY RIG ", rv != null, " anim ", rv.rig.current if rv else "-")
	rv.rig.play("stunned", 0.0)
	var f: int = 0
	var h: int = 0
	for c: Variant in [["stunned", 40], ["recover", 34], ["idle", 14]]:
		rv.rig.play(str((c as Array)[0]), 0.0)
		for i: int in range(int((c as Array)[1])):
			await process_frame
			if h % 1 == 0: _snap(out, "f_%03d" % f); f += 1
			h += 1
	print("DONE")
	quit()
