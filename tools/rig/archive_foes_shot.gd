extends "res://tools/rig/buttons_screens_base.gd"
## The ARCHIVE's papers at any window size: the monsters, the heroes, PRACTICE, the page of an enemy and of a hero, the attacks to train.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/archive_foes_shot.gd -- <out dir>

const ALDRIC: String = "hero_aldric_veyr"


func _tag() -> String: return "foes"
func _groups() -> Array[String]: return ["foes"]


func g_foes() -> void:
	rich_save({"all_cleared": true})
	var n: int = 14
	for id: String in ["enemy_gargoyle", "enemy_spearman", "enemy_kobold_mage", "enemy_lantern_warlock", "enemy_malvok", "enemy_veyrath", "enemy_syzareth", "enemy_auremont"]:
		for i: int in range(n): ArchiveBook.note_win(id, ALDRIC)
		n = maxi(2, n - 2)
	ArchiveBook.note_met("enemy_skullbeak")
	ArchiveBook.claim("MONSTERS", "enemy_gargoyle")
	(ArchiveBook._store()["claimed"] as Dictionary)["enemy_malvok"] = [0]
	HeroLevels.grant(ALDRIC, HeroLevels.xp_at(12) + 40)
	var home: MainHome = await make_home("ARCHIVE")
	await _page(home, "MONSTERS", ["enemy_malvok", "enemy_gargoyle", "enemy_syzareth", "enemy_auremont", "enemy_skullbeak"], 1)
	await _page(home, "HEROES", [ALDRIC], 11)
	await _page(home, "PRACTICE", ["enemy_malvok", "enemy_gargoyle", "enemy_syzareth"], 21)


func _page(home: MainHome, section: String, ids_: Array, at: int) -> void:
	home._open_archive(section)
	await _wait(10)
	var shelf: ArchiveShelf = home.popup_host.get_child(home.popup_host.get_child_count() - 1) as ArchiveShelf
	snap(at, section.to_lower())
	for id: String in ids_:
		at += 1
		shelf.read(id)
		await _wait(10)
		snap(at, section.to_lower() + "_" + id.trim_prefix("enemy_"))
		if at in [2, 12]:   # a part that is still shut
			var page: ArchiveEntry = shelf.get_child(shelf.get_child_count() - 1) as ArchiveEntry
			page._read_part(2)
			await _wait(4)
			snap(at + 5, "shut_part_" + section.to_lower())
		shelf.get_child(shelf.get_child_count() - 1).free()
	shelf.free()
