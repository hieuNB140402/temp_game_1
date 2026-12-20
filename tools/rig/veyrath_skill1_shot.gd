extends SceneTree
## Demo capture (copy only): chapter 1-6 ELITE node with Veyrath. The hero skips two turns; Veyrath answers each with Lưỡi Hái Đôi Hắc Khí:
## the first time both cuts land (2 Tử Khí), the second the hero parries the first and dodges the second. One frame per tick.
## godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s <this> -- <out dir>

const PLANS: Array = [["NONE", "NONE"], ["PARRY", "DODGE"]]


func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://veyrath_s1_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 6)
	em.set("node_index", 3); em.set("contract_prompted_for_node", 3); em.set("battles_cleared", 2)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	var fsm: BattleFSM = null
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var f: int = 0
	for turn: int in range(PLANS.size()):
		var g: int = 0
		while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 900:
			await process_frame
			if turn > 0: _snap(out, f); f += 1
			g += 1
		for i: int in range(12): await process_frame; _snap(out, f); f += 1
		for a: Variant in fsm.enemy_data.get("attacks", []):   # his other attacks exist now: force this one (as the other skills' shots do)
			if str((a as Dictionary).get("id", "")) == "atk_veyrath_scythe": fsm.active_attack = fsm.moves.shaped(fsm, a as Dictionary)
		fsm.moves.pending = {}
		print("turn ", turn, " skip ", fsm.skip_turn(), " hp ", fsm.player_hp, " stacks ", EnemyPassives.miasma_stacks(fsm._statuses["player"]))
		var tapped: Dictionary = {}
		var started: bool = false
		var hp: int = fsm.player_hp
		while f < 600:
			await process_frame
			_snap(out, f); f += 1
			var st: int = fsm.current_state
			if st == BattleFSM.State.ENEMY_TELEGRAPH: started = true
			if started and st == BattleFSM.State.PLAYER_DECISION: break
			if fsm.player_hp != hp: print("  hit at f ", f, " dmg ", hp - fsm.player_hp, " stacks ", EnemyPassives.miasma_stacks(fsm._statuses["player"])); hp = fsm.player_hp
			if st != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
			var hits: Array = fsm.active_attack.get("hits", [])
			var i: int = fsm.hit_index
			if i >= hits.size() or tapped.has(i): continue
			if fsm._state_elapsed_ms >= int((hits[i] as Dictionary).get("impactTimeMs", 0)) - 20:
				tapped[i] = true
				var want: String = str((PLANS[turn] as Array)[i])
				print("  hit ", i, " ", want, " at f ", f, (" -> " + str(fsm.submit_defense_tap(want).get("result"))) if want != "NONE" else "")
	for k: int in range(20): await process_frame; _snap(out, f); f += 1
	print("frames ", f, " hp ", fsm.player_hp, "/", fsm.player_max_hp, " stacks ", EnemyPassives.miasma_stacks(fsm._statuses["player"]))
	print("DONE")
	quit()


func _snap(out: String, f: int) -> void:
	root.get_viewport().get_texture().get_image().save_png(out + "/f_%03d.png" % f)
