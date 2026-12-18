extends "res://tools/modes/abyss_shot.gd"
## The Cursed Expedition on screen, for review: godot --path <proj> --resolution 540x960 --fixed-fps 30 -s tools/modes/cursed_shot.gd -- <out dir> [scene...]
## Every scene plays the real game on a temp save (chapter 1 cleared) and saves each frame to <out>/<scene>/f_###.png:
##   home     Home on 1-9 (cleared, CURSED x2): PLAY and the CURSED button, then 2-1 (not cleared yet): PLAY alone
##   sheet    CURSED tapped: the Curse sheet, three Curses taken (the rest shut), START, the cursed run's first node
##   victory  the last node of a 3-Curse run won: the victory card's lines, CONTINUE, Home with the new mark

const CURSED_SCENES: PackedStringArray = ["home", "sheet", "victory"]


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	var only: PackedStringArray = args.slice(1)
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager")
	em = root.get_node("ExpeditionManager")
	sm.save_path = "user://cursed_shot_tmp.dat"
	for s: String in CURSED_SCENES:
		if not only.is_empty() and not only.has(s): continue
		var dir: String = out + "/" + s
		DirAccess.make_dir_recursive_absolute(dir)
		print("SCENE ", s)
		await call("_cs_" + s, dir)
		if current_scene != null: current_scene.queue_free(); current_scene = null
		for i: int in range(5): await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("ALL DONE")
	quit()


## Chapter 1 cleared, 2-1 open; stage 1-9 selected with a CURSED x2 mark.
func _cursed_save() -> void:
	_save(true)
	var prog: Dictionary = sm.data["progression"]
	for i: int in range(1, 11): prog["clearedStages"]["1:%d" % i] = true
	prog["highestChapter"] = 2; prog["highestStage"] = 1
	prog["selectedChapter"] = 1; prog["selectedStage"] = 9
	CursedRun.record("1:9", 2)


func _home_scene() -> Node:
	var home: Node = load("res://scenes/home/MainHome.tscn").instantiate()
	root.add_child(home); current_scene = home
	for i: int in range(30): await process_frame
	return home


func _cs_home(dir: String) -> void:
	_cursed_save()
	var home: Node = await _home_scene()
	var f: int = await _frames(dir, 45, 0)
	_snap(dir + "/home_cursed.png")
	home.call("_shift_stage", 1)   # 1-10, then 2-1
	home.call("_shift_stage", 1)
	f = await _frames(dir, 30, f)
	_snap(dir + "/home_plain.png")


func _cs_sheet(dir: String) -> void:
	_cursed_save()
	var home: Node = await _home_scene()
	var f: int = await _frames(dir, 15, 0)
	(home.get("home_view").get("_cursed") as Button).pressed.emit()
	f = await _frames(dir, 25, f)
	_snap(dir + "/sheet_open.png")
	var host: Node = home.get("popup_host")
	var pick: CursedPicker = host.get_child(host.get_child_count() - 1) as CursedPicker
	for id: String in ["cu_wrath", "cu_hastened", "cu_burning_floor"]:
		(pick._list.get_node("Curse_" + id) as Button).pressed.emit()
		f = await _frames(dir, 14, f)
	_snap(dir + "/sheet_three.png")
	pick._start.pressed.emit()
	var g: int = 0
	while (current_scene == home or current_scene == null or current_scene.name != &"BattleScene") and g < 200:
		await process_frame; g += 1
		_snap("%s/f_%03d.png" % [dir, f]); f += 1
	f = await _frames(dir, 30, f)
	_snap(dir + "/run_start.png")
	f = await _frames(dir, 50, f)


func _cs_victory(dir: String) -> void:
	_cursed_save()
	em.call("start_stage_expedition", 1, 9, ["cu_wrath", "cu_hastened", "cu_burning_floor"])
	var nodes: Array = em.get("nodes")
	while int(em.get("node_index")) < nodes.size() - 1:   # every node before the boss, won
		if str((em.call("get_current_node") as Dictionary).get("type", "BATTLE")) == "BATTLE": em.call("record_battle_clear", 900, 3, {})
		em.call("advance_to_next_node")
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	print("  decline the pact ", _press("DECLINE"))   # the boss node offers a Blood Contract first
	for i: int in range(20): await process_frame
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.enemy_hp = 1
	var f: int = await _turn(dir, ["PARRY"])
	f = await _frames(dir, 90, f)
	_snap(dir + "/victory.png")
	print("  continue ", _press("CONTINUE"))
	var g: int = 0
	while (current_scene == null or current_scene.name != &"MainHome") and g < 200:
		await process_frame; g += 1
	f = await _frames(dir, 40, f)
	_snap(dir + "/home_after.png")
	print("  mark 1-9 now ", CursedRun.mark(1, 9))
