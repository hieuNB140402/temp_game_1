extends SceneTree
## Capture of the Shop tab (Phase 3), run on a copy under Xvfb:
##   godot --path <copy> --resolution 540x960 --fixed-fps 30 -s res://tools/rig/shop_shot.gd -- <out dir> [scenes: top,middle,bottom,opened,poor]
## A mid-game save: gold 12,000, gems 900, 3 normal keys, 1 special key, the S chest's pity at 17, the Hellfire Samurai not yet bought.
## top / middle / bottom: the page scrolled to the chests, the heroes and keys, the free rewards; opened: after one S chest opening (the
## strip shows the item); poor: an empty wallet (every price greyed) and the A chest's free ad on its cooldown.

var out: String = ""
var sm: Node
var im: Node


func _snap(name: String) -> void:
	root.get_viewport().get_texture().get_image().save_png("%s/shop_%s.png" % [out, name])


func _wait(n: int) -> void:
	for i: int in range(n): await process_frame


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	var which: PackedStringArray = (args[1] if args.size() > 1 else "top,middle,bottom,opened,poor").split(",")
	DirAccess.make_dir_recursive_absolute(out)
	await _wait(2)
	sm = root.get_node("SaveManager"); im = root.get_node("InventoryManager")
	sm.save_path = "user://shop_shot_tmp.dat"
	for s: String in which:
		match s:
			"top", "middle", "bottom": await page(s)
			"opened": await opened()
			"poor": await poor()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://shop_shot_tmp.dat"))
	print("DONE")
	quit()


func _mid_game() -> void:
	sm.reset_save()
	sm.data["currencies"]["gold"] = 12000; sm.data["currencies"]["gems"] = 900
	sm.data["currencies"]["standardKeys"] = 3; sm.data["currencies"]["goldenKeys"] = 1
	sm.data["pityCounters"]["box_golden"] = 17
	var tiers: Array[Dictionary] = Economy.weekly_ad_tiers()   # the weekly bonus: the first tier taken, the second open
	sm.data["adMilestones"]["weeklyAdsWatched"] = int(tiers[1]["ads"]); sm.data["adMilestones"]["claimedWeeklyTiers"] = [int(tiers[0]["ads"])]


func _shop() -> MainHome:
	var home: MainHome = load("res://scenes/home/MainHome.tscn").instantiate() as MainHome
	root.add_child(home)
	await _wait(20)
	home.switch_tab("SHOP")
	await _wait(14)
	return home


## `at` scrolls to a block: "top", "middle" (heroes), "bottom" (the end).
func _scroll_to(home: MainHome, at: String) -> void:
	var tab: ShopLootboxTab = home.shop_tab_host.get_child(0) as ShopLootboxTab
	var sc: ScrollContainer = tab.scroll
	match at:
		"top": sc.scroll_vertical = 0
		"middle": sc.scroll_vertical = int((tab.find_child("HeroesBlock", true, false) as Control).position.y + (sc.get_child(0) as Control).position.y) - 10
		"bottom": sc.scroll_vertical = 100000
	await _wait(6)


func page(at: String) -> void:
	_mid_game()
	var home: MainHome = await _shop()
	await _scroll_to(home, at)
	_snap(at)
	home.queue_free()
	await _wait(3)


func opened() -> void:
	_mid_game()
	var home: MainHome = await _shop()
	var tab: ShopLootboxTab = home.shop_tab_host.get_child(0) as ShopLootboxTab
	tab.call("_open_box", "box_golden", "PRIMARY")
	await _wait(20)
	_snap("opened")
	home.queue_free()
	await _wait(3)


func poor() -> void:
	sm.reset_save()
	sm.data["currencies"]["gold"] = 40; sm.data["currencies"]["gems"] = 5
	sm.data["currencies"]["standardKeys"] = 0; sm.data["currencies"]["goldenKeys"] = 0
	sm.data["adMilestones"]["boxAdHistory"] = {"box_standard": {"dayKey": str(sm.call("get_day_key", int(sm.call("get_now_unix")))), "count": 1, "lastTs": int(sm.call("get_now_unix")) - 600}}
	sm.data["adMilestones"]["weeklyAdsWatched"] = 1
	sm.data["adMilestones"]["dailyShopClaims"] = {"ad_daily_gold": 1}; sm.data["adMilestones"]["dailyDayKey"] = str(sm.call("get_day_key", int(sm.call("get_now_unix"))))
	var home: MainHome = await _shop()
	await _scroll_to(home, "top")
	_snap("poor_top")
	await _scroll_to(home, "bottom")
	_snap("poor_bottom")
	home.queue_free()
	await _wait(3)
