extends "res://tools/rig/valeria_shot.gd"
## One fight for each move in PICK (short names; counter, execute, parry, dodge too), pictures from the moment it starts: <out>/<name>/f_####.png. DARK=1: as the Corrupted form.


func _initialize() -> void: _each.call_deferred()


func _wait_state(st: int) -> void:
	for i: int in range(1500):
		if fsm.current_state == st: return
		if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE: _defend()
		await process_frame


func _each() -> void:
	out = OS.get_cmdline_user_args()[0]
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://valeria_shot.dat"
	sm.reset_save(); Loc.apply_env()
	(sm.data["roster"]["unlockedHeroes"] as Array).append(HERO)
	sm.data["roster"]["selectedHeroId"] = HERO
	SaveMigration.sync_roster(sm.data, root.get_node("DataManager"))
	root.get_node("AudioManager").call("set_music_volume", 0.0)
	for n: String in OS.get_environment("PICK").split(","):
		await _fight(BUILD)
		fsm.hero_data["skillIds"] = ["sk_valeria_" + n, "sk_valeria_awaken"]
		await _wait_state(BattleFSM.State.PLAYER_DECISION)
		if OS.has_environment("FOE"):   # his entrance over first
			for i: int in range(220): await process_frame
		if OS.get_environment("DARK") == "1":
			for i: int in range(40): await process_frame   # a skill sent in the turn's first frame loses its clip
			fsm._set_player_ap(9); fsm.submit_player_action("sk_valeria_awaken")
			for i: int in range(5): await process_frame
			await _wait_state(BattleFSM.State.PLAYER_DECISION)
		for i: int in range(130): await process_frame   # the entrances' last stones are gone
		DirAccess.make_dir_recursive_absolute(out + "/" + n); k = 0
		fsm._set_player_ap(9); fsm.force_crit_override = 0
		if n == "execute":
			(fsm.mech.hero as CrimsonCombat).add_marks(fsm, 5)
			fsm._stunned["enemy"] = true
			print(n, " ", fsm.mech.try_execute(fsm))
		elif n in ["dodge", "hurt", "defeat"]:   # the enemy's turn, from its start
			if n == "defeat": fsm.player_hp = 1; fsm.revive_used = true
			fsm.submit_player_action("sk_valeria_basic")
			for i: int in range(400):
				if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE: break
				await process_frame
			for i: int in range(110):
				var hits: Array = fsm.active_attack.get("hits", []) as Array
				if n == "dodge" and fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and fsm.hit_index < hits.size() and float(fsm._state_elapsed_ms) >= float((hits[fsm.hit_index] as Dictionary).get("impactTimeMs", 0)) - 90.0: fsm.submit_defense_tap("DODGE")
				await _run(out + "/" + n, 1)
			sc.queue_free(); await process_frame
			continue
		elif n == "counter":
			fsm.submit_player_action("sk_valeria_basic")
			await _wait_state(BattleFSM.State.PLAYER_COUNTERATTACK)
		else: print(n, " ", fsm.submit_player_action("sk_valeria_" + n))
		var st: int = fsm.current_state
		while fsm.current_state == st and k < 170: await _run(out + "/" + n, 1)
		await _run(out + "/" + n, 12)
		sc.queue_free(); await process_frame
	sc = null
	quit(0)
