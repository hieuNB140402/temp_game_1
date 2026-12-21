extends SceneTree
## Demo capture of the redesign's Phase 1 (PLAN Task 19.1), run on a copy:
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s res://tools/rig/redesign_shot.gd -- <out dir> <scenes: sheet,hero,hero_locked,item,merge,shop,battle>
## sheet: the 20 items (rows = slots, columns = ranks, the merge chain between them); hero: the Hero tab with every rank in the bag;
## hero_locked: a new save (only Aldric open, the samurai locked); item / merge: the dialog and the merge screen; shop: the two chests;
## battle: one frame per enemy rank (B Gargoyle, A Malvok, S Veyrath).

var out: String = ""
var sm: Node
var im: Node
var dm: Node


func _snap(name: String) -> void:
	root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, name])


func _wait(n: int) -> void:
	for i: int in range(n): await process_frame


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	var which: PackedStringArray = (args[1] if args.size() > 1 else "sheet,hero,hero_locked,item,merge,shop,battle").split(",")
	DirAccess.make_dir_recursive_absolute(out)
	await _wait(2)
	sm = root.get_node("SaveManager"); im = root.get_node("InventoryManager"); dm = root.get_node("DataManager")
	sm.save_path = "user://redesign_shot_tmp.dat"
	sm.reset_save()
	sm.data["currencies"]["gold"] = 123456; sm.data["currencies"]["gems"] = 4200; sm.data["currencies"]["standardKeys"] = 5; sm.data["currencies"]["goldenKeys"] = 2
	for s: String in which:
		match s:
			"sheet": await sheet()
			"hero": await hero(false)
			"hero_locked": await hero(true)
			"item": await item_dialog()
			"merge": await merge_screen()
			"shop": await shop()
			"battle": await battle()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://redesign_shot_tmp.dat"))
	print("DONE")
	quit()


## The 20 items on one page.
func sheet() -> void:
	var bg := ColorRect.new()
	bg.color = Color("14161e")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(bg)
	var title := Label.new()
	title.text = "THE 20 ITEMS   (stats are TEMPORARY)"
	title.position = Vector2(40.0, 28.0)
	UiKit.style_label(title, 40, UiKit.GOLD, 8)
	bg.add_child(title)
	var sub := Label.new()
	sub.text = "3 identical items merge into the next rank of the same slot, at level 1"
	sub.position = Vector2(40.0, 84.0)
	UiKit.style_label(sub, 26, UiTokens.TEXT_MUTED, 4)
	bg.add_child(sub)
	var by_slot: Dictionary = {}
	for e: Dictionary in dm.call("get_all_equipment"):
		if not by_slot.has(str(e["slot"])): by_slot[str(e["slot"])] = []
		(by_slot[str(e["slot"])] as Array).append(e)
	var y: float = 140.0
	for slot: String in ["WEAPON", "ARMOR", "RING", "TALISMAN"]:
		var tag := Label.new()
		tag.text = slot
		tag.position = Vector2(40.0, y)
		UiKit.style_label(tag, 26, UiKit.CREAM, 5)
		bg.add_child(tag)
		var x: float = 34.0
		for i: int in range((by_slot[slot] as Array).size()):
			var e: Dictionary = (by_slot[slot] as Array)[i] as Dictionary
			var item: Dictionary = {"instanceId": "", "templateId": str(e["id"]), "level": 1}
			var cell := GearCell.new()
			cell.position = Vector2(x + 8.0, y + 40.0)
			cell.size = Vector2(150.0, 150.0)
			cell.mouse_filter = Control.MOUSE_FILTER_IGNORE
			bg.add_child(cell)
			cell.set_item(item, "", "")
			var nm := Label.new()
			nm.text = str(e["name"])
			nm.position = Vector2(x, y + 194.0)
			nm.size = Vector2(176.0, 56.0)
			nm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			UiKit.style_label(nm, 21, RankStyle.gear_color(str(e["rank"])).lightened(0.3), 4)
			bg.add_child(nm)
			var rows: Array[String] = []
			for r: Dictionary in GearInfo.rows(item):
				rows.append("%s %s%s" % [str(r["label"]), "+" if bool(r["passive"]) else "", GearInfo.fmt(str(r["kind"]), float(r["value"]))])
			var st := Label.new()
			st.text = "\n".join(rows)
			st.position = Vector2(x, y + 250.0)
			st.size = Vector2(176.0, 60.0)
			st.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			UiKit.style_label(st, 17, UiTokens.TEXT_MUTED, 3)
			bg.add_child(st)
			if i < 4:
				var ar := Label.new()
				ar.text = "x3 >"
				ar.position = Vector2(x + 150.0, y + 100.0)
				UiKit.style_label(ar, 20, UiKit.GOLD, 4)
				bg.add_child(ar)
			x += 200.0
		y += 438.0
	await _wait(12)
	_snap("sheet_20_items")
	bg.queue_free()
	await _wait(2)


func _full_bag() -> Array[String]:
	var ids: Array[String] = []
	for e: Dictionary in dm.call("get_all_equipment"):
		ids.append(str((im.call("add_equipment_instance", str(e["id"]), 1 + ids.size() % 7, false) as Dictionary)["instanceId"]))
	for k: int in range(3):
		ids.append(str((im.call("add_equipment_instance", "eq_iron_katana", 1 + k, false) as Dictionary)["instanceId"]))
	return ids


func _home(tab: String) -> MainHome:
	var home: MainHome = load("res://scenes/home/MainHome.tscn").instantiate() as MainHome
	root.add_child(home)
	await _wait(20)
	home.switch_tab(tab)
	await _wait(14)
	return home


func hero(locked: bool) -> void:
	sm.reset_save()
	sm.data["currencies"]["gold"] = 123456; sm.data["currencies"]["gems"] = 4200
	if not locked:
		sm.data["roster"]["unlockedHeroes"] = ["hero_aldric_veyr", "hero_hellfire_samurai"]
		var ids: Array[String] = _full_bag()
		for k: int in [3, 7, 14, 16]:   # an SS weapon, an S armor, an SSS ring, an SR talisman
			im.call("equip_item", "hero_aldric_veyr", ids[k])
	var home: MainHome = await _home("HERO")
	var tab: HeroGearTab = home.hero_tab_host.get_child(0) as HeroGearTab
	if locked:
		tab.call("_on_avatar", "hero_hellfire_samurai")
		await _wait(12)
	_snap("hero_locked" if locked else "hero_full_bag")
	home.queue_free()
	await _wait(3)


func item_dialog() -> void:
	sm.reset_save()
	sm.data["roster"]["unlockedHeroes"] = ["hero_aldric_veyr", "hero_hellfire_samurai"]
	var ids: Array[String] = _full_bag()
	im.call("equip_item", "hero_aldric_veyr", ids[1])
	var home: MainHome = await _home("HERO")
	var tab: HeroGearTab = home.hero_tab_host.get_child(0) as HeroGearTab
	tab.call("_open_item", ids[3])   # the SS odachi, compared with the worn SR cleaver
	await _wait(16)
	_snap("item_dialog_SS")
	home.queue_free()
	await _wait(3)


func merge_screen() -> void:
	sm.reset_save()
	_full_bag()
	var home: MainHome = await _home("HERO")
	var tab: HeroGearTab = home.hero_tab_host.get_child(0) as HeroGearTab
	tab.call("_open_merge")
	await _wait(16)
	_snap("merge_screen")
	home.queue_free()
	await _wait(3)


func shop() -> void:
	sm.reset_save()
	sm.data["currencies"]["gold"] = 123456; sm.data["currencies"]["gems"] = 4200; sm.data["currencies"]["standardKeys"] = 5; sm.data["currencies"]["goldenKeys"] = 2
	sm.data["pityCounters"]["box_golden"] = 17
	var home: MainHome = await _home("SHOP")
	var tab: Node = home.shop_tab_host.get_child(0)
	tab.call("_open_box", "box_golden", "PRIMARY")
	await _wait(10)
	_snap("shop_chests")
	home.queue_free()
	await _wait(3)


func battle() -> void:
	for pair: Array in [["enemy_gargoyle", "B"], ["enemy_malvok", "A"], ["enemy_veyrath", "S"]]:
		sm.reset_save()
		var em: Node = root.get_node("ExpeditionManager")
		em.call("start_stage_expedition", 1, 1)
		em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
		(em.get("nodes") as Array)[0]["enemyId"] = str(pair[0])
		var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
		root.add_child(sc); current_scene = sc
		var fsm: BattleFSM = null
		await _wait(45)
		for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
		var g: int = 0
		while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 900:
			await process_frame
			g += 1
		await _wait(20)
		_snap("battle_rank_%s_%s" % [str(pair[1]), str(pair[0]).replace("enemy_", "")])
		sc.queue_free()
		await _wait(4)
