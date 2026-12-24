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
	sm.data["roster"]["unlockedHeroes"] = [ALD, HELL]   # a new save has only Aldric; the samurai is bought with Gems (test_avatars buys him)
	sm.data["currencies"]["gold"] = 100000; sm.data["currencies"]["upgradeStones"] = 100; sm.data["currencies"]["gems"] = 100
	for t: Array in [["eq_katana_r", 1], ["eq_katana_r", 3], ["eq_katana_r", 2], ["eq_sword_ss", 7], ["eq_plate_s", 4],   # R x3, SS, S
			["eq_ruby_ring_r", 1], ["eq_bracelet_ss", 1], ["eq_soulstone_s", 3], ["eq_spear_s", 9]]:   # R, SS, S, S
		ids.append(str((im.call("add_equipment_instance", t[0], t[1], false) as Dictionary)["instanceId"]))
	im.call("equip_item", HELL, ids[3]); im.call("equip_item", HELL, ids[4]); im.call("equip_item", ALD, ids[8])
	home = load("res://scenes/home/MainHome.tscn").instantiate() as MainHome
	root.add_child(home)
	await _wait(20)
	home.switch_tab("HERO")
	await _wait(10)
	tab = home.hero_tab_host.get_child(0) as HeroGearTab
	test_info()
	test_structure()
	await test_avatars()
	test_bag()
	await test_item_dialog()
	await test_upgrade()
	await test_merge()
	await test_stats()
	await test_story()
	home.queue_free()
	await _wait(3)
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_hero_tmp.dat"))
	print("HEROTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _top(kind: String) -> Node:
	for c: Node in home.popup_host.get_children():
		if c.get_class() != "" and c.get_script() != null and (c.get_script() as Script).get_global_name() == kind and not c.is_queued_for_deletion():
			return c
	return null


func _close_all() -> void:
	for c: Node in home.popup_host.get_children():
		if c is GearSheet: c.queue_free()


func test_info() -> void:
	chk("1 to 1000 formats: 6% / 20ms / 30", GearInfo.fmt("pct", 0.06) == "6%" and GearInfo.fmt("ms", 20.0) == "20ms" and GearInfo.fmt("n", 30.2) == "30")
	chk("a difference reads +6% / -4, and nothing when it rounds to zero", GearInfo.delta_text("pct", 0.06) == "+6%" and GearInfo.delta_text("n", -4.0) == "-4" and GearInfo.delta_text("pct", 0.001) == "")
	var order: Array[Dictionary] = GearInfo.sorted(im.call("get_inventory"), GearInfo.worn_by(), HELL)
	chk("the rank belongs to the item: SS for the odachi, R for a katana, S for the brigandine", GearInfo.rank(im.call("get_item_instance", ids[3])) == "SS" and GearInfo.rank(im.call("get_item_instance", ids[0])) == "R" and GearInfo.rank(im.call("get_item_instance", ids[4])) == "S")
	chk("the bag sorts worn first, then rank, then level", str(order[0]["instanceId"]) in [ids[3], ids[4]] and str(order[2]["instanceId"]) == ids[6])
	var rows: Array[Dictionary] = GearInfo.rows(im.call("get_item_instance", ids[3]))
	chk("an item's rows start with its stats in a fixed order (ATK first) and end with passives", str(rows[0]["id"]) == "attack" and bool(rows[rows.size() - 1]["passive"]))
	chk("the next level's ATK is higher", float(GearInfo.rows(im.call("get_item_instance", ids[3]), 8)[0]["value"]) > float(rows[0]["value"]))


func test_structure() -> void:
	var stage: HeroStage = tab.get("_stage") as HeroStage
	var avatars: HeroAvatarRow = tab.get("_avatars") as HeroAvatarRow
	var bag: GearBag = tab.get("_bag") as GearBag
	chk("four heroes: the avatar row shows four cards", avatars.visible and avatars.get_child_count() == 4)
	var alt: Button = avatars.get_node_or_null("Avatar_hero_althea_cineris") as Button
	chk("Althea shows her rank S and can be looked at before she is bought", alt != null and not alt.disabled and ((alt.find_child("RankBadge", true, false) as Node).get_child(0) as Label).text == "S")
	for pair: Array in [[ALD, "B"], [HELL, "A"]]:
		var badge: Node = (avatars.get_node("Avatar_%s" % str(pair[0])) as Button).find_child("RankBadge", true, false)
		chk("%s shows his rank %s as a letter badge" % [str(pair[0]), str(pair[1])], badge != null and (badge.get_child(0) as Label).text == str(pair[1]))
	var ald_pic: Panel = (avatars.get_node("Avatar_%s" % ALD) as Button).find_child("Picture", true, false) as Panel
	var hell_pic: Panel = (avatars.get_node("Avatar_%s" % HELL) as Button).find_child("Picture", true, false) as Panel
	chk("the frame colours differ by rank (B blue, A orange)", (ald_pic.get_theme_stylebox("panel") as ChamferBox).rim == RankStyle.unit_color("B") and (hell_pic.get_theme_stylebox("panel") as ChamferBox).rim == RankStyle.unit_color("A"))
	chk("four gear slots: weapon and armor left, ring and talisman right of the hero", stage.gear.size() == 4 and stage.gear["WEAPON"].position.x < stage.size.x * 0.3 and stage.gear["RING"].position.x > stage.size.x * 0.6 and stage.gear["ARMOR"].position.y > stage.gear["WEAPON"].position.y)
	chk("the worn weapon and armor fill their slots, ring and talisman are free", (stage.gear["WEAPON"] as GearCell).instance_id == ids[3] and (stage.gear["ARMOR"] as GearCell).instance_id == ids[4] and (stage.gear["RING"] as GearCell).instance_id.is_empty())
	chk("STATS left and SKILLS right of the plate", stage.stats_btn.position.x < stage.skills_btn.position.x and stage.skills_btn.visible and not stage.skills_btn.disabled)
	chk("three Relic slots in a row under the plate", (tab.get("_relics") as RelicRow).get_child_count() == 3)
	chk("the bag is the biggest area and sits under the Relics", bag.size.y > stage.size.y and bag.position.y > (tab.get("_relics") as Control).position.y)
	chk("the old detail bar is gone", tab.find_child("DetailLbl", true, false) == null and tab.find_child("EquipBtn", true, false) == null)


func test_avatars() -> void:
	var avatars: HeroAvatarRow = tab.get("_avatars") as HeroAvatarRow
	(avatars.get_node("Avatar_%s" % ALD) as Button).pressed.emit()
	await _wait(6)
	chk("a tap on an unlocked hero makes him the active hero", str(sm.data["roster"]["selectedHeroId"]) == ALD)
	chk("the plate shows him and his worn weapon fills the slot", (tab.get("_stage") as HeroStage).find_child("HeroNameLbl", true, false).text == "ALDRIC VEYR" and ((tab.get("_stage") as HeroStage).gear["WEAPON"] as GearCell).instance_id == ids[8])
	(avatars.get_node("Avatar_%s" % HELL) as Button).pressed.emit()
	await _wait(6)
	chk("and back", str(sm.data["roster"]["selectedHeroId"]) == HELL)
	var hell: Dictionary = dm.call("get_hero", HELL)
	var cost: int = int(hell["unlockCost"])
	chk("the samurai is an A hero bought with Gems, Aldric a free B hero", str(hell["unlockType"]) == "GEMS" and cost > 0 and str(hell["rank"]) == "A" and str(dm.call("get_hero", ALD)["unlockType"]) == "FREE" and str(dm.call("get_hero", ALD)["rank"]) == "B")
	sm.data["roster"]["unlockedHeroes"] = [ALD]   # back to a new save: only Aldric is open
	sm.data["roster"]["selectedHeroId"] = ALD
	tab.refresh()
	(avatars.get_node("Avatar_%s" % HELL) as Button).pressed.emit()
	await _wait(6)
	var unlock: SlateButton = tab.get("_unlock_btn") as SlateButton
	chk("a locked hero is put on show, not made active", str(sm.data["roster"]["selectedHeroId"]) == ALD and (tab.get("_unlock_row") as Control).visible)
	chk("UNLOCK reads the gem cost and is shut with too few gems; FREE TRIAL is offered", unlock.label.text == "UNLOCK (%d GEMS)" % cost and unlock.disabled and not (tab.get("_trial_btn") as SlateButton).disabled)
	chk("SKILLS is dimmed for a locked hero", (tab.get("_stage") as HeroStage).skills_btn.disabled)
	sm.data["currencies"]["gems"] = cost + 100
	tab.refresh()
	unlock.pressed.emit()
	await _wait(6)
	chk("UNLOCK spends the gems, unlocks and makes him active (the Shop's BUY is the same HeroUnlock purchase)", int(sm.call("get_currency", "gems")) == 100 and str(sm.data["roster"]["selectedHeroId"]) == HELL and not (tab.get("_unlock_row") as Control).visible and HeroUnlock.is_open(hell) and not HeroUnlock.for_sale(hell))
	(avatars.get_node("Avatar_%s" % ALD) as Button).pressed.emit()
	await _wait(6)
	(avatars.get_node("Avatar_%s" % HELL) as Button).pressed.emit()
	await _wait(6)


func test_bag() -> void:
	var bag: GearBag = tab.get("_bag") as GearBag
	var cells: Array[Node] = bag.find_children("Item_*", "GearCell", true, false)
	chk("the bag shows every item (9) as a cell", cells.size() == 9)
	chk("the first cells are the ones the hero wears, marked E", (cells[0] as GearCell).instance_id in [ids[3], ids[4]] and (cells[0].get_child(3) as Control).visible)
	chk("the other hero's weapon is marked with his initial", (bag.cell_for(ids[8]).get_child(3) as Control).visible and ((bag.cell_for(ids[8]).get_child(3) as Control).get_child(0) as Label).text == "A")
	bag.set_filter("WEAPON")
	chk("the WEAPON filter keeps weapons only (5)", bag.find_children("Item_*", "GearCell", true, false).size() == 5 or bag.find_children("Item_*", "GearCell", true, false).filter(func(c: Node) -> bool: return not c.is_queued_for_deletion()).size() == 5)
	bag.set_filter("ALL")
	chk("the merge dot shows: three iron katanas can be merged", (bag.merge_btn.get_child(bag.merge_btn.get_child_count() - 1) as Control).visible)
	tab.call("_on_slot_pressed", "RING")
	chk("a free slot switches the bag's filter to it", bag.filter == "RING")
	bag.set_filter("ALL")


func test_item_dialog() -> void:
	tab.call("_on_slot_pressed", "WEAPON")   # the worn weapon: its dialog, with UNEQUIP
	await _wait(8)
	var dlg: ItemDialog = _top("ItemDialog") as ItemDialog
	chk("a worn slot opens that item's dialog with UNEQUIP", dlg != null and dlg.instance_id == ids[3] and dlg.equip_btn.label.text == "UNEQUIP")
	dlg.equip_btn.pressed.emit()
	await _wait(8)
	chk("UNEQUIP empties the slot", str((im.call("get_equipped_map", HELL) as Dictionary).get("WEAPON", "")).is_empty() and ((tab.get("_stage") as HeroStage).gear["WEAPON"] as GearCell).instance_id.is_empty())
	tab.call("_open_item", ids[1])
	await _wait(8)
	dlg = _top("ItemDialog") as ItemDialog
	chk("a bag item the hero does not wear offers EQUIP", dlg != null and dlg.equip_btn.label.text == "EQUIP")
	dlg.equip_btn.pressed.emit()
	await _wait(8)
	chk("EQUIP puts it in its slot", str((im.call("get_equipped_map", HELL) as Dictionary).get("WEAPON", "")) == ids[1])
	tab.call("_open_item", ids[8])
	await _wait(8)
	dlg = _top("ItemDialog") as ItemDialog
	chk("an item the other hero wears says so, and the button takes it", dlg != null and dlg.equip_btn.label.text == "TAKE FROM ALDRIC VEYR")
	dlg.equip_btn.pressed.emit()
	await _wait(8)
	chk("it moves to this hero and leaves the other", str((im.call("get_equipped_map", HELL) as Dictionary).get("WEAPON", "")) == ids[8] and str((im.call("get_equipped_map", ALD) as Dictionary).get("WEAPON", "")).is_empty())
	tab.call("_open_item", ids[3])
	await _wait(8)
	dlg = _top("ItemDialog") as ItemDialog
	var deltas: Array[Node] = dlg.find_children("*", "Label", true, false).filter(func(l: Node) -> bool: return (l as Label).text.begins_with("+") or (l as Label).text.begins_with("-"))
	chk("a dialog compares with the worn item in the same slot (some +/- rows)", deltas.size() > 0)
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
	_close_all()
	await _wait(3)


func test_merge() -> void:
	var groups: Array[Dictionary] = GearInfo.merge_groups()
	chk("one group can be merged: the three R weapons", groups.size() == 1 and str(groups[0]["key"]) == "WEAPON|R" and (groups[0]["items"] as Array).size() == 3)
	im.call("equip_item", HELL, ids[1])   # the level 3 katana is worn: it is spent last
	groups = GearInfo.merge_groups()
	chk("the copies are ordered not worn first, then the lowest level", str(((groups[0]["items"] as Array)[0] as Dictionary)["instanceId"]) == ids[0] and str(((groups[0]["items"] as Array)[2] as Dictionary)["instanceId"]) == ids[1])
	tab.call("_open_merge")
	await _wait(10)
	var screen: MergeScreen = _top("MergeScreen") as MergeScreen
	chk("the merge screen offers the group and a MERGE button", screen != null and screen.merge_btn != null)
	var before: int = (im.call("get_inventory") as Array).size()
	screen._on_pick(ids[1], "WEAPON|R")
	chk("an item taken out leaves two: MERGE is locked", screen.picked.size() == 2 and screen.merge_btn.disabled)
	screen._on_pick(ids[1], "WEAPON|R")
	chk("put back: MERGE is open", screen.picked.size() == 3 and not screen.merge_btn.disabled)
	screen.merge_btn.pressed.emit()
	await _wait(8)
	var merged: Dictionary = {}
	for it: Dictionary in im.call("get_inventory"):
		if str(it["templateId"]) == "eq_katana_sr":
			merged = it
	chk("three R katanas became one SR katana at level 1", (im.call("get_inventory") as Array).size() == before - 2 and not merged.is_empty() and GearInfo.rank(merged) == "SR" and int(merged["level"]) == 1)
	chk("no katana is left", im.call("get_inventory").filter(func(i: Dictionary) -> bool: return str(i["templateId"]) == "eq_katana_r").is_empty())
	chk("the worn one came off", str((im.call("get_equipped_map", HELL) as Dictionary).get("WEAPON", "")).is_empty())
	chk("nothing left to merge: the screen says so", screen.merge_btn == null and GearInfo.merge_groups().is_empty())
	_close_all()
	await _wait(3)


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
	var shown: Array = [] if dlg == null else dlg.find_children("*", "Label", true, false).map(func(l: Label) -> String: return l.text)
	for v: Variant in (hero["story"] as Dictionary)["parts"] as Array:
		chk("the dialog tells: %s" % str((v as Dictionary)["title"]), shown.has(str((v as Dictionary)["title"])) and shown.has(str((v as Dictionary)["text"])))
	if dlg != null:
		var s: ScrollContainer = dlg.find_children("*", "ScrollContainer", true, false)[0] as ScrollContainer
		var card: Rect2 = (dlg.find_child("Card", true, false) as Control).get_global_rect()
		chk("the story scrolls and the card stays on the screen (%s in %s, bar %s)" % [card, dlg.get_global_rect(), s.get_v_scroll_bar().visible], s.get_v_scroll_bar().visible and dlg.get_global_rect().encloses(card))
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
