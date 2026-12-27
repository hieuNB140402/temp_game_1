extends SceneTree
## The daylight of King Auremont's last move over the whole field, on a long phone and a square screen: -- <out dir> <name>. Run with --resolution <w>x<h> (540x1260, 960x960).
func _initialize() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args(); DirAccess.make_dir_recursive_absolute(a[0])
	await process_frame
	var sm: Node = root.get_node("SaveManager"); sm.save_path = "user://dawn_tmp.dat"; sm.reset_save()
	var em: Node = root.get_node("ExpeditionManager"); em.call("start_stage_expedition", 5, 5); em.set("contract_prompted_for_node", 0)
	(em.get("nodes") as Array)[0]["enemyId"] = "enemy_auremont"
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate(); root.add_child(sc); current_scene = sc
	var hud: BattleHUD = sc.find_children("*", "BattleHUD", true, false)[0]
	while hud.fsm.current_state != BattleFSM.State.PLAYER_DECISION: await process_frame
	hud.fsm.current_state = BattleFSM.State.ENEMY_HIT_RESOLVE; hud.fsm.auto_process = false
	FalseDawn.turn(hud, [1.0, 0.01])
	for i: int in range(12): await process_frame
	root.get_viewport().get_texture().get_image().save_png(a[0] + "/" + a[1] + ".png")
	quit()
