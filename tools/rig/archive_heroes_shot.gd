extends "res://tools/rig/buttons_screens_base.gd"
## The heroes of the ARCHIVE with high counts and gifts that wait: 1 the ARCHIVE, 2 the heroes, 3 a hero with gifts to take, 4 the same after CLAIM, 5 the monsters,
## 6 a monster with a reward, 7 the same after CLAIM.
##   BLADE_LANG=vi godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/archive_heroes_shot.gd -- <out dir>

const ALDRIC: String = "hero_aldric_veyr"


func _tag() -> String: return "heroes"
func _groups() -> Array[String]: return ["heroes"]


## The true size of the window, not pressed into 16:9.
func _shot(at: int, what: String) -> void:
	await _wait(10)
	root.get_viewport().get_texture().get_image().save_png("%s/%d_%s.png" % [out, at, what])


func g_heroes() -> void:
	rich_save({"all_cleared": true})
	var store: Dictionary = ArchiveBook._store()
	var at: int = 0
	for id: String in ArchiveBook.ids("HEROES"):
		(store["wins"] as Dictionary)[id] = [1284, 136, 24, 7][at % 4]
		at += 1
	for id: String in ArchiveBook.ids("MONSTERS"):
		ArchiveBook.note_met(id)
		(store["kills"] as Dictionary)[id] = [1032, 415, 58, 6][at % 4]
		at += 1
	ArchiveBook.claim("MONSTERS", "enemy_gargoyle")
	(store["claimed"] as Dictionary)["enemy_malvok"] = [0]
	(store["claimed"] as Dictionary)[ALDRIC] = [0, 1]
	HeroLevels._all()[ALDRIC] = {"xp": HeroLevels.xp_at(17) + 40, "spent": {}, "resets": 0, "gifts": [5]}
	((sm.data["roster"] as Dictionary)["unlockedHeroes"] as Array).append("hero_althea_cineris")
	var home: MainHome = await make_home("ARCHIVE")
	await _shot(1, "archive")
	home._open_archive("HEROES")
	var shelf: ArchiveShelf = home.popup_host.get_child(home.popup_host.get_child_count() - 1) as ArchiveShelf
	await _shot(2, "list")
	shelf.read(ALDRIC)
	var page: ArchiveEntry = shelf.get_child(shelf.get_child_count() - 1) as ArchiveEntry
	await _shot(3, "hero")
	page.claim_btn.pressed.emit()
	await _shot(4, "claimed")
	shelf.free()
	home._open_archive("MONSTERS")
	await _shot(5, "monsters")
	shelf = home.popup_host.get_child(home.popup_host.get_child_count() - 1) as ArchiveShelf
	shelf.read("enemy_malvok")
	page = shelf.get_child(shelf.get_child_count() - 1) as ArchiveEntry
	await _shot(6, "monster")
	page.claim_btn.pressed.emit()
	await _wait(90)
	await _shot(7, "monster_claimed")
