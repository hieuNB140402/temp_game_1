extends SceneTree
## Capture of the skies of chapters 4 and 5: a real stage run on node 0; the hero uses his basic attack, the enemy's hits are answered by the plan of the turn.
## godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s res://tools/rig/sky_shot.gd -- <out dir> <chapter> <stage> <hero id> <plan1> [plan2 ...]
## A plan is NONE, PARRY, DODGE or PERFECT (parry, or dodge where the hit cannot be parried). Every second frame is saved.

func _initialize() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = a[0]
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://sky_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = a[3]
	Loc.apply_env()   # BLADE_LANG=vi
	for s: Dictionary in root.get_node("DataManager").call("get_all_stages"): sm.data["progression"]["clearedStages"]["%d:%d" % [int(s["chapter"]), int(s["stage"])]] = true
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", int(a[1]), int(a[2]))
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	((em.get("nodes") as Array)[0] as Dictionary)["atkScale"] = 1.6
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	var fsm: BattleFSM = null
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	fsm.force_crit_override = 0
	var f: int = 0
	var turn: int = 0
	var seen: int = -1
	var tapped: int = -1
	var wait: int = 0
	while f < 1500 and turn <= a.size() - 4:
		await process_frame
		if f % 2 == 0: root.get_viewport().get_texture().get_image().save_png("%s/f_%04d.png" % [out, f / 2])
		f += 1
		var st: int = fsm.current_state
		if st != seen:
			seen = st; wait = 0; tapped = -1
			if st == BattleFSM.State.PLAYER_DECISION:
				var sky: SkyRule = fsm.run_fx.sky
				print("shot %d turn %d phase %s flames %d burned %d hp %d" % [f / 2, turn, sky.phase(), sky.flames, sky.burned, fsm.player_hp])
		wait += 1
		if st == BattleFSM.State.PLAYER_DECISION and wait == 50:
			turn += 1
			if turn <= a.size() - 4: fsm.submit_player_action(str(fsm.hero_data["basicAttackId"]))
		if st != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
		var hits: Array = fsm.active_attack.get("hits", []) as Array
		if fsm.hit_index >= hits.size() or tapped == fsm.hit_index: continue
		var h: Dictionary = hits[fsm.hit_index]
		if fsm._state_elapsed_ms < int(h["impactTimeMs"]) - 20: continue
		tapped = fsm.hit_index
		var plan: String = a[3 + clampi(turn, 1, a.size() - 4)]
		if plan == "PERFECT": plan = "PARRY" if bool(h.get("canParry", true)) else "DODGE"
		if plan != "NONE": print("  tap ", plan, " ", (fsm.submit_defense_tap(plan) as Dictionary).get("result"))
	print("shot DONE ", f)
	quit()
