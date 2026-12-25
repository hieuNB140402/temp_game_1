extends "res://tools/rig/buttons_screens_base.gd"
## The list of heroes at any window size: 1 a new player, 2 Gems for one, 3 a hero on trial picked, 4 the trial left for another, 5 two heroes owned.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/hero_list_shot.gd -- <out dir>


func _groups() -> Array[String]: return ["list"]


func g_list() -> void:
	rich_save()
	HeroLevels.grant("hero_aldric_veyr", HeroLevels.xp_at(7))
	var tab: HeroGearTab = hero_tab(await make_home("HERO"))
	await _shoot(tab, 1, "new")
	sm.data["currencies"]["gems"] = 2600
	await _shoot(tab, 2, "gems")
	tab.call("_activate_trial_hero", "hero_althea_cineris")
	await _shoot(tab, 3, "trial")
	tab.call("_on_hero_picked", "hero_aldric_veyr")
	await _shoot(tab, 4, "trial_left")
	sm.data["roster"]["heroTrial"] = {"heroId": "", "expiresAt": 0}
	sm.data["roster"]["unlockedHeroes"] = ["hero_aldric_veyr", "hero_hellfire_samurai"]
	tab.refresh()
	await _shoot(tab, 5, "two")


func _shoot(tab: HeroGearTab, at: int, what: String) -> void:
	tab.call("_open_picker")
	await _wait(16)
	snap(at, "list_" + what)
	tab.go_back()
