extends "res://tools/modes/abyss_shot.gd"
## Burning Floor (Infernal Ground) for review, the same call as abyss_shot.gd with the scene "eruption": the eruption dodged, then taken.
## Only the eruptions are saved (g_###.png); prints the frame of each blow.


func _sc_eruption(dir: String) -> void:
	await _abyss_battle(12, ["cu_burning_floor"])
	var f: int = 0
	for taken: bool in [false, true]:
		await _wait_state(BattleFSM.State.PLAYER_DECISION)
		fsm.enemy_hp = fsm.enemy_max_hp; fsm.player_hp = fsm.player_max_hp
		fsm.active_attack = RunRules._with_eruption(fsm.moves.shaped(fsm, _first_attack()), fsm.run_fx.first("hazard"))
		var plan: Array = _plan()
		fsm.submit_player_action(str(fsm.hero_data.get("basicAttackId", "")))
		var tapped: Dictionary = {}
		var tail: int = -1
		for g: int in range(420):
			await process_frame
			var hits: Array = fsm.active_attack.get("hits", [])
			var i: int = fsm.hit_index
			var on: bool = fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE
			if tail > 0 or (on and i < hits.size() and bool((hits[i] as Dictionary).get("hazard", false))): _snap("%s/g_%03d.png" % [dir, f]); f += 1
			if tail > 0:
				tail -= 1
				if tail == 0: break
				continue
			if not on or i >= hits.size() or tapped.has(i): continue
			if fsm._state_elapsed_ms < int((hits[i] as Dictionary).get("impactTimeMs", 0)) - 20: continue
			tapped[i] = true
			if i == hits.size() - 1: tail = 34; print("blow frame ", f, " taken " if taken else " dodged ")
			if i < hits.size() - 1 or not taken: print("  ", fsm.submit_defense_tap(str(plan[i])).get("result"))
