extends "res://tools/rig/buttons_screens_base.gd"
## Phase 4A captures, part A: the Home hub, its popups and the Shop tab (01..19).
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/buttons_screens_a.gd -- <out dir> [home popups shop]
##   01 home, 02 home_stage_first (the left arrow at the first stage), 03 home_stage_last (the right arrow at the newest stage, no CURSED tab),
##   04 settings, 05 settings_60fps (the other FPS choice picked), 06 daily, 07 daily_claimed (CLAIM and x2 greyed), 08 quests,
##   09 afk, 10 afk_empty (CLAIM greyed), 11 adboost_gold, 12 adboost_none (no ads left), 13 adboost_offline,
##   14 shop_top, 15 shop_middle, 16 shop_bottom, 17 shop_top_poor (empty wallet), 18 shop_bottom_poor, 19 shop_bottom_offline,
##   20 shop_middle_poor (the Samurai's BUY with too few Gems)


func _tag() -> String: return "a"


func _groups() -> Array[String]: return ["home", "popups", "shop"]


func g_home() -> void:
	rich_save()
	var home: MainHome = await make_home()
	snap(1, "home")
	var prog: Dictionary = sm.data["progression"]
	prog["selectedChapter"] = 1; prog["selectedStage"] = 1
	home.call("_refresh_hero_and_stage")
	await _wait(10)
	snap(2, "home_stage_first")
	prog["selectedChapter"] = 2; prog["selectedStage"] = 2
	home.call("_refresh_hero_and_stage")
	await _wait(10)
	snap(3, "home_stage_last")
	prog["selectedChapter"] = 1; prog["selectedStage"] = 5
	home.call("_refresh_hero_and_stage")
	HomeModals.open(home.settings_modal)
	await _wait(24)
	snap(4, "settings")
	if not press(home.settings_modal, "60 FPS"): missing("settings 60 FPS choice")
	await _wait(10)
	snap(5, "settings_60fps")
	press(home.settings_modal, "30 FPS")
	Engine.max_fps = 0
	HomeModals.close(home.settings_modal)
	await _wait(14)


func _open(home: MainHome, key: String, path: String) -> Control:
	home.call("_open_popup", key, path)
	await _wait(24)
	return (home.get("_popups") as Dictionary).get(key) as Control


func g_popups() -> void:
	rich_save()
	var home: MainHome = await make_home()
	var now: int = int(sm.call("get_now_unix"))
	var day: String = str(sm.call("get_day_key", now))
	var pop: Control = await _open(home, "daily", "res://scenes/home/DailyLoginPopup.tscn")
	snap(6, "daily")
	(sm.data["dailyLogin"] as Dictionary)["lastClaimDayKey"] = day
	pop.call("refresh")
	await _wait(8)
	snap(7, "daily_claimed")
	pop.visible = false
	pop = await _open(home, "quests", "res://scenes/home/QuestsPopup.tscn")
	var ms: Dictionary = sm.data["adMilestones"]
	ms["weeklyAdsWatched"] = 1   # the Patron's Boon quest (3 ads) stays locked: a claimed, three claimable and a locked row
	pop.call("refresh")
	await _wait(8)
	snap(8, "quests")
	pop.visible = false
	pop = await _open(home, "afk", "res://scenes/home/AFKChestPopup.tscn")
	snap(9, "afk")
	(sm.data["afkRewards"] as Dictionary)["lastClaimTimestamp"] = int(sm.call("get_now_unix"))
	pop.call("refresh")
	await _wait(8)
	snap(10, "afk_empty")
	pop.visible = false
	await _wait(6)
	home.call("_open_boost", "gold")
	await _wait(24)
	snap(11, "adboost_gold")
	var claims: Dictionary = {}
	for o: Dictionary in Economy.daily_ad_offers(): claims[str(o["id"])] = int(o["limitPerDay"])
	ms["dailyDayKey"] = day; ms["dailyShopClaims"] = claims
	var boost: Control = (home.get("_popups") as Dictionary).get("boost") as Control
	boost.call("refresh")
	await _wait(8)
	snap(12, "adboost_none")
	ms["dailyShopClaims"] = {}
	mon.set("simulate_offline", true)
	boost.call("refresh")
	await _wait(8)
	snap(13, "adboost_offline")
	mon.set("simulate_offline", false)
	boost.visible = false


func _shop(home: MainHome) -> ShopLootboxTab:
	home.switch_tab("SHOP")
	await _wait(16)
	return home.shop_tab_host.get_child(0) as ShopLootboxTab


## `at`: "top", "middle" (the heroes block) or "bottom".
func _scroll_shop(tab: ShopLootboxTab, at: String) -> void:
	var sc: ScrollContainer = tab.scroll
	match at:
		"top": sc.scroll_vertical = 0
		"middle":
			var block: Control = tab.find_child("HeroesBlock", true, false) as Control
			if block == null: missing("HeroesBlock")
			else: sc.scroll_vertical = int(block.position.y + (sc.get_child(0) as Control).position.y) - 10
		"bottom": sc.scroll_vertical = 100000
	await _wait(8)


func g_shop() -> void:
	rich_save()
	var home: MainHome = await make_home()
	var tab: ShopLootboxTab = await _shop(home)
	await _scroll_shop(tab, "top")
	snap(14, "shop_top")
	tab.call("_show_rates", "box_golden")
	await _wait(12)
	snap(45, "shop_rates")
	home.find_child("ChestRatesDialog", true, false).queue_free()
	sm.data["currencies"]["goldenKeys"] = 12
	sm.data["pityCounters"]["box_golden"] = 45
	tab.call("_open_ten", "box_golden", "PRIMARY")
	await _wait(40)
	snap(46, "shop_ten")
	home.find_child("ChestTenDialog", true, false).queue_free()
	await _wait(12)
	snap(47, "shop_after_ten")
	await _scroll_shop(tab, "middle")
	snap(15, "shop_middle")
	await _scroll_shop(tab, "bottom")
	snap(16, "shop_bottom")
	mon.set("simulate_offline", true)
	tab.refresh()
	await _wait(10)
	snap(19, "shop_bottom_offline")
	mon.set("simulate_offline", false)
	home.queue_free()
	await _wait(4)
	rich_save()   # an empty wallet, the A chest's free ad on its cooldown, today's free rewards taken
	var cur: Dictionary = sm.data["currencies"]
	cur["gold"] = 40; cur["gems"] = 5; cur["standardKeys"] = 0; cur["goldenKeys"] = 0
	var now: int = int(sm.call("get_now_unix"))
	var ms: Dictionary = sm.data["adMilestones"]
	ms["boxAdHistory"] = {"box_standard": {"dayKey": str(sm.call("get_day_key", now)), "count": 1, "lastTs": now - 600}}
	ms["weeklyAdsWatched"] = 1; ms["claimedWeeklyTiers"] = []
	ms["dailyShopClaims"] = {"ad_daily_gold": 3}; ms["dailyDayKey"] = str(sm.call("get_day_key", now))
	home = await make_home()
	tab = await _shop(home)
	await _scroll_shop(tab, "top")
	snap(17, "shop_top_poor")
	await _scroll_shop(tab, "middle")
	snap(20, "shop_middle_poor")
	await _scroll_shop(tab, "bottom")
	snap(18, "shop_bottom_poor")
