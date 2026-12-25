extends "res://tools/rig/buttons_screens_base.gd"
## The HERO screen at any window size: 1 full, 2 the bag pulled out, 3 a filter from a free slot, 4 a hero on trial, 5 a new player.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/hero_shot.gd -- <out dir>


func _groups() -> Array[String]: return ["hero"]


func g_hero() -> void:
	rich_save()
	var tab: HeroGearTab = hero_tab(await make_home("HERO"))
	await _wait(10)
	snap(1, "hero")
	tab.open_bag()
	await _wait(20)
	snap(2, "hero_bag")
	tab.put_bag_away()
	tab.call("_on_slot_pressed", "TALISMAN")
	await _wait(20)
	snap(3, "hero_bag_talisman")
	tab.put_bag_away()
	HeroLevels.grant("hero_hellfire_samurai", HeroLevels.xp_at(5))
	tab.call("_activate_trial_hero", "hero_hellfire_samurai")
	await _wait(14)
	snap(4, "hero_trial")
	sm.reset_save()
	HeroLevels.grant("hero_aldric_veyr", HeroLevels.xp_at(3))
	tab.refresh()
	await _wait(10)
	snap(5, "hero_new")
