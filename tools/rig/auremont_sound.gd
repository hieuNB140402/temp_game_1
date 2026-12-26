extends SceneTree
## King Auremont with his sounds, for a movie, on his own stage: PICK=<attack ids, hurt, stagger, reveal, death> godot --path <copy> --resolution 540x960 --fixed-fps 60 --write-movie <file>.avi
##   -s res://tools/rig/auremont_sound.gd . Without music, unless MUSIC=1. An attack may carry its defence: atk_x:PARRY/DODGE (one a hit, HIT the default). CUT = the movie frames of a pick.
var sc: Node
var fsm: BattleFSM


func _until(state: int, limit: int) -> void:
	var g: int = 0
	while fsm.current_state != state and g < limit:
		await process_frame
		g += 1


func _wait(n: int) -> void:
	for i: int in range(n): await process_frame


func _fight(enemy: String) -> void:
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://auremont_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 5, 5)
	var nodes: Array = em.get("nodes") as Array
	var last: int = nodes.size() - 1
	em.set("node_index", last if enemy == "" else 0); em.set("contract_prompted_for_node", last if enemy == "" else 0); em.set("battles_cleared", 0)
	if enemy != "": (nodes[0] as Dictionary)["enemyId"] = enemy
	sc = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	fsm = sc.get_node("BattleFSM") as BattleFSM
	await _wait(45)
	await _until(BattleFSM.State.PLAYER_DECISION, 900)
	await _wait(60 if enemy != "" else 190)
	fsm.player_max_hp = 90000; fsm.player_hp = 90000


func _attack(id: String, plan: PackedStringArray) -> void:
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) == id:
			fsm.moves.pending = {}
			fsm.active_attack = fsm.moves.shaped(fsm, a as Dictionary)
	fsm.skip_turn()
	var tapped: Dictionary = {}
	var started: bool = false
	while true:
		await process_frame
		var st: int = fsm.current_state
		if st == BattleFSM.State.ENEMY_TELEGRAPH: started = true
		if started and st == BattleFSM.State.PLAYER_DECISION: return
		if st != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
		var hits: Array = fsm.active_attack.get("hits", [])
		var i: int = fsm.hit_index
		if i >= hits.size() or tapped.has(i): continue
		if fsm._state_elapsed_ms >= int((hits[i] as Dictionary).get("impactTimeMs", 0)) - 20:
			tapped[i] = true
			var want: String = plan[mini(i, plan.size() - 1)]
			if want != "HIT": fsm.submit_defense_tap(want)


func _run() -> void:
	await _wait(3)   # the autoloads
	if not OS.has_environment("MUSIC"): root.get_node("AudioManager").call("set_music_volume", 0.0)
	for pick: String in OS.get_environment("PICK").split(","):
		var p: PackedStringArray = pick.split(":")
		await _fight("" if p[0] == "reveal" else "enemy_auremont")
		var basic: String = str(fsm.hero_data.get("basicAttackId", ""))
		if not p[0] in ["death", "reveal"]: fsm.enemy_max_hp = 90000; fsm.enemy_hp = 90000
		var a: int = Engine.get_process_frames()
		match p[0]:
			"hurt":
				fsm.submit_player_action(basic)
				await _wait(80)
			"stagger":
				fsm.enemy_shield = 0; fsm.enemy_break = fsm.enemy_max_break - 1
				fsm.submit_player_action(basic)
				await _wait(30)
				await _until(BattleFSM.State.PLAYER_DECISION, 400)
				await _wait(20)
				fsm.submit_player_action(basic)
				await _wait(190)
			"death", "reveal":
				fsm.enemy_shield = 0; fsm.enemy_hp = 1
				fsm.submit_player_action(basic)
				await _wait(520 if p[0] == "death" else 500)
			_:
				await _attack(p[0], p[1].split("/") if p.size() > 1 else PackedStringArray(["HIT"]))
				await _wait(42)
		print("CUT ", pick, " ", a, " ", Engine.get_process_frames())
		sc.queue_free()
		await _wait(3)
	quit()


func _initialize() -> void: _run()
