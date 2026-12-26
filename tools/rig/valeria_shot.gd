extends SceneTree
## Captures of Valeria Veyr in the real screens: godot --path <copy> --resolution 540x960 --fixed-fps 30 -s res://tools/rig/valeria_shot.gd -- <out dir> <scene...>
##   ui      Home, the Hero tab, the Shop, her skill tree, her story (<out>/ui_*.png)
##   half    a fight at half HP: her turn opens with the change, "YOUR TURN", then Heartseeker and Threefold Sever in the corrupted form
##   skill   Ashen Awakening by the skill, then Parting Cut and Scarlet Storm; the skill stays locked. With PICK=<ids> these skills instead
##   next    two fights of a run: she comes into the second already changed (f), and at half HP not yet changed (g)
##   sound   for --write-movie <file>.avi: PICK=<short names>, one fight each, the sounds the game plays
##   hold    a skill held: its card, with Marks on the enemy
## Frames in <out>/<scene>/f_####.png. BLADE_LANG=vi for Vietnamese.
const HERO: String = "hero_valeria_veyr"
const BUILD: Array = ["sk_valeria_nib", "sk_valeria_riposte", "sk_valeria_barrage", "sk_valeria_storm", "sk_valeria_judgment", "sk_valeria_awaken"]
var out: String
var sc: Node
var fsm: BattleFSM
var k: int = 0


func _snap(p: String) -> void: root.get_viewport().get_texture().get_image().save_png(p)


func _run(dir: String, n: int) -> void:
	for i: int in range(n):
		await process_frame
		_snap("%s/f_%04d.png" % [dir, k]); k += 1


func _until_decision(dir: String, most: int) -> void:
	for i: int in range(most):
		if fsm.current_state == BattleFSM.State.PLAYER_DECISION: return
		if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE: _defend()
		await _run(dir, 1)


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
	(em.get("nodes") as Array)[0]["enemyId"] = OS.get_environment("FOE") if OS.has_environment("FOE") else "enemy_gargoyle"
	_equip(skills)
	sc = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	fsm = sc.get_node("BattleFSM") as BattleFSM
	fsm.enemy_max_hp = 6000; fsm.enemy_hp = 6000
	k = 0


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://valeria_shot.dat"
	sm.reset_save(); Loc.apply_env()
	(sm.data["roster"]["unlockedHeroes"] as Array).append(HERO)
	sm.data["roster"]["selectedHeroId"] = HERO
	SaveMigration.sync_roster(sm.data, root.get_node("DataManager"))
	for s: String in args.slice(1):
		var dir: String = out + "/" + s
		if s != "sound": DirAccess.make_dir_recursive_absolute(dir if s != "ui" else out)
		if s == "ui": await _ui(sm)
		elif s == "half":
			await _fight(BUILD)
			await _until_decision(dir, 300)
			fsm.player_hp = int(float(fsm.player_max_hp) * 0.45)
			fsm.submit_player_action("sk_valeria_basic")
			await _run(dir, 2)
			await _until_decision(dir, 400)
			await _run(dir, 45)
			for sid: String in ["sk_valeria_nib", "sk_valeria_barrage"]:
				fsm._set_player_ap(9); fsm.submit_player_action(sid); await _run(dir, 2); await _until_decision(dir, 400); await _run(dir, 40)
		elif s == "skill" or s == "hold":
			await _fight(BUILD)
			await _until_decision(dir, 300)
			await _run(dir, 45)
			if s == "skill":
				for sid: String in (OS.get_environment("PICK").split(",") if OS.has_environment("PICK") else PackedStringArray(["sk_valeria_awaken", "sk_valeria_riposte", "sk_valeria_storm"])):
					fsm._set_player_ap(9); print(sid, " ", fsm.submit_player_action(sid)); await _run(dir, 2); await _until_decision(dir, 400); await _run(dir, 40)
			else:
				(fsm.mech.hero as CrimsonCombat).add_marks(fsm, 3); fsm._set_player_ap(9)
				for b: Node in sc.find_children("*", "Button", true, false):
					if (b as Button).is_visible_in_tree() and b.find_parent("SkillButtons") != null:
						(b as Button).button_down.emit(); await _run(dir, 70); (b as Button).button_up.emit(); await _run(dir, 4)
		elif s == "next": await _next(dir)
		elif s == "sound": await _sound()
		if sc != null: sc.queue_free(); sc = null; await process_frame
	print("ALL DONE")
	quit()


## For --write-movie: each skill in PICK (basic, counter, execute or a skill's short name) once, no music; prints the movie frames it takes.
func _sound() -> void:
	root.get_node("AudioManager").call("set_music_volume", 0.0)
	for n: String in OS.get_environment("PICK").split(","):
		await _fight(BUILD)
		fsm.hero_data["skillIds"] = ["sk_valeria_" + n]
		while fsm.current_state != BattleFSM.State.PLAYER_DECISION: await process_frame
		for i: int in range(75): await process_frame
		fsm._set_player_ap(9); fsm.force_crit_override = 0
		var a: int = Engine.get_process_frames()
		if n == "execute":
			(fsm.mech.hero as CrimsonCombat).add_marks(fsm, 5)
			fsm._stunned["enemy"] = true
			a = Engine.get_process_frames(); print("ult ", fsm.mech.try_execute(fsm))
		elif n == "counter":
			fsm.submit_player_action("sk_valeria_basic")
			while fsm.current_state != BattleFSM.State.PLAYER_COUNTERATTACK:
				if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE: _defend()
				await process_frame
			a = Engine.get_process_frames()
		else: print(n, " ", fsm.submit_player_action("sk_valeria_" + n))
		var st: int = fsm.current_state
		var game: float = 0.0   # the picture's clock: it stands still or crawls in a hit-stop, the sounds' does not
		var next: float = 0.0
		var line: String = ""
		while fsm.current_state == st:
			await process_frame
			game += Engine.time_scale / 60.0
			while next <= game: line += "%d " % roundi(float(Engine.get_process_frames() - a) * 1000.0 / 60.0); next += 0.01
		print("CLOCK ", n, " ", line)   # real ms at every 10 ms of the picture
		print("CUT %s %d %d" % [n, a, Engine.get_process_frames()])
		for i: int in range(50): await process_frame
		sc.queue_free(); await process_frame
	sc = null


func _ui(sm: Node) -> void:
	var home: MainHome = load("res://scenes/home/MainHome.tscn").instantiate() as MainHome
	root.add_child(home); current_scene = home
	for t: String in ["HOME", "HERO", "SHOP"]:
		home.switch_tab(t)
		for i: int in range(30): await process_frame
		_snap("%s/ui_%s.png" % [out, t.to_lower()])
	var tree := SkillTreePopup.new()
	root.add_child(tree)
	tree.open_for(HERO)
	for i: int in range(25): await process_frame
	_snap(out + "/ui_tree.png")
	tree.queue_free()
	var d := StoryDialog.new()
	root.add_child(d); d.open_for(root.get_node("DataManager").call("get_hero", HERO))
	for i: int in range(25): await process_frame
	_snap(out + "/ui_story.png")
	d.queue_free(); home.queue_free()


func _next(dir: String) -> void:
	for changed: bool in [true, false]:
		if sc != null: sc.queue_free(); await process_frame
		await _fight(BUILD)
		var keep: int = 0 if changed else 500
		await _until_decision(out, 0)
		while fsm.current_state != BattleFSM.State.PLAYER_DECISION: await process_frame
		if changed:
			fsm._set_player_ap(9); fsm.submit_player_action("sk_valeria_awaken")
			for i: int in range(90): await process_frame
		fsm.player_hp = int(float(fsm.player_max_hp) * 0.45)
		var em: Node = root.get_node("ExpeditionManager")
		em.call("record_battle_clear", fsm.player_hp, fsm.player_ap, RunCarry.capture(fsm), 0)
		(sc.get_node("HUD").get("_exp_overlay") as Node).call("_launch_battle_node", (em.get("nodes") as Array)[0])
		k = keep
		await _run(dir, 110)
