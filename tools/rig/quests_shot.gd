extends "res://tools/rig/buttons_screens_base.gd"
## The QUESTS screen at any window size: 1 a new day, 2 three tasks done and the second chest waiting, 3 its milestones in sight, 4 everything taken.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/quests_shot.gd -- <out dir>


func _groups() -> Array[String]: return ["quests"]


func g_quests() -> void:
	rich_save()
	(sm.data["adMilestones"] as Dictionary)["weeklyAdsWatched"] = 1
	var home: MainHome = await make_home("HOME")
	home.call("_open_quests", "TODAY")
	await _wait(16)
	snap(1, "quests_new")
	var t: Array[Dictionary] = DailyTasks.list()
	for i: int in 3: DailyTasks.note(str(t[i]["id"]), int(t[i]["need"]))
	DailyTasks.note(str(t[3]["id"]), 1)
	DailyTasks.claim(0)
	home.call("_open_quests", "TODAY")
	await _wait(16)
	snap(2, "quests_mid")
	home.call("_open_quests", "MILESTONES")
	await _wait(16)
	snap(3, "quests_milestones")
	for i: int in 5: DailyTasks.note(str(t[i]["id"]), int(t[i]["need"]))
	for i: int in 3: DailyTasks.claim(i)
	for q: Dictionary in NextGoalBar.quests(): sm.data["claimedQuests"][str(q["id"])] = true
	home.call("_open_quests", "TODAY")
	await _wait(16)
	snap(4, "quests_done")
