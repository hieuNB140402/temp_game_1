extends "res://tools/rig/mem_walk.gd"
## Long frames where a run goes from one fight to the next: every stage named is played through (a foe falls to one basic blow), in real time.
##   ... --path <copy> --resolution 270x480 -s tools/rig/node_hitch.gd -- <hero id> <chapter-stage> ...
## "abyss-<n>": the first n floors of the Endless Abyss. HITCH: a frame of LONG ms or more, its place in the run and what was still being read; NODE: the longest frame and the memory of each step.

const LONG: float = 24.0
var _place: String = ""
var _was: int = 0
var _from: int = 0
var _worst: float = 0.0
var _all: Array[float] = []


func _watch() -> void:
	var now: int = Time.get_ticks_usec()
	var ms: float = float(now - _was) / 1000.0
	_was = now
	if _place.is_empty(): return
	_all.append(ms); _worst = maxf(_worst, ms)
	if ms >= LONG: print("HITCH|%s|%.0f ms at %d|to build %d, reading %d" % [_place, ms, Engine.get_process_frames() - _from, FxFlip.left(), FxFlip._coming.size()])


func _part(what: String) -> void:
	if not _place.is_empty():
		var m: Callable = func(k: int) -> float: return float(Performance.get_monitor(k)) / 1048576.0
		print("NODE|%s|longest %.0f ms|video %.0f MB|engine %.0f MB" % [_place, _worst, m.call(Performance.RENDER_VIDEO_MEM_USED), m.call(Performance.MEMORY_STATIC)])
	_worst = 0.0; _place = what; _from = Engine.get_process_frames()


func _initialize() -> void:
	seed(7)
	await process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var sm: Node = root.get_node("SaveManager")
	sm.set("save_path", "user://node_hitch.dat"); sm.call("reset_save")
	var d: Dictionary = sm.get("data") as Dictionary
	(d["roster"] as Dictionary)["unlockedHeroes"] = ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]
	d["tutorial"] = {"step": "DONE", "seen": TutorialFlow.LOOKS.duplicate() + ["RULES"]}
	change_scene_to_file("res://scenes/boot/Splash.tscn")
	await _at(&"MainHome")
	process_frame.connect(_watch)
	for s: String in args.slice(1):
		if s.begins_with("abyss"): await _abyss(args[0], int(s.get_slice("-", 1)))
		else: await _run(args[0], int(s.get_slice("-", 0)), int(s.get_slice("-", 1)), s)
		await home("Home after " + s)
	_all.sort()
	print("ALL|frames %d|median %.0f ms|p95 %.0f ms|p99 %.0f ms|longest %.0f ms" % [_all.size(), _all[_all.size() / 2], _all[int(_all.size() * 0.95)], _all[int(_all.size() * 0.99)], _all[-1]])
	quit()


func _run(hero: String, ch: int, st: int, name_: String) -> void:
	var hud: BattleHUD = await fight(ch, st, hero, name_)
	var em: Node = root.get_node("ExpeditionManager")
	var ov: ExpeditionOverlay = hud._exp_overlay
	var ns: Array = em.get("nodes") as Array
	for i: int in range(ns.size()):
		if str((ns[i] as Dictionary).get("type", "")) != "BATTLE": continue
		if i == ns.size() - 1: break
		_part("%s node %d %s falls" % [name_, i + 1, str((ns[i] as Dictionary)["enemyId"]).trim_prefix("enemy_")])
		hud.fsm.enemy_hp = 1; hud.fsm.enemy_hp_floor = 0
		hud.fsm.submit_player_action(str(hud.fsm.hero_data["basicAttackId"]))
		var t0: int = Time.get_ticks_msec()
		while not ov._sheet.is_open() and Time.get_ticks_msec() - t0 < 9000: await process_frame
		for k: int in range(50): await process_frame
		_part("%s node %d to the next" % [name_, i + 1])
		if ov._blessing_choices.is_empty(): print("no blessing"); return
		ov._on_pick_blessing(str(ov._blessing_choices[0]["id"]))
		while str((em.call("get_current_node") as Dictionary).get("type", "")) != "BATTLE":
			for k: int in range(30): await process_frame
			ov._step_to_next_node()
		for k: int in range(12): await process_frame
		if ov._sheet.is_open(): ov._sheet.dismiss(); ov._launch_battle_node(em.call("get_current_node") as Dictionary)
		_part("%s node %d %s comes" % [name_, int(em.get("node_index")) + 1, str((em.call("get_current_node") as Dictionary)["enemyId"]).trim_prefix("enemy_")])
		t0 = Time.get_ticks_msec()
		for k: int in range(20): await process_frame
		while (hud.fsm.current_state != BattleFSM.State.PLAYER_DECISION or UnitEntrance.busy(hud)) and Time.get_ticks_msec() - t0 < 12000: await process_frame
		for k: int in range(20): await process_frame
	_part("")


func _abyss(hero: String, n: int) -> void:
	((root.get_node("SaveManager").get("data") as Dictionary)["roster"] as Dictionary)["selectedHeroId"] = hero
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_abyss", 11)
	root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn")
	await process_frame
	await _at(&"BattleScene")
	var hud: BattleHUD = current_scene.find_children("*", "BattleHUD", true, false)[0] as BattleHUD if not current_scene is BattleHUD else current_scene as BattleHUD
	for i: int in range(n):
		while hud.fsm.current_state != BattleFSM.State.PLAYER_DECISION or UnitEntrance.busy(hud): await process_frame
		for k: int in range(20): await process_frame
		_part("floor %d %s falls" % [i + 1, str((em.call("get_current_node") as Dictionary)["enemyId"]).trim_prefix("enemy_")])
		hud.fsm.enemy_hp = 1; hud.fsm.enemy_hp_floor = 0
		hud.fsm.submit_player_action(str(hud.fsm.hero_data["basicAttackId"]))
		while hud.fsm.current_state != BattleFSM.State.BATTLE_VICTORY: await process_frame
		for k: int in range(130): await process_frame
		_part("floor %d comes" % (i + 2))
		hud._exp_overlay._step_to_next_node()
		for k: int in range(90): await process_frame
	_part("")
