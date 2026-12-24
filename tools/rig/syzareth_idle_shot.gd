extends SceneTree
## Demo capture: the first normal node forced to Syzareth, one frame a tick through its idle.
## ... -s res://tools/rig/syzareth_idle_shot.gd -- <out dir> [frames] [twin]

func _snap(out: String, name: String) -> void:
	root.get_viewport().get_texture().get_image().get_region(Rect2i(0, 200, 1080, 1000)).save_png(out + "/" + name + ".png")


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0]
	var frames: int = int(args[1]) if args.size() > 1 else 73
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://syzareth_idle_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	(em.get("nodes") as Array)[0]["enemyId"] = "enemy_syzareth"   # a normal node, forced to the Skullbeak   # the 1-6 elite node draws Malvok or Veyrath in the game: force the Skullbeak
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
	if args.size() > 2 and args[2] == "twin": RigForm.wear(rv.rig, args[2])
	rv.rig.play("idle", 0.0)
	await process_frame
	var from: int = int(args[3]) if args.size() > 3 else 0   # a part of the loop, so that several captures can run side by side
	for i: int in range(from - 30, frames):   # a second of run-up: the dark follows its clip
		rv.rig.set_meta("flicker_t", float(i + 192) / 30.0)
		var sh: DreadShroud = rv.get_node_or_null("DreadShroud") as DreadShroud
		if sh != null: sh._t = float(i + 192) / 30.0
		rv.rig.seek("idle", fposmod(float(i) / 30.0, 6.4))
		await process_frame
		if i >= from: _snap(out, "f_%03d" % i)
	print("DONE")
	quit()
