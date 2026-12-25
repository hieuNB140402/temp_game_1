extends "res://tools/rig/buttons_screens_base.gd"
## Phase 4A captures, part C: the Modes and Archive tabs and the mode sheets opened from them (42..61).
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/buttons_screens_c.gd -- <out dir> [modes archive sheets]
##   43 modes_top, 44 adrewards_orphan (no button opens it, only tests do), 45 modes_bottom (Boss Rush and Survival still shut: their cards show the lock), 46 modes_bottom_open (all open),
##   47 modes_all_locked (a new save: every card shut), 48 modes_spent (no Treasure map left today, no Trial tries left),
##   49 archive, 50 archive_monsters, 62..65 and 68 the pages of enemies, 66 archive_heroes, 67 the page of a hero,
##   51 bounty_sheet, 52 bounty_claimed (one poster claimed), 53 bossrush_sheet, 54 bossrush_claimed (the Normal rush claimed, the others open),
##   55 trial_sheet, 56 trial_no_tries (FIGHT shut, +1 TRY ad), 57 treasure_sheet, 58 treasure_tier1 (another vault picked, tier 3 locked),
##   59 cursed_picker (START shut), 60 cursed_picked (one Curse, START open), 61 cursed_full (three taken, the rest greyed)


func _tag() -> String: return "c"


func _groups() -> Array[String]: return ["modes", "archive", "sheets", "orphans"]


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
	(home.modes_view.treasure_card.find_child("MoreBtn", true, false) as Button).pressed.emit()
	await _wait(12)
	snap(42, "modes_more")
	home.popup_host.get_node("ModeInfoDialog").free()
	await _modes_scroll(home, 100000)
	snap(45, "modes_bottom")
	home.queue_free()
	await _wait(4)
	rich_save({"all_cleared": true})
	SurvivalRun.store()["best"] = 12   # the longest progress line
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


## The save the ARCHIVE shots use: six of the eight enemies met, some milestones reached, some claimed.
func archive_save() -> void:
	rich_save()
	sm.data["archive"] = {"met": ["enemy_gargoyle", "enemy_spearman", "enemy_kobold_mage", "enemy_lantern_warlock", "enemy_malvok", "enemy_veyrath"],
		"kills": {"enemy_gargoyle": 27, "enemy_spearman": 6, "enemy_kobold_mage": 3, "enemy_malvok": 14, "enemy_veyrath": 1},
		"wins": {"hero_aldric_veyr": 34}, "claimed": {"enemy_gargoyle": [0, 1], "enemy_kobold_mage": [0], "enemy_malvok": [0], "hero_aldric_veyr": [0], "feat_wins": [0], "feat_perfectParry": [0]},
		"stats": {"parry": 212, "perfectParry": 88, "dodge": 131, "perfectDodge": 34, "hits": 97, "stagger": 23, "execute": 14, "flawless": 6, "flawlessElite": 1, "bestChain": 9, "bestHit": 1264, "losses": 7}}


func _page(home: MainHome, section: String, id: String, num: int, shot: String, scroll: int = 0) -> void:
	home._open_archive(section)
	await _wait(10)
	var shelf: ArchiveShelf = home.popup_host.get_child(home.popup_host.get_child_count() - 1) as ArchiveShelf
	if id.is_empty(): snap(num, shot)
	else:
		shelf.read(id)
		await _wait(20)
		var page: ArchiveEntry = shelf.get_child(shelf.get_child_count() - 1) as ArchiveEntry
		page._scroll.scroll_vertical = scroll
		await _wait(6)
		snap(num, shot)
	shelf.queue_free()
	await _wait(4)


func g_archive() -> void:
	archive_save()
	var home: MainHome = await make_home("ARCHIVE")
	await _wait(10)
	snap(49, "archive")
	await _page(home, "MONSTERS", "", 50, "archive_monsters")
	await _page(home, "MONSTERS", "enemy_malvok", 62, "archive_malvok")
	await _page(home, "MONSTERS", "enemy_malvok", 63, "archive_malvok_low", 100000)
	await _page(home, "MONSTERS", "enemy_gargoyle", 64, "archive_gargoyle")
	await _page(home, "MONSTERS", "enemy_veyrath", 65, "archive_veyrath")
	await _page(home, "HEROES", "", 66, "archive_heroes")
	await _page(home, "HEROES", "hero_aldric_veyr", 67, "archive_aldric")
	await _page(home, "MONSTERS", "enemy_lantern_warlock", 68, "archive_warlock")
	var n: int = 69
	for sec: String in ["FEATS", "RECORDS", "LEXICON", "PRACTICE"]:
		home._open_archive(sec)
		await _wait(10)
		snap(n, "archive_" + sec.to_lower())
		var top: Node = home.popup_host.get_child(home.popup_host.get_child_count() - 1)
		if sec == "PRACTICE":
			(top as ArchiveShelf).read("enemy_malvok")
			await _wait(12)
			snap(73, "archive_drill")
		top.queue_free()
		n += 1
		await _wait(4)
	for sec: String in ["CHRONICLE", "RELICS"]:
		home._open_archive(sec)
		await _wait(10)
		var tale: GearSheet = home.popup_host.get_child(home.popup_host.get_child_count() - 1) as GearSheet
		snap(n + 10, "archive_" + sec.to_lower())
		if tale is ArchiveChronicle: (tale as ArchiveChronicle).open_chapter(0)
		else: (tale as ArchiveRelics).pick(str((tale as ArchiveRelics).cells.keys()[-1]))
		await _wait(6)
		snap(n + 11, "archive_" + sec.to_lower() + "_top")
		tale.queue_free()
		n += 2
		await _wait(4)
	home.queue_free()
	await _wait(4)
	em.call("start_practice", PracticeCoach.node("enemy_malvok", "Ripper Combo"))
	var fight: Node = keep((load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate())
	root.add_child(fight)
	var fsm: BattleFSM = (fight.find_child("PracticeCoach", true, false) as PracticeCoach).fsm if fight.find_child("PracticeCoach", true, false) != null else null
	for shot: int in range(3):
		for f: int in range(400):
			await process_frame
			if fsm != null and fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE: break
		await _wait(8 + shot * 6)
		snap(74 + shot, "practice_%d" % shot)
		await _wait(50)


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
