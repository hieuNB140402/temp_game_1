extends SceneTree
## Syzareth's end in a real fight, whole screen, with a count of what touches the edge of the rig's own picture: -- <out dir> <total|twin> [king] [each n-th frame]
## With "king" the fight is 5-5's, where King Auremont comes out of him.

func _initialize() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(a[0])
	var king: bool = a.has("king")
	var each: int = int(a[a.size() - 1]) if a[a.size() - 1].is_valid_int() else 1
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://syz_death_tmp_%d.dat" % OS.get_process_id(); sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 5, 5); em.set("contract_prompted_for_node", 0)
	var nodes: Array = em.get("nodes") as Array
	if king:
		for i: int in range(nodes.size()):
			if (nodes[i] as Dictionary).has("becomes"): em.set("node_index", i); em.set("contract_prompted_for_node", i)
	else: (nodes[0] as Dictionary)["enemyId"] = "enemy_syzareth"
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	var hud: BattleHUD = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	var g: int = 0
	while hud.fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 600:
		await process_frame
		g += 1
	while UnitEntrance.of(hud.enemy_actor) != null or UnitEntrance.of(hud.hero_actor) != null: await process_frame
	for i: int in range(20): await process_frame
	var rv: RigView = hud.enemy_actor.rig_view()
	if a[1] == "twin": RigForm.wear(rv.rig, "twin")
	print("FIGHT ", hud.fsm.enemy_data.get("id"), " state ", hud.fsm.current_state, " waited ", g, " seen ", root.get_visible_rect().size)
	hud.fsm.enemy_hp = 1; hud.fsm.enemy_shield = 0 if "enemy_shield" in hud.fsm else 0
	hud.fsm.submit_player_action(str(hud.fsm.hero_data.get("basicAttackId", "")))
	g = 0
	while not rv.rig.current in ["defeated", "burn"] and g < 150:
		await process_frame
		g += 1
	var n: int = 0
	var clip: String = rv.rig.current
	print("CLIP ", clip, " after ", g)
	for i: int in range(150):
		await process_frame
		if not is_instance_valid(rv): break
		var im: Image = rv._vp.get_texture().get_image()
		var hit: Array = [0, 0, 0, 0]
		var s: int = im.get_width()
		for k: int in range(0, s, 2):
			for e: int in range(4):
				var c: Color = im.get_pixel([k, k, 0, s - 1][e], [0, s - 1, k, k][e])
				if c.a > 0.05: hit[e] += 2
		if hit.max() > 0: print("EDGE t=%.2f top %d bottom %d left %d right %d" % ([rv.rig.time] + hit))
		if i % each == 0:
			var w: Image = root.get_viewport().get_texture().get_image()
			w.save_jpg(a[0] + "/f_%03d.jpg" % n, 0.9)
			n += 1
	print("DONE frames ", n)
	quit()
