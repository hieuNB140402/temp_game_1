extends "res://tools/rig/buttons_screens_base.gd"
## Chapters 4 and 5 on Home (the stage chip with its rule) and in the ARCHIVE's chronicle.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/sky_ui_shot.gd -- <out dir>


func _tag() -> String: return "sky"


func _groups() -> Array[String]: return ["sky"]


func g_sky() -> void:
	rich_save()
	var prog: Dictionary = sm.data["progression"]
	for s: Dictionary in root.get_node("DataManager").call("get_all_stages"): prog["clearedStages"]["%d:%d" % [int(s["chapter"]), int(s["stage"])]] = true
	prog["highestChapter"] = 5; prog["highestStage"] = 5; prog["selectedChapter"] = 4; prog["selectedStage"] = 1
	var home: MainHome = await make_home()
	snap(1, "home_4_1")
	prog["selectedChapter"] = 5; prog["selectedStage"] = 5
	home.call("_refresh_hero_and_stage")
	await _wait(10)
	snap(2, "home_5_5")
	var chron: Control = ArchiveChronicle.new()
	home.add_child(chron)
	chron.call("open_for", "CHRONICLE")
	await _wait(40)
	snap(3, "chronicle")
