extends "res://tools/rig/buttons_screens_base.gd"
## The two looks of the hero (HeroArt), true size: Home and the HERO screen, pixel and painted, for each hero in HERO (all four when left out).
##   HERO=<id> BLADE_LANG=vi godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/hero_art_shot.gd -- <out dir>


func _tag() -> String: return "art"
func _groups() -> Array[String]: return ["art"]


func g_art() -> void:
	var ids: Array = [OS.get_environment("HERO")] if OS.has_environment("HERO") else ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]
	for id: String in ids:
		for look: String in ["pixel", "paint"]:
			for tab: String in ["HOME", "HERO"]:
				rich_save()
				sm.data["roster"]["unlockedHeroes"] = ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]
				sm.data["roster"]["selectedHeroId"] = id
				sm.data["settings"]["heroArt"] = look
				var home: MainHome = await make_home(tab)
				await _wait(14)
				root.get_viewport().get_texture().get_image().save_png("%s/%s_%s_%s.png" % [out, tab, look, id])
				home.queue_free()
				await _wait(3)
