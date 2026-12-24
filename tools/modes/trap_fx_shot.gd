extends "res://tools/modes/treasure_shot.gd"
## The two traps of a Treasure Hunt gauntlet, for review: blade dodged, fire dodged, blade taken, fire taken. Same call as treasure_shot.gd,
## scene "traps". Prints the frame of every cue and impact.

const ORDER: Array[String] = ["blade", "fire", "blade", "fire"]


func _tt_trap(dir: String) -> void:
	var tr: TreasureRun = await _t_battle()
	await _walk_to(dir, tr, _first(tr, "TRAP"), 0)
	for n: Node in current_scene.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var hero: UnitActor = current_scene.find_children("HeroActor", "", true, false)[0] as UnitActor
	print("home ", hero.global_position)
	var g: int = 0
	var f: int = 0
	var set_up: bool = false
	var done: int = -1
	while g < 420:
		await process_frame; g += 1
		var hits: Array = fsm.active_attack.get("hits", [])
		if not set_up and not hits.is_empty():
			while hits.size() < 4: hits.append((hits[-1] as Dictionary).duplicate())
			while hits.size() > 4: hits.pop_back()
			for i: int in range(4):
				var lead: int = 700 if ORDER[i] == "fire" else 626
				hits[i]["trap"] = ORDER[i]; hits[i]["telegraphCueMs"] = 1400 + 1500 * i; hits[i]["impactTimeMs"] = 1400 + 1500 * i + lead
			set_up = true
		if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and fsm._state_elapsed_ms > 1200.0:
			_snap("%s/g_%03d.png" % [dir, f]); f += 1
			var i: int = fsm.hit_index
			if i < hits.size() and done < i and fsm._state_elapsed_ms >= float(hits[i]["impactTimeMs"]) - 40.0:
				done = i; print("impact ", ORDER[i], " frame ", f, " x ", hero.global_position.x)
				if i < 2: print("  ", fsm.submit_defense_tap("DODGE").get("result"))
		if fsm.current_state == BattleFSM.State.BATTLE_VICTORY: break
	for k: int in range(20): await process_frame; _snap("%s/g_%03d.png" % [dir, f]); f += 1
