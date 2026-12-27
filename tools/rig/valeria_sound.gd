extends SceneTree
##
## Valeria with her sounds, for a movie: PICK=<short names, basic, counter, execute> godot --path <copy> --resolution 540x960 --fixed-fps 60 --write-movie <file>.avi
##   -s res://tools/rig/valeria_sound.gd . One fight each, no music. CUT = the movie frames of a skill, CLOCK = real ms at every 10 ms of the picture (hit-stops).
const HERO: String = "hero_valeria_veyr"
const BUILD: Array = ["sk_valeria_nib", "sk_valeria_barrage", "sk_valeria_guillotine"]
const LONG: Dictionary = {"nib": 1.6, "awaken": 2.6, "tendon": 1.8, "barrage": 2.2, "riposte": 1.8, "fang": 2.2, "storm": 2.6, "wave": 2.0, "breaker": 2.2, "lance": 2.2, "harvest": 2.4, "guillotine": 2.3, "judgment": 2.6, "execute": 5.4}   # seconds: the clip outlasts it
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
	fsm.enemy_max_hp = 6000; fsm.enemy_hp = 6000; fsm.enemy_max_break = 99999   # his stagger would sound into the skill
	k = 0


## For --write-movie: each skill in PICK (basic, counter, execute or a skill's short name) once, no music; prints the movie frames it takes.
func _sound() -> void:
	root.get_node("AudioManager").call("set_music_volume", 0.0)
	for n: String in OS.get_environment("PICK").split(","):
		await _fight(BUILD)
		fsm.hero_data["skillIds"] = ["sk_valeria_" + n]
		while fsm.current_state != BattleFSM.State.PLAYER_DECISION: await process_frame
		for i: int in range(75): await process_frame
		while sc.find_children("*", "UnitActor", true, false).any(func(u: Node) -> bool: return UnitEntrance.of(u as UnitActor) != null): await process_frame   # both have come in
		for i: int in range(60): await process_frame
		fsm._set_player_ap(9); fsm.force_crit_override = 0
		var a: int = Engine.get_process_frames()
		if n == "execute":
			fsm._stunned["enemy"] = true
			if OS.has_environment("CORRUPT"):   # in her Corrupted form, with its own voice
				(fsm.mech.hero as CrimsonCombat).dark = true
				for i: int in range(3): await process_frame
			a = Engine.get_process_frames(); print("ult ", fsm.mech.try_execute(fsm))
		elif n == "counter":
			fsm.submit_player_action("sk_valeria_basic")
			while fsm.current_state != BattleFSM.State.PLAYER_COUNTERATTACK:
				if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE: _defend()
				await process_frame
			a = Engine.get_process_frames()
		elif n == "parry":   # up to her counter, so that the parry is heard by itself
			fsm.submit_player_action("sk_valeria_basic")
			while fsm.current_state != BattleFSM.State.PLAYER_COUNTERATTACK and fsm.current_state != BattleFSM.State.PLAYER_DECISION:
				if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE: _defend()
				await process_frame
			a = Engine.get_process_frames() - 40
			while Engine.get_process_frames() - a < 62: await process_frame
			print("CUT parry %d %d" % [a, Engine.get_process_frames()])
			sc.queue_free(); await process_frame
			continue
		else:
			print(n, " ", fsm.submit_player_action("sk_valeria_" + n))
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
	sm.save_path = "user://valeria_sound_%d.dat" % OS.get_process_id()
	sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = HERO
	(sm.data["roster"]["unlockedHeroes"] as Array).append(HERO)
	SaveMigration.sync_roster(sm.data, root.get_node("DataManager"))
	await _sound()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("ALL DONE")
	quit()
