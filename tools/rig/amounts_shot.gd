extends "res://tools/rig/buttons_screens_base.gd"
## Every screen that shows an amount of a resource, with a large wallet (1,250,000 Gold, 14,444 Gems, 1,250 stones, 2,388 Hell Ember), at any window size.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/amounts_shot.gd -- <out dir> [home shop gear skills event end]


func _tag() -> String: return "am_" + "_".join(OS.get_cmdline_user_args().slice(1))
func _groups() -> Array[String]: return ["home", "shop", "gear", "skills", "event", "end"]


func snap(num: int, shot_name: String) -> void:   # at the window's own size
	_cut_audit(shot_name)
	if DisplayServer.get_name() != "headless": root.get_viewport().get_texture().get_image().save_png("%s/%02d_%s.png" % [out, num, shot_name])


func wallet() -> void:
	rich_save()
	(sm.data["currencies"] as Dictionary).merge({"gold": 1250000, "gems": 14444, "upgradeStones": 1250, "hellEmber": 2388, "standardKeys": 1250, "goldenKeys": 3}, true)
	sm.call("save_game")
	bus.emit_signal("currencies_updated", sm.call("get_currencies"))


func _pop(home: MainHome, key: String, path: String) -> Control:
	home.call("_open_popup", key, path)
	await _wait(24)
	return (home.get("_popups") as Dictionary).get(key) as Control


func g_home() -> void:
	wallet()
	var home: MainHome = await make_home()
	snap(1, "home")
	var p: Control = await _pop(home, "daily", "res://scenes/home/DailyLoginPopup.tscn"); snap(2, "daily"); p.visible = false
	p = await _pop(home, "quests", "res://scenes/home/QuestsPopup.tscn"); snap(3, "quests"); p.visible = false
	p = await _pop(home, "afk", "res://scenes/home/AFKChestPopup.tscn"); snap(4, "afk"); p.visible = false
	home.call("_open_boost", "gold"); await _wait(24); snap(5, "boost")


func g_shop() -> void:
	wallet()
	var home: MainHome = await make_home()
	home.switch_tab("SHOP"); await _wait(16)
	var tab: ShopLootboxTab = home.shop_tab_host.get_child(0) as ShopLootboxTab
	snap(10, "shop")
	var i: int = 11
	for pg: String in ["HEROES", "KEYS", "REWARDS"]:
		tab.open_page(pg); await _wait(12); snap(i, "shop_" + pg.to_lower()); i += 1


func g_gear() -> void:
	wallet()
	var tab: HeroGearTab = hero_tab(await make_home("HERO"))
	tab.call("_open_upgrade", ids["katana_d"]); await _wait(22); snap(20, "upgrade")
	last_of(current_scene, "UpgradeScreen").queue_free(); await _wait(4)
	tab.open_relic_slot(0); await _wait(20)
	var pop: RelicPopup = last_of(current_scene, "RelicPopup") as RelicPopup
	pop._on_pick("rl_serrated_tsuba"); await _wait(6); snap(21, "relic")


func g_skills() -> void:
	wallet()
	var home: MainHome = await make_home()
	home.call("_open_skill_tree"); await _wait(18)
	var pop: Node = last_of(home.popup_host, "SkillTreePopup")
	pop.set("_sel", "n_pierce"); pop.call("_refresh"); await _wait(8); snap(30, "skill_unlock")
	pop.set("_sel", "n_ram"); pop.call("_refresh"); await _wait(8); snap(31, "skill_level")


func g_event() -> void:
	wallet()
	for sd: int in range(1, 300):
		var tr: TreasureRun = TreasureRun.begin(3, sd)
		var id: String = ""
		for row: Variant in tr.rows():
			for nd: Variant in row as Array:
				if str((nd as Dictionary)["type"]) == "MERCHANT": id = str((nd as Dictionary)["id"])
		TreasureRun.store()["run"] = {}
		if id.is_empty(): continue
		em.call("start_treasure", 3, sd)
		var sc: Node = await make_battle(48, false); await _wait(20)
		var run: TreasureRun = em.get("treasure") as TreasureRun; run.bag()["gold"] = 1250
		for row: Variant in run.rows():
			for nd: Variant in row as Array:
				if ((nd as Dictionary)["links"] as Array).has(id): run.run["pos"] = str((nd as Dictionary)["id"]); run.run["pending"] = ""
		TreasureOverlay.show_map(overlay(sc)); await _wait(16)
		(sc.find_child("MapNode_" + id.replace(":", "_"), true, false) as Button).pressed.emit(); await _wait(60)
		snap(40, "merchant")
		return


func g_end() -> void:
	wallet()
	em.call("start_stage_expedition", 2, 2)
	var last: int = (em.get("nodes") as Array).size() - 1
	em.set("node_index", last); em.set("contract_prompted_for_node", last)
	((em.get("nodes") as Array)[last] as Dictionary)["enemyId"] = "enemy_malvok"
	var hud: BattleHUD = battle_hud(await make_battle(40, true))
	hud.fsm.enemy_hp = 0; hud.fsm._enter_post_action_check()
	await _wait(120); snap(50, "won")
