extends "res://tools/rig/buttons_screens_base.gd"
## The ARCHIVE at any window size: 1 half way through the game with rewards waiting, 2 scrolled to the end, 3 a new player.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/archive_shot.gd -- <out dir>


func _tag() -> String: return "archive"
func _groups() -> Array[String]: return ["archive"]


func g_archive() -> void:
	rich_save({"all_cleared": true})
	for id: String in ArchiveBook.ids("MONSTERS").slice(0, 8):
		for i: int in range(7): ArchiveBook.note_win(id, "hero_aldric_veyr")
	var home: MainHome = await make_home("ARCHIVE")
	await _wait(8)
	snap(1, "open")
	var scroll: ScrollContainer = home.archive_view.find_child("ArchiveScroll", true, false) as ScrollContainer
	scroll.scroll_vertical = 9999
	await _wait(6)
	snap(2, "end")
	scroll.scroll_vertical = 0
	rich_save()
	sm.data["archive"] = {}
	(sm.data["progression"] as Dictionary)["clearedStages"] = {}
	home.archive_view.refresh()
	await _wait(6)
	snap(3, "new_player")
