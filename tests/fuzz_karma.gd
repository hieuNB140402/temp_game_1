extends SceneTree
## Plays 300 random turns with the Hellfire Samurai (all 12 skills equipped, random parries) and checks the mechanic's invariants after every step: AP 0..9, Karma Fire 0..9,
## non-negative shield / timers, a valid stance, HP in range, and that the fight never gets stuck.
##   godot --headless --path . -s tests/fuzz_karma.gd        (prints FUZZ turns=N bad=M)
var bad: int = 0


func fail(msg: String) -> void:
	bad += 1
	if bad <= 10:
		print("FUZZFAIL ", msg)


func _initialize() -> void:
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://test_save_tmp.dat"
	sm.reset_save()
	seed(20260616)
	var fsm := BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_battle("hero_hellfire_samurai", 1, 1)
	var ids: Array[String] = ["sk_hellfire_basic", "sk_karma_chain", "sk_karma_wave", "sk_karma_rush", "sk_karma_pyre", "sk_karma_guard", "sk_karma_absorb", "sk_karma_riposte", "sk_karma_body", "sk_karma_mark", "sk_karma_step", "sk_karma_sever", "sk_karma_realm"]
	fsm.hero_data["skillIds"] = ids.slice(1)
	var turns: int = 0
	var steps: int = 0
	var last_progress: int = 0
	var casts: Dictionary = {}
	while turns < 300 and steps < 60000:
		steps += 1
		var k: KarmaCombat = fsm.karma
		if fsm.current_state == BattleFSM.State.PLAYER_DECISION:
			if fsm.enemy_hp < fsm.enemy_max_hp / 3:
				fsm.enemy_hp = fsm.enemy_max_hp
			if fsm.player_hp < fsm.player_max_hp / 4:
				fsm.player_hp = fsm.player_max_hp
			var pick: String = ids[randi() % ids.size()]
			if fsm.submit_player_action(pick):
				turns += 1
				casts[pick] = int(casts.get(pick, 0)) + 1
				last_progress = steps
		elif fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE:
			var hits: Array = fsm.active_attack.get("hits", []) as Array
			if fsm.hit_index < hits.size() and absi(int(fsm._state_elapsed_ms) - int((hits[fsm.hit_index] as Dictionary).get("impactTimeMs", 0))) < 45 and randf() < 0.5:
				fsm.submit_defense_tap("PARRY")
		elif fsm.current_state == BattleFSM.State.BATTLE_DEFEAT or fsm.current_state == BattleFSM.State.BATTLE_VICTORY or fsm.current_state == BattleFSM.State.REVIVE_PROMPT:
			fsm.player_hp = fsm.player_max_hp
			fsm.enemy_hp = fsm.enemy_max_hp
			fsm.revive_used = false
			fsm.change_state(BattleFSM.State.PLAYER_DECISION)
		fsm.step_combat(33)
		if fsm.player_ap < 0 or fsm.player_ap > fsm.player_max_ap: fail("AP out of range %d" % fsm.player_ap)
		if k.stacks < 0 or k.stacks > 9: fail("stacks out of range %d" % k.stacks)
		if k.shield < 0 or k.mark_turns < 0 or k.brittle_turns < 0 or k.realm_turns < 0 or k.body_turns < 0: fail("negative timer")
		if int(k.stance) < 0 or int(k.stance) > 3: fail("bad stance")
		if fsm.player_hp < 0 or fsm.player_hp > fsm.player_max_hp: fail("player hp out of range %d" % fsm.player_hp)
		if k.stance == KarmaCombat.Stance.REALM and k.realm_turns <= 0: fail("realm stance without turns")
		if steps - last_progress > 4000: fail("stuck in state %d" % fsm.current_state); break
	print("FUZZ turns=%d steps=%d bad=%d casts=%s" % [turns, steps, bad, JSON.stringify(casts)])
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_save_tmp.dat"))
	quit()
