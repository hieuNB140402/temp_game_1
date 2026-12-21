extends "res://tools/rig/buttons_screens_base.gd"
## Phase 4A captures, part C: the Modes and Talents tabs and the mode sheets opened from them (43..61).
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/buttons_screens_c.gd -- <out dir> [modes talents sheets]
##   43 modes_top, 44 adrewards_orphan (no button opens it, only tests do), 45 modes_bottom (Boss Rush and Survival still shut: their cards show the lock), 46 modes_bottom_open (all open),
##   47 modes_all_locked (a new save: every card shut), 48 modes_spent (no Treasure map left today, no Trial tries left),
##   49 talents, 50 talents_poor (TEMPER BLADE with too little Gold),
##   51 bounty_sheet, 52 bounty_claimed (one poster claimed), 53 bossrush_sheet, 54 bossrush_claimed (the Normal rush claimed, the others open),
##   55 trial_sheet, 56 trial_no_tries (FIGHT shut, +1 TRY ad), 57 treasure_sheet, 58 treasure_tier1 (another vault picked, tier 3 locked),
##   59 cursed_picker (START shut), 60 cursed_picked (one Curse, START open), 61 cursed_full (three taken, the rest greyed)


func _tag() -> String: return "c"


func _groups() -> Array[String]: return ["modes", "talents", "sheets", "orphans"]


func _modes_scroll(home: MainHome, y: int) -> void:
	var sc: ScrollContainer = home.modes_view.find_child("ModesScroll", true, false) as ScrollContainer
	if sc == null:
		missing("ModesScroll")
		return
	sc.scroll_vertical = y
	await _wait(8)


func g_modes() -> void:
	rich_save()
	var home: MainHome = await make_home("MODES")
	await _modes_scroll(home, 0)
	snap(43, "modes_top")
	await _modes_scroll(home, 100000)
	snap(45, "modes_bottom")
	home.queue_free()
	await _wait(4)
	rich_save({"all_cleared": true})
	home = await make_home("MODES")
	await _modes_scroll(home, 100000)
	snap(46, "modes_bottom_open")
	await _modes_scroll(home, 0)
	home.queue_free()
	await _wait(4)
	sm.reset_save()   # a new save: nothing cleared
	home = await make_home("MODES")
	await _modes_scroll(home, 0)
	snap(47, "modes_all_locked")
	home.queue_free()
	await _wait(4)
	rich_save()   # today's Treasure map used, the Trial's tries lost
	var tr: Dictionary = TreasureRun.store()
	tr["ads"] = int(TreasureRun.cfg().get("adMapsPerDay", 1)); tr["used"] = int(TreasureRun.cfg().get("mapsPerDay", 1)) + int(tr["ads"])
	var trial: Dictionary = TrialRun.store()
	trial["losses"] = TrialRun.tries_left() + int(trial["losses"])
	home = await make_home("MODES")
	await _modes_scroll(home, 0)
	snap(48, "modes_spent")


func g_talents() -> void:
	rich_save()
	var home: MainHome = await make_home("TALENTS")
	snap(49, "talents")
	sm.data["currencies"]["gold"] = 100
	home.talents_view.refresh()
	await _wait(8)
	snap(50, "talents_poor")


func _modes_home() -> MainHome:
	var home: MainHome = await make_home("MODES")
	return home


func _close_sheet(sheet: Node) -> void:
	if sheet != null:
		if sheet.has_method("_on_close"): sheet.call("_on_close")
		else: sheet.queue_free()
	await _wait(6)


func g_sheets() -> void:
	rich_save()
	var home: MainHome = await _modes_home()
	var modes: ModesTab = home.modes_view
	modes.open_bounty()
	await _wait(26)
	snap(51, "bounty_sheet")
	await _close_sheet(last_of(home.popup_host, "BountySheet"))
	BountyRun.on_clear(0)
	modes.refresh()
	modes.open_bounty()
	await _wait(26)
	snap(52, "bounty_claimed")
	await _close_sheet(last_of(home.popup_host, "BountySheet"))
	home.queue_free()
	await _wait(4)
	rich_save({"all_cleared": true})
	home = await _modes_home()
	modes = home.modes_view
	modes.open_bossrush()
	await _wait(26)
	snap(53, "bossrush_sheet")
	await _close_sheet(last_of(home.popup_host, "BossRushSheet"))
	var st: Dictionary = BossRushRun.store()
	(st["first"] as Array).append("NORMAL"); (st["claimed"] as Array).append("NORMAL"); (st["best"] as Dictionary)["NORMAL"] = 4
	modes.refresh()
	modes.open_bossrush()
	await _wait(26)
	snap(54, "bossrush_claimed")
	await _close_sheet(last_of(home.popup_host, "BossRushSheet"))
	home.queue_free()
	await _wait(4)
	rich_save()
	for f: int in range(1, 4):
		TrialRun.begin(f)
		TrialRun.on_clear(f)
	home = await _modes_home()
	modes = home.modes_view
	modes.open_trial()
	await _wait(26)
	snap(55, "trial_sheet")
	await _close_sheet(last_of(home.popup_host, "TrialSheet"))
	var trial: Dictionary = TrialRun.store()
	trial["losses"] = TrialRun.tries_left() + int(trial["losses"])
	modes.refresh()
	modes.open_trial()
	await _wait(26)
	snap(56, "trial_no_tries")
	await _close_sheet(last_of(home.popup_host, "TrialSheet"))
	modes.call("_on_treasure")
	await _wait(26)
	snap(57, "treasure_sheet")
	var ts: Node = last_of(home.popup_host, "TreasureSheet")
	var t1: Button = ts.find_child("TreasureTier_1", true, false) as Button
	if t1 == null: missing("TreasureTier_1")
	else: t1.pressed.emit()
	await _wait(10)
	snap(58, "treasure_tier1")
	await _close_sheet(ts)
	home.queue_free()
	await _wait(4)
	rich_save()
	home = await make_home()
	home.call("_open_cursed_picker")
	await _wait(24)
	snap(59, "cursed_picker")
	var pick: Node = last_of(home.popup_host, "CursedPicker")
	await _pick_curse(pick, "cu_wrath")
	snap(60, "cursed_picked")
	for id: String in ["cu_hastened", "cu_burning_floor"]: await _pick_curse(pick, id)
	snap(61, "cursed_full")
	await _close_sheet(pick)


func _pick_curse(pick: Node, id: String) -> void:
	var b: Button = pick.find_child("Curse_" + id, true, false) as Button
	if b == null:
		missing("Curse_" + id)
		return
	if not (pick.get("picked") as Array).has(id): b.pressed.emit()
	await _wait(8)


## A screen no button of the game opens (only tests do): kept in the set so its buttons get their role too.
func g_orphans() -> void:
	rich_save()
	var home: MainHome = await make_home()
	var scene: PackedScene = load("res://scenes/home/AdRewardsPopup.tscn") as PackedScene
	if scene == null:
		missing("AdRewardsPopup.tscn")
		return
	var pop: Control = scene.instantiate() as Control
	home.popup_host.add_child(pop)
	await _wait(24)
	snap(44, "adrewards_orphan")
