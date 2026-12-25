extends "res://tools/modes/abyss_shot.gd"
## Boss Rush on screen, for review: godot --path <proj> --resolution 540x960 --fixed-fps 30 -s tools/modes/bossrush_shot.gd -- <out dir> [scene...]
## Every scene plays the real game on a temp save (2-5 cleared) and saves each frame to <out>/<scene>/f_###.png:
##   modes    the Modes tab before 2-5 (the Boss Rush card locked), then open (CHALLENGE, the week's claims, the countdown)
##   board    CHALLENGE: the four variants (three locked); after a Normal clear: all open, Brutal held (its card); CHALLENGE on Normal:
##            the first boss walks in with its call
##   pick     the first boss falls: BOSS 1/3 DOWN, its share flies into the pot, the three cards; the spoils taken; the second walks in
##   finale   the finale: Veyrath, Abyssal Reaper (its call, BOSS 3/3), struck below 50%: his phase 2
##   perfect  Perfect: a plain parry is a hit (NOT PERFECT!), the hits on the strip
##   clear    the last boss falls: RUSH CLEARED, the pot flies in, the clear card (the week's reward, the first clear's Relic, FLAWLESS)
##   fall     the hero falls at the second boss: the Second Wind declined, FALLEN AT BOSS 2/3 (nothing paid), TRY AGAIN

const RUSH_SCENES: PackedStringArray = ["modes", "board", "pick", "finale", "perfect", "clear", "fall"]


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	var only: PackedStringArray = args.slice(1)
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager")
	em = root.get_node("ExpeditionManager")
	sm.save_path = "user://bossrush_shot_tmp.dat"
	for s: String in RUSH_SCENES:
		if not only.is_empty() and not only.has(s): continue
		var dir: String = out + "/" + s
		DirAccess.make_dir_recursive_absolute(dir)
		print("SCENE ", s)
		await call("_rs_" + s, dir)
		if current_scene != null: current_scene.queue_free(); current_scene = null
		for i: int in range(5): await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("ALL DONE")
	quit()


## Every stage up to `ch`-`st` cleared; `normal_done`: a Normal clear behind (the variants open).
func _rush_save(ch: int = 2, st: int = 5, normal_done: bool = false) -> void:
	_save(false)
	for v: Variant in root.get_node("DataManager").call("get_all_stages") as Array:
		var s: Dictionary = v as Dictionary
		if int(s["chapter"]) < ch or (int(s["chapter"]) == ch and int(s["stage"]) <= st): sm.data["progression"]["clearedStages"]["%d:%d" % [int(s["chapter"]), int(s["stage"])]] = true
	if normal_done:
		var s2: Dictionary = BossRushRun.store()
		(s2["first"] as Array).append("NORMAL"); (s2["claimed"] as Array).append("NORMAL"); (s2["best"] as Dictionary)["NORMAL"] = 4


## A rush of `variant` from boss `at` (0-based) in the battle scene.
func _rush_battle(variant: String, at: int = 0) -> void:
	em.call("start_bossrush", variant, 41)
	em.set("node_index", at)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for k: int in range(3): await process_frame
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	var r: BossRushRun = em.get("rush") as BossRushRun
	print("  rush ", variant, " boss ", at + 1, "/", r.count(), " ", fsm.enemy_data.get("name"), " scale ", r.node(at)["statScale"], " hp ", fsm.enemy_hp)


func _rs_modes(dir: String) -> void:
	_rush_save(2, 4)
	var home: Node = load("res://scenes/home/MainHome.tscn").instantiate()
	root.add_child(home); current_scene = home
	for i: int in range(30): await process_frame
	home.call("switch_tab", "MODES")
	var modes: ModesTab = home.get("modes_view") as ModesTab
	for i: int in 3: await process_frame
	_scroll_to(modes, modes.rush_card)
	var f: int = await _frames(dir, 20, 0)
	_snap(dir + "/shut.png")
	_rush_save()
	modes.refresh()
	await process_frame
	_scroll_to(modes, modes.rush_card)
	f = await _frames(dir, 25, f)
	_snap(dir + "/open.png")


func _scroll_to(from: Node, _c: Control) -> void:   # the Boss Rush card is the last: the tab scrolled to its end
	for s: Node in from.find_children("*", "ScrollContainer", true, false): (s as ScrollContainer).scroll_vertical = 100000


func _rs_board(dir: String) -> void:
	_rush_save()
	var home: Node = load("res://scenes/home/MainHome.tscn").instantiate()
	root.add_child(home); current_scene = home
	for i: int in range(30): await process_frame
	home.call("switch_tab", "MODES")
	var f: int = await _frames(dir, 8, 0)
	((home.get("modes_view") as ModesTab).tiles["BOSS_RUSH"] as Button).pressed.emit()
	f = await _frames(dir, 30, f)
	_snap(dir + "/board_first.png")
	var sheet: BossRushSheet = home.find_children("*", "BossRushSheet", true, false)[0] as BossRushSheet
	var s2: Dictionary = BossRushRun.store()
	(s2["first"] as Array).append("NORMAL"); (s2["best"] as Dictionary)["NORMAL"] = 4
	sheet._refresh()
	f = await _frames(dir, 20, f)
	_snap(dir + "/board_open.png")
	var row: Button = sheet._list.get_node("Rush_BRUTAL") as Button
	row.button_down.emit()
	f = await _frames(dir, 34, f)
	_snap(dir + "/hold_brutal.png")
	row.button_up.emit()
	f = await _frames(dir, 12, f)
	(sheet.find_child("RushGo_NORMAL", true, false) as Button).pressed.emit()
	var g: int = 0
	while (current_scene == home or current_scene == null or current_scene.name != &"BattleScene") and g < 200:
		await process_frame; g += 1
		_snap("%s/f_%03d.png" % [dir, f]); f += 1
	f = await _frames(dir, 24, f)
	_snap(dir + "/first_boss_call.png")
	f = await _frames(dir, 50, f)
	_snap(dir + "/fight.png")


func _rs_pick(dir: String) -> void:
	_rush_save()
	await _rush_battle("NORMAL", 0)
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.enemy_hp = 1
	var f: int = await _turn(dir, ["PARRY"])
	f = await _frames(dir, 40, f)
	_snap(dir + "/pick.png")
	_overlay()._on_pick_blessing("br_spoils")
	f = await _frames(dir, 20, f)
	_snap(dir + "/spoils.png")
	f = await _frames(dir, 40, f)
	_snap(dir + "/second_boss.png")


func _rs_finale(dir: String) -> void:
	_rush_save()
	await _rush_battle("NORMAL", 2)
	var f: int = await _frames(dir, 36, 0)
	_snap(dir + "/finale_call.png")
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.enemy_hp = roundi(float(fsm.enemy_max_hp) * 0.52)   # the next blow takes it under 50%: Veyrath's phase 2
	f = await _turn(dir, _plan(), f)
	_snap(dir + "/frenzy.png")
	f = await _turn(dir, _plan(), f)
	f = await _frames(dir, 10, f)


func _rs_perfect(dir: String) -> void:
	_rush_save(2, 5, true)
	await _rush_battle("PERFECT", 0)
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.enemy_hp = fsm.enemy_max_hp
	fsm.active_attack = fsm.moves.shaped(fsm, _first_attack())   # the first boss's first attack: parried, no feint to muddle the look
	var f: int = await _frames(dir, 6, 0)
	f = await _late_turn(dir, f, 95)   # a plain parry: under Perfect it is a hit
	_snap(dir + "/not_perfect.png")
	fsm.active_attack = fsm.moves.shaped(fsm, _first_attack())
	f = await _late_turn(dir, f, 10)   # a Perfect: safe
	f = await _frames(dir, 10, f)
	_snap(dir + "/perfect_safe.png")


## Like _turn, every hit parried (or dodged) `early_ms` before its impact.
func _late_turn(dir: String, start: int, early_ms: int) -> int:
	fsm.submit_player_action(str(fsm.hero_data.get("basicAttackId", "")))
	var f: int = start
	var tapped: Dictionary = {}
	var seen_enemy: bool = false
	while f < start + 300:
		await process_frame
		_snap("%s/f_%03d.png" % [dir, f]); f += 1
		var st: int = fsm.current_state
		if st in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]: seen_enemy = true
		if seen_enemy and st == BattleFSM.State.PLAYER_DECISION: break
		if st in [BattleFSM.State.BATTLE_VICTORY, BattleFSM.State.BATTLE_DEFEAT, BattleFSM.State.REVIVE_PROMPT]: break
		if st != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
		var hits: Array = fsm.active_attack.get("hits", [])
		var i: int = fsm.hit_index
		if i >= hits.size() or tapped.has(i): continue
		var h: Dictionary = hits[i] as Dictionary
		if fsm._state_elapsed_ms >= int(h.get("impactTimeMs", 0)) - early_ms:
			tapped[i] = true
			var act: String = "PARRY" if bool(h.get("canParry", true)) else "DODGE"
			_overlay()._hud.call("_submit_defense", act)   # as a tap does: the HUD calls out NOT PERFECT
			print("  hit ", i, " ", act, " -", early_ms, "ms, hero hp ", fsm.player_hp)
	return f


func _rs_clear(dir: String) -> void:
	_rush_save()
	await _rush_battle("NORMAL", 2)
	var r: BossRushRun = em.get("rush") as BossRushRun
	for i: int in 2: r.on_clear(i)   # the first two fell before: their shares are in the pot
	r.beaten = 2
	_overlay().refresh_strip()
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.enemy_hp = 1
	var f: int = await _turn(dir, ["PARRY"])
	f = await _frames(dir, 30, f)
	_snap(dir + "/cleared_loot.png")
	f = await _frames(dir, 45, f)
	_snap(dir + "/cleared.png")


func _rs_fall(dir: String) -> void:
	_rush_save()
	await _rush_battle("NORMAL", 1)
	(em.get("rush") as BossRushRun).on_clear(0)
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.player_hp = 1
	var f: int = await _turn(dir, ["NONE"])
	f = await _frames(dir, 20, f)
	_snap(dir + "/second_wind.png")
	print("  give up ", _press("ACCEPT DEFEAT"))
	f = await _frames(dir, 40, f)
	_snap(dir + "/fallen.png")
