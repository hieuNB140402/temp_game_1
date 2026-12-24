extends SceneTree
## Demo capture (copy only): chapter 1-6 ELITE node with the Eclipsed Knight; the hero's basic attack lands and the Eclipsed Knight plays his hurt clip.
## One frame per tick from the hero's action until the Eclipsed Knight's turn starts. godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s <this> -- <out dir>

func _snap(out: String, name: String) -> void:
	root.get_viewport().get_texture().get_image().get_region(Rect2i(0, 200, 1080, 960)).save_png(out + "/" + name + ".png")


func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://knight_hurt_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_aldric_veyr"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	(em.get("nodes") as Array)[0]["enemyId"] = "enemy_eclipsed_knight"   # a normal node, forced to the Eclipsed Knight   # force the Eclipsed Knight at the 1-6 elite node
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	var fsm: BattleFSM = null
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 900:
		await process_frame
		g += 1
	for i: int in range(20): await process_frame
	fsm.submit_player_action(str(fsm.hero_data.get("basicAttackId", "")))
	var f: int = 0
	while f < 52:
		await process_frame
		_snap(out, "f_%03d" % f)
		f += 1
	print("frames ", f, " enemy hp ", fsm.enemy_hp)
	print("DONE")
	quit()
