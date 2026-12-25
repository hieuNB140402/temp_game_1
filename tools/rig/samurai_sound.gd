extends SceneTree
## (tools/audio/samurai_cues.json holds the delays in real ms, the hit-stops counted in: they are measured with the CLOCK lines this prints.)
## The Samurai with his sounds, for a movie: PICK=<short names, basic, counter, execute> godot --path <copy> --resolution 540x960 --fixed-fps 60 --write-movie <file>.avi
##   -s res://tools/rig/samurai_sound.gd . One fight each, no music. CUT = the movie frames of a skill, CLOCK = real ms at every 10 ms of the picture (hit-stops).
const HERO: String = "hero_hellfire_samurai"
const BUILD: Array = ["sk_karma_wave", "sk_karma_guard", "sk_karma_mark"]
const LONG: Dictionary = {"rush": 3.0, "chain": 2.1, "wave": 1.9, "guard": 2.0, "sever": 2.7, "realm": 2.7, "step": 2.2, "absorb": 2.0, "body": 2.0, "mark": 1.8, "riposte": 1.9}   # seconds: the clip and its sounds outlast its state
var sc: Node
var fsm: BattleFSM
var k: int = 0


func _defend() -> void:
	var hits: Array = fsm.active_attack.get("hits", []) as Array
	if fsm.hit_index < hits.size() and float(fsm._state_elapsed_ms) >= float((hits[fsm.hit_index] as Dictionary).get("impactTimeMs", 0)) - 60.0: fsm.submit_defense_tap("PARRY")


## Every node bought, these six equipped.
func _equip(ids: Array) -> void:
	var tm: Node = root.get_node("SkillTreeManager")
	root.get_node("SaveManager").data["currencies"]["hellEmber"] = 9999
	root.get_node("SaveManager").data["currencies"]["gold"] = 999999
	for n: Dictionary in (root.get_node("DataManager").call("get_skill_tree", HERO) as Dictionary)["nodes"]: tm.call("unlock", HERO, str(n["id"]))
	for id: String in (tm.call("get_loadout", HERO) as Array).duplicate(): tm.call("toggle_equip", HERO, id)
	for id: String in ids: tm.call("toggle_equip", HERO, id)


func _fight(skills: Array) -> void:
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	(em.get("nodes") as Array)[0]["enemyId"] = "enemy_gargoyle"
	_equip(skills)
	sc = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	fsm = sc.get_node("BattleFSM") as BattleFSM
	fsm.enemy_max_hp = 6000; fsm.enemy_hp = 6000
	k = 0


## For --write-movie: each skill in PICK (basic, counter, execute or a skill's short name) once, no music; prints the movie frames it takes.
func _sound() -> void:
	root.get_node("AudioManager").call("set_music_volume", 0.0)
	for n: String in OS.get_environment("PICK").split(","):
		await _fight(BUILD)
		fsm.hero_data["skillIds"] = ["sk_karma_" + n]
		while fsm.current_state != BattleFSM.State.PLAYER_DECISION: await process_frame
		for i: int in range(130): await process_frame
		if fsm.karma != null and OS.has_environment("KF"): fsm.karma.stacks = int(OS.get_environment("KF")); fsm.karma.notify()   # Karma Fire on the enemy
		for i: int in range(60): await process_frame
		fsm._set_player_ap(9); fsm.force_crit_override = 0
		var a: int = Engine.get_process_frames()
		if n == "execute":
			fsm._stunned["enemy"] = true
			a = Engine.get_process_frames(); print("ult ", fsm.mech.try_execute(fsm))
		elif n == "counter":
			fsm.submit_player_action("sk_hellfire_basic")
			while fsm.current_state != BattleFSM.State.PLAYER_COUNTERATTACK:
				if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE: _defend()
				await process_frame
			a = Engine.get_process_frames()
		else:
			print(n, " ", fsm.submit_player_action("sk_karma_" + n))
		var st: int = fsm.current_state
		var game: float = 0.0   # the picture's clock: it stands still or crawls in a hit-stop, the sounds' does not
		var next: float = 0.0
		var line: String = ""
		while fsm.current_state == st or Engine.get_process_frames() - a < int(LONG.get(n, 1.4) * 60.0):
			await process_frame
			game += Engine.time_scale / 60.0
			while next <= game: line += "%d " % roundi(float(Engine.get_process_frames() - a) * 1000.0 / 60.0); next += 0.01
		print("CLOCK ", n, " ", line)   # real ms at every 10 ms of the picture
		print("CUT %s %d %d" % [n, a, Engine.get_process_frames()])
		for i: int in range(50): await process_frame
		sc.queue_free(); await process_frame
	sc = null


func _initialize() -> void:
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://samurai_sound_%d.dat" % OS.get_process_id()
	sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = HERO
	(sm.data["roster"]["unlockedHeroes"] as Array).append(HERO)
	SaveMigration.sync_roster(sm.data, root.get_node("DataManager"))
	await _sound()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("ALL DONE")
	quit()
