extends "res://tools/rig/buttons_screens_base.gd"
## The harvest of a claim (Harvest), every second frame of each place that pays outside a fight.
##   godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/harvest_shot.gd -- <out dir> [afk boost daily pick quests goal entry feats keys rewards chest ten relief]


func _tag() -> String: return "harvest_" + "_".join(OS.get_cmdline_user_args().slice(1))
func _groups() -> Array[String]: return ["afk", "boost", "daily", "pick", "quests", "goal", "entry", "feats", "keys", "rewards", "chest", "ten", "relief"]


func _film(dir: String, n: int = 66) -> void:
	if DisplayServer.get_name() == "headless": await _wait(n); return
	DirAccess.make_dir_recursive_absolute("%s/%s" % [out, dir])
	for i: int in range(n):
		if i % 2 == 0: root.get_texture().get_image().save_png("%s/%s/f_%03d.png" % [out, dir, i / 2])
		await process_frame


func _home(tab: String = "HOME") -> MainHome:
	rich_save()
	mon.set("simulate_offline", false)
	return await make_home(tab)


func _popup(home: MainHome, key: String, path: String) -> Control:
	home.call("_open_popup", key, path)
	await _wait(20)
	return (home.get("_popups") as Dictionary)[key] as Control


func g_afk() -> void:
	var home: MainHome = await _home()
	var pop: Control = await _popup(home, "afk", "res://scenes/home/AFKChestPopup.tscn")
	pop.call("_on_claim")
	await _film("afk")


func g_boost() -> void:
	var home: MainHome = await _home()
	home.call("_open_boost", "gems")
	await _wait(20)
	var pop: AdBoostPopup = (home.get("_popups") as Dictionary)["boost"] as AdBoostPopup
	pop.set("_waiting", true)
	pop.call("_on_ad_rewarded", pop.get("_offer"))
	await _film("boost")


func g_daily() -> void:
	var home: MainHome = await _home()
	(sm.data["dailyLogin"] as Dictionary).merge({"currentDay": 14, "total": 13, "calendars": 1, "milestones": 1}, true)
	var pop: Control = await _popup(home, "daily", "res://scenes/home/DailyLoginPopup.tscn")
	pop.call("_claim", false)
	await _film("daily")


func g_pick() -> void:
	var home: MainHome = await _home()
	(sm.data["dailyLogin"] as Dictionary).merge({"currentDay": 28, "total": 27, "calendars": 1, "milestones": 2}, true)
	var pop: Control = await _popup(home, "daily", "res://scenes/home/DailyLoginPopup.tscn")
	pop.call("_claim", false, "RELIC")
	await _film("pick")


func g_quests() -> void:
	var home: MainHome = await _home()
	for t: Dictionary in DailyTasks.list(): DailyTasks.note(str(t["id"]), 99)
	var pop: Control = await _popup(home, "quests", "res://scenes/home/QuestsPopup.tscn")
	pop.call("_claim_chest", 0)
	await _film("quests", 24)
	pop.call("_claim_chest", 1)
	await _film("quests2", 80)


func g_goal() -> void:
	var home: MainHome = await _home()
	var pop: Control = await _popup(home, "quests", "res://scenes/home/QuestsPopup.tscn")
	for q: Dictionary in NextGoalBar.quests():
		if str(q["id"]) == "q_clear_10": pop.call("_claim_quest", q)
	await _film("goal")


func g_entry() -> void:
	var home: MainHome = await _home("ARCHIVE")
	(sm.data["archive"] as Dictionary)["met"] = {"enemy_gargoyle": true}
	var page := ArchiveEntry.new()
	home.popup_host.add_child(page)
	page.open_for("HEROES", "hero_aldric_veyr")
	await _wait(20)
	page.claim_btn.pressed.emit()
	await _film("entry")


func g_feats() -> void:
	var home: MainHome = await _home("ARCHIVE")
	home.call("_open_archive", "FEATS")
	await _wait(20)
	var page: ArchiveFeats = last_of(home.popup_host, "ArchiveFeats") as ArchiveFeats
	if page == null: page = home.popup_host.get_child(-1) as ArchiveFeats
	page.claim_btn.pressed.emit()
	await _film("feats")


func _shop(page: String) -> ShopLootboxTab:
	var home: MainHome = await _home("SHOP")
	(sm.data["currencies"] as Dictionary)["gems"] = 2600
	bus.emit_signal("currencies_updated", sm.call("get_currencies"))
	var tab: ShopLootboxTab = home.shop_tab_host.get_child(0) as ShopLootboxTab
	tab.open_page(page)
	await _wait(12)
	return tab


func g_keys() -> void:
	var tab: ShopLootboxTab = await _shop("KEYS")
	tab.call("_on_buy_keys", "normalKey", 5)
	await _film("keys")


func g_rewards() -> void:
	var tab: ShopLootboxTab = await _shop("REWARDS")
	var r: ShopRewards = tab.get("_rewards") as ShopRewards
	r.set("_pending", "ad_daily_key")
	r.call("_on_ad_rewarded", "ad_daily_key")
	await _film("rewards")


func g_chest() -> void:
	var tab: ShopLootboxTab = await _shop("CHESTS")
	tab.call("_open_box", tab.shrine.box_id, "FALLBACK")
	(root.find_child("ChestShow", true, false) as ChestShow).close()
	await _film("chest")


func g_ten() -> void:
	var tab: ShopLootboxTab = await _shop("CHESTS")
	tab.call("_open_ten", tab.shrine.box_id, "FALLBACK")
	await _wait(40)
	(root.find_child("ChestShow", true, false) as ChestShow).close()
	await _film("ten", 90)


func g_relief() -> void:
	var home: MainHome = await _home("HERO")
	(sm.data["currencies"] as Dictionary)["upgradeStones"] = maxi(0, int((im.call("get_upgrade_cost", ids["cleaver"]) as Dictionary)["upgradeStones"]) - 3)
	var up := UpgradeScreen.new()
	home.popup_host.add_child(up)
	up.open_for(str(ids["cleaver"]))
	await _wait(24)
	up.set("_pending_relief", up.instance_id)
	up.call("_on_ad_rewarded", "upgrade_relief_pack")
	await _film("relief")
