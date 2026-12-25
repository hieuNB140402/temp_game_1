extends "res://tools/rig/buttons_screens_base.gd"
## Home alone, for a look at any screen shape: --resolution WxH ... -- <out dir>. A cleared stage, one not cleared, a new player.

func _groups() -> Array[String]: return ["home"]

func g_home() -> void:
	rich_save()
	var home: MainHome = await make_home()
	snap(1, "home")
	(sm.data["progression"] as Dictionary)["selectedChapter"] = 2; (sm.data["progression"] as Dictionary)["selectedStage"] = 2
	sm.data["claimedQuests"] = {"q_clear_1": true, "q_clear_3": true, "q_clear_5": true, "q_clear_10": true}
	home.call("_refresh_all")
	await _wait(12)
	snap(2, "home_open_stage")
	home.free()
	sm.reset_save()
	await make_home()
	snap(3, "home_new")
