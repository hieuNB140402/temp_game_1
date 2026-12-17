extends SceneTree
## godot --path demo3 --resolution 540x960 -s rec_skill.gd -- <skill_id> <stacks> <stance 0-3> <seconds> <outdir> [shield]
func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var skill_id: String = args[0]
	var out: String = args[4]
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://rec_save_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(50): await process_frame
	var fsm: BattleFSM = null
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	fsm.hero_data["skillIds"] = [skill_id]
	fsm.enemy_max_hp = 100000; fsm.enemy_hp = 100000; fsm.enemy_max_break = 1000000
	fsm.force_crit_override = 0
	fsm.player_ap = 9
	fsm.karma.stacks = int(args[1])
	fsm.karma.stance = int(args[2]) as KarmaCombat.Stance
	if args.size() > 5: fsm.karma.shield = int(args[5])
	fsm.karma.notify()
	var guard: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and guard < 600: await process_frame; guard += 1
	for i: int in range(40): await process_frame
	var frames: Array = []
	var times: Array = []
	var t_ref: int = Time.get_ticks_msec()
	for i: int in range(18):
		await process_frame
		frames.append(root.get_viewport().get_texture().get_image()); times.append(Time.get_ticks_msec() - t_ref)
	var t_act: int = Time.get_ticks_msec() - t_ref
	print("SUBMIT_MS ", Time.get_ticks_msec()); print("submit ", skill_id, " -> ", fsm.submit_player_action(skill_id))
	var t_end: int = Time.get_ticks_msec() + int(float(args[3]) * 1000.0)
	while Time.get_ticks_msec() < t_end:
		await process_frame
		frames.append(root.get_viewport().get_texture().get_image()); times.append(Time.get_ticks_msec() - t_ref)
	for i: int in range(frames.size()):
		(frames[i] as Image).save_png(out + "/f%03d.png" % i)
	var f := FileAccess.open(out + "/times.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"times": times, "act": t_act}))
	f.close()
	print("RECDONE frames=", frames.size(), " stacks=", fsm.karma.stacks, " stance=", fsm.karma.stance, " ap=", fsm.player_ap)
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://rec_save_tmp.dat"))
	quit()
