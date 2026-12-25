class_name ModesTab
extends PosterPage
## Modes screen, a page of posters (PosterPage): the modes by how they come back: TODAY (Treasure Hunt, Bounty Hunt), THIS WEEK (Trial Tower, Boss Rush,
## Survival Arena), each with the time left on its line, and NO LIMIT (the Endless Abyss). A mode is a poster that is one button (ModeTile): a tap goes on with a
## map in progress, opens the mode's sheet (TreasureSheet, BountySheet, TrialSheet, BossRushSheet) or starts the run (Abyss, Survival). While it is shut, or its
## maps are used up, the tap tells its rules, what opens it and the ad for one more map (ModeInfoDialog), as the "more" button does.

signal abyss_pressed

const MODES: Dictionary = {   # id -> [icon, name, rules]
	"TREASURE": ["chest", "TREASURE HUNT", "Pick your path across a vault map: battles, traps, chests, a merchant, an altar and a keeper guarding the richest chest. One map a day, one more for an ad."],
	"BOUNTY": ["skull", "BOUNTY HUNT", "Three wanted targets a day, each with a trait and a condition to meet. Break it and the hunt fails: try again as often as you like. Each pays once a day; all three add a Special Key."],
	"TRIAL": ["hourglass", "TRIAL TOWER", "Ten floors, a harsh rule on each, a new tower every Monday. A try is lost only when you fall; the first clear of each floor pays."],
	"BOSS_RUSH": ["helmet", "BOSS RUSH", "The bosses back to back, your HP carried between them; after each, a Blessing, a rest or the spoils. Four variants, each pays once a week; the fewest hits is your record."],
	"SURVIVAL": ["shield", "SURVIVAL ARENA", "Wave after wave, one foe that grows stronger and gains affixes: it heals, guards, rages, hexes or quickens. Your HP carries on. Waves 5, 10, 15 and 20 pay each week."],
	"ABYSS": ["chest_gold", "ENDLESS ABYSS", "Descend floor after floor against ever harsher rules. Every 5 floors your loot is banked: take a Blessing, rest, take a Curse for more loot, or retreat with everything."],
}

var day_left: Label          # until a new day, a new week: "5H 12M", "3D 4H"
var week_left: Label


func _ready() -> void:
	_build_page("TRIAL MODES", "ModesScroll")
	day_left = _head("TODAY", true)
	_posters({"TREASURE": _on_treasure, "BOUNTY": open_bounty})
	week_left = _head("THIS WEEK", true)
	_posters({"TRIAL": open_trial})
	_posters({"BOSS_RUSH": open_bossrush, "SURVIVAL": open_survival})
	_head("NO LIMIT")
	_posters({"ABYSS": func() -> void: abyss_pressed.emit()})
	_zoom()
	var bus: Node = get_tree().root.get_node_or_null("EventBus")
	if bus != null: bus.connect("ad_reward_granted", _on_ad)
	refresh()


func _posters(starts: Dictionary) -> void:
	var row: Array[ModeTile] = []
	for mode: String in starts:
		var def: Array = MODES[mode]
		var tile: ModeTile = ModeTile.new().setup(mode, str(def[0]), str(def[1]), str(def[2]))
		var start: Callable = starts[mode] as Callable
		tile.pressed.connect(func() -> void:
			if tile.can_start: start.call()
			else: _open_info(tile))
		tile.more_pressed.connect(_open_info.bind(tile))
		row.append(tile)
	_tiles(row)


## The rules of a mode, what opens it while it is shut, and the way to one more map once today's are used.
func _open_info(tile: ModeTile) -> void:
	var host: Node = get_tree().current_scene.get("popup_host") as Node if get_tree().current_scene != null else null
	var dialog := ModeInfoDialog.new()
	(host if host != null else self).add_child(dialog)
	var note: String = "" if ModeCatalog.is_open(tile.mode) else ModeCatalog.lock_label(tile.mode)
	var ad: bool = false
	if tile.mode == "TREASURE" and note.is_empty() and not tile.can_start:
		note = Loc.t("NEW MAPS IN %s") % TreasureRun.new_day_text()
		ad = TreasureRun.ad_available()
	dialog.open_for(tile.icon_name, tile.title_label.text, tile.desc, note, "+1 MAP" if ad else "", _watch_map_ad)


## The posters' marks and locks, and the time left (called when the tab is shown).
func refresh() -> void:
	if tiles.size() < MODES.size(): return
	day_left.text = TreasureRun.new_day_text()
	week_left.text = TrialRun.reset_text()
	for mode: String in tiles: (tiles[mode] as ModeTile).set_shut("" if ModeCatalog.is_open(mode) else ModeCatalog.lock_label(mode))
	var hunt: ModeTile = tiles["TREASURE"]
	hunt.call_out(false)
	if hunt.can_start:
		var on: bool = TreasureRun.in_progress()
		var row: String = "%d/%d" % [TreasureRun.resume().row_of(TreasureRun.resume().pos()), TreasureRun.resume().rows().size() - 1] if on else ""
		hunt.set_marks([["chest_gold", row if on else str(TreasureRun.maps_left())]] + ([["ad", "+1"]] if TreasureRun.ad_available() else []))
		hunt.call_out(on)   # a map waits to be finished
		hunt.can_start = on or TreasureRun.maps_left() > 0
		hunt.set_spent(not hunt.can_start)
	_count("BOUNTY", "st_corrupted", BountyRun.claimed_count(), BountyRun.count())
	_count("BOSS_RUSH", "st_fear", BossRushRun.claimed_count(), BossRushRun.variants().size())
	var stops: Array = SurvivalRun.milestones()
	_count("SURVIVAL", "st_bone_shield", stops.filter(func(m: Dictionary) -> bool: return SurvivalRun.is_claimed(int(m.get("wave", 0)))).size(), stops.size())
	_count("TRIAL", "st_astral_might", TrialRun.next_floor() - 1, TrialRun.floors(), [["heart", str(maxi(0, TrialRun.tries_left()))]])   # floors cleared, falls left
	if (tiles["ABYSS"] as ModeTile).can_start and AbyssRun.best_floor() > 0: (tiles["ABYSS"] as ModeTile).set_marks([["st_realm", Loc.t("FLOOR %d") % AbyssRun.best_floor()]])


## What is done of what pays; all of it done, the poster is half dark (it can still be played).
func _count(mode: String, icon: String, done: int, all: int, more: Array = []) -> void:
	var tile: ModeTile = tiles[mode]
	if not tile.can_start: return
	tile.set_marks([[icon, "%d/%d" % [done, all]]] + more)
	tile.set_spent(done >= all)


## The Trial Tower's sheet; a floor picked there starts its battle.
func open_trial() -> void:
	if not ModeCatalog.is_open("TRIAL"): return
	var host: Node = get_tree().current_scene.get("popup_host") as Node if get_tree().current_scene != null else null
	var sheet := TrialSheet.new()
	(host if host != null else self).add_child(sheet)
	sheet.open()
	sheet.closed.connect(refresh)
	sheet.started.connect(func(f: int) -> void:
		if not TrialRun.can_start(f): return
		get_tree().root.get_node("ExpeditionManager").call("start_trial", f)
		get_tree().root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn"))


## Bounty Hunt's board; a bounty picked there starts its duel.
func open_bounty() -> void:
	if not ModeCatalog.is_open("BOUNTY"): return
	var host: Node = get_tree().current_scene.get("popup_host") as Node if get_tree().current_scene != null else null
	var sheet := BountySheet.new()
	(host if host != null else self).add_child(sheet)
	sheet.open()
	sheet.closed.connect(refresh)
	sheet.started.connect(func(i: int) -> void:
		if not BountyRun.can_start(i): return
		get_tree().root.get_node("ExpeditionManager").call("start_bounty", i)
		get_tree().root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn"))


## Boss Rush's board; CHALLENGE there starts a run of that variant.
func open_bossrush() -> void:
	if not ModeCatalog.is_open("BOSS_RUSH"): return
	var host: Node = get_tree().current_scene.get("popup_host") as Node if get_tree().current_scene != null else null
	var sheet := BossRushSheet.new()
	(host if host != null else self).add_child(sheet)
	sheet.open()
	sheet.closed.connect(refresh)
	sheet.started.connect(func(v: String) -> void:
		if not BossRushRun.can_start(v): return
		get_tree().root.get_node("ExpeditionManager").call("start_bossrush", v)
		get_tree().root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn"))


## Survival Arena: a run starts at wave 1.
func open_survival() -> void:
	if not SurvivalRun.can_start(): return
	get_tree().root.get_node("ExpeditionManager").call("start_survival")
	get_tree().root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn")


## Treasure Hunt: go on with the map in progress, or pick a vault for a new one.
func _on_treasure() -> void:
	if not ModeCatalog.is_open("TREASURE"): return
	if TreasureRun.in_progress(): _go_treasure(0); return
	if TreasureRun.maps_left() > 0:
		var host: Node = get_tree().current_scene.get("popup_host") as Node if get_tree().current_scene != null else null
		var sheet := TreasureSheet.new()
		(host if host != null else self).add_child(sheet)
		sheet.open()
		sheet.closed.connect(refresh)
		sheet.started.connect(_go_treasure)


func _watch_map_ad() -> void:
	if not TreasureRun.ad_available(): return
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	if mon != null: mon.call("show_rewarded_ad", "treasure_map")
	else: _on_ad("treasure_map")


func _go_treasure(tier: int) -> void:
	if tier > 0 and not TreasureRun.can_start(tier): return
	get_tree().root.get_node("ExpeditionManager").call("start_treasure", tier)
	get_tree().root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn")


func _on_ad(placement_id: String) -> void:
	if placement_id != "treasure_map" or not is_inside_tree(): return
	TreasureRun.add_ad_map()
	refresh()
