extends SceneTree
## Demo capture of one attack of King Auremont: -- <out dir> <attack id> <plan>   plan: one word a hit, NONE,PARRY,DODGE

var out: String
var n: int = 0


func _snap() -> void:
	await process_frame
	root.get_viewport().get_texture().get_image().get_region(Rect2i(0, 130, 1080, 900)).save_png(out + "/f_%03d.png" % n)
	n += 1


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	var plan: PackedStringArray = args[2].split(",")
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://auremont_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 5, 5)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	(em.get("nodes") as Array)[0]["enemyId"] = "enemy_auremont"
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	var fsm: BattleFSM = null
	for x: Node in sc.find_children("*", "BattleFSM", true, false): fsm = x as BattleFSM
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 900:
		await process_frame
		g += 1
	for i: int in range(20): await process_frame
	fsm.player_max_hp = 9999; fsm.player_hp = 9999; root.get_node("EventBus").emit_signal("unit_hp_changed", true, 9999, 9999)
	if args.size() > 3: fsm.enemy_hp = int(args[3]); root.get_node("EventBus").emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)   #WOUND
	for i: int in range(50): await process_frame
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) == args[1]: fsm.active_attack = fsm.moves.shaped(fsm, a as Dictionary)
	fsm.moves.pending = {}
	fsm.skip_turn()
	print("HOMES hit ", (sc.find_children("*", "UnitActor", true, false) as Array).map(func(u: Node) -> Vector2: return u.get("_home_pos") as Vector2))
	print("ENEMY RIG attack ", fsm.active_attack.get("id", "?"))
	var tapped: Dictionary = {}
	var started: bool = false
	var hp: int = fsm.player_hp
	while n < 420:
		await _snap()
		var st: int = fsm.current_state
		if st == BattleFSM.State.ENEMY_TELEGRAPH: started = true
		if started and st == BattleFSM.State.PLAYER_DECISION: break
		if fsm.player_hp != hp:
			print("  hit lands at f ", n, " dmg ", hp - fsm.player_hp)
			hp = fsm.player_hp
		if st != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
		var hits: Array = fsm.active_attack.get("hits", [])
		var i: int = fsm.hit_index
		if i >= hits.size() or tapped.has(i): continue
		if fsm._state_elapsed_ms >= int((hits[i] as Dictionary).get("impactTimeMs", 0)) - 20:
			tapped[i] = true
			var want: String = plan[i] if i < plan.size() else "NONE"
			print("  hit ", i, " due at f ", n, " ", want, (" -> " + str(fsm.submit_defense_tap(want).get("result"))) if want != "NONE" else "")
	for k: int in range(42): await _snap()
	print("frames ", n)
	print("DONE")
	quit()
