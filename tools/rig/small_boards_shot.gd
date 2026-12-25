extends "res://tools/rig/buttons_screens_base.gd"
## The small boards over Home at any window size: the AFK chest (5 hours, empty, full, offline) and the "+" of the wallet (gold, gems, no ads left).
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/small_boards_shot.gd -- <out dir>


func _tag() -> String: return "small"
func _groups() -> Array[String]: return ["home"]


func g_home() -> void:
	rich_save()
	var home: MainHome = await make_home()
	home.call("_open_popup", "afk", "res://scenes/home/AFKChestPopup.tscn")
	await _wait(24)
	snap(1, "afk")
	var pop: Control = (home.get("_popups") as Dictionary)["afk"] as Control
	for s: Array in [[2, "afk_empty", 0], [3, "afk_full", 14 * 3600]]:
		(sm.data["afkRewards"] as Dictionary)["lastClaimTimestamp"] = int(sm.call("get_now_unix")) - int(s[2])
		mon.set("simulate_offline", int(s[0]) == 2)
		pop.call("refresh")
		await _wait(8)
		snap(int(s[0]), str(s[1]))
	mon.set("simulate_offline", false)
	pop.visible = false
	for cur: String in ["gold", "gems"]:
		home.call("_open_boost", cur)
		await _wait(24)
		snap(4 if cur == "gold" else 5, "boost_" + cur)
	var claims: Dictionary = {}
	for o: Dictionary in Economy.daily_ad_offers(): claims[str(o["id"])] = int(o["limitPerDay"])
	var ms: Dictionary = sm.data["adMilestones"]
	ms["dailyDayKey"] = str(sm.call("get_day_key", int(sm.call("get_now_unix")))); ms["dailyShopClaims"] = claims
	((home.get("_popups") as Dictionary)["boost"] as Control).call("refresh")
	await _wait(8)
	snap(6, "boost_none")
