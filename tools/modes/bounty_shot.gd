extends "res://tools/modes/abyss_shot.gd"
## Bounty Hunt on screen, for review: godot --path <proj> --resolution 540x960 --fixed-fps 30 -s tools/modes/bounty_shot.gd -- <out dir> [scene...]
## Every scene plays the real game on a temp save (1-10 cleared) and saves each frame to <out>/<scene>/f_###.png:
##   modes    the Modes tab before 1-5 (the Bounty card locked, no Daily Boss), then open (TRACK, claimed today, the countdown)
##   board    TRACK tapped: the three posters; the Hard one held (its card); FIGHT on Easy: the WANTED call, the strip, the tint
##   hits     a "take at most N hits" bounty: hits taken to the limit (NO MORE HITS), one more: BOUNTY FAILED at once, RETRY
##   turns    a "win within N turns" bounty: the last turn (LAST TURN), then the turn past it: BOUNTY FAILED
##   claim    a bounty won: BOUNTY CLAIMED, the reward flies in, NEXT starts the next bounty in place; the third one pays the bonus

const BOUNTY_SCENES: PackedStringArray = ["modes", "board", "hits", "turns", "claim"]

var day_shown: String = ""


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	var only: PackedStringArray = args.slice(1)
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager")
	em = root.get_node("ExpeditionManager")
	sm.save_path = "user://bounty_shot_tmp.dat"
	for s: String in BOUNTY_SCENES:
		if not only.is_empty() and not only.has(s): continue
		var dir: String = out + "/" + s
		DirAccess.make_dir_recursive_absolute(dir)
		print("SCENE ", s)
		await call("_bs_" + s, dir)
		if current_scene != null: current_scene.queue_free(); current_scene = null
		for i: int in range(5): await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("ALL DONE")
	quit()


## 1-10 cleared, and today shows the first coming board with a hits and a turns condition and a sealed rule, Malvok on Easy.
func _bounty_save(cleared: bool = true) -> void:
	_save(false)
	if cleared:
		for i: int in range(1, 11): sm.data["progression"]["clearedStages"]["1:%d" % i] = true
	var lv: Dictionary = BountyRun.level()
	if day_shown.is_empty():
		for d: int in 400:
			var day: String = "2027-%02d-%02d" % [1 + d / 28 % 12, 1 + d % 28]
			var b: Array[Dictionary] = BountyRun.board(day, lv)
			var ids: Array[String] = []
			var rule: bool = false
			for x: Dictionary in b:
				for c: Variant in x["conditions"] as Array:
					ids.append(str((c as Dictionary)["id"])); rule = rule or (c as Dictionary).has("rule")
			if str(b[0]["enemyId"]) == "enemy_malvok" and ids.has("hits") and ids.has("turns") and rule:
				day_shown = day; break
	BountyRun._cache = BountyRun.board(day_shown, lv)
	BountyRun._cache_key = "%s|%s" % [BountyRun.day_key(), BountyRun.level_name(lv)]
	print("  showing the board of ", day_shown, ": ", BountyRun.today().map(func(x: Dictionary) -> String: return "%s %s %s" % [x["tier"], x["name"], BountyRun.condition_names(x)]))


## The first of today's bounties with condition `id`.
func _with(id: String) -> int:
	for b: Dictionary in BountyRun.today():
		for c: Variant in b["conditions"] as Array:
			if str((c as Dictionary)["id"]) == id: return int(b["index"])
	return 0


func _bounty_battle(i: int) -> void:
	em.call("start_bounty", i)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for k: int in range(45): await process_frame
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	print("  bounty ", i, " ", BountyRun.bounty(i)["name"], " scale ", BountyRun.bounty(i)["statScale"], " hp ", fsm.enemy_hp, " conditions ", BountyRun.condition_names(BountyRun.bounty(i)))


func _bs_modes(dir: String) -> void:
	_save(false)
	var home: Node = load("res://scenes/home/MainHome.tscn").instantiate()
	root.add_child(home); current_scene = home
	for i: int in range(30): await process_frame
	home.call("switch_tab", "MODES")
	var f: int = await _frames(dir, 20, 0)
	var modes: ModesTab = home.get("modes_view") as ModesTab
	_scroll_to(modes, modes.bounty_card)
	f = await _frames(dir, 10, f)
	_snap(dir + "/shut.png")
	_bounty_save()
	BountyRun.on_clear(1)
	modes.refresh()
	f = await _frames(dir, 25, f)
	_snap(dir + "/open.png")


func _scroll_to(from: Node, c: Control) -> void:
	var p: Node = from
	while p != null and not p is ScrollContainer: p = p.get_parent()
	if p != null: (p as ScrollContainer).ensure_control_visible(c)


func _bs_board(dir: String) -> void:
	_bounty_save()
	var home: Node = load("res://scenes/home/MainHome.tscn").instantiate()
	root.add_child(home); current_scene = home
	for i: int in range(30): await process_frame
	home.call("switch_tab", "MODES")
	var f: int = await _frames(dir, 12, 0)
	((home.get("modes_view") as ModesTab).tiles["BOUNTY"] as Button).pressed.emit()
	f = await _frames(dir, 30, f)
	_snap(dir + "/board.png")
	var sheet: BountySheet = home.find_children("*", "BountySheet", true, false)[0] as BountySheet
	var row: Button = sheet._list.get_node("Bounty_2") as Button
	row.button_down.emit()
	f = await _frames(dir, 34, f)
	_snap(dir + "/hold_hard.png")
	row.button_up.emit()
	f = await _frames(dir, 12, f)
	(sheet.find_child("BountyFight_0", true, false) as Button).pressed.emit()
	var g: int = 0
	while (current_scene == home or current_scene == null or current_scene.name != &"BattleScene") and g < 200:
		await process_frame; g += 1
		_snap("%s/f_%03d.png" % [dir, f]); f += 1
	f = await _frames(dir, 22, f)
	_snap(dir + "/wanted_call.png")
	f = await _frames(dir, 60, f)
	_snap(dir + "/fight.png")


func _bs_hits(dir: String) -> void:
	_bounty_save()
	var i: int = _with("hits")
	await _bounty_battle(i)
	var w: BountyWatch = BountyOverlay.watch(_overlay())
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	w.hits = maxi(0, w.limit("hits") - 1)   # straight to the last allowed hit
	_overlay().refresh_strip()
	var f: int = await _frames(dir, 10, 0)
	for t: int in 3:   # every hit lands: the last allowed, then one past it
		f = await _turn(dir, ["NONE"], f)
		if not w.failed.is_empty(): break
	_snap(dir + "/failed_stamp.png")
	f = await _frames(dir, 45, f)
	_snap(dir + "/failed.png")
	print("  failed: ", w.failed, "  retry ", _press("RETRY: "))
	f = await _frames(dir, 50, f)
	_snap(dir + "/retry.png")


func _bs_turns(dir: String) -> void:
	_bounty_save()
	var i: int = _with("turns")
	await _bounty_battle(i)
	var w: BountyWatch = BountyOverlay.watch(_overlay())
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	w.turns = w.limit("turns") - 1   # one turn before the last
	_overlay().refresh_strip()
	var f: int = await _frames(dir, 8, 0)
	f = await _turn(dir, _plan(), f)   # the enemy's answer parried; the last turn begins
	_snap(dir + "/last_turn.png")
	f = await _turn(dir, _plan(), f)   # the target lives on: the turn past it
	f = await _frames(dir, 45, f)
	_snap(dir + "/out_of_time.png")
	print("  failed: ", w.failed)


## The kill below is a plain one: no EXECUTE or Perfects asked of it.
func _plain_kill(w: BountyWatch) -> void:
	var keep: Array = w.conds.filter(func(c: Dictionary) -> bool: return not str(c["id"]) in ["execution", "perfects"])
	w.conds.assign(keep)


func _bs_claim(dir: String) -> void:
	_bounty_save()
	BountyRun.on_clear(0)   # one claimed already: the last two
	var i: int = 1
	await _bounty_battle(i)
	var w: BountyWatch = BountyOverlay.watch(_overlay())
	_plain_kill(w)
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.enemy_hp = 1
	var f: int = await _turn(dir, ["PARRY"])
	f = await _frames(dir, 30, f)
	_snap(dir + "/loot.png")
	f = await _frames(dir, 40, f)
	_snap(dir + "/claimed.png")
	print("  next ", _press("NEXT: "))
	f = await _frames(dir, 40, f)
	_snap(dir + "/next.png")
	var w2: BountyWatch = BountyOverlay.watch(_overlay())
	_plain_kill(w2)
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.enemy_hp = 1
	f = await _turn(dir, ["PARRY"], f)
	f = await _frames(dir, 70, f)
	_snap(dir + "/bonus.png")
