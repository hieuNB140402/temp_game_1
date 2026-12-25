extends SceneTree
## Where the fighters stand (2026-12-23). In a real battle scene, on three screen shapes, every attack of every enemy is met with parries, dodges, hits and mixes of
## them; when the hero's turn is back both must stand on the spots the layout gave them, and the next enemy of a run must not inherit the place where the last one fell.
## Env STAND=<enemy id,...> plays only those. Needs --fixed-fps 60.

const SIZES: Array[Vector2i] = [Vector2i(1080, 1920), Vector2i(1080, 2400), Vector2i(1440, 1920)]
const PLANS: Array[String] = ["P", "D", "H", "HP", "PD", "DP", "PPH"]   # one letter a hit (the last repeats): parry, dodge, take it
var fails: int = 0
var checks: int = 0
var sc: Node
var hud: BattleHUD
var fsm: BattleFSM


func ok(cond: bool, what: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		if fails <= 25: print("FAIL ", what)


func _open(vp: Vector2i) -> void:
	if sc != null: sc.queue_free(); await process_frame
	root.size = vp
	var em: Node = root.get_node("ExpeditionManager"); em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0)
	sc = load("res://scenes/battle/BattleScene.tscn").instantiate(); root.add_child(sc); current_scene = sc
	for i: int in range(20): await process_frame
	hud = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	fsm = hud.fsm


func _spots() -> Array[float]:
	var m: Dictionary = ResponsiveLayout.compute_arena_metrics(ResponsiveLayout.get_viewport_size(hud))
	return [float(m["hero_x"]), float(m["enemy_x"])]


func _wait_turn(frames: int) -> void:
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < frames: await process_frame; g += 1


func _turn(atk: Dictionary, plan: String, off: int) -> void:
	fsm.player_hp = fsm.player_max_hp; fsm.enemy_hp = fsm.enemy_max_hp; fsm.enemy_break = 0
	fsm.active_attack = atk.duplicate(true)
	fsm.skip_turn()
	var done: int = -1
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 1500:
		await process_frame; g += 1
		if fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE or fsm.hit_index == done or fsm.hit_index >= (fsm.active_attack["hits"] as Array).size(): continue
		var hit: Dictionary = (fsm.active_attack["hits"] as Array)[fsm.hit_index] as Dictionary
		if fsm._state_elapsed_ms < int(hit["impactTimeMs"]) + off: continue
		done = fsm.hit_index
		var c: String = plan[mini(done, plan.length() - 1)]
		if c == "P" and not bool(hit.get("canParry", true)): c = "D"
		if c != "H": hud._submit_defense("PARRY" if c == "P" else "DODGE")
	var calm: int = 0
	g = 0
	while calm < 60 and g < 9000:   # a second at normal speed: the clash's slow motion starts a beat late and runs on real time, which a headless run outpaces
		await process_frame; g += 1
		calm = calm + 1 if Engine.time_scale >= 1.0 else 0


func _initialize() -> void:
	await process_frame
	var sm: Node = root.get_node("SaveManager"); sm.save_path = "user://stand_tmp_%s.dat" % OS.get_environment("STAND").md5_text().left(6); sm.reset_save()
	var dm: Node = root.get_node("DataManager")
	var only: PackedStringArray = OS.get_environment("STAND").split(",", false)
	var n: int = 0
	for vi: int in range(SIZES.size()):
		await _open(SIZES[vi])
		var spot: Array[float] = _spots()
		for e: Dictionary in (JSON.parse_string(FileAccess.get_file_as_string("res://data/enemies.json")) as Dictionary)["enemies"]:
			var eid: String = str(e["id"])
			if not only.is_empty() and not only.has(eid): continue
			fsm.start_expedition_node("hero_aldric_veyr", {"chapter": 0, "stage": 0, "rewards": {}}, {"type": "BATTLE", "role": "NORMAL", "enemyId": eid}, RunEffects.build([], {}, "NONE"), {})
			hud.sync_combat_actors()
			await _wait_turn(60)
			for atk: Dictionary in e["attacks"] as Array:
				if atk.has("reactTo"): continue
				for p: int in range(PLANS.size()):
					n += 1
					if vi > 0 and (n + vi) % 3 != 0: continue   # the other shapes take a third of the cases each
					await _turn(atk, PLANS[p], [-90, 0, 90][n % 3])
					ok(absf(hud.enemy_actor.position.x - spot[1]) < 3.0, "%s %s %s on %s: the enemy stands %d px off" % [eid, atk["id"], PLANS[p], SIZES[vi], roundi(hud.enemy_actor.position.x - spot[1])])
					ok(absf(hud.hero_actor.position.x - spot[0]) < 3.0, "%s %s %s on %s: the hero stands %d px off" % [eid, atk["id"], PLANS[p], SIZES[vi], roundi(hud.hero_actor.position.x - spot[0])])
		# a new node while both are out of place: the enemy fell at the hero's feet, the hero had not come back yet
		hud.enemy_actor.position.x -= 330.0; hud.hero_actor.position.x += 140.0
		hud._last_wave_idx = -1
		hud.sync_combat_actors()
		for i: int in range(240):   # 60 frames, or as long as he takes to come in (UnitEntrance)
			if i >= 60 and UnitEntrance.of(hud.enemy_actor) == null: break
			await process_frame
		ok(absf(hud.enemy_actor.position.x - spot[1]) < 3.0 and absf(hud.enemy_actor._home_pos.x - spot[1]) < 3.0, "the next enemy on %s: stands %d px off" % [SIZES[vi], roundi(hud.enemy_actor.position.x - spot[1])])
		ok(absf(hud.hero_actor._home_pos.x - spot[0]) < 3.0, "the hero's own spot at the next enemy on %s" % SIZES[vi])
	print("STANDTEST pass=%d fail=%d" % [checks - fails, fails])
	quit(1 if fails > 0 else 0)
