extends SceneTree
## Headless tests for the Hero tab laid out like Home (owner's brief, 2026-12-21): the avatar row (a tap makes an unlocked hero active),
## the four gear slots, the bag (order, filters, marks), an item's dialog (compare, equip, unequip, take from the other hero), the
## upgrade screen (costs, a level up), the merge screen (which three are spent, the result), the STATS dialog, a locked hero.
##   godot --headless --path . -s tests/test_hero.gd        (prints HEROTEST pass=N fail=M)
const HELL: String = "hero_hellfire_samurai"
const ALD: String = "hero_aldric_veyr"

var ok: int = 0
var bad: int = 0
var sm: Node
var im: Node
var dm: Node
var home: MainHome
var tab: HeroGearTab
var ids: Array[String] = []


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func _wait(n: int) -> void:
	for i: int in range(n): await process_frame


func _initialize() -> void:
	await _wait(2)
	sm = root.get_node("SaveManager"); im = root.get_node("InventoryManager"); dm = root.get_node("DataManager")
	sm.save_path = "user://test_hero_tmp.dat"
	sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = HELL
	sm.data["roster"]["unlockedHeroes"] = [ALD, HELL]   # a new save has only Aldric; the samurai is bought with Gems (test_picker buys him)
	sm.data["currencies"]["gold"] = 100000; sm.data["currencies"]["upgradeStones"] = 100; sm.data["currencies"]["gems"] = 100
	for t: Array in [["eq_katana_r", 1], ["eq_katana_r", 3], ["eq_katana_r", 2], ["eq_sword_ss", 7], ["eq_plate_s", 4],   # R x3, SS, S
			["eq_ruby_ring_r", 1], ["eq_bracelet_ss", 1], ["eq_soulstone_s", 3], ["eq_spear_s", 9]]:   # R, SS, S, S
		ids.append(str((im.call("add_equipment_instance", t[0], t[1], false) as Dictionary)["instanceId"]))
	im.call("equip_item", ids[8]); im.call("equip_item", ids[3]); im.call("equip_item", ids[4])   # the odachi takes the place of the spear
	home = load("res://scenes/home/MainHome.tscn").instantiate() as MainHome
	root.add_child(home)
	await _wait(20)
	home.switch_tab("HERO")
	await _wait(10)
	tab = home.hero_tab_host.get_child(0) as HeroGearTab
	test_info()
	test_structure()
	await test_drawer()
	await test_picker()
	test_bag()
	await test_item_dialog()
	await test_upgrade()
	await test_merge()
	await test_stats()
	await test_story()
	await test_late()
	home.queue_free()
	await _wait(3)
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_hero_tmp.dat"))
	var stray: int = int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))   # a card's words made and then not used
	chk("the screens leave no node outside the tree (%d)" % stray, stray == 0)
	print("HEROTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _top(kind: String) -> Node:
	for c: Node in home.popup_host.get_children():
		if c.get_class() != "" and c.get_script() != null and (c.get_script() as Script).get_global_name() == kind and not c.is_queued_for_deletion():
			return c
	return null


## The list of heroes while it is open.
func _list() -> HeroPicker:
	var p: Variant = tab.get("_picker")
	return p as HeroPicker if is_instance_valid(p) and not (p as Node).is_queued_for_deletion() else null


func _close_all() -> void:
	for c: Node in home.popup_host.get_children():
		if c is GearSheet: c.queue_free()


func test_info() -> void:
	chk("1 to 1000 formats: 6% / 20ms / 30", GearInfo.fmt("pct", 0.06) == "6%" and GearInfo.fmt("ms", 20.0) == "20ms" and GearInfo.fmt("n", 30.2) == "30")
	chk("a difference reads +6% / -4, and nothing when it rounds to zero", GearInfo.delta_text("pct", 0.06) == "+6%" and GearInfo.delta_text("n", -4.0) == "-4" and GearInfo.delta_text("pct", 0.001) == "")
	var order: Array[Dictionary] = GearInfo.sorted(im.call("get_inventory"), GearInfo.worn())
	chk("the rank belongs to the item: SS for the odachi, R for a katana, S for the brigandine", GearInfo.rank(im.call("get_item_instance", ids[3])) == "SS" and GearInfo.rank(im.call("get_item_instance", ids[0])) == "R" and GearInfo.rank(im.call("get_item_instance", ids[4])) == "S")
	chk("the bag sorts worn first, then rank, then level", str(order[0]["instanceId"]) in [ids[3], ids[4]] and str(order[2]["instanceId"]) == ids[6])
	var rows: Array[Dictionary] = GearInfo.rows(im.call("get_item_instance", ids[3]))
	chk("an item's rows start with its stats in a fixed order (ATK first) and end with passives", str(rows[0]["id"]) == "attack" and bool(rows[rows.size() - 1]["passive"]))
	chk("the next level's ATK is higher", float(GearInfo.rows(im.call("get_item_instance", ids[3]), 8)[0]["value"]) > float(rows[0]["value"]))


func test_structure() -> void:
	var stage: HeroStage = tab.get("_stage") as HeroStage
	var strip: BagStrip = tab.get("_strip") as BagStrip
	var cells: Array = stage.gear.values()
	var clear: Callable = func(c: Control) -> bool: return not stage.change_btn.get_rect().intersects(c.get_rect())
	chk("one CHANGE HERO button over the hero, clear of the slots; no row of heroes", stage.change_btn.visible and cells.all(clear) and clear.call(stage.relics) and tab.find_child("Avatars", true, false) == null)
	chk("four gear slots down the left side, one size", cells.size() == 4 and cells.all(func(c: Control) -> bool: return c.position.x == (cells[0] as Control).position.x and c.size == (cells[0] as Control).size and c.position.x < stage.size.x * 0.2)
		and stage.gear["ARMOR"].position.y > stage.gear["WEAPON"].position.y)
	chk("three Relic slots down the right side, the story under them", stage.relics.get_child_count() == 3 and stage.relics.position.x > stage.size.x * 0.75 and stage.story_btn.position.y >= stage.relics.position.y + stage.relics.size.y)
	chk("the worn weapon and armor fill their slots, ring and talisman are free", (stage.gear["WEAPON"] as GearCell).instance_id == ids[3] and (stage.gear["ARMOR"] as GearCell).instance_id == ids[4] and (stage.gear["RING"] as GearCell).instance_id.is_empty() and (stage.gear["TALISMAN"] as GearCell).instance_id.is_empty())
	var lit: Callable = func(slot: String) -> bool: return (stage.gear_dots[slot] as Control).is_visible_in_tree()
	chk("a red dot on a free slot the bag has a piece for, none on a worn one", GearInfo.SLOTS.all(func(s: String) -> bool:
		return lit.call(s) == ((stage.gear[s] as GearCell).instance_id.is_empty() and (im.call("get_inventory") as Array).any(func(it: Dictionary) -> bool: return GearInfo.slot_of(it) == s))) and not lit.call("WEAPON") and GearInfo.SLOTS.any(lit))
	im.call("unequip_slot", "WEAPON"); tab.refresh()
	chk("... it comes when the weapon is taken off", lit.call("WEAPON"))
	im.call("equip_item", ids[3]); tab.refresh()
	chk("... and goes when it is worn again", not lit.call("WEAPON"))
	var all: Array = (sm.data as Dictionary)["inventory"]
	(sm.data as Dictionary)["inventory"] = all.filter(func(it: Dictionary) -> bool: return str(it["instanceId"]) in [ids[3], ids[4]]); tab.refresh()
	chk("... and stays away when the bag has nothing for the free slots", not GearInfo.SLOTS.any(lit))
	var purse: Dictionary = ((sm.data as Dictionary)["currencies"] as Dictionary).duplicate()
	for k: String in purse: ((sm.data as Dictionary)["currencies"] as Dictionary)[k] = 0
	chk("after a fall GEAR has no dot when nothing can be bettered", not EndGrow._gear())
	im.call("unequip_slot", "WEAPON")
	chk("... and one when a slot is free and the bag has a piece for it", EndGrow._gear())
	im.call("equip_item", ids[3])
	((sm.data as Dictionary)["currencies"] as Dictionary).merge(purse, true)
	(sm.data as Dictionary)["inventory"] = all; tab.refresh()
	im.call("unequip_slot", "WEAPON")
	chk("... Home says so too: a free slot lights HERO (HeroWaits), whatever else waits", HeroWaits.free_slots().has("WEAPON") and HeroWaits.any("hero_aldric_veyr"))
	im.call("equip_item", ids[3])
	chk("... and a worn slot does not", not HeroWaits.free_slots().has("WEAPON"))
	chk("no such dot in the bag", (tab.get("_strip") as Node).find_children("Dot", "TextureRect", true, false).all(func(d: Node) -> bool: return not d.get_parent() is GearCell))
	chk("STATS left and SKILLS right under the name, over the bag", stage.stats_btn.position.x < stage.skills_btn.position.x and stage.skills_btn.visible and not stage.skills_btn.disabled and stage.position.y + stage.size.y <= strip.position.y)
	chk("STATS shows HP and ATK, SKILLS the filled slots", stage.stats_btn.sub_label.text.begins_with("HP ") and stage.skills_btn.sub_label.text == "3 / 6")
	var shown: Array = strip.find_children("*", "GearCell", true, false).filter(func(c: Node) -> bool: return (c as Control).visible)
	chk("the strip shows six pieces that are not worn, the best first", shown.size() == 6 and (shown[0] as GearCell).instance_id == ids[6] and shown.all(func(c: Node) -> bool: return not (c as GearCell).instance_id in [ids[3], ids[4]]))
	var hall: Callable = func(tall: float) -> float: return tall - BagStrip.tall_for(tall - HeroGearTab.HALL - 36.0) - 32.0   # what _relayout leaves the hero
	chk("on a longer screen the strip takes the height: 1, 2, 3 and 4 rows, the hall stays within 40 px", [1596.0, 1836.0, 2016.0, 2196.0].map(func(t: float) -> int: return BagStrip.rows_in(t - HeroGearTab.HALL - 36.0)) == [1, 2, 3, 4]
		and [1596.0, 1836.0, 2016.0, 2196.0].all(func(t: float) -> bool: return absf(float(hall.call(t)) - HeroGearTab.HALL) <= 40.0))
	chk("the whole bag is away", not (tab.get("_drawer") as Control).visible)


## The drawer: VIEW ALL and a free slot pull it out; the X, Back and leaving the screen put it away; a screen over it leaves it as it was.
func test_drawer() -> void:
	var drawer: BagDrawer = tab.get("_drawer") as BagDrawer
	(tab.find_child("ViewAllBtn", true, false) as Button).pressed.emit()
	await _wait(14)
	chk("VIEW ALL pulls out the whole bag", drawer.visible and drawer.bag.find_children("Item_*", "GearCell", true, false).size() == 9)
	chk("... with what is worn over it", (drawer.find_child("Worn_WEAPON", true, false) as GearCell).instance_id == ids[3])
	(drawer.find_child("CloseBtn", true, false) as Button).pressed.emit()
	chk("the X puts it away", not drawer.visible)
	tab.open_bag()
	root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await _wait(2)
	chk("Back puts it away and stays on HERO", not drawer.visible and home.hero_tab_host.visible)
	root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await _wait(2)
	chk("the next Back leads home", not home.hero_tab_host.visible)
	home.switch_tab("HERO")
	tab.open_bag()
	home.switch_tab("SHOP"); home.switch_tab("HERO")
	await _wait(2)
	chk("leaving the screen puts it away", not drawer.visible)
	tab.open_bag()
	tab.call("_open_merge")
	await _wait(6)
	chk("MERGE covers it", not drawer.visible)
	(_top("MergeScreen") as GearSheet).close()
	await _wait(3)
	chk("... and it is back out after", drawer.visible)
	tab.put_bag_away()


func _pick(hero_id: String) -> void:
	(tab.get("_stage") as HeroStage).change_btn.pressed.emit()
	await _wait(6)
	(_list().find_child("Hero_%s" % hero_id, true, false) as HeroCard).tap.pressed.emit()
	await _wait(6)


func test_picker() -> void:
	var stage: HeroStage = tab.get("_stage") as HeroStage
	stage.change_btn.pressed.emit()
	await _wait(6)
	var dlg: HeroPicker = _list()
	var rows: Array[Node] = dlg.find_children("Hero_*", "Control", true, false)
	chk("CHANGE HERO opens the list: four heroes", rows.size() == 4)
	for pair: Array in [[ALD, "B"], [HELL, "A"], ["hero_althea_cineris", "S"]]:
		var row: Control = dlg.find_child("Hero_%s" % str(pair[0]), true, false) as Control
		chk("%s shows his rank %s on a badge" % pair, ((row.find_child("RankBadge", true, false) as Node).get_child(0) as Label).text == str(pair[1]))
	chk("the four cards are one size and fill the width in two columns", rows.all(func(c: Control) -> bool: return c.size == (rows[0] as Control).size) and (rows[1] as Control).position.x > (rows[0] as Control).size.x)
	chk("the HERO screen is out of sight under the list", not (tab.get("_column") as Control).visible)
	chk("Back closes the list first", tab.go_back() and _list() == null and (tab.get("_column") as Control).visible and not tab.go_back())
	stage.change_btn.pressed.emit()
	await _wait(6)
	dlg = _list()
	var other: HeroCard = dlg.find_child("Hero_%s" % ALD, true, false) as HeroCard
	chk("the tap on a card ends over its buttons", other.tap.size.y > 400.0 and not other.tap.get_global_rect().intersects((other.find_child("ChooseBtn", true, false) as Control).get_global_rect()))
	(other.find_child("ChooseBtn", true, false) as SlateButton).pressed.emit()
	await _wait(6)
	chk("CHOOSE picks him", str(sm.data["roster"]["selectedHeroId"]) == ALD and _list() == null)
	await _pick(HELL)
	stage.change_btn.pressed.emit()
	await _wait(6)
	dlg = _list()
	chk("the hero in use has no CHOOSE, another open one has", dlg.find_child("Hero_%s" % HELL, true, false).find_child("ChooseBtn", true, false) == null and dlg.find_child("Hero_%s" % ALD, true, false).find_child("ChooseBtn", true, false) != null)
	dlg.close()
	await _wait(3)
	chk("closing it changes nothing", str(sm.data["roster"]["selectedHeroId"]) == HELL and _list() == null)
	RelicVault.grant("rl_broken_bell"); sm.data["progression"]["clearedStages"]["1:10"] = 1
	RelicVault.equip("rl_broken_bell", 0)
	var worn: Dictionary = im.call("get_equipped_map")
	await _pick(ALD)
	chk("the hero picked is the active hero and the list closes", str(sm.data["roster"]["selectedHeroId"]) == ALD and _list() == null)
	chk("the plate shows him and the gear and Relic stay on", stage.find_child("HeroNameLbl", true, false).text == "ALDRIC VEYR" and (stage.gear["WEAPON"] as GearCell).instance_id == ids[3] and im.call("get_equipped_map") == worn and RelicVault.equipped()[0] == "rl_broken_bell")
	await _pick(HELL)
	chk("and back", str(sm.data["roster"]["selectedHeroId"]) == HELL and im.call("get_equipped_map") == worn)
	RelicVault.unequip(0); sm.data["progression"]["clearedStages"].erase("1:10")
	var hell: Dictionary = dm.call("get_hero", HELL)
	var cost: int = int(hell["unlockCost"])
	chk("the samurai is an A hero bought with Gems, Aldric a free B hero", str(hell["unlockType"]) == "GEMS" and cost > 0 and str(hell["rank"]) == "A" and str(dm.call("get_hero", ALD)["unlockType"]) == "FREE" and str(dm.call("get_hero", ALD)["rank"]) == "B")
	sm.data["roster"]["unlockedHeroes"] = [ALD]   # back to a new save: only Aldric is open
	sm.data["roster"]["selectedHeroId"] = ALD
	tab.refresh()
	stage.change_btn.pressed.emit()
	await _wait(6)
	dlg = _list()
	var row: Control = dlg.find_child("Hero_%s" % HELL, true, false) as Control
	var unlock: SlateButton = row.find_child("UnlockBtn", true, false) as SlateButton
	chk("a locked hero cannot be picked: his card takes no tap", (row as HeroCard).tap == null and row.find_child("ChooseBtn", true, false) == null)
	chk("his card has UNLOCK with the price, shut with too few Gems, and FREE TRIAL", unlock.disabled and row.find_children("*", "CostChip", true, false).size() == 1 and (row.find_children("*", "CostChip", true, false)[0] as CostChip).value_label.text == UiKit.fmt_short(cost, true) and not (row.find_child("TrialBtn", true, false) as SlateButton).disabled)
	sm.call("add_currency", "gems", cost)
	await _wait(4)
	chk("Gems got while the list is open open UNLOCK at once", not (dlg.find_child("Hero_%s" % HELL, true, false).find_child("UnlockBtn", true, false) as SlateButton).disabled)
	tab.call("_on_trial_ad_pressed", HELL)   # what TrialBtn does; the ad itself is the game's stub
	await _wait(3)
	tab.call("_on_ad_rewarded", "hero_trial")
	await _wait(6)
	chk("after the ad he is played on trial, still locked, and the list closes", str(sm.data["roster"]["selectedHeroId"]) == HELL and not HeroUnlock.is_open(hell) and HeroUnlock.on_trial(hell) and _list() == null and stage.find_child("HeroNameLbl", true, false).text == "HELLFIRE SAMURAI")
	chk("SKILLS is dimmed for a hero on trial", stage.skills_btn.disabled)
	await _pick(ALD)
	await _pick(HELL)
	chk("while the trial runs he can be left and picked again", str(sm.data["roster"]["selectedHeroId"]) == HELL)
	stage.change_btn.pressed.emit()
	await _wait(6)
	chk("the hero on trial can be bought from his card too", _list().find_child("Hero_%s" % HELL, true, false).find_child("UnlockBtn", true, false) != null)
	_list().close()
	await _pick(ALD)
	sm.data["roster"]["heroTrial"] = {"heroId": "", "expiresAt": 0}
	sm.data["currencies"]["gems"] = cost + 100
	stage.change_btn.pressed.emit()
	await _wait(6)
	(_list().find_child("Hero_%s" % HELL, true, false).find_child("UnlockBtn", true, false) as SlateButton).pressed.emit()
	await _wait(6)
	chk("UNLOCK spends the gems, unlocks and makes him active (the Shop's BUY is the same HeroUnlock purchase)", int(sm.call("get_currency", "gems")) == 100 and str(sm.data["roster"]["selectedHeroId"]) == HELL and _list() == null and HeroUnlock.is_open(hell) and not HeroUnlock.for_sale(hell))
	await _pick(ALD)
	await _pick(HELL)


func test_bag() -> void:
	tab.open_bag()
	var bag: GearBag = (tab.get("_drawer") as BagDrawer).bag
	var cells: Array[Node] = bag.find_children("Item_*", "GearCell", true, false)
	chk("the bag shows every item (9) as a cell", cells.size() == 9)
	chk("the first cells are the worn ones, marked E", (cells[0] as GearCell).instance_id in [ids[3], ids[4]] and (cells[0].get_child(3) as Control).visible)
	chk("an item not worn has no mark", not (bag.cell_for(ids[8]).get_child(3) as Control).visible)
	bag.set_filter("WEAPON")
	chk("the WEAPON filter keeps weapons only (5)", bag.find_children("Item_*", "GearCell", true, false).size() == 5 or bag.find_children("Item_*", "GearCell", true, false).filter(func(c: Node) -> bool: return not c.is_queued_for_deletion()).size() == 5)
	bag.set_filter("ALL")
	chk("the merge dot shows: three iron katanas can be merged", (tab.get("_strip") as BagStrip).merge_btn.get_child(-1).visible and (tab.get("_drawer") as BagDrawer).merge_btn.get_child(-1).visible)
	tab.call("_on_slot_pressed", "RING")
	chk("a free slot switches the bag's filter to it", bag.filter == "RING")
	bag.set_filter("ALL")
	tab.put_bag_away()


func test_item_dialog() -> void:
	tab.call("_on_slot_pressed", "WEAPON")   # the worn weapon: its dialog, with UNEQUIP
	await _wait(8)
	var dlg: ItemDialog = _top("ItemDialog") as ItemDialog
	chk("a worn slot opens that item's dialog with UNEQUIP", dlg != null and dlg.instance_id == ids[3] and dlg.equip_btn.label.text == "UNEQUIP")
	dlg.equip_btn.pressed.emit()
	await _wait(8)
	chk("UNEQUIP empties the slot", str((im.call("get_equipped_map") as Dictionary).get("WEAPON", "")).is_empty() and ((tab.get("_stage") as HeroStage).gear["WEAPON"] as GearCell).instance_id.is_empty())
	tab.call("_open_item", ids[1])
	await _wait(8)
	dlg = _top("ItemDialog") as ItemDialog
	chk("a bag item not worn offers EQUIP", dlg != null and dlg.equip_btn.label.text == "EQUIP")
	dlg.equip_btn.pressed.emit()
	await _wait(8)
	chk("EQUIP puts it in its slot", str((im.call("get_equipped_map") as Dictionary).get("WEAPON", "")) == ids[1])
	tab.call("_open_item", ids[8])
	await _wait(8)
	dlg = _top("ItemDialog") as ItemDialog
	chk("another weapon of the bag offers EQUIP too", dlg != null and dlg.equip_btn.label.text == "EQUIP")
	dlg.equip_btn.pressed.emit()
	await _wait(8)
	chk("it takes the place of the worn one, which stays in the bag", str((im.call("get_equipped_map") as Dictionary)["WEAPON"]) == ids[8] and not (im.call("get_item_instance", ids[1]) as Dictionary).is_empty())
	tab.call("_open_item", ids[3])
	await _wait(8)
	dlg = _top("ItemDialog") as ItemDialog
	chk("a dialog shows the worn piece beside this one", dlg.find_child("WornPic", true, false) != null and dlg.find_child("ItemPic", true, false) != null)
	var worn_now: Dictionary = im.call("get_item_instance", ids[8])
	var this_one: Dictionary = im.call("get_item_instance", ids[3])
	var right: bool = true
	for p: Dictionary in GearDuel.pairs(this_one, worn_now):
		var line: Node = dlg.find_child("Row_%s" % str((p["row"] as Dictionary)["id"]), true, false)
		var d: float = float(p["mine"]) - float(p["theirs"])
		var ink: Color = (line.find_child("Mine", true, false) as Label).get_theme_color("font_color")
		if GearInfo.delta_text(str((p["row"] as Dictionary)["kind"]), d).is_empty(): right = right and ink == UiKit.CREAM
		else: right = right and (ink.g > ink.r) == (d > 0.0)
	chk("every stat of both has a row, green where this one is better and red where it is worse", right)
	dlg.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await _wait(4)
	chk("the phone's Back closes it", _top("ItemDialog") == null)
	tab.call("_open_item", ids[3])
	await _wait(8)
	dlg = _top("ItemDialog") as ItemDialog
	dlg.upgrade_btn.pressed.emit()
	await _wait(10)
	var up: UpgradeScreen = _top("UpgradeScreen") as UpgradeScreen
	chk("the UPGRADE shortcut opens the upgrade screen on that item", up != null and up.instance_id == ids[3])
	_close_all()
	await _wait(3)


func test_upgrade() -> void:
	tab.call("_open_upgrade", ids[4])   # Cryptwarden Brigandine, S, level 4
	await _wait(10)
	var up: UpgradeScreen = _top("UpgradeScreen") as UpgradeScreen
	var gold0: int = int(sm.call("get_currency", "gold"))
	var stones0: int = int(sm.call("get_currency", "upgradeStones"))
	var cost4: Dictionary = Economy.upgrade_cost(4)   # data/economy.json upgrade: level 4 to 5
	chk("the screen opens on the chosen item with an open UPGRADE", up != null and up.instance_id == ids[4] and up.upgrade_btn != null and not up.upgrade_btn.disabled)
	up.upgrade_btn.pressed.emit()
	await _wait(6)
	chk("UPGRADE costs the data's gold and stones for the level (80 x 4 and 2 + 4 today) and adds a level", int((im.call("get_item_instance", ids[4]) as Dictionary)["level"]) == 5 and gold0 - int(sm.call("get_currency", "gold")) == int(cost4["gold"]) and stones0 - int(sm.call("get_currency", "upgradeStones")) == int(cost4["upgradeStones"]))
	sm.data["currencies"]["gold"] = 10
	up._refresh()
	chk("short of gold: UPGRADE shuts", up.upgrade_btn.disabled)
	chk("and the watch-an-ad relief is offered when the game allows it", (up.relief_btn != null) == bool((root.get_node("RetentionSystem").call("evaluate_upgrade_relief", ids[4]) as Dictionary)["eligible"]))
	sm.data["currencies"]["gold"] = 100000
	up._select(ids[6])
	await _wait(4)
	chk("picking another item in the bag moves the card to it", up.instance_id == ids[6])
	await _forge(up)
	_close_all()
	await _wait(3)


## The forge itself: the numbers beside the dais, the pieces at its sides and in the strip, the whole bag, Back.
func _forge(up: UpgradeScreen) -> void:
	var stage: ForgeStage = up.get("_stage") as ForgeStage
	var strip: BagStrip = up.get("_strip") as BagStrip
	var drawer: BagDrawer = up.get("_drawer") as BagDrawer
	var item: Dictionary = im.call("get_item_instance", ids[6])
	var tiles: Array = (stage.get("_tiles") as Array).filter(func(p: Panel) -> bool: return p.visible)
	var rows: Array[Dictionary] = GearInfo.rows(item)
	var after: Array[Dictionary] = GearInfo.rows(item, int(item["level"]) + 1)
	chk("a tile for each stat and passive, a stat with its value now and at the next level", tiles.size() == rows.size() and range(rows.size()).all(func(i: int) -> bool:
		var now: Label = tiles[i].get_node("Now"); var next: Label = tiles[i].get_node("Next"); var kind: String = str(rows[i]["kind"])
		return next.text == "+" + GearInfo.fmt(kind, rows[i]["value"]) and not now.visible if rows[i]["passive"] else now.text == GearInfo.fmt(kind, rows[i]["value"]) and next.text == GearInfo.fmt(kind, after[i]["value"])))
	var tall: float = strip.size.y
	var map: Dictionary = im.call("get_equipped_map")
	chk("the strip is a picker: no UPGRADE or MERGE in it", strip.find_child("MergeBtn", true, false) == null and drawer.find_child("MergeBtn", true, false) == null)
	(stage.find_child("Slot_ARMOR", true, false) as Button).pressed.emit()
	await _wait(4)
	chk("a tap on a worn piece brings it on the dais, the strip keeps its height", up.instance_id == str(map["ARMOR"]) and is_equal_approx(strip.size.y, tall))
	var free: String = ""
	for slot: String in GearInfo.SLOTS:
		if str(map.get(slot, "")).is_empty(): free = slot
	(stage.find_child("Slot_" + free, true, false) as Button).pressed.emit()
	await _wait(14)
	chk("a free slot pulls out the bag with that kind of gear (%s)" % free, not free.is_empty() and drawer.visible and drawer.bag.filter == free)
	drawer.bag.set_filter("ALL")
	drawer.bag.cell_for(ids[3]).pressed.emit()
	await _wait(4)
	chk("a pick in the bag puts it away and moves to the piece", not drawer.visible and up.instance_id == ids[3])
	(strip.find_child("ViewAllBtn", true, false) as Button).pressed.emit()
	await _wait(2)
	root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	chk("Back puts the bag away first", not drawer.visible and not up.is_queued_for_deletion())
	root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	chk("the next Back closes the screen and stays on HERO", up.is_queued_for_deletion() and home.hero_tab_host.visible)


func test_merge() -> void:
	var groups: Array[Dictionary] = GearInfo.merge_groups()
	chk("one group can be merged: the three R weapons", groups.size() == 1 and str(groups[0]["key"]) == "WEAPON|R" and (groups[0]["items"] as Array).size() == 3)
	im.call("equip_item", ids[1])   # the level 3 katana is worn: it is spent last
	groups = GearInfo.merge_groups()
	chk("the copies are ordered not worn first, then the lowest level", str(((groups[0]["items"] as Array)[0] as Dictionary)["instanceId"]) == ids[0] and str(((groups[0]["items"] as Array)[2] as Dictionary)["instanceId"]) == ids[1])
	tab.call("_open_merge")
	await _wait(10)
	var screen: MergeScreen = _top("MergeScreen") as MergeScreen
	chk("the merge screen offers the group and a MERGE button", screen != null and screen.merge_btn != null)
	chk("every piece of the group has a cell with a size as the screen opens", screen._cells.size() == 3 and screen._cells.values().all(func(c: GearCell) -> bool: return c.size.x > 96.0))
	var third: String = screen.picked[2]
	(screen.altar.find_child("Keep_2", true, false) as GearCell).pressed.emit()
	chk("a tap on one of the three keeps its kind: the result is of that kind, one rank up at level 1", screen.keep_id == third and screen.altar.result.rank == "SR" and screen.altar.result.level_text() == "Lv.1")
	var foot: Control = screen.find_child("Card", true, false) as Control
	chk("the MERGE button lies inside the lower card", foot.get_global_rect().encloses(screen.merge_btn.get_global_rect()))
	var before: int = (im.call("get_inventory") as Array).size()
	screen._on_pick(ids[1], "WEAPON|R")
	chk("an item taken out leaves two: MERGE is locked", screen.picked.size() == 2 and screen.merge_btn.disabled)
	screen._on_pick(ids[1], "WEAPON|R")
	await create_timer(MergeScreen.REST).timeout   # locked for a moment as the screen opens
	chk("put back: MERGE is open", screen.picked.size() == 3 and not screen.merge_btn.disabled)
	screen.merge_btn.pressed.emit()   # one of them has levels: it asks first
	chk("... an upgraded piece is asked about", screen.altar.rite == null and screen._sure)
	await create_timer(MergeScreen.REST + 0.1).timeout
	screen.merge_btn.pressed.emit()
	await _wait(4)
	chk("the pieces burn on the altar and MERGE is locked meanwhile", screen.altar.rite != null and screen.merge_btn.disabled)
	var burning: Array[String] = screen.picked.duplicate()
	(screen._cells[burning[1]] as Button).pressed.emit()
	chk("nothing can be picked while they burn", screen.picked == burning)
	screen.altar.keep_pressed.emit(burning[1])
	chk("... nor another piece kept", screen.keep_id != burning[1])
	for spot: Vector2 in [screen.merge_btn.get_global_rect().get_center(), screen.merge_btn.get_global_rect().get_center()]:
		var ev := InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_LEFT; ev.pressed = true; ev.position = spot; ev.global_position = spot
		screen._hush.gui_input.emit(ev)
	chk("taps on MERGE while they burn change nothing", screen.altar.rite != null and screen._hush != null)
	screen.altar.skip()
	await _wait(4)
	chk("a tap ends the burning", screen.altar.rite == null)
	var merged: Dictionary = {}
	for it: Dictionary in im.call("get_inventory"):
		if str(it["templateId"]) == "eq_katana_sr":
			merged = it
	chk("three R katanas became one SR katana at level 1", (im.call("get_inventory") as Array).size() == before - 2 and not merged.is_empty() and GearInfo.rank(merged) == "SR" and int(merged["level"]) == 1)
	chk("no katana is left", im.call("get_inventory").filter(func(i: Dictionary) -> bool: return str(i["templateId"]) == "eq_katana_r").is_empty())
	chk("the worn one came off", str((im.call("get_equipped_map") as Dictionary).get("WEAPON", "")).is_empty())
	chk("nothing left to merge: the screen says so", screen.merge_btn == null and GearInfo.merge_groups().is_empty())
	var many: Array = (im.call("get_inventory") as Array).duplicate()
	for t: String in ["eq_plate_r", "eq_vestment_r", "eq_cloak_r", "eq_scroll_sr", "eq_seal_sr", "eq_taiji_sr"]: im.call("add_equipment_instance", t, 2, false)
	screen.call("_refresh")
	chk("two groups: two tabs, the higher rank first", screen.group_key == "TALISMAN|SR" and screen.find_children("Group_*", "Button", true, false).size() == 2)
	(screen.find_child("Group_ARMOR_R", true, false) as Button).pressed.emit()
	await _wait(3)
	chk("a tap on a tab opens its group", screen.group_key == "ARMOR|R" and screen.picked.size() == 3 and screen.find_children("Pick_*", "Button", true, false).size() == (GearInfo.merge_groups()[1]["items"] as Array).size())
	await _merge_all(screen)
	root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await _wait(3)
	chk("the phone's Back closes the screen and stays on HERO", _top("MergeScreen") == null and home.hero_tab_host.visible)
	(sm.data as Dictionary)["inventory"] = many
	_close_all()
	await _wait(3)


## QUICK MERGE: only spare pieces go, a rank's yield is merged on, and what comes is what was shown.
func _merge_all(screen: MergeScreen) -> void:
	(sm.data as Dictionary)["inventory"] = []
	var keep: Array[String] = []
	for i: int in range(10): im.call("add_equipment_instance", "eq_sword_r" if i < 7 else "eq_katana_r", 1, false)
	keep.append(str((im.call("add_equipment_instance", "eq_spear_r", 4, false) as Dictionary)["instanceId"]))
	keep.append(str((im.call("add_equipment_instance", "eq_grimoire_r", 1, false) as Dictionary)["instanceId"]))
	im.call("equip_item", keep[1])
	for i: int in range(3): im.call("add_equipment_instance", "eq_plate_s", 1, false)
	screen.call("_refresh")
	chk("nine R weapons make one S, the tenth stays", GearMerge.plan(["R", "SR"] as Array[String])["made"] == ["eq_sword_s"] and (GearMerge.plan(["R", "SR"] as Array[String])["spent"] as Array).size() == 9)
	chk("R alone makes three SR", (GearMerge.plan(["R"] as Array[String])["made"] as Array).size() == 3)
	screen._resting = false
	screen.call("_show_pick")
	screen.all_btn.pressed.emit()
	await _wait(6)
	var dlg: MergeAllDialog = screen.get_child(screen.get_child_count() - 1) as MergeAllDialog
	chk("QUICK MERGE opens its board with R and SR taken in", dlg != null and dlg.ranks == (["R", "SR"] as Array[String]) and not dlg.go_btn.disabled)
	(dlg.find_child("Rank_R", true, false) as Button).pressed.emit()
	chk("with only SR there is nothing to merge", dlg.go_btn.disabled)
	(dlg.find_child("Rank_R", true, false) as Button).pressed.emit()
	dlg.go_btn.pressed.emit()
	chk("its button is locked for a moment, so a quick second tap does nothing", dlg.go_btn.disabled)
	await _wait(3)
	var left: Array = im.call("get_inventory")
	chk("nine went and one came; the worn, the upgraded and the S pieces stay", left.size() == 7 and keep.all(func(iid: String) -> bool: return not (im.call("get_item_instance", iid) as Dictionary).is_empty()) and left.filter(func(it: Dictionary) -> bool: return str(it["templateId"]) == "eq_plate_s").size() == 3)
	root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await _wait(3)
	chk("the phone's Back closes the board and stays on the merge screen", not is_instance_valid(dlg) and _top("MergeScreen") != null)


## A hero with a story has the scroll button; it opens the whole story in one scroll.
func test_story() -> void:
	var stage: HeroStage = tab.get("_stage") as HeroStage
	var bare: Dictionary = (dm.call("get_hero", "hero_aldric_veyr") as Dictionary).duplicate()
	bare.erase("story")
	stage.set_hero(bare, false)
	chk("a hero with no story has no story button", not stage.story_btn.visible)
	for h: Variant in dm.call("get_all_heroes") as Array:
		var st: Dictionary = (h as Dictionary).get("story", {}) as Dictionary
		chk("%s has a story of five parts" % str((h as Dictionary)["id"]), not str(st.get("title", "")).is_empty() and (st.get("parts", []) as Array).size() == 5)
	var hero: Dictionary = dm.call("get_hero", HELL)
	stage.set_hero(hero, false)
	chk("the samurai has one", stage.story_btn.visible)
	for slot: String in GearInfo.SLOTS:
		chk("the story button is clear of the %s slot" % slot, not stage.story_btn.get_rect().intersects((stage.gear[slot] as Control).get_rect()))
	tab.set("_viewed_hero_id", HELL)
	stage.story_btn.pressed.emit()
	await _wait(8)
	var dlg: StoryDialog = _top("StoryDialog") as StoryDialog
	var second: Dictionary = ((hero["story"] as Dictionary)["parts"] as Array)[1] as Dictionary
	if dlg != null: dlg.read_part(1)
	chk("a part whose milestone is not reached stays shut", dlg != null and dlg.find_children("*", "Label", true, false).all(func(l: Label) -> bool: return l.text != str(second["text"])))
	_close_all()
	await _wait(3)
	var kept: Dictionary = (sm.data as Dictionary).duplicate(true)   # every milestone of his reached: the whole story
	if not (sm.data["roster"]["unlockedHeroes"] as Array).has(HELL): (sm.data["roster"]["unlockedHeroes"] as Array).append(HELL)
	for n: int in range(100): ArchiveBook.note_win("enemy_malvok", HELL)
	var stm: Node = root.get_node("SkillTreeManager")
	var st: Dictionary = stm.call("_state", HELL) as Dictionary
	st["unlocked"] = ((stm.call("get_tree_def", HELL) as Dictionary)["nodes"] as Array).map(func(n: Dictionary) -> String: return str(n["id"]))
	stm.call("_save_state", HELL, st)
	stage.story_btn.pressed.emit()
	await _wait(8)
	dlg = _top("StoryDialog") as StoryDialog
	chk("the story opens", dlg != null)
	if dlg != null:
		var parts: Array = (hero["story"] as Dictionary)["parts"] as Array
		for i: int in range(parts.size()):
			(dlg.find_child("Part%d" % (i + 1), true, false) as Button).pressed.emit()
			await _wait(2)
			var shown: Array = dlg.find_children("*", "Label", true, false).filter(func(l: Label) -> bool: return not l.is_queued_for_deletion()).map(func(l: Label) -> String: return l.text)
			chk("the paper tells: %s" % str((parts[i] as Dictionary)["title"]), shown.has(str((parts[i] as Dictionary)["title"])) and shown.has(str((parts[i] as Dictionary)["text"])))
			var words: Label = dlg.find_child("Passage", true, false) as Label
			chk("all its words are on it (%d lines, %d seen)" % [words.get_line_count(), words.get_visible_line_count()], words.get_visible_line_count() == words.get_line_count())
		var card: Rect2 = (dlg.find_child("Card", true, false) as Control).get_global_rect()
		chk("the paper stays on the screen (%s in %s)" % [card, dlg.get_global_rect()], dlg.get_global_rect().encloses(card))
	_close_all()
	sm.data = kept
	await _wait(3)


func test_stats() -> void:
	tab.call("_on_stats_pressed")
	await _wait(8)
	var dlg: StatsDialog = _top("StatsDialog") as StatsDialog
	chk("the STATS screen lists the seven stats", dlg != null and dlg.find_children("Val_*", "Label", true, false).size() == 7)
	var hp: Label = dlg.find_child("Val_maxHp", true, false) as Label
	var base: Dictionary = CombatFormula.load_hero_combat_stats(dm, im, HELL)
	chk("HP is the hero's with his gear", hp != null and hp.text == str(int((base["stats"] as Dictionary)["maxHp"])))
	_close_all()


class Faults extends Logger:
	var n: int = 0
	func _log_error(_f: String, _file: String, _l: int, _c: String, _r: String, _e: bool, _t: int, _b: Array[ScriptBacktrace]) -> void: n += 1


## A refresh put off by a frame comes when Home is already gone: it does nothing.
func test_late() -> void:
	var log := Faults.new()
	OS.add_logger(log)
	for page: Node in [tab, home.shop_tab_host.get_child(0) if home.shop_tab_host.get_child_count() > 0 else null]:
		if page == null: continue
		var host: Node = page.get_parent()
		host.remove_child(page)
		page.call("refresh")
		host.add_child(page)
	var rewards := ShopRewards.new()
	rewards.refresh()
	rewards.free()
	await _wait(3)
	OS.remove_logger(log)
	chk("a refresh after its page left the tree does nothing (%d errors)" % log.n, log.n == 0)
