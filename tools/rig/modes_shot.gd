extends "res://tools/rig/buttons_screens_base.gd"
## The MODES screen at any window size: 1 everything open, 2 half way through the week with a map in progress, 3 the day's maps used, 4 the rules with the ad's map, 5 a new player, 6 scrolled to the end.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/modes_shot.gd -- <out dir>


func _tag() -> String: return "modes"
func _groups() -> Array[String]: return ["modes"]


func g_modes() -> void:
	rich_save({"all_cleared": true})
	var home: MainHome = await make_home("MODES")
	await _wait(8)
	snap(1, "open")
	var tab: ModesTab = home.modes_view
	var scroll: ScrollContainer = tab.find_child("ModesScroll", true, false) as ScrollContainer
	scroll.scroll_vertical = 9999
	await _wait(6)
	snap(6, "end")
	scroll.scroll_vertical = 0
	TreasureRun.begin(1, 72)
	(BountyRun.store()["claimed"] as Array).append_array([0, 1, 2])
	(BossRushRun.store()["claimed"] as Array).append("NORMAL")
	tab.refresh()
	await _wait(6)
	snap(2, "week")
	TreasureRun.resume().finish(false)
	tab.refresh()
	await _wait(6)
	snap(3, "maps_used")
	(tab.tiles["TREASURE"] as Button).pressed.emit()
	await _wait(12)
	snap(4, "rules")
	last_of(current_scene, "ModeInfoDialog").call("close")
	rich_save()
	(sm.data["progression"] as Dictionary)["clearedStages"] = {"1:1": true}
	tab.refresh()
	await _wait(6)
	snap(5, "new_player")
