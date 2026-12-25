extends "res://tools/rig/buttons_screens_base.gd"
## The pages of the SHOP, one picture each: `-- <out dir>`.
func _groups() -> Array[String]: return ["shop"]

func g_shop() -> void:
	rich_save()
	sm.data["pityCounters"]["box_golden"] = 17
	var home: MainHome = await make_home("SHOP")
	var tab: ShopLootboxTab = home.shop_tab_host.get_child(0) as ShopLootboxTab
	tab.refresh(); await _wait(20)
	snap(1, "shop_s")
	tab.shrine.turn(1); await _wait(20)
	snap(2, "shop_a")
	tab.shrine.turn(1); tab.call("_open_box", "box_golden", "PRIMARY"); await _wait(30)
	snap(3, "shop_opened")
	var n: int = 4
	for p: String in ["HEROES", "KEYS", "REWARDS"]:
		tab.open_page(p); await _wait(14)
		snap(n, "shop_" + p.to_lower()); n += 1
	tab.open_page("CHESTS")
	tab.call("_show_rates", "box_golden"); await _wait(20)
	snap(7, "shop_rates")
	home.find_child("ChestRatesDialog", true, false).free()
	sm.data["currencies"]["goldenKeys"] = 12; sm.data["pityCounters"]["box_golden"] = 45
	tab.call("_open_ten", "box_golden", "PRIMARY"); await _wait(50)
	snap(8, "shop_ten")
	home.queue_free(); await _wait(4)
