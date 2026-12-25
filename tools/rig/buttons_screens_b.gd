extends "res://tools/rig/buttons_screens_base.gd"
## Phase 4A captures, part B: the Hero tab, the gear dialogs and screens, the skill tree and the Relics (21..45).
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/buttons_screens_b.gd -- <out dir> [hero items skills]
##   21 hero_tab (ALL chip picked, a free talisman slot, UPGRADE / MERGE), 22 hero_tab_weapon (the WEAPON chip picked),
##   23 hero_samurai_locked (UNLOCK greyed for lack of Gems), 24 hero_samurai_unlockable (UNLOCK ready), 25 hero_samurai_offline (the trial ad off),
##   26 item_dialog_equip (compared with what is worn), 27 item_dialog_worn (UNEQUIP), 28 item_dialog_taken (worn by the Samurai),
##   29 upgrade_screen, 30 upgrade_short (UPGRADE greyed + the relief ad), 31 upgrade_maxed, 32 merge_screen, 33 stats_dialog,
##   34 skill_tree, 35 skill_ready (UNLOCK), 36 skill_locked (UNLOCK greyed with its reason), 37 skill_equipped (UNEQUIP), 38 skill_unequipped (EQUIP),
##   39 skill_full (LOADOUT FULL greyed), 40 skill_tree_samurai, 41 relic_popup, 42 relic_popup_end (the Relics not found yet)


func _tag() -> String: return "b"


func _groups() -> Array[String]: return ["hero", "items", "skills"]


func _bag(tab: HeroGearTab) -> GearBag:
	return (tab.get("_drawer") as BagDrawer).bag


func g_hero() -> void:
	rich_save()
	var home: MainHome = await make_home("HERO")
	var tab: HeroGearTab = hero_tab(home)
	snap(21, "hero_tab")
	tab.open_bag()
	_bag(tab).set_filter("WEAPON")
	await _wait(10)
	snap(22, "hero_tab_weapon")
	_bag(tab).set_filter("ALL")
	tab.put_bag_away()
	tab.call("_open_picker")
	await _wait(14)
	snap(23, "hero_list")
	_dialog_of(tab, "HeroPicker").call("close")
	sm.data["currencies"]["gems"] = 3000
	mon.set("simulate_offline", true)
	tab.call("_open_picker")
	await _wait(14)
	snap(24, "hero_list_gems_offline")
	_dialog_of(tab, "HeroPicker").call("close")
	mon.set("simulate_offline", false)
	tab.call("_activate_trial_hero", "hero_hellfire_samurai")
	await _wait(14)
	snap(25, "hero_on_trial")
	tab.call("_open_picker")
	await _wait(14)
	snap(29, "hero_list_trial")


func _dialog_of(tab: HeroGearTab, cls: String) -> Node:
	return last_of(GearInfo.popup_host(tab), cls)


func _close(n: Node) -> void:
	if n != null and n.has_method("close"): n.call("close")
	await _wait(6)


func g_items() -> void:
	rich_save()
	var home: MainHome = await make_home("HERO")
	var tab: HeroGearTab = hero_tab(home)
	var d: Node
	tab.call("_open_item", ids["shroud"])
	await _wait(22)
	snap(26, "item_dialog_equip")
	d = _dialog_of(tab, "ItemDialog"); await _close(d)
	tab.call("_open_item", ids["cleaver"])
	await _wait(22)
	snap(27, "item_dialog_worn")
	d = _dialog_of(tab, "ItemDialog"); await _close(d)
	tab.call("_open_item", ids["loop"])
	await _wait(22)
	snap(28, "item_dialog_bag")
	d = _dialog_of(tab, "ItemDialog"); await _close(d)
	tab.call("_open_upgrade", ids["katana_c"])
	await _wait(22)
	snap(29, "upgrade_screen")
	var up: Node = _dialog_of(tab, "UpgradeScreen")
	up.call("_select", ids["haori_s"])   # level 26: the stones fall short by 8, so UPGRADE greys and the relief ad shows
	await _wait(10)
	snap(30, "upgrade_short")
	up.call("_select", ids["maxed"])
	await _wait(10)
	snap(31, "upgrade_maxed")
	await _close(up)
	tab.call("_open_merge")
	await _wait(22)
	snap(32, "merge_screen")
	await _close(_dialog_of(tab, "MergeScreen"))
	tab.call("_on_stats_pressed")
	await _wait(22)
	snap(33, "stats_dialog")
	await _close(_dialog_of(tab, "StatsDialog"))
	tab.set("_viewed_hero_id", "hero_hellfire_samurai")
	tab.call("_on_story_pressed")
	await _wait(22)
	snap(40, "story_dialog")
	(_dialog_of(tab, "StoryDialog").find_children("*", "ScrollContainer", true, false)[0] as ScrollContainer).scroll_vertical = 9999
	await _wait(6)
	snap(41, "story_dialog_end")
	await _close(_dialog_of(tab, "StoryDialog"))
	for i: int in range(2):
		tab.set("_viewed_hero_id", ["hero_aldric_veyr", "hero_althea_cineris"][i])
		tab.call("_on_story_pressed")
		await _wait(22)
		snap(42 + i, "story_dialog_%s" % ["aldric", "althea"][i])
		await _close(_dialog_of(tab, "StoryDialog"))


func _tree(home: MainHome) -> Node:
	home.call("_open_skill_tree")
	await _wait(18)
	return last_of(home.popup_host, "SkillTreePopup")


func _pick(pop: Node, node_id: String) -> void:
	pop.set("_sel", node_id)
	pop.call("_refresh")
	await _wait(8)


func g_skills() -> void:
	rich_save()
	var home: MainHome = await make_home()
	var pop: Node = await _tree(home)
	snap(34, "skill_tree")
	await _pick(pop, "n_pierce")
	snap(35, "skill_ready")
	await _pick(pop, "n_shieldslam")
	snap(36, "skill_locked")
	await _pick(pop, "n_ram")
	snap(37, "skill_equipped")
	root.get_node("SkillTreeManager").call("toggle_equip", "hero_aldric_veyr", "sk_aldric_ram")
	await _pick(pop, "n_ram")
	snap(38, "skill_unequipped")
	pop.call("_on_close")
	await _wait(6)
	rich_save()   # seven skills open and a loadout of six
	var cur: Dictionary = sm.data["currencies"]
	cur["hellEmber"] = 1000; cur["gold"] = 30000
	var stm: Node = root.get_node("SkillTreeManager")
	for n: String in ["n_pierce", "n_shieldslam", "n_combo", "n_quake", "n_bulwark"]: stm.call("unlock", "hero_aldric_veyr", n)
	pop = await _tree(home)
	await _pick(pop, "n_bulwark")
	snap(39, "skill_full")
	pop.call("_on_close")
	await _wait(6)
	rich_save({"both_heroes": true})
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	home.call("_refresh_hero_and_stage")
	pop = await _tree(home)
	await _pick(pop, "n_wave")
	snap(40, "skill_tree_samurai")
	pop.call("_on_close")
	await _wait(6)
	rich_save()
	home.queue_free()
	await _wait(4)
	home = await make_home("HERO")
	var tab: HeroGearTab = hero_tab(home)
	tab.open_relic_slot(0)
	await _wait(22)
	snap(41, "relic_popup")
	var rp: Node = _dialog_of(tab, "RelicPopup")
	var sc: Array[Node] = rp.find_children("*", "ScrollContainer", true, false)
	if sc.is_empty(): missing("relic popup scroll")
	else: (sc[0] as ScrollContainer).scroll_vertical = 100000
	await _wait(8)
	snap(42, "relic_popup_end")
	rp.call("_on_close")
	await _wait(6)
