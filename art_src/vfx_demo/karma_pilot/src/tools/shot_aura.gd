extends SceneTree
func _initialize() -> void:
	var out: String = "/tmp/claude-1000/s/521384565402/scratchpad/aura/"
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://rec_save_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(60): await process_frame
	var fsm: BattleFSM = null
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	fsm.enemy_max_hp = 100000; fsm.enemy_hp = 100000
	var k: KarmaCombat = fsm.karma
	var shots: Array = [["stacks0", 0, 0, 0, 0, 0], ["stacks2", 2, 0, 0, 0, 0], ["stacks5", 5, 0, 0, 0, 0], ["stacks9", 9, 0, 0, 0, 0],
		["marks", 4, 0, 2, 2, 0], ["stance_inferno", 0, 1, 0, 0, 0], ["stance_purgatory", 0, 2, 0, 0, 1], ["stance_realm", 0, 3, 0, 0, 2]]
	for s: Array in shots:
		k.stacks = int(s[1]); k.stance = int(s[2]) as KarmaCombat.Stance; k.mark_turns = int(s[3]); k.brittle_turns = int(s[4]); k.shield = int(s[5])
		if k.stance == KarmaCombat.Stance.REALM: k.realm_turns = 3
		k.notify()
		for i: int in range(70): await process_frame
		root.get_viewport().get_texture().get_image().save_png(out + "%s.png" % str(s[0]))
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://rec_save_tmp.dat"))
	print("AURADONE")
	quit()
