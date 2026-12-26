extends SceneTree
## An enemy with its sounds, for a movie: ENEMY=<id> PICK=<attack ids, hurt, stagger, death> godot --path <copy> --resolution 540x960 --fixed-fps 60
##   --write-movie <file>.avi -s res://tools/rig/enemy_sound.gd . No music. An attack may carry its defence: atk_x:PARRY or atk_x:HIT/DODGE (one per hit; HIT is
## the default). CUT = the movie frames of a pick (tools read them to cut the film).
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
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	(em.get("nodes") as Array)[0]["enemyId"] = enemy
	sc = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	fsm = sc.get_node("BattleFSM") as BattleFSM
	await _wait(45)
	await _until(BattleFSM.State.PLAYER_DECISION, 900)
	var g: int = 0
	while g < 500 and root.find_children("*", "UnitActor", true, false).any(func(u: Node) -> bool: return UnitEntrance.of(u) != null): g += 1; await process_frame   # both have come in
	await _wait(80)
	fsm.player_max_hp = 9000; fsm.player_hp = 9000
	root.get_node("EventBus").connect("unit_hp_changed", func(who: bool, hp: int, _m: int) -> void: print("HP ", who, " ", hp, " f ", Engine.get_process_frames()))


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
	if not OS.has_environment("MUSIC"): root.get_node("AudioManager").call("set_music_volume", 0.0)   # MUSIC=1: with the battle track
	for pick: String in OS.get_environment("PICK").split(","):
		await _fight(OS.get_environment("ENEMY"))
		var basic: String = str(fsm.hero_data.get("basicAttackId", ""))
		var p: PackedStringArray = pick.split(":")
		if p[0] != "death": fsm.enemy_max_hp = 9000; fsm.enemy_hp = 9000
		if OS.has_environment("FORM"):   # filmed in its second form (Syzareth: twin)
			for x: Node in root.find_children("*", "RigView", true, false):
				if (x as RigView).view.global_position.x > 270.0: RigForm.wear((x as RigView).rig, OS.get_environment("FORM"))
		var a: int = Engine.get_process_frames()
		match p[0]:
			"hurt":
				fsm.submit_player_action(basic)
				await _wait(95)
			"stagger":   # Break, his lost turn, a hit inside the stagger, then he gets up
				fsm.enemy_break = fsm.enemy_max_break - 1
				fsm.submit_player_action(basic)
				await _wait(30)
				await _until(BattleFSM.State.PLAYER_DECISION, 400)
				await _wait(20)
				fsm.submit_player_action(basic)
				await _wait(170)
			"phase":   # the blow that takes it into its second phase, then the opener it answers with
				fsm.enemy_hp = int(fsm.enemy_max_hp * 0.5) + 1
				fsm.submit_player_action(basic)
				await _until(BattleFSM.State.ENEMY_TELEGRAPH, 400)
				await _until(BattleFSM.State.PLAYER_DECISION, 1200)
				await _wait(15)
			"death":
				fsm.enemy_hp = 1
				fsm.submit_player_action(basic)
				await _wait(250)
			_:
				await _attack(p[0], p[1].split("/") if p.size() > 1 else PackedStringArray(["HIT"]))
				await _wait(15)
		print("CUT %s %d %d" % [pick.replace(":", "_").replace("/", "-"), a, Engine.get_process_frames()])
		await _wait(50)
		sc.queue_free(); await process_frame
	sc = null
	print("DONE")
	quit()


func _initialize() -> void:
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://enemy_sound_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = OS.get_environment("HERO") if OS.has_environment("HERO") else "hero_aldric_veyr"
	_run()
