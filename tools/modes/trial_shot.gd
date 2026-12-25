extends "res://tools/modes/abyss_shot.gd"
## The Trial Tower on screen, for review: godot --path <proj> --resolution 540x960 --fixed-fps 30 -s tools/modes/trial_shot.gd -- <out dir> [scene...]
## Every scene plays the real game on a temp save (1-10 cleared) and saves each frame to <out>/<scene>/f_###.png:
##   modes    the Modes tab before 1-10 (the Trial card locked), then open (floor, tries, the reset countdown)
##   sheet    CLIMB tapped on a week with floors 1-3 cleared: the tower sheet (REPLAY, FIGHT, locked floors), a row held (its card),
##            the top floor held, FIGHT on floor 4
##   sealed   a Dodge Only floor (PARRY sealed, the call names the rule) and a No Skills floor (the AP skills sealed)
##   won      a floor won: the reward flies in, the result card, NEXT: the next floor starts in place
##   fall     a floor lost with tries left (RETRY), then with none (+1 TRY for an ad), the ad granted, RETRY
##   top      floor 10 won: TOWER CONQUERED with its gems, Golden Key and Relic

const TRIAL_SCENES: PackedStringArray = ["modes", "sheet", "sealed", "won", "fall", "top"]


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	var only: PackedStringArray = args.slice(1)
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager")
	em = root.get_node("ExpeditionManager")
	sm.save_path = "user://trial_shot_tmp.dat"
	_show_week()
	for s: String in TRIAL_SCENES:
		if not only.is_empty() and not only.has(s): continue
		var dir: String = out + "/" + s
		DirAccess.make_dir_recursive_absolute(dir)
		print("SCENE ", s)
		await call("_ts_" + s, dir)
		if current_scene != null: current_scene.queue_free(); current_scene = null
		for i: int in range(5): await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("ALL DONE")
	quit()


## 1-10 cleared; floors 1..n-1 of this week cleared and paid.
func _trial_save(cleared_to: int = 0) -> void:
	_save(true)
	for i: int in range(1, 11): sm.data["progression"]["clearedStages"]["1:%d" % i] = true
	for f: int in range(1, cleared_to + 1): TrialRun.begin(f); TrialRun.on_clear(f)


## For the review: this week shows the first coming tower that has both Dodge Only and No Skills (a later week's tower in the cache).
func _show_week() -> void:
	var w0: int = TrialRun.week_index()
	for w: int in range(w0, w0 + 60):
		var t: Array[Dictionary] = TrialRun.tower(w)
		var ids: Array[String] = []
		for d: Dictionary in t:
			for r: Variant in d["rules"] as Array: ids.append(str((r as Dictionary)["id"]))
		if ids.has("tr_dodge_only") and ids.has("tr_no_skills"):
			TrialRun._cache_week = w0; TrialRun._cache = t
			print("  showing the tower of week +", w - w0)
			return


## The first floor of this week's tower with the rule `id`.
func _floor_with(id: String) -> int:
	for d: Dictionary in TrialRun.tower():
		for r: Variant in d["rules"] as Array:
			if str((r as Dictionary)["id"]) == id: return int(d["floor"])
	return -1


## A Trial floor in the battle scene (the floors below it cleared).
func _trial_battle(f: int) -> void:
	_trial_save(f - 1)
	em.call("start_trial", f)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	print("  floor ", f, " enemy ", fsm.enemy_data.get("id"), " rules ", TrialRun.effects(f).map(func(r: Dictionary) -> String: return str(r.get("id", ""))), " tries ", TrialRun.tries_left())


func _ts_modes(dir: String) -> void:
	_save(false)
	var home: Node = load("res://scenes/home/MainHome.tscn").instantiate()
	root.add_child(home); current_scene = home
	for i: int in range(30): await process_frame
	home.call("switch_tab", "MODES")
	await _frames(dir, 20, 0)
	_snap(dir + "/shut.png")
	_trial_save(3)
	home.call("switch_tab", "MODES")
	await _frames(dir, 25, 20)
	_snap(dir + "/open.png")


func _ts_sheet(dir: String) -> void:
	_trial_save(3)
	var home: Node = load("res://scenes/home/MainHome.tscn").instantiate()
	root.add_child(home); current_scene = home
	for i: int in range(30): await process_frame
	home.call("switch_tab", "MODES")
	var f: int = await _frames(dir, 15, 0)
	((home.get("modes_view") as ModesTab).tiles["TRIAL"] as Button).pressed.emit()
	f = await _frames(dir, 30, f)
	_snap(dir + "/sheet.png")
	var sheet: TrialSheet = home.find_children("*", "TrialSheet", true, false)[0] as TrialSheet
	var row: Button = sheet._list.get_node("Floor_6") as Button
	row.button_down.emit()   # hold a row: its card opens
	f = await _frames(dir, 30, f)
	_snap(dir + "/hold.png")
	row.button_up.emit()
	f = await _frames(dir, 10, f)
	var top: Button = sheet._list.get_node("Floor_10") as Button
	sheet._scroll.scroll_vertical = 0
	f = await _frames(dir, 6, f)
	top.button_down.emit()
	f = await _frames(dir, 30, f)
	_snap(dir + "/hold_top.png")
	top.button_up.emit()
	f = await _frames(dir, 10, f)
	_snap(dir + "/sheet_top.png")
	(sheet.find_child("TrialFight_4", true, false) as Button).pressed.emit()
	var g: int = 0
	while (current_scene == home or current_scene == null or current_scene.name != &"BattleScene") and g < 200:
		await process_frame; g += 1
		_snap("%s/f_%03d.png" % [dir, f]); f += 1
	f = await _frames(dir, 20, f)
	_snap(dir + "/floor_call.png")
	f = await _frames(dir, 50, f)


func _ts_sealed(dir: String) -> void:
	await _trial_battle(_floor_with("tr_dodge_only"))
	var f: int = await _frames(dir, 18, 0)
	_snap(dir + "/sealed_call.png")
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	var bus: Node = root.get_node("EventBus")
	var shot: Callable = func(st: int) -> void:
		if st == BattleFSM.State.ENEMY_TELEGRAPH: root.get_tree().create_timer(0.3).timeout.connect(func() -> void: _snap(dir + "/sealed_attack.png"))
	bus.connect("battle_state_changed", shot)
	f = await _turn(dir, ["DODGE"], f)
	bus.disconnect("battle_state_changed", shot)
	_snap(dir + "/sealed_after.png")
	var hud: Node = current_scene.get_node_or_null("HUD")
	print("  parry sealed ", hud != null and (hud.get("parry_btn") as Button).disabled, " dodge open ", hud != null and not (hud.get("dodge_btn") as Button).disabled)
	if current_scene != null: current_scene.queue_free(); current_scene = null
	for i: int in range(5): await process_frame
	var ns: int = _floor_with("tr_no_skills")
	await _trial_battle(ns)
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.player_ap = fsm.player_max_ap
	f = await _frames(dir, 30, f)
	_snap(dir + "/no_skills.png")


func _ts_won(dir: String) -> void:
	await _trial_battle(2)
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.enemy_hp = 1
	var f: int = await _turn(dir, ["PARRY"])
	f = await _frames(dir, 30, f)
	_snap(dir + "/loot.png")
	f = await _frames(dir, 40, f)
	_snap(dir + "/result.png")
	print("  next ", _press("NEXT: FLOOR"))
	f = await _frames(dir, 50, f)
	_snap(dir + "/next_floor.png")


func _ts_fall(dir: String) -> void:
	await _trial_battle(4)
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.player_hp = 1
	var f: int = await _turn(dir, ["NONE"])
	f = await _frames(dir, 60, f)
	_snap(dir + "/fall_retry.png")
	print("  retry ", _press("RETRY FLOOR"))
	f = await _frames(dir, 40, f)
	for i: int in range(TrialRun.tries_left()): TrialRun.begin(4)   # spend the rest of the week's tries
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.player_hp = 1
	f = await _turn(dir, ["NONE"], f)
	f = await _frames(dir, 60, f)
	_snap(dir + "/fall_ad.png")
	print("  ad ", _press("+1 TRY"))
	f = await _frames(dir, 40, f)
	_snap(dir + "/after_ad.png")


func _ts_top(dir: String) -> void:
	await _trial_battle(10)
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.enemy_hp = 1
	var f: int = await _turn(dir, ["DODGE"])
	f = await _frames(dir, 30, f)
	_snap(dir + "/top_loot.png")
	f = await _frames(dir, 50, f)
	_snap(dir + "/top_result.png")
