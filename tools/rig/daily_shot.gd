extends "res://tools/rig/buttons_screens_base.gd"
## The Daily Login calendar, its day 28 choice and the daily tasks: godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/daily_shot.gd -- <out dir>


func _tag() -> String: return "daily"
func _groups() -> Array[String]: return ["daily"]


func _login(day: int, total: int, taken: int, calendars: int = 0) -> void:
	sm.data["dailyLogin"] = {"currentDay": day, "lastClaimDayKey": "", "lastClaimTimestamp": 0, "total": total, "calendars": calendars, "milestones": taken}


func g_daily() -> void:
	rich_save()
	sm.data["dailyTasks"] = {"day": str(sm.call("get_day_key", int(sm.call("get_now_unix")))), "ids": ["win_fights", "perfect", "stagger", "mode_win", "afk"], "counts": {"win_fights": 5, "perfect": 5, "stagger": 1, "mode_win": 1, "afk": 1}, "claimed": [0]}
	_login(10, 9, 1)
	var home: MainHome = await make_home()
	snap(1, "home")
	var pops: Dictionary = home.get("_popups") as Dictionary
	home.call("_open_popup", "daily", "res://scenes/home/DailyLoginPopup.tscn")
	await _wait(24)
	snap(2, "day10")
	var pop: Control = pops["daily"] as Control
	(pop.get("claim_btn") as Button).pressed.emit()
	await _wait(20)
	snap(3, "claimed")
	_login(1, 0, 0)
	pop.call("refresh")
	await _wait(8)
	snap(9, "day1")
	_login(28, 100, 4)
	pop.call("refresh")
	await _wait(8)
	snap(4, "day28")
	(pop.get("claim_btn") as Button).pressed.emit()
	await _wait(24)
	snap(5, "pick")
	(pop.find_child("GEAR", true, false) as Button).pressed.emit()
	await _wait(6)
	snap(10, "pick_lit")
	(pop.find_child("TakeBtn", true, false) as Button).pressed.emit()
	await _wait(10)
	snap(6, "after")
	pop.visible = false
	home.call("_open_quests", "TODAY")
	await _wait(24)
	snap(7, "tasks")
	(pops["quests"] as Control).call("open_page", "MILESTONES")
	await _wait(10)
	snap(8, "milestones")
